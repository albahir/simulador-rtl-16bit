; PROGRAMA 1: Multiplicación A * B por sumas sucesivas (E/S)
LDI 1
STA UNO         ; Constante UNO = 1
LDI 0
STA RES         ; Inicializa acumulador de resultado RES = 0
IN
STA A           ; Lee operando A desde Puerto de Entrada
IN
STA B           ; Lee operando B (contador) desde Puerto de Entrada

LOOP: LDA B     ; Carga contador B
JZ FIN          ; Si B == 0 salta al final
LDA RES         ; RES = RES + A
ADD A
STA RES
LDA B           ; B = B - 1
SUB UNO
STA B
JMP LOOP        ; Repite el bucle

FIN: LDA RES
OUT             ; Envía el resultado final al Display/Consola
HLT             ; Fin del programa

; Zona de datos
UNO: 0
RES: 0
A: 0
B: 0
