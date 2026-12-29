from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from gui.styles import COLORS


class PanelCard(QFrame):
    """Tarjeta reutilizable con encabezado numerado y borde obsidiana."""

    def __init__(self, titulo: str, contenido: QWidget, header_extra: QWidget = None, parent=None):
        super().__init__(parent)
        self.setObjectName("panel_card")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        header = QWidget()
        header.setStyleSheet(
            f"background-color: {COLORS['bg_elevated']}; "
            f"border-bottom: 1.5px solid {COLORS['border']}; "
            f"border-top-left-radius: 4px; border-top-right-radius: 4px;"
        )
        header.setFixedHeight(26)

        hlay = QHBoxLayout(header)
        hlay.setContentsMargins(10, 5, 8, 5)

        lbl = QLabel(titulo)
        lbl.setStyleSheet(
            f"color: {COLORS['text_primary']}; font-size: 11px; font-weight: 700; "
            f"letter-spacing: 0.6px; background: transparent; border: none;"
        )
        hlay.addWidget(lbl)
        hlay.addStretch()
        if header_extra is not None:
            hlay.addWidget(header_extra)

        lay.addWidget(header)
        lay.addWidget(contenido, 1)
