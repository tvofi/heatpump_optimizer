#!/usr/bin/env python3
"""V2 worker (verifier D3-w2v): imports thermal_model from the package root given in argv[1] (a private copy,
baseline or with ONE on-disk mutant line) and evaluates the function of argv[2] on this verifier's own input set.
Prints one JSON list of [label, in_domain, value] rows. Inputs are seeded (random.Random(20261130)) plus
constructed boundary cases; none is taken from a finder probe."""
import json, math, os, random, sys
root, fn = sys.argv[1], sys.argv[2]
sys.path[:0] = [root, os.path.join(sys.argv[3], "tests", "hastub")]
import warnings; warnings.simplefilter("ignore")
import numpy as np
from custom_components.heatpump_optimizer import thermal_model as tm
R = random.Random(20261130)
def norm(x):
    if isinstance(x, (np.ndarray,)): return [norm(float(v)) for v in x.ravel()]
    if isinstance(x, (tuple, list)): return [norm(v) for v in x]
    if isinstance(x, (float, np.floating)): return repr(float(x))
    return x
def call(f, *a, **k):
    try:
        with np.errstate(all="ignore"): return norm(f(*a, **k))
    except Exception as e: return ["EXC", type(e).__name__]
rows = []
if fn == "valve":
    P = tm.ThermalParameters
    for i in range(6000):
        p = P(buffer_tank_volume=R.choice([10.0, 35.0, 200.0]), radiator_power_fraction=R.choice([0.0, 0.4, 1.0]))
        tu, ts = R.uniform(17, 23), R.uniform(17, 25)
        floor = min(tu, ts)
        tb = R.choice([R.uniform(floor - 3, floor + 4), R.uniform(25, 70)])
        tw = R.choice([None, R.uniform(10, 85)])
        tt = tw is not None and R.random() < 0.6
        st = tm.ThermalState(upper_floor_temperature=tu, slab_temperature=ts, buffer_tank_temperature=tb, wood_tank_temperature=tw)
        dt = R.choice([0.25, 0.25, 1.0, 1 / 12, 0.0, 1e-9])
        tp = R.choice([0.0, 0.0, R.uniform(0, 9)]); ext = R.choice([0.0, R.uniform(0, 12)])
        loss = R.choice([0.0, R.uniform(0, 0.5), R.uniform(0, 6)])
        dom = dt > 0.001
        rows.append([f"rand{i}", dom, call(tm._valve_two_zone_delivery, p, st, tp, ext, loss, None, R.uniform(-15, 10), R.uniform(0.1, 0.3), dt, tt)])
    # constructed: the store holds exactly what it loses this step (available == 0.0, single tank),
    # and a store that cannot back its own loss (available < 0, both topologies), HP and wood off
    for j, (tb, dt) in enumerate([(30.0, 0.25), (40.0, 0.25), (25.0, 1.0), (21.5, 0.25)]):
        p = P(); c = tm._buffer_capacity(p)
        st = tm.ThermalState(upper_floor_temperature=20.0, slab_temperature=21.0, buffer_tank_temperature=tb, wood_tank_temperature=None)
        tie = c * max(0.0, tb - 20.0) / max(dt, 1e-6)
        rows.append([f"tie_avail0_{j}", True, call(tm._valve_two_zone_delivery, p, st, 0.0, 0.0, tie, None, 0.0, 0.2, dt, False)])
        rows.append([f"empty_avail_neg_{j}", True, call(tm._valve_two_zone_delivery, p, st, 0.0, 0.0, tie * 1.5 + 0.01, None, 0.0, 0.2, dt, False)])
        st2 = tm.ThermalState(upper_floor_temperature=20.0, slab_temperature=21.0, buffer_tank_temperature=tb, wood_tank_temperature=15.0)
        rows.append([f"two_tank_empty_{j}", True, call(tm._valve_two_zone_delivery, p, st2, 0.0, 0.0, tie * 1.5 + 0.01, None, 0.0, 0.2, dt, True)])
        rows.append([f"two_tank_short_{j}", True, call(tm._valve_two_zone_delivery, p, st2, 0.0, 0.0, tie * 0.5, None, 0.0, 0.2, dt, True)])
        rows.append([f"single_short_{j}", True, call(tm._valve_two_zone_delivery, p, st, 0.0, 0.0, tie * 0.5, None, 0.0, 0.2, dt, False)])
elif fn == "mold":
    for i in range(4000):
        frsi = R.choice([R.uniform(0.3, 0.98), R.uniform(-0.5, 2.0)])
        rh = R.choice([R.uniform(0, 100), R.uniform(-10, 160), 0.0])
        lim = R.choice([R.uniform(0.05, 1.0), R.uniform(-0.2, 0.05), 0.8])
        room = R.uniform(5, 30)
        dom = 0.3 <= frsi <= 0.98 and 0 <= rh <= 100 and 0.05 <= lim <= 1.0
        rows.append([f"rand{i}", dom, call(tm.mold_safe_room_floor, room, rh, R.uniform(-25, 15), frsi, lim)])
    # constructed: vapour pressure at the 1e-9 bound (bisected on the production saturation function)
    for room in (5.0, 15.0, 21.0, 27.0):
        s = tm.saturation_vapor_pressure(room); rh = 100.0 * 1e-9 / s
        for k in range(-3, 4):
            r2 = rh + k * math.ulp(rh)
            rows.append([f"e_tie_{room}_{k}", True, call(tm.mold_safe_room_floor, room, r2, -5.0, 0.7, 0.8)])
        rows.append([f"rh0_{room}", True, call(tm.mold_safe_room_floor, room, 0.0, -5.0, 0.7, 0.8)])
elif fn == "wood":
    for i in range(4000):
        fs = R.uniform(25, 50)
        w = R.choice([R.uniform(10, fs), R.uniform(10, 80)]); hp = R.choice([R.uniform(fs, 70), R.uniform(10, 70)])
        fl = R.choice([R.uniform(15, 25), fs, R.uniform(fs - 1, fs + 5)])
        dom = fl < fs
        rows.append([f"rand{i}", dom, call(tm.wood_share, w, hp, fs, fl)])
        rows.append([f"vec{i}", dom, call(tm._wood_share_vec, np.array([w]), np.array([hp]), fs, np.array([fl]))])
    for fs in (30.0, 35.0, 42.5):
        rows.append([f"span0_{fs}", True, call(tm.wood_share, fs - 5, fs + 10, fs, fs)])
        rows.append([f"span0vec_{fs}", True, call(tm._wood_share_vec, np.array([fs - 5, fs + 1]), np.array([fs + 10, fs + 10]), fs, np.array([fs, fs]))])
elif fn == "dhw":
    for i in range(4000):
        inlet = R.uniform(4, 15); sp = R.choice([R.uniform(40, 65), inlet, R.uniform(inlet - 3, inlet + 1)])
        draw = R.choice([R.uniform(0, 6), 0.0, -0.0, R.uniform(-3, 0)])
        dom = draw >= 0 and sp > inlet + 1
        rows.append([f"rand{i}", dom, call(tm.dhw_coil_draw_reduction, draw, R.uniform(5, 85), sp, inlet)])
    for inlet in (6.0, 10.0, 12.5):
        rows.append([f"sp_eq_inlet_{inlet}", True, call(tm.dhw_coil_draw_reduction, 1.5, 50.0, inlet, inlet)])
        rows.append([f"neg_draw_{inlet}", False, call(tm.dhw_coil_draw_reduction, -1.0, 60.0, 55.0, inlet)])
elif fn == "newton":
    for i in range(4000):
        bu = R.choice([R.uniform(0.01, 0.4), 1e-6, 0.0, R.uniform(0, 2e-6)]); cap = R.choice([R.uniform(5, 40), 1e-6, 0.0])
        res = R.choice([R.uniform(-1, 1), float("nan"), float("inf")]); dT = R.choice([R.uniform(-20, 30), 0.0, float("nan")])
        dom = bu > 1e-6 and cap > 1e-6 and math.isfinite(res) and math.isfinite(dT) and dT != 0
        rows.append([f"rand{i}", dom, call(tm.learner_newton_step, R.uniform(0.5, 1.5), bu, cap, res, dT, 0.25, trust_region=0.2, alpha=0.1)])
print(json.dumps(rows))
