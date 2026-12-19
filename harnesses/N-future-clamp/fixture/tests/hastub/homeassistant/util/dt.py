from datetime import datetime, timezone
def now(): return datetime.now(timezone.utc)
def as_utc(d): return d.astimezone(timezone.utc)
