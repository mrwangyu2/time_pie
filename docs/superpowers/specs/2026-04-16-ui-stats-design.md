# my_schedule UI/UX 改进与统计功能设计

## 1. 概述

为 my_schedule 日程管理程序添加暗色主题支持和统计报告弹窗功能，提升用户体验。

## 2. 主题系统

### 2.1 设置项

在 `AppSettings` 中新增：
- `theme_mode: str` - "auto" | "light" | "dark"，默认 "auto"
- `dark_toolbar_only: bool` - 仅工具栏暗色，仅在 theme_mode="dark" 时生效，默认 False

### 2.2 主题模式

| 模式 | 行为 |
|------|------|
| auto | 跟随 Windows 系统深色/浅色设置 |
| light | 强制浅色主题 |
| dark | 强制暗色主题 |
| dark + dark_toolbar_only=True | 仅工具栏/侧边栏暗色，主内容区保持浅色 |

### 2.3 色彩定义

**浅色主题**
```python
LIGHT_COLORS = {
    "background": "#FFFFFF",
    "surface": "#FAFAFA",
    "border": "#E0E0E0",
    "primary": "#4A90D9",
    "text_primary": "#212121",
    "text_secondary": "#757575",
}
```

**暗色主题**
```python
DARK_COLORS = {
    "background": "#1E1E1E",
    "surface": "#2D2D2D",
    "border": "#404040",
    "primary": "#5BA0E8",
    "text_primary": "#E0E0E0",
    "text_secondary": "#A0A0A0",
}
```

### 2.4 实现组件

**ThemeManager 单例**
- `get_instance()` - 获取单例
- `set_theme(mode, dark_toolbar_only)` - 设置主题
- `get_current_palette()` - 获取当前 QPalette
- `apply_stylesheet(widget)` - 应用样式表到控件
- 监听 QApplication 的 paletteChanged 信号，系统主题变化时自动更新

## 3. 统计弹窗

### 3.1 组件

`StatisticsPopup(QDialog)` - 300x400 固定大小弹窗

### 3.2 触发方式

点击状态栏区域触发显示

### 3.3 标签页结构

| 标签 | 内容 |
|------|------|
| 今日 | 今日事件总数、已完成数、完成率、优先级分布 |
| 本周 | 本周事件总数、按日分布柱状图、工作量趋势 |
| 分类 | 各分类事件数量、完成率、耗时占比 |

### 3.4 统计指标

**基础统计**
- 事件总数
- 已完成数
- 未完成数
- 完成率 (百分比)

**优先级分布**
- 重要紧急: 数量 + 占比
- 重要不紧急: 数量 + 占比
- 不重要紧急: 数量 + 占比
- 不重要不紧急: 数量 + 占比

**工作量指标**
- 今日事件时长（开始时间到结束时间之和）
- 本周每日事件数量柱状图
- 分类耗时占比

## 4. 快捷键系统

### 4.1 默认快捷键

| 操作 | 快捷键 |
|------|--------|
| 新建事件 | Ctrl+N |
| 编辑事件 | Enter |
| 删除事件 | Delete |
| 搜索聚焦 | Ctrl+F |
| 导入数据 | Ctrl+I |
| 导出数据 | Ctrl+E |
| 退出程序 | Ctrl+Q |
| 日历视图 | Ctrl+1 |
| 甘特图视图 | Ctrl+2 |

### 4.2 实现组件

**ShortcutManager**
- `get_default_shortcuts()` - 返回默认快捷键映射
- `get_user_shortcuts()` - 从 settings 加载用户自定义
- `save_shortcuts()` - 保存到 settings
- `reset_to_defaults()` - 重置为默认

### 4.3 菜单显示

所有菜单项自动显示对应快捷键，无须手动配置

## 5. 文件变更

| 文件 | 变更 |
|------|------|
| `models/event.py` | AppSettings 新增 theme_mode, dark_toolbar_only |
| `gui/styles.py` | 新增 DARK_COLORS, get_dark_palette() |
| `gui/theme_manager.py` | 新增 ThemeManager 类 |
| `gui/statistics_popup.py` | 新增 StatisticsPopup 类 |
| `gui/main_window.py` | 状态栏点击事件、主题切换菜单 |
| `services/data_service.py` | 无变更 |

## 6. 依赖

- PyQt6 (已有)
- 无新增外部依赖

## 7. 测试要点

1. 主题切换后所有视图、日历、甘特图、对话框均正确响应
2. 统计弹窗数据与实际事件数据一致
3. 快捷键在所有场景下正常工作
