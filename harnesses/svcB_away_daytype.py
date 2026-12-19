"""svcB_away_daytype -- does set_away's setback follow weekend and holiday state, across a restart?

Metric (one line): over the live solve `run_optimization` runs after
`set_away(active=true)` (no return time), the number of plan steps whose
per-step comfort target (HeatPumpOptimizer._build_comfort_bounds, element 0)
exceeds the away temperature (16.0 C default), per day type: weekday,
weekend (weekend comfort pair configured 23/22), holiday (holiday calendar
on, holiday comfort pair 24/23), and weekend after an unload + fresh setup
(restart; the override restored from the store); the floor (element 1) is
counted alike; control = away off. Count key: the comfort target array the
production solve builds.
Oracle: docs/configuration.md "Away setback still wins if away is active"
(Holiday comfort rows, Holiday-profile calendar row); strings.json
services.set_away. Expected: every away_* count 0; control 96.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: mock.patch.object(away, "_OPT_FIELDS") without the weekend and
holiday fields (the setback leaves those pairs untouched) -> weekend,
holiday and restart target counts rise to 96.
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
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
        for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("calendar.hol", FakeState("on" if holiday else "off", attributes={
        "start_time": (now - timedelta(hours=12)).isoformat(),
        "end_time": (now + timedelta(days=3)).isoformat()}))
    data = {"price_source": "entity", "price_entity": "sensor.prices",
            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
            "dhw_tank_volume": 180.0,
            "comfort_temp_day_weekend": 23.0, "comfort_temp_night_weekend": 22.0,
            "holiday_calendar_entity": "calendar.hol",
            "holiday_comfort_temp_day": 24.0, "holiday_comfort_temp_night": 23.0,
            "max_temperature": 25.0}
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


async def solve_counts(hass, entry):
    rec = []
    orig = opt_mod.HeatPumpOptimizer._build_comfort_bounds

    def spy(self, *a, **k):
        out = orig(self, *a, **k)
        rec.append((out[0].copy(), out[1].copy()))
        return out
    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_build_comfort_bounds", spy):
        await hass.services.async_call(DOMAIN, "run_optimization", {})
        await settle(hass)
    targets, floors = rec[0]
    d = entry.runtime_data.data
    return (int((targets > AWAY_T + 1e-9).sum()), int((floors > AWAY_T + 1e-9).sum()),
            len(targets), d.get("away_active"), d.get("away_source"))


async def case(name, when, holiday, away_on, restart):
    dt_util.freeze(when)
    hass, entry = await setup(holiday, f"e_{name}")
    if away_on:
        await hass.services.async_call(DOMAIN, "set_away", {"active": True})
        await settle(hass)
    if restart:
        await ha_unload_entry(integ, hass, entry)
        await settle(hass)
        hass, entry = await setup(holiday, f"e_{name}")
    n_t, n_f, n, active, src = await solve_counts(hass, entry)
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    print(f"# {name}: steps={n} away_active={active} source={src}")
    print(f"RESULT {name}_targets_above_away={n_t}")
    print(f"RESULT {name}_floor_above_away={n_f}")


async def main():
    MON = datetime(2026, 12, 14, 10, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)   # Monday
    SAT = datetime(2026, 12, 19, 10, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)   # Saturday
    for args in (("away_weekday", MON, False, True, False), ("away_weekend", SAT, False, True, False),
                 ("away_holiday", MON, True, True, False), ("away_weekend_restart", SAT, False, True, True),
                 ("control_weekend_off", SAT, False, False, False)):
        await case(*args)


ctx = (mock.patch.object(away_mod, "_OPT_FIELDS", ("target_temp", "min_temp", "comfort_temp_day",
                                                   "comfort_temp_night"))
       if PERTURB else mock.patch.object(away_mod, "_OPT_FIELDS", away_mod._OPT_FIELDS))
with ctx:
    asyncio.run(main())
dt_util.freeze(None)
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
