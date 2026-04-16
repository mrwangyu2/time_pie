from datetime import date, datetime, timedelta
from typing import List, Tuple


WEEKDAYS = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
WEEKDAYS_SHORT = ['一', '二', '三', '四', '五', '六', '日']
MONTHS = ['一月', '二月', '三月', '四月', '五月', '六月',
          '七月', '八月', '九月', '十月', '十一月', '十二月']


def get_month_calendar_dates(year: int, month: int) -> List[List[date]]:
    first_day = date(year, month, 1)
    last_day = date(year, month, 28)
    while last_day.month == month or last_day.day > 28:
        next_day = last_day + timedelta(days=1)
        if next_day.month != month:
            last_day = next_day - timedelta(days=1)
            break
        last_day = next_day

    start_weekday = first_day.weekday()
    dates = []

    current = first_day - timedelta(days=start_weekday)

    while current <= last_day + timedelta(days=6 - last_day.weekday()):
        week = []
        for _ in range(7):
            week.append(current)
            current += timedelta(days=1)
        dates.append(week)

    return dates


def get_week_dates(target_date: date) -> List[date]:
    start = target_date - timedelta(days=target_date.weekday())
    return [start + timedelta(days=i) for i in range(7)]


def get_date_range_text(start_date: date, end_date: date) -> str:
    if start_date == end_date:
        return format_date(start_date)
    if start_date.month == end_date.month and start_date.year == end_date.year:
        return f"{start_date.day}-{end_date.day} {MONTHS[start_date.month-1]}"
    return f"{format_date(start_date)} - {format_date(end_date)}"


def format_date(d: date) -> str:
    return f"{d.year}年{d.month}月{d.day}日"


def format_time(t) -> str:
    if t is None:
        return ""
    return t.strftime("%H:%M")


def format_datetime(dt: datetime) -> str:
    return dt.strftime("%Y年%m月%d日 %H:%M")


def get_days_in_month(year: int, month: int) -> int:
    if month == 12:
        next_month = date(year + 1, 1, 1)
    else:
        next_month = date(year, month + 1, 1)
    last_day = next_month - timedelta(days=1)
    return last_day.day


def is_same_day(d1: date, d2: date) -> bool:
    return d1.year == d2.year and d1.month == d2.month and d1.day == d2.day


def is_today(d: date) -> bool:
    return is_same_day(d, date.today())


def get_quarter_dates(year: int, quarter: int) -> Tuple[date, date]:
    month_map = {1: (1, 3), 2: (4, 6), 3: (7, 9), 4: (10, 12)}
    start_month, end_month = month_map[quarter]
    start = date(year, start_month, 1)
    end = date(year, end_month, get_days_in_month(year, end_month))
    return start, end


def calculate_duration_minutes(start_date: date, start_time, end_date: date, end_time) -> int:
    start_dt = datetime.combine(start_date, start_time or datetime.min.time())
    end_dt = datetime.combine(end_date, end_time or datetime.max.time())
    return int((end_dt - start_dt).total_seconds() / 60)


def get_priority_color(priority) -> str:
    from models.event import Priority
    colors = {
        Priority.IMPORTANT_URGENT: "#E74C3C",
        Priority.IMPORTANT_NOT_URGENT: "#3498DB",
        Priority.NOT_IMPORTANT_URGENT: "#F39C12",
        Priority.NOT_IMPORTANT_NOT_URGENT: "#27AE60"
    }
    return colors.get(priority, "#95A5A6")
