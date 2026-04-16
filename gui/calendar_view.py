from datetime import date, timedelta
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QButtonGroup
)

from models.event import Event
from services.data_service import DataService
from utils.helpers import (
    get_month_calendar_dates, get_week_dates, WEEKDAYS, MONTHS,
    is_today, is_same_day, format_time, format_date
)
from gui.styles import Colors


class CalendarDayWidget(QFrame):
    clicked = pyqtSignal(date)

    def __init__(self, day_date: date, parent=None):
        super().__init__(parent)
        self.day_date = day_date
        self.events: list = []
        self.setObjectName("calendar_day")
        self.setFixedSize(100, 100)
        self.setFrameStyle(QFrame.Shape.NoFrame)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(QPen(QColor("#E0E0E0")))
        painter.setBrush(QBrush(QColor("#FAFAFA")))
        painter.drawRect(0, 0, self.width(), self.height())

        if self.day_date:
            text_color = Colors.PRIMARY if is_today(self.day_date) else Colors.TEXT_PRIMARY
            painter.setPen(QPen(QColor(text_color)))
            font = painter.font()
            font.setPointSize(10)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(5, 5, self.width() - 10, 20, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(self.day_date.day))

        y_offset = 28
        max_events = 3
        display_events = self.events[:max_events] if len(self.events) > max_events else self.events
        for ev in display_events:
            color = QColor(ev.color)
            painter.setPen(QPen(QColor("#CCCCCC"), 1))
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(4, y_offset, self.width() - 8, 16, 2, 2)

            painter.setPen(QPen(QColor(Colors.TEXT_PRIMARY)))
            font = painter.font()
            font.setPointSize(8)
            painter.setFont(font)
            text = ev.title[:8] + (".." if len(ev.title) > 8 else "")
            painter.drawText(6, y_offset + 12, self.width() - 12, 10, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)
            y_offset += 18

        if len(self.events) > max_events:
            painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))
            font = painter.font()
            font.setPointSize(7)
            painter.setFont(font)
            painter.drawText(5, y_offset + 2, f"+{len(self.events) - max_events} 更多")

        super().paintEvent(event)

    def mousePressEvent(self, event):
        self.clicked.emit(self.day_date)
        super().mousePressEvent(event)


class WeekDayWidget(QFrame):
    clicked = pyqtSignal(date)

    def __init__(self, day_date: date, parent=None):
        super().__init__(parent)
        self.day_date = day_date
        self.events: list = []
        self.setObjectName("week_day")
        self.setMinimumHeight(120)
        self.setFrameStyle(QFrame.Shape.NoFrame)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(QPen(QColor("#E0E0E0")))
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)

        if self.day_date:
            bg_color = Colors.PRIMARY if is_today(self.day_date) else Colors.TEXT_SECONDARY
            painter.setPen(QPen(QColor(bg_color)))
            font = painter.font()
            font.setPointSize(11)
            font.setBold(True)
            painter.setFont(font)
            day_name = WEEKDAYS[self.day_date.weekday()]
            painter.drawText(5, 5, self.width() - 10, 20, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, f"{self.day_date.day} {day_name}")

        y_offset = 30
        for ev in self.events:
            color = QColor(ev.color)
            painter.setPen(QPen(QColor("#CCCCCC"), 1))
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(4, y_offset, self.width() - 8, 20, 2, 2)

            painter.setPen(QPen(QColor(Colors.TEXT_PRIMARY)))
            font = painter.font()
            font.setPointSize(9)
            painter.setFont(font)
            time_str = format_time(ev.start_time) if ev.start_time else ""
            text = f"{time_str} {ev.title}" if time_str else ev.title
            text = text[:12] + (".." if len(text) > 12 else "")
            painter.drawText(6, y_offset + 14, self.width() - 12, 12, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)
            y_offset += 24

        super().paintEvent(event)

    def mousePressEvent(self, event):
        self.clicked.emit(self.day_date)
        super().mousePressEvent(event)


class DayDetailWidget(QFrame):
    clicked = pyqtSignal(date)

    def __init__(self, day_date: date, parent=None):
        super().__init__(parent)
        self.day_date = day_date
        self.events: list = []
        self.setObjectName("day_detail")
        self.setMinimumHeight(400)
        self.setFrameStyle(QFrame.Shape.NoFrame)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.setPen(QPen(QColor("#E0E0E0")))
        painter.setBrush(QBrush(QColor("#FFFFFF")))
        painter.drawRect(0, 0, self.width() - 1, self.height() - 1)

        if self.day_date:
            bg_color = Colors.PRIMARY if is_today(self.day_date) else Colors.TEXT_SECONDARY
            painter.setPen(QPen(QColor(bg_color)))
            font = painter.font()
            font.setPointSize(16)
            font.setBold(True)
            painter.setFont(font)
            painter.drawText(10, 10, self.width() - 20, 30, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, f"{format_date(self.day_date)}")

            painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))
            font.setPointSize(10)
            painter.setFont(font)
            weekday = WEEKDAYS[self.day_date.weekday()]
            painter.drawText(10, 40, self.width() - 20, 20, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, weekday)

        y_offset = 75
        painter.setPen(QPen(QColor("#E0E0E0")))
        painter.drawLine(10, y_offset, self.width() - 10, y_offset)

        y_offset += 10
        for ev in self.events:
            color = QColor(ev.color)
            painter.setPen(QPen(QColor(color), 3))
            painter.drawLine(10, y_offset, 10, y_offset + 30)

            painter.setPen(QPen(QColor(color), 1))
            painter.setBrush(QBrush(color))
            painter.drawRoundedRect(20, y_offset, self.width() - 30, 30, 3, 3)

            painter.setPen(QPen(QColor(Colors.TEXT_PRIMARY)))
            font = painter.font()
            font.setPointSize(10)
            font.setBold(True)
            painter.setFont(font)
            title = ev.title[:20] + (".." if len(ev.title) > 20 else "")
            painter.drawText(25, y_offset + 10, self.width() - 35, 15, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, title)

            if ev.start_time or ev.end_time:
                time_str = ""
                if ev.start_time:
                    time_str = format_time(ev.start_time)
                if ev.end_time:
                    time_str += f" - {format_time(ev.end_time)}"
                painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))
                font.setPointSize(9)
                font.setBold(False)
                painter.setFont(font)
                painter.drawText(25, y_offset + 22, self.width() - 35, 12, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, time_str)

            y_offset += 40

        if not self.events:
            painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))
            font = painter.font()
            font.setPointSize(12)
            painter.setFont(font)
            painter.drawText(0, y_offset, self.width(), 30, Qt.AlignmentFlag.AlignCenter, "今日无事件")

        super().paintEvent(event)

    def mousePressEvent(self, event):
        self.clicked.emit(self.day_date)
        super().mousePressEvent(event)


class CalendarView(QWidget):
    date_changed = pyqtSignal(date)
    event_double_clicked = pyqtSignal(Event)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_date = date.today()
        self.selected_date = date.today()
        self.events: list = []
        self.view_mode = "month"
        self.data_service = DataService()

        self._init_ui()
        self._load_events()
        self._update_calendar()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        header = self._create_header()
        main_layout.addLayout(header)

        self.view_stack = QVBoxLayout()
        main_layout.addLayout(self.view_stack)

        self._create_month_view()

    def _create_header(self) -> QHBoxLayout:
        layout = QHBoxLayout()

        view_group = QButtonGroup()
        self.day_view_btn = QPushButton("日")
        self.day_view_btn.setFixedSize(40, 32)
        self.day_view_btn.setCheckable(True)
        self.day_view_btn.clicked.connect(lambda: self._set_view_mode("day"))
        view_group.addButton(self.day_view_btn)
        layout.addWidget(self.day_view_btn)

        self.week_view_btn = QPushButton("周")
        self.week_view_btn.setFixedSize(40, 32)
        self.week_view_btn.setCheckable(True)
        self.week_view_btn.clicked.connect(lambda: self._set_view_mode("week"))
        view_group.addButton(self.week_view_btn)
        layout.addWidget(self.week_view_btn)

        self.month_view_btn = QPushButton("月")
        self.month_view_btn.setFixedSize(40, 32)
        self.month_view_btn.setCheckable(True)
        self.month_view_btn.setChecked(True)
        self.month_view_btn.clicked.connect(lambda: self._set_view_mode("month"))
        view_group.addButton(self.month_view_btn)
        layout.addWidget(self.month_view_btn)

        layout.addSpacing(10)

        self.day_prev_btn = QPushButton("◀◀")
        self.day_prev_btn.setFixedSize(36, 32)
        self.day_prev_btn.clicked.connect(self._prev_day)
        layout.addWidget(self.day_prev_btn)

        self.prev_btn = QPushButton("◀")
        self.prev_btn.setFixedSize(36, 32)
        self.prev_btn.clicked.connect(self._prev_period)
        layout.addWidget(self.prev_btn)

        self.period_label = QLabel()
        self.period_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.period_label.setStyleSheet("font-size: 14pt; font-weight: bold; min-width: 200px;")
        layout.addWidget(self.period_label)

        self.next_btn = QPushButton("▶")
        self.next_btn.setFixedSize(36, 32)
        self.next_btn.clicked.connect(self._next_period)
        layout.addWidget(self.next_btn)

        self.day_next_btn = QPushButton("▶▶")
        self.day_next_btn.setFixedSize(36, 32)
        self.day_next_btn.clicked.connect(self._next_day)
        layout.addWidget(self.day_next_btn)

        layout.addStretch()

        self.today_btn = QPushButton("今天")
        self.today_btn.setFixedSize(60, 32)
        self.today_btn.clicked.connect(self._go_today)
        layout.addWidget(self.today_btn)

        return layout

    def _clear_view_stack(self):
        while self.view_stack.count():
            item = self.view_stack.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _create_month_view(self):
        self._clear_view_stack()

        weekday_labels = self._create_weekday_labels()
        self.view_stack.addLayout(weekday_labels)

        self.calendar_grid = QGridLayout()
        self.calendar_grid.setSpacing(2)
        self.view_stack.addLayout(self.calendar_grid)

        self.day_widgets = []
        for i in range(6):
            row = []
            for j in range(7):
                widget = CalendarDayWidget(self.current_date)
                widget.clicked.connect(self._on_day_clicked)
                self.calendar_grid.addWidget(widget, i, j)
                row.append(widget)
            self.day_widgets.append(row)

        self._update_month_view()

    def _create_week_view(self):
        self._clear_view_stack()

        week_layout = QHBoxLayout()
        week_layout.setSpacing(2)

        week_dates = get_week_dates(self.current_date)
        self.week_widgets = []

        for day_date in week_dates:
            widget = WeekDayWidget(day_date)
            widget.clicked.connect(self._on_day_clicked)
            week_layout.addWidget(widget)
            self.week_widgets.append(widget)

        self.view_stack.addLayout(week_layout)
        self._update_week_view()

    def _create_day_view(self):
        self._clear_view_stack()

        self.day_detail_widget = DayDetailWidget(self.current_date)
        self.day_detail_widget.clicked.connect(self._on_day_clicked)
        self.view_stack.addWidget(self.day_detail_widget)

        self._update_day_view()

    def _set_view_mode(self, mode: str):
        if self.view_mode == mode:
            return
        self.view_mode = mode

        self.day_view_btn.setChecked(mode == "day")
        self.week_view_btn.setChecked(mode == "week")
        self.month_view_btn.setChecked(mode == "month")

        if mode == "day":
            self._create_day_view()
        elif mode == "week":
            self._create_week_view()
        else:
            self._create_month_view()

        self._update_calendar()

    def _create_weekday_labels(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setSpacing(2)

        for weekday in WEEKDAYS:
            label = QLabel(weekday)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setStyleSheet("color: #757575; font-weight: bold; padding: 5px;")
            label.setMinimumHeight(25)
            layout.addWidget(label)

        return layout

    def _load_events(self):
        self.events = self.data_service.get_events()

    def _update_calendar(self):
        if self.view_mode == "day":
            self._update_day_view()
        elif self.view_mode == "week":
            self._update_week_view()
        else:
            self._update_month_view()

        self.date_changed.emit(self.selected_date)

    def _update_month_view(self):
        year = self.current_date.year
        month = self.current_date.month

        self.period_label.setText(f"{year}年 {MONTHS[month - 1]}")
        self.prev_btn.setText("◀")
        self.next_btn.setText("▶")

        dates = get_month_calendar_dates(year, month)

        for i in range(6):
            for j in range(7):
                if i < len(dates) and j < len(dates[i]):
                    day_date = dates[i][j]
                    widget = self.day_widgets[i][j]
                    widget.day_date = day_date
                    widget.events = [e for e in self.events
                                    if e.start_date <= day_date <= e.end_date]
                    widget.update()
                else:
                    self.day_widgets[i][j].day_date = None
                    self.day_widgets[i][j].events = []

    def _update_week_view(self):
        week_dates = get_week_dates(self.current_date)
        start_date = week_dates[0]
        end_date = week_dates[6]

        self.period_label.setText(f"{format_date(start_date)} - {format_date(end_date)}")
        self.prev_btn.setText("◀")
        self.next_btn.setText("▶")

        for i, widget in enumerate(self.week_widgets):
            if i < len(week_dates):
                widget.day_date = week_dates[i]
                widget.events = [e for e in self.events
                                if e.start_date <= week_dates[i] <= e.end_date]
                widget.update()

    def _update_day_view(self):
        self.period_label.setText(format_date(self.current_date))
        self.prev_btn.setText("◀")
        self.next_btn.setText("▶")

        self.day_detail_widget.day_date = self.current_date
        self.day_detail_widget.events = [e for e in self.events
                                         if e.start_date <= self.current_date <= e.end_date]
        self.day_detail_widget.update()

    def _prev_period(self):
        if self.view_mode == "day":
            self.current_date = self.current_date - timedelta(days=1)
        elif self.view_mode == "week":
            self.current_date = self.current_date - timedelta(weeks=1)
        else:
            month = self.current_date.month - 1
            year = self.current_date.year
            if month < 1:
                month = 12
                year -= 1
            self.current_date = date(year, month, 1)
        self._update_calendar()

    def _next_period(self):
        if self.view_mode == "day":
            self.current_date = self.current_date + timedelta(days=1)
        elif self.view_mode == "week":
            self.current_date = self.current_date + timedelta(weeks=1)
        else:
            month = self.current_date.month + 1
            year = self.current_date.year
            if month > 12:
                month = 1
                year += 1
            self.current_date = date(year, month, 1)
        self._update_calendar()

    def _prev_day(self):
        self.current_date = self.current_date - timedelta(days=1)
        self._update_calendar()

    def _next_day(self):
        self.current_date = self.current_date + timedelta(days=1)
        self._update_calendar()

    def _go_today(self):
        self.current_date = date.today()
        self.selected_date = date.today()
        self._update_calendar()

    def _on_day_clicked(self, day_date: date):
        self.selected_date = day_date
        self.current_date = day_date
        self.date_changed.emit(day_date)

    def refresh(self):
        self._load_events()
        self._update_calendar()

    def get_selected_date(self) -> date:
        return self.selected_date

    def get_events_for_date(self, target_date: date) -> list:
        return [e for e in self.events
                if e.start_date <= target_date <= e.end_date]