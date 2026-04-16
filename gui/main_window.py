import sys
from datetime import date, timedelta
from typing import Optional

from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtGui import QAction, QIcon, QColor, QPainter, QBrush
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QSplitter, QListWidget, QListWidgetItem,
    QFrame, QLabel, QPushButton, QLineEdit, QComboBox,
    QMenuBar, QMenu, QToolBar, QStatusBar, QMessageBox,
    QSystemTrayIcon, QDialog, QFileDialog, QApplication
)

from models.event import Event, Category, Priority
from services.data_service import DataService
from services.reminder_service import ReminderService
from gui.calendar_view import CalendarView
from gui.gantt_view import GanttView
from gui.event_dialog import EventDialog
from gui.category_dialog import CategoryDialog
from gui.styles import LIGHT_STYLESHEET, Colors
from gui.statistics_popup import StatisticsPopup
from utils.helpers import format_time, get_priority_color


class EventListItem(QFrame):
    def __init__(self, event: Event, category: Optional[Category] = None, parent=None):
        super().__init__(parent)
        self.event = event
        self.category = category
        self._init_ui()

    def _init_ui(self):
        self.setObjectName("event_item")
        self.setStyleSheet("""
            QFrame#event_item {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 6px;
                padding: 10px;
                margin: 4px 0;
            }
            QFrame#event_item:hover {
                border-color: #90CAF9;
            }
            QFrame#event_item:selected {
                border-color: #4A90D9;
                background-color: #F0F7FF;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(10)

        priority_indicator = QFrame()
        priority_indicator.setFixedSize(6, 40)
        priority_indicator.setStyleSheet(f"background-color: {get_priority_color(self.event.priority)}; border-radius: 3px;")
        layout.addWidget(priority_indicator)

        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)

        title_row = QHBoxLayout()
        title_label = QLabel(self.event.title)
        title_label.setStyleSheet("font-weight: bold; font-size: 11pt;")
        title_row.addWidget(title_label)

        if self.event.completed:
            completed_label = QLabel("✓")
            completed_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            title_row.addWidget(completed_label)

        title_row.addStretch()
        content_layout.addLayout(title_row)

        if self.event.start_time or self.event.end_time:
            time_str = ""
            if self.event.start_time:
                time_str = format_time(self.event.start_time)
            if self.event.end_time:
                time_str += f" - {format_time(self.event.end_time)}"
            time_label = QLabel(time_str)
            time_label.setStyleSheet("color: #757575; font-size: 9pt;")
            content_layout.addWidget(time_label)

        if self.category:
            cat_label = QLabel(f"[{self.category.name}]")
            cat_label.setStyleSheet(f"color: {self.category.color}; font-size: 9pt;")
            content_layout.addWidget(cat_label)

        layout.addLayout(content_layout)

        color_indicator = QFrame()
        color_indicator.setFixedSize(16, 16)
        color_indicator.setStyleSheet(f"background-color: {self.event.color}; border-radius: 8px;")
        layout.addWidget(color_indicator)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.data_service = DataService()
        self.reminder_service = ReminderService()
        self.current_view = "calendar"
        self.selected_category_id: Optional[str] = None
        self.selected_priority: Optional[Priority] = None
        self._close_to_tray = False
        self._progress_save_timer = QTimer()
        self.expanded_parents: set = set()

        self._init_ui()
        self._init_tray()
        self._start_reminder_service()
        self._update_category_list()
        self._update_event_list()

        QTimer.singleShot(0, self._check_args)

    def _init_ui(self):
        self.setWindowTitle("时间派")
        self.setMinimumSize(1200, 800)
        self.setStyleSheet(LIGHT_STYLESHEET)

        self._create_menu_bar()
        self._create_tool_bar()

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        left_panel = self._create_left_panel()
        main_layout.addWidget(left_panel)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setSizes([700, 500])

        self.view_container = QTabWidget()
        self.view_container.setTabPosition(QTabWidget.TabPosition.North)

        self.calendar_view = CalendarView(self)
        self.calendar_view.date_changed.connect(self._on_date_changed)
        self.view_container.addTab(self.calendar_view, "📅 日历视图")

        self.gantt_view = GanttView(self)
        self.gantt_view.event_clicked.connect(self._on_event_clicked)
        self.gantt_view.event_double_clicked.connect(self._on_event_double_clicked)
        self.gantt_view.event_progress_changed.connect(self._on_event_progress_changed)
        self.view_container.addTab(self.gantt_view, "📊 甘特图")
        self.view_container.currentChanged.connect(self._on_tab_changed)

        self.splitter.addWidget(self.view_container)

        self.event_list_panel = self._create_event_list_panel()
        self.splitter.addWidget(self.event_list_panel)

        main_layout.addWidget(self.splitter)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self._update_status_bar()
        self.status_bar.mousePressEvent = lambda e: self._show_statistics()

    def _create_menu_bar(self):
        from PyQt6.QtGui import QKeySequence
        menubar = QMenuBar()

        file_menu = QMenu("文件(F)", self)
        new_action = QAction("新建事件", self)
        new_action.triggered.connect(self._on_new_event)
        new_action.setShortcut(QKeySequence("Ctrl+N"))
        file_menu.addAction(new_action)

        import_action = QAction("导入...", self)
        import_action.triggered.connect(self._on_import)
        import_action.setShortcut(QKeySequence("Ctrl+I"))
        file_menu.addAction(import_action)

        export_action = QAction("导出...", self)
        export_action.triggered.connect(self._on_export)
        export_action.setShortcut(QKeySequence("Ctrl+E"))
        file_menu.addAction(export_action)

        file_menu.addSeparator()
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.close)
        quit_action.setShortcut(QKeySequence("Ctrl+Q"))
        file_menu.addAction(quit_action)
        menubar.addMenu(file_menu)

        edit_menu = QMenu("编辑(E)", self)
        edit_action = QAction("编辑事件", self)
        edit_action.triggered.connect(self._on_edit_event)
        edit_action.setShortcut(QKeySequence("Enter"))
        edit_menu.addAction(edit_action)

        delete_action = QAction("删除事件", self)
        delete_action.triggered.connect(self._on_delete_event)
        delete_action.setShortcut(QKeySequence("Delete"))
        edit_menu.addAction(delete_action)
        edit_menu.addSeparator()
        cat_action = QAction("管理分类", self)
        cat_action.triggered.connect(self._on_manage_categories)
        edit_menu.addAction(cat_action)
        menubar.addMenu(edit_menu)

        view_menu = QMenu("视图(V)", self)

        cal_action = QAction("日历视图", self)
        cal_action.triggered.connect(self._show_calendar_view)
        cal_action.setShortcut(QKeySequence("Ctrl+1"))
        view_menu.addAction(cal_action)

        gantt_action = QAction("甘特图视图", self)
        gantt_action.triggered.connect(self._show_gantt_view)
        gantt_action.setShortcut(QKeySequence("Ctrl+2"))
        view_menu.addAction(gantt_action)
        menubar.addMenu(view_menu)

        help_menu = QMenu("帮助(H)", self)
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._on_about)
        help_menu.addAction(about_action)
        menubar.addMenu(help_menu)

        self.setMenuBar(menubar)

    def _create_tool_bar(self):
        from PyQt6.QtWidgets import QSizePolicy
        toolbar = QToolBar()
        toolbar.setMovable(False)
        toolbar.setFloatable(False)
        toolbar.setContentsMargins(10, 5, 10, 5)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索事件...")
        self.search_input.setFixedWidth(200)
        self.search_input.textChanged.connect(self._on_search_changed)
        toolbar.addWidget(self.search_input)

        toolbar.addSeparator()

        add_btn = QPushButton("+ 添加事件")
        add_btn.clicked.connect(self._on_new_event)
        toolbar.addWidget(add_btn)

        self.decompose_btn = QPushButton("📂 分解")
        self.decompose_btn.clicked.connect(self._on_decompose_event)
        toolbar.addWidget(self.decompose_btn)

        stretch_widget = QWidget()
        stretch_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        toolbar.addWidget(stretch_widget)

        self.tray_btn = QPushButton("🔔")
        self.tray_btn.setFixedSize(36, 36)
        self.tray_btn.clicked.connect(self._toggle_minimize_to_tray)
        toolbar.addWidget(self.tray_btn)

        self.addToolBar(toolbar)

    def _create_left_panel(self) -> QFrame:
        panel = QFrame()
        panel.setMaximumWidth(250)
        panel.setStyleSheet("background-color: #FAFAFA; border-right: 1px solid #E0E0E0;")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(15)

        layout.addWidget(QLabel("<b>分类</b>"))

        self.category_list = QListWidget()
        self.category_list.setAlternatingRowColors(True)
        self.category_list.itemClicked.connect(self._on_category_selected)
        layout.addWidget(self.category_list)

        add_cat_btn = QPushButton("+ 新建分类")
        add_cat_btn.clicked.connect(self._on_add_category)
        layout.addWidget(add_cat_btn)

        layout.addSpacing(10)
        layout.addWidget(QLabel("<b>优先级</b>"))

        self.priority_list = QListWidget()
        self.priority_list.setAlternatingRowColors(True)
        self.priority_list.itemClicked.connect(self._on_priority_selected)

        all_item = QListWidgetItem("全部")
        all_item.setData(Qt.ItemDataRole.UserRole, None)
        self.priority_list.addItem(all_item)

        iu_item = QListWidgetItem("重要紧急")
        iu_item.setData(Qt.ItemDataRole.UserRole, Priority.IMPORTANT_URGENT)
        iu_item.setForeground(QColor(get_priority_color(Priority.IMPORTANT_URGENT)))
        self.priority_list.addItem(iu_item)

        inu_item = QListWidgetItem("重要不紧急")
        inu_item.setData(Qt.ItemDataRole.UserRole, Priority.IMPORTANT_NOT_URGENT)
        inu_item.setForeground(QColor(get_priority_color(Priority.IMPORTANT_NOT_URGENT)))
        self.priority_list.addItem(inu_item)

        nigu_item = QListWidgetItem("不重要紧急")
        nigu_item.setData(Qt.ItemDataRole.UserRole, Priority.NOT_IMPORTANT_URGENT)
        nigu_item.setForeground(QColor(get_priority_color(Priority.NOT_IMPORTANT_URGENT)))
        self.priority_list.addItem(nigu_item)

        nin_item = QListWidgetItem("不重要不紧急")
        nin_item.setData(Qt.ItemDataRole.UserRole, Priority.NOT_IMPORTANT_NOT_URGENT)
        nin_item.setForeground(QColor(get_priority_color(Priority.NOT_IMPORTANT_NOT_URGENT)))
        self.priority_list.addItem(nin_item)

        self.priority_list.setCurrentRow(0)
        layout.addWidget(self.priority_list)

        layout.addStretch()

        return panel

    def _create_event_list_panel(self) -> QFrame:
        panel = QFrame()
        panel.setStyleSheet("background-color: white;")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(10, 10, 10, 10)

        header = QHBoxLayout()
        header.addWidget(QLabel("<b>事件列表</b>"))
        header.addStretch()

        self.event_count_label = QLabel("0 个事件")
        self.event_count_label.setStyleSheet("color: #757575;")
        header.addWidget(self.event_count_label)

        layout.addLayout(header)

        self.event_list = QListWidget()
        self.event_list.setAlternatingRowColors(True)
        self.event_list.itemClicked.connect(self._on_event_list_item_clicked)
        self.event_list.itemDoubleClicked.connect(self._on_event_double_clicked_list)
        self.event_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.event_list.customContextMenuRequested.connect(self._on_event_list_context_menu)
        layout.addWidget(self.event_list)

        return panel

    def _init_tray(self):
        from PyQt6.QtGui import QIcon, QPixmap
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor(Colors.PRIMARY))
        icon = QIcon(pixmap)

        self.tray_icon = QSystemTrayIcon(icon, self)

        tray_menu = QMenu()
        show_action = QAction("显示主窗口", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)

        add_event_action = QAction("添加事件", self)
        add_event_action.triggered.connect(self._on_new_event)
        tray_menu.addAction(add_event_action)

        tray_menu.addSeparator()

        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self._on_quit)
        tray_menu.addAction(quit_action)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._on_tray_activated)
        self.tray_icon.show()

    def _start_reminder_service(self):
        try:
            self.reminder_service.start()
            self.reminder_service.set_callback(self._on_reminder)
        except Exception as e:
            print(f"Failed to start reminder service: {e}")

    def _check_args(self):
        if len(sys.argv) > 1 and sys.argv[1] == "--minimized":
            self.hide()

    def _update_category_list(self):
        self.category_list.clear()

        all_item = QListWidgetItem("全部")
        all_item.setData(Qt.ItemDataRole.UserRole, None)
        self.category_list.addItem(all_item)

        categories = self.data_service.get_categories()
        for cat in categories:
            item = QListWidgetItem(cat.name)
            item.setData(Qt.ItemDataRole.UserRole, cat.id)
            item.setForeground(QColor(cat.color))
            self.category_list.addItem(item)

        self.category_list.setCurrentRow(0)

    def _update_event_list(self, events=None):
        if events is None:
            events = self.data_service.get_events()

        if self.selected_category_id:
            events = [e for e in events if e.category_id == self.selected_category_id]

        if self.selected_priority:
            events = [e for e in events if e.priority == self.selected_priority]

        keyword = self.search_input.text().strip().lower()
        if keyword:
            events = [e for e in events
                     if keyword in e.title.lower() or keyword in e.description.lower()]

        events = sorted(events, key=lambda e: (e.start_date, e.start_time or e.start_date))

        self.event_list.clear()

        parent_events = [e for e in events if e.parent_id is None]
        for parent in parent_events:
            self._add_event_item_to_list(parent, events, 0)

        self.event_count_label.setText(f"{len(events)} 个事件")
        self._update_status_bar()

    def _add_event_item_to_list(self, event: Event, all_events: list, indent_level: int):
        category = self.data_service.get_category_by_id(event.category_id)
        item_widget = EventListItem(event, category)
        list_item = QListWidgetItem()
        list_item.setData(Qt.ItemDataRole.UserRole, event.id)

        if indent_level > 0:
            prefix = "    " * indent_level + "└─ "
            list_item.setText(prefix + event.title)

        self.event_list.addItem(list_item)
        self.event_list.setItemWidget(list_item, item_widget)

        children = [e for e in all_events if e.parent_id == event.id]
        if children and event.id in self.expanded_parents:
            for child in children:
                self._add_event_item_to_list(child, all_events, indent_level + 1)

    def _update_status_bar(self):
        events = self.data_service.get_events()
        today = date.today()
        today_events = [e for e in events if e.start_date <= today <= e.end_date]

        self.status_bar.showMessage(
            f"共 {len(events)} 个事件  |  今日 {len(today_events)} 个"
        )

    def _on_tab_changed(self, index):
        self.current_view = "calendar" if index == 0 else "gantt"

    def _on_date_changed(self, selected_date: date):
        events = self.calendar_view.get_events_for_date(selected_date)
        self._update_event_list(events)

    def _on_event_clicked(self, event: Event):
        pass

    def _on_event_double_clicked(self, event: Event):
        self._edit_event(event)

    def _on_event_double_clicked_list(self, item):
        event_id = item.data(Qt.ItemDataRole.UserRole)
        event = self.data_service.get_event_by_id(event_id)
        if event:
            self._edit_event(event)

    def _on_event_progress_changed(self, event: Event, progress: int):
        event.progress = progress
        event.update_time()
        self._progress_save_timer.stop()
        self._progress_save_timer.singleShot(500, lambda: self._save_event_progress(event))

    def _save_event_progress(self, event: Event):
        self.data_service.update_event(event)

    def _on_category_selected(self, item):
        self.selected_category_id = item.data(Qt.ItemDataRole.UserRole)
        self._update_event_list()

    def _on_priority_selected(self, item):
        self.selected_priority = item.data(Qt.ItemDataRole.UserRole)
        self._update_event_list()

    def _on_search_changed(self, text):
        self._update_event_list()

    def _on_new_event(self):
        dialog = EventDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            event = dialog.get_event()
            self.data_service.add_event(event)
            self._refresh_views()
            self._update_status_bar()

    def _on_decompose_event(self):
        current_item = self.event_list.currentItem()
        if not current_item:
            return

        event_id = current_item.data(Qt.ItemDataRole.UserRole)
        event = self.data_service.get_event_by_id(event_id)
        if event:
            dialog = EventDialog(event, self)
            dialog.exec()
            self._refresh_views()

    def _on_event_list_context_menu(self, pos):
        item = self.event_list.itemAt(pos)
        if not item:
            return

        menu = QMenu()

        edit_action = QAction("编辑事件", self)
        edit_action.triggered.connect(self._on_edit_event)
        menu.addAction(edit_action)

        add_subevent_action = QAction("添加子事件", self)
        add_subevent_action.triggered.connect(self._on_add_subevent)
        menu.addAction(add_subevent_action)

        delete_action = QAction("删除事件", self)
        delete_action.triggered.connect(self._on_delete_event)
        menu.addAction(delete_action)

        menu.exec(self.event_list.mapToGlobal(pos))

    def _on_add_subevent(self):
        current_item = self.event_list.currentItem()
        if not current_item:
            return

        event_id = current_item.data(Qt.ItemDataRole.UserRole)
        parent_event = self.data_service.get_event_by_id(event_id)
        if parent_event:
            from gui.subevent_dialog import SubEventDialog
            dialog = SubEventDialog(parent_event, parent=self)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                data = dialog.get_subevent_data()
                subevent = Event(
                    title=data["title"],
                    start_date=data["start_date"],
                    start_time=data["start_time"],
                    end_date=data["end_date"],
                    end_time=data["end_time"],
                    category_id=parent_event.category_id,
                    color=parent_event.color,
                    parent_id=parent_event.id
                )
                self.data_service.add_event(subevent)
                self._refresh_views()

    def _on_event_list_item_clicked(self, item):
        event_id = item.data(Qt.ItemDataRole.UserRole)
        event = self.data_service.get_event_by_id(event_id)
        if event and event.parent_id is None:
            children = self.data_service.get_subevents(event.id)
            if children:
                if event.id in self.expanded_parents:
                    self.expanded_parents.remove(event.id)
                else:
                    self.expanded_parents.add(event.id)
                self._update_event_list()

    def _on_edit_event(self):
        current_item = self.event_list.currentItem()
        if not current_item:
            return

        event_id = current_item.data(Qt.ItemDataRole.UserRole)
        event = self.data_service.get_event_by_id(event_id)
        if event:
            self._edit_event(event)

    def _edit_event(self, event: Event):
        dialog = EventDialog(event, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            updated_event = dialog.get_event()
            self.data_service.update_event(updated_event)
            self._refresh_views()

    def _on_delete_event(self):
        current_item = self.event_list.currentItem()
        if not current_item:
            return

        event_id = current_item.data(Qt.ItemDataRole.UserRole)
        event = self.data_service.get_event_by_id(event_id)
        if not event:
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除事件「{event.title}」吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.data_service.delete_event(event_id)
            self._refresh_views()
            self._update_status_bar()

    def _on_add_category(self):
        dialog = CategoryDialog(parent=self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            category = dialog.get_category()
            self.data_service.add_category(category)
            self._update_category_list()

    def _on_manage_categories(self):
        from gui.category_manager import CategoryManager
        dialog = CategoryManager(self)
        dialog.exec()
        self._update_category_list()
        self._refresh_views()

    def _on_import(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入数据", "", "JSON Files (*.json)"
        )
        if file_path:
            if self.data_service.import_data(file_path):
                QMessageBox.information(self, "成功", "数据导入成功！")
                self._refresh_views()
            else:
                QMessageBox.warning(self, "失败", "数据导入失败！")

    def _on_export(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出数据", "schedule_export.json", "JSON Files (*.json)"
        )
        if file_path:
            self.data_service.export_data(file_path)
            QMessageBox.information(self, "成功", "数据导出成功！")

    def _on_about(self):
        QMessageBox.about(
            self, "关于",
            "时间派\n\n"
            "一个功能强大的日程安排工具，\n"
            "支持日历视图和甘特图视图。\n\n"
            "版本 1.0"
        )

    def _on_reminder(self, event: Event):
        if QSystemTrayIcon.supportsMessages():
            self.tray_icon.showMessage(
                "事件提醒",
                f"{event.title}",
                QSystemTrayIcon.MessageIcon.Information,
                3000
            )

    def _on_tray_activated(self, reason):
        if reason.value == QSystemTrayIcon.ActivationReason.Trigger.value:
            self.show()
            self.activateWindow()

    def _toggle_minimize_to_tray(self):
        settings = self.data_service.get_settings()
        settings.minimize_to_tray = not settings.minimize_to_tray
        self.data_service.update_settings(settings)

    def _on_quit(self):
        self.reminder_service.stop()
        QApplication.quit()

    def _show_calendar_view(self):
        self.view_container.setCurrentIndex(0)

    def _show_gantt_view(self):
        self.view_container.setCurrentIndex(1)

    def _show_statistics(self):
        popup = StatisticsPopup(self)
        popup.exec()

    def _refresh_views(self):
        self.calendar_view.refresh()
        self.gantt_view.refresh()
        self._update_event_list()

    def closeEvent(self, event):
        settings = self.data_service.get_settings()
        if settings.minimize_to_tray and not self._close_to_tray:
            self._close_to_tray = True
            event.ignore()
            self.hide()
            if QSystemTrayIcon.supportsMessages():
                self.tray_icon.showMessage(
                    "时间派",
                    "程序已最小化到系统托盘",
                    QSystemTrayIcon.MessageIcon.Information,
                    2000
                )
        else:
            self._close_to_tray = False
            self.reminder_service.stop()
            event.accept()
