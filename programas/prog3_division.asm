; PROGRAMA 3: División entera A / B por restas sucesivas (Cociente y Residuo)
LDI 1
STA UNO         ; Constante UNO = 1
LDI 0
STA COC         ; Cociente = 0
IN
STA A           ; Lee dividendo A
IN
STA B           ; Lee divisor B

LDA B
JZ FIN_ERR      ; Evita bucle infinito si divisor B == 0

LOOP: LDA A
SUB B           ; AC = A - B
JN FIN          ; Si A < B (N=1), termina el bucle
STA A           ; A = A - B (nuevo residuo)
LDA COC
ADD UNO         ; COC = COC + 1
STA COC
JMP LOOP

FIN: LDA COC
OUT             ; Salida 1: Cociente
LDA A
OUT             ; Salida 2: Residuo
FIN_ERR: HLT

; Zona de datos
UNO: 0
A: 0
B: 0
COC: 0
