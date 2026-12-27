from collections import deque
from typing import Deque, Optional

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from gui.seven_segment import SevenSegmentDisplay
from gui.styles import COLORS


class IOPanel(QWidget):
    """Panel 4: Dispositivos de Entrada/Salida (INPR FIFO, Display 7-Seg y TTY)."""

    dato_encolado = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.cola_entrada: Deque[int] = deque()

        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 8, 10, 8)
        lay.setSpacing(8)

        # Fila Puerto IN
        in_row = QHBoxLayout()
        lbl_in = QLabel("Puerto IN:")
        lbl_in.setStyleSheet(f"color: {COLORS['text_primary']}; font-weight: 700; background: transparent;")
        self.input_inpr = QLineEdit()
        self.input_inpr.setPlaceholderText("Ej: 4, 3 (enteros separados por coma)")
        self.input_inpr.returnPressed.connect(self._cargar_cola)
        self.btn_encolar = QPushButton("Encolar")
        self.btn_encolar.clicked.connect(self._cargar_cola)
        in_row.addWidget(lbl_in)
        in_row.addWidget(self.input_inpr, 1)
        in_row.addWidget(self.btn_encolar)
        lay.addLayout(in_row)

        self.lbl_fifo = QLabel("Cola FIFO pendiente: [vacía]")
        self.lbl_fifo.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-family: Consolas, monospace; "
            f"font-size: 11px; font-weight: 600; background: transparent;"
        )
        lay.addWidget(self.lbl_fifo)

        # Fila Puerto OUT
        out_row = QHBoxLayout()
        out_row.setSpacing(10)

        seg_col = QVBoxLayout()
        lbl_seg = QLabel("DISPLAY OUTR")
        lbl_seg.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; font-weight: 700; background: transparent;")
        self.display_7seg = SevenSegmentDisplay(num_digitos=5)
        seg_col.addWidget(lbl_seg)
        seg_col.addWidget(self.display_7seg)
        seg_col.addStretch()
        out_row.addLayout(seg_col)

        tty_col = QVBoxLayout()
        lbl_tty = QLabel("CONSOLA TTY (SALIDAS)")
        lbl_tty.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 10px; font-weight: 700; background: transparent;")
        self.consola_tty = QPlainTextEdit()
        self.consola_tty.setReadOnly(True)
        self.consola_tty.setMaximumHeight(85)
        self.consola_tty.setStyleSheet(
            f"background-color: #FFFFFF; color: {COLORS['text_primary']}; "
            f"border: 1px solid {COLORS['border']}; border-radius: 4px; padding: 4px; font-size: 12px;"
        )
        tty_col.addWidget(lbl_tty)
        tty_col.addWidget(self.consola_tty, 1)
        out_row.addLayout(tty_col, 1)

        lay.addLayout(out_row, 1)

    def _cargar_cola(self) -> None:
        texto = self.input_inpr.text().strip()
        if not texto:
            return
        try:
            valores = [int(x.strip(), 0) for x in texto.split(",") if x.strip()]
            for v in valores:
                if v < 0 or v > 65535:
                    raise ValueError(f"Valor {v} fuera de rango (0..65535).")
                self.cola_entrada.append(v)
        except ValueError as e:
            QMessageBox.warning(self, "Dato inválido en Puerto IN", str(e))
            return

        self.input_inpr.clear()
        self.input_inpr.setStyleSheet("")
        self._actualizar_label_fifo()
        self.dato_encolado.emit()

    def _actualizar_label_fifo(self) -> None:
        if self.cola_entrada:
            cola_str = ", ".join(str(v) for v in self.cola_entrada)
            self.lbl_fifo.setText(f"Cola FIFO pendiente: [{cola_str}]")
        else:
            self.lbl_fifo.setText("Cola FIFO pendiente: [vacía]")

    def consumir_entrada(self) -> Optional[int]:
        if not self.cola_entrada:
            return None
        valor = self.cola_entrada.popleft()
        self._actualizar_label_fifo()
        return valor

    def resaltar_espera_entrada(self) -> None:
        self.input_inpr.setStyleSheet(f"border: 2px solid {COLORS['accent_amber']};")
        self.input_inpr.setFocus()

    def registrar_salida(self, ciclo: int, valor: int) -> None:
        self.display_7seg.set_valor(valor)
        self.consola_tty.appendPlainText(f"[Ciclo {ciclo:04d}] OUT -> {valor}  (0x{valor:04X})")

    def limpiar_salidas(self) -> None:
        self.consola_tty.clear()
        self.display_7seg.set_valor(0)
        self.input_inpr.setStyleSheet("")

    def limpiar_todo(self) -> None:
        self.limpiar_salidas()
        self.cola_entrada.clear()
        self._actualizar_label_fifo()
