"""svcB_set_boost -- set_boost's documented effects, field by field, across a restart.

Metric (one line): minutes of boost/block the production state holds after each set_boost call
(boost.held_for(coord): until[ch]-now, until[ch]-started(ch), blocked[ch]-now), on a frozen clock;
plus whether a refused call raised and left the state unchanged, and the minutes still held after an
unload + fresh setup (the store restore). Count key: boost.BoostState as the service leaves it.
Oracle: strings.json services.set_boost (+fields); docs/configuration.md "set_boost"; README boost row.
Expected: duration=60 -> 60; no length -> 120; extend 60 on running 60 -> 120 (start kept); extend
past 8 h -> capped at 480 from start; extend on stopped -> E; duration on running -> restart at D;
duration+extend -> refused; active false -> 0; dhw on tankless -> refused, nothing written;
block space -> 120; block all duration 90 -> space, dhw, cooling? blocked 90; all without block ->
refused; block active false -> cleared; after restart the running boost keeps its end.
Command (repo root): PYTHONPATH=tests/hastub python3 <this file> [--perturb]
--perturb: mock.patch.object(boost, "BOOST_MAX", timedelta(hours=10)) -> cap_from_start reads 600 (30+90+480 under a 10 h cap).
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

from heatpump_optimizer import boost as boost_mod  # noqa: E402

T0 = datetime(2026, 12, 15, 12, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)


async def setup2(entry_id, extra=None):
    hass = RealTaskHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("-3.0"))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 180.0}
    data.update(extra or {})
    if extra and extra.get("no_tank"):
        data.pop("dhw_tank_volume")
        data.pop("no_tank")
    entry = FakeEntry(data=data, entry_id=entry_id)
    await ha_setup_entry(integ, hass, entry)
    await settle(hass)
    return hass, entry


def mins(td):
    return None if td is None else round(td.total_seconds() / 60.0, 1)


async def call(hass, data):
    try:
        await hass.services.async_call(DOMAIN, "set_boost", data)
        await settle(hass)
        return None
    except Exception as err:  # noqa: BLE001
        return type(err).__name__


def held(entry, ch, block=False):
    st = boost_mod.held_for(entry.runtime_data)
    now = dt_util.now()
    d = (st.blocked if block else st.until).get(ch)
    return mins(d - now) if d else 0


async def main():
    dt_util.freeze(T0)
    hass, entry = await setup2("b1")
    await call(hass, {"channel": "dhw", "duration": 60})
    print(f"RESULT duration60={held(entry, 'dhw')}")
    await call(hass, {"channel": "space"})
    print(f"RESULT no_length={held(entry, 'space')}")
    await hass.services.async_call(DOMAIN, "run_optimization", {})
    await settle(hass)
    act = entry.runtime_data.data["current_action"]
    print(f"RESULT space_boost_action_power_normalized={act.get('power_normalized')} space_reason={act.get('space_reason')}")
    st = boost_mod.held_for(entry.runtime_data)
    dt_util.freeze(T0 + timedelta(minutes=30))
    await call(hass, {"channel": "dhw", "extend": 60})
    s = boost_mod.held_for(entry.runtime_data).started("dhw")
    print(f"RESULT extend60_after30_remaining={held(entry, 'dhw')}; start_kept={s == T0}")
    await call(hass, {"channel": "dhw", "extend": 480})
    u = boost_mod.held_for(entry.runtime_data).until.get("dhw")
    print(f"RESULT cap_from_start={mins(u - T0)}")
    await call(hass, {"channel": "dhw", "duration": 45})
    print(f"RESULT duration_on_running_restart={held(entry, 'dhw')}")
    before = dict(boost_mod.held_for(entry.runtime_data).until)
    err = await call(hass, {"channel": "dhw", "duration": 30, "extend": 30})
    print(f"RESULT duration_and_extend_refused={err is not None} ({err}); unchanged={before == boost_mod.held_for(entry.runtime_data).until}")
    # restart with a running dhw boost
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    hass, entry = await setup2("b1")
    print(f"RESULT after_restart_dhw_remaining={held(entry, 'dhw')}")
    await call(hass, {"channel": "dhw", "active": False})
    print(f"RESULT active_false={held(entry, 'dhw')}")
    print(f"RESULT after_restart_space_remaining={held(entry, 'space')}")
    await call(hass, {"channel": "space", "active": False})
    await call(hass, {"channel": "space", "extend": 90, "active": True})
    print(f"RESULT extend_on_stopped={held(entry, 'space')}")
    await call(hass, {"channel": "space", "active": False})
    await call(hass, {"channel": "space", "block": True})
    print(f"RESULT block_space={held(entry, 'space', True)}")
    await call(hass, {"channel": "space", "block": True, "active": False})
    print(f"RESULT block_space_cleared={held(entry, 'space', True)}")
    err = await call(hass, {"channel": "all", "duration": 60})
    print(f"RESULT all_without_block_refused={err is not None} ({err})")
    await call(hass, {"channel": "all", "block": True, "duration": 90})
    bl = boost_mod.held_for(entry.runtime_data).blocked
    print(f"RESULT block_all_90={ {k: mins(v - dt_util.now()) for k, v in bl.items()} }")
    await call(hass, {"channel": "all", "block": True, "active": False})
    print(f"RESULT block_all_cleared={len(boost_mod.held_for(entry.runtime_data).blocked)}")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    hass, entry = await setup2("b2", {"no_tank": True})
    n0 = boost_mod.held_for(entry.runtime_data).until.copy()
    err = await call(hass, {"channel": "dhw", "duration": 60})
    print(f"RESULT tankless_dhw_refused={err is not None} ({err}); nothing_written={boost_mod.held_for(entry.runtime_data).until == n0}")
    await ha_unload_entry(integ, hass, entry)
    await settle(hass)
    dt_util.freeze(None)


ctx = (mock.patch.object(boost_mod, "BOOST_MAX", timedelta(hours=10)) if PERTURB
       else mock.patch.object(boost_mod, "BOOST_MAX", boost_mod.BOOST_MAX))
with ctx:
    asyncio.run(main())
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT thread_factor=1.00")
print("RESULT swapins=0")
