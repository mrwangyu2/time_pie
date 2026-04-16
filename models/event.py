from dataclasses import dataclass, field, asdict
from datetime import datetime, date, time
from enum import Enum
from typing import Optional
import uuid


class Priority(Enum):
    IMPORTANT_URGENT = "important_urgent"
    IMPORTANT_NOT_URGENT = "important_not_urgent"
    NOT_IMPORTANT_URGENT = "not_important_urgent"
    NOT_IMPORTANT_NOT_URGENT = "not_important_not_urgent"


class RepeatType(Enum):
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"


@dataclass
class Event:
    title: str
    description: str = ""
    category_id: Optional[str] = None
    start_date: date = field(default_factory=date.today)
    start_time: Optional[time] = None
    end_date: date = field(default_factory=date.today)
    end_time: Optional[time] = None
    is_milestone: bool = False
    progress: int = 0
    dependencies: list = field(default_factory=list)
    parent_id: Optional[str] = None
    priority: Priority = Priority.IMPORTANT_URGENT
    color: str = "#4A90D9"
    repeat: RepeatType = RepeatType.NONE
    reminder: int = 15
    completed: bool = False
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        data = asdict(self)
        data['priority'] = self.priority.value
        data['repeat'] = self.repeat.value
        data['start_date'] = self.start_date.isoformat()
        data['end_date'] = self.end_date.isoformat()
        if self.start_time:
            data['start_time'] = self.start_time.isoformat()
        if self.end_time:
            data['end_time'] = self.end_time.isoformat()
        data['created_at'] = self.created_at.isoformat()
        data['updated_at'] = self.updated_at.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'Event':
        if data is None:
            return None
        data = data.copy()
        data['priority'] = Priority(data.get('priority', 'important_urgent'))
        data['repeat'] = RepeatType(data.get('repeat', 'none'))
        if isinstance(data.get('start_date'), str):
            data['start_date'] = date.fromisoformat(data['start_date'])
        if isinstance(data.get('end_date'), str):
            data['end_date'] = date.fromisoformat(data['end_date'])
        if isinstance(data.get('start_time'), str):
            data['start_time'] = time.fromisoformat(data['start_time']) if data['start_time'] else None
        if isinstance(data.get('end_time'), str):
            data['end_time'] = time.fromisoformat(data['end_time']) if data['end_time'] else None
        if isinstance(data.get('created_at'), str):
            data['created_at'] = datetime.fromisoformat(data['created_at'])
        if isinstance(data.get('updated_at'), str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'])
        return cls(**data)

    def update_time(self):
        self.updated_at = datetime.now()


@dataclass
class Category:
    name: str
    color: str = "#4A90D9"
    is_default: bool = False
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'Category':
        if data is None:
            return None
        return cls(**data)


@dataclass
class AppSettings:
    theme: str = "light"
    startup_enabled: bool = False
    default_reminder: int = 15
    minimize_to_tray: bool = True

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'AppSettings':
        if data is None:
            return cls()
        valid_fields = {f.name for f in dataclasses.fields(cls)}
        filtered_data = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered_data)
