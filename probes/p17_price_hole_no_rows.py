"""Home Assistant off for two hours in the middle of the recorded day: the recorder holds no row
in it, and the price sensor writes again after it. The price each quarter of the hole gets in the
replay, beside what the sensor of the whole record showed and what the home's own solves were
issued (the whole record's prices, as Tibber published them the day before).

    python3 p17_price_hole_no_rows.py
"""
import copy, json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from homeassistant.util import dt as dt_util
doc = json.loads(Path("tests/replay/install-away.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"]); series = doc["price_series_entity"]
ts = datetime.fromisoformat; utc = timezone.utc
off, back = datetime(2026, 10, 30, 15, 50, tzinfo=utc), datetime(2026, 10, 30, 17, 50, tzinfo=utc)
def prices(states, issued, at):
    rec = replay.Recording(states)
    return {ts(r["starts_at"]).astimezone(utc): r["total"]
            for r in replay.fetched_prices(rec, series, issued, rec.newest(), dt_util.as_local(at))}
now = datetime(2026, 10, 30, 15, 30, tzinfo=utc)
whole = prices(doc["states"], {}, now)
holed = copy.deepcopy(doc["states"])
for entity, rows in holed.items():
    attrs, filled = None, []
    for r in rows:
        attrs = r[2] if r[2] is not None else attrs; filled.append([r[0], r[1], attrs, *r[3:]])
    after = [r for r in filled if ts(r[0]) >= back]
    inside = [r for r in filled if off <= ts(r[0]) < back]
    again = [[back.isoformat(), "unavailable", {}, None], [(back + timedelta(seconds=40)).isoformat(), inside[-1][1], inside[-1][2], None]] if inside else []
    holed[entity] = sorted([r for r in filled if ts(r[0]) < off] + again + after, key=lambda r: ts(r[0]))
got = prices(holed, whole, now)
asked = [q for q in sorted(whole) if off - timedelta(minutes=5) <= q < back - timedelta(minutes=5)]
wrong = [q for q in asked if got.get(q) != whole[q]]
print(f"RESULT quarters in the hole={len(asked)} at another price than the home was issued={len(wrong)}")
for q in asked:
    print("RESULT", q.isoformat()[11:16], "issued", whole[q], "replay", got.get(q))
late = prices(holed, whole, back + timedelta(minutes=10))
print("RESULT after the hole, the same quarters at another price:", sum(late.get(q) != whole[q] for q in asked))
