from datetime import date, timedelta
from typing import Optional, Callable, List

from PyQt6.QtCore import Qt, pyqtSignal, QRectF, QPointF
from PyQt6.QtGui import QPainter, QPen, QColor, QBrush, QMouseEvent
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QLabel, QPushButton, QFrame, QComboBox
)

from models.event import Event
from services.data_service import DataService
from gui.styles import Colors


class ZoomLevel:
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


class GanttTaskBar(QFrame):
    clicked = pyqtSignal(Event)
    double_clicked = pyqtSignal(Event)
    progress_changed = pyqtSignal(Event, int)

    def __init__(self, event: Event, parent=None):
        super().__init__(parent)
        self.event = event
        self.is_dragging = False
        self.drag_mode = None
        self.setObjectName("task_bar")
        self.setCursor(Qt.CursorShape.SizeHorCursor)
        self._update_style()

    def _update_style(self):
        color = QColor(self.event.color)
        progress_color = color.darker(130)
        self.setStyleSheet(f"""
            QFrame#task_bar {{
                background-color: {color.name()};
                border-radius: 4px;
                min-height: 28px;
            }}
        """)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        color = QColor(self.event.color)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(self.rect(), 4, 4)

        if self.event.progress > 0:
            progress_color = color.darker(130)
            painter.setBrush(QBrush(progress_color))
            progress_width = int(self.width() * self.event.progress / 100)
            progress_rect = self.rect().adjusted(0, 0, self.width() - progress_width, 0)
            painter.drawRoundedRect(progress_rect, 4, 4)

        painter.setPen(QPen(QColor(Colors.TEXT_PRIMARY)))
        font = painter.font()
        font.setPointSize(9)
        painter.setFont(font)
        text = self.event.title[:20] + ("..." if len(self.event.title) > 20 else "")
        painter.drawText(self.rect().adjusted(8, 0, -8, 0), Qt.AlignmentFlag.AlignVCenter, text)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.is_dragging = True
            self.drag_start_x = event.pos().x()
            self.clicked.emit(self.event)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.is_dragging:
            delta = event.pos().x() - self.drag_start_x
            self.drag_start_x = event.pos().x()
            new_progress = min(100, max(0, self.event.progress + int(delta / 2)))
            if new_progress != self.event.progress:
                self.event.progress = new_progress
                self.progress_changed.emit(self.event, new_progress)
                self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent):
        self.is_dragging = False
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        self.double_clicked.emit(self.event)
        super().mouseDoubleClickEvent(event)


class GanttView(QWidget):
    event_clicked = pyqtSignal(Event)
    event_double_clicked = pyqtSignal(Event)
    event_progress_changed = pyqtSignal(Event, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_date = date.today()
        self.zoom_level = ZoomLevel.MONTH
        self.events: List[Event] = []
        self.data_service = DataService()
        self.day_width = 30

        self._init_ui()
        self._load_events()
        self._update_view()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        toolbar = self._create_toolbar()
        main_layout.addLayout(toolbar)

        content = self._create_content()
        main_layout.addWidget(content)

    def _create_toolbar(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        self.prev_btn = QPushButton("◀")
        self.prev_btn.setFixedSize(36, 32)
        self.prev_btn.clicked.connect(self._prev_period)
        layout.addWidget(self.prev_btn)

        self.period_label = QLabel()
        self.period_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(self.period_label)

        self.next_btn = QPushButton("▶")
        self.next_btn.setFixedSize(36, 32)
        self.next_btn.clicked.connect(self._next_period)
        layout.addWidget(self.next_btn)

        layout.addSpacing(20)

        layout.addWidget(QLabel("缩放:"))

        self.zoom_combo = QComboBox()
        self.zoom_combo.addItems(["日", "周", "月"])
        self.zoom_combo.setCurrentIndex(2)
        self.zoom_combo.currentIndexChanged.connect(self._on_zoom_changed)
        layout.addWidget(self.zoom_combo)

        layout.addStretch()

        return layout

    def _create_content(self) -> QWidget:
        container = QWidget()
        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        self.task_list = self._create_task_list()
        container_layout.addWidget(self.task_list)

        self.scroll_area = QScrollArea()
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll_area.setWidgetResizable(False)

        self.gantt_canvas = GanttCanvas(self)
        self.gantt_canvas.event_clicked.connect(self._on_canvas_event_clicked)
        self.gantt_canvas.event_double_clicked.connect(self._on_canvas_event_double_clicked)
        self.gantt_canvas.event_progress_changed.connect(self._on_canvas_event_progress_changed)

        self.scroll_area.setWidget(self.gantt_canvas)

        self.task_list.verticalScrollBar().valueChanged.connect(
            self.scroll_area.verticalScrollBar().setValue
        )
        self.scroll_area.verticalScrollBar().valueChanged.connect(
            self.task_list.verticalScrollBar().setValue
        )

        container_layout.addWidget(self.scroll_area)

        return container

    def _create_task_list(self) -> QScrollArea:
        scroll = QScrollArea()
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.task_list_widget = QWidget()
        self.task_list_layout = QVBoxLayout(self.task_list_widget)
        self.task_list_layout.setContentsMargins(0, 0, 0, 0)
        self.task_list_layout.setSpacing(0)

        header = QLabel("任务")
        header.setFixedHeight(40)
        header.setStyleSheet("background-color: #F5F5F5; padding: 8px; border-bottom: 1px solid #E0E0E0;")
        self.task_list_layout.addWidget(header)

        scroll.setWidget(self.task_list_widget)
        scroll.setFixedWidth(250)

        return scroll

    def _load_events(self):
        self.events = self.data_service.get_events()

    def _update_view(self):
        self._update_period_label()
        self._update_gantt_canvas()
        self._update_task_list()

    def _update_period_label(self):
        if self.zoom_level == ZoomLevel.DAY:
            self.period_label.setText(f"{self.current_date.year}年 {self.current_date.month}月")
        elif self.zoom_level == ZoomLevel.WEEK:
            start = self.current_date - timedelta(days=self.current_date.weekday())
            end = start + timedelta(days=6)
            self.period_label.setText(f"{start.month}月{start.day}日 - {end.month}月{end.day}日")
        else:
            self.period_label.setText(f"{self.current_date.year}年")

    def _update_gantt_canvas(self):
        if self.zoom_level == ZoomLevel.DAY:
            days_shown = 30
            self.day_width = 40
        elif self.zoom_level == ZoomLevel.WEEK:
            days_shown = 14
            self.day_width = 50
        else:
            days_shown = 30
            self.day_width = 30

        start_date = self.current_date.replace(day=1)
        if self.zoom_level == ZoomLevel.MONTH:
            next_month = start_date.replace(day=28) + timedelta(days=4)
            end_date = next_month.replace(day=1) - timedelta(days=1)
            days_shown = (end_date - start_date).days + 1

        width = days_shown * self.day_width + 100
        height = max(400, len(self.events) * 40 + 80)

        self.gantt_canvas.setMinimumWidth(width)
        self.gantt_canvas.setMinimumHeight(height)
        self.gantt_canvas.set_dates(start_date, days_shown, self.day_width)
        self.gantt_canvas.set_events(self.events)
        self.gantt_canvas.update()

    def _update_task_list(self):
        while self.task_list_layout.count() > 1:
            item = self.task_list_layout.takeAt(1)
            if item.widget():
                item.widget().deleteLater()

        for event in self.events:
            row = QFrame()
            row.setFixedHeight(40)
            row.setStyleSheet("""
                QFrame:hover {
                    background-color: #F5F5F5;
                }
                QFrame:selected {
                    background-color: #E3F2FD;
                }
            """)
            layout = QHBoxLayout(row)
            layout.setContentsMargins(10, 0, 10, 0)

            color_indicator = QFrame()
            color_indicator.setFixedSize(12, 12)
            color_indicator.setStyleSheet(f"background-color: {event.color}; border-radius: 6px;")
            layout.addWidget(color_indicator)

            title = QLabel(event.title[:20] + ("..." if len(event.title) > 20 else ""))
            title.setStyleSheet("border: none;")
            layout.addWidget(title)

            layout.addStretch()

            self.task_list_layout.addWidget(row)

        self.task_list_widget.setFixedHeight(len(self.events) * 40 + 40)

    def _prev_period(self):
        if self.zoom_level == ZoomLevel.DAY:
            self.current_date = self.current_date.replace(day=1) - timedelta(days=1)
        elif self.zoom_level == ZoomLevel.WEEK:
            self.current_date = self.current_date - timedelta(days=14)
        else:
            year = self.current_date.year
            month = self.current_date.month - 1
            if month < 1:
                month = 12
                year -= 1
            self.current_date = date(year, month, 1)
        self._update_view()

    def _next_period(self):
        if self.zoom_level == ZoomLevel.DAY:
            self.current_date = self.current_date.replace(day=1) + timedelta(days=32)
            self.current_date = self.current_date.replace(day=1)
        elif self.zoom_level == ZoomLevel.WEEK:
            self.current_date = self.current_date + timedelta(days=14)
        else:
            year = self.current_date.year
            month = self.current_date.month + 1
            if month > 12:
                month = 1
                year += 1
            self.current_date = date(year, month, 1)
        self._update_view()

    def _on_zoom_changed(self, index):
        self.zoom_level = [ZoomLevel.DAY, ZoomLevel.WEEK, ZoomLevel.MONTH][index]
        self._update_view()

    def _on_canvas_event_clicked(self, event: Event):
        self.event_clicked.emit(event)

    def _on_canvas_event_double_clicked(self, event: Event):
        self.event_double_clicked.emit(event)

    def _on_canvas_event_progress_changed(self, event: Event, progress: int):
        self.event_progress_changed.emit(event, progress)

    def refresh(self):
        self._load_events()
        self._update_view()


class GanttCanvas(QWidget):
    event_clicked = pyqtSignal(Event)
    event_double_clicked = pyqtSignal(Event)
    event_progress_changed = pyqtSignal(Event, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.start_date = date.today()
        self.days_shown = 30
        self.day_width = 30
        self.events: List[Event] = []
        self.task_bars: dict = {}
        self.expanded_parents: set = set()

    def set_dates(self, start_date: date, days_shown: int, day_width: int):
        self.start_date = start_date
        self.days_shown = days_shown
        self.day_width = day_width

    def set_events(self, events: List[Event]):
        for bar in self.task_bars.values():
            bar.deleteLater()
        self.task_bars.clear()

        self.events = sorted(events, key=lambda e: (e.start_date, e.title))

        for i, event in enumerate(self.events):
            bar = GanttTaskBar(event, self)
            bar.clicked.connect(self.event_clicked.emit)
            bar.double_clicked.connect(self.event_double_clicked.emit)
            bar.progress_changed.connect(self.event_progress_changed.emit)
            self.task_bars[event.id] = bar
            bar.show()

        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        painter.fillRect(self.rect(), QColor(Colors.BACKGROUND))

        header_height = 40
        painter.fillRect(0, 0, self.width(), header_height, QColor(Colors.SURFACE))

        painter.setPen(QPen(QColor(Colors.BORDER)))
        for i in range(self.days_shown + 1):
            x = i * self.day_width + 0.5
            painter.drawLine(int(x), 0, int(x), self.height())

        painter.setFont(self.font())
        painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))
        for i in range(self.days_shown):
            day = self.start_date + timedelta(days=i)
            x = i * self.day_width + self.day_width // 2

            text = f"{day.day}"
            if day.weekday() == 6:
                painter.setPen(QPen(QColor(Colors.ERROR)))
            else:
                painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))

            painter.drawText(int(x) - 10, 25, 20, 15, Qt.AlignmentFlag.AlignCenter, text)

            if self.day_width >= 40:
                weekday_names = ['一', '二', '三', '四', '五', '六', '日']
                painter.drawText(int(x) - 10, 38, 20, 12, Qt.AlignmentFlag.AlignCenter,
                               weekday_names[day.weekday()])

        painter.setPen(QPen(QColor(Colors.BORDER)))
        painter.drawLine(0, header_height, self.width(), header_height)

        today = date.today()
        days_since_start = (today - self.start_date).days
        if 0 <= days_since_start < self.days_shown:
            x = days_since_start * self.day_width + self.day_width // 2
            painter.setPen(QPen(QColor(Colors.PRIMARY), 2))
            painter.drawLine(int(x), header_height, int(x), self.height())

        visible_events = self._get_visible_events()
        for i, event in enumerate(visible_events):
            y = header_height + i * 40 + 8
            bar = self.task_bars.get(event.id)
            if bar:
                bar.setGeometry(0, y, self.width(), 32)

            if event.start_date < self.start_date:
                start_x = 0
            else:
                start_x = (event.start_date - self.start_date).days * self.day_width

            end_date = event.end_date if event.end_date else event.start_date
            if end_date > self.start_date + timedelta(days=self.days_shown - 1):
                end_x = self.days_shown * self.day_width
            else:
                end_x = (end_date - self.start_date).days * self.day_width + self.day_width

            bar_x = max(0, start_x)
            bar_width = end_x - start_x

            has_children = bool(self._get_children(event.id))
            if has_children and event.parent_id is None:
                expanded = event.id in self.expanded_parents
                arrow = "▼" if expanded else "▶"
                painter.setPen(QPen(QColor(Colors.TEXT_SECONDARY)))
                painter.drawText(5, y + 20, arrow)

            bar = self.task_bars.get(event.id)
            if bar:
                bar.setGeometry(int(bar_x), y, int(max(bar_width, 30)), 32)

    def _get_children(self, parent_id: str) -> List[Event]:
        return [e for e in self.events if e.parent_id == parent_id]

    def _get_visible_events(self) -> List[Event]:
        visible = []
        for event in self.events:
            if event.parent_id is None:
                visible.append(event)
                if event.id in self.expanded_parents:
                    visible.extend(self._get_children(event.id))
        return visible

    def mousePressEvent(self, event):
        header_height = 40
        y = event.position().y()
        if y > header_height:
            row = int((y - header_height) / 40)
            visible = self._get_visible_events()
            if 0 <= row < len(visible):
                evt = visible[row]
                if evt.parent_id is None and self._get_children(evt.id):
                    if evt.id in self.expanded_parents:
                        self.expanded_parents.remove(evt.id)
                    else:
                        self.expanded_parents.add(evt.id)
                    self.update()
                    return
        super().mousePressEvent(event)

    def refresh(self):
        self.update()
