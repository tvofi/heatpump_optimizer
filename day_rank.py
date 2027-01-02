"""The day's price rank from a list that starts at the hour it is read, as a rolling list does. Run in the blueprints tree: python day_rank.py

Control: the same prices listed from local midnight.
"""
from datetime import datetime, timedelta, timezone

from heatpump_optimizer import price_model as PM

UTC = timezone.utc
DAY = datetime(2026, 12, 10, tzinfo=UTC)
COST = [0.5, 0.45, 0.42, 0.40, 0.42, 0.55, 0.9, 1.5, 1.7, 1.3, 1.0, 0.95, 0.9, 0.85, 0.9, 1.1, 1.5, 1.9, 2.0, 1.6, 1.2, 0.9, 0.7, 0.6]


def entries(first):
    return [{"starts_at": DAY + timedelta(hours=h), "startsAt": (DAY + timedelta(hours=h)).isoformat(), "total": COST[h % 24]} for h in range(first, 48)]


for name, first_at in (("from midnight (control)", lambda h: 0), ("from 01:00", lambda h: 1), ("from the hour it is read", lambda h: h)):
    ranks = []
    for h in range(0, 24, 3):
        prices = PM.DayPrices().price_now(COST[h], entries(first_at(h)), DAY + timedelta(hours=h, minutes=1), lambda at: 0.0)
        ranks.append(prices["price_day_rank"])
    print(f"{name:26s} rank at 00, 03 .. 21: {[None if r is None else round(r, 2) for r in ranks]}")
