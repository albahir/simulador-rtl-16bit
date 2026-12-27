from typing import Dict, List
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from gui.styles import COLORS


class DatapathWidget(QWidget):
    """Diagrama visual dinámico de la Ruta de Datos RTL (Tema Claro Mate con colores sólidos)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(520, 380)

        self._registros: Dict[str, Dict[str, str]] = {
            "PC":   {"hex": "0x00",   "bin": "00000000",         "dec": "0"},
            "MAR":  {"hex": "0x00",   "bin": "00000000",         "dec": "0"},
            "MDR":  {"hex": "0x0000", "bin": "0000000000000000", "dec": "0"},
            "IR":   {"hex": "0x0000", "bin": "0000000000000000", "dec": "0"},
            "AC":   {"hex": "0x0000", "bin": "0000000000000000", "dec": "0"},
            "B":    {"hex": "0x0000", "bin": "0000000000000000", "dec": "0"},
            "INPR": {"hex": "0x0000", "bin": "0000000000000000", "dec": "0"},
            "OUTR": {"hex": "0x0000", "bin": "0000000000000000", "dec": "0"},
        }
        self._flags: Dict[str, int] = {"Z": 0, "N": 0, "C": 0}
        self._bus_activo: bool = False
        self._bus_hex: str = "0x0000"
        self._bus_origen: str = ""
        self._alu_op: str = "IDLE"
        self._senales: Dict = {}
        self._micro_op: str = "CPU lista en T0"
        self._fase: str = "FETCH"
        self._estado_t: str = "T0"

    def actualizar_estado(
        self,
        registros: Dict,
        flags: Dict[str, int],
        bus_activo: bool,
        bus_hex: str,
        bus_origen: str,
        senales: Dict,
        micro_op: str,
        fase: str,
        estado_t: str,
    ) -> None:
        self._registros = {
            k: {"hex": v["hex"], "bin": v["bin"], "dec": str(v["dec"])}
            for k, v in registros.items()
        }
        self._flags = dict(flags)
        self._bus_activo = bus_activo
        self._bus_hex = bus_hex
        self._bus_origen = bus_origen or ""
        self._senales = dict(senales) if senales else {}
        self._alu_op = self._senales.get("ALU_OP") or "IDLE"
        self._micro_op = micro_op or "CPU lista en T0"
        self._fase = fase
        self._estado_t = estado_t
        self.update()

    def _estado_bloque(self, nombre: str) -> str:
        s = self._senales
        if nombre == "PC":
            if s.get("PC_OUT"): return "out"
            if s.get("PC_IN") or s.get("PC_INC"): return "in"
        elif nombre == "MAR":
            if s.get("MAR_IN") or s.get("MEM_READ") or s.get("MEM_WRITE"): return "in"
        elif nombre == "MDR":
            if s.get("MDR_OUT"): return "out"
            if s.get("MDR_IN") or s.get("MEM_READ") or s.get("MEM_WRITE"): return "in"
        elif nombre == "IR":
            if s.get("IR_DIR_OUT"): return "out"
            if s.get("IR_IN"): return "in"
        elif nombre == "AC":
            if s.get("AC_OUT"): return "out"
            if s.get("AC_IN"): return "in"
        elif nombre == "B":
            if s.get("B_IN"): return "in"
        elif nombre == "INPR":
            if s.get("INPR_OUT"): return "out"
        elif nombre == "OUTR":
            if s.get("OUTR_IN"): return "in"
        elif nombre == "ALU":
            if s.get("ALU_OUT"): return "out"
            if s.get("ALU_OP"): return "in"
        return "idle"

    def _dibujar_stepper_fases(self, painter: QPainter, rect: QRectF) -> None:
        """Barra de flujo secuencial para ver qué fase ocurre primero y cuál después."""
        pasos = [
            ("FETCH", "1. FETCH (T0–T1)"),
            ("DECODE", "2. DECODE (T2)"),
            ("EXECUTE", "3. EXECUTE (T3–T6)"),
            ("HALT", "FIN (HALT)"),
        ]
        gap = 8
        step_w = (rect.width() - gap * (len(pasos) - 1)) / len(pasos)

        for i, (clave, etiqueta) in enumerate(pasos):
            sx = rect.x() + i * (step_w + gap)
            srect = QRectF(sx, rect.y(), step_w, rect.height())
            activo = self._fase == clave

            if activo:
                if clave == "HALT":
                    bg, fg = QColor(COLORS["accent_error"]), QColor("#FFFFFF")
                elif clave == "EXECUTE":
                    bg, fg = QColor(COLORS["accent_amber"]), QColor("#FFFFFF")
                else:
                    bg, fg = QColor(COLORS["accent_blue"]), QColor("#FFFFFF")
                painter.setPen(Qt.NoPen)
            else:
                bg = QColor("#E4E7EC")
                fg = QColor(COLORS["text_muted"])
                painter.setPen(QPen(QColor(COLORS["border"]), 1.0))

            painter.setBrush(bg)
            painter.drawRoundedRect(srect, 5, 5)
            painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
            painter.setPen(fg)
            painter.drawText(srect, Qt.AlignCenter, etiqueta)

    def _dibujar_registro(self, painter: QPainter, rect: QRectF, nombre: str, subtitulo: str) -> None:
        estado = self._estado_bloque(nombre)
        if estado == "out":
            borde, fondo, tag_bg = QColor(COLORS["accent_amber"]), QColor(COLORS["amber_soft"]), QColor(COLORS["accent_amber"])
        elif estado == "in":
            borde, fondo, tag_bg = QColor(COLORS["accent_sage"]), QColor(COLORS["sage_soft"]), QColor(COLORS["accent_sage"])
        else:
            borde, fondo, tag_bg = QColor(COLORS["border"]), QColor("#FFFFFF"), QColor(COLORS["bg_elevated"])

        painter.setPen(QPen(borde, 2.0 if estado != "idle" else 1.2))
        painter.setBrush(fondo)
        painter.drawRoundedRect(rect, 6, 6)

        # Banda superior sólida del registro
        hdr_rect = QRectF(rect.x(), rect.y(), rect.width(), 20)
        painter.setPen(Qt.NoPen)
        painter.setBrush(tag_bg)
        painter.drawRoundedRect(hdr_rect, 5, 5)

        painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
        painter.setPen(QColor("#FFFFFF") if estado != "idle" else QColor(COLORS["text_primary"]))
        etiqueta_rol = " (OUT)" if estado == "out" else (" (IN)" if estado == "in" else "")
        painter.drawText(
            QRectF(rect.x() + 7, rect.y(), rect.width() - 14, 20),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"{nombre} · {subtitulo}{etiqueta_rol}",
        )

        datos = self._registros[nombre]
        pad = 7

        # Valor Hexadecimal (protagonista)
        painter.setFont(QFont("Consolas", 11, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(rect.x() + pad, rect.y() + 23, rect.width() - 2 * pad, 20),
            Qt.AlignLeft | Qt.AlignVCenter,
            datos["hex"],
        )

        # Valor Decimal
        painter.setFont(QFont("Consolas", 8, QFont.Bold))
        painter.setPen(QColor(COLORS["text_muted"]))
        painter.drawText(
            QRectF(rect.x() + pad, rect.y() + 24, rect.width() - 2 * pad, 18),
            Qt.AlignRight | Qt.AlignVCenter,
            f"DEC {datos['dec']}",
        )

        # Valor Binario compacto (sin recortes)
        bin_str = datos["bin"]
        if len(bin_str) == 16:
            bin_str = f"{bin_str[:8]} {bin_str[8:]}"
        elif len(bin_str) == 8:
            bin_str = f"{bin_str[:4]} {bin_str[4:]}"

        painter.setFont(QFont("Consolas", 7))
        painter.setPen(QColor(COLORS["text_muted"]))
        painter.drawText(
            QRectF(rect.x() + pad, rect.y() + rect.height() - 16, rect.width() - 2 * pad, 13),
            Qt.AlignLeft | Qt.AlignVCenter,
            bin_str,
        )

    def _dibujar_alu(self, painter: QPainter, rect: QRectF) -> None:
        estado = self._estado_bloque("ALU")
        if estado != "idle":
            borde, fondo, tag_bg = QColor(COLORS["accent_amber"]), QColor(COLORS["amber_soft"]), QColor(COLORS["accent_amber"])
        else:
            borde, fondo, tag_bg = QColor(COLORS["border"]), QColor("#FFFFFF"), QColor(COLORS["bg_elevated"])

        painter.setPen(QPen(borde, 2.0 if estado != "idle" else 1.2))
        painter.setBrush(fondo)
        painter.drawRoundedRect(rect, 6, 6)

        hdr_rect = QRectF(rect.x(), rect.y(), rect.width(), 20)
        painter.setPen(Qt.NoPen)
        painter.setBrush(tag_bg)
        painter.drawRoundedRect(hdr_rect, 5, 5)

        painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
        painter.setPen(QColor("#FFFFFF") if estado != "idle" else QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(rect.x() + 7, rect.y(), rect.width() - 14, 20),
            Qt.AlignLeft | Qt.AlignVCenter,
            "ALU · FLAGS",
        )

        pad = 7
        painter.setFont(QFont("Consolas", 10, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(rect.x() + pad, rect.y() + 23, rect.width() - 2 * pad, 18),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"OP: {self._alu_op}",
        )

        flag_y = rect.y() + rect.height() - 22
        flag_w = (rect.width() - 2 * pad - 8) / 3.0
        for idx, flag_name in enumerate(("Z", "N", "C")):
            val = self._flags.get(flag_name, 0)
            fx = rect.x() + pad + idx * (flag_w + 4)
            frect = QRectF(fx, flag_y, flag_w, 17)
            activo = val == 1

            painter.setPen(Qt.NoPen if activo else QPen(QColor(COLORS["border"]), 1.0))
            painter.setBrush(QColor(COLORS["accent_sage"]) if activo else QColor(COLORS["bg_base"]))
            painter.drawRoundedRect(frect, 3, 3)

            painter.setFont(QFont("Consolas", 8, QFont.Bold))
            painter.setPen(QColor("#FFFFFF") if activo else QColor(COLORS["text_muted"]))
            painter.drawText(frect, Qt.AlignCenter, f"{flag_name}:{val}")

    def _dibujar_conexion_bus(
        self, painter: QPainter, x: float, y_bloque: float, y_bus: float, estado: str, es_superior: bool
    ) -> None:
        if estado == "out":
            color, grosor = QColor(COLORS["accent_amber"]), 2.6
        elif estado == "in":
            color, grosor = QColor(COLORS["accent_sage"]), 2.6
        else:
            color, grosor = QColor("#64748B"), 1.4


        painter.setPen(QPen(color, grosor))
        painter.drawLine(int(x), int(y_bloque), int(x), int(y_bus))

        # Flecha direccional sólida cuando hay transferencia
        if estado != "idle":
            hacia_abajo = (es_superior and estado == "out") or (not es_superior and estado == "in")
            ay = y_bus - 3 if (es_superior and hacia_abajo) else (
                y_bloque + 3 if (es_superior and not hacia_abajo) else (
                    y_bloque - 3 if (not es_superior and hacia_abajo) else y_bus + 3
                )
            )
            painter.setBrush(color)
            painter.setPen(Qt.NoPen)
            if hacia_abajo:
                tri = QPolygonF([QPointF(x, ay + 5), QPointF(x - 5, ay - 3), QPointF(x + 5, ay - 3)])
            else:
                tri = QPolygonF([QPointF(x, ay - 5), QPointF(x - 5, ay + 3), QPointF(x + 5, ay + 3)])
            painter.drawPolygon(tri)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        painter.fillRect(self.rect(), QColor(COLORS["bg_panel"]))

        margen = 12
        gap = 8

        # 1. Stepper superior (flujo de fases)
        stepper_h = 26
        self._dibujar_stepper_fases(painter, QRectF(margen, margen, w - 2 * margen, stepper_h))

        # Distribución vertical
        uc_h = 62
        bus_h = 34
        y_top = margen + stepper_h + 12
        zona_regs_h = max(130, h - y_top - uc_h - bus_h - margen - 46)
        reg_h = min(76, zona_regs_h / 2.0)

        y_bus = y_top + reg_h + 20
        y_bot = y_bus + bus_h + 20
        y_uc = h - uc_h - margen

        # 2. Fila Superior (PC, MAR, MDR, IR)
        top_items = [("PC", "8b"), ("MAR", "8b"), ("MDR", "16b"), ("IR", "16b")]
        top_w = (w - 2 * margen - 3 * gap) / 4.0
        for i, (nombre, bits) in enumerate(top_items):
            rx = margen + i * (top_w + gap)
            rect = QRectF(rx, y_top, top_w, reg_h)
            estado = self._estado_bloque(nombre)
            self._dibujar_conexion_bus(painter, rect.center().x(), rect.bottom(), y_bus, estado, True)
            self._dibujar_registro(painter, rect, nombre, bits)

        # 3. Fila Inferior (AC, B, ALU, INPR, OUTR)
        bot_items = [("AC", "16b"), ("B", "16b"), ("ALU", "16b"), ("INPR", "E/S"), ("OUTR", "E/S")]
        bot_w = (w - 2 * margen - 4 * gap) / 5.0
        for i, (nombre, bits) in enumerate(bot_items):
            rx = margen + i * (bot_w + gap)
            rect = QRectF(rx, y_bot, bot_w, reg_h)
            estado = self._estado_bloque(nombre)
            self._dibujar_conexion_bus(painter, rect.center().x(), rect.top(), y_bus + bus_h, estado, False)
            if nombre == "ALU":
                self._dibujar_alu(painter, rect)
            else:
                self._dibujar_registro(painter, rect, nombre, bits)

        # 4. Bus Único Compartido (sólido)
        bus_rect = QRectF(margen, y_bus, w - 2 * margen, bus_h)
        if self._bus_activo:
            painter.setPen(QPen(QColor("#B45309"), 2.0))
            painter.setBrush(QColor(COLORS["accent_amber"]))
            bus_fg = QColor("#FFFFFF")
            bus_texto = f"BUS ÚNICO COMPARTIDO (16-BIT)   ·   {self._bus_origen} ──▶ {self._bus_hex}"
        else:
            painter.setPen(QPen(QColor(COLORS["border"]), 1.2))
            painter.setBrush(QColor(COLORS["bg_elevated"]))
            bus_fg = QColor(COLORS["text_primary"])
            bus_texto = "BUS ÚNICO COMPARTIDO (16-BIT)   ·   LIBRE (0x0000)"

        painter.drawRoundedRect(bus_rect, 6, 6)
        painter.setFont(QFont("Consolas", 10, QFont.Bold))
        painter.setPen(bus_fg)
        painter.drawText(bus_rect, Qt.AlignCenter, bus_texto)

        # 5. Banda Unidad de Control y Palabra de Control
        uc_rect = QRectF(margen, y_uc, w - 2 * margen, uc_h)
        painter.setPen(QPen(QColor(COLORS["border"]), 1.2))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(uc_rect, 6, 6)

        painter.setFont(QFont("Consolas", 10, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(uc_rect.x() + 10, uc_rect.y() + 6, uc_rect.width() - 20, 20),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"MICRO-OP [{self._fase} · {self._estado_t}]:  {self._micro_op}",
        )

        activas: List[str] = [k for k, v in self._senales.items() if v and k != "ALU_OP"]
        if self._senales.get("ALU_OP"):
            activas.append(f"ALU_OP={self._senales['ALU_OP']}")

        if not activas:
            painter.setFont(QFont("Segoe UI", 9))
            painter.setPen(QColor(COLORS["text_muted"]))
            painter.drawText(
                QRectF(uc_rect.x() + 10, uc_rect.y() + 32, uc_rect.width() - 20, 22),
                Qt.AlignLeft | Qt.AlignVCenter,
                "Palabra de Control: sin señales activas",
            )
        else:
            px, py = uc_rect.x() + 10, uc_rect.y() + 32
            painter.setFont(QFont("Consolas", 8, QFont.Bold))
            fm = painter.fontMetrics()
            for sig in activas:
                sw = fm.horizontalAdvance(sig) + 14
                if px + sw > uc_rect.right() - 10:
                    break
                pill = QRectF(px, py, sw, 20)
                es_out = sig.endswith("_OUT")
                c_bg = QColor(COLORS["accent_amber"] if es_out else COLORS["accent_sage"])
                painter.setPen(Qt.NoPen)
                painter.setBrush(c_bg)
                painter.drawRoundedRect(pill, 4, 4)
                painter.setPen(QColor("#FFFFFF"))
                painter.drawText(pill, Qt.AlignCenter, sig)
                px += sw + 6
