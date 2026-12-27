from typing import Dict, List, Tuple


class ErrorEnsamblador(Exception):
    """Excepción lanzada ante errores de sintaxis, etiquetas o rango en código .asm."""
    pass


class Ensamblador:
    """Mini-ensamblador de dos pasadas para la arquitectura Von Neumann de 16 bits."""

    OPCODES: Dict[str, int] = {
        "NOP": 0x0,
        "LDA": 0x1,
        "LDI": 0x2,
        "STA": 0x3,
        "ADD": 0x4,
        "SUB": 0x5,
        "AND": 0x6,
        "JMP": 0x7,
        "JZ":  0x8,
        "JN":  0x9,
        "IN":  0xA,
        "OUT": 0xB,
        "HLT": 0xF,
    }

    SIN_OPERANDO = {"NOP", "IN", "OUT", "HLT"}
    CON_OPERANDO = {"LDA", "LDI", "STA", "ADD", "SUB", "AND", "JMP", "JZ", "JN"}
    MAX_PALABRAS = 256

    def __init__(self):
        self.tabla_simbolos: Dict[str, int] = {}

    @staticmethod
    def _parsear_entero(token: str) -> int:
        """Convierte un literal decimal o hexadecimal (0x..) a entero."""
        return int(token, 0)

    def _es_entero(self, token: str) -> bool:
        try:
            self._parsear_entero(token)
            return True
        except ValueError:
            return False

    def ensamblar_texto(self, codigo_fuente: str) -> List[int]:
        """Traduce texto ensamblador a una lista de palabras de 16 bits desde 0x00."""
        if not isinstance(codigo_fuente, str):
            raise TypeError("[ERROR ENSAMBLADOR]: El código fuente debe ser una cadena de texto.")

        self.tabla_simbolos = {}
        instrucciones_limpias: List[Tuple[int, List[str]]] = []
        direccion_actual = 0

        # --- PASADA 1: Limpiar comentarios, registrar etiquetas y asignar direcciones ---
        for num_linea, linea_cruda in enumerate(codigo_fuente.splitlines(), start=1):
            sin_comentario = linea_cruda.split(";", 1)[0].strip()
            if not sin_comentario:
                continue

            # Extraer etiqueta si existe (ej. "LOOP: LDA B" o "UNO: 0" o "LOOP:")
            if ":" in sin_comentario:
                partes = sin_comentario.split(":", 1)
                etiqueta = partes[0].strip().upper()
                resto = partes[1].strip()

                if not etiqueta or not etiqueta.replace("_", "").isalnum() or etiqueta[0].isdigit():
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: Etiqueta inválida '{etiqueta}'."
                    )
                if etiqueta in self.OPCODES:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: La etiqueta '{etiqueta}' no puede llamarse igual que una instrucción."
                    )
                if etiqueta in self.tabla_simbolos:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: Etiqueta duplicada '{etiqueta}'."
                    )

                self.tabla_simbolos[etiqueta] = direccion_actual
                sin_comentario = resto

            if not sin_comentario:
                # La línea solo contenía la etiqueta; la siguiente instrucción usará esta dirección
                continue

            tokens = sin_comentario.split()
            instrucciones_limpias.append((num_linea, tokens))
            direccion_actual += 1

            if direccion_actual > self.MAX_PALABRAS:
                raise ErrorEnsamblador(
                    f"Línea {num_linea}: El programa excede el límite de {self.MAX_PALABRAS} palabras de RAM."
                )

        if not instrucciones_limpias:
            raise ErrorEnsamblador("El código fuente no contiene instrucciones ni datos.")

        # --- PASADA 2: Codificar instrucciones y datos a palabras de 16 bits ---
        codigo_maquina: List[int] = []

        for num_linea, tokens in instrucciones_limpias:
            primero = tokens[0].upper()

            # Caso 1: Dato numérico en zona de datos (ej. "UNO: 0" -> tokens = ["0"])
            if self._es_entero(primero):
                if len(tokens) != 1:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: Sintaxis inválida en declaración de dato: '{' '.join(tokens)}'."
                    )
                valor = self._parsear_entero(primero)
                if valor < -32768 or valor > 65535:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: Dato fuera de rango de 16 bits ({valor})."
                    )
                codigo_maquina.append(valor & 0xFFFF)
                continue

            # Caso 2: Instrucción del ISA
            if primero not in self.OPCODES:
                raise ErrorEnsamblador(
                    f"Línea {num_linea}: Instrucción desconocida '{tokens[0]}'."
                )

            opcode = self.OPCODES[primero]

            if primero in self.SIN_OPERANDO:
                if len(tokens) != 1:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: La instrucción '{primero}' no acepta operandos."
                    )
                palabra = (opcode << 12) & 0xFFFF
                codigo_maquina.append(palabra)

            elif primero in self.CON_OPERANDO:
                if len(tokens) != 2:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: La instrucción '{primero}' requiere exactamente 1 operando."
                    )

                op_token = tokens[1].upper()
                if op_token in self.tabla_simbolos:
                    operando = self.tabla_simbolos[op_token]
                elif self._es_entero(op_token):
                    operando = self._parsear_entero(op_token)
                else:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: Etiqueta o valor no definido '{tokens[1]}'."
                    )

                if operando < 0 or operando > 255:
                    raise ErrorEnsamblador(
                        f"Línea {num_linea}: Operando '{tokens[1]}' ({operando}) fuera de rango (0..255)."
                    )

                palabra = ((opcode << 12) | (operando & 0x00FF)) & 0xFFFF
                codigo_maquina.append(palabra)

        return codigo_maquina

    def ensamblar_archivo(self, ruta_archivo: str) -> List[int]:
        """Lee un archivo .asm desde disco y retorna su lista de palabras de 16 bits."""
        try:
            with open(ruta_archivo, "r", encoding="utf-8") as f:
                contenido = f.read()
        except OSError as e:
            raise ErrorEnsamblador(f"No se pudo abrir el archivo '{ruta_archivo}': {e}")
        return self.ensamblar_texto(contenido)
