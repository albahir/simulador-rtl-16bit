class ColisionBus(Exception):
    """Excepción lanzada cuando dos componentes intentan escribir 
    en el bus en el mismo ciclo de reloj."""
    pass


class Bus:
    def __init__(self):
        self._dato = 0x0000
        self._origen = None        # Componente que escribió (ej. 'PC', 'AC')
        self._ocupado = False      # bandera de escritura en el ciclo actual

    def escribir(self, valor, origen="DESCONOCIDO"): #Escribe un dato de 16 bits en el bus validando que no haya colisión
        
        if isinstance(valor, bool) or not isinstance(valor, int): #validacion de tipo de datos evitando bools, strings, flaots y none
            raise TypeError(
                f"[ERROR DE BUS]: Se intentó escribir un dato no entero ({type(valor).__name__}) "
                f"desde '{origen}'."
            )

        if not isinstance(origen, str) or not origen.strip():#validación del identificador de origen
            raise ValueError("[ERROR DE BUS]: El componente emisor ('origen') debe ser un string válido.")

        origen_limpio = origen.strip()

        if self._ocupado: #detector de colision, en un ciclo T_i solo puede haber una escritura fisica en el bus
            raise ColisionBus(
                f"[COLISIÓN DE BUS]: Conflicto de contención en el ciclo actual. "
                f"El componente '{origen_limpio}' intentó escribir, pero el bus ya estaba "
                f"ocupado por '{self._origen}'."
            )

        self._dato = valor & 0xFFFF  # truncamiento a 16 bits
        self._origen = origen_limpio
        self._ocupado = True

    def leer(self): #Retorna el dato actual en el bus
        return self._dato

    def reiniciar_ciclo(self): #Libera el bus para el siguiente pulso de reloj (T_i).
        self._dato = 0x0000
        self._origen = None
        self._ocupado = False

    # Getters / Propiedades para la GUI y la consola

    @property
    def dato(self): #valor actual en el bus 
        return self._dato

    @property
    def a_hex(self): #representacion en formato hexadecimal 16 bits
        return f"0x{self._dato:04X}"

    @property
    def a_bin(self): #representacion en formato binario 16 bits
        return f"{self._dato:016b}"

    @property
    def origen(self): #nombre del componente activo que coloco el dato en el bus
        return self._origen

    @property
    def esta_activo(self): #indica si el bus envía datos en el ciclo actual
        return self._ocupado

    def __repr__(self):
        if self._ocupado:
            return f"<Bus: {self.a_hex} (escrito por {self._origen})>"
        return "<Bus: LIBRE (0x0000)>"