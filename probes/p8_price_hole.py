"""The price sensor unavailable for 90 minutes in the middle of the recorded day, the home's own solves holding every price:
the rows the replay hands the coordinator, beside what the live program had from Tibber."""
import copy, json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo
import replay
from homeassistant.util import dt as dt_util
doc = json.loads(Path("tests/replay/install-away.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"]); series = doc["price_series_entity"]
hole = [datetime(2026, 10, 30, 17, 20, tzinfo=timezone.utc), datetime(2026, 10, 30, 18, 50, tzinfo=timezone.utc)]
issued = {datetime(2026, 10, 30, tzinfo=timezone.utc) + timedelta(minutes=15 * n): 1.0 for n in range(-8, 192)}  # every quarter was issued
def count(states, label):
    rec = replay.Recording(states); now = dt_util.as_local(datetime(2026, 10, 30, 18, 0, tzinfo=timezone.utc))
    rows = {datetime.fromisoformat(r["starts_at"]).astimezone(timezone.utc) for r in replay.fetched_prices(rec, series, issued, rec.newest(), now)}
    want = [hole[0].replace(minute=15) + timedelta(minutes=15 * n) for n in range(0, 7)]
    print(f"RESULT {label}: rows={len(rows)} quarters 17:15-18:45Z with a price={sum(t in rows for t in want)}/7 the quarter in force at 18:00Z has one={datetime(2026, 10, 30, 18, 0, tzinfo=timezone.utc) in rows}")
count(doc["states"], "sensor whole")
holed = copy.deepcopy(doc["states"]); rows = holed[series]
kept = [r for r in rows if not hole[0] <= datetime.fromisoformat(r[0]) < hole[1]]
last = [r for r in rows if datetime.fromisoformat(r[0]) < hole[1]][-1]
kept += [[hole[0].isoformat(), "unavailable", None, None], [hole[1].isoformat(), last[1], None, None]]
holed[series] = sorted(kept, key=lambda r: datetime.fromisoformat(r[0]))
count(holed, "sensor unavailable 17:20-18:50Z")
