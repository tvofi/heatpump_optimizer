"""Null control: commands, plans and stored data of a healthy home over 20 cycles; run in two trees, compare the lines."""
import asyncio, hashlib, json, logging, sys
import numpy as np
from datetime import datetime, timedelta, timezone
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt
from homeassistant.helpers import storage
from heatpump_optimizer import notifier
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
SAVED = {}
for cls in {storage.Store}:
    real = cls.async_save
    async def save(self, data, _r=real):
        d = data() if callable(data) else data
        SAVED[getattr(self, "key", getattr(self, "_key", "?"))] = json.dumps(d, sort_keys=True, default=str)
        return await _r(self, d)
    cls.async_save = save
HOUSES = {"switch and tank": {"heat_pump_switch_entity": "switch.hp", "dhw_enabled": True, "dhw_temp_entity": "sensor.w", "dhw_tank_volume": 200.0, "dhw_setpoint": 52.0, "dhw_setpoint_entity": "number.dhw"},
          "two floors, switch": {"heat_pump_switch_entity": "switch.hp", "space_setpoint_entity": "number.space", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07}}
async def main(name):
    cfg = {"price_source": "entity", "price_entity": "sensor.p", "indoor_temp_entity": "sensor.i", "outdoor_temp_entity": "sensor.o", "min_temperature": 19.0, "target_temperature": 21.0, "max_temperature": 23.0, "optimization_interval": 60, "currency": "SEK", **HOUSES[name]}
    T = datetime(2027, 1, 11, tzinfo=timezone.utc); h = FakeHass(); e = FakeEntry(data=cfg, entry_id="wk"); dt.freeze(T)
    jobs = []; e.async_create_background_task = lambda hass, coro, name=None, eager_start=True: jobs.append(coro)
    c = K(h, e); e.runtime_data = c; await notifier.async_setup_notifier(h, e, c); plans = hashlib.sha256(); rng = np.random.default_rng(3)
    for i in range(20):
        now = T + timedelta(hours=i, seconds=5); dt.freeze(now); day = T
        def put(e_, v, **a): h.states.set(e_, FakeState(str(v), attributes={"unit_of_measurement": "°C", **a}, last_updated=now))
        put("sensor.i", round(20.5 + rng.normal(0, .2), 1)); put("sensor.o", -5.0); put("sensor.w", round(49 - i * .3, 1)); put("number.dhw", 50, min=30, max=60, step=1); put("number.space", 35, min=20, max=50, step=1)
        h.states.set("switch.hp", FakeState("on", last_updated=now))
        row = lambda k: {"start": (day + timedelta(hours=k)).isoformat(), "end": (day + timedelta(hours=k + 1)).isoformat(), "value": round(1 + .8 * np.sin(k / 6 * np.pi), 3)}
        h.states.set("sensor.p", FakeState("1", attributes={"unit_of_measurement": "SEK/kWh", "raw_today": [row(k) for k in range(24)], "raw_tomorrow": [row(k) for k in range(24, 48)]}, last_updated=now))
        await c.async_refresh(); await asyncio.sleep(0); r = c._optimization_result
        for k in ("power_schedule", "dhw_power_schedule", "heat_pump_on_schedule", "room_temp_trajectory"): plans.update(repr(getattr(r, k)).encode())
    calls = [x for x in h.services.calls]
    print(name, "| cycles ok", c.last_update_success, "| plans", plans.hexdigest()[:16], "| commands", len(calls), hashlib.sha256(repr(calls).encode()).hexdigest()[:16])
    for k, v in sorted(SAVED.items()): print("  store", k, len(v), hashlib.sha256(v.encode()).hexdigest()[:16])
asyncio.run(main(list(HOUSES)[int(sys.argv[1])]))
