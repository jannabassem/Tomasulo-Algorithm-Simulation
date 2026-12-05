def to16(x):
    #bit mask to keep lower 16 bits
    return x & 0xFFFF

def signed(x, bits):
    #interpret the lowest bits of x as a signed num
    x &= (1 << bits) - 1
    #if top bit is 1 the num is negative so subtract 2^bits
    return x - (1 << bits) if x >> (bits - 1) else x