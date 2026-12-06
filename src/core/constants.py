def to16(x):
    #bit mask to keep lower 16 bits
    return x & 0xFFFF

def signed(x, bits):
    #interpret the lowest bits of x as a signed num
    x &= (1 << bits) - 1
    #if top bit is 1 the num is negative so subtract 2^bits
    return x - (1 << bits) if x >> (bits - 1) else x

#reservation station pools and latencies
POOL_OF = {
    "LOAD": "LOAD",
    "STORE": "STORE",
    "ADD": "ADDSUB",
    "SUB": "ADDSUB",
    "NOR": "NOR",
    "MUL": "MUL",
    "BEQ": "BEQ",
    "CALL": "CALLRET",
    "RET": "CALLRET",
}

#how many reservation stations each pool has
POOL_SIZE = {"LOAD": 2, "STORE": 1, "ADDSUB": 2, "NOR": 1, "MUL": 1, "BEQ": 2, "CALLRET": 1}

#execution latency in cycles for each pool
LATENCY = {"LOAD": 4, "STORE": 4, "ADDSUB": 2, "NOR": 1, "MUL": 12, "BEQ": 1, "CALLRET": 1}
