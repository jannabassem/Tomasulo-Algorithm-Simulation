# Program 2: dependencies, reservation-station contention and register reuse.
# Starting address: 0
# Initial memory (program2_memory.txt): mem[0] = 300, mem[1] = 300, mem[2] = 7
        LOAD  R2, 0(R0)        # R2 = 300
        LOAD  R3, 1(R0)        # R3 = 300
        LOAD  R4, 2(R0)        # R4 = 7   (only 2 LOAD stations: this one waits for a free station)
        MUL   R5, R2, R3       # R5 = 300 * 300 = 90000 -> low 16 bits = 24464 (takes 12 cycles)
        ADD   R6, R5, R4       # R6 = R5 + R4: depends on the MUL (RAW), must wait for it
        ADD   R7, R2, R4       # R7 = 307: independent, finishes long before the MUL (out of order)
        SUB   R2, R7, R3       # R2 = 7: reuses R2 while the MUL still needs the OLD R2 (renaming)
        NOR   R3, R2, R4       # R3 = NOT (7 OR 7) = 65528
        ADD   R0, R2, R3       # writing R0 is ignored: R0 stays 0
        STORE R6, 3(R0)        # mem[3] = R6
        STORE R2, 4(R0)        # mem[4] = R2
        STORE R3, 5(R0)        # mem[5] = R3