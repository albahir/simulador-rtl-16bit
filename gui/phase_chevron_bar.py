from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from gui.styles import COLORS


class PhaseChevronBar(QWidget):
    """Barra horizontal de fases tipo chevron (FETCH -> DECODE -> EXECUTE -> HALT)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._fase = "FETCH"
        self._estado_t = "T0"
        self.setMinimumHeight(34)
        self.setMaximumHeight(36)
        self.setMinimumWidth(520)

    def actualizar(self, fase: str, estado_t: str) -> None:
        self._fase = fase
        self._estado_t = estado_t
        self.update()

    def _dibujar_punta(self, painter: QPainter, x: float, y: float, color: QColor) -> None:
        painter.setBrush(color)
        painter.setPen(Qt.NoPen)
        s = 4.2
        poly = QPolygonF([QPointF(x, y), QPointF(x - s * 1.4, y - s), QPointF(x - s * 1.4, y + s)])
        painter.drawPolygon(poly)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        rect = QRectF(2, 2, self.width() - 4, self.height() - 4)
        pasos = [
            ("FETCH", "FETCH (T0–T1)"),
            ("DECODE", "DECODE (T2)"),
            ("EXECUTE", "EXECUTE (T3–T6)"),
            ("HALT", "HALT"),
        ]
        gap = 14
        tip = 11
        n = len(pasos)
        step_w = (rect.width() - gap * (n - 1)) / n
        y1, y2, ym = rect.top(), rect.bottom(), rect.center().y()

        for i, (clave, titulo) in enumerate(pasos):
            x1 = rect.left() + i * (step_w + gap)
            x2 = x1 + step_w

            if i == 0:
                poly = QPolygonF([
                    QPointF(x1, y1), QPointF(x2 - tip, y1), QPointF(x2, ym),
                    QPointF(x2 - tip, y2), QPointF(x1, y2),
                ])
            elif i == n - 1:
                poly = QPolygonF([
                    QPointF(x1, y1), QPointF(x2, y1), QPointF(x2, y2),
                    QPointF(x1, y2), QPointF(x1 + tip, ym),
                ])
            else:
                poly = QPolygonF([
                    QPointF(x1, y1), QPointF(x2 - tip, y1), QPointF(x2, ym),
                    QPointF(x2 - tip, y2), QPointF(x1, y2), QPointF(x1 + tip, ym),
                ])

            activo = self._fase == clave
            if activo:
                bg = QColor(
                    COLORS["accent_error"] if clave == "HALT"
                    else (COLORS["accent_blue"] if clave == "EXECUTE" else COLORS["accent_sage"])
                )
                fg = QColor("#FFFFFF")
            else:
                bg = QColor("#4B5563") if clave == "HALT" else QColor(COLORS["bg_elevated"])
                fg = QColor("#FFFFFF") if clave == "HALT" else QColor(COLORS["text_primary"])

            painter.setPen(QPen(QColor(COLORS["border"]), 1.3))
            painter.setBrush(bg)
            painter.drawPolygon(poly)

            txt_rect = QRectF(x1 + (tip if i > 0 else 2), y1, step_w - tip - 2, rect.height())
            painter.setPen(fg)
            if activo:
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                painter.drawText(
                    QRectF(txt_rect.x(), y1 + 1, txt_rect.width(), rect.height() * 0.54),
                    Qt.AlignCenter,
                    titulo,
                )
                painter.setFont(QFont("Consolas", 7, QFont.Bold))
                painter.drawText(
                    QRectF(txt_rect.x(), y1 + rect.height() * 0.50, txt_rect.width(), rect.height() * 0.48),
                    Qt.AlignCenter,
                    f"CICLO ACTUAL ({self._estado_t})",
                )
            else:
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                painter.drawText(txt_rect, Qt.AlignCenter, titulo)

            if i < n - 1:
                ax1 = x2 + 2
                ax2 = x2 + gap - 2
                painter.setPen(QPen(QColor(COLORS["text_muted"]), 1.4))
                painter.drawLine(int(ax1), int(ym), int(ax2), int(ym))
                self._dibujar_punta(painter, ax2 + 1, ym, QColor(COLORS["text_muted"]))
