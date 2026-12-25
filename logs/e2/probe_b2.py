import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *

async def energy(label, stamp):
    at = T0
    dt_util.freeze(at)
    c = coordinator({"outage_recovery_enabled": True})
    put(c._energy_store, {"total_energy_kwh": 10.0, "last_tick": stamp.isoformat()})
    for boot in (1, 2):
        if boot == 2:
            at = T0 + timedelta(minutes=10); dt_util.freeze(at)
            c = coordinator({"outage_recovery_enabled": True})
        c._outage_recovery_until = None
        await c._async_load_energy_totals()
        show(f"{label} boot{boot} bounded", c._energy_store.bounded)
        show(f"{label} boot{boot} disk last_tick - T0", str(datetime.fromisoformat(disk(c._energy_store)["last_tick"]) - T0))
        show(f"{label} boot{boot} outage recovery opened", c._outage_recovery_until is not None)

async def slab(label, stamp):
    dt_util.freeze(T0)
    hass = FakeHass()
    c = coordinator(hass=hass)
    key = c.slab_keep.store()
    put(key, {"slab_c": 30.0, "at": stamp.isoformat()})
    for boot, mins in ((1, 0), (2, 10)):
        dt_util.freeze(T0 + timedelta(minutes=mins))
        c = coordinator(hass=hass)
        state = c._ctx._current_state
        v = await c.slab_keep.async_first_seed(dt_util.now(), state, c._ctx._thermal_params)
        show(f"{label} boot{boot} slab seed (room {state.room_temperature})", round(v, 3))
        show(f"{label} boot{boot} disk at - T0", str(datetime.fromisoformat(disk(key)["at"]) - T0))

run(energy("AHEAD energy", T0 + timedelta(days=2)))
run(energy("ORDINARY energy", T0 - timedelta(minutes=5)))
run(slab("AHEAD slab", T0 + timedelta(days=2)))
run(slab("ORDINARY slab", T0 - timedelta(minutes=30)))
