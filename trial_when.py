"""When to ask: how late the plan gets tomorrow, and how many requests Nord Pool sees in a day.

Run: HASTUB_TZ=Europe/Stockholm python trial_when.py <tree>
Every rule goes through the feed object being built (PriceFeed.take, known_for). Throwaway.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TREE = Path(sys.argv[1])
sys.path[:0] = [str(TREE / "tests"), str(TREE / "tests" / "hastub")]
import harness  # noqa: E402,F401
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import price_feed as pf  # noqa: E402

HOME, UTC = dt_util.DEFAULT_TIME_ZONE, ZoneInfo("UTC")
DAY = datetime(2026, 11, 10, tzinfo=HOME)


def day_rows(day):
    start = datetime(day.year, day.month, day.day, tzinfo=HOME)
    return [{"total": 1.0 + (i % 96) / 100, "starts_at": (start.astimezone(UTC) + timedelta(minutes=15 * i)).isoformat(), "level": "NORMAL"}
            for i in range(96)]


def last_quarter(day):
    return datetime(day.year, day.month, day.day, 23, 45, tzinfo=HOME)


class World:
    """Nord Pool, and Home Assistant's own store in front of it, as the two releases keep it."""

    def __init__(self, published, poll_offset, release):
        self.published, self.release, self.requests = published, release, 0
        self.poll_offset = 0 if release == "2025.6.0" else poll_offset  # the old one polls on the hour

    def store_has(self, day, now):
        """Whether the integration's own hourly poll has fetched ``day`` by ``now``."""
        if day <= DAY.date():
            return True
        first = self.published.replace(minute=self.poll_offset, second=0)
        first = first if first >= self.published else first + timedelta(hours=1)
        return now >= first

    def action(self, day, now):
        if not (self.release != "2025.6.0" and self.store_has(day, now)):
            self.requests += 1
        return day_rows(day) if day <= DAY.date() or now >= self.published else []


def covers(feed, day):
    return bool(feed.known_for([last_quarter(day)]))


def run(rule, period, phase, poll, published, release):
    world, feed, got = World(published, poll, release), pf.PriceFeed(day_rows(DAY)), None
    today, tomorrow = DAY.date(), DAY.date() + timedelta(days=1)
    now = DAY + timedelta(minutes=phase)
    while now < DAY + timedelta(days=1):
        if rule == "Tibber, as today":
            rows = day_rows(today) + (day_rows(tomorrow) if now >= published else [])
        elif rule == "the integration's own hourly store":
            rows = day_rows(today) + (day_rows(tomorrow) if world.store_has(tomorrow, now) else [])
        elif rule == "action, both days, every cycle":
            rows = world.action(today, now) + world.action(tomorrow, now)
        else:  # action, only for a day not held, tomorrow from 12:45
            rows = list(feed.rows)
            if not covers(feed, today):
                rows += world.action(today, now)
            if not covers(feed, tomorrow) and (now.hour, now.minute) >= (12, 45):
                rows += world.action(tomorrow, now)
        feed.take(rows, now)
        if got is None and covers(feed, tomorrow):
            got = now
        now += timedelta(minutes=period)
    return (got - published).total_seconds() / 60, world.requests


RULES = ("Tibber, as today", "the integration's own hourly store", "action, both days, every cycle",
         "action, only for a day not held, tomorrow from 12:45")
print("minutes from publication to the first plan with tomorrow's last quarter; requests to Nord Pool a day")
for period in (30, 15):
    for published in (DAY.replace(hour=12, minute=57), DAY.replace(hour=13, minute=42)):
        for rule in RULES:
            for release in ("2025.6.0", "2026.12.4"):
                runs = [run(rule, period, phase, poll, published, release)
                        for phase in range(0, period, 3) for poll in range(0, 60, 7)]
                late, req = [r[0] for r in runs], [r[1] for r in runs]
                print(f"cycle {period} published {published:%H:%M} {release:9s} {rule:53s} "
                      f"late mean {sum(late) / len(late):5.1f} max {max(late):4.0f} | requests mean {sum(req) / len(req):5.1f} max {max(req)}")
