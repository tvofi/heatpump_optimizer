"""D1 k3 ex4: the what-if's wood override admits non-finite numbers into its answer.

Metric: nonfinite_answers = number of probe overrides (of 4 hostile arms) for
which ``HeatPumpOptimizerCoordinator.async_simulate`` returns a payload with
no ``error`` key whose ``simulated_cost``/``cost_delta``/``wood_sek`` is not a
finite number, plus arms whose call raises out of ``async_simulate``
(``raised`` is counted separately). Each override first passes the service's
own ``SERVICE_SCHEMA_SIMULATE_PLAN`` (it admits every arm).
Count key: the numbers in the payload ``async_simulate`` returns.
Instrumented symbols: heatpump_optimizer.wood_fuel:_wood_slots_error,
_wood_override_fuel, wood_slots_to_kw (via simulate_wood_slots), driven
through coordinator.HeatPumpOptimizerCoordinator.async_simulate.
Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12pre/D1/k3/ex4/wood_nonfinite.py [--perturb]
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox):
  nonfinite_answers=2 (price nan, price inf), raised=1 (slot start 0001-01-01T00:00+05:00),
  liters "nan" arm: answer finite but 8 NaN kW steps were handed to the solver (wood_nan_steps=8)
  null arm (finite override): nonfinite 0, error-free.
  --perturb (simulate_wood_slots refuses any non-finite liters/price and any
  OverflowError as invalid_wood_slots): nonfinite_answers=0 raised=0 wood_nan_steps=0
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys
import math
import time
import asyncio
import logging
import tempfile
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
TMP = tempfile.mkdtemp(prefix="ex4_wood_")
logging.basicConfig(level=logging.CRITICAL)

from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry, ha_unload_entry  # noqa: E402
from homeassistant.helpers import storage as st  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402
import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import const, wood_fuel, coordinator as coord_mod  # noqa: E402
from heatpump_optimizer.services import SERVICE_SCHEMA_SIMULATE_PLAN  # noqa: E402

PERTURB = "--perturb" in sys.argv
T0 = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
NAN_STEPS = [0]
_orig = wood_fuel.simulate_wood_slots


def _counting(overrides, config, n, dt, anchor):
    if PERTURB:
        for s in overrides.get("wood_slots") or []:
            try:
                if not math.isfinite(float(s.get("liters"))):
                    return wood_fuel.INVALID_WOOD_SLOTS, None, 0.0
            except (TypeError, ValueError):
                pass
        p = overrides.get(const.CONF_WOOD_PRICE_SEK_M3)
        if p is not None and not math.isfinite(float(p)):
            return wood_fuel.INVALID_WOOD_SLOTS, None, 0.0
        try:
            out = _orig(overrides, config, n, dt, anchor)
        except OverflowError:
            return wood_fuel.INVALID_WOOD_SLOTS, None, 0.0
    else:
        out = _orig(overrides, config, n, dt, anchor)
    if out[1] is not None:
        NAN_STEPS[0] += sum(1 for x in out[1] if x != x)
    return out


coord_mod.simulate_wood_slots = _counting


class RunHass(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        return asyncio.get_running_loop().create_task(coro)


S = (T0 + timedelta(hours=1)).isoformat()
E = (T0 + timedelta(hours=3)).isoformat()
FUEL = {"wood_type": "birch", "wood_packing": "packed", "wood_furnace_efficiency": 75.0}
ARMS = {
    "null": {**FUEL, "wood_price_sek_m3": 800.0, "wood_slots": [{"start": S, "end": E, "liters": 50}]},
    "price_nan": {**FUEL, "wood_price_sek_m3": "nan", "wood_slots": [{"start": S, "end": E, "liters": 50}]},
    "price_inf": {**FUEL, "wood_price_sek_m3": "inf", "wood_slots": [{"start": S, "end": E, "liters": 50}]},
    "liters_nan": {**FUEL, "wood_price_sek_m3": 800.0, "wood_slots": [{"start": S, "end": E, "liters": "nan"}]},
    "start_floor": {**FUEL, "wood_price_sek_m3": 800.0,
                    "wood_slots": [{"start": "0001-01-01T00:00:00+05:00", "end": E, "liters": 50}]},
}


def finite(v):
    return isinstance(v, (int, float)) and math.isfinite(v)


async def main():
    st._reset_store_disk()
    dtu.freeze(T0)
    hass = RunHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-2.0"))
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (T0 + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 4)} for h in range(48)]}))
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
                            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}, entry_id="ex4w")
    assert await ha_setup_entry(integ, hass, entry)
    coord = entry.runtime_data
    if coord._optimization_result is None:
        await coord.async_run_optimization()
    print(f"# plan present: {coord._optimization_result is not None}")
    res = {}
    for name, ov in ARMS.items():
        ov = SERVICE_SCHEMA_SIMULATE_PLAN(ov)  # the service's own validation admits it
        before = NAN_STEPS[0]
        try:
            ans = await coord.async_simulate(dict(ov), limited=False)
            bad = "error" not in ans and not all(
                finite(ans.get(k)) for k in ("simulated_cost", "cost_delta", "wood_sek"))
            res[name] = ("nonfinite" if bad else ("error:" + str(ans.get("error"))[:40] if "error" in ans else "finite"),
                         NAN_STEPS[0] - before,
                         {k: ans.get(k) for k in ("simulated_cost", "cost_delta", "wood_sek")})
        except Exception as exc:
            res[name] = ("raised:" + type(exc).__name__, NAN_STEPS[0] - before, str(exc)[:60])
    await ha_unload_entry(integ, hass, entry)
    return res


t, tt = time.process_time(), time.thread_time()
try:
    res = asyncio.run(main())
finally:
    dtu.freeze(None)
for k, v in res.items():
    print(f"# perturb={PERTURB} arm={k}: {v}")
hostile = [k for k in res if k != "null"]
print(f"RESULT nonfinite_answers={sum(res[k][0] == 'nonfinite' for k in hostile)} arms")
print(f"RESULT raised={sum(res[k][0].startswith('raised') for k in hostile)} arms")
print(f"RESULT wood_nan_steps={sum(res[k][1] for k in hostile)} steps")
print(f"RESULT null_arm_nonfinite={int(res['null'][0] != 'finite')} arms")
pc, tc = time.process_time() - t, time.thread_time() - tt
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
sw = 0
try:
    for line in open("/proc/vmstat"):
        if line.startswith("pswpin"):
            sw = int(line.split()[1])
except OSError:
    pass
print(f"RESULT swapins={sw}")
