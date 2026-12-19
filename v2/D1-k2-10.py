"""V2 for D1-k2-10: no prior outage. A healthy price entity carrying today's 24 hourly rows at
12:07; then the entity never updates (frozen: same state and attributes) while the clock advances
1 h per cycle for 48 cycles, calling the real _fetch_tibber_prices each cycle. Comparison arm:
the entity goes 'unavailable' at the same moment. Metric per arm: cycles with no published price
covering now (_known_prices_for([now]) empty), UpdateFailed raised in those cycles, cycles in which
a price_feed_stale* repair is present, WARNING-or-above log records."""
import asyncio, logging, os, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.util import dt as dt_util
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
recs = []
class H(logging.Handler):
    def emit(self, r): recs.append(r)
logging.getLogger().addHandler(H())
NOW = datetime(2026, 12, 10, 12, 7, tzinfo=timezone.utc)
today = NOW.replace(hour=0, minute=0)
rows = [{"start": (today + timedelta(hours=h)).isoformat(), "end": (today + timedelta(hours=h + 1)).isoformat(),
         "value": 1.0 + 0.1 * h} for h in range(24)]
def arm(kind):
    recs.clear(); dt_util.freeze(NOW)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=NOW))
    st = FakeState("1.2", last_updated=NOW - timedelta(hours=1), unit="SEK/kWh",
                   attributes={"raw_today": rows, "unit_of_measurement": "SEK/kWh"})
    hass.states.set("sensor.price", st)
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
           const.CONF_PRICE_ENTITY: "sensor.price"}
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(co._fetch_tibber_prices())
    if kind == "unavailable":
        hass.states.set("sensor.price", FakeState("unavailable", last_updated=NOW))
    uncovered = raised = issue_cycles = 0
    for i in range(1, 49):
        dt_util.freeze(NOW + timedelta(hours=i))
        r = 0
        try:
            asyncio.run(co._fetch_tibber_prices())
        except UpdateFailed:
            r = 1
        if not co._known_prices_for([dt_util.now()]):
            uncovered += 1; raised += r
            issue_cycles += int(any(str(x[1]).startswith("price_feed_stale") for x in getattr(hass, "issues", [])))
    w = sum(x.levelno >= logging.WARNING for x in recs)
    dt_util.freeze(None)
    print(f"V2 {kind}: uncovered_cycles={uncovered} raised_in_uncovered={raised} repair_present_in_uncovered={issue_cycles} warnings={w}")
for k in ("frozen", "unavailable"):
    arm(k)
