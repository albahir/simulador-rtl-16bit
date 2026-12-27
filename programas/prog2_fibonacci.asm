; PROGRAMA 2: Serie de Fibonacci (N términos)
LDI 1
STA UNO         ; Constante UNO = 1
LDI 0
STA F0          ; Primer término F0 = 0
LDI 1
STA F1          ; Segundo término F1 = 1
IN
STA N           ; Lee cantidad de términos N desde E/S

LOOP: LDA N
JZ FIN          ; Si N == 0, termina la serie
LDA F0
OUT             ; Muestra el término actual por E/S
ADD F1          ; AC = F0 + F1
STA TEMP        ; Guarda suma temporal en RAM
LDA F1
STA F0          ; F0 = F1
LDA TEMP
STA F1          ; F1 = TEMP
LDA N           ; Decrementa N
SUB UNO
STA N
JMP LOOP

FIN: HLT

; Zona de datos
UNO: 0
F0: 0
F1: 0
N: 0
TEMP: 0
