#reads the assembly program text and the initial memory data text
#and turns them into python objects the sim can use

import re
from core.instruction import Instruction
from core.constants import to16

#pattern for a reg name: R or r then one digit 0-7
REGISTER_RE = re.compile(r"^[rR]([0-7])$")
#pattern for a memory operand: offset then (register)
MEMORY_OPERAND_RE = re.compile(r"^(.+?)\s*\(\s*([rR][0-7])\s*\)$")

#the four instr that have the form op rd, rs1, rs2
THREE_REG_OPS = {"ADD", "SUB", "NOR", "MUL"}

def parse_number(text):
    #turn text into an int
    text = text.strip()
    try:
        return int(text, 0) #base 0 understands the 0x prefix
    except ValueError:
        return int(text, 10) #fallback so '010' means 10. raises ValueError if invalid

def parse_register(text, where):
    #ex: turn R3 into 3. "where" is which line we are on
    match = REGISTER_RE.match(text.strip())
    if not match:
        raise ValueError(f"{where}: '{text}' is not a register (use R0..R7)")
    return int(match.group(1)) #group(1) is the digit part

def parse_memory_operand(text, where):
    #ex: turn 4(R2) into (4, 2): the offset and the base register number
    match = MEMORY_OPERAND_RE.match(text.strip())
    if not match:
        raise ValueError(f"{where}: '{text}' must look like offset(Rb)")
    try:
        offset = parse_number(match.group(1))
    except ValueError:
        raise ValueError(f"{where}: bad offset '{match.group(1)}'")
    if not -16 <= offset <= 15: #offset is a 5-bit signed constant
        raise ValueError(f"{where}: offset {offset} must be between -16 and 15")
    return offset, parse_register(match.group(2), where)

def check_count(operands, expected, opcode, where):
    #make sure the instr has the right number of operands
    if len(operands) != expected:
        raise ValueError(f"{where}: {opcode} needs {expected} operand(s), got {len(operands)}")


def lookup_label(name, labels, where):
    #find the address of a label
    if name not in labels:
        raise ValueError(f"{where}: unknown label '{name}'")
    return labels[name]

def build_instruction(pc, opcode, operands, labels, where, text):
    #build one instr object from an opcode and its operand strings
    if opcode == "LOAD": #load rA, offset(rB)
        check_count(operands, 2, opcode, where)
        rd = parse_register(operands[0], where)
        offset, base = parse_memory_operand(operands[1], where)
        return Instruction(pc, opcode, text, destination=rd, source1=base, immediate=offset)

    if opcode == "STORE": #store rA, offset(rB)
        check_count(operands, 2, opcode, where)
        value_reg = parse_register(operands[0], where)  #reg holding the value to store
        offset, base = parse_memory_operand(operands[1], where)
        #store produces no reg result so there is no destination
        return Instruction(pc, opcode, text, source1=base, source2=value_reg, immediate=offset)

    if opcode in THREE_REG_OPS: #add/sub/nor/mul rA, rB, rC
        check_count(operands, 3, opcode, where)
        rd = parse_register(operands[0], where)
        rs1 = parse_register(operands[1], where)
        rs2 = parse_register(operands[2], where)
        return Instruction(pc, opcode, text, destination=rd, source1=rs1, source2=rs2)

    if opcode == "BEQ": #BEQ rA, rB, label
        check_count(operands, 3, opcode, where)
        rs1 = parse_register(operands[0], where)
        rs2 = parse_register(operands[1], where)
        target = lookup_label(operands[2], labels, where)
        return Instruction(pc, opcode, text, source1=rs1, source2=rs2, target=target)

    if opcode == "CALL": #call label (writes return address into R1)
        check_count(operands, 1, opcode, where)
        target = lookup_label(operands[0], labels, where)
        return Instruction(pc, opcode, text, destination=1, target=target)

    if opcode == "RET":  #RET (jumps to the address stored in R1)
        check_count(operands, 0, opcode, where)
        return Instruction(pc, opcode, text, source1=1)

    raise ValueError(f"{where}: unknown instruction '{opcode}'")



def parse_program_text(text, start_address=0):
    #turn assembly text into a list of Instruction objects.
    #the first instr gets addr start_address, the next start_address+1...
    labels = {} #label name: addr of the instr that follows it
    pending = []  #(address, line number, cleaned line) for every real instruction
    address = start_address

    #pass 1: find every label and collect the instr lines
    #two passes are needed because BEQ can jump to a label defined later
    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].split(";", 1)[0].strip() #drop # and ; comments
        if not line:
            continue #blank or comment-only line
        if ":" in line:  #the line starts with a label
            label, line = line.split(":", 1)
            label, line = label.strip(), line.strip()
            if not label or not label.replace("_", "").isalnum():
                raise ValueError(f"line {line_number}: bad label name '{label}'")
            if label in labels:
                raise ValueError(f"line {line_number}: label '{label}' defined twice")
            labels[label] = address #label points at the next instr
            if not line:
                continue  #label alone on its line
        pending.append((address, line_number, line))
        address += 1  #next instr goes at the next addr

    #pass 2: now that all labels are known, build the instructions
    instructions = []
    for address, line_number, line in pending:
        where = f"line {line_number} ('{line}')"
        parts = line.split(None, 1) #split into mnemonic and the rest
        opcode = parts[0].upper() #case-insensitive mnemonic
        operands = [o.strip() for o in parts[1].split(",")] if len(parts) > 1 else []
        instructions.append(build_instruction(address, opcode, operands, labels, where, line))
    return instructions



def parse_memory_text(text):
    #turn lines like '100 5' (address value) into a dictionary {address: value}
    data = {}
    for line_number, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].split(";", 1)[0].strip() #drop # and ; comments
        if not line:
            continue
        parts = line.replace(",", " ").split()  #allow 'addr value' or 'addr, value'
        if len(parts) != 2:
            raise ValueError(f"memory line {line_number}: expected 'address value'")
        try:
            address, value = parse_number(parts[0]), parse_number(parts[1])
        except ValueError:
            raise ValueError(f"memory line {line_number}: bad number")
        if not 0 <= address <= 0xFFFF:
            raise ValueError(f"memory line {line_number}: address out of 16-bit range")
        if not -32768 <= value <= 0xFFFF:
            raise ValueError(f"memory line {line_number}: value out of 16-bit range")
        data[address] = to16(value)
    return data


def parse_program(path, start_address=0):
    #read an assembly file from disk and parse it
    with open(path, "r", encoding="utf-8") as f:
        return parse_program_text(f.read(), start_address)


def parse_memory(path):
    #read a memory data file from disk and parse it
    with open(path, "r", encoding="utf-8") as f:
        return parse_memory_text(f.read())


