"""life.py TREE HOUSE DAY PRICE SEED: one house lived under a tree's own plans in a plant that takes nothing from the tree.

Grown from proto/r4/live.py at dad7d929e6. WARM hours are lived first and not counted, then HOURS are counted. One JSON line.
"""
import dataclasses, json, math, os, sys, time
from datetime import datetime, timedelta
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); tree, house, day, shape, seed = sys.argv[1:6]; seed = int(seed)
side = os.path.basename(tree.rstrip("/"))
try: os.mkdir(os.path.expanduser(f"~/run/lock/{os.environ.get("RESTARTS","")}{side}_{house}_{day}_{seed}"))  # two queues share the list
except FileExistsError: sys.exit("TAKEN by the other queue")
os.chdir(tree); sys.path[:0] = [HERE, "tests", "tests/hastub", "custom_components"]
import numpy as np
import settings, shapes
from houses import ANSWER, DAYS, HOUSES, NO_TAPS, PRICES, TAPS
from plant import InnerTank, KWH_PER_L_K, Store, TwoTanks
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as TM
if house in NO_TAPS: TAPS = []  # brc4 engine: a house without hot water
C, P = HOUSES[house]; WARM, HOURS, EVERY = int(os.environ.get("WARM", 24)), int(os.environ.get("HOURS", 24)), int(os.environ.get('EVERY', 30))
RESTARTS = {float(x) for x in os.environ.get('RESTARTS', '').split(',') if x}
T0 = datetime(2026, 1, 15); mean, swing = DAYS[day]; COMBI = bool(C.get("dhw_combi_tank_enabled"))
price = np.asarray(shapes.prices(PRICES[shape], T0), float)[:96]; h = np.arange(96) / 4
outdoor = mean - swing * np.cos((h - 3.) / 24 * 2 * np.pi)
asked = price * (1 + 1e-6 * (np.random.default_rng(seed).uniform(-1, 1, 96) if seed else 0.))
C = TM.store_as_two_tanks(C) if hasattr(TM, "store_as_two_tanks") else C
if hasattr(TM, "store_as_two_tanks") and house in ANSWER: C = {**C, **ANSWER[house]}  # the owner has answered the store question (brc3)
# the real entry migration, where the tree has one
given, params = settings.received(C, T0); cfg = dataclasses.replace(given, horizon_hours=24, time_step_minutes=15); read = settings.refuse_other(C, cfg, params, T0, show=False)
if bool(getattr(params, "combi_tank_active", None) if hasattr(params, "combi_tank_active") else params.one_store) != COMBI: sys.exit("REFUSED, the store is not read as stated")
if os.environ.get("DUMP"): print(json.dumps({k: str(v) for k, v in read.items()})); sys.exit()
GAINS = float(params.internal_gains); Z = P["zones"]; TWO = len(Z) == 2; TARGET, MINT, MAXT = 21., C["min_temperature"], C["max_temperature"]
s = dict(P["store"]); kind_ = s.pop("kind", ""); store = {"two": TwoTanks, "inner": InnerTank}.get(kind_, Store)(**s)
if COMBI: store.t = np.where(store.z < s["hot_return"], 34., 48.).astype(float)
air = [TARGET] * len(Z); slab = [25. if z["slab"] else 0. for z in Z]
def held(): return store.heat() + sum(z["air"] * a + z["slab"] * b for z, a, b in zip(Z, air, slab))
def cop(supply, out, kw): return max((.65 - .03 * kw) * (supply + 276.15) / max(supply - out + 14., 10.), 1.)
KEYS = ("kwh", "bill", "tap_kh", "tap_kwh", "need", "starts", "cut", "diverted", "under_kh", "over_kh", "cpu", "over_store_kh")
def fresh(): return dict.fromkeys(KEYS, 0.), [], []
plan, planned_at, SEED = None, 0, os.environ.get('SEED', 'probe')  # 'plan': tank_memory.tank_levels at 820242c65b with one probe; 'low': two probes; 'probe': the one-node versions
r, tops, lows = fresh(); rooms = []; charging = ran = False; status = {}; zero = np.zeros(96); writes = set()
for m in range(-WARM * 60, HOURS * 60):
    if m == 0: r, tops, lows = fresh(); rooms, heat0, status, writes = [], held(), {}, set()
    q = (m // 15) % 96
    if not m % (EVERY if m >= 0 else 60):
        a = lambda x: x[(q + np.arange(96)) % 96]
        since = 0 if plan is None else m - planned_at
        level = store.probe; low = (store.probe if SEED == 'probe' else store.low if SEED == 'low' or plan is None else float(plan.buffer_temp_trajectory[since // 15])) if COMBI else store.low  # a combi store seeds both levels from its one probe, in all three versions
        if COMBI and m >= 0 and m / 60 in RESTARTS: low = store.probe if os.environ.get('RESTART_LOW') == 'top' else 20.  # brc4: a restart with a uniform store or tank in tank, the lower part assumed (tank_memory.stand_in at 42fc1106bf)
        state = TM.ThermalState(room_temperature=air[0], slab_temperature=slab[-1] or 25., outdoor_temperature=float(outdoor[q]), dhw_temperature=level, buffer_tank_temperature=low,
                                upper_floor_temperature=air[0], lower_floor_temperature=air[-1], dhw_hours_since_legionella=20.)
        planned_at = m
        t = time.process_time()
        plan = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg).optimize(inputs=solve_inputs(initial_state=state, prices=a(asked), outdoor_temps=a(outdoor), wind_speeds=zero,
            precipitation=zero, solar_radiation=zero, start_time=T0 + timedelta(minutes=m + WARM * 60)))
        r["cpu"] += time.process_time() - t; status[str(plan.status)[:30]] = status.get(str(plan.status)[:30], 0) + 1
        setp = TM.dhw_step_target_c(params, False); writes.add(round(float(setp), 1))
        space = np.asarray(plan.power_schedule, float); water = np.asarray(plan.dhw_power_schedule, float) if len(plan.dhw_power_schedule or ()) else zero
        vt = plan.valve_target_schedule
    k = (m % (EVERY if m >= 0 else 60)) // 15; kw = min(float(space[k] + water[k]), C["heat_pump_max_power"]); out = float(outdoor[q])
    hotmin = round(15 * water[k] / (space[k] + water[k])) if kw > .05 else 0; hot_now = m % 15 < hotmin
    if not hotmin: charging = False
    elif hot_now and not charging: charging = store.probe <= setp - 4.
    if store.probe >= setp + .6: charging = False
    if hot_now and not charging: r["diverted"] += kw / 60  # the store is warm enough: a pump asked for hot water it does not need heats the house's water
    on_hot = hot_now and charging; supply = store.hot_back + 6.5 if on_hot else store.low + 5.
    on_heat = kw > .05 and not on_hot and supply < 62.
    if kw > .05 and not on_hot and not on_heat: r["cut"] += kw / 60
    used = kw if on_hot or on_heat else 0.; heat = used * cop(supply, out, used) if used else 0.
    goal = float(vt[k]) if vt is not None and len(vt) else TARGET
    water_c = store.low; drawn = 0.; into = [GAINS / len(Z)] * len(Z)
    for i, z in enumerate(Z):  # what each circuit takes from the lower part; the valve follows the room the thermostat stands in
        node = slab[i] if z["slab"] else air[i]; opening = 1. if z["direct"] else min(max(goal + .5 - air[0], 0.), 1.)
        w = water_c if z["direct"] else min(water_c, 45. if z["slab"] else 55.)
        got = z["ke"] * max(w - node, 0.) * opening; drawn += got
        if z["slab"]: give = z["kr"] * (slab[i] - air[i]); slab[i] += (got - give) / 60 / z["slab"]; into[i] += give
        else: into[i] += got
    if P["loop"]: got = P["loop"] * max(water_c - air[0], 0.); drawn += got; into[0] += got
    if TWO: x = P["iz"] * (air[0] - air[1]); into[0] -= x; into[1] += x
    for i, z in enumerate(Z): air[i] += (into[i] - z["ua"] * (air[i] - out)) / 60 / z["air"]
    store.step(heat if on_hot else 0., heat if on_heat else 0., drawn)
    for at, litres, minutes in TAPS:
        if 0 <= m % 1440 - at * 60 < minutes:
            want = litres / minutes; through = want * min(35. / max(float(store.t[-1]) - 2. - 10., 1.), 1.)
            warm = min(45., 10. + (store.tap(through, 10.) - 10.) * through / want)
            r["tap_kh"] += (45. - warm) / 60; r["tap_kwh"] += want * KWH_PER_L_K * (45. - warm); r["need"] += want * KWH_PER_L_K * 35.
    r["kwh"] += used / 60; r["bill"] += used / 60 * price[q]; r["starts"] += used > 0 and not ran; ran = used > 0
    r["under_kh"] += sum(max(MINT - a, 0.) for a in air) / 60; r["over_kh"] += sum(max(a - MAXT, 0.) for a in air) / 60
    peak = float(np.max(store.t)) if COMBI else store.low
    r["over_store_kh"] += max(peak - C.get("buffer_max_temperature", 70.), 0.) / 60; tops.append(peak); lows.append(store.low); rooms.append(tuple(air))
left = held() - heat0; R = np.array(rooms)
HH = np.arange(len(R)) / 60 % 24; NIGHT = (HH >= 22) | (HH < 7); low_ = R.min(axis=1)
day_kh = float(np.maximum(MINT - low_, 0)[~NIGHT].sum() / 60); night_kh = float(np.maximum(MINT - .5 - low_, 0)[NIGHT].sum() / 60)
hourly = [round(float(low_[(HH >= k) & (HH < k + 1)].mean()), 2) for k in range(24)]
print(json.dumps({"tree": side, "house": house, "day": day, "price": shape, "seed": seed, "net": round(r["bill"] - left / 3. * float(price.mean()), 3), "left": round(left, 2),
    **{k: round(float(v), 3) for k, v in r.items()}, "day_under20_kh": round(day_kh, 2), "night_under195_kh": round(night_kh, 2), "hourly": hourly, "room_min": round(float(R.min()), 2), "room_max": round(float(R.max()), 2), "room_mean": round(float(R.mean()), 2),
    "store_max": round(max(tops), 1), "low": [round(min(lows), 1), round(max(lows), 1)], "limit": C.get("buffer_max_temperature", 70.), "write": sorted(writes), "status": status}))
