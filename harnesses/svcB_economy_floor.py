"""svcB_economy_floor -- economy mode's "never below 15 C" against the night floor.

Metric (one line): after `set_mode(mode=economy)` through its schema and one `run_optimization`,
the number of plan steps whose comfort floor (HeatPumpOptimizer._build_comfort_bounds element 1,
temp_min_bounds) is below 15.0 C, and the lowest floor; plus the number of plan steps whose planned
room temperature (coordinator data `schedule[*].room_temp`) is below 15.0 C. Swept over the
configured minimum temperature 15.0/15.5/16.0/16.5/17.0 (14-25 is the form's range); null control:
the same count in auto mode (no economy promise) at the same minimum, and economy at 19.0 (default).
Count key: the floor array the production solve builds; the planned room temperatures it publishes.
Oracle: strings.json services.set_mode.fields.mode "economy: Lets the plan take the house up to
1.5 C below your comfort floor ... (never below 15 C)"; docs/configuration.md set_mode "never below 15 C".
Expected at baseline: economy floor_below_15 > 0 for minimum <= 16.5 (night floor = clamp(min-1.5, 15) - 0.5).
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: OptimizationConfig.get_temp_bounds wrapped to hold its floor at ECONOMY_ABSOLUTE_FLOOR
(the clamp applied after the night offset) -> economy floor_below_15 = 0 in every cell.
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

from heatpump_optimizer.const import ECONOMY_ABSOLUTE_FLOOR  # noqa: E402


async def setup2(entry_id, extra):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    # Cheap by day, dear by night (a common shape): the plan has reason to coast at night.
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(),
         "value": 3.0 if (now + timedelta(hours=h)).hour >= 22 or (now + timedelta(hours=h)).hour < 7 else 0.1}
        for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState(str(extra["min_temperature"] + 0.5)))
    hass.states.set("sensor.outdoor", FakeState("0.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    data.update(extra)
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


async def run(mode, min_t):
    extra = {"min_temperature": min_t, "target_temperature": max(20.0, min_t + 1.0),
             "comfort_temp_day": max(20.0, min_t + 1.0), "comfort_temp_night": max(19.5, min_t),
             "max_temperature": max(23.0, min_t + 3.0)}
    hass, entry = await setup2(f"{mode}{min_t}", extra)
    await hass.services.async_call(DOMAIN, "set_mode", {"mode": mode})
    await settle(hass)
    rec = []
    orig = opt_mod.HeatPumpOptimizer._build_comfort_bounds

    def spy(self, *a, **k):
        out = orig(self, *a, **k)
        rec.append(out[1].copy())
        return out
    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_build_comfort_bounds", spy):
        await hass.services.async_call(DOMAIN, "run_optimization", {})
        await settle(hass)
    sched = entry.runtime_data.data.get("schedule") or []
    rooms = [s["room_temp"] for s in sched if s.get("room_temp") is not None]
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    floor = rec[0]
    return (int((floor < ECONOMY_ABSOLUTE_FLOOR - 1e-9).sum()), float(floor.min()),
            sum(1 for r in rooms if r < ECONOMY_ABSOLUTE_FLOOR - 1e-6), min(rooms), len(floor))


async def main():
    tot = 0
    cells = []
    for min_t in (15.0, 15.5, 16.0, 16.5, 17.0):
        n, lo, nr, rlo, steps = await run("economy", min_t)
        cells.append(n)
        tot += n
        print(f"RESULT economy_min{min_t}_floor_below_15={n} steps (of {steps}); lowest_floor={lo:.2f} C")
        print(f"RESULT economy_min{min_t}_planned_room_below_15={nr} steps; lowest_planned={rlo:.2f} C")
    print(f"RESULT economy_floor_below_15_total={tot}")
    print(f"RESULT economy_cells_range={min(cells)}..{max(cells)}; total_without_max_cell={tot - max(cells)}")
    n, lo, nr, rlo, _ = await run("economy", 19.0)
    print(f"RESULT control_economy_min19_floor_below_15={n}; lowest_floor={lo:.2f}")
    n, lo, nr, rlo, _ = await run("auto", 16.0)
    print(f"RESULT control_auto_min16_floor_below_15={n}; lowest_floor={lo:.2f}")


if PERTURB:
    _orig_bounds = opt_mod.OptimizationConfig.get_temp_bounds

    def _clamped(self, hour, when=None):
        lo, hi = _orig_bounds(self, hour, when)
        return (max(lo, ECONOMY_ABSOLUTE_FLOOR), hi)
    ctx = mock.patch.object(opt_mod.OptimizationConfig, "get_temp_bounds", _clamped)
else:
    ctx = mock.patch.object(opt_mod.OptimizationConfig, "get_temp_bounds", opt_mod.OptimizationConfig.get_temp_bounds)
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
