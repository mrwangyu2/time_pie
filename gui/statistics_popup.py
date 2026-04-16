from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTabWidget, QWidget, QFrame, QPushButton, QSizePolicy
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from datetime import date, timedelta
from typing import List

from models.event import Event, Priority
from services.data_service import DataService
from gui.styles import Colors

class StatCard(QFrame):
    def __init__(self, title: str, value: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background-color: #F5F5F5;
                border-radius: 8px;
                padding: 15px;
                min-width: 100px;
            }
        """)
        layout = QVBoxLayout(self)
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #757575; font-size: 10pt;")
        value_label = QLabel(value)
        value_label.setStyleSheet("color: #212121; font-size: 24pt; font-weight: bold;")
        layout.addWidget(title_label)
        layout.addWidget(value_label)

class PriorityBar(QFrame):
    def __init__(self, label: str, count: int, total: int, color: str, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setSpacing(8)
        name_label = QLabel(label)
        name_label.setFixedWidth(100)
        name_label.setStyleSheet("color: #212121;")
        layout.addWidget(name_label)
        bar_container = QFrame()
        bar_container.setStyleSheet("background-color: #E0E0E0; border-radius: 3px;")
        bar_container.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        bar_layout = QHBoxLayout(bar_container)
        bar_layout.setContentsMargins(0, 0, 0, 0)
        bar_layout.setSpacing(0)
        bar = QFrame()
        bar.setStyleSheet(f"background-color: {color}; border-radius: 3px;")
        percentage = count / total if total > 0 else 0
        bar.setFixedWidth(int(150 * percentage))
        bar_layout.addWidget(bar)
        bar_layout.addStretch()
        layout.addWidget(bar_container)
        count_label = QLabel(str(count))
        count_label.setFixedWidth(30)
        count_label.setStyleSheet("color: #757575;")
        layout.addWidget(count_label)

class StatisticsPopup(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data_service = DataService()
        self.setWindowTitle("统计概览")
        self.setFixedSize(450, 600)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        title = QLabel("📊 统计概览")
        title.setStyleSheet("font-size: 14pt; font-weight: bold; color: #212121;")
        header.addWidget(title)
        header.addStretch()
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(30, 30)
        close_btn.setStyleSheet("background-color: transparent; border: none; color: #757575; font-size: 14pt;")
        close_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        close_btn.clicked.connect(self.close)
        header.addWidget(close_btn)
        main_layout.addLayout(header)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_today_tab(), "今日")
        self.tabs.addTab(self._create_week_tab(), "本周")
        self.tabs.addTab(self._create_category_tab(), "分类")
        main_layout.addWidget(self.tabs)

    def _create_today_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)

        today = date.today()
        events = [e for e in self.data_service.get_events()
                 if e.start_date <= today <= e.end_date]

        total = len(events)
        completed = len([e for e in events if e.completed])
        rate = int(completed / total * 100) if total > 0 else 0

        cards = QHBoxLayout()
        cards.addWidget(StatCard("事件总数", str(total)))
        cards.addWidget(StatCard("已完成", str(completed)))
        cards.addWidget(StatCard("完成率", f"{rate}%"))
        layout.addLayout(cards)

        layout.addWidget(QLabel("<b>优先级分布</b>"))
        priority_data = [
            ("重要紧急", Priority.IMPORTANT_URGENT, "#E74C3C"),
            ("重要不紧急", Priority.IMPORTANT_NOT_URGENT, "#3498DB"),
            ("不重要紧急", Priority.NOT_IMPORTANT_URGENT, "#F39C12"),
            ("不重要不紧急", Priority.NOT_IMPORTANT_NOT_URGENT, "#27AE60"),
        ]
        for name, priority, color in priority_data:
            count = len([e for e in events if e.priority == priority])
            layout.addWidget(PriorityBar(name, count, total if total > 0 else 1, color))

        layout.addStretch()
        return widget

    def _create_week_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15)

        today = date.today()
        week_start = today - timedelta(days=today.weekday())
        week_events = [e for e in self.data_service.get_events()
                      if e.start_date <= today and e.end_date >= week_start]

        total = len(week_events)
        completed = len([e for e in week_events if e.completed])

        cards = QHBoxLayout()
        cards.addWidget(StatCard("本周事件", str(total)))
        cards.addWidget(StatCard("已完成", str(completed)))
        cards.addWidget(StatCard("日均", f"{total // 7 if total >= 7 else total}"))
        layout.addLayout(cards)

        layout.addWidget(QLabel("<b>每日分布</b>"))
        for i in range(7):
            day = week_start + timedelta(days=i)
            count = len([e for e in week_events
                        if e.start_date <= day <= e.end_date])
            day_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
            layout.addWidget(PriorityBar(day_names[i], count, total if total > 0 else 1, "#4A90D9"))

        layout.addStretch()
        return widget

    def _create_category_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)

        events = self.data_service.get_events()
        categories = self.data_service.get_categories()
        total = len(events)

        for cat in categories:
            cat_events = [e for e in events if e.category_id == cat.id]
            count = len(cat_events)
            layout.addWidget(PriorityBar(cat.name, count, total if total > 0 else 1, cat.color))

        uncategorized = len([e for e in events if e.category_id is None])
        if uncategorized > 0:
            layout.addWidget(PriorityBar("未分类", uncategorized, total if total > 0 else 1, "#95A5A6"))

        layout.addStretch()
        return widget
