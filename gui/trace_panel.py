from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHBoxLayout, QHeaderView, QPushButton, QTableWidget, QTableWidgetItem, QWidget
from gui.styles import COLORS


class TracePanel(QTableWidget):
    """Panel 5: Visor de Traza RTL en vivo."""

    exportar_solicitado = Signal(str)

    def __init__(self, parent=None):
        super().__init__(0, 5, parent)
        self.setHorizontalHeaderLabels(["Ciclo", "T", "Fase", "Micro-operación RTL", "Señales Activas"])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionBehavior(QTableWidget.SelectRows)

        hdr = self.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Fixed)
        hdr.setSectionResizeMode(1, QHeaderView.Fixed)
        hdr.setSectionResizeMode(2, QHeaderView.Fixed)
        hdr.setSectionResizeMode(3, QHeaderView.Stretch)
        hdr.setSectionResizeMode(4, QHeaderView.Stretch)
        self.setColumnWidth(0, 54)
        self.setColumnWidth(1, 36)
        self.setColumnWidth(2, 74)

    def crear_botones_exportacion(self) -> QWidget:
        cont = QWidget()
        cont.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(cont)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(6)

        for fmt in ("txt", "csv"):
            btn = QPushButton(f"Exportar {fmt.upper()}")
            btn.setStyleSheet("padding: 2px 8px; font-size: 11px;")
            btn.clicked.connect(lambda _=False, f=fmt: self.exportar_solicitado.emit(f))
            lay.addWidget(btn)
        return cont

    def agregar_traza(self, traza: dict) -> None:
        row = self.rowCount()
        self.insertRow(row)

        senales_str = ", ".join(traza["senales"]) if traza["senales"] else "—"
        columnas = [
            f"{traza['ciclo']:04d}",
            traza["estado_t"],
            traza["fase"],
            traza["micro_op"],
            senales_str,
        ]
        for c, texto in enumerate(columnas):
            item = QTableWidgetItem(texto)
            if c < 3:
                item.setTextAlignment(Qt.AlignCenter)
            if traza["fase"] == "HALT":
                item.setForeground(QColor(COLORS["accent_error"]))
            elif c == 1:
                item.setForeground(QColor(COLORS["accent_amber"]))
            self.setItem(row, c, item)

        self.scrollToBottom()

    def limpiar(self) -> None:
        self.setRowCount(0)
