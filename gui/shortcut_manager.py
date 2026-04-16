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
