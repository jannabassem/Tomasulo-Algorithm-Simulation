#registers, memory, 16 bit wrapper
#everything in processor is 16 bits wide, all values pass thru to16()

def to16(x):
    #bit mask to keep lower 16 bits
    return x & 0xFFFF

def signed(x, bits):
    #interpret the lowest bits of x as a signed num
    x &= (1 << bits) - 1
    #if top bit is 1 the num is negative so subtract 2^bits
    return x - (1 << bits) if x >> (bits - 1) else x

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

class Memory:
    #word addressable memory with 16 bit addresses
    #stored as dictionary {address: value} so only used words take space
    def __init__(self):
        #empty dictionary
        self.words = {}

    def read(self, addr):
        #return 16 bit word at addr
        return self.words.get(to16(addr), 0)

    def write(self, addr, v):
        #store v wrapped to 16 bits at addr wrapped to 16
        self.words[to16(addr)] = to16(v)

def effective_address(base_value, offset):
    #addr used by load, store: base reg val + signed offset, wrapped to 16
    return to16(base_value + offset)