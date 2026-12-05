#the 8 registers, each 16 bits

from core.constants import to16

class RegisterFile:
    #the 8 registers, each 16 bits
    #R0 always 0 and ignores writes
    def __init__(self):
        #one slot per register, all start at 0
        self.values = [0] * 8

    def read(selfself, r):
        #return the value of register r
        return 0 if r == 0 else self.values[r]

    def write(self, r, v):
        #write v (wrapped to 16 bits) into reg r
        if r != 0:
            self.values[r] = to16(v)