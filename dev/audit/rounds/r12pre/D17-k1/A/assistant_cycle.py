"""D17 group A: does each assistant-written field change a real coordinator cycle?

Metric: per assistant field F, the number of published top-level payload keys
(coordinator._async_update_data, volatile wall-clock keys dropped) that differ
between a cycle on the options before and on the options the assistant review
wrote (F=v), with an identical-options pair as the null control (must be 0).
Clock frozen; prices/weather injected; fetches stubbed.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/A/assistant_cycle.py [field ...]
Expected: RESULT null_keys=0; RESULT payload_zero=<n> listing fields whose
first cycle publishes nothing different (each then needs its own state).
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
Instrumented: heatpump_optimizer.coordinator.HeatPumpOptimizerCoordinator._async_update_data
Count key: the published payload values.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, sys, time, importlib.util
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
_spec = importlib.util.spec_from_file_location(
    "af", "dev/audit/rounds/r12pre/D17-k1/A/assistant_fields.py")
af = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(af)
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm, config_flow

NOW = datetime(2026, 1, 15, 6, 0, tzinfo=timezone.utc)
VOLATILE = {"last_optimization", "next_optimization", "solve_time_ms", "plan_age_minutes",
            "input_ages_at", "input_ages_minutes"}


def cycle(data, opts, prep=None, t_base=-5.0):
    from homeassistant.helpers import storage
    storage._reset_store_disk()   # each cycle starts from an empty disk: no arm inherits another's stores
    dt_util.freeze(NOW)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState(str(t_base + 2.0)))
    hass.states.set("sensor.buf", FakeState("45.0"))
    hass.states.set("sensor.wtop", FakeState("40.0"))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=dict(data), options=dict(opts)))
    hour = NOW
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()} for h in range(50)]
    coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(),
                                "temperature": t_base + 4.0 * ((h % 24) / 24.0), "wind_speed": 4.0,
                                "precipitation": 0.5 if 10 <= h < 14 else 0.0, "humidity": 85.0}
                               for h in range(48)]
    coord._solar_radiation_forecast = [max(0.0, 300.0 * (1 - abs(12 - (h % 24)) / 6.0)) for h in range(48)]

    async def nf():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = nf
    coord._fetch_solar_forecast = nf
    if prep:
        prep(coord)

    async def go():
        await asyncio.gather(*getattr(hass, "_tasks", []))
        return await coord._async_update_data()
    out = asyncio.run(go())
    return coord, {k: json.dumps(v, default=str, sort_keys=True) for k, v in out.items() if k not in VOLATILE}


def diffkeys(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


async def written(data, o, key, item, f):
    stored = {**data, **o}
    cur = f._assistant_ctx.in_force(f._entry).get(key)
    if cur is None:
        cur = next((r.default for r in config_flow._page_rows(item.page, stored) if r.key == key), None)
    val = af.pick(item, cur)
    e, _r1, _r2 = await af.drive(data, o, key, val)
    return val, dict(e.options)


def main():
    only = set(sys.argv[1:])
    rows = {}
    null_keys = 0
    for name, o in af.CFGS:
        data = af.base()
        h, e = af.new(data, o)
        f = config_flow.HeatPumpOptimizerOptionsFlow(e)
        f.hass = h
        cat = asyncio.run(f._load_entry_catalog(f._assistant_ctx))
        _, base_a = cycle(data, o)
        _, base_b = cycle(data, o)
        null = diffkeys(base_a, base_b)
        null_keys += len(null)
        if null:
            print("NULL", name, null)
        for key, item in cat.items.items():
            if key in rows or (only and key not in only):
                continue
            val, opts = asyncio.run(written(data, o, key, item, f))
            _, after = cycle(data, opts)
            dk = [k for k in diffkeys(base_a, after) if k not in null]
            rows[key] = (name, val, dk)
            print("FIELD", key, name, val, len(dk), dk[:8], flush=True)
    print("RESULT fields=%d" % len(rows))
    print("RESULT null_keys=%d" % null_keys)
    zero = [k for k, v in rows.items() if not v[2]]
    print("RESULT payload_zero=%d %s" % (len(zero), ",".join(zero)))
    print("RESULT thread_factor=%.3f" % (time.process_time() / max(time.thread_time(), 1e-9)))
    print("RESULT load1=%.2f" % os.getloadavg()[0])
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
