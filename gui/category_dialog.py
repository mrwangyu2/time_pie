from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QHBoxLayout,
    QLineEdit, QLabel, QPushButton, QComboBox,
    QDialogButtonBox, QColorDialog, QCheckBox,
    QMessageBox
)

from models.event import Category
from gui.styles import Colors


class CategoryDialog(QDialog):
    def __init__(self, category: Optional[Category] = None, parent=None):
        super().__init__(parent)
        self.category = category
        self.is_editing = category is not None

        self.setWindowTitle("编辑分类" if self.is_editing else "新建分类")
        self.setMinimumWidth(400)
        self.setMinimumHeight(200)

        self._init_ui()
        self._load_category_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        form_layout = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("输入分类名称")
        self.name_input.setMinimumWidth(200)
        form_layout.addRow("名称:", self.name_input)

        color_layout = QHBoxLayout()
        self.color_btn = QPushButton()
        self.color_btn.setFixedSize(60, 30)
        self.color_btn.clicked.connect(self._choose_color)
        color_layout.addWidget(self.color_btn)
        color_layout.addWidget(QLabel("点击选择颜色"))
        color_layout.addStretch()
        form_layout.addRow("颜色:", color_layout)

        self.is_default_check = QCheckBox("设为默认分类")
        form_layout.addRow("", self.is_default_check)

        layout.addLayout(form_layout)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_accepted)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self.color = QColor(Colors.PRIMARY)
        self._update_color_button()

    def _update_color_button(self):
        self.color_btn.setStyleSheet(f"background-color: {self.color.name()}; border: 1px solid #E0E0E0;")

    def _choose_color(self):
        color = QColorDialog.getColor(self.color, self, "选择分类颜色")
        if color.isValid():
            self.color = color
            self._update_color_button()

    def _load_category_data(self):
        if not self.category:
            self._update_color_button()
            return

        self.name_input.setText(self.category.name)
        self.is_default_check.setChecked(self.category.is_default)
        self.color = QColor(self.category.color)
        self._update_color_button()

        if self.category.is_default:
            self.is_default_check.setEnabled(False)

    def _on_accepted(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "输入错误", "请输入分类名称！")
            self.name_input.setFocus()
            return
        self.accept()

    def get_category(self) -> Category:
        if self.category:
            category = self.category
        else:
            category = Category(name="")

        category.name = self.name_input.text().strip()
        category.color = self.color.name()
        category.is_default = self.is_default_check.isChecked()

        return category
