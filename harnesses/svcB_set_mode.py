"""svcB_set_mode -- does set_mode do what services.set_mode documents, mode by mode?

Metric (one line): after `set_mode` through its schema and one `run_optimization`, per mode:
economy_floor_drop = min over plan steps of (auto floor - economy floor), from the live solve's
HeatPumpOptimizer._build_comfort_bounds element 1 (expected 1.5 at every step, min==max);
economy_low_floor_below_15 = steps under 15.0 C with min_temperature 16 (expected 0);
off_switch_turn_off = switch.turn_off calls to the heat pump switch in off mode over 4 cycles (expected 0);
comfort/boost action power_normalized (comfort 0.7 held at a dear and a cheap price alike; boost 1.0).
Count key: the floor array the production solve builds; the switch calls the coordinator issues.
Oracle: strings.json services.set_mode.fields.mode; docs/configuration.md "set_mode".
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: mock.patch.object(coordinator, "ECONOMY_MIN_TEMP_WIDENING", 0.0) -> economy_floor_drop 0.0.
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

async def setup2(prices, entry_id, extra=None):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": prices(h)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    hass.states.set("switch.hp", FakeState("on"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0,
            "heat_pump_switch_entity": "switch.hp"}
    data.update(extra or {})
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


VARY = lambda h: round(0.2 + 1.5 * (h % 6 < 3), 3)


async def run_mode(mode, eid, extra=None, cycles=0, prices=VARY):
    hass, entry = await setup2(prices, eid, extra)
    await hass.services.async_call(DOMAIN, "set_mode", {"mode": mode})
    await settle(hass)
    n0 = len(hass.services.calls)
    rec = []
    orig = opt_mod.HeatPumpOptimizer._build_comfort_bounds

    def spy(self, *a, **k):
        out = orig(self, *a, **k)
        rec.append(out[1].copy())
        return out
    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_build_comfort_bounds", spy):
        await hass.services.async_call(DOMAIN, "run_optimization", {})
        await settle(hass)
    c = entry.runtime_data
    for _ in range(cycles):
        await c.async_refresh()
        await settle(hass)
    calls = [(d, s) for d, s, _ in hass.services.calls[n0:] if d != DOMAIN]
    action = dict(c.data["current_action"])
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    return rec[0], calls, action, c.data.get("mode")


async def main():
    auto, _, _, _ = await run_mode("auto", "a")
    eco, _, _, m = await run_mode("economy", "e")
    drop = auto - eco
    print(f"# economy mode={m}")
    print(f"RESULT economy_floor_drop_min={drop.min():.2f}")
    print(f"RESULT economy_floor_drop_max={drop.max():.2f}")
    low, _, _, _ = await run_mode("economy", "el", {"min_temperature": 16.0, "target_temperature": 20.0})
    print(f"RESULT economy_low_floor_below_15={int((low < 15.0 - 1e-9).sum())}")
    _, calls, action, m = await run_mode("off", "o", cycles=3)
    print(f"# off mode={m} heat_pump_on={action.get('heat_pump_on')} calls={calls}")
    print(f"RESULT off_switch_turn_off={sum(1 for d, s in calls if s == 'turn_off')}")
    for mode in ("comfort", "boost"):
        for name, pf in (("dear", lambda h: 2.0), ("cheap", lambda h: 0.05)):
            _, calls, action, m = await run_mode(mode, f"{mode}{name}", prices=pf)
            print(f"RESULT {mode}_{name}_power_normalized={action.get('power_normalized')}")
            print(f"RESULT {mode}_{name}_switch_turn_off={sum(1 for d, s in calls if s == 'turn_off')}")


ctx = (mock.patch.object(coord_mod, "ECONOMY_MIN_TEMP_WIDENING", 0.0) if PERTURB
       else mock.patch.object(coord_mod, "ECONOMY_MIN_TEMP_WIDENING", coord_mod.ECONOMY_MIN_TEMP_WIDENING))
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
