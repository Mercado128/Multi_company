from datetime import datetime, timezone, timedelta


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def is_due_soon(due_date: datetime | None, days: int = 2) -> bool:
    if not due_date:
        return False
    now = datetime.utcnow()
    return now <= due_date <= (now + timedelta(days=days))
