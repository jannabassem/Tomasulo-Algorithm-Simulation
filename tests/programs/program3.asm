# calculates the sum: 5+4+3+2+1=15

#uses a loop, two branches, and a final STORE, so it’s useful for checking branch prediction and speculative execution.

LOAD R1, 0(R0)      ; R1 = 5
LOAD R2, 1(R0)      ; R2 = 1
ADD R3, R0, R0      ; R3 = 0

LOOP:
ADD R3, R3, R1      ; R3 += R1
SUB R1, R1, R2      ; R1 -= 1
BEQ R1, R0, EXIT    ; if R1 == 0, exit
BEQ R0, R0, LOOP    ; otherwise, go back to LOOP

EXIT:
STORE R3, 2(R0)     ; memory[2] = R3