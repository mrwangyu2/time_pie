# 事件分解功能实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 my_schedule 添加事件分解功能，支持将父事件分解为多个完全独立的子事件

**Architecture:** 父事件新增 parent_id 字段关联子事件，甘特图和列表均支持展开/折叠显示子事件，子事件完全独立可单独编辑

**Tech Stack:** PyQt6 (已有)

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `models/event.py` | Event 新增 parent_id 字段 |
| `gui/subevent_dialog.py` | 新建：简化子事件编辑对话框 |
| `gui/event_dialog.py` | 新增子事件标签页 |
| `gui/gantt_view.py` | 展开/折叠功能 |
| `gui/main_window.py` | 添加"分解"按钮，右键菜单 |
| `services/data_service.py` | 父子关系构建逻辑 |

---

## Task 1: Event 模型新增 parent_id 字段

**Files:**
- Modify: `models/event.py`

- [ ] **Step 1: 添加 parent_id 字段到 Event**

在 `Event` dataclass 中 `id` 字段后添加：
```python
parent_id: Optional[str] = None  # 父事件ID
```

- [ ] **Step 2: 验证修改**

检查 models/event.py 中 Event 类是否有 parent_id 字段

---

## Task 2: 创建 SubEventDialog 子事件编辑对话框

**Files:**
- Create: `gui/subevent_dialog.py`

- [ ] **Step 1: 创建简化对话框**

```python
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QDateEdit, QTimeEdit, QDialogButtonBox, QLabel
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
        self.start_date.setDate(self.parent_event.start_date)
        form.addRow("开始日期:", self.start_date)

        self.start_time = QTimeEdit()
        self.start_time.setDisplayFormat("HH:mm")
        if self.parent_event.start_time:
            self.start_time.setTime(self.parent_event.start_time)
        form.addRow("开始时间:", self.start_time)

        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(self.parent_event.end_date)
        form.addRow("结束日期:", self.end_date)

        self.end_time = QTimeEdit()
        self.end_time.setDisplayFormat("HH:mm")
        if self.parent_event.end_time:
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
```

---

## Task 3: EventDialog 新增子事件标签页

**Files:**
- Modify: `gui/event_dialog.py`

- [ ] **Step 1: 添加子事件标签页到 EventDialog**

在 `EventDialog` 的 `_init_ui` 方法中，buttons 之前添加：

```python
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
```

- [ ] **Step 2: 添加子事件相关方法**

```python
def _add_subevent(self):
    from gui.subevent_dialog import SubEventDialog
    dialog = SubEventDialog(self.event if self.event else None, parent=self)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        data = dialog.get_subevent_data()
        # 创建子事件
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
            text = f"{se.title} ({se.start_date} {se.start_time})"
            self.subevents_list.addItem(text)
```

- [ ] **Step 3: 在 get_event 方法中返回子事件**

在 `get_event` 方法末尾添加：
```python
if hasattr(self, '_subevents'):
    # 子事件已处理，此处不需要额外返回
    pass
```

---

## Task 4: DataService 添加父子关系构建

**Files:**
- Modify: `services/data_service.py`

- [ ] **Step 1: 添加获取子事件方法**

在 `DataService` 类中添加：
```python
def get_subevents(self, parent_id: str) -> List[Event]:
    return [e for e in self._events if e.parent_id == parent_id]

def get_parent_event(self, event: Event) -> Optional[Event]:
    if event.parent_id:
        return self.get_event_by_id(event.parent_id)
    return None
```

---

## Task 5: MainWindow 添加分解按钮和右键菜单

**Files:**
- Modify: `gui/main_window.py`

- [ ] **Step 1: 在工具栏添加分解按钮**

在 `_create_tool_bar` 方法中，add_btn 之后添加：
```python
decompose_btn = QPushButton("📂 分解")
decompose_btn.clicked.connect(self._on_decompose_event)
toolbar.addWidget(decompose_btn)
```

- [ ] **Step 2: 添加 _on_decompose_event 方法**

```python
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
```

- [ ] **Step 3: 在右键菜单添加"添加子事件"选项**

在 `_create_event_list_panel` 或适当位置找到右键菜单创建代码，添加：
```python
add_subevent_action = QAction("添加子事件", self)
add_subevent_action.triggered.connect(self._on_add_subevent)
```

并添加 `_on_add_subevent` 方法：
```python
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
```

---

## Task 6: GanttView 添加展开/折叠功能

**Files:**
- Modify: `gui/gantt_view.py`

- [ ] **Step 1: 在 GanttCanvas 中添加展开状态管理**

在 `GanttCanvas.__init__` 中添加：
```python
self.expanded_parents: set = set()
```

- [ ] **Step 2: 修改 paintEvent 绘制展开/折叠按钮**

在绘制任务条之前，添加展开按钮绘制逻辑：
```python
for i, event in enumerate(self.events):
    if event.parent_id is None:  # 只处理顶级事件
        y = header_height + i * 40 + 8
        # 绘制展开/折叠按钮
        has_children = bool(self._get_children(event.id))
        if has_children:
            # 绘制 ▶ 或 ▼
            expanded = event.id in self.expanded_parents
            arrow = "▼" if expanded else "▶"
            painter.drawText(5, y + 20, arrow)
```

- [ ] **Step 3: 添加 _get_children 方法**

```python
def _get_children(self, parent_id: str) -> List[Event]:
    return [e for e in self.events if e.parent_id == parent_id]
```

- [ ] **Step 4: 处理鼠标点击展开/折叠**

在 `paintEvent` 中检测点击区域的展开按钮范围内，切换展开状态。

---

## Task 7: EventList 添加展开/折叠功能

**Files:**
- Modify: `gui/main_window.py`

- [ ] **Step 1: 添加展开状态存储和列表更新**

在 `MainWindow.__init__` 中添加：
```python
self.expanded_parents: set = set()
```

- [ ] **Step 2: 修改 _update_event_list 显示层级**

修改 `_update_event_list` 方法，使用缩进和连接线显示父子关系：

```python
def _update_event_list(self, events=None):
    if events is None:
        events = self.data_service.get_events()

    # 过滤和搜索
    if self.selected_category_id:
        events = [e for e in events if e.category_id == self.selected_category_id]
    if self.selected_priority:
        events = [e for e in events if e.priority == self.selected_priority]
    keyword = self.search_input.text().strip().lower()
    if keyword:
        events = [e for e in events
                 if keyword in e.title.lower() or keyword in e.description.lower()]

    # 构建父子关系
    parent_events = [e for e in events if e.parent_id is None]
    parent_events = sorted(parent_events, key=lambda e: (e.start_date, e.start_time or e.start_date))

    self.event_list.clear()

    for event in parent_events:
        # 添加父事件
        self._add_event_to_list(event)

        # 如果展开，添加子事件
        if event.id in self.expanded_parents:
            children = [e for e in events if e.parent_id == event.id]
            for child in children:
                self._add_subevent_to_list(child, indented=True)

    # 更新计数
    self.event_count_label.setText(f"{len(events)} 个事件")
    self._update_status_bar()

def _add_event_to_list(self, event: Event, indented: bool = False):
    category = self.data_service.get_category_by_id(event.category_id)
    item_widget = EventListItem(event, category)
    list_item = QListWidgetItem()
    list_item.setData(Qt.ItemDataRole.UserRole, event.id)
    if indented:
        list_item.setText("    " + list_item.text())
    self.event_list.addItem(list_item)
    self.event_list.setItemWidget(list_item, item_widget)

def _add_subevent_to_list(self, event: Event):
    self._add_event_to_list(event, indented=True)
```

- [ ] **Step 3: 添加鼠标点击处理展开/折叠**

连接 `event_list.itemClicked` 信号到处理函数，检测是否点击了展开按钮区域。

---

## Task 8: 验证与测试

- [ ] **Step 1: 运行程序验证**

```bash
cd C:\develop\my_schedule
python main.py
```

验证：
1. 创建事件后点击"分解"按钮能否打开子事件添加界面
2. 甘特图中父事件是否有展开/折叠按钮
3. 事件列表是否显示层级关系
4. 删除父事件后子事件是否保留

---

## 总结

完成以上 8 个 Task 后，事件分解功能将全部就绪：
- Task 1: Event 模型 parent_id
- Task 2: SubEventDialog
- Task 3: EventDialog 子事件标签页
- Task 4: DataService 父子关系
- Task 5: MainWindow 分解按钮和右键菜单
- Task 6: GanttView 展开/折叠
- Task 7: EventList 展开/折叠
- Task 8: 验证测试
