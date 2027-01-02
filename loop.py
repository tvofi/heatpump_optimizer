"""Closed loop through a whole entry: the outlet sensor behind the mixing valve reads some kelvin off.

The plant is the model's own one-step physics with the parameters of the first cycle, never learnt, and the valve's true curve.
Run from a tree's root: PYTHONPATH=tests:tests/hastub python3 loop.py zones=1 mode=manual off=-2 true=0 tank=30 hours=48
"""
import asyncio, copy, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as R
from dataclasses import replace
from datetime import timedelta
from homeassistant.util import dt as dt_util
from heatpump_optimizer import zone_physics, valve_store
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
import rules
A = dict(zones="1", mode="manual", off="0", true="0", tank="30", hours="48", key="valve_outlet_temp_entity", every="30", seed="", room="20.5", trace="0", t_out="-3", noise="0", swing="3", start="0", cfg="{}", swap="0", learn="0", lag="0")
A.update(x.split("=", 1) for x in sys.argv[1:])
ZONES, OFF, TRUE, HOURS, EVERY = int(A["zones"]), float(A["off"]), float(A["true"]), float(A["hours"]), int(A["every"])
TARGET, DEG, TRACE = 21.0, "\u00b0C", int(A["trace"])
PRICE = lambda t: 2.9 if 17 <= t.hour < 20 or t.hour in (7, 8) else 0.5 if t.hour < 5 else 1.2
OUT = lambda t: float(A["t_out"]) - float(A["swing"]) * math.cos(2 * math.pi * (t.hour + t.minute / 60 - 3) / 24)
RULE = os.environ.get("RULE", "main")


class Loop(R.Rig):
    def _feed(self, c):
        super()._feed(c)
        async def weather():
            h = dt_util.now().replace(minute=0, second=0, microsecond=0)
            c._weather_forecast = [{"datetime": (h + timedelta(hours=k)).isoformat(), "temperature": OUT(h + timedelta(hours=k)), "wind_speed": 2.0,
                                    "precipitation": 0.0, "humidity": 80.0} for k in range(48)]
        c._fetch_weather_forecast = weather


def main_cfg():
    cfg = {"dhw_enabled": False, "dhw_tank_volume": 0.0, "mixing_valve_mode": A["mode"], "mixing_valve_target": TARGET, "buffer_tank_volume": 500.0,
           "buffer_max_temperature": 60.0, "buffer_tank_temp_entity": "sensor.buffer", A["key"]: "sensor.outlet"}
    if A["mode"] in ("smart_read",):
        cfg["mixing_valve_target_entity"] = "sensor.valve_target"
    cfg.update(json.loads(A["cfg"]))
    if ZONES > 1:
        cfg.update(two_zone_enabled=True, lower_floor_temp_entity="sensor.lower")
    return cfg


async def run():
    import numpy as np
    rng = np.random.default_rng(7)
    R.fresh()
    r = Loop(main_cfg(), drop=("dhw_temp_entity", "dhw_setpoint_entity", "heat_pump_return_temp_entity", "heat_pump_supply_temp_entity"), price=PRICE, t0=R.T0 + timedelta(hours=float(A["start"])))
    st = ThermalState(room_temperature=float(A["room"]), slab_temperature=float(A["room"]) + 3, upper_floor_temperature=float(A["room"]), lower_floor_temperature=float(A["room"]),
                      outdoor_temperature=OUT(r.now), buffer_tank_temperature=float(A["tank"]))
    plant = None
    real = valve_store.shifted_flow_set

    def put(outlet):
        r.vals["sensor.indoor"] = (f"{(st.upper_floor_temperature if ZONES > 1 else st.room_temperature):.2f}", DEG)
        r.vals["sensor.lower"] = (f"{st.lower_floor_temperature:.2f}", DEG)
        r.vals["sensor.buffer"] = (f"{st.buffer_tank_temperature:.2f}", DEG)
        r.vals["sensor.outdoor"] = (f"{OUT(r.now):.2f}", DEG)
        r.vals["sensor.outlet"] = (f"{outlet:.2f}", DEG)
        r.vals["sensor.valve_target"] = (str(TARGET), DEG)

    def true_outlet():
        curve = plant.flow_target_for_indoor(TARGET, OUT(r.now)) + TRUE if plant else 99.0
        return min(st.buffer_tank_temperature, curve), curve
    put(st.buffer_tank_temperature + OFF)
    await r.start()
    c = r.c
    plant = ThermalModel(replace(c._thermal_model.params, valve_curve_shift_k=0.0))
    if TRACE:
        q = plant.params; print("  plant", dict(loss=q.house_heat_loss_base, scale=q.house_heat_loss_scale, kw=q.max_electrical_power, cop=q.cop_nominal, mass=q.room_thermal_mass, slab=q.slab_thermal_mass), "curve at 0, -5, -10, -15", [round(plant.flow_target_for_indoor(TARGET, x), 1) for x in (0, -5, -10, -15)], flush=True)
    if A["seed"]:
        c._learned.valve_shift.shift_k, c._learned.valve_shift.updated_at_h = float(A["seed"]), dt_util.now().timestamp() / 3600.0
    first = dict(vars(c._thermal_model.params))

    def learnt(when):
        """What the learners hold: every number of the live model that is no longer the first cycle's."""
        now_p = vars(r.c._thermal_model.params)
        print(f"  learnt {when}", {k: round(float(v), 4) for k, v in now_p.items() if isinstance(v, (int, float)) and not isinstance(v, bool)
                                   and isinstance(first[k], (int, float)) and abs(v - first[k]) > 1e-4 and k not in ("valve_curve_shift_k", "ambient_humidity")}, flush=True)
    past_outlet = None
    cost = kwh = below = under = 0.0; low = 99.0; tanks, shifts = [], []
    t_cpu = time.time()
    for k in range(int(HOURS * 60 / EVERY)):
        if float(A["swap"]) and k == int(float(A["swap"]) * 60 / EVERY):  # the update: the same store, a new process, the new rule
            learnt("before the update")
            rules.V.ValveCurveShift.observe = rules.moved
            await r.restart(); c = r.c
        if int(A["learn"]) and k and not k % int(int(A["learn"]) * 60 / EVERY):
            learnt(f"{k * EVERY / 60:.0f} h")
        plan = c._optimization_result
        powers = [float(x) for x in (plan.power_schedule[:EVERY // 15] if plan is not None else [0.0] * (EVERY // 15))]
        for j, kw in enumerate(powers):
            for s in range(3):
                w = r.now + timedelta(minutes=15 * j + 5 * s)
                if TRUE:
                    zone_physics.shifted_flow_set = lambda flow, p, rooms, target=None: np.minimum(p.buffer_max_temp, flow + TRUE)
                    plant.params = replace(plant.params, valve_curve_shift_k=TRUE)
                try:
                    st = plant.simulate_step(st, kw, OUT(w), 2.0, 0.0, 0.0, 5 / 60, humidity=80.0, hour_of_day=w.hour + w.minute / 60)
                finally:
                    zone_physics.shifted_flow_set = real
                rooms = [st.upper_floor_temperature, st.lower_floor_temperature] if ZONES > 1 else [st.room_temperature]
                low = min(low, min(rooms)); below += sum(max(0.0, TARGET - 1.0 - x) for x in rooms) / len(rooms) * 5 / 60
                under += sum(max(0.0, TARGET - x) for x in rooms) / len(rooms) * 5 / 60
                cost += PRICE(w) * kw * 5 / 60; kwh += kw * 5 / 60
        now = r.now; r.now = now + timedelta(minutes=EVERY); outlet, curve = true_outlet(); r.now = now
        if float(A["lag"]):  # a probe on the pipe: the share of the last half hour's reading it still holds
            outlet = past_outlet = outlet if past_outlet is None else outlet + float(A["lag"]) * (past_outlet - outlet)
        outlet += OFF + (float(A["noise"]) * rng.standard_normal() if float(A["noise"]) else 0.0)
        put(outlet); r.vals["sensor.outdoor"] = (f"{OUT(now + timedelta(minutes=EVERY)):.2f}", DEG)
        if hasattr(rules, "OUTDOOR"):
            rules.OUTDOOR[0] = round(OUT(now + timedelta(minutes=EVERY)), 2)
        if int(A["learn"]):
            r.vals["sensor.power"] = (f"{sum(powers) / len(powers):.3f}", "kW")
        await r.cycle(EVERY)
        shift = float(c._thermal_model.params.valve_curve_shift_k); tanks.append(st.buffer_tank_temperature); shifts.append(shift)
        if TRACE and not k % TRACE:
            print(f"  {r.now:%d %H:%M} tank {st.buffer_tank_temperature:5.1f} outlet {outlet:5.1f} curve {c._thermal_model.flow_target_for_indoor(TARGET, OUT(r.now)):5.1f} true {curve:5.1f} shift {shift:+6.2f} rooms {' '.join(f'{x:.2f}' for x in rooms)} kW {powers}", flush=True)
    if int(A["learn"]):
        learnt("end")
    n = len(shifts)
    print("CASE", " ".join(f"{k}={v}" for k, v in A.items() if k in ("zones", "mode", "off", "true", "tank", "seed", "noise", "key", "cfg", "t_out", "swap", "lag") and v), f"rule={RULE} | cost {cost:.1f} kWh {kwh:.1f} coldest {low - TARGET:+.2f} K under20 {below:.2f} Kh under21 {under:.1f} Kh tank mean {sum(tanks) / n:.1f} end {tanks[-1]:.1f} shift min {min(shifts):+.1f} max {max(shifts):+.1f} moved {sum(1 for x in shifts if x):d}/{n} rooms end {' '.join(f'{x:.2f}' for x in rooms)} errors {len(r.errors)} wall {time.time() - t_cpu:.0f}s", flush=True)
    for e in r.errors[:2]:
        print("  error", e[:300])

asyncio.run(run())
