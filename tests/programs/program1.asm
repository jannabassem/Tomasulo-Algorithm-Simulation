# Program 1: straight-line code covering LOAD, STORE, ADD, SUB, NOR, MUL.
# Starting address: 0
# Initial memory (program1_memory.txt): mem[0] = 12, mem[1] = 20
        LOAD  R2, 0(R0)        # R2 = mem[0] = 12
        LOAD  R3, 1(R0)        # R3 = mem[1] = 20
        ADD   R4, R2, R3       # R4 = 12 + 20 = 32
        SUB   R5, R2, R3       # R5 = 12 - 20 = -8, shown as 16-bit value 65528
        NOR   R6, R2, R3       # R6 = NOT (12 OR 20) = 65507
        MUL   R7, R2, R3       # R7 = 12 * 20 = 240
        STORE R4, 2(R0)        # mem[2] = R4
        STORE R5, 3(R0)        # mem[3] = R5
        STORE R6, 4(R0)        # mem[4] = R6
        STORE R7, 5(R0)        # mem[5] = R7
        LOAD  R1, 2(R0)        # reload mem[2]: must wait until the store to mem[2] has committed