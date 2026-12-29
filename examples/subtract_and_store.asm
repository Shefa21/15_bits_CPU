; Subtract two numbers and store the result in memory.
addi r1, r0, 5     ; r1 = 5
addi r2, r0, 10    ; r2 = 10
sub  r3, r2, r1    ; r3 = r2 - r1 = 5
sw   r3, r0, 7     ; memory[r0 + 7] = r3
