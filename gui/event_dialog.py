from datetime import date, time, datetime
from typing import Optional

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QLabel, QComboBox, QSpinBox,
    QDateEdit, QTimeEdit, QCheckBox, QPushButton,
    QDialogButtonBox, QFrame, QColorDialog, QGroupBox,
    QMessageBox, QListWidget
)

from models.event import Event, Priority, RepeatType
from services.data_service import DataService
from gui.styles import Colors


class EventDialog(QDialog):
    def __init__(self, event: Optional[Event] = None, parent=None):
        super().__init__(parent)
        self.event = event
        self.data_service = DataService()
        self.is_editing = event is not None

        self.setWindowTitle("编辑事件" if self.is_editing else "新建事件")
        self.setMinimumWidth(500)
        self.setMinimumHeight(600)

        self._init_ui()
        self._populate_categories()
        self._load_event_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        basic_group = QGroupBox("基本信息")
        basic_layout = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("输入事件标题")
        self.title_input.setMinimumWidth(300)
        basic_layout.addRow("标题:", self.title_input)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("输入事件描述（可选）")
        self.description_input.setMaximumHeight(80)
        basic_layout.addRow("描述:", self.description_input)

        self.category_combo = QComboBox()
        self.category_combo.setMinimumWidth(200)
        self.category_combo.setMinimumHeight(28)
        basic_layout.addRow("分类:", self.category_combo)

        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)

        time_group = QGroupBox("时间设置")
        time_layout = QFormLayout()

        self.all_day_check = QCheckBox("全天事件")
        self.all_day_check.setStyleSheet("QCheckBox { padding: 6px 0; }")
        self.all_day_check.setFixedHeight(28)
        self.all_day_check.stateChanged.connect(self._on_all_day_changed)
        time_layout.addRow("", self.all_day_check)

        self.start_date_edit = QDateEdit()
        self.start_date_edit.setCalendarPopup(True)
        self.start_date_edit.setDate(date.today())
        self.start_date_edit.setMinimumHeight(28)
        time_layout.addRow("开始日期:", self.start_date_edit)

        self.start_time_edit = QTimeEdit()
        self.start_time_edit.setDisplayFormat("HH:mm")
        self.start_time_edit.setMinimumHeight(28)
        time_layout.addRow("开始时间:", self.start_time_edit)

        self.end_date_edit = QDateEdit()
        self.end_date_edit.setCalendarPopup(True)
        self.end_date_edit.setDate(date.today())
        self.end_date_edit.setMinimumHeight(28)
        time_layout.addRow("结束日期:", self.end_date_edit)

        self.end_time_edit = QTimeEdit()
        self.end_time_edit.setDisplayFormat("HH:mm")
        self.end_time_edit.setMinimumHeight(28)
        time_layout.addRow("结束时间:", self.end_time_edit)

        self.is_milestone_check = QCheckBox("标记为里程碑")
        self.is_milestone_check.setStyleSheet("QCheckBox { padding: 6px 0; }")
        self.is_milestone_check.setFixedHeight(28)
        time_layout.addRow("", self.is_milestone_check)

        time_group.setLayout(time_layout)
        layout.addWidget(time_group)

        progress_group = QGroupBox("进度设置")
        progress_layout = QFormLayout()

        self.progress_spin = QSpinBox()
        self.progress_spin.setRange(0, 100)
        self.progress_spin.setSuffix(" %")
        self.progress_spin.setValue(0)
        self.progress_spin.setMinimumHeight(28)
        progress_layout.addRow("完成进度:", self.progress_spin)

        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)

        options_group = QGroupBox("选项设置")
        options_layout = QFormLayout()

        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["重要紧急", "重要不紧急", "不重要紧急", "不重要不紧急"])
        self.priority_combo.setCurrentIndex(1)
        self.priority_combo.setMinimumHeight(28)
        options_layout.addRow("优先级:", self.priority_combo)

        self.repeat_combo = QComboBox()
        self.repeat_combo.addItems(["不重复", "每日", "每周", "每月"])
        self.repeat_combo.setMinimumHeight(28)
        options_layout.addRow("重复:", self.repeat_combo)

        self.reminder_spin = QSpinBox()
        self.reminder_spin.setRange(0, 1440)
        self.reminder_spin.setSuffix(" 分钟")
        self.reminder_spin.setValue(15)
        self.reminder_spin.setMinimumHeight(28)
        options_layout.addRow("提前提醒:", self.reminder_spin)

        color_layout = QHBoxLayout()
        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(60, 30)
        self.color_btn.clicked.connect(self._choose_color)
        color_layout.addWidget(self.color_btn)
        color_layout.addWidget(QLabel("点击选择颜色"))
        color_layout.addStretch()
        options_layout.addRow("事件颜色:", color_layout)

        self.completed_check = QCheckBox("标记为已完成")
        options_layout.addRow("", self.completed_check)

        options_group.setLayout(options_layout)
        layout.addWidget(options_group)

        self.subevents_group = QGroupBox("子事件")
        subevents_layout = QVBoxLayout()

        self.subevents_list = QListWidget()
        self.subevents_list.setMaximumHeight(120)
        subevents_layout.addWidget(self.subevents_list)

        subevents_btn_layout = QHBoxLayout()
        add_subevent_btn = QPushButton("+ 添加子事件")
        add_subevent_btn.clicked.connect(self._add_subevent)
        remove_subevent_btn = QPushButton("删除选中")
        remove_subevent_btn.clicked.connect(self._remove_subevent)
        subevents_btn_layout.addWidget(add_subevent_btn)
        subevents_btn_layout.addWidget(remove_subevent_btn)
        subevents_btn_layout.addStretch()
        subevents_layout.addLayout(subevents_btn_layout)

        self.subevents_group.setLayout(subevents_layout)
        layout.addWidget(self.subevents_group)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_accepted)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._on_all_day_changed(Qt.CheckState.Unchecked.value)

    def _populate_categories(self):
        categories = self.data_service.get_categories()
        self.category_combo.clear()
        self.category_combo.addItem("无分类", None)
        for cat in categories:
            name = f"{cat.name} (默认)" if cat.is_default else cat.name
            self.category_combo.addItem(name, cat.id)

    def _load_event_data(self):
        if not self.event:
            self.color = QColor(Colors.PRIMARY)
            self._update_color_button()
            categories = self.data_service.get_categories()
            for i, cat in enumerate(categories):
                if cat.is_default:
                    self.category_combo.setCurrentIndex(i + 1)
                    break
            return

        self.title_input.setText(self.event.title)
        self.description_input.setText(self.event.description)

        index = self.category_combo.findData(self.event.category_id)
        if index >= 0:
            self.category_combo.setCurrentIndex(index)

        self.start_date_edit.setDate(self.event.start_date)
        self.end_date_edit.setDate(self.event.end_date)

        if self.event.start_time:
            self.start_time_edit.setTime(self.event.start_time)
        if self.event.end_time:
            self.end_time_edit.setTime(self.event.end_time)

        self.all_day_check.setChecked(self.event.start_time is None and self.event.end_time is None)

        self.is_milestone_check.setChecked(self.event.is_milestone)
        self.progress_spin.setValue(self.event.progress)

        priority_map = {"important_urgent": 0, "important_not_urgent": 1, "not_important_urgent": 2, "not_important_not_urgent": 3}
        self.priority_combo.setCurrentIndex(priority_map.get(self.event.priority.value, 1))

        repeat_map = {"none": 0, "daily": 1, "weekly": 2, "monthly": 3}
        self.repeat_combo.setCurrentIndex(repeat_map.get(self.event.repeat.value, 0))

        self.reminder_spin.setValue(self.event.reminder)
        self.completed_check.setChecked(self.event.completed)

        self.color = QColor(self.event.color)
        self._update_color_button()

        self._load_subevents()

    def _update_color_button(self):
        self.color_btn.setStyleSheet(f"background-color: {self.color.name()}; border: 1px solid #E0E0E0;")

    def _choose_color(self):
        color = QColorDialog.getColor(self.color, self, "选择事件颜色")
        if color.isValid():
            self.color = color
            self._update_color_button()

    def _on_all_day_changed(self, state):
        is_all_day = bool(state)
        self.start_time_edit.setEnabled(not is_all_day)
        self.end_time_edit.setEnabled(not is_all_day)

    def _add_subevent(self):
        from gui.subevent_dialog import SubEventDialog
        dialog = SubEventDialog(self.event if self.event else None, parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_subevent_data()
            subevent = Event(
                title=data["title"],
                start_date=data["start_date"],
                start_time=data["start_time"],
                end_date=data["end_date"],
                end_time=data["end_time"],
                category_id=self.event.category_id if self.event else None,
                color=self.event.color if self.event else "#4A90D9",
                parent_id=self.event.id if self.event else None
            )
            if not hasattr(self, '_subevents'):
                self._subevents = []
            self._subevents.append(subevent)
            self._refresh_subevents_list()

    def _remove_subevent(self):
        current = self.subevents_list.currentRow()
        if current >= 0 and hasattr(self, '_subevents'):
            self._subevents.pop(current)
            self._refresh_subevents_list()

    def _refresh_subevents_list(self):
        self.subevents_list.clear()
        if hasattr(self, '_subevents'):
            for se in self._subevents:
                from utils.helpers import format_time
                start = format_time(se.start_time) if se.start_time else ""
                text = f"{se.title} ({se.start_date} {start})"
                self.subevents_list.addItem(text)

    def _load_subevents(self):
        if self.event:
            self._subevents = self.data_service.get_subevents(self.event.id)
            self._refresh_subevents_list()

    def _on_accepted(self):
        if not self.title_input.text().strip():
            QMessageBox.warning(self, "输入错误", "请输入事件标题！")
            self.title_input.setFocus()
            return

        if hasattr(self, '_subevents'):
            for se in self._subevents:
                if se.id not in [e.id for e in self.data_service.get_events()]:
                    self.data_service.add_event(se)

        self.accept()

    def get_event(self) -> Event:
        if self.event:
            event = self.event
        else:
            event = Event(title="")

        event.title = self.title_input.text().strip()
        event.description = self.description_input.toPlainText().strip()
        event.category_id = self.category_combo.currentData()

        event.start_date = self.start_date_edit.date().toPyDate()
        event.end_date = self.end_date_edit.date().toPyDate()

        if self.all_day_check.isChecked():
            event.start_time = None
            event.end_time = None
        else:
            event.start_time = self.start_time_edit.time().toPyTime()
            event.end_time = self.end_time_edit.time().toPyTime()

        event.is_milestone = self.is_milestone_check.isChecked()
        event.progress = self.progress_spin.value()

        priority_map = [Priority.IMPORTANT_URGENT, Priority.IMPORTANT_NOT_URGENT, Priority.NOT_IMPORTANT_URGENT, Priority.NOT_IMPORTANT_NOT_URGENT]
        event.priority = priority_map[self.priority_combo.currentIndex()]

        repeat_map = [RepeatType.NONE, RepeatType.DAILY, RepeatType.WEEKLY, RepeatType.MONTHLY]
        event.repeat = repeat_map[self.repeat_combo.currentIndex()]

        event.reminder = self.reminder_spin.value()
        event.completed = self.completed_check.isChecked()
        event.color = self.color.name()

        return event
