; An if/else in assembly:
;   a = 5, b = 6
;   if a == b: c = a and b
;   else:      c = a - b
addi r1, r0, 5     ; 0: a = 5
addi r2, r0, 6     ; 1: b = 6
beq  r1, r2, 5     ; 2: if a == b, go to instruction 5 (the "then" part)
sub  r3, r1, r2    ; 3: else: c = a - b
jmp  6             ; 4: skip the "then" part
and  r3, r1, r2    ; 5: then: c = a and b
nop                ; 6: end
