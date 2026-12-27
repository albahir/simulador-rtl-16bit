from typing import Union, List, Dict

class Memoria: # Mapeo de códigos de operación (Opcode de 4 bits)
    TABLA_OPCODES = {
        0x0: "NOP",
        0x1: "LDA",
        0x2: "LDI",
        0x3: "STA",
        0x4: "ADD",
        0x5: "SUB",
        0x6: "AND",
        0x7: "JMP",
        0x8: "JZ",
        0x9: "JN",
        0xA: "IN",
        0xB: "OUT",
        0xF: "HLT"
    }

    INSTRUCCIONES_SIN_OPERANDO = {"NOP", "IN", "OUT", "HLT"} # Instrucciones que no reciben operando (solo consumen ciclo)

    def __init__(self, tamano: int = 256):
        if isinstance(tamano, bool) or not isinstance(tamano, int) or tamano <= 0: #validacion tamaño de memoria
            raise ValueError("[ERROR MEMORIA]: El tamaño de la memoria debe ser un entero positivo.")
        if tamano <= 0 or tamano > 65536:
            raise ValueError(f"[ERROR MEMORIA]: Tamaño inválido ({tamano}). Debe estar entre 1 y 65536.")           

        self._tamano = tamano
        self._celdas = [0x0000] * self._tamano # 256 palabras de 16 bits inicializadas en 0x0000
        self._ultima_direccion_accedida = 0x00

    def leer(self, direccion: int) -> int: #lee una palabra de 16 bits de la dirección especificada (usada por MAR -> MEM_READ)
        self._validar_direccion(direccion)
        self._ultima_direccion_accedida = direccion
        return self._celdas[direccion]

    def escribir(self, direccion: int, valor: int) -> None: #Escribe una palabra de 16 bits en la dirección especificada (usada por MDR -> MEM_WRITE)
        self._validar_direccion(direccion)

        if isinstance(valor, bool) or not isinstance(valor, int): #validacion del dato a escribir
            raise TypeError(
                f"[ERROR MEMORIA]: El valor a escribir debe ser un entero, no {type(valor).__name__}."
            )

        self._ultima_direccion_accedida = direccion
        self._celdas[direccion] = valor & 0xFFFF # Truncamiento físico estricto a 16 bits

    def cargar_programa(self, codigo: list[int], dir_inicio: int = 0x00) -> None: #carga una lista de palabras de 16 bits (generadas por el mini-ensamblador) en la memoria a partir de dir_inicio
        self._validar_direccion(dir_inicio)

        if not codigo:
            raise ValueError("[ERROR MEMORIA]: El código a cargar no puede estar vacío.")

        if isinstance(codigo, list): # caso 1 carga desde lista de enteros consecutivos
            longitud = len(codigo)
            if dir_inicio + longitud > self._tamano:
                raise OverflowError(
                    f"[ERROR MEMORIA]: El programa ({longitud} palabras) no cabe desde 0x{dir_inicio:02X}. "
                    f"Espacio restante: {self._tamano - dir_inicio} celdas."
                )

            for i, palabra in enumerate(codigo):
                if isinstance(palabra, bool) or not isinstance(palabra, int):
                    raise TypeError(
                        f"[ERROR MEMORIA]: La palabra en posición {i} no es un entero válido ({palabra})."
                    )
                self.escribir(dir_inicio + i, palabra)

        elif isinstance(codigo, dict): # caso 2 carga desde Diccionario {dirección: valor}
            for dir_mem, palabra in codigo.items():
                self._validar_direccion(dir_mem)
                if isinstance(palabra, bool) or not isinstance(palabra, int):
                    raise TypeError(
                        f"[ERROR MEMORIA]: El valor en dirección 0x{dir_mem:02X} no es entero: {palabra}."
                    )
                self.escribir(dir_mem, palabra)

        else:
            raise TypeError(
                f"[ERROR MEMORIA]: 'codigo' debe ser list o dict, recibido: {type(codigo).__name__}."
            )

    def reiniciar(self) -> None: #limpia el contenido de la memoria principal a 0x0000
        self._celdas = [0x0000] * self._tamano
        self._ultima_direccion_accedida = 0x00

    def _validar_direccion(self, direccion: int) -> None: #valida que la direccion sea un entero dentro del rango físico
        if isinstance(direccion, bool) or not isinstance(direccion, int):
            raise TypeError(
                f"[ERROR MEMORIA]: La dirección debe ser un entero, recibido: {type(direccion).__name__}."
            )
        if direccion < 0 or direccion >= self._tamano:
            raise IndexError(
                f"[ERROR MEMORIA]: Dirección 0x{direccion:02X} fuera de rango. "
                f"Límites permitidos: 0x00 a 0x{self._tamano - 1:02X}."
            )

    # Soporte para la Interfaz Gráfica y Desensamblado

    def desensamblar(self, palabra: int) -> str:
        #Traduce una palabra binaria de 16 bits a su mnemónico correspondiente
        #según el formato: Bits [15..12] Opcode, Bits [7..0] Operando.
   
        if isinstance(palabra, bool) or not isinstance(palabra, int):
            return "DAT ???"
        
        palabra_16b = palabra & 0xFFFF
        opcode = (palabra_16b >> 12) & 0x0F
        operando = palabra_16b & 0x00FF

        mnemonico = self.TABLA_OPCODES.get(opcode, None)

        if mnemonico is None: # Opcode no contemplado en el ISA (dato puro o no inicializado)
            return f"DAT 0x{palabra_16b:04X}"

        if mnemonico in self.INSTRUCCIONES_SIN_OPERANDO:
            return mnemonico

        return f"{mnemonico} 0x{operando:02X}"

    def obtener_fila_gui(self, direccion: int) -> dict: #retorna la info formateada en una celda específica, para poblar las filas de la tabla de la gui
        self._validar_direccion(direccion)
        valor = self._celdas[direccion]

        return {
            "dir_hex": f"0x{direccion:02X}",
            "dir_dec": direccion,
            "hex": f"0x{valor:04X}",
            "bin": f"{valor:016b}",
            "dec": valor,
            "asm": self.desensamblar(valor)
        }

    #metodos especiales de python

    def __getitem__(self, direccion: int) -> int: #permite lectura con sintaxis de corchetes: `dato = memoria[0x10]`.
        return self.leer(direccion)

    def __setitem__(self, direccion: int, valor: int) -> None: #permite escritura con sintaxis de corchetes: `memoria[0x10] = dato`
        self.escribir(direccion, valor)

    def __len__(self) -> int:
        return self._tamano

    @property
    def tamano(self) -> int:
        return self._tamano

    @property
    def ultima_direccion_accedida(self) -> int: #ultima direccion leida o escrita para resaltar fila en gui
        return self._ultima_direccion_accedida

    def __repr__(self):
        return (
            f"<Memoria RAM [256x16-bit] | Último acceso: 0x{self._ultima_direccion_accedida:02X}>"
        )