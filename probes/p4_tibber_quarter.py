"""The price the replay plans each quarter on, beside the price the home's own sensor showed during that quarter.
usage: p4_tibber_quarter.py            (the committed install-away.json)"""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
from homeassistant.util import dt as dt_util
from zoneinfo import ZoneInfo
doc = json.loads(Path("tests/replay/install-away.json").read_text())
dt_util.DEFAULT_TIME_ZONE = ZoneInfo(doc["time_zone"])
rec = replay.Recording(doc["states"]); series = doc["price_series_entity"]
first, last = rec.rows[series][0][0], rec.rows[series][-1][0]
now = dt_util.as_local(last)
rows = {datetime.fromisoformat(r["starts_at"]).astimezone(timezone.utc): r["total"] for r in replay.fetched_prices(rec, series, {}, last, now)}
wrong = same = flat = 0
t = datetime(first.year, first.month, first.day, first.hour, 15 * (first.minute // 15), tzinfo=timezone.utc) + timedelta(minutes=15)
while t + timedelta(minutes=15) <= last:
    told = [r for r in rec.rows[series] if t <= r[0] < t + timedelta(minutes=15)]
    if told:
        real, planned = float(told[-1][1]), rows.get(t)
        ok = planned == real
        same += ok; wrong += not ok
        print(t.isoformat()[11:16], "sensor", real, "written", told[-1][0].isoformat()[11:23], "replay", planned, "" if ok else "WRONG")
    t += timedelta(minutes=15)
print(f"RESULT quarters={same + wrong} replay_has_the_quarter_s_own_price={same} another={wrong}")
