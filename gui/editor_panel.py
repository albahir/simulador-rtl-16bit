from PySide6.QtWidgets import QLabel, QPlainTextEdit, QVBoxLayout, QWidget
from gui.styles import COLORS


class EditorPanel(QWidget):
    """Panel 1: Editor de código ensamblador (.asm) y estado de ensamblado."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("; Escribe o carga un programa .asm aquí...")
        lay.addWidget(self.editor, 1)

        self.lbl_estado = QLabel("Listo para ensamblar.")
        self.lbl_estado.setStyleSheet(
            f"background-color: {COLORS['bg_elevated']}; color: {COLORS['text_primary']}; "
            f"border-top: 1px solid {COLORS['border']}; padding: 5px 8px; font-size: 11px; font-weight: 600;"
        )
        lay.addWidget(self.lbl_estado)

    def obtener_codigo(self) -> str:
        return self.editor.toPlainText()

    def establecer_codigo(self, texto: str) -> None:
        self.editor.setPlainText(texto)

    def mostrar_exito(self, mensaje: str) -> None:
        self.lbl_estado.setText(mensaje)
        self.lbl_estado.setStyleSheet(
            f"background-color: {COLORS['sage_soft']}; color: #065F46; "
            f"border-top: 1px solid {COLORS['accent_sage']}; padding: 5px 8px; "
            f"font-size: 11px; font-weight: 600;"
        )

    def mostrar_error(self, mensaje: str) -> None:
        self.lbl_estado.setText(f"Error: {mensaje}")
        self.lbl_estado.setStyleSheet(
            f"background-color: {COLORS['error_soft']}; color: #991B1B; "
            f"border-top: 1px solid {COLORS['accent_error']}; padding: 5px 8px; "
            f"font-size: 11px; font-weight: 600;"
        )
