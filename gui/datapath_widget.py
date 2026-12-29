from typing import Dict, List, Tuple
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from gui.styles import COLORS


class DatapathWidget(QWidget):
    """Panel 2: Ruta de Datos RTL con stepper chevron, ALU trapezoidal y Palabra de Control 0/1."""

    # Señales reales de control_unit.py para la tira inferior (clave, etiqueta corta, es_salida_bus)
    CONTROL_WORD_BITS: List[Tuple[str, str, bool]] = [
        ("PC_OUT", "PC_o", True),
        ("PC_IN", "PC_i", False),
        ("PC_INC", "PC+", False),
        ("MAR_IN", "MAR_i", False),
        ("MEM_READ", "MEM_R", False),
        ("MEM_WRITE", "MEM_W", False),
        ("MDR_OUT", "MDR_o", True),
        ("MDR_IN", "MDR_i", False),
        ("IR_IN", "IR_i", False),
        ("IR_DIR_OUT", "IR_o", True),
        ("AC_OUT", "AC_o", True),
        ("AC_IN", "AC_i", False),
        ("B_IN", "B_i", False),
        ("ALU_OUT", "ALU_o", True),
        ("ALU_OP", "ALU", False),
        ("ACTUALIZAR_ZN", "ZN", False),
        ("INPR_OUT", "IN_o", True),
        ("OUTR_IN", "OUT_i", False),
        ("HLT", "HLT", False),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(540, 360)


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

    # =========================================================================
    # HELPERS DE ESTADO Y FORMAS
    # =========================================================================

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

    def _dibujar_flecha_punta(self, painter: QPainter, x: float, y: float, direccion: str, color: QColor) -> None:
        painter.setBrush(color)
        painter.setPen(Qt.NoPen)
        s = 4.5
        if direccion == "down":
            poly = QPolygonF([QPointF(x, y), QPointF(x - s, y - s * 1.4), QPointF(x + s, y - s * 1.4)])
        elif direccion == "up":
            poly = QPolygonF([QPointF(x, y), QPointF(x - s, y + s * 1.4), QPointF(x + s, y + s * 1.4)])
        elif direccion == "right":
            poly = QPolygonF([QPointF(x, y), QPointF(x - s * 1.4, y - s), QPointF(x - s * 1.4, y + s)])
        else:
            poly = QPolygonF([QPointF(x, y), QPointF(x + s * 1.4, y - s), QPointF(x + s * 1.4, y + s)])
        painter.drawPolygon(poly)

    # =========================================================================
    # 1. STEPPER CHEVRON (ESTILO IMAGEN 3)
    # =========================================================================

    def _dibujar_stepper_chevron(self, painter: QPainter, rect: QRectF) -> None:
        pasos = [
            ("FETCH", "FETCH (T0–T1)"),
            ("DECODE", "DECODE (T2)"),
            ("EXECUTE", "EXECUTE (T3–T6)"),
            ("HALT", "HALT"),
        ]
        gap = 12
        tip = 10
        n = len(pasos)
        step_w = (rect.width() - gap * (n - 1)) / n
        y1, y2, ym = rect.top(), rect.bottom(), rect.center().y()

        for i, (clave, titulo) in enumerate(pasos):
            x1 = rect.left() + i * (step_w + gap)
            x2 = x1 + step_w

            # Forma chevron encajada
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
                borde = QColor(COLORS["border"])
            else:
                bg = QColor("#4B5563") if clave == "HALT" else QColor(COLORS["bg_elevated"])
                fg = QColor("#FFFFFF") if clave == "HALT" else QColor(COLORS["text_primary"])
                borde = QColor(COLORS["border"])

            painter.setPen(QPen(borde, 1.3))
            painter.setBrush(bg)
            painter.drawPolygon(poly)

            # Texto principal + subtexto con T actual si está activo
            txt_rect = QRectF(x1 + (tip if i > 0 else 2), y1, step_w - tip - 2, rect.height())
            painter.setPen(fg)
            if activo:
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                painter.drawText(
                    QRectF(txt_rect.x(), y1 + 1, txt_rect.width(), rect.height() * 0.55),
                    Qt.AlignCenter,
                    titulo,
                )
                painter.setFont(QFont("Consolas", 7, QFont.Bold))
                painter.drawText(
                    QRectF(txt_rect.x(), y1 + rect.height() * 0.5, txt_rect.width(), rect.height() * 0.48),
                    Qt.AlignCenter,
                    f"CICLO ACTUAL ({self._estado_t})",
                )
            else:
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                painter.drawText(txt_rect, Qt.AlignCenter, titulo)

            # Flecha conectora entre chevrons
            if i < n - 1:
                ax1 = x2 + 2
                ax2 = x2 + gap - 2
                painter.setPen(QPen(QColor(COLORS["text_muted"]), 1.4))
                painter.drawLine(int(ax1), int(ym), int(ax2), int(ym))
                self._dibujar_flecha_punta(painter, ax2 + 1, ym, "right", QColor(COLORS["text_muted"]))

    # =========================================================================
    # 2. BUS ÚNICO COMPARTIDO (BARRA CON PUNTAS DE FLECHA)
    # =========================================================================

    def _dibujar_bus_superior(self, painter: QPainter, rect: QRectF) -> None:
        tip = 12
        ym = rect.center().y()
        y1, y2 = rect.top() + 3, rect.bottom() - 3

        poly = QPolygonF([
            QPointF(rect.left(), ym),
            QPointF(rect.left() + tip, rect.top()),
            QPointF(rect.left() + tip, y1),
            QPointF(rect.right() - tip, y1),
            QPointF(rect.right() - tip, rect.top()),
            QPointF(rect.right(), ym),
            QPointF(rect.right() - tip, rect.bottom()),
            QPointF(rect.right() - tip, y2),
            QPointF(rect.left() + tip, y2),
            QPointF(rect.left() + tip, rect.bottom()),
        ])

        if self._bus_activo:
            bg = QColor(COLORS["accent_amber"])
            borde = QColor("#92400E")
            fg = QColor("#FFFFFF")
            texto = f"BUS ÚNICO COMPARTIDO 16-BIT   ·   {self._bus_origen} ──▶ {self._bus_hex}"
        else:
            bg = QColor(COLORS["bg_elevated"])
            borde = QColor(COLORS["border"])
            fg = QColor(COLORS["text_primary"])
            texto = "BUS ÚNICO COMPARTIDO 16-BIT   ·   LIBRE (0x0000)"

        painter.setPen(QPen(borde, 1.5))
        painter.setBrush(bg)
        painter.drawPolygon(poly)

        painter.setFont(QFont("Consolas", 9, QFont.Bold))
        painter.setPen(fg)
        painter.drawText(rect, Qt.AlignCenter, texto)

    # =========================================================================
    # 3. REGISTROS CON MINI-ETIQUETAS DE SEÑALES
    # =========================================================================

    def _dibujar_registro_completo(
        self,
        painter: QPainter,
        rect: QRectF,
        nombre: str,
        titulo: str,
        senales_asociadas: List[Tuple[str, str]],
    ) -> None:
        estado = self._estado_bloque(nombre)
        if estado == "out":
            borde, fondo, hdr_bg = QColor(COLORS["accent_amber"]), QColor(COLORS["amber_soft"]), QColor(COLORS["accent_amber"])
        elif estado == "in":
            borde, fondo, hdr_bg = QColor(COLORS["accent_sage"]), QColor(COLORS["sage_soft"]), QColor(COLORS["accent_sage"])
        else:
            borde, fondo, hdr_bg = QColor(COLORS["border"]), QColor("#FFFFFF"), QColor(COLORS["bg_elevated"])

        # Caja principal del registro (dejando espacio abajo para mini-pills de señales)
        pill_h = 15 if senales_asociadas else 0
        box = QRectF(rect.x(), rect.y(), rect.width(), rect.height() - pill_h - (3 if pill_h else 0))

        painter.setPen(QPen(borde, 1.8 if estado != "idle" else 1.2))
        painter.setBrush(fondo)
        painter.drawRoundedRect(box, 5, 5)

        # Encabezado sólido
        hdr = QRectF(box.x(), box.y(), box.width(), 17)
        painter.setPen(Qt.NoPen)
        painter.setBrush(hdr_bg)
        painter.drawRoundedRect(hdr, 4, 4)

        painter.setFont(QFont("Segoe UI", 7, QFont.Bold))
        painter.setPen(QColor("#FFFFFF") if estado != "idle" else QColor(COLORS["text_primary"]))
        painter.drawText(QRectF(box.x() + 6, box.y(), box.width() - 12, 17), Qt.AlignLeft | Qt.AlignVCenter, titulo)

        datos = self._registros[nombre]
        pad = 6

        # Hex + Dec
        painter.setFont(QFont("Consolas", 10, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(QRectF(box.x() + pad, box.y() + 18, box.width() - 2 * pad, 17), Qt.AlignLeft | Qt.AlignVCenter, datos["hex"])

        painter.setFont(QFont("Consolas", 8))
        painter.setPen(QColor(COLORS["text_muted"]))
        painter.drawText(QRectF(box.x() + pad, box.y() + 18, box.width() - 2 * pad, 17), Qt.AlignRight | Qt.AlignVCenter, f"Dec: {datos['dec']}")

        # Binario
        bin_str = datos["bin"]
        if len(bin_str) == 16:
            bin_str = f"{bin_str[:8]} {bin_str[8:]}"
        elif len(bin_str) == 8:
            bin_str = f"{bin_str[:4]} {bin_str[4:]}"
        painter.setFont(QFont("Consolas", 7))
        painter.setPen(QColor(COLORS["text_muted"]))
        painter.drawText(QRectF(box.x() + pad, box.bottom() - 13, box.width() - 2 * pad, 12), Qt.AlignLeft | Qt.AlignVCenter, bin_str)

        # Mini-pills de señales debajo de la tarjeta
        if senales_asociadas:
            py = box.bottom() + 3
            n = len(senales_asociadas)
            gap = 4
            pw = min(56, (rect.width() - gap * (n - 1)) / n)
            total_w = n * pw + (n - 1) * gap
            start_x = rect.center().x() - total_w / 2.0

            painter.setFont(QFont("Consolas", 7, QFont.Bold))
            for i, (clave_sig, label_sig) in enumerate(senales_asociadas):
                activa = bool(self._senales.get(clave_sig, False))
                es_out = clave_sig.endswith("_OUT")
                prect = QRectF(start_x + i * (pw + gap), py, pw, pill_h)
                if activa:
                    pbg = QColor(COLORS["accent_amber"] if es_out else COLORS["accent_sage"])
                    pfg = QColor("#FFFFFF")
                    painter.setPen(Qt.NoPen)
                else:
                    pbg = QColor(COLORS["bg_base"])
                    pfg = QColor(COLORS["text_muted"])
                    painter.setPen(QPen(QColor(COLORS["border"]), 0.9))
                painter.setBrush(pbg)
                painter.drawRoundedRect(prect, 3, 3)
                painter.setPen(pfg)
                painter.drawText(prect, Qt.AlignCenter, label_sig)

    # =========================================================================
    # 4. ALU TRAPEZOIDAL CLÁSICA + FLAGS + BLOQUE CU
    # =========================================================================

    def _dibujar_alu_trapezoide(self, painter: QPainter, rect: QRectF) -> None:
        estado = self._estado_bloque("ALU")
        inset = rect.width() * 0.14
        notch = rect.width() * 0.08
        xm = rect.center().x()

        # Forma clásica de ALU (trapecio con muesca superior en V)
        poly = QPolygonF([
            QPointF(rect.left(), rect.top()),
            QPointF(xm - notch, rect.top()),
            QPointF(xm, rect.top() + 10),
            QPointF(xm + notch, rect.top()),
            QPointF(rect.right(), rect.top()),
            QPointF(rect.right() - inset, rect.bottom()),
            QPointF(rect.left() + inset, rect.bottom()),
        ])

        if estado != "idle":
            borde, bg = QColor(COLORS["accent_amber"]), QColor(COLORS["amber_soft"])
        else:
            borde, bg = QColor(COLORS["border"]), QColor(COLORS["bg_elevated"])

        painter.setPen(QPen(borde, 1.8 if estado != "idle" else 1.3))
        painter.setBrush(bg)
        painter.drawPolygon(poly)

        painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(QRectF(rect.x(), rect.y() + 12, rect.width(), 16), Qt.AlignCenter, "ALU (16-bit)")

        op_txt = f"[ {self._alu_op} ]"
        painter.setFont(QFont("Consolas", 8, QFont.Bold))
        painter.setPen(QColor(COLORS["accent_sage"] if self._alu_op != "IDLE" else COLORS["text_muted"]))
        painter.drawText(QRectF(rect.x(), rect.y() + 28, rect.width(), 16), Qt.AlignCenter, op_txt)

    def _dibujar_flags(self, painter: QPainter, rect: QRectF) -> None:
        painter.setPen(QPen(QColor(COLORS["border"]), 1.2))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(rect, 4, 4)

        fh = rect.height() / 3.0
        for idx, name in enumerate(("Z", "N", "C")):
            val = self._flags.get(name, 0)
            frect = QRectF(rect.x() + 2, rect.y() + idx * fh + 2, rect.width() - 4, fh - 4)
            activo = val == 1
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(COLORS["accent_sage"]) if activo else QColor(COLORS["bg_base"]))
            painter.drawRoundedRect(frect, 3, 3)
            painter.setFont(QFont("Consolas", 8, QFont.Bold))
            painter.setPen(QColor("#FFFFFF") if activo else QColor(COLORS["text_primary"]))
            painter.drawText(frect, Qt.AlignCenter, f"{name}: {val}")

    def _dibujar_cu(self, painter: QPainter, rect: QRectF) -> None:
        painter.setPen(QPen(QColor(COLORS["border"]), 1.2))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(rect, 5, 5)

        hdr = QRectF(rect.x(), rect.y(), rect.width(), 17)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(COLORS["bg_elevated"]))
        painter.drawRoundedRect(hdr, 4, 4)

        painter.setFont(QFont("Segoe UI", 7, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(hdr, Qt.AlignCenter, "Unidad de Control (CU)")

        ir_hex = self._registros["IR"]["hex"]
        opcode_hex = f"0x{ir_hex[2]}" if len(ir_hex) >= 3 else "0x0"

        painter.setFont(QFont("Consolas", 8, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(rect.x() + 6, rect.y() + 19, rect.width() - 12, 16),
            Qt.AlignCenter,
            f"Op: {opcode_hex} · Est: {self._estado_t}",
        )
        painter.setFont(QFont("Segoe UI", 7))
        painter.setPen(QColor(COLORS["text_muted"]))
        painter.drawText(
            QRectF(rect.x() + 6, rect.y() + 35, rect.width() - 12, 14),
            Qt.AlignCenter,
            f"Fase: {self._fase}",
        )

    # =========================================================================
    # 5. TIRA INFERIOR DE PALABRA DE CONTROL (0 / 1)
    # =========================================================================

    def _dibujar_palabra_control(self, painter: QPainter, rect: QRectF) -> None:
        painter.setPen(QPen(QColor(COLORS["border"]), 1.2))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRoundedRect(rect, 5, 5)

        # Título superior de la tira
        painter.setFont(QFont("Segoe UI", 7, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(rect.x() + 8, rect.y() + 2, rect.width() - 16, 14),
            Qt.AlignLeft | Qt.AlignVCenter,
            "PALABRA DE CONTROL (CONTROL WORD — SEÑALES ACTIVAS EN TIEMPO REAL)",
        )

        grid_x = rect.x() + 6
        grid_y = rect.y() + 17
        grid_w = rect.width() - 12
        grid_h = rect.height() - 22
        n = len(self.CONTROL_WORD_BITS)
        cell_w = grid_w / n

        for i, (clave, label, es_out) in enumerate(self.CONTROL_WORD_BITS):
            cx = grid_x + i * cell_w
            top_cell = QRectF(cx, grid_y, cell_w - 1, grid_h * 0.48)
            bot_cell = QRectF(cx, grid_y + grid_h * 0.48, cell_w - 1, grid_h * 0.52)

            val_raw = self._senales.get(clave, False)
            activa = bool(val_raw)
            val_txt = str(val_raw)[:3] if (clave == "ALU_OP" and activa) else ("1" if activa else "0")

            # Celda superior (nombre señal)
            painter.setPen(QPen(QColor("#CBD5E1"), 0.8))
            painter.setBrush(QColor(COLORS["bg_elevated"]))
            painter.drawRect(top_cell)
            painter.setFont(QFont("Consolas", 6, QFont.Bold))
            painter.setPen(QColor(COLORS["text_primary"]))
            painter.drawText(top_cell, Qt.AlignCenter, label)

            # Celda inferior (0 o 1)
            if activa:
                c_bg = QColor(COLORS["accent_amber"] if es_out else COLORS["accent_sage"])
                c_fg = QColor("#FFFFFF")
            else:
                c_bg = QColor("#F8FAFC")
                c_fg = QColor(COLORS["text_muted"])

            painter.setPen(QPen(QColor("#CBD5E1"), 0.8))
            painter.setBrush(c_bg)
            painter.drawRect(bot_cell)
            painter.setFont(QFont("Consolas", 8, QFont.Bold))
            painter.setPen(c_fg)
            painter.drawText(bot_cell, Qt.AlignCenter, val_txt)

    # =========================================================================
    # PAINT EVENT PRINCIPAL
    # =========================================================================

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        painter.fillRect(self.rect(), QColor(COLORS["bg_panel"]))

        m = 10
        gap = 8

        # 1. Banda de operación RTL activa (sin stepper duplicado)
        op_y = m
        op_h = 24
        op_rect = QRectF(m, op_y, w - 2 * m, op_h)
        painter.setPen(QPen(QColor(COLORS["border"]), 1.2))
        painter.setBrush(QColor(COLORS["bg_card"]))
        painter.drawRoundedRect(op_rect, 4, 4)
        painter.setFont(QFont("Consolas", 8, QFont.Bold))
        painter.setPen(QColor(COLORS["text_primary"]))
        painter.drawText(
            QRectF(op_rect.x() + 8, op_rect.y(), op_rect.width() - 16, op_h),
            Qt.AlignLeft | Qt.AlignVCenter,
            f"Operación RTL: {self._micro_op}",
        )

        # 2. Bus Único Compartido arriba del diagrama
        bus_y = op_y + op_h + 7
        bus_h = 26
        bus_rect = QRectF(m, bus_y, w - 2 * m, bus_h)
        self._dibujar_bus_superior(painter, bus_rect)

        # 3. Palabra de Control abajo
        cw_h = 54
        cw_y = h - cw_h - m
        self._dibujar_palabra_control(painter, QRectF(m, cw_y, w - 2 * m, cw_h))

        # Espacio intermedio para las 3 filas de hardware
        body_y = bus_y + bus_h + 14
        body_h = max(180, cw_y - body_y - 8)
        row1_h = min(68, body_h * 0.34)
        row2_h = min(68, body_h * 0.34)
        row3_h = max(50, body_h - row1_h - row2_h - 14)

        y_r1 = body_y
        y_r2 = y_r1 + row1_h + 8
        y_r3 = y_r2 + row2_h + 8

        col_w = (w - 2 * m - 2 * gap) / 3.0
        x_c1 = m
        x_c2 = m + col_w + gap
        x_c3 = m + 2 * (col_w + gap)

        # --- FILA 1: PC, MAR, MDR ---
        r_pc = QRectF(x_c1, y_r1, col_w, row1_h)
        r_mar = QRectF(x_c2, y_r1, col_w, row1_h)
        r_mdr = QRectF(x_c3, y_r1, col_w, row1_h)

        # Conexiones Fila 1 <-> Bus
        for rect_blk, nom in ((r_pc, "PC"), (r_mar, "MAR"), (r_mdr, "MDR")):
            est = self._estado_bloque(nom)
            col = QColor(COLORS["accent_amber"] if est == "out" else (COLORS["accent_sage"] if est == "in" else "#64748B"))
            cx = rect_blk.center().x()
            painter.setPen(QPen(col, 2.2 if est != "idle" else 1.2))
            painter.drawLine(int(cx), int(bus_rect.bottom()), int(cx), int(rect_blk.top()))
            if est == "out":
                self._dibujar_flecha_punta(painter, cx, bus_rect.bottom(), "up", col)
            elif est == "in":
                self._dibujar_flecha_punta(painter, cx, rect_blk.top(), "down", col)

        self._dibujar_registro_completo(painter, r_pc, "PC", "PC (Contador Programa)", [("PC_OUT", "PC_o"), ("PC_IN", "PC_i"), ("PC_INC", "PC+")])
        self._dibujar_registro_completo(painter, r_mar, "MAR", "MAR (Dir. Memoria)", [("MAR_IN", "MAR_i")])
        self._dibujar_registro_completo(painter, r_mdr, "MDR", "MDR (Datos Memoria)", [("MDR_OUT", "MDR_o"), ("MDR_IN", "MDR_i")])

        # --- FILA 2: IR, AC, B ---
        r_ir = QRectF(x_c1, y_r2, col_w, row2_h)
        r_ac = QRectF(x_c2, y_r2, col_w, row2_h)
        r_b = QRectF(x_c3, y_r2, col_w, row2_h)

        self._dibujar_registro_completo(painter, r_ir, "IR", "IR (Reg. Instrucción)", [("IR_IN", "IR_i"), ("IR_DIR_OUT", "IR_o")])
        self._dibujar_registro_completo(painter, r_ac, "AC", "AC (Acumulador)", [("AC_OUT", "AC_o"), ("AC_IN", "AC_i")])
        self._dibujar_registro_completo(painter, r_b, "B", "B (Reg. Operando)", [("B_IN", "B_i")])

        # --- FILA 3: INPR + OUTR | CU | ALU (Trapecio) + FLAGS ---
        io_w = (col_w - 6) / 2.0
        r_inpr = QRectF(x_c1, y_r3, io_w, row3_h)
        r_outr = QRectF(x_c1 + io_w + 6, y_r3, io_w, row3_h)
        r_cu = QRectF(x_c2, y_r3, col_w * 0.78, row3_h)

        alu_x = r_cu.right() + gap
        flags_w = 54
        alu_w = (w - m) - alu_x - flags_w - 14
        r_alu = QRectF(alu_x, y_r3 + 2, max(90, alu_w), row3_h - 4)
        r_flags = QRectF(r_alu.right() + 14, y_r3 + 2, flags_w, row3_h - 4)

        # Flechas AC -> ALU y B -> ALU
        alu_activa = self._alu_op != "IDLE"
        col_ac_alu = QColor(COLORS["accent_sage"] if alu_activa else "#64748B")
        col_b_alu = QColor(COLORS["accent_amber"] if alu_activa else "#64748B")

        ac_x = r_alu.left() + r_alu.width() * 0.25
        b_x = r_alu.left() + r_alu.width() * 0.75
        painter.setPen(QPen(col_ac_alu, 2.2 if alu_activa else 1.2))
        painter.drawLine(int(ac_x), int(r_ac.bottom() - 15), int(ac_x), int(r_alu.top()))
        self._dibujar_flecha_punta(painter, ac_x, r_alu.top(), "down", col_ac_alu)

        painter.setPen(QPen(col_b_alu, 2.2 if alu_activa else 1.2))
        painter.drawLine(int(b_x), int(r_b.bottom() - 15), int(b_x), int(r_alu.top()))
        self._dibujar_flecha_punta(painter, b_x, r_alu.top(), "down", col_b_alu)

        # Flecha ALU -> FLAGS
        painter.setPen(QPen(col_ac_alu, 1.8 if alu_activa else 1.2))
        painter.drawLine(int(r_alu.right() - 4), int(r_alu.center().y()), int(r_flags.left()), int(r_flags.center().y()))
        self._dibujar_flecha_punta(painter, r_flags.left(), r_flags.center().y(), "right", col_ac_alu)

        self._dibujar_registro_completo(painter, r_inpr, "INPR", "INPR (Ent.)", [])
        self._dibujar_registro_completo(painter, r_outr, "OUTR", "OUTR (Sal.)", [])
        self._dibujar_cu(painter, r_cu)
        self._dibujar_alu_trapezoide(painter, r_alu)
        self._dibujar_flags(painter, r_flags)
