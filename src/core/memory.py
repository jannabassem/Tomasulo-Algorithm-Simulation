#word addressable memory (16 bit addresses) and load store addr calculation

from core.constants import to16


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