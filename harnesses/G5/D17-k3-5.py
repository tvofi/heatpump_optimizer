"""V2 own harness for D17-k3-5.
Promise (docs/configuration.md:1846-1852): 'All 31 model fields are optional and
anything omitted is left alone; entry_id names the entry, and omitting it applies
the call to every loaded entry. ... On an entry with no hot water, dhw_windows and
dhw_tank_volume are validated but not stored, so the call never switches hot
water on.'
Own metric (other presence key than the finder: dhw_windows; other model field:
slab_thermal_mass... kept to house_thermal_mass 33.0 for a one-zone model):
 (1) single tankless entry, call {house_thermal_mass: 33.0, dhw_windows: '06:00-08:00'}
     -> call outcome, running model mass, stored option; doc says stored mass 33.0,
     windows not stored.
 (2) two entries (tank, tankless), entry_id omitted, same call -> doc says the tank
     entry gets mass 33.0 + windows, tankless gets mass 33.0 and no windows.
Run from WT:  PYTHONPATH=tests/hastub python3 OUT/D17-k3-5.py
"""
import os, asyncio, sys, tempfile
from datetime import timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2k35_"))
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer import coordinator as coord_mod
from homeassistant.util import dt as dt_util
coord_mod._run_in_process = lambda fn, args, cancelled=None: fn(*args)

class H(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); self._tasks.append(t); return t

async def settle(hass):
    for _ in range(20): await asyncio.sleep(0)
    p = [t for t in hass._tasks if not t.done()]
    if p: await asyncio.wait(p, timeout=120)

def mkhass():
    hass = H(); hass.bus.async_fire = lambda *a, **k: None
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState("21.0")); hass.states.set("sensor.outdoor", FakeState("0.0"))
    return hass

async def add(hass, eid, tank):
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor"}
    if tank: data["dhw_tank_volume"] = 200.0
    e = FakeEntry(data=data, entry_id=eid)
    await ha_setup_entry(integ, hass, e); await settle(hass)
    return e

def state(e):
    c = e.runtime_data
    return (c._thermal_model.params.room_thermal_mass, e.options.get("house_thermal_mass"),
            e.options.get("dhw_windows"), coord_mod._ctx_of(c)._thermal_params.dhw_enabled)

CALL = {"house_thermal_mass": 33.0, "dhw_windows": "06:00-08:00"}

async def main():
    hass = mkhass(); e = await add(hass, "solo", False)
    try:
        await hass.services.async_call("heatpump_optimizer", "set_thermal_parameters", dict(CALL)); err = None
    except Exception as x:
        err = f"{type(x).__name__}: {str(x)[:120]}"
    m, sm, sw, de = state(e)
    print(f"# solo tankless: err={err} model_mass={m} stored_mass={sm} stored_windows={sw!r} dhw_enabled={de}")
    print(f"RESULT solo_mass_applied={int(m == 33.0)} solo_mass_stored={int(sm == 33.0)} solo_windows_stored={int(sw is not None)} solo_refused={int(err is not None)}")
    await ha_unload_entry(integ, hass, e); await settle(hass)
    hass = mkhass(); t = await add(hass, "tank", True); n = await add(hass, "notank", False)
    try:
        await hass.services.async_call("heatpump_optimizer", "set_thermal_parameters", dict(CALL)); err = None
    except Exception as x:
        err = f"{type(x).__name__}: {str(x)[:120]}"
    print(f"# mixed, entry_id omitted: err={err} tank={state(t)} notank={state(n)}")
    print(f"RESULT mixed_tank_mass_applied={int(state(t)[0] == 33.0)} mixed_tank_windows_stored={int(state(t)[2] == '06:00-08:00')} mixed_notank_mass_applied={int(state(n)[0] == 33.0)} mixed_refused={int(err is not None)}")
    # null: same call without the presence key on the tankless entry
    try:
        await hass.services.async_call("heatpump_optimizer", "set_thermal_parameters", {"house_thermal_mass": 33.0, "entry_id": "notank"}); err = None
    except Exception as x:
        err = type(x).__name__
    print(f"RESULT null_notank_without_presence_key_mass_applied={int(state(n)[0] == 33.0)} err={err}")
    await ha_unload_entry(integ, hass, t); await ha_unload_entry(integ, hass, n); await settle(hass)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
asyncio.run(main())
