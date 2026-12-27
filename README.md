# Simulador Visual de un Computador Clásico (RTL 16-bit)

Simulador educativo a Nivel de Transferencia de Registros (RTL) de una arquitectura **Von Neumann de 16 bits** desarrollado en **Python 3** y **PySide6**, para la asignatura *Arquitectura del Computador* (UNEG).

## Características Principales
- **Simulación RTL estricta:** Todas las transferencias pasan por un **Bus Único Compartido** con detección física de colisiones (`ColisionBus`).
- **Unidad de Control Secuencial:** Ejecución ciclo a ciclo ($T_0 \dots T_6$) gobernada por una Palabra de Control booleana (sin atajos de alto nivel).
- **Arquitectura 16-bit:** Memoria RAM de 256 palabras (`0x00`–`0xFF`), registros (`PC`, `MAR`, `MDR`, `IR`, `AC`, `B`, `INPR`, `OUTR`), ALU con banderas (`Z`, `N`, `C`) y 13 instrucciones ISA.
- **Mini-Ensamblador integrado:** Traducción de archivos `.asm` con soporte para etiquetas simbólicas, comentarios (`;`) y validación sintáctica.
- **Interfaz Gráfica en Tiempo Real:** Visualización de ruta de datos, tabla de RAM desensamblada, puerto de entrada FIFO/interruptores, display de 7 segmentos + consola TTY, trazas exportables (`.txt`/`.csv`) y cálculo automático de **CPI**.

## Arquitectura del Proyecto
| Módulo | Responsabilidad |
| :--- | :--- |
| `bus.py` | Bus de datos compartido de 16 bits y detector de colisiones |
| `alu.py` | Operaciones `ADD`, `SUB` (C2), `AND` y actualización de banderas `Z, N, C` |
|pyside `memory.py` | RAM 256×16 bits, carga de programas y desensamblador |
| `cpu.py` | Registros físicos y ejecución de micro-operaciones por señales |
| `control_unit.py` | Secuenciador $T_i$, generador de Palabra de Control, trazas y CPI |
| `assembler.py` | Mini-ensamblador de dos pasadas a palabras de 16 bits |
| `gui/` | Panel visual interactivo en PySide6 |

## Instalación y Ejecución
```bash
git clone [https://github.com/TU_USUARIO/simulador-rtl-16bit.git](https://github.com/TU_USUARIO/simulador-rtl-16bit.git)
cd simulador-rtl-16bit

python -m venv venv
# Windows:
venv\Scripts\activate

pip install -r requirements.txt
python main.py
Programas de Prueba Incluidos (/programas)
prog1_multiplicacion.asm: Multiplicación $A \times B$ por sumas sucesivas con E/S.
prog2_fibonacci.asm: Generación iterativa de los primeros $N$ términos de Fibonacci.
prog3_propio.asm: (Describe aquí tu tercer programa: ej. división entera o factorial).


## Instalación y Ejecución

Nombre 1 – @albahir
Nombre 2 – @usuario2