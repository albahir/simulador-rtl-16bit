from bus import Bus, ColisionBus
from alu import ALU


class Registro: #representa un registro físico de hardware con un ancho de palabra definido

    def __init__(self, nombre: str, bits: int = 16):
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError("[ERROR DE REGISTRO]: El nombre debe ser una cadena válida.")
        if bits not in (8, 16):
            raise ValueError(f"[ERROR DE REGISTRO]: Ancho de bits no permitido: {bits}. Debe ser 8 o 16.")

        self.nombre = nombre.strip().upper()
        self.bits = bits
        self.mascara = (1 << bits) - 1
        self._valor = 0

    def cargar(self, valor: int) -> None: #carga un valor en el registro aplicando la máscara física de bits
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError(
                f"[ERROR DE REGISTRO '{self.nombre}']: El valor a cargar debe ser entero, no {type(valor).__name__}."
            )
        self._valor = valor & self.mascara

    def leer(self) -> int: #retorna el contenido almacenado en el registro
        return self._valor

    def incrementar(self, paso: int = 1) -> None: #incrementa el valor del registro
        if isinstance(paso, bool) or not isinstance(paso, int):
            raise TypeError("[ERROR DE REGISTRO]: El paso de incremento debe ser entero.")
        self._valor = (self._valor + paso) & self.mascara

    def reiniciar(self) -> None: #restaura el registro a cero
        self._valor = 0

    @property
    def valor(self) -> int:
        return self._valor

    @property
    def a_hex(self) -> str:
        formato = f"0x{{:0{self.bits // 4}X}}"
        return formato.format(self._valor)

    @property
    def a_bin(self) -> str:
        formato = f"{{:0{self.bits}b}}"
        return formato.format(self._valor)

    @property
    def a_dec(self) -> int:
        return self._valor

    def __repr__(self):
        return f"<{self.nombre} ({self.bits}-bit): {self.a_hex} ({self._valor})>"


class CPU: #ruta de datos de la CPU, contiene los registros, la alu, referencias al bus y la memoria principal

    SEÑALES_PERMITIDAS = {
        # Salidas al Bus (Tri-state buffers)
        "PC_OUT", "MDR_OUT", "AC_OUT", "ALU_OUT", "IR_DIR_OUT", "INPR_OUT",
        # Entradas desde el Bus (Latches)
        "MAR_IN", "MDR_IN", "IR_IN", "PC_IN", "AC_IN", "B_IN", "OUTR_IN",
        # Memoria Principal
        "MEM_READ", "MEM_WRITE",
        # Operaciones internas
        "ALU_OP", "ACTUALIZAR_ZN", "PC_INC", "HLT"
    }

    def __init__(self, bus: Bus, alu: ALU, memoria=None):
        if not isinstance(bus, Bus):
            raise TypeError("[ERROR CPU]: 'bus' debe ser una instancia de la clase Bus.")
        if not isinstance(alu, ALU):
            raise TypeError("[ERROR CPU]: 'alu' debe ser una instancia de la clase ALU.")

        self.bus = bus
        self.alu = alu
        self.memoria = None

        if memoria is not None:
            self.conectar_memoria(memoria)

        #registros de la CPU
        self.pc = Registro("PC", bits=8)        # Program Counter (8 bits)
        self.mar = Registro("MAR", bits=8)      # Memory Address Register (8 bits)
        self.mdr = Registro("MDR", bits=16)     # Memory Data Register (16 bits)
        self.ir = Registro("IR", bits=16)       # Instruction Register (16 bits)
        self.ac = Registro("AC", bits=16)       # Acumulador (16 bits)
        self.b = Registro("B", bits=16)         # Registro Temporal para la ALU (16 bits)
        self.inpr = Registro("INPR", bits=16)   # Puerto de Entrada (16 bits)
        self.outr = Registro("OUTR", bits=16)   # Puerto de Salida (16 bits)

        # Estado del sistema
        self.halted = False
        self.ciclos_reloj = 0
        self.instrucciones_ejecutadas = 0

    def conectar_memoria(self, memoria) -> None: #conecta la memoria principal a la cpu si no se pasó en el constructor
        if not hasattr(memoria, "leer") or not callable(getattr(memoria, "leer")):
            raise AttributeError("[ERROR CPU]: El objeto de memoria debe implementar el método callable 'leer()'.")
        if not hasattr(memoria, "escribir") or not callable(getattr(memoria, "escribir")):
            raise AttributeError("[ERROR CPU]: El objeto de memoria debe implementar el método callable 'escribir()'.")        
        self.memoria = memoria

    # Decodificación del Registro de Instrucción (IR)
    @property
    def opcode(self) -> int: # Bits [15..12]: Código de Operación (4 bits)
        return (self.ir.valor >> 12) & 0x0F

    @property
    def modo(self) -> int: # Bits [11..8]: Modo de direccionamiento / Reservados (4 bits)
        return (self.ir.valor >> 8) & 0x0F

    @property
    def operando(self) -> int: # Bits [7..0]: Dirección de memoria (0..255) o valor inmediato (0..255)
        return self.ir.valor & 0x00FF

    #gestion puertos E/S

    def cargar_inpr(self, valor: int) -> None: #Permite a la GUI o al usuario cargar un valor en el registro de entrada
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError("[ERROR CPU]: El dato para INPR debe ser un entero.")
        self.inpr.cargar(valor)

    def leer_outr(self) -> int: #retorna el dato actual del registro de salida para display 
        return self.outr.leer()

    def aplicar_senales(self, senales: dict) -> None: # Ejecución Regida por Señales (Micro-paso T_i)

        #Ejecuta el comportamiento del hardware ante la Palabra de Control activa en el ciclo T_i.
        #Sigue la secuencia física RTL:
        #1. Limpieza de líneas del Bus para el pulso actual.
        #2. Habilitación de salidas al Bus (Tri-state buffers activados).
        #3. Acceso a Memoria Principal (Lectura/Escritura).
        #4. Carga de registros desde el Bus (Clock Latch).
        #5. Operaciones de la ALU y actualización de banderas.
        #6. Operaciones auxiliares (Incrementos y detención).

        if self.halted: #validacion cpu detenida
            raise RuntimeError(
                "[ERROR CPU]: La CPU se encuentra detenida (HALT). "
                "Debe reiniciar la máquina para procesar nuevas señales."
            )
        
        if not isinstance(senales, dict): #validacion diccionario de señales
            raise TypeError(f"[ERROR CPU]: 'senales' debe ser un diccionario, no {type(senales).__name__}.")

        claves_invalidas = set(senales.keys()) - self.SEÑALES_PERMITIDAS #validacion claves desconocidas
        if claves_invalidas:
            raise ValueError(f"[ERROR CPU]: Señales de control no reconocidas en el hardware: {claves_invalidas}")

        for clave, valor in senales.items(): #validacion señales booleanas
            if clave != "ALU_OP":
                if not isinstance(valor, bool):
                    raise TypeError(
                        f"[ERROR CPU]: La señal '{clave}' debe tener un valor booleano (True/False), recibido: {valor}"
                    )

        if senales.get("MEM_READ", False) and senales.get("MEM_WRITE", False): #validacion de conflicto en memoria ram
            raise RuntimeError("[ERROR CPU]: Conflicto de bus de memoria: MEM_READ y MEM_WRITE activadas simultáneamente.")
        
        #limpieza del bus para este ciclo de reloj
        self.bus.reiniciar_ciclo()

        #Salidas al Bus (Solo una puede activarse; si hay más, Bus lanza ColisionBus)
        if senales.get("PC_OUT", False):
            self.bus.escribir(self.pc.leer(), origen="PC")

        if senales.get("MDR_OUT", False):
            self.bus.escribir(self.mdr.leer(), origen="MDR")

        if senales.get("AC_OUT", False):
            self.bus.escribir(self.ac.leer(), origen="AC")

        if senales.get("ALU_OUT", False):
            self.bus.escribir(self.alu.resultado, origen="ALU")

        if senales.get("IR_DIR_OUT", False): # Deposita el operando de 8 bits en el bus (para direcciones o inmediatos)
            self.bus.escribir(self.operando, origen="IR")

        if senales.get("INPR_OUT", False):
            self.bus.escribir(self.inpr.leer(), origen="INPR")

        #operaciones de memoria principal (requiere mar y mdr estables)
        if senales.get("MEM_READ", False):
            if self.memoria is None:
                raise RuntimeError("[ERROR CPU]: Se intentó MEM_READ pero no hay memoria conectada.")
            # La memoria lee en la dirección indicada por MAR y coloca el dato en MDR
            dato_leido = self.memoria.leer(self.mar.leer())
            self.mdr.cargar(dato_leido)

        if senales.get("MEM_WRITE", False):
            if self.memoria is None:
                raise RuntimeError("[ERROR CPU]: Se intentó MEM_WRITE pero no hay memoria conectada.")
            # La memoria escribe el contenido de MDR en la dirección de MAR
            self.memoria.escribir(self.mar.leer(), self.mdr.leer())

        # captura en Registros desde el Bus (Latching)
        if senales.get("MAR_IN", False):
            self.mar.cargar(self.bus.leer())

        if senales.get("MDR_IN", False):
            self.mdr.cargar(self.bus.leer())

        if senales.get("IR_IN", False):
            self.ir.cargar(self.bus.leer())

        if senales.get("PC_IN", False):
            self.pc.cargar(self.bus.leer())

        if senales.get("AC_IN", False):
            self.ac.cargar(self.bus.leer())

        if senales.get("B_IN", False):
            self.b.cargar(self.bus.leer())

        if senales.get("OUTR_IN", False):
            self.outr.cargar(self.bus.leer())

        #operación en la ALU
        op_alu = senales.get("ALU_OP", None)
        if op_alu is not None:
            if not isinstance(op_alu,str):
                raise TypeError(f"[ERROR CPU]: ALU_OP debe ser un string, recibido: {type(op_alu).__name__}.")               
            self.alu.ejecutar(op_alu, self.ac.leer(), self.b.leer())

        #actualización de banderas Z y N para instrucciones de transferencia directa (LDA, LDI, IN)
        if senales.get("ACTUALIZAR_ZN", False):
            self.alu.actualizar_zn(self.ac.leer())

        #operaciones auxiliares
        if senales.get("PC_INC", False):
            self.pc.incrementar()

        if senales.get("HLT", False):
            self.halted = True

        self.ciclos_reloj += 1

    def reiniciar(self) -> None: #restaura la cpu a su estado inicial de hardware
        self.pc.reiniciar()
        self.mar.reiniciar()
        self.mdr.reiniciar()
        self.ir.reiniciar()
        self.ac.reiniciar()
        self.b.reiniciar()
        self.inpr.reiniciar()
        self.outr.reiniciar()
        self.alu.reiniciar()
        self.bus.reiniciar_ciclo()
        self.halted = False
        self.ciclos_reloj = 0
        self.instrucciones_ejecutadas = 0

    def obtener_estado_registros(self) -> dict: #retorna el estado de todos los registros formateado para la GUI
        return {
            "PC": {"hex": self.pc.a_hex, "bin": self.pc.a_bin, "dec": self.pc.a_dec},
            "MAR": {"hex": self.mar.a_hex, "bin": self.mar.a_bin, "dec": self.mar.a_dec},
            "MDR": {"hex": self.mdr.a_hex, "bin": self.mdr.a_bin, "dec": self.mdr.a_dec},
            "IR": {"hex": self.ir.a_hex, "bin": self.ir.a_bin, "dec": self.ir.a_dec},
            "AC": {"hex": self.ac.a_hex, "bin": self.ac.a_bin, "dec": self.ac.a_dec},
            "B": {"hex": self.b.a_hex, "bin": self.b.a_bin, "dec": self.b.a_dec},
            "INPR": {"hex": self.inpr.a_hex, "bin": self.inpr.a_bin, "dec": self.inpr.a_dec},
            "OUTR": {"hex": self.outr.a_hex, "bin": self.outr.a_bin, "dec": self.outr.a_dec},
        }

    def __repr__(self):
        return (
            f"<CPU [PC={self.pc.a_hex}, AC={self.ac.a_hex}, IR={self.ir.a_hex}] "
            f"Ciclos={self.ciclos_reloj} Halted={self.halted}>"
        )