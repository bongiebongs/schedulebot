from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

from config import CLASSES, TIMEZONE

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# words users might type, mapped to a weekday name
DAY_ALIASES = {
    "mon": "Monday", "monday": "Monday",
    "tue": "Tuesday", "tues": "Tuesday", "tuesday": "Tuesday",
    "wed": "Wednesday", "wednesday": "Wednesday",
    "thu": "Thursday", "thur": "Thursday", "thurs": "Thursday", "thursday": "Thursday",
    "fri": "Friday", "friday": "Friday",
    "sat": "Saturday", "saturday": "Saturday",
    "sun": "Sunday", "sunday": "Sunday",
}


def now_local() -> datetime:
    return datetime.now(ZoneInfo(TIMEZONE))


def week_start_for(d: date) -> date:
    """Monday of the week containing d."""
    return d - timedelta(days=d.weekday())


def current_week_start() -> date:
    return week_start_for(now_local().date())


def classes_on_day(day_name: str):
    return [c for c in CLASSES if c["day"] == day_name]


def class_by_id(class_id: str):
    for c in CLASSES:
        if c["id"] == class_id:
            return c
    return None


def find_day_and_date_in_text(text: str):
    """
    Very lightweight parser: looks for a weekday name, or 'today'/'tomorrow',
    in free text and returns (day_name, target_date) or (None, None) if not found.
    Doesn't try to resolve which *occurrence* beyond the current/next one.
    """
    text_lower = text.lower()
    today = now_local().date()

    if "tomorrow" in text_lower:
        d = today + timedelta(days=1)
        return DAY_NAMES[d.weekday()], d
    if "today" in text_lower or "tonight" in text_lower:
        return DAY_NAMES[today.weekday()], today

    for word, day_name in DAY_ALIASES.items():
        if word in text_lower.split() or f" {word} " in f" {text_lower} ":
            # find the next occurrence of that weekday on/after today
            target_weekday = DAY_NAMES.index(day_name)
            days_ahead = (target_weekday - today.weekday()) % 7
            d = today + timedelta(days=days_ahead)
            return day_name, d

    return None, None
