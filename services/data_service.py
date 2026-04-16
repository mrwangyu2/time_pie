import json
import os
from datetime import datetime
from typing import List, Optional
from pathlib import Path

from models.event import Event, Category, AppSettings


class DataService:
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
        self._data_file = Path(__file__).parent.parent / "doc" / "schedule_data.json"
        self._events: List[Event] = []
        self._categories: List[Category] = []
        self._settings = AppSettings()
        self._load_data()

    def _load_data(self):
        if not self._data_file.exists():
            self._create_default_data()
            return

        try:
            with open(self._data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self._events = [Event.from_dict(e) for e in data.get('events', [])]
            self._categories = [Category.from_dict(c) for c in data.get('categories', [])]
            self._settings = AppSettings.from_dict(data.get('settings', {}))

            if not self._categories:
                self._create_default_categories()
            else:
                has_default = any(c.is_default for c in self._categories)
                if not has_default:
                    self._categories[0].is_default = True

        except Exception as e:
            print(f"Error loading data: {e}")
            self._create_default_data()

    def _create_default_data(self):
        self._create_default_categories()
        self._events = []
        self._save_data()

    def _create_default_categories(self):
        self._categories = [
            Category(name="工作", color="#E74C3C", is_default=True),
            Category(name="学习", color="#3498DB"),
            Category(name="生活", color="#27AE60"),
        ]
        if self._data_file.exists():
            self._save_data()

    def _save_data(self):
        self._data_file.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "version": "1.0",
            "events": [e.to_dict() for e in self._events],
            "categories": [c.to_dict() for c in self._categories],
            "settings": self._settings.to_dict()
        }
        with open(self._data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_events(self) -> List[Event]:
        return self._events.copy()

    def get_event_by_id(self, event_id: str) -> Optional[Event]:
        for event in self._events:
            if event.id == event_id:
                return event
        return None

    def add_event(self, event: Event) -> Event:
        event.created_at = datetime.now()
        event.updated_at = datetime.now()
        self._events.append(event)
        self._save_data()
        return event

    def update_event(self, event: Event) -> Event:
        event.updated_at = datetime.now()
        for i, e in enumerate(self._events):
            if e.id == event.id:
                self._events[i] = event
                break
        self._save_data()
        return event

    def delete_event(self, event_id: str) -> bool:
        for i, e in enumerate(self._events):
            if e.id == event_id:
                self._events.pop(i)
                self._save_data()
                return True
        return False

    def get_categories(self) -> List[Category]:
        return self._categories.copy()

    def get_category_by_id(self, category_id: str) -> Optional[Category]:
        for category in self._categories:
            if category.id == category_id:
                return category
        return None

    def add_category(self, category: Category) -> Category:
        self._categories.append(category)
        self._save_data()
        return category

    def update_category(self, category: Category) -> Category:
        for i, c in enumerate(self._categories):
            if c.id == category.id:
                self._categories[i] = category
                break
        self._save_data()
        return category

    def delete_category(self, category_id: str) -> bool:
        for i, c in enumerate(self._categories):
            if c.id == category_id:
                if c.is_default:
                    return False
                self._categories.pop(i)
                for event in self._events:
                    if event.category_id == category_id:
                        event.category_id = None
                self._save_data()
                return True
        return False

    def get_settings(self) -> AppSettings:
        return self._settings

    def update_settings(self, settings: AppSettings):
        self._settings = settings
        self._save_data()

    def export_data(self, file_path: str):
        data = {
            "version": "1.0",
            "events": [e.to_dict() for e in self._events],
            "categories": [c.to_dict() for c in self._categories],
            "settings": self._settings.to_dict()
        }
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def import_data(self, file_path: str) -> bool:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            self._events = [Event.from_dict(e) for e in data.get('events', [])]
            self._categories = [Category.from_dict(c) for c in data.get('categories', [])]
            if 'settings' in data:
                self._settings = AppSettings.from_dict(data['settings'])

            self._save_data()
            return True
        except Exception as e:
            print(f"Error importing data: {e}")
            return False

    def search_events(self, keyword: str) -> List[Event]:
        keyword = keyword.lower()
        results = []
        for event in self._events:
            if keyword in event.title.lower() or keyword in event.description.lower():
                results.append(event)
        return results

    def filter_events(
        self,
        category_id: Optional[str] = None,
        priority=None,
        start_date=None,
        end_date=None
    ) -> List[Event]:
        results = self._events.copy()

        if category_id:
            results = [e for e in results if e.category_id == category_id]

        if priority:
            results = [e for e in results if e.priority == priority]

        if start_date:
            results = [e for e in results if e.start_date >= start_date]

        if end_date:
            results = [e for e in results if e.end_date <= end_date]

        return results

    def get_events_for_date(self, target_date) -> List[Event]:
        events = []
        for event in self._events:
            if event.start_date <= target_date <= event.end_date:
                events.append(event)
        return events

    def get_subevents(self, parent_id: str) -> List[Event]:
        return [e for e in self._events if e.parent_id == parent_id]

    def get_parent_event(self, event: Event) -> Optional[Event]:
        if event.parent_id:
            return self.get_event_by_id(event.parent_id)
        return None
