import os

RUTA_RAIZ = os.path.dirname(os.path.abspath(__file__))

from core.alu import ALU
from core.bus import Bus, ColisionBus
from core.memory import Memoria
from core.cpu import CPU
from core.control_unit import UnidadControl, OpcodeInvalidoError
from core.assembler import Ensamblador, ErrorEnsamblador


PROGRAMAS = {
    "1": ("Multiplicación (A * B)", os.path.join(RUTA_RAIZ, "programas", "prog1_multiplicacion.asm")),
    "2": ("Serie de Fibonacci (N términos)", os.path.join(RUTA_RAIZ, "programas", "prog2_fibonacci.asm")),
    "3": ("División entera (A / B)", os.path.join(RUTA_RAIZ, "programas", "prog3_division.asm")),
}


def pedir_entero_inpr() -> int:
    while True:
        try:
            valor = int(input("  [PUERTO IN] Ingresa un número entero (0..65535): ").strip())
            if 0 <= valor <= 65535:
                return valor
            print("  Valor fuera de rango (0..65535).")
        except ValueError:
            print("  Entrada inválida. Ingresa un número entero.")


def ejecutar_programa(ruta_asm: str, mostrar_traza: bool = False) -> None:
    bus = Bus()
    alu = ALU()
    memoria = Memoria(tamano=256)
    cpu = CPU(bus=bus, alu=alu, memoria=memoria)
    uc = UnidadControl(cpu=cpu)
    ensamblador = Ensamblador()

    # 1. Ensamblar y cargar en RAM desde 0x00
    codigo_maquina = ensamblador.ensamblar_archivo(ruta_asm)
    memoria.cargar_programa(codigo_maquina, dir_inicio=0x00)
    print(f"\n[OK] Ensamblado y cargado en RAM: {len(codigo_maquina)} palabras (0x00 - 0x{len(codigo_maquina)-1:02X})")

    # 2. Bucle de reloj (ejecución ciclo a ciclo T_i)
    salidas_tty = []
    while not cpu.halted:
        # Si la siguiente micro-operación es T3 de IN (0xA), solicitamos el dato al usuario
        if uc.paso_t == 3 and cpu.opcode == 0xA:
            dato_entrada = pedir_entero_inpr()
            cpu.cargar_inpr(dato_entrada)

        traza = uc.micro_paso()

        if mostrar_traza:
            senales_str = ", ".join(traza["senales"]) if traza["senales"] else "NINGUNA"
            print(
                f"[Ciclo {traza['ciclo']:04d} | {traza['estado_t']} | {traza['fase']:<7}] "
                f"{traza['micro_op']:<40} | Señales: [{senales_str}]"
            )

        # Detectar escritura en puerto de salida (OUTR_IN)
        if "OUTR_IN" in traza["senales"]:
            valor_salida = cpu.leer_outr()
            salidas_tty.append(valor_salida)
            print(f"  >>> [PUERTO OUT / TTY]: {valor_salida} (0x{valor_salida:04X})")

    # 3. Resumen de rendimiento (CPI)
    print("\n" + "=" * 60)
    print("EJECUCIÓN FINALIZADA (HALT)")
    print(f"  Salidas generadas : {salidas_tty}")
    print(f"  Ciclos de reloj   : {cpu.ciclos_reloj}")
    print(f"  Instrucciones     : {cpu.instrucciones_ejecutadas}")
    print(f"  CPI Promedio      : {uc.cpi_promedio:.2f}")
    print("=" * 60)

    # 4. Opción para exportar traza
    exportar = input("¿Deseas exportar la traza a 'traza_ejecucion.txt'? (s/n): ").strip().lower()
    if exportar == "s":
        ruta_salida = os.path.join(RUTA_RAIZ, "traza_ejecucion.txt")
        uc.exportar_trazas(ruta_salida, formato="txt")
        print(f"[OK] Traza guardada en: {ruta_salida}")


def main() -> None:
    print("=== SIMULADOR RTL 16-BIT (PRUEBA EN CONSOLA) ===")
    for clave, (nombre, _) in PROGRAMAS.items():
        print(f"  {clave}. {nombre}")

    opcion = input("\nSelecciona el programa a ejecutar (1/2/3): ").strip()
    if opcion not in PROGRAMAS:
        print("Opción no válida.")
        return

    ver_traza = input("¿Mostrar traza completa ciclo por ciclo en pantalla? (s/n): ").strip().lower() == "s"
    _, ruta_asm = PROGRAMAS[opcion]

    try:
        ejecutar_programa(ruta_asm, mostrar_traza=ver_traza)
    except (ErrorEnsamblador, ColisionBus, OpcodeInvalidoError, RuntimeError) as e:
        print(f"\n[ERROR EN SIMULACIÓN]: {e}")


if __name__ == "__main__":
    main()
