"""D1 round12pre k3 ex1 -- a stored instant whose UTC conversion overflows
(the first hours of year 1 at a positive offset, e.g. "0001-01-01T00:00:00+05:00")
parses through every stored-instant reader and its narrow (TypeError, ValueError)
guard, passes the store boundary unchanged (it is not ahead of the clock), and
raises OverflowError at the first as_utc / utc_instant downstream.

Metric: escapes[<seam>] = OverflowError raised out of the real production call,
  counted per call, over CALLS=3 calls per seam (keyed on the exception the seam
  delivers to its caller):
  snow    -- thermal store {"last_heavy_snow": X} loaded by the real
             HeatPumpOptimizerCoordinator._async_load_thermal_learning
             (coordinator:_stored_isoformat), then _forecast_arrays(now) -- the
             solve's horizon build -- called CALLS times (snow_roof_factor on).
  outage  -- energy store {"last_tick": X} loaded by the real
             _async_load_energy_totals (coordinator:_outage_reading via
             _detect_outage), outage recovery on; loaded CALLS times.
  manual  -- manual-plan store {"expires_at": X} loaded by the real
             _async_load_manual_plan (manual_plan:ManualOverride.is_expired);
             loaded CALLS times; also counts whether the bad record is cleared.
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex1/instant_overflow.py [--perturb snow|outage|manual]
  solves_completed[snow] = async_run_optimization() calls returning None (a solve
             that ran to completion) on that coordinator, CALLS calls.
Expected (baseline): solves_completed[snow]=0, escapes[snow]=3 escapes[outage]=3 escapes[manual]=3 manual_record_cleared=0;
  null control (same stores, X = "0001-01-01T00:00:00+00:00", which converts):
  every escapes=0, solves_completed_control[snow]=3.
  --perturb snow   -> escapes[snow]=0, solves_completed[snow]=3 (others unchanged)
  --perturb outage -> escapes[outage]=0
  --perturb manual -> escapes[manual]=0, manual_record_cleared=1
Tolerance: exact (counts).
Perturbations (snow and manual one line, outage two; applied to a temp copy of the package; tree untouched):
  snow:   coordinator.py _stored_isoformat  `return datetime.fromisoformat(raw)`
          -> `return w if (w := datetime.fromisoformat(raw)).tzinfo is None or w.replace(tzinfo=None) >= datetime.min + max(w.utcoffset(), timedelta(0)) else None`
             (refuse an instant with no UTC reading at load)
  outage: coordinator.py _outage_reading (two lines, the parse and its own guard):
          `last = datetime.fromisoformat(str(last_tick_iso))` + `except (TypeError, ValueError):`
          -> `last = datetime.fromisoformat(str(last_tick_iso)); dt_util.as_utc(last) if last.tzinfo else None`
             + `except (TypeError, ValueError, OverflowError):`
  manual: manual_plan.py _instant            `return utc_instant(when).timestamp()`
          -> `return when.timestamp() if when.tzinfo else utc_instant(when).timestamp()`
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit box (counts are contention-immune).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _common  # thread pin first, before numpy

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else ""
EDITS = {
    "": [],
    "snow": [("coordinator.py",
              "    try:\n        return datetime.fromisoformat(raw)\n    except ValueError:\n        return None",
              "    try:\n        return w if (w := datetime.fromisoformat(raw)).tzinfo is None or w.replace(tzinfo=None) >= datetime.min + max(w.utcoffset(), timedelta(0)) else None\n    except ValueError:\n        return None")],
    "outage": [("coordinator.py",
                "        last = datetime.fromisoformat(str(last_tick_iso))\n    except (TypeError, ValueError):",
                "        last = datetime.fromisoformat(str(last_tick_iso)); dt_util.as_utc(last) if last.tzinfo else None\n    except (TypeError, ValueError, OverflowError):")],
    "manual": [("manual_plan.py",
                "    return utc_instant(when).timestamp()",
                "    return when.timestamp() if when.tzinfo else utc_instant(when).timestamp()")],
}[PERTURB]
_common.setup_paths(EDITS)

import asyncio, json, logging
from datetime import timedelta
import numpy as np
from harness import FakeHass, FakeState, FakeEntry
from homeassistant.helpers import storage as hstore
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const
from heatpump_optimizer import coordinator as cmod
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

assert cmod.__file__.startswith(_common.PKG) != bool(PERTURB), cmod.__file__
logging.getLogger("heatpump_optimizer").setLevel(logging.CRITICAL)
CALLS = 3
HOSTILE = "0001-01-01T00:00:00+05:00"
CONTROL = "0001-01-01T00:00:00+00:00"

def coordinator():
    hstore._reset_store_disk()
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_SNOW_ROOF_FACTOR_ENABLED: True, const.CONF_OUTAGE_RECOVERY_ENABLED: True}
    c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(c._update_current_state())
    return c

def seed(store, payload):
    hstore._DISK[store._key] = json.dumps(payload)

def snow(x):
    c = coordinator()
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    c._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                  "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    c._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0,
                            "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
    seed(c._thermal_learning_store, {"last_heavy_snow": x})
    asyncio.run(c._async_load_thermal_learning())
    loaded = c._last_heavy_snow is not None
    n = ok = 0
    for _ in range(CALLS):
        try:
            c._forecast_arrays(dt_util.now())
        except OverflowError:
            n += 1
        ok += asyncio.run(c.async_run_optimization()) is None  # the solve the horizon build feeds
    return n, loaded, ok

def outage(x):
    n = 0
    for _ in range(CALLS):
        c = coordinator()
        seed(c._energy_store, {"total_energy_kwh": 12.5, "last_tick": x})
        try:
            asyncio.run(c._async_load_energy_totals())
        except OverflowError:
            n += 1
    return n, c._energy_totals["total_energy_kwh"] == 12.5

def manual(x):
    n = cleared = 0
    for _ in range(CALLS):
        c = coordinator()
        seed(c._manual_plan_store, {"expires_at": x, "space_slots": None, "dhw_slots": None})
        try:
            asyncio.run(c._async_load_manual_plan())
        except OverflowError:
            n += 1
        cleared += hstore._DISK.get(c._manual_plan_store._key) == "{}"
    return n, cleared

for label, x in (("", HOSTILE), ("_control", CONTROL)):
    n, loaded, ok = snow(x)
    print(f"RESULT escapes{label}[snow]={n} of {CALLS} calls (stamp installed={int(loaded)})")
    print(f"RESULT solves_completed{label}[snow]={ok} of {CALLS} async_run_optimization calls")
    n, kept = outage(x)
    print(f"RESULT escapes{label}[outage]={n} of {CALLS} loads (energy totals still loaded={int(kept)})")
    n, cleared = manual(x)
    print(f"RESULT escapes{label}[manual]={n} of {CALLS} loads")
    print(f"RESULT manual_record_cleared{label}={int(cleared > 0)} ({cleared} of {CALLS})")
print(f"RESULT perturbed={PERTURB or 'none'}")
_common.trailer()
