import asyncio, sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest import mock
sys.path.insert(0, "tests")
from harness import FakeEntry, FakeHass, FakeState
from plants import _LC_DATA
from heatpump_optimizer import coordinator as C, solve_gate
from heatpump_optimizer.away import AwayState
T0 = datetime(2026, 1, 14, 12, 0, tzinfo=C.dt_util.DEFAULT_TIME_ZONE)

def house(state=None, more={}, room=21.0, out=-5.0, rh="70"):
    C.dt_util.freeze(T0)
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState(str(room)))
    hass.states.set("sensor.outdoor", FakeState(str(out)))
    hass.states.set("sensor.rh", FakeState(rh, last_updated=T0))
    c = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**_LC_DATA, "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", "indoor_humidity_entity": "sensor.rh", "mold_guard_enabled": True, **more}))
    c._prices = [{"starts_at": (T0 + timedelta(hours=h)).isoformat(), "total": 0.5 + 0.3 * (h % 5)} for h in range(-1, 48)]
    c._ctx.publish(c, replace(c._ctx._current_state, room_temperature=room, outdoor_temperature=out))
    if state is not None:
        c._away_state = state
    return c

def live(c):
    rec = c._solve_record(C.plan_step_start(T0), c._forecast_arrays(T0))
    return rec, C.optimize_in_process(c._pipeline.reads.optimizer(rec), rec.inputs)
