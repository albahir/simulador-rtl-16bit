from typing import Dict, List, Tuple
from core.cpu import CPU

class OpcodeInvalidoError(Exception): #excepcion lanzada cuando el IR contiene un opcode fuera del ISA
    pass

class UnidadControl: 
    #unidad de control microprogramada / secuencial
    #avanza en cada ciclo de reloj (T_i) determinando que señales de control activar

    OPCODES_VALIDOS = {0x0, 0x1, 0x2, 0x3, 0x4, 0x5, 0x6, 0x7, 0x8, 0x9, 0xA, 0xB, 0xF}
    LIMITE_PASOS_INSTRUCCION = 10  # Ninguna instrucción del ISA supera 7 ciclos (T0..T6)

    def __init__(self, cpu: CPU):
        if not isinstance(cpu, CPU):
            raise TypeError(f"[ERROR UC]: 'cpu' debe ser una instancia de CPU, recibido: {type(cpu).__name__}.")

        self.cpu = cpu
        self._paso_t: int = 0                  # estado de tiempo actual (0 = T0, 1 = T1, ...)
        self._fase: str = "FETCH"              # fases: FETCH, DECODE, EXECUTE, HALT
        self._senales_activas: Dict = {}       # palabra de control del ciclo actual
        self._micro_op_actual: str = ""        # descripción textual RTL del micro-paso
        self._historial_trazas: List[Dict] = []  # registro cronológico para exportar/GUI
        self._ultimo_estado_t_str: str = "T0"
        self._ultima_fase_str: str = "FETCH"

    # Generador de la Palabra de Control (Decodificador RTL)

    def generar_palabra_control(self) -> Tuple[Dict, str, bool]: 
        #Determina las señales booleanas activas y la descripción de la micro-operación
        #en función de T_i, el Opcode en el IR y las banderas de la ALU.
        
        # Estructura base de la Palabra de Control (todas inactivas por defecto)

        if self._paso_t > 7:
            raise RuntimeError(
                f"[ERROR UC]: Desbordamiento del secuenciador temporal (T{self._paso_t}). "
                f"Estado inválido para la instrucción actual."
            )
        
        senales = {
            "PC_OUT": False, "MDR_OUT": False, "AC_OUT": False, "ALU_OUT": False,
            "IR_DIR_OUT": False, "INPR_OUT": False,
            "MAR_IN": False, "MDR_IN": False, "IR_IN": False, "PC_IN": False,
            "AC_IN": False, "B_IN": False, "OUTR_IN": False,
            "MEM_READ": False, "MEM_WRITE": False,
            "ALU_OP": None, "ACTUALIZAR_ZN": False, "PC_INC": False, "HLT": False
        }

        desc_micro_op = "NOP"
        fin_instruccion = False

        # fase de busqueda comun (FETCH) - CICLOS T0, T1, T2
        
        if self._paso_t == 0: # T0: Transferir dirección de la siguiente instrucción a MAR
            senales["PC_OUT"] = True #Aquí la UC activa MAR_IN durante T0
            senales["MAR_IN"] = True
            desc_micro_op = "MAR <- Bus <- PC"

        elif self._paso_t == 1: # T1: Leer memoria en MAR hacia MDR e incrementar el PC
            senales["MEM_READ"] = True
            senales["PC_INC"] = True # si se quita PC_INC aquí, el PC nunca avanza
            desc_micro_op = "MDR <- RAM[MAR], PC <- PC + 1"

        elif self._paso_t == 2: # T2: Cargar la instrucción leída desde MDR hacia el IR
            senales["MDR_OUT"] = True
            senales["IR_IN"] = True
            desc_micro_op = "IR <- Bus <- MDR (Decodificación)"

        # fase de ejecucion (EXECUTE) - CICLOS T3 EN ADELANTE

        else:
            opcode = self.cpu.opcode
            t = self._paso_t

            if opcode not in self.OPCODES_VALIDOS:
                raise OpcodeInvalidoError(
                    f"[ERROR UC]: Opcode no reconocido (0x{opcode:01X}) en IR=0x{self.cpu.ir.valor:04X}."
                )
            
            if opcode == 0x0: # --- 0x0 NOP ---
                desc_micro_op = "NOP (Sin operación)"
                fin_instruccion = True

            elif opcode == 0x1: # --- 0x1 LDA dir (AC <- RAM[dir]) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["MAR_IN"] = True
                    desc_micro_op = f"MAR <- Bus <- IR[dir: 0x{self.cpu.operando:02X}]"
                elif t == 4:
                    senales["MEM_READ"] = True
                    desc_micro_op = "MDR <- RAM[MAR]"
                elif t == 5:
                    senales["MDR_OUT"] = True
                    senales["AC_IN"] = True
                    senales["ACTUALIZAR_ZN"] = True
                    desc_micro_op = "AC <- Bus <- MDR, FLAGS(Z, N)"
                    fin_instruccion = True

            elif opcode == 0x2: # --- 0x2 LDI val (AC <- Inmediato) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["AC_IN"] = True
                    senales["ACTUALIZAR_ZN"] = True
                    desc_micro_op = f"AC <- Bus <- IR[val: 0x{self.cpu.operando:02X}], FLAGS(Z, N)"
                    fin_instruccion = True

            elif opcode == 0x3:  # --- 0x3 STA dir (RAM[dir] <- AC) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["MAR_IN"] = True
                    desc_micro_op = f"MAR <- Bus <- IR[dir: 0x{self.cpu.operando:02X}]"
                elif t == 4:
                    senales["AC_OUT"] = True
                    senales["MDR_IN"] = True
                    desc_micro_op = "MDR <- Bus <- AC"
                elif t == 5:
                    senales["MEM_WRITE"] = True
                    desc_micro_op = "RAM[MAR] <- MDR"
                    fin_instruccion = True

            elif opcode == 0x4: # --- 0x4 ADD dir (AC <- AC + RAM[dir]) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["MAR_IN"] = True
                    desc_micro_op = f"MAR <- Bus <- IR[dir: 0x{self.cpu.operando:02X}]"
                elif t == 4:
                    senales["MEM_READ"] = True
                    desc_micro_op = "MDR <- RAM[MAR]"
                elif t == 5:
                    senales["MDR_OUT"] = True
                    senales["B_IN"] = True
                    desc_micro_op = "B <- Bus <- MDR"
                elif t == 6:
                    senales["ALU_OP"] = "ADD"
                    senales["ALU_OUT"] = True
                    senales["AC_IN"] = True
                    desc_micro_op = "AC <- Bus <- ALU(AC + B), FLAGS(Z, N, C)"
                    fin_instruccion = True

            elif opcode == 0x5: # --- 0x5 SUB dir (AC <- AC - RAM[dir]) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["MAR_IN"] = True
                    desc_micro_op = f"MAR <- Bus <- IR[dir: 0x{self.cpu.operando:02X}]"
                elif t == 4:
                    senales["MEM_READ"] = True
                    desc_micro_op = "MDR <- RAM[MAR]"
                elif t == 5:
                    senales["MDR_OUT"] = True
                    senales["B_IN"] = True
                    desc_micro_op = "B <- Bus <- MDR"
                elif t == 6:
                    senales["ALU_OP"] = "SUB"
                    senales["ALU_OUT"] = True
                    senales["AC_IN"] = True
                    desc_micro_op = "AC <- Bus <- ALU(AC - B), FLAGS(Z, N, C)"
                    fin_instruccion = True

            elif opcode == 0x6: # --- 0x6 AND dir (AC <- AC & RAM[dir]) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["MAR_IN"] = True
                    desc_micro_op = f"MAR <- Bus <- IR[dir: 0x{self.cpu.operando:02X}]"
                elif t == 4:
                    senales["MEM_READ"] = True
                    desc_micro_op = "MDR <- RAM[MAR]"
                elif t == 5:
                    senales["MDR_OUT"] = True
                    senales["B_IN"] = True
                    desc_micro_op = "B <- Bus <- MDR"
                elif t == 6:
                    senales["ALU_OP"] = "AND"
                    senales["ALU_OUT"] = True
                    senales["AC_IN"] = True
                    desc_micro_op = "AC <- Bus <- ALU(AC & B), FLAGS(Z, N)"
                    fin_instruccion = True

            elif opcode == 0x7: # --- 0x7 JMP dir (Salto incondicional) ---
                if t == 3:
                    senales["IR_DIR_OUT"] = True
                    senales["PC_IN"] = True
                    desc_micro_op = f"PC <- Bus <- IR[dir: 0x{self.cpu.operando:02X}]"
                    fin_instruccion = True

            elif opcode == 0x8: # --- 0x8 JZ dir (Salto condicional si Z == 1) ---
                if t == 3:
                    if self.cpu.alu.z == 1:
                        senales["IR_DIR_OUT"] = True
                        senales["PC_IN"] = True
                        desc_micro_op = f"Salto tomado (Z=1): PC <- Bus <- 0x{self.cpu.operando:02X}"
                    else:
                        desc_micro_op = "Salto no tomado (Z=0)"
                    fin_instruccion = True

            elif opcode == 0x9: # --- 0x9 JN dir (Salto condicional si N == 1) ---
                if t == 3:
                    if self.cpu.alu.n == 1:
                        senales["IR_DIR_OUT"] = True
                        senales["PC_IN"] = True
                        desc_micro_op = f"Salto tomado (N=1): PC <- Bus <- 0x{self.cpu.operando:02X}"
                    else:
                        desc_micro_op = "Salto no tomado (N=0)"
                    fin_instruccion = True

            elif opcode == 0xA: # --- 0xA IN (AC <- INPR) ---
                if t == 3:
                    senales["INPR_OUT"] = True
                    senales["AC_IN"] = True
                    senales["ACTUALIZAR_ZN"] = True
                    desc_micro_op = "AC <- Bus <- INPR, FLAGS(Z, N)"
                    fin_instruccion = True

            elif opcode == 0xB: # --- 0xB OUT (OUTR <- AC) ---
                if t == 3:
                    senales["AC_OUT"] = True
                    senales["OUTR_IN"] = True
                    desc_micro_op = "OUTR <- Bus <- AC"
                    fin_instruccion = True

            elif opcode == 0xF: # --- 0xF HLT (Detener procesador) ---
                if t == 3:
                    senales["HLT"] = True
                    desc_micro_op = "HLT: Reloj detenido"
                    fin_instruccion = True

        salidas_bus = [s for s in ("PC_OUT", "MDR_OUT", "AC_OUT", "ALU_OUT", "IR_DIR_OUT", "INPR_OUT") if senales[s]]
        if len(salidas_bus) > 1:
            raise RuntimeError(f"[ERROR UC]: Conflicto interno: más de una salida activa ({salidas_bus}).")

        return senales, desc_micro_op, fin_instruccion

    # motores de Avance de Reloj (Página 3, Requisito 4)

    def micro_paso(self) -> Dict: #ejecuta un pulso de reljo (un cilco T_i) y retorna el registro de traza generado para este ciclo
        if self.cpu.halted:
            self._fase = "HALT"
            return {
                "ciclo": self.cpu.ciclos_reloj,
                "estado_t": f"T{self._paso_t}",
                "senales": [],
                "micro_op": "SISTEMA DETENIDO (HALT)",
                "fase": "HALT"
            }

        if self._paso_t in (0, 1): # 1: determinacion de fase actual para la GUI
            self._fase = "FETCH"
        elif self._paso_t == 2:
            self._fase = "DECODE"
        else:
            self._fase = "EXECUTE"

        self._ultimo_estado_t_str = f"T{self._paso_t}"
        self._ultima_fase_str = self._fase

        senales, desc_micro_op, fin_instruccion = self.generar_palabra_control() # 2: generar Palabra de Control para este ciclo
        self._senales_activas = senales
        self._micro_op_actual = desc_micro_op

        self.cpu.aplicar_senales(senales) # 3: aplicar las señales físicamente sobre la CPU (RTL)

        senales_nombres = [k for k, v in senales.items() if v and k != "ALU_OP"] # 4: registrar la traza del ciclo
        if senales["ALU_OP"]:
            senales_nombres.append(f"ALU_OP={senales['ALU_OP']}")

        registro_traza = {
            "ciclo": self.cpu.ciclos_reloj,
            "estado_t": f"T{self._paso_t}",
            "senales": senales_nombres,
            "micro_op": desc_micro_op,
            "fase": self._fase
        }
        self._historial_trazas.append(registro_traza)

        if fin_instruccion:
            self.cpu.instrucciones_ejecutadas += 1
            self._paso_t = 0  # reinicia el secuenciador

        if self.cpu.halted:
            self._fase = "HALT"
        elif not fin_instruccion:
            self._paso_t += 1  # siguiente micro-paso (T_i+1)

        return registro_traza

    def paso_instruccion(self) -> int: #ejecuta un ciclo completo fetch-decode-execute hasta terminar la inst actual o llegar a un HLT
        
        #:return: Cantidad de ciclos T consumidos por la instrucción.

        if self.cpu.halted:
            return 0

        ciclos_antes = self.cpu.ciclos_reloj
        pasos_dados = 0

        self.micro_paso()
        pasos_dados += 1

        while self._paso_t != 0 and not self.cpu.halted:
            if pasos_dados > self.LIMITE_PASOS_INSTRUCCION:
                raise RuntimeError(
                    f"[ERROR UC]: Bucle infinito detectado en ejecución. "
                    f"La instrucción superó {self.LIMITE_PASOS_INSTRUCCION} ciclos sin finalizar."
                )
            self.micro_paso()
            pasos_dados += 1

        return self.cpu.ciclos_reloj - ciclos_antes


    # métricas de Rendimiento (CPI) y Exportación

    @property
    def cpi_promedio(self) -> float: #calcula dinamicamente el promedio de ciclos por instruccion (cpi)
        if self.cpu.instrucciones_ejecutadas == 0:
            return 0.0
        return round(self.cpu.ciclos_reloj / self.cpu.instrucciones_ejecutadas, 2)

    @property
    def paso_t(self) -> int:
        return self._paso_t

    @property
    def estado_t_str(self) -> str:
        return self._ultimo_estado_t_str

    @property
    def fase(self) -> str:
        return self._ultima_fase_str

    @property
    def micro_op_actual(self) -> str:
        return self._micro_op_actual

    @property
    def senales_activas(self) -> Dict:
        return self._senales_activas

    @property
    def historial_trazas(self) -> List[Dict]:
        return self._historial_trazas

    def exportar_trazas(self, ruta_archivo: str, formato: str = "txt") -> None: #exporta el visor de trzas cronologico a archivo .txt o .csv
        if not isinstance(ruta_archivo, str) or not ruta_archivo.strip():
            raise ValueError("[ERROR UC]: La ruta del archivo de exportación no es válida.")

        formato_limpio = formato.lower().strip()
        if formato_limpio not in ("txt", "csv"):
            raise ValueError(f"[ERROR UC]: Formato '{formato}' no soportado. Use 'txt' o 'csv'.")

        try:
            with open(ruta_archivo, "w", encoding="utf-8") as f:
                if formato_limpio == "csv":
                    f.write("Ciclo,Estado_T,Fase,Senales_Activas,Micro_Operacion\n")
                    for t in self._historial_trazas:
                        senales_str = ";".join(t["senales"])
                        f.write(f'{t["ciclo"]},{t["estado_t"]},{t["fase"]},"{senales_str}","{t["micro_op"]}"\n')
                else:
                    f.write("=" * 80 + "\n")
                    f.write("VISOR DE TRAZA DE EJECUCIÓN (ARQUITECTURA RTL)\n")
                    f.write(
                        f"Total Ciclos: {self.cpu.ciclos_reloj} | "
                        f"Instrucciones: {self.cpu.instrucciones_ejecutadas} | "
                        f"CPI Promedio: {self.cpi_promedio}\n"
                    )
                    f.write("=" * 80 + "\n")
                    for t in self._historial_trazas:
                        senales_str = ", ".join(t["senales"]) if t["senales"] else "NINGUNA"
                        f.write(
                            f'[Ciclo {t["ciclo"]:04d} | {t["estado_t"]} | {t["fase"]:<7}] '
                            f'{t["micro_op"]:<40} | Señales: [{senales_str}]\n'
                        )
        except OSError as e:
            raise IOError(f"[ERROR UC]: No se pudo escribir en el archivo '{ruta_archivo}': {e}")

    def reiniciar(self) -> None: #restaura la Unidad de Control al estado inicial T0
        self._paso_t = 0
        self._fase = "FETCH"
        self._senales_activas = {}
        self._micro_op_actual = ""
        self._historial_trazas.clear()

    def __repr__(self):
        return (
            f"<UnidadControl | Estado: T{self._paso_t} | Fase: {self._fase} | "
            f"Instrucciones: {self.cpu.instrucciones_ejecutadas} | CPI: {self.cpi_promedio}>"
        )
