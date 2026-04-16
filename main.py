import sys

from PyQt6.QtWidgets import QApplication

from gui.main_window import MainWindow
from gui.styles import get_light_palette


def main():
    app = QApplication(sys.argv)

        app.setApplicationName("时间派")
        app.setOrganizationName("时间派")
        app.setOrganizationDomain("shijianpai.local")

    app.setPalette(get_light_palette())

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
