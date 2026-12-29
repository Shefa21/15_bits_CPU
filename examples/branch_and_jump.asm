; Branch and jump test: compares two registers, then loops back with a jump.
addi r1, r0, 0     ; 0: r1 = 0
addi r2, r0, 7     ; 1: r2 = 7
addi r3, r0, 0     ; 2: r3 = 0
beq  r1, r2, 7     ; 3: if r1 == r2, go to instruction 7
nop                ; 4: do nothing
xor  r3, r1, r1    ; 5: r3 = r1 xor r1 = 0
jmp  3             ; 6: jump back to the comparison
nop                ; 7
