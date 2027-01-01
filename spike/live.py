#!/usr/bin/env python3
"""Driven houses: each planner plans every 2 h, one common plant (the base tree's ThermalModel) plays it.

Command: PYTHONPATH=tests/hastub python3 spike/live.py TREE[:ARM],TREE[:ARM] --stores layered,separate --hours 36
Metric: K*h of tap water under 42 C inside and outside the use windows; K*h of rooms under 20.5 C; kWh; SEK.
"""
import argparse, os, pickle, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import fields, replace
from datetime import timedelta
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
sys.path[:0] = [".", "tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import bench2 as B
from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries

HERE = os.path.dirname(os.path.abspath(__file__))
SKIP = {"topology_layout_override"}


def windows(opt, p):
    """Steps of the day the base plan owes the tap minimum in, from the base planner's own requirement."""
    from profiles import solve_inputs
    o, st, price, outdoor = B.build(("separate", False, 250.0, 0.1, 6.0, None, 10.0), 0)
    o.optimize(inputs=solve_inputs(initial_state=st, prices=price, outdoor_temps=outdoor, start_time=B.START))
    need = np.asarray(o._dhw_requirement, float)
    return need >= o.model.params.dhw_store.store_temp_for_tap(42.0) - 0.1


def life(tree, arm, house, seed, hours, mask, every=8):
    opt, st, _, _ = B.build(house, seed)
    p = opt.model.params
    if arm == 'allday':  # the flag also shapes the draw, so the plant carries it too
        p = replace(p, dhw_schedule_enabled=False)
    price, outdoor = B.series(seed, house[-1], hours * 4 + 96)
    env = dict(os.environ, ARM='base' if arm in ('raised', 'allday', 'aslayered') else arm, PYTHONPATH="tests/hastub")
    q = subprocess.Popen([sys.executable, os.path.join(HERE, "server.py")], cwd=tree, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    plant, track, unknown, needs = ThermalModel(p), [], [], []
    params = {f.name: getattr(p, f.name) for f in fields(p) if not f.name.startswith("_") and f.name not in SKIP}
    if arm == 'raised':  # a planner that does not know the exchanger is given the store temperature its tap needs
        params.update(dhw_min_temp=p.dhw_store.store_temp_for_tap(42.0), dhw_setpoint=p.dhw_store.store_temp_for_tap(50.0))
    if arm == 'aslayered':  # the owner has not said the tank is mixed: the planner takes it for a layered one
        params.update(B.STORES['layered'])
    day0 = (B.START.hour * 60 + B.START.minute) // 15
    for at in range(0, hours * 4, every):
        job = dict(params=params if at == 0 else None, state={f.name: getattr(st, f.name) for f in fields(st)}, price=price[at:at + 96],
                   outdoor=outdoor[at:at + 96], start=B.START + timedelta(minutes=15 * at))
        pickle.dump(job, q.stdin); q.stdin.flush()
        r = pickle.load(q.stdout)
        if "error" in r:
            q.kill(); return dict(error=r["error"])
        unknown = r["unknown"] or unknown
        sp, dw = (np.clip(r[k][:every], 0, p.max_electrical_power) for k in ("space", "dhw"))
        hrs = (day0 + at + np.arange(every)) / 4 % 24
        end = []
        needs.append((at, (r['need'] if r['need'] is not None else np.zeros(8), dw)))
        w = plant.simulate_trajectory_with_dhw(st, sp, dw, WeatherSeries(outdoor_temps=outdoor[at:at + every]), step_hours=hrs, dt_hours=0.25, end_state=end)
        rooms = np.minimum(w.upper, w.lower)[1:] if p.two_zone_enabled else np.asarray(w.room)[1:]
        track += list(zip(np.asarray(w.dhw)[1:], rooms, sp, dw, np.asarray(w.buffer)[1:]))
        hyg = (st.dhw_hours_since_legionella or 0) + every / 4
        st = replace(st, room_temperature=float(w.room[-1]), slab_temperature=float(w.slab[-1]), upper_floor_temperature=float(w.upper[-1]),
                     lower_floor_temperature=float(w.lower[-1]), dhw_temperature=float(w.dhw[-1]), buffer_tank_temperature=float(w.buffer[-1]),
                     upper_slab_temperature=end[0].upper_slab_temperature if end else st.upper_slab_temperature,
                     outdoor_temperature=float(outdoor[at + every]), dhw_hours_since_legionella=hyg)
    q.stdin.close(); q.wait()
    t = np.array(track)
    tap = np.array([p.dhw_store.tap_temp_for_store(x) for x in t[:, 0]])
    under = np.maximum(42.0 - tap, 0) / 4
    inside = np.resize(mask, 96)[(np.arange(len(t))) % 96]
    if os.environ.get('TRACE'):
        for at, rows in needs:
            print('plan at', at / 4, 'owed', np.round(rows[0][:8], 1), 'plan kw', np.round(rows[1][:8], 2), 'tank', np.round(t[at:at + 8, 0], 1))
    return dict(inside=under[inside].sum(), outside=under[~inside].sum(), cold=np.maximum(20.5 - t[:, 1], 0).sum() / 4, space=t[:, 2].sum() / 4,
                dhw=t[:, 3].sum() / 4, sek=float((price[:len(t)] * (t[:, 2] + t[:, 3])).sum() / 4), buf=t[:, 4].mean(), tank=t[:, 0].mean(), unknown=unknown)


def main():
    a = argparse.ArgumentParser(); a.add_argument("trees"); a.add_argument("--stores", default="layered"); a.add_argument("--hours", type=int, default=36)
    a.add_argument("--zones", default="two"); a.add_argument("--seeds", type=int, default=1); a.add_argument("--out", type=float, default=-12.0)
    a.add_argument("--every", type=int, default=8); a.add_argument("--only", type=int, default=None)
    a = a.parse_args(); t0 = time.time()
    mask = windows(None, None)
    hs = [h[:6] + (a.out,) for h in B.houses("cold") if h[0] in a.stores.split(",") and ("two" if h[1] else "one") in a.zones.split(",")]
    hs = hs if a.only is None else hs[a.only:a.only + 1]
    jobs = [(t.partition(":")[0], t.partition(":")[2] or "base", h, s) for h in hs for s in range(a.seeds) for t in a.trees.split(",")]
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(lambda j: life(*j, a.hours, mask, a.every), jobs))
    print(f"RESULT lives={len(jobs)} window_steps={int(mask.sum())}/96 wall_s={time.time() - t0:.0f}")
    acc = {}
    for j, r in zip(jobs, got):
        tag = os.path.basename(j[0]) + ":" + j[1]
        if "error" in r:
            print("ERROR", tag, j[2], r["error"]); continue
        print(f"{tag:14s} {j[2][0]:12s} {'two' if j[2][1] else 'one'} loss={j[2][3]} pump={j[2][4]} seed={j[3]} " + " ".join(f"{k}={v:.2f}" for k, v in r.items() if k != "unknown"), r["unknown"] or "")
        acc.setdefault((tag, j[2][0], j[2][1]), []).append([r[k] for k in ("inside", "outside", "cold", "space", "dhw", "sek")])
    for k, v in acc.items():
        print("MEAN", *k, " ".join(f"{n}={x:.2f}" for n, x in zip(("inside", "outside", "cold", "space", "dhw", "sek"), np.mean(v, axis=0))))


if __name__ == "__main__":
    main()
