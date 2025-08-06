# Proyecto Compilador - Paradigmas de Programación - Jean Carlo Rabbat

Este proyecto es parte del curso **Paradigmas de Programación**. Consiste en modificar un compilador base (`c1shell.py`) para implementar:

- Etapa 1: Análisis léxico
- Etapa 2: Análisis sintáctico
- Etapa 3: Generación de código ensamblador (ARM)

## Archivos entregables

- `c1shell.py`: Código fuente del compilador con soporte para:
  - Palabras clave (`print`, `if`)
  - Literales (`int`, `string`)
  - Operadores (`+`, `-`, `*`, `/`, `^`, `<`, `>`)
  - Condicionales con bloques
  - Expresiones y asignaciones
- `entrada.in`: Programa de prueba en lenguaje fuente
- `salida.s`: Código ensamblador generado a partir de `entrada.in`
- `sample1.s`, `sample2.s`, `sample3.s`: Programas de muestra escritos directamente en ensamblador ARM
- 

## ¿Cómo ejecutar el compilador?

1. Abre una terminal en la carpeta del proyecto.
2. Ejecuta el compilador con el siguiente comando:

```bash
python c1shell.py entrada.in salida.s
