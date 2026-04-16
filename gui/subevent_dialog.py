from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLineEdit, QDateEdit, QTimeEdit, QDialogButtonBox
from PyQt6.QtCore import Qt
from datetime import date, time


class SubEventDialog(QDialog):
    def __init__(self, parent_event, subevent=None, parent=None):
        super().__init__(parent)
        self.parent_event = parent_event
        self.subevent = subevent
        self.setWindowTitle("编辑子事件" if subevent else "添加子事件")
        self.setMinimumWidth(400)
        self._init_ui()
        if subevent:
            self._load_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        form = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("输入子事件标题")
        form.addRow("标题:", self.title_input)

        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(self.parent_event.start_date if self.parent_event else date.today())
        form.addRow("开始日期:", self.start_date)

        self.start_time = QTimeEdit()
        self.start_time.setDisplayFormat("HH:mm")
        if self.parent_event and self.parent_event.start_time:
            self.start_time.setTime(self.parent_event.start_time)
        form.addRow("开始时间:", self.start_time)

        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(self.parent_event.end_date if self.parent_event else date.today())
        form.addRow("结束日期:", self.end_date)

        self.end_time = QTimeEdit()
        self.end_time.setDisplayFormat("HH:mm")
        if self.parent_event and self.parent_event.end_time:
            self.end_time.setTime(self.parent_event.end_time)
        form.addRow("结束时间:", self.end_time)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_data(self):
        self.title_input.setText(self.subevent.title)
        self.start_date.setDate(self.subevent.start_date)
        if self.subevent.start_time:
            self.start_time.setTime(self.subevent.start_time)
        self.end_date.setDate(self.subevent.end_date)
        if self.subevent.end_time:
            self.end_time.setTime(self.subevent.end_time)

    def get_subevent_data(self) -> dict:
        return {
            "title": self.title_input.text().strip(),
            "start_date": self.start_date.date().toPyDate(),
            "start_time": self.start_time.time().toPyTime(),
            "end_date": self.end_date.date().toPyDate(),
            "end_time": self.end_time.time().toPyTime(),
        }
