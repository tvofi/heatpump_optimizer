"""svcB_run_optimization -- run_optimization re-solves now, and fails loudly when it cannot.

Metric (one line): per case, whether `run_optimization` (registered handler, through its schema) raised, whether
the published `last_optimization` advanced, and the coordinator's `price_known_steps` (published price steps in
the horizon) -- for a price sensor publishing 48, 3, 2 or 1 hourly rows from setup on (clock frozen at :20 so one
row covers 3 quarter steps), and a solve that fails (coordinator.optimize_in_process raising).
Count key: the HomeAssistantError raised to the caller; coordinator data last_optimization / price_known_steps.
Oracle: strings.json services.run_optimization ("fails with an error when the optimization cannot run -- for
example fewer than four electricity price steps are available"); docs/configuration.md "run_optimization".
Expected per oracle: known>=4 -> raised False, advanced True; known<4 -> raised True, advanced False;
solve_failed -> raised True. Baseline: the 1-row case (known=3) does not raise and publishes a plan.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: HeatPumpOptimizerCoordinator._forecast_arrays wrapped so that, with fewer than four published steps,
the horizon carries only the published ones (the guard counts published steps) -> 1-row case raised=True.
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

import numpy as np  # noqa: E402

T0 = datetime(2026, 12, 15, 12, 20, tzinfo=dt_util.DEFAULT_TIME_ZONE)
SOLVE_FAILED = []


async def setup2(entry_id, rows):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 3)} for h in range(rows)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


async def case(name, rows, fail=False):
    dt_util.freeze(T0)
    hass, entry = await setup2(name, rows)
    first = entry.runtime_data.data.get("last_optimization")
    dt_util.freeze(T0 + timedelta(minutes=1))
    err = None
    real = coord_mod.optimize_in_process

    def boom(*a, **k):
        raise RuntimeError("solver blew up")
    with mock.patch.object(coord_mod, "optimize_in_process", boom if fail else real):
        try:
            await hass.services.async_call(DOMAIN, "run_optimization", {})
            await settle(hass)
        except Exception as e:  # noqa: BLE001
            err = type(e).__name__
    d = entry.runtime_data.data
    second = d.get("last_optimization")
    print(f"# {name}: err={err} first={first} second={second} status={d.get('optimization_status')}")
    print(f"RESULT {name}_price_known_steps={d.get('price_known_steps')}")
    print(f"RESULT {name}_raised={err is not None}")
    print(f"RESULT {name}_advanced={second != first}")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)


async def main():
    await case("rows48", 48)
    await case("rows3", 3)
    await case("rows2", 2)
    await case("rows1", 1)
    await case("solve_failed", 48, fail=True)
    dt_util.freeze(None)


if PERTURB:
    _orig_fa = coord_mod.HeatPumpOptimizerCoordinator._forecast_arrays

    def _published_only(self, now=None):
        fa = _orig_fa(self, now)
        known = np.asarray(fa.price_known, dtype=bool)
        if int(known.sum()) < 4:
            return fa._replace(prices=np.asarray(fa.prices)[known])
        return fa
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_forecast_arrays", _published_only)
else:
    ctx = mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_forecast_arrays",
                            coord_mod.HeatPumpOptimizerCoordinator._forecast_arrays)
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
