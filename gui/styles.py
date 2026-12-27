# Paleta "Matte Paper & Ink" (Tema Claro Mate con bordes obsidiana sólidos)
COLORS = {
    "bg_base": "#E4E7EC",       # Fondo general gris-perla mate (no deslumbra)
    "bg_panel": "#F7F8FA",      # Superficie de paneles (blanco hueso suave)
    "bg_elevated": "#D8DDE6",   # Toolbar y encabezados de paneles
    "border": "#1E222B",        # Borde obsidiana oscuro para delimitar todos los widgets
    "text_primary": "#14171F",  # Negro tinta para máxima legibilidad
    "text_muted": "#475467",    # Gris pizarra sólido para etiquetas
    "accent_amber": "#D97706",  # Emisor / Bus activo / PC (Ámbar sólido)
    "amber_soft": "#FDE68A",    # Fondo sólido ámbar claro
    "accent_sage": "#059669",   # Receptor / Señal activa / MAR (Verde sólido)
    "sage_soft": "#A7F3D0",     # Fondo sólido verde claro
    "accent_blue": "#1D4ED8",   # Acción principal (Ejecutar)
    "accent_error": "#DC2626",  # HALT / Errores / Reset (Rojo sólido)
    "error_soft": "#FECACA",    # Fondo sólido rojo claro
    "btn_bg": "#FFFFFF",
    "btn_hover": "#EEF1F6",
    "btn_pressed": "#DCE1EA",
}

STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {COLORS["bg_base"]};
    color: {COLORS["text_primary"]};
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}}

/* Barra de herramientas estilo IDE */
QToolBar {{
    background-color: {COLORS["bg_elevated"]};
    border-bottom: 2px solid {COLORS["border"]};
    spacing: 5px;
    padding: 4px 8px;
}}

QToolBar::separator {{
    background-color: {COLORS["border"]};
    width: 1px;
    margin: 4px 6px;
}}

/* Botones sólidos con borde obsidiana */
QPushButton {{
    background-color: {COLORS["btn_bg"]};
    color: {COLORS["text_primary"]};
    border: 1.5px solid {COLORS["border"]};
    border-radius: 5px;
    padding: 4px 9px;
    font-weight: 600;
}}

QPushButton:hover {{
    background-color: {COLORS["btn_hover"]};
}}

QPushButton:pressed {{
    background-color: {COLORS["btn_pressed"]};
}}

QPushButton:disabled {{
    color: #98A2B3;
    background-color: #EDEFF2;
    border-color: #98A2B3;
}}

/* Botón Ensamblar (Verde sólido) */
QPushButton#btn_primary {{
    background-color: {COLORS["accent_sage"]};
    border: 1.5px solid #047857;
    color: #FFFFFF;
}}

QPushButton#btn_primary:hover {{
    background-color: #047857;
}}

/* Botón Ejecutar (Azul sólido) */
QPushButton#btn_run {{
    background-color: {COLORS["accent_blue"]};
    border: 1.5px solid #1E40AF;
    color: #FFFFFF;
}}

QPushButton#btn_run:hover {{
    background-color: #1E40AF;
}}

/* Botón Reset (Rojo sólido) */
QPushButton#btn_danger {{
    background-color: {COLORS["accent_error"]};
    border: 1.5px solid #B91C1C;
    color: #FFFFFF;
}}

QPushButton#btn_danger:hover {{
    background-color: #B91C1C;
}}

/* ComboBox y Entradas */
QComboBox, QLineEdit {{
    background-color: #FFFFFF;
    color: {COLORS["text_primary"]};
    border: 1.5px solid {COLORS["border"]};
    border-radius: 4px;
    padding: 4px 8px;
    font-weight: 500;
}}

QLineEdit:focus, QComboBox:focus {{
    border: 2px solid {COLORS["accent_blue"]};
}}

QComboBox QAbstractItemView {{
    background-color: #FFFFFF;
    color: {COLORS["text_primary"]};
    selection-background-color: {COLORS["bg_elevated"]};
    selection-color: {COLORS["text_primary"]};
    border: 1.5px solid {COLORS["border"]};
}}

/* Tarjetas de paneles */
QFrame#panel_card {{
    background-color: {COLORS["bg_panel"]};
    border: 1.5px solid {COLORS["border"]};
    border-radius: 6px;
}}

/* Editor .asm y Consola TTY */
QPlainTextEdit {{
    background-color: {COLORS["bg_panel"]};
    color: {COLORS["text_primary"]};
    border: none;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 13px;
    selection-background-color: #BFDBFE;
    selection-color: {COLORS["text_primary"]};
}}

/* Tablas (RAM y Traza RTL) */
QTableWidget {{
    background-color: {COLORS["bg_panel"]};
    color: {COLORS["text_primary"]};
    gridline-color: #C5CCD8;
    border: none;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 12px;
    selection-background-color: #DBEAFE;
    selection-color: {COLORS["text_primary"]};
}}

QHeaderView::section {{
    background-color: {COLORS["bg_elevated"]};
    color: {COLORS["text_primary"]};
    border: none;
    border-bottom: 1.5px solid {COLORS["border"]};
    border-right: 1px solid #9AA3B2;
    padding: 5px 6px;
    font-family: "Segoe UI", sans-serif;
    font-size: 11px;
    font-weight: 700;
}}

/* Splitters */
QSplitter::handle {{
    background-color: {COLORS["bg_base"]};
}}

QSplitter::handle:horizontal {{
    width: 6px;
}}

QSplitter::handle:vertical {{
    height: 6px;
}}
/* Scrollbars */
QScrollBar:vertical {{
    background: {COLORS["bg_base"]};
    width: 10px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background: #8B95A5;
    min-height: 24px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical:hover {{
    background: #647082;
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* Barra de Estado */
QStatusBar {{
    background-color: {COLORS["bg_elevated"]};
    color: {COLORS["text_primary"]};
    border-top: 1.5px solid {COLORS["border"]};
    font-size: 12px;
    font-weight: 500;
}}
"""
