# Paleta "Matte Slate Paper" (Tema Claro Opaco/Mate sin deslumbramiento, bordes obsidiana)
COLORS = {
    "bg_base": "#C5CDD8",       # Fondo general gris pizarra claro mate
    "bg_panel": "#DCE1E9",      # Superficie de paneles (gris perla opaco)
    "bg_card": "#E8ECF2",       # Tarjetas internas, inputs y TTY (sin blanco puro)
    "bg_elevated": "#B8C1CE",   # Barras y encabezados de paneles
    "border": "#1E222B",        # Borde obsidiana oscuro
    "text_primary": "#14171F",  # Negro tinta
    "text_muted": "#3E4859",    # Gris pizarra oscuro para etiquetas
    "accent_amber": "#D97706",  # Emisor / Bus activo / PC
    "amber_soft": "#F6D57E",    # Ámbar mate para fila PC
    "accent_sage": "#059669",   # Receptor / Señal activa / MAR
    "sage_soft": "#9BE5C4",     # Verde mate para fila MAR
    "accent_blue": "#1D4ED8",   # Ejecutar
    "accent_error": "#DC2626",  # HALT / Errores / Reset
    "error_soft": "#F5B8B8",    # Rojo mate para errores
    "btn_bg": "#E8ECF2",
    "btn_hover": "#D4DBE6",
    "btn_pressed": "#C2CBD8",
}

STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {COLORS["bg_base"]};
    color: {COLORS["text_primary"]};
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}}

/* Contenedores superiores (sin inline stylesheet para no romper los botones) */
QFrame#barra_botones {{
    background-color: {COLORS["bg_elevated"]};
    border: 1.5px solid {COLORS["border"]};
    border-radius: 6px;
}}

QFrame#barra_estado {{
    background-color: {COLORS["bg_panel"]};
    border: 1.5px solid {COLORS["border"]};
    border-radius: 6px;
}}

QFrame#grupo_controles {{
    background-color: {COLORS["bg_panel"]};
    border: 1.5px solid {COLORS["border"]};
    border-radius: 6px;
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
    color: #7D8796;
    background-color: #CFD5DF;
    border-color: #7D8796;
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

QComboBox QAbstractItemView, QListView {{
    background-color: {COLORS["bg_card"]};
    color: {COLORS["text_primary"]};
    selection-background-color: {COLORS["accent_blue"]};
    selection-color: #FFFFFF;
    border: 1.5px solid {COLORS["border"]};
    outline: none;
}}

QComboBox QAbstractItemView::item {{
    padding: 4px 8px;
    background-color: {COLORS["bg_card"]};
    color: {COLORS["text_primary"]};
}}

QComboBox QAbstractItemView::item:hover,
QComboBox QAbstractItemView::item:selected {{
    background-color: {COLORS["accent_blue"]};
    color: #FFFFFF;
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
    selection-background-color: #93C5FD;
    selection-color: {COLORS["text_primary"]};
}}

/* Tablas (RAM y Traza RTL) */
QTableWidget {{
    background-color: {COLORS["bg_panel"]};
    color: {COLORS["text_primary"]};
    gridline-color: #B0B9C7;
    border: none;
    font-family: "Cascadia Code", "Consolas", "Courier New", monospace;
    font-size: 12px;
    selection-background-color: #BFDBFE;
    selection-color: {COLORS["text_primary"]};
}}

QHeaderView::section {{
    background-color: {COLORS["bg_elevated"]};
    color: {COLORS["text_primary"]};
    border: none;
    border-bottom: 1.5px solid {COLORS["border"]};
    border-right: 1px solid #8A94A6;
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
    background: #7B8698;
    min-height: 24px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical:hover {{
    background: #5A6577;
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
