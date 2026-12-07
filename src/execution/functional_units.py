#perform the operations
#each rs has its own functional unit
#progress of operation is kept inside rs itself

#contains latency_of: how many cycles an instr needs
#alu
#compute_result: res an instr produces when execution ends
#run_cycle: advance one station by one clock cycle

from core.constants import to16, POOL_OF, LATENCY
from core.memory import effective_address

ALU_OPS = ("ADD", "SUB", "NOR", "MUL")

def latency_of(opcode):
    #number of execution cycles for this instr
    return LATENCY[POOL_OF[opcode]]

def alu(op, a, b):
    #perform operation on two 16 bit values
    if op == "ADD":
        return to16(a + b)
    if op == "SUB":
        return to16(a - b)
    if op == "NOR":
        return to16(~(a | b))
    if op == "MUL":
        return to16(a * b)
    raise ValueError(f"Invalid alu operation: {op}")

def compute_result(station, memory):
    #result of instr in this station, computed when execution ends
    op = station.op
    if op in ALU_OPS:
        return alu(op, station.Vj, station.Vk)
    if op == "LOAD":
        return memory.read(station.A)
    if op == "STORE":
        return station.Vk
    return None

def run_cycle(station, cycle, memory):
    #run one clock cycle of execution for this station
    #call it once per cycle, starting in the first cycle the instr is allowed to execute
    if not station.started: #first cycle of execution
        station.started = True
        station.remaining = latency_of(station.op) #cycles still needed
        station.instr.start_cycle = cycle #record the start for the timing table
        if station.op in ("LOAD", "STORE"):
            #addr = base reg value + offset in station.A
            station.A = effective_address(station.Vj, station.A)
            station.instr.address = station.A
    station.remaining -= 1
    if station.remaining == 0: #all cycles done
        station.finished = True
        station.instr.finish_cycle = cycle #record the finish for the timing table
        station.result = compute_result(station, memory)


