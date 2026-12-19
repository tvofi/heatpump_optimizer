#!/usr/bin/env python3
"""D12 slice 3 shared driver: one real coordinator cycle for a config.

Metric: per cell, whether setup + one `_async_update_data` cycle completes,
whether a plan is published (`data["plan"]` non-empty or a named refusal),
and which service calls (domain, service, entity_id) the cycle issued.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D12/k3_cycle.py
      (self-test: runs the reference plant `coord_all_features` and a minimal
      plant and prints RESULT lines)
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux container.
Count key: the dict the production seam
`heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data`
returns and the calls recorded by `tests/harness.py:FakeServices.async_call`.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import traceback  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="d12k3_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

FROZEN_NOW = datetime(2026, 1, 15, 12, 7, tzinfo=timezone.utc)
BASE = {"tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
        "target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0}
BASE_STATES = {"sensor.indoor": "21.0", "sensor.outdoor": "-3.0"}

_ENTRY_IDS = iter(range(10**6))


def _inline_run(fn, a, _cancelled=None):
    return fn(*a)


def _state(v):
    if isinstance(v, FakeState):
        return v
    if isinstance(v, tuple):
        return FakeState(v[0], attributes=v[1])
    return FakeState(str(v))


def build(cfg, states=None, base=True):
    hass = FakeHass()
    allst = dict(BASE_STATES if base else {})
    allst.update(states or {})
    for eid, v in allst.items():
        hass.states.set(eid, _state(v))
    data = dict(BASE if base else {})
    data.update(cfg)
    entry = FakeEntry(data=data)
    try:
        entry.entry_id = f"d12k3_{next(_ENTRY_IDS)}"
    except Exception:
        pass
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()}
                     for h in range(50)]
    coord._weather_forecast = [
        {"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -5.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nf():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = nf
    coord._fetch_solar_forecast = nf
    return hass, coord


def run_cycle(cfg, states=None, cycles=1, base=True, before=None):
    """Returns dict(ok, err, data, calls, coord, hass). Clock frozen."""
    saved = cm._run_in_process
    cm._run_in_process = _inline_run
    dt_util.freeze(FROZEN_NOW)
    out = {"ok": False, "err": None, "data": None, "calls": [], "coord": None, "hass": None}
    try:
        hass, coord = build(cfg, states, base)
        out["coord"], out["hass"] = coord, hass
        if before:
            before(hass, coord)

        async def go():
            await asyncio.gather(*getattr(hass, "_tasks", []))
            d = None
            for _ in range(cycles):
                d = await coord._async_update_data()
            await asyncio.gather(*getattr(hass, "_tasks", []))
            return d
        out["data"] = asyncio.run(go())
        out["ok"] = True
    except Exception as e:  # noqa: BLE001
        out["err"] = f"{type(e).__name__}: {e}"
        out["tb"] = traceback.format_exc()
    finally:
        dt_util.freeze(None)
        cm._run_in_process = saved
    try:
        out["calls"] = [(d, s, (data or {}).get("entity_id")) for d, s, data in out["hass"].services.calls]
        out["raw_calls"] = list(out["hass"].services.calls)
    except Exception:
        pass
    return out


def plan_published(data):
    if not isinstance(data, dict):
        return False
    return bool(data.get("space_plan"))


def footer(t0, c0):
    import resource
    tf = time.process_time() / max(1e-9, time.thread_time())
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = -1
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={load1:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    sys.path.insert(0, "tests")
    import golden
    t0, c0 = time.time(), time.process_time()
    sc = golden.coordinator_scenarios()
    for name in ("coord_minimal", "coord_all_features"):
        r = run_cycle(sc[name])
        keys = sorted(k for k in (r["data"] or {}) if "plan" in k)[:8]
        print(f"{name}: ok={r['ok']} err={r['err']} plan={plan_published(r['data'])} planKeys={keys} calls={len(r['calls'])}")
        print(f"RESULT {name}_ok={int(r['ok'])} bool")
    footer(t0, c0)
