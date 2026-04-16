from PyQt6.QtGui import QColor, QPalette, QFont
from PyQt6.QtCore import Qt


class Colors:
    PRIMARY = "#4A90D9"
    PRIMARY_DARK = "#357ABD"
    SECONDARY = "#5C6BC0"
    ACCENT = "#26A69A"

    BACKGROUND = "#FFFFFF"
    BACKGROUND_ALT = "#F5F5F5"
    SURFACE = "#FAFAFA"

    TEXT_PRIMARY = "#212121"
    TEXT_SECONDARY = "#757575"
    TEXT_DISABLED = "#BDBDBD"

    BORDER = "#E0E0E0"
    BORDER_LIGHT = "#EEEEEE"

    SUCCESS = "#4CAF50"
    WARNING = "#FF9800"
    ERROR = "#F44336"

    PRIORITY_HIGH = "#E74C3C"
    PRIORITY_MEDIUM = "#F39C12"
    PRIORITY_LOW = "#27AE60"

    EVENT_COLORS = [
        "#4A90D9", "#E74C3C", "#27AE60", "#9B59B6",
        "#F39C12", "#1ABC9C", "#E91E63", "#00BCD4"
    ]


class Fonts:
    NORMAL = QFont("Segoe UI", 10)
    TITLE = QFont("Segoe UI", 14, QFont.Weight.Bold)
    SUBTITLE = QFont("Segoe UI", 12, QFont.Weight.Medium)
    SMALL = QFont("Segoe UI", 8)
    MONOSPACE = QFont("Consolas", 9)


def get_light_palette() -> QPalette:
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(Colors.BACKGROUND))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.Base, QColor(Colors.SURFACE))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(Colors.BACKGROUND_ALT))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(Colors.PRIMARY))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(Colors.BACKGROUND))
    palette.setColor(QPalette.ColorRole.Text, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.Button, QColor(Colors.BACKGROUND_ALT))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(Colors.TEXT_PRIMARY))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(Colors.BACKGROUND))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(Colors.PRIMARY))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(Colors.BACKGROUND))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(Colors.TEXT_DISABLED))
    return palette


LIGHT_STYLESHEET = """
QMainWindow {
    background-color: #FFFFFF;
}

QWidget {
    font-family: "Segoe UI", sans-serif;
    font-size: 10pt;
}

QPushButton {
    background-color: #4A90D9;
    color: white;
    border: none;
    border-radius: 4px;
    padding: 8px 16px;
    min-width: 80px;
}

QPushButton:hover {
    background-color: #357ABD;
}

QPushButton:pressed {
    background-color: #2E6DA4;
}

QPushButton:disabled {
    background-color: #BDBDBD;
}

QPushButton#secondary {
    background-color: transparent;
    color: #4A90D9;
    border: 1px solid #4A90D9;
}

QPushButton#secondary:hover {
    background-color: #E3F2FD;
}

QLineEdit, QTextEdit, QDateEdit, QTimeEdit {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    padding: 6px 10px;
    color: #212121;
}

QLineEdit:focus, QTextEdit:focus, QDateEdit:focus, QTimeEdit:focus {
    border: 2px solid #4A90D9;
}

QLineEdit::placeholder {
    color: #BDBDBD;
}

QComboBox {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    padding: 6px 10px;
}

QComboBox:hover {
    border: 1px solid #4A90D9;
}

QComboBox::drop-down {
    border: none;
    width: 20px;
}

QListWidget {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    padding: 4px;
}

QListWidget::item {
    padding: 6px 10px;
    border-radius: 4px;
}

QListWidget::item:selected {
    background-color: #E3F2FD;
    color: #4A90D9;
}

QListWidget::item:hover {
    background-color: #F5F5F5;
}

QLabel {
    color: #212121;
}

QLabel#title {
    font-size: 14pt;
    font-weight: bold;
    color: #212121;
}

QLabel#subtitle {
    font-size: 12pt;
    font-weight: medium;
    color: #757575;
}

QToolButton {
    background-color: transparent;
    border: none;
    border-radius: 4px;
    padding: 6px;
}

QToolButton:hover {
    background-color: #E3F2FD;
}

QScrollBar:vertical {
    background-color: #F5F5F5;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #9E9E9E;
}

QScrollBar:horizontal {
    background-color: #F5F5F5;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #BDBDBD;
    border-radius: 5px;
    min-width: 30px;
}

QTabWidget::pane {
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    background-color: white;
}

QTabBar::tab {
    background-color: #F5F5F5;
    padding: 8px 20px;
    margin-right: 2px;
    border-top-left-radius: 4px;
    border-top-right-radius: 4px;
}

QTabBar::tab:selected {
    background-color: white;
    border-bottom: 2px solid #4A90D9;
}

QTabBar::tab:hover {
    background-color: #EEEEEE;
}

QMenuBar {
    background-color: #FAFAFA;
    border-bottom: 1px solid #E0E0E0;
}

QMenuBar::item {
    padding: 6px 12px;
    background-color: transparent;
}

QMenuBar::item:selected {
    background-color: #E3F2FD;
}

QMenu {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
}

QMenu::item {
    padding: 6px 30px;
}

QMenu::item:selected {
    background-color: #E3F2FD;
}

QDialog {
    background-color: white;
}

QGroupBox {
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    margin-top: 10px;
    padding-top: 10px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 5px;
    color: #757575;
}

QCheckBox {
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 3px;
    border: 2px solid #BDBDBD;
}

QCheckBox::indicator:checked {
    background-color: #4A90D9;
    border-color: #4A90D9;
}

QRadioButton {
    spacing: 8px;
}

QRadioButton::indicator {
    width: 18px;
    height: 18px;
    border-radius: 9px;
    border: 2px solid #BDBDBD;
}

QRadioButton::indicator:checked {
    background-color: #4A90D9;
    border-color: #4A90D9;
}

QSpinBox, QDoubleSpinBox {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 4px;
    padding: 4px;
}

QSpinBox:focus, QDoubleSpinBox:focus {
    border: 2px solid #4A90D9;
}

QCalendarWidget {
    background-color: white;
}

QCalendarWidget QToolButton {
    color: #212121;
}

QCalendarWidget QMenu {
    background-color: white;
}

QCalendarWidget QSpinBox {
    background-color: white;
}

QCalendarWidget QAbstractItemView {
    background-color: white;
    selection-background-color: #4A90D9;
}
"""


CALENDAR_STYLESHEET = """
QFrame#calendar_day {
    background-color: transparent;
    border: none;
}

QFrame#calendar_day:selected {
    background-color: #E3F2FD;
    border-radius: 4px;
}

QFrame#calendar_day:has-event {
    background-color: #FFF3E0;
    border-radius: 4px;
}

QLabel#day_number {
    font-size: 12pt;
    color: #212121;
    alignment: align center;
}

QLabel#day_number#today {
    color: #4A90D9;
    font-weight: bold;
}

QLabel#day_number#other_month {
    color: #BDBDBD;
}
"""


GANTT_STYLESHEET = """
QFrame#task_row {
    background-color: transparent;
    border-bottom: 1px solid #EEEEEE;
}

QFrame#task_row:hover {
    background-color: #F5F5F5;
}

QFrame#task_row:selected {
    background-color: #E3F2FD;
}

QFrame#task_bar {
    border-radius: 4px;
    min-height: 24px;
}

QFrame#milestone {
    width: 16px;
    height: 16px;
    background-color: #9B59B6;
    border-radius: 8px;
}
"""


EVENT_LIST_STYLESHEET = """
QFrame#event_item {
    background-color: white;
    border: 1px solid #E0E0E0;
    border-radius: 6px;
    padding: 10px;
    margin: 4px 0;
}

QFrame#event_item:selected {
    border-color: #4A90D9;
    background-color: #F0F7FF;
}

QFrame#event_item:hover {
    border-color: #90CAF9;
}

QFrame#priority_indicator {
    min-width: 4px;
    max-width: 4px;
    border-radius: 2px;
    background-color: #F39C12;
}
"""
