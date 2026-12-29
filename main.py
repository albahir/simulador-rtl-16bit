import os
import sys

from PySide6.QtWidgets import QApplication
from gui.main_window import MainWindow


def main() -> None:
    ruta_raiz = os.path.dirname(os.path.abspath(__file__))
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    ventana = MainWindow(ruta_raiz=ruta_raiz)
    ventana.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
