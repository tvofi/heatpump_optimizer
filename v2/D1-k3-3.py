#!/usr/bin/env python3
"""V2 D1-k3-3: a parsed-but-stale price fetch replaces a covering series.

Metric (V2): price-entity seam only, swept over how stale the entity's raw_today is.
covered = len(coordinator._known_prices_for(96 x 15-min steps from plan_step_start(now)))
before vs after ONE coordinator._fetch_tibber_prices(); 'regressed' = after < before.
Also the async_run_optimization rc and _tibber_outage_cycles after the fetch.
Arms (shift of the entity's 24 hourly rows relative to today 00:00 local):
  -24h (all yesterday), -18h (ends 6h before midnight... i.e. all past),
  then today's rows (null) and a partial arm whose rows end 1 h after now.
"""
import os, sys, asyncio, logging
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(k,"1")
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
logging.disable(logging.CRITICAL)
from datetime import timedelta
import golden
from golden import START
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm, const
from heatpump_optimizer.plan_step import plan_step_start
dt_util.DEFAULT_TIME_ZONE = golden.SCENARIO_ZONE
dt_util.freeze(START); NOW = dt_util.now()
GRID = [plan_step_start(NOW) + timedelta(minutes=15*i) for i in range(96)]

def run(first_row, n_rows):
    cfg = {**golden.coordinator_scenarios()["coord_minimal"], const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
           const.CONF_PRICE_ENTITY: "sensor.p"}
    hass = FakeHass()
    rows = [{"start": (first_row + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(n_rows)]
    hass.states.set("sensor.p", FakeState("0.5", attributes={"unit_of_measurement": "SEK/kWh", "raw_today": rows, "raw_tomorrow": []}))
    c = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    c._prices = [{"total": 1.0, "starts_at": (NOW + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(-2, 30)]
    c._weather_forecast = [{"datetime": (NOW + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 3.0, "precipitation": 0.0} for h in range(48)]
    before = len(c._known_prices_for(GRID))
    err = None
    try: asyncio.run(c._fetch_tibber_prices())
    except Exception as e: err = type(e).__name__
    after = len(c._known_prices_for(GRID))
    rc = asyncio.run(c.async_run_optimization())
    return before, after, rc, c._tibber_outage_cycles, err

midnight = NOW.replace(hour=0, minute=0, second=0, microsecond=0)
arms = {"stale_yesterday": (midnight - timedelta(hours=24), 24),
        "stale_all_past_today": (NOW - timedelta(hours=26), 25),
        "partial_ends_1h_after_now": (NOW - timedelta(hours=23), 24),
        "null_today": (midnight, 24)}
reg = 0
for name, (a, n) in arms.items():
    b, af, rc, oc, err = run(a, n)
    r = af < b
    if not name.startswith("null"): reg += (af == 0 and b > 0)
    print(f"# {name}: covered_before={b} covered_after={af} rc={rc!r} outage_cycles={oc} err={err} regressed={r}")
print(f"RESULT v2_zero_cover_installs={reg} of 2 stale arms (partial arm reported, not counted)")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
