"""Reviewer's probe: one house walked a day by its own cycle, a plant fed by the pump's plan, a restart at noon. argv: repo house asks(0|1)
Prints a hash of every command, every solved plan, every store, then cost, coldest room, starts."""
import asyncio, dataclasses, hashlib, json, logging, os, sys
from datetime import timedelta
from unittest import mock
repo, which, asks = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[v] = "1"
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
import numpy as np
from harness import FakeState
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, manual_plan, solve_gate
from heatpump_optimizer.plan_step import plan_step_index
from heatpump_optimizer.thermal_model import WeatherSeries
SWITCH = {"heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.mode", "pump_duty_mode": "control", "heat_curve_displace_entity": "number.offset", "frost_hold": False}
W = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw", "dhw_schedule_enabled": True, "dhw_windows": "06:00-09:00,17:00-21:00"}
ZG = [{"group_id": f"g{z}", "label": f"L{z}", "rooms": [f"climate.r{z}"], "thermal_mass_kwh_per_k": 2.0} for z in range(3)]
HOUSES = {
    "slab-no-dhw": {"dhw_enabled": False, "slab_thermal_mass": 12.0, "upper_floor_emitter": "floor"},
    "groups": {"zone_groups": ZG, "room_temperature_entities": [f"climate.r{z}" for z in range(3)], "room_lift_enabled": True, **W},
    "combi-buffer": {"buffer_tank_volume": 500.0, "combi_store": True, "dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", **W},
    "fuse-capacity-mold": {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh", "capacity_curve_enabled": True, "fuse_guard_enabled": True,
                           "main_fuse_amperes": 16, "main_fuse_phases": 3, "house_power_entity": "sensor.house", **W},
    "two-zone-shunt-quiet": {"two_zone_mode": "on", "mixing_valve_mode": "smart_read", "quiet_silent_windows": "22:00-06:00", "silent_mode_power_fraction": 0.5,
                             "quiet_off_windows": "12:00-13:00", **W},
    "cooling": {**W},
}
STEP = 60
seen = {"commands": [], "plans": []}


async def inline(_h, o, i):
    return cm.optimize_in_process(o, i)


async def off(_h, fn, *a):
    return fn(*a)


def fresh(at):
    dt_util.freeze(at)
    hass, _e, c = make(f"day_{which}", {**SWITCH, **HOUSES[which], "optimization_interval": STEP})
    for e, s in (("switch.hp", FakeState("on")), ("number.offset", FakeState("0")), ("sensor.rh", FakeState("60", unit="%"))):
        hass.states.set(e, s)
    hass.states.set("select.mode", FakeState("cool" if which == "cooling" else "heat", attributes={"options": ["heat", "cool", "dhw", "heat_dhw", "off"]}))
    return hass, c


async def day():
    hass, c = fresh(NOW)
    room, tank, state, model, cost, cold, starts, on = 21.0, 50.0, None, None, 0.0, 99.0, 0, False
    for n in range(int(os.environ.get("CYCLES", 24))):
        at = NOW + timedelta(minutes=STEP * n + 2)
        if n == int(os.environ.get("RESTART", 12)):
            hass, c = fresh(at)
            if hasattr(c, "async_load_accuracy"):
                await c.async_load_accuracy()
            for name in ("_async_load_accuracy", "_async_load_energy_totals", "_async_load_manual_plan"):
                if hasattr(c, name):
                    await getattr(c, name)()
        dt_util.freeze(at)
        if n == 5:
            s = {"start": (at + timedelta(hours=1)).isoformat(), "end": (at + timedelta(hours=3)).isoformat()}
            c._manual_override = manual_plan.build_override(dhw_slots=None, space_slots=[s], expires_at=at + timedelta(hours=5), now=at)
        for e, v, u in (("sensor.indoor", room, "°C"), ("sensor.outdoor", -3 - 4 * np.cos(n / 12 * np.pi), "°C"), ("sensor.dhw", tank, "°C"), ("sensor.house", 1.5 + 3 * (n % 7 == 3), "kW")):
            hass.states.set(e, FakeState(f"{v:.2f}", unit=u))
        for z in range(3):
            hass.states.set(f"climate.r{z}", FakeState("heat", attributes={"current_temperature": round(room - 0.3 * z, 2), "temperature": 21.0}))
        k = len(hass.services.calls)
        data = await c._async_update_data()
        c.data = data
        seen["commands"] += [(n, *map(repr, x)) for x in hass.services.calls[k:]]
        plan = c._optimization_result
        if plan is not None:
            seen["plans"].append((n, [float(x) for x in plan.power_schedule], [float(x) for x in plan.dhw_power_schedule or []], plan.predicted_cost))
        if asks and n % 3 == 1:
            for a in ({}, {"min_temp": 18.0}, {"power_cap_kw": 3.0}):
                await c.async_simulate(a, limited=False, steady=n % 6 == 1)
            await c.async_simulate({"target_temp": 22.0})
        model = model or __import__("copy").deepcopy(c._thermal_model)
        state = dataclasses.replace(state or c._current_state, dhw_temperature=tank)
        for q in range(4):
            t = at + timedelta(minutes=15 * q)
            i = None if plan is None else plan_step_index(plan, t)
            s, d = (0.0, 0.0) if i is None else (plan.power_schedule[i], (plan.dhw_power_schedule or [0.0] * (i + 1))[i])
            one = np.ones(1)
            r = [float(x[-1]) for x in model.simulate_trajectory_with_dhw(state, one * s, one * d, WeatherSeries(
                outdoor_temps=one * -5.0, wind_speeds=one * 3.0, precipitation=one * 0.0, solar_radiation=one * 0.0), step_hours=one * t.hour, dt_hours=0.25)[:6]]
            state = dataclasses.replace(state, room_temperature=r[0], slab_temperature=r[1], upper_floor_temperature=r[2], lower_floor_temperature=r[3], buffer_tank_temperature=r[5])
            room, tank = r[0], r[4]
            cost += (s + d) * 0.25 * (plan.prices[i] if i is not None else 0.0)
            cold = min(cold, room); starts += s + d > 0.1 and not on; on = s + d > 0.1
    return cost, cold, starts

from heatpump_optimizer import heat_curve
clock = __import__("types").SimpleNamespace(monotonic=lambda: dt_util.utcnow().timestamp())  # the offset's repeat write, on the walk's own time
from heatpump_optimizer import optimizer
if os.environ.get("STILL"):  # a solve takes no measured time, so the pace set from it is the same on a loaded machine
    clock.time = lambda: dt_util.utcnow().timestamp()
    clock.perf_counter, clock.sleep = clock.monotonic, __import__("time").sleep
    optimizer._time_mod = solve_gate.time = clock
with mock.patch.object(heat_curve, "time", clock), mock.patch.object(cm, "_await_optimize", inline), mock.patch.object(cm, "_await_off_loop", off):
    cost, cold, starts = asyncio.run(day())
h = lambda o: hashlib.sha256(json.dumps(o, sort_keys=True, default=str).encode()).hexdigest()[:12]
disk = {k: json.loads(v) for k, v in storage._DISK.items()}
json.dump({"seen": seen, "disk": disk}, open(sys.argv[4], "w"), sort_keys=True, default=str)
print(f"{which} asks={int(asks)} commands {len(seen['commands'])} {h(seen['commands'])} plans {len(seen['plans'])} {h(seen['plans'])} stores {len(disk)} {h(disk)} cost {cost:.3f} coldest {cold:.2f} starts {starts}")
