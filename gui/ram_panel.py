from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QHeaderView, QTableWidget, QTableWidgetItem
from gui.styles import COLORS


class RamPanel(QTableWidget):
    """Panel 3: Tabla visual de la Memoria Principal (256 × 16-bit)."""

    def __init__(self, parent=None):
        super().__init__(256, 4, parent)
        self.setHorizontalHeaderLabels(["Dir", "Hex", "Binario (16-bit)", "ASM"])
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setSelectionMode(QTableWidget.NoSelection)
        self.setAlternatingRowColors(False)

        hdr = self.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.Fixed)
        hdr.setSectionResizeMode(1, QHeaderView.Fixed)
        hdr.setSectionResizeMode(2, QHeaderView.Stretch)
        hdr.setSectionResizeMode(3, QHeaderView.Fixed)
        self.setColumnWidth(0, 52)
        self.setColumnWidth(1, 66)
        self.setColumnWidth(3, 88)

        for d in range(256):
            for c in range(4):
                item = QTableWidgetItem("")
                item.setTextAlignment(Qt.AlignCenter if c < 3 else Qt.AlignLeft | Qt.AlignVCenter)
                self.setItem(d, c, item)

    def refrescar(self, memoria, pc_dir: int, mar_dir: int, ciclos_reloj: int) -> None:
        color_base = QColor(COLORS["bg_panel"])
        color_pc = QColor(COLORS["amber_soft"])
        color_mar = QColor(COLORS["sage_soft"])

        for d in range(256):
            fila = memoria.obtener_fila_gui(d)
            bin_fmt = f"{fila['bin'][:4]} {fila['bin'][4:8]} {fila['bin'][8:12]} {fila['bin'][12:]}"
            valores = (fila["dir_hex"], fila["hex"], bin_fmt, fila["asm"])

            bg = color_base
            if d == pc_dir:
                bg = color_pc
            elif d == mar_dir and ciclos_reloj > 0:
                bg = color_mar

            for c, val in enumerate(valores):
                item = self.item(d, c)
                if item.text() != val:
                    item.setText(val)
                item.setBackground(bg)
