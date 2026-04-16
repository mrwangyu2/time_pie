# UI/UX 改进与统计功能实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 my_schedule 添加暗色主题支持和统计报告弹窗功能

**Architecture:** 主题系统通过 ThemeManager 单例统一管理 QPalette 和样式表，统计弹窗为独立 QDialog，ShortcutManager 处理快捷键映射

**Tech Stack:** PyQt6 (已有)

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `gui/theme_manager.py` | ThemeManager 单例，管理主题切换 |
| `gui/styles.py` | 新增 DARK_COLORS 和暗色 palette |
| `gui/statistics_popup.py` | StatisticsPopup 统计弹窗 |
| `gui/shortcut_manager.py` | ShortcutManager 快捷键管理 |
| `models/event.py` | AppSettings 新增字段 |
| `gui/main_window.py` | 集成主题菜单、状态栏点击、快捷键 |

---

## Task 1: 扩展 AppSettings 模型

**Files:**
- Modify: `models/event.py:99-113`

- [ ] **Step 1: 添加新字段到 AppSettings**

```python
@dataclass
class AppSettings:
    theme: str = "light"
    startup_enabled: bool = False
    default_reminder: int = 15
    minimize_to_tray: bool = True
    theme_mode: str = "auto"  # "auto" | "light" | "dark"
    dark_toolbar_only: bool = False
```

- [ ] **Step 2: Commit**

```bash
git add models/event.py
git commit -m "feat: add theme_mode and dark_toolbar_only settings"
```

---

## Task 2: 扩展 styles.py 添加暗色主题

**Files:**
- Modify: `gui/styles.py`

- [ ] **Step 1: 添加暗色主题色彩定义**

在 `gui/styles.py` 末尾添加：

```python
DARK_COLORS = {
    "background": "#1E1E1E",
    "surface": "#2D2D2D",
    "border": "#404040",
    "primary": "#5BA0E8",
    "text_primary": "#E0E0E0",
    "text_secondary": "#A0A0A0",
    "error": "#E74C3C",
}

def get_dark_palette() -> QPalette:
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(DARK_COLORS["background"]))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(DARK_COLORS["text_primary"]))
    palette.setColor(QPalette.ColorRole.Base, QColor(DARK_COLORS["surface"]))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(DARK_COLORS["surface"]))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(DARK_COLORS["surface"]))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(DARK_COLORS["text_primary"]))
    palette.setColor(QPalette.ColorRole.Text, QColor(DARK_COLORS["text_primary"]))
    palette.setColor(QPalette.ColorRole.Button, QColor(DARK_COLORS["surface"]))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(DARK_COLORS["text_primary"]))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(DARK_COLORS["error"]))
    palette.setColor(QPalette.ColorRole.Link, QColor(DARK_COLORS["primary"]))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(DARK_COLORS["primary"]))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(DARK_COLORS["text_primary"]))
    return palette

DARK_LIGHTSTYLESHEET = """
    QMainWindow, QWidget {
        background-color: #1E1E1E;
        color: #E0E0E0;
    }
    QFrame#event_item {
        background-color: #2D2D2D;
        border: 1px solid #404040;
    }
    QFrame#event_item:hover {
        border-color: #5BA0E8;
    }
    QFrame#event_item:selected {
        border-color: #5BA0E8;
        background-color: #3D3D3D;
    }
    QLabel {
        color: #E0E0E0;
    }
    QPushButton {
        background-color: #2D2D2D;
        color: #E0E0E0;
        border: 1px solid #404040;
        padding: 5px 15px;
        border-radius: 4px;
    }
    QPushButton:hover {
        background-color: #3D3D3D;
    }
    QLineEdit, QTextEdit, QComboBox {
        background-color: #2D2D2D;
        color: #E0E0E0;
        border: 1px solid #404040;
        padding: 4px;
        border-radius: 3px;
    }
    QListWidget {
        background-color: #2D2D2D;
        color: #E0E0E0;
        border: 1px solid #404040;
    }
    QMenuBar {
        background-color: #2D2D2D;
        color: #E0E0E0;
    }
    QMenuBar::item:selected {
        background-color: #3D3D3D;
    }
    QMenu {
        background-color: #2D2D2D;
        color: #E0E0E0;
        border: 1px solid #404040;
    }
    QMenu::item:selected {
        background-color: #3D3D3D;
    }
    QToolBar {
        background-color: #2D2D2D;
        border: none;
    }
    QStatusBar {
        background-color: #2D2D2D;
        color: #E0E0E0;
    }
    QTabWidget::pane {
        background-color: #1E1E1E;
        border: 1px solid #404040;
    }
    QTabBar::tab {
        background-color: #2D2D2D;
        color: #E0E0E0;
        padding: 8px 20px;
    }
    QTabBar::tab:selected {
        background-color: #5BA0E8;
        color: white;
    }
    QSplitter::handle {
        background-color: #404040;
    }
"""
```

- [ ] **Step 2: Commit**

```bash
git add gui/styles.py
git commit -m "feat: add dark theme colors and stylesheet"
```

---

## Task 3: 创建 ThemeManager

**Files:**
- Create: `gui/theme_manager.py`

- [ ] **Step 1: 创建 ThemeManager 单例**

```python
from PyQt6.QtCore import QObject, pyqtSlot
from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtWidgets import QApplication
import sys

from gui.styles import LIGHT_COLORS, DARK_COLORS, LIGHT_STYLESHEET, DARK_LIGHTSTYLESHEET, get_dark_palette

class ThemeManager(QObject):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._current_mode = "auto"
        self._dark_toolbar_only = False
        self._app = QApplication.instance()

    def set_theme(self, mode: str, dark_toolbar_only: bool = False):
        self._current_mode = mode
        self._dark_toolbar_only = dark_toolbar_only
        self._apply_theme()

    def _apply_theme(self):
        if self._current_mode == "light":
            self._app.setPalette(self._app.style().standardPalette())
            self._app.setStyleSheet(LIGHT_STYLESHEET)
        elif self._current_mode == "dark":
            if self._dark_toolbar_only:
                self._app.setPalette(self._app.style().standardPalette())
                self._app.setStyleSheet(DARK_LIGHTSTYLESHEET)
            else:
                self._app.setPalette(get_dark_palette())
                self._app.setStyleSheet(DARK_LIGHTSTYLESHEET)
        else:
            self._apply_system_theme()

    def _apply_system_theme(self):
        from PyQt6.QtCore import Qt
        if self._is_dark_mode():
            self._app.setPalette(get_dark_palette())
            self._app.setStyleSheet(DARK_LIGHTSTYLESHEET)
        else:
            self._app.setPalette(self._app.style().standardPalette())
            self._app.setStyleSheet(LIGHT_STYLESHEET)

    def _is_dark_mode(self) -> bool:
        try:
            from PyQt6.QtGui import QGuiApplication
            return QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
        except:
            return False

    def get_current_mode(self) -> str:
        return self._current_mode

    def is_dark_toolbar_only(self) -> bool:
        return self._dark_toolbar_only
```

- [ ] **Step 2: Commit**

```bash
git add gui/theme_manager.py
git commit -m "feat: add ThemeManager singleton for theme management"
```

---

## Task 4: 创建 StatisticsPopup

**Files:**
- Create: `gui/statistics_popup.py`

- [ ] **Step 1: 创建 StatisticsPopup 类**

```python
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTabWidget, QWidget, QFrame
from PyQt6.QtCore import Qt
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
        layout.setContentsMargins(0, 2, 0, 2)
        name_label = QLabel(label)
        name_label.setFixedWidth(100)
        name_label.setStyleSheet("color: #212121;")
        layout.addWidget(name_label)
        bar_container = QFrame()
        bar_container.setStyleSheet("background-color: #E0E0E0; border-radius: 3px;")
        bar_layout = QHBoxLayout(bar_container)
        bar_layout.setContentsMargins(0, 0, 0, 0)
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
        self.setFixedSize(450, 500)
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
        close_btn = QLabel("✕")
        close_btn.setStyleSheet("color: #757575; cursor: pointer; font-size: 14pt;")
        close_btn.mousePressEvent = lambda e: self.close()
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
        layout.setSpacing(15)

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
```

- [ ] **Step 2: Commit**

```bash
git add gui/statistics_popup.py
git commit -m "feat: add StatisticsPopup dialog"
```

---

## Task 5: 创建 ShortcutManager

**Files:**
- Create: `gui/shortcut_manager.py`

- [ ] **Step 1: 创建 ShortcutManager 类**

```python
from typing import Dict, Callable, Optional
from PyQt6.QtGui import QKeySequence
from PyQt6.QtWidgets import QApplication

class ShortcutManager:
    _instance = None

    DEFAULT_SHORTCUTS = {
        "new_event": "Ctrl+N",
        "edit_event": "Enter",
        "delete_event": "Delete",
        "search": "Ctrl+F",
        "import": "Ctrl+I",
        "export": "Ctrl+E",
        "quit": "Ctrl+Q",
        "calendar_view": "Ctrl+1",
        "gantt_view": "Ctrl+2",
    }

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._shortcuts: Dict[str, str] = self.DEFAULT_SHORTCUTS.copy()
        self._handlers: Dict[str, Callable] = {}

    def get_shortcut(self, action: str) -> Optional[str]:
        return self._shortcuts.get(action)

    def get_qkeysequence(self, action: str) -> Optional[QKeySequence]:
        shortcut_str = self.get_shortcut(action)
        if shortcut_str:
            return QKeySequence(shortcut_str)
        return None

    def register_handler(self, action: str, handler: Callable):
        self._handlers[action] = handler

    def get_handler(self, action: str) -> Optional[Callable]:
        return self._handlers.get(action)

    def get_all_shortcuts(self) -> Dict[str, str]:
        return self._shortcuts.copy()

    def set_shortcut(self, action: str, shortcut: str):
        self._shortcuts[action] = shortcut

    def reset_to_defaults(self):
        self._shortcuts = self.DEFAULT_SHORTCUTS.copy()

    def get_default_shortcuts(self) -> Dict[str, str]:
        return self.DEFAULT_SHORTCUTS.copy()
```

- [ ] **Step 2: Commit**

```bash
git add gui/shortcut_manager.py
git commit -m "feat: add ShortcutManager for keyboard shortcuts"
```

---

## Task 6: 集成到 MainWindow

**Files:**
- Modify: `gui/main_window.py`

- [ ] **Step 1: 添加主题菜单和状态栏点击**

在 `_create_menu_bar` 方法中添加视图菜单：

```python
view_menu = QMenu("视图(V)", self)

theme_menu = QMenu("主题", self)
theme_light_action = QAction("浅色", self)
theme_light_action.triggered.connect(lambda: self._set_theme("light"))
theme_auto_action = QAction("跟随系统", self)
theme_auto_action.triggered.connect(lambda: self._set_theme("auto"))
theme_dark_full_action = QAction("暗色（全部）", self)
theme_dark_full_action.triggered.connect(lambda: self._set_theme("dark"))
theme_dark_toolbar_action = QAction("暗色（仅工具栏）", self)
theme_dark_toolbar_action.triggered.connect(lambda: self._set_theme("dark_toolbar_only"))

theme_menu.addAction(theme_light_action)
theme_menu.addAction(theme_auto_action)
theme_menu.addSeparator()
theme_menu.addAction(theme_dark_full_action)
theme_menu.addAction(theme_dark_toolbar_action)
view_menu.addMenu(theme_menu)
view_menu.addSeparator()

cal_action = QAction("日历视图", self)
cal_action.triggered.connect(self._show_calendar_view)
cal_action.setShortcut(QKeySequence("Ctrl+1"))
view_menu.addAction(cal_action)

gantt_action = QAction("甘特图视图", self)
gantt_action.triggered.connect(self._show_gantt_view)
gantt_action.setShortcut(QKeySequence("Ctrl+2"))
view_menu.addAction(gantt_action)
menubar.addMenu(view_menu)
```

在 MainWindow `__init__` 中初始化 ThemeManager：

```python
from gui.theme_manager import ThemeManager

self.theme_manager = ThemeManager()
settings = self.data_service.get_settings()
if settings.theme_mode:
    if settings.theme_mode == "dark" and settings.dark_toolbar_only:
        self.theme_manager.set_theme("dark", True)
    else:
        self.theme_manager.set_theme(settings.theme_mode)
```

添加 `_set_theme` 方法和状态栏点击处理：

```python
def _set_theme(self, mode: str):
    dark_toolbar_only = False
    if mode == "dark_toolbar_only":
        mode = "dark"
        dark_toolbar_only = True

    self.theme_manager.set_theme(mode, dark_toolbar_only)

    settings = self.data_service.get_settings()
    settings.theme_mode = mode
    settings.dark_toolbar_only = dark_toolbar_only
    self.data_service.update_settings(settings)

def _show_statistics(self):
    from gui.statistics_popup import StatisticsPopup
    popup = StatisticsPopup(self)
    popup.exec()
```

修改 `_update_status_bar` 添加点击区域：

```python
def _update_status_bar(self):
    events = self.data_service.get_events()
    today = date.today()
    today_events = [e for e in events if e.start_date <= today <= e.end_date]

    self.status_bar.showMessage(
        f"共 {len(events)} 个事件  |  今日 {len(today_events)} 个  |  点击查看统计"
    )
```

在 `_create_menu_bar` 或适当位置添加统计菜单项（帮助菜单前）：

```python
tools_menu = QMenu("工具(T)", self)
stats_action = QAction("统计概览", self)
stats_action.triggered.connect(self._show_statistics)
stats_action.setShortcut(QKeySequence("Ctrl+T"))
tools_menu.addAction(stats_action)
menubar.addMenu(tools_menu)
```

在 `status_bar` 设置后，使其可点击：

```python
self.status_bar = QStatusBar()
self.setStatusBar(self.status_bar)
self._update_status_bar()

for child in self.status_bar.findChildren(QLabel):
    child.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
self.status_bar.mousePressEvent = lambda e: self._show_statistics()
```

- [ ] **Step 2: Commit**

```bash
git add gui/main_window.py
git commit -m "feat: integrate theme manager and statistics popup"
```

---

## Task 7: 验证与测试

- [ ] **Step 1: 运行程序验证**

```bash
cd C:\develop\my_schedule
python main.py
```

验证：
1. 主题菜单是否出现，切换是否生效
2. 点击状态栏是否弹出统计窗口
3. 统计数据是否正确

- [ ] **Step 2: Commit**

```bash
git add -A
git commit -m "feat: complete UI/UX improvements and statistics feature"
```

---

## 总结

完成以上 7 个 Task 后，UI/UX 改进和统计功能将全部就绪：
- Task 1: 设置项扩展
- Task 2: 暗色主题样式
- Task 3: ThemeManager
- Task 4: StatisticsPopup
- Task 5: ShortcutManager
- Task 6: MainWindow 集成
- Task 7: 验证测试
