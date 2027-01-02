"""How long home_download.metered takes on a meter with many rows (a power sensor that
reports every few seconds over the replayed day): the time at n, 2n and 4n rows.

    python3 p22_metered_time.py
"""
import sys, time
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tools/replay")
import home_download
start = datetime(2026, 1, 15, tzinfo=timezone.utc)
for n in (1000, 2000, 4000, 8000):
    step = 86400.0 / n
    doc = {"time_zone": "Europe/Stockholm", "entry": {"data": {"heat_pump_power_entity": "sensor.power"}},
           "price_series_entity": "sensor.price", "states": {
        "sensor.power": [[(start + timedelta(seconds=step * i)).isoformat(), str(1 + i % 3), {"unit_of_measurement": "kW"}, None] for i in range(n)],
        "sensor.price": [[(start + timedelta(minutes=15 * i)).isoformat(), "1.0", {"unit_of_measurement": "SEK/kWh"}, None] for i in range(96)]}}
    began = time.process_time(); got = home_download.metered(doc, start, start + timedelta(days=1))
    print(f"RESULT rows={n} seconds={time.process_time() - began:.2f} kWh={got[0]:.1f}", flush=True)
