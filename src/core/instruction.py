#defines what one instruction looks like inside the simulator
#the instruction object: one line of the assembly program plus slots the sim will fill later (cycle nums, rob tag, etc)

from copy import copy

class Instruction:
    def __init__(self, pc, opcode, text, destination=None, source1=None, source2=None, immediate=None, target=None):
        #filled in by parser
        self.pc = pc #addr of this inst in mem
        self.opcode = opcode #operation name
        self.text = text #original text, shown in timing table
        self.destination = destination #reg num that received result or none
        self.source1 = source1 #first source reg num or none
        self.source2 = source2 #second source reg num or none
        self.immediate = immediate #imm for load/store or none
        self.target = target #jump addr for beq or call or none

        #filled in later by simulator
        self.sequence_id = None #num of this run of the inst (loops)
        self.rob_tag = None #which of the 8 rob entries holds it
        self.predicted_next_pc = None #where the predictor guessed execution goes to next
        self.squashed = False #true if thrown away after a wrong branch guess
        self.issue_cycle = None #cycle it was issued
        self.start_cycle = None #cycle execution started
        self.finish_cycle = None #cycle execution finished
        self.write_cycle = None #cycle its result was written
        self.commit_cycle = None #cycle it committed
        self.address = None #full memory address of a load/store

    def clone(self):
        #return a separate copy
        #each run in a loop needs its own cycle nums, each run has a copy
        return copy(self)
    def __repr__(self):
        #when printing an instr
        return f"<{self.pc}: {self.text}>"
