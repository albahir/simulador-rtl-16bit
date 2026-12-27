import os

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSplitter,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from core.alu import ALU
from core.assembler import Ensamblador, ErrorEnsamblador
from core.bus import Bus, ColisionBus
from core.control_unit import OpcodeInvalidoError, UnidadControl
from core.cpu import CPU
from core.memory import Memoria
from gui.datapath_widget import DatapathWidget
from gui.editor_panel import EditorPanel
from gui.io_panel import IOPanel
from gui.panel_card import PanelCard
from gui.ram_panel import RamPanel
from gui.styles import COLORS, STYLESHEET
from gui.trace_panel import TracePanel


class MainWindow(QMainWindow):
    """Ventana principal estilo IDE del Simulador Visual RTL 16-bit."""

    def __init__(self, ruta_raiz: str):
        super().__init__()
        self.ruta_raiz = ruta_raiz
        self.setWindowTitle("Simulador Visual RTL 16-bit — Arquitectura Von Neumann")
        self.resize(1380, 840)
        self.setStyleSheet(STYLESHEET)

        # --- Hardware RTL ---
        self.bus = Bus()
        self.alu = ALU()
        self.memoria = Memoria(tamano=256)
        self.cpu = CPU(bus=self.bus, alu=self.alu, memoria=self.memoria)
        self.uc = UnidadControl(cpu=self.cpu)
        self.ensamblador = Ensamblador()

        # --- Estado de ejecución ---
        self.ejecutando = False
        self.esperando_entrada = False
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._ejecutar_un_micro_paso)

        # --- UI ---
        self._construir_toolbar()
        self._construir_layout()
        self._configurar_atajos()

        self._cargar_programa_predefinido(0)
        self._refrescar_vista_completa()

    def _construir_toolbar(self) -> None:
        tb = QToolBar("Barra Principal")
        tb.setMovable(False)
        self.addToolBar(tb)

        self.combo_programas = QComboBox()
        self.combo_programas.addItems([
            "Prog 1: Multiplicación (A * B)",
            "Prog 2: Fibonacci (N términos)",
            "Prog 3: División (A / B)",
        ])
        self.combo_programas.currentIndexChanged.connect(self._cargar_programa_predefinido)
        tb.addWidget(self.combo_programas)

        btn_abrir = QPushButton("Abrir .asm")
        btn_abrir.clicked.connect(self._abrir_archivo_asm)
        tb.addWidget(btn_abrir)

        btn_ensamblar = QPushButton("Ensamblar (Ctrl+B)")
        btn_ensamblar.setObjectName("btn_primary")
        btn_ensamblar.clicked.connect(self._ensamblar_y_cargar)
        tb.addWidget(btn_ensamblar)

        tb.addSeparator()

        btn_micro = QPushButton("1T (F11)")
        btn_micro.clicked.connect(self._accion_micro_paso)
        tb.addWidget(btn_micro)

        btn_inst = QPushButton("1 Inst (F10)")
        btn_inst.clicked.connect(self._accion_paso_instruccion)
        tb.addWidget(btn_inst)

        self.btn_run = QPushButton("▶ Ejecutar (F5)")
        self.btn_run.setObjectName("btn_run")
        self.btn_run.clicked.connect(self._alternar_ejecucion)
        tb.addWidget(self.btn_run)

        btn_reset = QPushButton("↺ Reset")
        btn_reset.setObjectName("btn_danger")
        btn_reset.clicked.connect(self._reset_hardware)
        tb.addWidget(btn_reset)

        self.combo_hz = QComboBox()
        self.combo_hz.addItems(["1 Hz", "2 Hz", "5 Hz", "10 Hz", "25 Hz", "60 Hz"])
        self.combo_hz.setCurrentText("10 Hz")
        self.combo_hz.currentTextChanged.connect(self._actualizar_intervalo_reloj)
        tb.addWidget(self.combo_hz)

        tb.addSeparator()

        self.lbl_estado_rtl = QLabel("  FETCH · T0  ")
        tb.addWidget(self.lbl_estado_rtl)

        self.lbl_metricas = QLabel("Ciclos: 0   |   Inst: 0   |   CPI: 0.00")
        self.lbl_metricas.setStyleSheet(
            f"color: {COLORS['text_primary']}; font-family: Consolas, monospace; "
            f"font-size: 12px; font-weight: 700; padding: 0 8px; background: transparent;"
        )
        tb.addWidget(self.lbl_metricas)

    def _construir_layout(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        main_lay = QVBoxLayout(central)
        main_lay.setContentsMargins(8, 8, 8, 6)
        main_lay.setSpacing(6)

        split_v = QSplitter(Qt.Vertical)
        main_lay.addWidget(split_v, 1)

        # Paneles modulares
        self.editor_panel = EditorPanel()
        self.datapath = DatapathWidget()
        self.ram_panel = RamPanel()
        self.io_panel = IOPanel()
        self.trace_panel = TracePanel()

        self.io_panel.dato_encolado.connect(self._on_dato_encolado)
        self.trace_panel.exportar_solicitado.connect(self._exportar_traza)

        # Zona Superior
        split_top = QSplitter(Qt.Horizontal)
        split_top.addWidget(PanelCard("1. CÓDIGO MINI-ENSAMBLADOR (.ASM)", self.editor_panel))
        split_top.addWidget(PanelCard("2. RUTA DE DATOS RTL (CPU + BUS)", self.datapath))
        split_top.addWidget(PanelCard("3. MEMORIA PRINCIPAL (RAM 256 × 16-BIT)", self.ram_panel))
        split_top.setSizes([300, 620, 420])

        # Zona Inferior
        split_bot = QSplitter(Qt.Horizontal)
        split_bot.addWidget(PanelCard("4. ENTRADA / SALIDA (INPR / OUTR)", self.io_panel))
        split_bot.addWidget(
            PanelCard(
                "5. TRAZA DE EJECUCIÓN EN VIVO",
                self.trace_panel,
                header_extra=self.trace_panel.crear_botones_exportacion(),
            )
        )
        split_bot.setSizes([460, 880])

        split_v.addWidget(split_top)
        split_v.addWidget(split_bot)
        split_v.setSizes([560, 230])

        self.statusBar().showMessage("Sistema listo en T0. Ensambla un programa para comenzar.")

    def _configurar_atajos(self) -> None:
        QShortcut(QKeySequence("Ctrl+B"), self, activated=self._ensamblar_y_cargar)
        QShortcut(QKeySequence("F11"), self, activated=self._accion_micro_paso)
        QShortcut(QKeySequence("F10"), self, activated=self._accion_paso_instruccion)
        QShortcut(QKeySequence("F5"), self, activated=self._alternar_ejecucion)

    # =========================================================================
    # ENSAMBLADOR Y ARCHIVOS
    # =========================================================================

    def _cargar_programa_predefinido(self, indice: int) -> None:
        nombres = ["prog1_multiplicacion.asm", "prog2_fibonacci.asm", "prog3_division.asm"]
        ruta = os.path.join(self.ruta_raiz, "programas", nombres[indice])
        if os.path.exists(ruta):
            with open(ruta, "r", encoding="utf-8") as f:
                self.editor_panel.establecer_codigo(f.read())
            self._ensamblar_y_cargar()

    def _abrir_archivo_asm(self) -> None:
        ruta, _ = QFileDialog.getOpenFileName(
            self, "Abrir programa ensamblador", os.path.join(self.ruta_raiz, "programas"), "Ensamblador (*.asm);;Todos (*.*)"
        )
        if ruta:
            with open(ruta, "r", encoding="utf-8") as f:
                self.editor_panel.establecer_codigo(f.read())
            self._ensamblar_y_cargar()

    def _ensamblar_y_cargar(self) -> None:
        self._detener_reloj()
        try:
            palabras = self.ensamblador.ensamblar_texto(self.editor_panel.obtener_codigo())
        except ErrorEnsamblador as e:
            self.editor_panel.mostrar_error(str(e))
            self.statusBar().showMessage(f"Error de ensamblado: {e}")
            return

        self.memoria.reiniciar()
        self.memoria.cargar_programa(palabras, dir_inicio=0x00)
        self._reset_solo_cpu()

        msg = f"Ensamblado OK: {len(palabras)} palabras cargadas (0x00 – 0x{len(palabras)-1:02X})."
        self.editor_panel.mostrar_exito(msg)
        self.statusBar().showMessage(msg)
        self._refrescar_vista_completa()

    # =========================================================================
    # MOTOR DE RELOJ Y EJECUCIÓN RTL
    # =========================================================================

    def _on_dato_encolado(self) -> None:
        if self.esperando_entrada:
            self.esperando_entrada = False
            self.statusBar().showMessage("Dato recibido en INPR. Puedes continuar la ejecución.")

    def _preparar_entrada_si_requerida(self) -> bool:
        if self.uc.paso_t == 3 and self.cpu.opcode == 0xA:
            valor = self.io_panel.consumir_entrada()
            if valor is None:
                self._detener_reloj()
                self.esperando_entrada = True
                self.io_panel.resaltar_espera_entrada()
                self.statusBar().showMessage(
                    "Instrucción IN esperando dato: ingresa un entero en 'Puerto IN' y presiona Enter."
                )
                return False
            self.cpu.cargar_inpr(valor)
        return True

    def _ejecutar_un_micro_paso(self) -> bool:
        if self.cpu.halted:
            self._detener_reloj()
            return False

        if not self._preparar_entrada_si_requerida():
            return False

        try:
            traza = self.uc.micro_paso()
        except (ColisionBus, OpcodeInvalidoError, RuntimeError) as e:
            self._detener_reloj()
            QMessageBox.critical(self, "Excepción de Hardware RTL", str(e))
            return False

        self.trace_panel.agregar_traza(traza)

        if "OUTR_IN" in traza["senales"]:
            self.io_panel.registrar_salida(traza["ciclo"], self.cpu.leer_outr())

        if self.cpu.halted:
            self._detener_reloj()
            self.statusBar().showMessage(
                f"Ejecución finalizada (HALT) · Ciclos: {self.cpu.ciclos_reloj} · "
                f"Instrucciones: {self.cpu.instrucciones_ejecutadas} · CPI: {self.uc.cpi_promedio:.2f}"
            )

        self._refrescar_vista_completa()
        return True

    def _accion_micro_paso(self) -> None:
        self._detener_reloj()
        self._ejecutar_un_micro_paso()

    def _accion_paso_instruccion(self) -> None:
        self._detener_reloj()
        if self.cpu.halted or not self._ejecutar_un_micro_paso():
            return
        while self.uc.paso_t != 0 and not self.cpu.halted:
            if not self._ejecutar_un_micro_paso():
                break

    def _alternar_ejecucion(self) -> None:
        if self.ejecutando:
            self._detener_reloj()
        elif not self.cpu.halted:
            self.ejecutando = True
            self.btn_run.setText("⏸ Pausar (F5)")
            self._actualizar_intervalo_reloj(self.combo_hz.currentText())
            self.timer.start()

    def _detener_reloj(self) -> None:
        self.ejecutando = False
        self.timer.stop()
        self.btn_run.setText("▶ Ejecutar (F5)")

    def _actualizar_intervalo_reloj(self, texto_hz: str) -> None:
        hz = int(texto_hz.split()[0])
        self.timer.setInterval(max(15, int(1000 / hz)))

    def _reset_solo_cpu(self) -> None:
        self._detener_reloj()
        self.esperando_entrada = False
        self.cpu.reiniciar()
        self.uc.reiniciar()
        self.trace_panel.limpiar()
        self.io_panel.limpiar_salidas()

    def _reset_hardware(self) -> None:
        self._reset_solo_cpu()
        self.io_panel.limpiar_todo()
        self.statusBar().showMessage("Hardware reiniciado en T0 (RAM conservada).")
        self._refrescar_vista_completa()

    # =========================================================================
    # REFRESCO VISUAL Y EXPORTACIÓN
    # =========================================================================

    def _refrescar_vista_completa(self) -> None:
        self.datapath.actualizar_estado(
            registros=self.cpu.obtener_estado_registros(),
            flags=self.alu.flags_dict,
            bus_activo=self.bus.esta_activo,
            bus_hex=self.bus.a_hex,
            bus_origen=self.bus.origen,
            senales=self.uc.senales_activas,
            micro_op=self.uc.micro_op_actual,
            fase=self.uc.fase,
            estado_t=self.uc.estado_t_str,
        )
        self.ram_panel.refrescar(self.memoria, self.cpu.pc.valor, self.cpu.mar.valor, self.cpu.ciclos_reloj)

        fase = self.uc.fase
        self.lbl_estado_rtl.setText(f"  {fase} · {self.uc.estado_t_str}  ")
        bg = COLORS["accent_error"] if fase == "HALT" else (
            COLORS["accent_amber"] if fase == "EXECUTE" else COLORS["accent_blue"]
        )
        self.lbl_estado_rtl.setStyleSheet(
            f"background-color: {bg}; color: #FFFFFF; border: none; border-radius: 10px; "
            f"font-family: Consolas, monospace; font-weight: bold; padding: 3px 10px;"
        )
        self.lbl_metricas.setText(
            f"Ciclos: {self.cpu.ciclos_reloj}   |   Inst: {self.cpu.instrucciones_ejecutadas}   |   "
            f"CPI: {self.uc.cpi_promedio:.2f}"
        )

    def _exportar_traza(self, formato: str) -> None:
        if not self.uc.historial_trazas:
            QMessageBox.information(self, "Sin trazas", "Ejecuta al menos un ciclo antes de exportar.")
            return
        filtro = "Texto (*.txt)" if formato == "txt" else "CSV (*.csv)"
        ruta, _ = QFileDialog.getSaveFileName(
            self, f"Exportar traza ({formato.upper()})", os.path.join(self.ruta_raiz, f"traza_rtl.{formato}"), filtro
        )
        if ruta:
            self.uc.exportar_trazas(ruta, formato=formato)
            self.statusBar().showMessage(f"Traza exportada correctamente en: {ruta}")
