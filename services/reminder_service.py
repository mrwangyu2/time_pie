import threading
import time
import json
from datetime import datetime, timedelta
from typing import Callable, Optional
from pathlib import Path
from win10toast import ToastNotifier

from models.event import Event


class ReminderService:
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
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self._toaster = ToastNotifier()
        self._callback: Optional[Callable] = None
        self._reminded_events: set = set()
        self._reminded_file = Path(__file__).parent.parent / "doc" / "reminded_events.json"
        self._load_reminded_events()

    def _load_reminded_events(self):
        if self._reminded_file.exists():
            try:
                with open(self._reminded_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._reminded_events = set(data.get('reminded', []))
            except Exception:
                self._reminded_events = set()

    def _save_reminded_events(self):
        self._reminded_file.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(self._reminded_file, 'w', encoding='utf-8') as f:
                json.dump({'reminded': list(self._reminded_events)}, f)
        except Exception:
            pass

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._check_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)

    def set_callback(self, callback: Callable):
        self._callback = callback

    def _check_loop(self):
        while self._running:
            try:
                self._check_reminders()
            except Exception as e:
                print(f"Error checking reminders: {e}")
            time.sleep(30)

    def _check_reminders(self):
        from services.data_service import DataService
        data_service = DataService()
        now = datetime.now()

        for event in data_service.get_events():
            if event.completed:
                continue

            event_time = self._get_event_datetime(event)
            if event_time is None:
                continue

            reminder_time = event_time - timedelta(minutes=event.reminder)
            time_diff = (reminder_time - now).total_seconds()

            if 0 <= time_diff <= 60 and event.id not in self._reminded_events:
                self._reminded_events.add(event.id)
                self._save_reminded_events()
                self._show_notification(event)

    def _get_event_datetime(self, event: Event) -> Optional[datetime]:
        if event.start_time:
            return datetime.combine(event.start_date, event.start_time)
        else:
            return datetime.combine(event.start_date, datetime.min.time())

    def _show_notification(self, event: Event):
        from services.data_service import DataService
        data_service = DataService()
        category = data_service.get_category_by_id(event.category_id)

        title = f"提醒: {event.title}"
        if event.start_time:
            time_str = event.start_time.strftime("%H:%M")
            title = f"[{time_str}] {event.title}"

        message = event.description or ""
        if category:
            message = f"[{category.name}] {message}"

        try:
            self._toaster.show_toast(
                title=title,
                msg=message[:200],
                duration=10,
                threaded=True
            )
        except Exception as e:
            print(f"Error showing notification: {e}")

        if self._callback:
            try:
                self._callback(event)
            except Exception as e:
                print(f"Error in callback: {e}")

    def clear_reminded(self, event_id: str):
        self._reminded_events.discard(event_id)
        self._save_reminded_events()

    def reset_reminded_events(self):
        self._reminded_events.clear()
        self._save_reminded_events()
