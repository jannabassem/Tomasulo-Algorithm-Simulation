class Branch:
    def __init__(self):
        pass
    def predict(self,instruction):
        instruction.predicted_next_pc = instruction.pc +1
        return instruction.predicted_next_pc
    def resolve(self,instruction,operand1,operand2):
        if instruction.opcode =="BEQ":
            if operand1 == operand2: #beq taken
                next_pc = instruction.target
            else:
                next_pc = instruction.pc +1
        elif instruction.opcode == "CALL":
            next_pc = instruction.target
        elif instruction.opcode == "RET":
            next_pc = operand1
        else:
            raise ValueError("Unsupported instruction")
        redirect_needed = (next_pc != instruction.predicted_next_pc)
        return redirect_needed, next_pc
        