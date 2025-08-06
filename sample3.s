.text
.global _start

_start:
    @ Cargar valores en registros
    MOV R0, #15        @ Primer número
    MOV R1, #0         @ Segundo número

    @ Sumar R0 + R1 -> R2
    ADD R2, R0, R1     @ R2 = 15 + 0 = 15

    @ Restar R0 - R1 -> R3
    SUB R3, R0, R1     @ R3 = 15 - 0 = 15

    @ Comparar R2 y R3
    CMP R2, R3         @ Compara si R2 > R3, R2 < R3, R2 == R3

    @ Condicional: si R2 > R3, saltar a etiqueta mayor
    BGT mayor
    BLT menor
    BEQ iguales

mayor:
    MOV R4, #1         @ Código 1 = mayor
    B fin

menor:
    MOV R4, #2         @ Código 2 = menor
    B fin

iguales:
    MOV R4, #3         @ Código 3 = iguales

fin:
    @ Terminar programa (salir)
    MOV R7, #1         @ syscall número para exit
    MOV R0, R4         @ código de salida en R0
    SWI 0              @ llamada al sistema
