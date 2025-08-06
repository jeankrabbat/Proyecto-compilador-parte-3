@ Tue Aug  5 23:11:47 2025                   YOUR NAME HERE
@ Compiler    = c1shell.py
@ Input file  = entrada.in
@ Output file = salida.s
@------------------------------------------- Assembler code
.data
msg8: .asciz "Listo"

.text
.text
.global _start
_start:
    MOV R0, R1   @ x = 2
    MOV R2, R3   @ y = 3
    ADD R5, R0, R2
    MOV R4, R5   @ a = TEMP0
    MUL R7, R4, R2
    MOV R6, R7   @ b = TEMP1
    CMP R4, R6
    BGE etq_else_2  @ si NO se cumple a < b, saltar
    LDR R0, =msg8
    BL print_string
    B etq_fin_2
etq_else_2:
etq_fin_2:
fin:
    MOV R7, #1
    MOV R0, R4
    SWI 0
