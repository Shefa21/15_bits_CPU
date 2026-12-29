; Uses every instruction in the instruction set.
lw   r1, r0, 8     ; 0: r1 = memory[8]
lw   r2, r0, 7     ; 1: r2 = memory[7]
and  r3, r1, r2    ; 2: r3 = r1 and r2
xor  r4, r1, r2    ; 3: r4 = r1 xor r2
sub  r5, r1, r2    ; 4: r5 = r1 - r2
addi r1, r0, 5     ; 5: r1 = 5
ori  r2, r1, 3     ; 6: r2 = r1 or 3
sw   r3, r0, 6     ; 7: memory[6] = r3
beq  r1, r2, 4     ; 8: if r1 == r2, go to instruction 4
nop                ; 9
jmp  1             ; 10: jump to instruction 1
beq  r1, r1, 4     ; 11: always goes to instruction 4 (r1 == r1)
