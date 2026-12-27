from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QPainter, QPolygonF
from PySide6.QtWidgets import QWidget


class SevenSegmentDisplay(QWidget):
    """Display numérico físico de 5 dígitos de 7 segmentos para el puerto OUTR."""

    SEGMENTOS = {
        "0": (1, 1, 1, 1, 1, 1, 0),
        "1": (0, 1, 1, 0, 0, 0, 0),
        "2": (1, 1, 0, 1, 1, 0, 1),
        "3": (1, 1, 1, 1, 0, 0, 1),
        "4": (0, 1, 1, 0, 0, 1, 1),
        "5": (1, 0, 1, 1, 0, 1, 1),
        "6": (1, 0, 1, 1, 1, 1, 1),
        "7": (1, 1, 1, 0, 0, 0, 0),
        "8": (1, 1, 1, 1, 1, 1, 1),
        "9": (1, 1, 1, 1, 0, 1, 1),
        " ": (0, 0, 0, 0, 0, 0, 0),
    }

    def __init__(self, num_digitos: int = 5, parent=None):
        super().__init__(parent)
        self._num_digitos = num_digitos
        self._valor = 0
        self.setMinimumSize(175, 58)
        self.setMaximumHeight(64)

    def set_valor(self, valor: int) -> None:
        self._valor = max(0, min(65535, int(valor)))
        self.update()

    def _dibujar_digito(self, painter: QPainter, x: float, y: float, w: float, h: float, char: str) -> None:
        t = max(2.4, w * 0.15)
        half_h = h / 2.0
        pad = t * 0.45

        polys = [
            QPolygonF([QPointF(x + pad, y), QPointF(x + w - pad, y), QPointF(x + w - t, y + t), QPointF(x + t, y + t)]),
            QPolygonF([QPointF(x + w, y + pad), QPointF(x + w, y + half_h - pad), QPointF(x + w - t, y + half_h - t / 2), QPointF(x + w - t, y + t)]),
            QPolygonF([QPointF(x + w, y + half_h + pad), QPointF(x + w, y + h - pad), QPointF(x + w - t, y + h - t), QPointF(x + w - t, y + half_h + t / 2)]),
            QPolygonF([QPointF(x + t, y + h - t), QPointF(x + w - t, y + h - t), QPointF(x + w - pad, y + h), QPointF(x + pad, y + h)]),
            QPolygonF([QPointF(x, y + half_h + pad), QPointF(x + t, y + half_h + t / 2), QPointF(x + t, y + h - t), QPointF(x, y + h - pad)]),
            QPolygonF([QPointF(x, y + pad), QPointF(x + t, y + t), QPointF(x + t, y + half_h - t / 2), QPointF(x, y + half_h - pad)]),
            QPolygonF([
                QPointF(x + pad, y + half_h),
                QPointF(x + t, y + half_h - t / 2),
                QPointF(x + w - t, y + half_h - t / 2),
                QPointF(x + w - pad, y + half_h),
                QPointF(x + w - t, y + half_h + t / 2),
                QPointF(x + t, y + half_h + t / 2),
            ]),
        ]

        estados = self.SEGMENTOS.get(char, self.SEGMENTOS[" "])
        color_on = QColor("#F8FAFC")
        color_off = QColor("#2A303C")

        painter.setPen(Qt.NoPen)
        for encendido, poly in zip(estados, polys):
            painter.setBrush(color_on if encendido else color_off)
            painter.drawPolygon(poly)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        painter.setPen(QColor("#0F172A"))
        painter.setBrush(QColor("#1E2430"))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 6, 6)

        texto = str(self._valor).rjust(self._num_digitos)
        margen_x, margen_y, espacio = 12, 8, 8
        ancho_disponible = self.width() - 2 * margen_x - (self._num_digitos - 1) * espacio
        alto_digito = self.height() - 2 * margen_y
        ancho_digito = min(ancho_disponible / self._num_digitos, alto_digito * 0.56)
        ancho_total = self._num_digitos * ancho_digito + (self._num_digitos - 1) * espacio
        inicio_x = (self.width() - ancho_total) / 2.0

        for i, ch in enumerate(texto):
            dx = inicio_x + i * (ancho_digito + espacio)
            self._dibujar_digito(painter, dx, margen_y, ancho_digito, alto_digito, ch)
