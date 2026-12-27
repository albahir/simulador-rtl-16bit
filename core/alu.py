class ALU:
    OPERACIONES_VALIDAS = {"ADD", "SUB", "AND"}
    def __init__(self):
        # Registro de Banderas (FLAGS)
        self._z = 0  # zero: 1 si resultado == 0
        self._n = 0  # negative: 1 si bit 15 == 1
        self._c = 0  # carry/Préstamo: 1 si hubo acarreo o préstamo

        self._resultado = 0x0000  #ultimo resultado calculado (16 bits)

    def ejecutar(self, operacion: str, operando_a: int, operando_b: int = 0) -> int:

        #Ejecuta la operación especificada entre AC (operando_a) y B/TMP (operando_b).
        #Actualiza las banderas correspondientes y retorna el resultado en 16 bits.

        if not isinstance(operacion, str): #validacion de la operacion solicitada
            raise TypeError(f"[ERROR DE ALU]: La operación debe ser un string, no {type(operacion).__name__}.")

        op = operacion.upper().strip()

        if op not in self.OPERACIONES_VALIDAS:
            raise ValueError(
                f"[ERROR DE ALU]: Operación no soportada '{operacion}'. "
                f"Operaciones válidas: {sorted(list(self.OPERACIONES_VALIDAS))}"
        )

        if isinstance(operando_a, bool) or not isinstance(operando_a, int): #validacion de tipos en operando
            raise TypeError(f"[ERROR DE ALU]: El operando A debe ser entero, recibido: {type(operando_a).__name__}.")

        if isinstance(operando_b, bool) or not isinstance(operando_b, int):
            raise TypeError(f"[ERROR DE ALU]: El operando B debe ser entero, recibido: {type(operando_b).__name__}.")

        a = operando_a & 0xFFFF #truncamiento a 16 bits
        b = operando_b & 0xFFFF

        if op == "ADD":
            res_completo = a + b
            self._resultado = res_completo & 0xFFFF
            self._c = 1 if res_completo > 0xFFFF else 0 # Carry = 1 si la suma excede 16 bits
            self._actualizar_zn(self._resultado)

        elif op == "SUB":
            res_completo = a - b
            self._resultado = res_completo & 0xFFFF
            self._c = 1 if a < b else 0  # Carry/Préstamo = 1 si el minuendo es menor al sustraendo (A < B)
            self._actualizar_zn(self._resultado)

        elif op == "AND":
            self._resultado = (a & b) & 0xFFFF
            self._c = 0  # sin acarreo
            self._actualizar_zn(self._resultado)

        else:
            raise ValueError(f"Operación de ALU no reconocida: '{operacion}'")

        return self._resultado

    def actualizar_zn(self, valor: int): #permite actualiza únicamente las banderas z y n (LDA, LDI, IN)
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError(f"[ERROR DE ALU]: El valor a verificar debe ser entero, no {type(valor).__name__}.")
        
        self._actualizar_zn(valor & 0xFFFF)

    def _actualizar_zn(self, valor_16b: int): #Calcula internamente las banderas Zero y Negative para 16 bits
        self._z = 1 if valor_16b == 0 else 0 # Bandera Z: 1 si todos los bits son cero
        
        self._n = 1 if (valor_16b & 0x8000) != 0 else 0 # Bandera N: 1 si el bit 15 (bit de signo en complemento a 2) es 1

    def reiniciar(self): #reinicia la ALU y el registro de banderas al estado inicial
        self._z = 0
        self._n = 0
        self._c = 0
        self._resultado = 0x0000

    # Getters / Propiedades para la Interfaz Gráfica (GUI)

    @property
    def z(self) -> int:
        return self._z

    @property
    def n(self) -> int:
        return self._n

    @property
    def c(self) -> int:
        return self._c

    @property
    def resultado(self) -> int:
        return self._resultado

    @property
    def flags_dict(self) -> dict: #Retorna un diccionario con las banderas para alimentar los widgets de la GUI
        return {"Z": self._z, "N": self._n, "C": self._c}

    def __repr__(self):
        return f"<ALU: Res=0x{self._resultado:04X} | FLAGS [Z={self._z}, N={self._n}, C={self._c}]>"