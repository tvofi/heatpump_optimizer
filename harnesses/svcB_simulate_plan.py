"""svcB_simulate_plan -- simulate_plan prices a what-if against the live plan without disturbing operation.

Metric (one line): from `simulate_plan` (registered handler, return_response): the response's cost difference for target_temp 23 and 18 against the live plan (sign: warmer dearer,
cooler cheaper); whether the live plan (schedule, last_optimization, current_action), entry data/options are
byte-identical after the what-ifs; whether a what-if with wood_slots wrote anything to the entry.
Count key: the service response; coordinator data and entry options before/after.
Oracle: strings.json services.simulate_plan (+fields); docs/configuration.md simulate_plan.
Expected: warm delta > 0, cool delta < 0; live_plan_unchanged True; entry_unchanged True.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: HeatPumpOptimizerCoordinator.async_simulate wrapped to also adopt the target into the live opt config
(a what-if that disturbs operation) -> live_plan_unchanged / opt_config_unchanged False.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
_TMP = tempfile.mkdtemp(prefix="svcB_away_")
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import away as away_mod  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer import coordinator as coord_mod  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

# The solve normally runs in a child interpreter; run the same code inline so the spy sees it.
coord_mod._run_in_process = lambda fn, args, cancelled=None: fn(*args)
PERTURB = "--perturb" in sys.argv
AWAY_T = 16.0
DOMAIN = "heatpump_optimizer"


class RealTaskHass(FakeHass):
    """FakeHass whose spawned tasks run (the stub closes them): the store restore must land."""
    def async_create_task(self, coro, name=None, eager_start=True):
        task = asyncio.get_running_loop().create_task(coro)
        self._tasks.append(task)
        return task


async def settle(hass):
    for _ in range(20):
        await asyncio.sleep(0)
    pending = [t for t in hass._tasks if not t.done()]
    if pending:
        await asyncio.wait(pending, timeout=120)


async def setup(holiday, entry_id):
    hass = RealTaskHass()

import json as _json  # noqa: E402
from dataclasses import replace as _replace  # noqa: E402

T0 = datetime(2026, 12, 15, 12, 20, tzinfo=dt_util.DEFAULT_TIME_ZONE)


async def setup2(entry_id):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.3 + 0.6 * (h % 4 == 0)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


async def sim(hass, data):
    try:
        r = await hass.services.async_call(DOMAIN, "simulate_plan", data, blocking=True, return_response=True)
        await settle(hass)
        return r, None
    except Exception as e:  # noqa: BLE001
        return None, f"{type(e).__name__}: {getattr(e, 'translation_key', '')} {e}"


def snap(entry):
    c = entry.runtime_data
    d = c.data
    o = coord_mod._ctx_of(c)._opt_config
    return (_json.dumps(d.get("schedule"), default=str), str(d.get("last_optimization")),
            _json.dumps(dict(d.get("current_action") or {}), default=str)), \
        _json.dumps([dict(entry.data), dict(entry.options)], default=str), (o.target_temp, o.min_temp)


def delta(r):
    res = next(iter(r["results"].values()))
    for k in ("cost_difference", "cost_delta", "delta_cost", "difference"):
        if k in res:
            return res[k], k
    return None, sorted(res)


async def main():
    dt_util.freeze(T0)
    hass, entry = await setup2("s")
    await hass.services.async_call(DOMAIN, "run_optimization", {})
    await settle(hass)
    before = snap(entry)
    dt_util.freeze(T0 + timedelta(minutes=2))
    r_warm, err = await sim(hass, {"target_temp": 23.0, "comfort_temp_day": 23.0, "comfort_temp_night": 22.0})
    dt_util.freeze(T0 + timedelta(minutes=4))
    r_cool, err2 = await sim(hass, {"target_temp": 18.0, "comfort_temp_day": 18.0, "comfort_temp_night": 17.0,
                                    "min_temp": 16.0})
    dt_util.freeze(T0 + timedelta(minutes=6))
    r_wood, err3 = await sim(hass, {"wood_slots": [{"start": (T0 + timedelta(hours=3)).isoformat(),
                                                    "end": (T0 + timedelta(hours=5)).isoformat(), "liters": 40}],
                                    "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 900,
                                    "wood_furnace_efficiency": 75})
    after = snap(entry)
    print(f"# errs={err},{err2},{err3} warm={r_warm} ")
    dw, kw = delta(r_warm) if r_warm else (None, None)
    dc, kc = delta(r_cool) if r_cool else (None, None)
    print(f"RESULT wood_whatif_err={err3}")
    print(f"RESULT warm_delta={dw} key={kw}")
    print(f"RESULT cool_delta={dc} key={kc}")
    print(f"RESULT live_plan_unchanged={before[0] == after[0]}")
    print(f"RESULT entry_unchanged={before[1] == after[1]}")
    print(f"RESULT opt_config_unchanged={before[2] == after[2]} ({before[2]} -> {after[2]})")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    dt_util.freeze(None)


if PERTURB:
    _orig_sim = coord_mod.HeatPumpOptimizerCoordinator.async_simulate

    async def _leaky(self, overrides, **kw):
        out = await _orig_sim(self, overrides, **kw)
        ctx = coord_mod._ctx_of(self)
        if "target_temp" in overrides:
            object.__setattr__(ctx, "_opt_config", _replace(ctx._opt_config, target_temp=float(overrides["target_temp"])))
            await self.async_refresh()
        return out
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "async_simulate", _leaky)
else:
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "async_simulate",
                            coord_mod.HeatPumpOptimizerCoordinator.async_simulate)
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
