"""One house with a layered combi store, lived for two days under a tree's own plans.

live.py TREE HOUSE.json OUT.jsonl ARM START_H [SEED]     ARMS below; SEED 0 as given, others move the prices by one part in a million.
The house, the store, the pump and the taps are plant.py's and this file's; the tree gives only the plans, made again every hour from what the
two probes, the rooms and the slab read. A plan's quarter is carried out as the pump does it: hot water first, then heating, at the planned power;
a charge starts only with the top probe 4 K under the setpoint and ends just over it. The mixing circuit holds the rooms at its own target.
"""
import dataclasses
import json
import os
import sys
import time
from datetime import datetime, timedelta

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
HERE = os.path.dirname(os.path.abspath(__file__))
tree, house, out, arm, start_h, *seed = sys.argv[1:]
house, out, seed, start_h = os.path.abspath(house), os.path.abspath(out), int(seed[0]) if seed else 0, int(start_h)
os.chdir(tree)
sys.path[:0] = [HERE, "tests", "tests/hastub", "custom_components"]
import numpy as np  # noqa: E402
from plant import KWH_PER_L_K, Store  # noqa: E402
import settings  # noqa: E402
from profiles import prices as price_day, solve_inputs, weather  # noqa: E402
from heatpump_optimizer import optimizer as O, thermal_model as TM  # noqa: E402

H = json.load(open(house))
C, P = H["config"], H["plant"]
HOURS, EVERY = int(os.environ.get("HOURS", "48")), 60
KIND = os.environ.get("KIND") is not None  # a hot-water step the pump refuses heats the rooms' water instead
WAIT_K = float(os.environ.get("WAIT_K", "4"))  # how far the top must fall before the pump makes hot water again
TARGET, SETPOINT = C["target_temperature"], C["dhw_setpoint"]
COMBI = {"dhw_combi_tank_enabled": True, "dhw_combi_tank_type": "custom", "mixing_valve_mode": "manual", "mixing_valve_target": P["valve_target"],
         "buffer_tank_volume": P["litres"] - C["combi_potable_volume_l"], "buffer_max_temperature": 55.0, "flow_curve_cop_enabled": False}
ARMS = {  # what the user has filled in, and what the plan reads as (hot water, buffer)
    "split": ({}, lambda s: (s.probe, s.low)),
    "top": (COMBI, lambda s: (s.probe, s.probe)),
    "mean": (COMBI, lambda s: ((s.probe + s.low) / 2,) * 2),
    "preheat": (COMBI, lambda s: (s.probe, s.low)),
    "none": (COMBI, lambda s: (s.probe, s.low)),
    # the design: two tanks from one store. "preheat": the coil shared by the zones' volumes; "none": the whole coil in the upper zone
}


def series(name, of):
    """Four days of quarters: the house's own hourly list, or a day of the repository's profiles over and over."""
    if name in H:
        return np.resize(np.repeat(np.asarray(H[name], dtype=float), 4), 384)
    return np.resize(np.asarray(of(), dtype=float)[:96], 384)


T0 = datetime(2026, 1, 15)
price = series("price", lambda: price_day(H["price_day"], T0))
cold = series("outdoor", lambda: weather(H["climate"], T0)[0])
asked = price * (1 + 1e-6 * (np.random.default_rng(seed).uniform(-1, 1, len(price)) if seed else 0.0))
more, read = ARMS[arm]
config = {**C, **more}
if arm in ("preheat", "none"):  # as the design's migration stores the two tanks
    config = TM.store_as_two_tanks(config)
given, params = settings.received(config, T0)
ZONES = arm in ("preheat", "none")
if params.dhw_effectiveness == 1.0 if ZONES else (arm != "split") != bool(params.combi_tank_active):
    raise SystemExit("the arm is not the store it says")
if arm == "none":
    params = dataclasses.replace(params, dhw_effectiveness=C["combi_dhw_effectiveness"], dhw_preheat_effectiveness=0.0)
carried = None
cfg = dataclasses.replace(given, horizon_hours=24, time_step_minutes=15)
settings.refuse_other(config, cfg, params, T0, named=("horizon_hours", "time_step_minutes", "dhw_effectiveness", "dhw_preheat_effectiveness") if arm == "none" else ("horizon_hours", "time_step_minutes"))

store = Store(**{k: P[k] for k in ("litres", "height", "hot_return", "loss_w_k", "mix_w_k", "coil_kw_k", "probe", "kind", "stir", "coil_eps", "coil_low") if k in P})
store.t = np.where(store.z < P["hot_return"], P["low0"], P["top0"]).astype(float)
for _ in range(60):  # an hour untouched: a mixed store has one temperature before the first plan reads its probes
    store.step(0.0, 0.0, 0.0)
was, showed = np.array(store.t), read(store)[0]
store.step(0.0, 0.0, 0.0)
STILL = float(np.max(np.abs(store.t - was)))  # K a node moves in one more untouched minute
if STILL > 0.2 or abs(read(store)[0] - showed) > 0.05:  # a layered tank's boundary evens out slowly for hours; its sensor stands still
    sys.exit(f"REFUSED, the tank is not settled: a node still moves {STILL:.2f} K a minute, the sensor {abs(read(store)[0] - showed):.2f} K")
START = float(store.t[0]), float(store.t[-1]), float(read(store)[0])  # the lowest node, the highest, the sensor
slab, room = P["low0"] - 1.0, TARGET


def heat_held():
    return store.heat() + P["slab_mass"] * slab + P["room_mass"] * room


def cop(supply, outside, kw):
    return max((P["eta"] - P["eta_kw"] * kw) * (supply + 276.15) / (supply - outside + 14.0), 1.0)


q0, heat0, z = start_h * 4, heat_held(), np.zeros(96)
r = {k: 0.0 for k in ("kwh_hot", "kwh_heat", "heat_kwh", "bill", "short_kwh", "under", "over", "lowtop", "starts", "cut_kwh", "cpu", "need_kwh", "cool_l")}
coldest = 40.0
rooms, tops, gaps, charging, ran, trace = [], [], [], False, False, []
for m in range(HOURS * 60):
    q = q0 + m // 15
    if not m % EVERY:
        hot, low = read(store)

        def ahead(x):
            return x[(q + np.arange(96)) % 384]

        state = TM.ThermalState(room_temperature=room, slab_temperature=slab, outdoor_temperature=float(ahead(cold)[0]), dhw_temperature=hot, buffer_tank_temperature=low,
                                upper_floor_temperature=room, lower_floor_temperature=room, dhw_hours_since_legionella=20.0)
        if ZONES:
            params = dataclasses.replace(params, dhw_inlet_current=params.dhw_feed_temp(C["dhw_inlet_temp"], low))
        t = time.process_time()
        plan = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg).optimize(inputs=solve_inputs(
            initial_state=state, prices=ahead(asked), outdoor_temps=ahead(cold), wind_speeds=z, precipitation=z, solar_radiation=z, start_time=T0 + timedelta(minutes=15 * q)))
        r["cpu"] += time.process_time() - t
        if ZONES:  # the pump holds the set-point the integration writes
            SETPOINT = TM.dhw_step_target_c(params, False)
        space = np.asarray(plan.power_schedule, dtype=float)
        water = np.asarray(plan.dhw_power_schedule, dtype=float) if len(plan.dhw_power_schedule or ()) else np.zeros(96)
        carried = float(plan.buffer_temp_trajectory[4]) if len(plan.buffer_temp_trajectory or ()) else None
        if not m % 360:
            trace.append([m // 60, round(float(water.sum() / 4), 1), round(float(space.sum() / 4), 1)])
        if m == 0:
            SEEN = float(plan.dhw_temp_trajectory[0]) if len(plan.dhw_temp_trajectory or ()) else hot
            print(f"START tank {START[0]:.2f}..{START[1]:.2f}, moving {STILL:.3f} K a minute; sensor {START[2]:.2f}, the plan's first reading {SEEN:.2f}")
            if abs(SEEN - START[2]) > 0.05:
                sys.exit("REFUSED, the plan does not start from what the plant's sensor shows")
    k = (m % EVERY) // 15
    kw = min(float(space[k] + water[k]), params.max_electrical_power)
    hot_minutes = round(15 * water[k] / (space[k] + water[k])) if kw > 0.05 else 0
    hot_now = m % 15 < hot_minutes
    outside, cents = float(cold[q % 384]), float(price[q % 384])
    if not hot_minutes:
        charging = False
    elif hot_now and not charging:
        charging = store.probe <= SETPOINT - WAIT_K
    if store.probe >= SETPOINT + 0.6:
        charging = False
    on_hot = hot_now and charging
    on_heat = kw > 0.05 and (not hot_now or (KIND and not on_hot))
    if hot_now and not on_hot and not KIND:
        r["cut_kwh"] += kw / 60
    used = kw if on_hot or on_heat else 0.0
    supply = store.hot_back + 6.5 if on_hot else store.low + 5.0
    heat = used * cop(supply, outside, used) if used else 0.0
    floor = P["floor_kw_k"] * max(min(store.low, P.get("supply_max", 35.0)) - slab, 0.0) * min(max(P["valve_target"] + 0.5 - room, 0.0), 1.0)
    out_slab = P["slab_kw_k"] * (slab - room)
    slab += (floor - out_slab) / 60 / P["slab_mass"]
    room += (out_slab + P["gains"] - P["loss_kw_k"] * (room - outside)) / 60 / P["room_mass"]
    store.step(heat if on_hot else 0.0, heat if on_heat else 0.0, floor)
    for at, litres, minutes in P["taps"]:  # litres at 40 degrees, every day
        if 0 <= (start_h * 60 + m) % 1440 - at * 60 < minutes:
            want, inlet = litres / minutes, C["dhw_inlet_temp"]
            through = want * min((40.0 - inlet) / max(store.t[-1] - 2.0 - inlet, 1.0), 1.0)
            got = store.tap(through, inlet)
            mixed = min(40.0, inlet + (got - inlet) * through / want)
            if m < 720:  # the first half day still carries the store it was given
                continue
            r["short_kwh"] += want * KWH_PER_L_K * (40.0 - mixed)
            r["need_kwh"] += want * KWH_PER_L_K * (40.0 - inlet)
            r["cool_l"] += want * (mixed < 39.0)
            coldest = min(coldest, mixed)
    r["kwh_hot" if on_hot else "kwh_heat"] += used / 60
    r["heat_kwh"] += heat / 60
    r["bill"] += used / 60 * cents
    r["starts"] += used > 0 and not ran
    ran = used > 0
    r["under"] += max(C["min_temperature"] - room, 0) / 60
    r["over"] += max(room - C["max_temperature"], 0) / 60
    r["lowtop"] += max(C["dhw_min_temperature"] - store.probe, 0) / 60
    rooms.append(room)
    tops.append(store.probe)
    gaps.append(store.probe - store.low)
left = heat_held() - heat0
r["even"] = r["bill"] - left / 3.2 * float(price[:288].mean())  # the bill, with the heat left over or missing at the end priced at a middling COP
row = {"house": H["name"], "arm": arm + ("+kind" if KIND else ""), "start": start_h, "seed": seed, "start_tank": [round(v, 2) for v in START], "start_seen": round(SEEN, 2), "tree": os.environ.get("SIDE", "v112"), **{k: round(float(v), 3) for k, v in r.items()}, "left_kwh": round(float(left), 2),
       "room": round(float(np.mean(rooms)), 2), "gap": round(float(np.median(gaps)), 1), "tap_min": round(coldest, 1), "low_share": round(store.from_low / max(store.from_all, 1e-9), 3), "written": round(float(SETPOINT), 1), "room_min": round(min(rooms), 2), "room_max": round(max(rooms), 2), "top": [round(v, 1) for v in tops[::120]], "plans": trace}
with open(out, "a") as f:
    print(json.dumps(row), file=f)
print(json.dumps(row))
