from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QListWidget,
    QListWidgetItem, QPushButton, QLabel, QMessageBox
)

from models.event import Category
from services.data_service import DataService
from gui.category_dialog import CategoryDialog


class CategoryManager(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data_service = DataService()

        self.setWindowTitle("管理分类")
        self.setMinimumSize(450, 400)

        self._init_ui()
        self._load_categories()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        layout.addWidget(QLabel("<b>分类列表</b>"))

        self.category_list = QListWidget()
        layout.addWidget(self.category_list)

        buttons = QHBoxLayout()

        self.add_btn = QPushButton("添加")
        self.add_btn.clicked.connect(self._on_add)
        buttons.addWidget(self.add_btn)

        self.edit_btn = QPushButton("编辑")
        self.edit_btn.clicked.connect(self._on_edit)
        buttons.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("删除")
        self.delete_btn.clicked.connect(self._on_delete)
        buttons.addWidget(self.delete_btn)

        buttons.addStretch()

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        buttons.addWidget(close_btn)

        layout.addLayout(buttons)

    def _load_categories(self):
        self.category_list.clear()
        categories = self.data_service.get_categories()

        for cat in categories:
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, cat.id)
            item.setText(f"{cat.name} {'(默认)' if cat.is_default else ''}")
            item.setForeground(QColor(cat.color))
            self.category_list.addItem(item)

    def _on_add(self):
        dialog = CategoryDialog(parent=self)
        if dialog.exec() == CategoryDialog.DialogCode.Accepted:
            category = dialog.get_category()
            self.data_service.add_category(category)
            self._load_categories()

    def _on_edit(self):
        current_item = self.category_list.currentItem()
        if not current_item:
            return

        category_id = current_item.data(Qt.ItemDataRole.UserRole)
        category = self.data_service.get_category_by_id(category_id)
        if not category:
            return

        dialog = CategoryDialog(category, self)
        if dialog.exec() == CategoryDialog.DialogCode.Accepted:
            updated_category = dialog.get_category()
            self.data_service.update_category(updated_category)
            self._load_categories()

    def _on_delete(self):
        current_item = self.category_list.currentItem()
        if not current_item:
            return

        category_id = current_item.data(Qt.ItemDataRole.UserRole)
        category = self.data_service.get_category_by_id(category_id)

        if not category:
            return

        if category.is_default:
            QMessageBox.warning(self, "无法删除", "默认分类不能删除！")
            return

        reply = QMessageBox.question(
            self, "确认删除",
            f"确定要删除分类「{category.name}」吗？\n该分类下的所有事件将变为无分类状态。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            if self.data_service.delete_category(category_id):
                self._load_categories()
