#!/usr/bin/env python3
"""D0.M8 same-information oracle harness across d0-grid (plain + 4 non-plain plants) and d15-installs.

Metric: regret = C_real - C_same (SEK/window, >= 0) and model_gap = |C_real - C_model| (SEK/window)
        for plain (via tools/audit/regret_oracle.py) and extended non-plain plants.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/m8_oracle.py --workers 3
Expected: Prints regret_oracle.py price-weather results (40 cells), plain 6h/24h summary,
          extended non-plain plant oracle (valve-storage, manual-valve-buffer, wood,
          flow-setpoint-behind-valve), and d15-installs NO-READ status.
          Perturbation: --plant-error 1.25 moves mean regret up (> 0 on non-flat prices).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: tools/audit/regret_oracle.py:read_cell
"""
from __future__ import annotations

import os
import sys

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import argparse
import concurrent.futures
import json
import subprocess
import tempfile
from datetime import timedelta
from pathlib import Path

import d0_s3_common as C

C.setup_paths()

import numpy as np  # noqa: E402

from heatpump_optimizer.optimizer import HeatPumpOptimizer  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries  # noqa: E402
from profiles import DT, solve_inputs  # noqa: E402


def run_extended_cell(task: tuple[str, float, int, float]) -> dict:
    """Closed-loop oracle matching regret_oracle.Loop for all 5 plants (including non-plain)."""
    cell, plant_error, days, replan_h = task
    pp, wp, tz, dhw, plant, hh = C.parse_cell(cell)
    ctx = C.build_grid_cell(pp, wp, tz, dhw, plant, hh, days=days)
    T = int(days * 24 / DT)
    H = ctx["n_h"]
    every = max(1, int(round(replan_h / DT)))
    cfg = ctx["cfg"]
    pr = ctx["prices"]
    ot, wi, ra, so = ctx["outdoor_temps"], ctx["wind_speeds"], ctx["precipitation"], ctx["solar_radiation"]

    def make_params(scale: float) -> ThermalParameters:
        p = ThermalParameters.from_config(cfg)
        p.dhw_enabled = dhw
        p.heat_loss_coefficient *= scale
        p.upper_floor_heat_loss *= scale
        p.lower_floor_heat_loss *= scale
        return p

    plant_model = ThermalModel(make_params(plant_error))
    pmax = float(plant_model.params.max_electrical_power)
    when = [C.START + timedelta(hours=(i + 1) * DT) for i in range(T)]
    bounds = [ctx["opt_cfg"].get_temp_bounds(w.hour + w.minute / 60.0, w) for w in when]
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])
    inside = None
    if dhw:
        from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
        win = parse_windows(cfg.get("dhw_windows", "") or "")
        inside = np.array([hour_in_windows(w.hour + w.minute / 60.0, win) for w in when])

    def sim(st, sp, dp, a, b, vt=None):
        ws = WeatherSeries(outdoor_temps=ot[a:b], wind_speeds=wi[a:b], precipitation=ra[a:b], solar_radiation=so[a:b])
        sh = np.array([t.hour + t.minute / 60.0 for t in (C.START + timedelta(hours=i * DT) for i in range(a, b))])
        if dhw:
            return plant_model.simulate_trajectory_with_dhw(
                initial_state=st, space_power_schedule=np.asarray(sp, float),
                dhw_power_schedule=np.asarray(dp, float), weather=ws, step_hours=sh,
                dt_hours=DT, valve_targets=vt,
            )
        r, sl, u, lw, buf, _, wd, _, _ = plant_model.simulate_trajectory(
            initial_state=st, power_schedule=np.asarray(sp, float), weather=ws, dt_hours=DT, valve_targets=vt,
        )
        return r, sl, u, lw, np.full(b - a + 1, st.dhw_temperature), buf, wd, None, None

    def closed(model_scale: float):
        opt = HeatPumpOptimizer(ThermalModel(make_params(model_scale)), ctx["opt_cfg"])
        st = ctx["state"]
        plan = None
        sp_all, dp_all, vt_all = [], [], []
        booked = 0.0
        for k in range(T):
            if k % every == 0:
                s = slice(k, k + H)
                plan = opt.optimize(inputs=solve_inputs(
                    initial_state=st, prices=pr[s], outdoor_temps=ot[s], wind_speeds=wi[s],
                    precipitation=ra[s], solar_radiation=so[s], start_time=C.START + timedelta(hours=k * DT),
                ))
            o = k % every
            sp = float(plan.power_schedule[o])
            dp = float(plan.dhw_power_schedule[o]) if plan.dhw_power_schedule else 0.0
            vt = float(plan.valve_target_schedule[o]) if plan.valve_target_schedule else None
            booked += (sp + dp) * DT * float(plan.prices[o])
            r, sl, u, lw, tk, buf, wd, _, _ = sim(st, [sp], [dp], k, k + 1, vt=None if vt is None else np.array([vt]))
            st = ThermalState(
                room_temperature=float(r[-1]), slab_temperature=float(sl[-1]), outdoor_temperature=float(ot[k]),
                upper_floor_temperature=float(u[-1]), lower_floor_temperature=float(lw[-1]),
                dhw_temperature=float(tk[-1]), buffer_tank_temperature=float(buf[-1]),
                wood_tank_temperature=float(wd[-1]) if wd is not None else st.wood_tank_temperature,
                dhw_hours_since_legionella=(0.0 if float(tk[-1]) >= plant_model.params.dhw_legionella_temp - 1.0 else (st.dhw_hours_since_legionella or 0.0) + DT),
            )
            sp_all.append(sp)
            dp_all.append(dp)
            vt_all.append(vt)
        vt_arr = None if all(v is None for v in vt_all) else np.array([0.0 if v is None else v for v in vt_all], float)
        return np.array(sp_all), np.array(dp_all), vt_arr, booked

    def score(sp, dp, vt):
        r, sl, u, lw, tk, buf, wd, _, _ = sim(ctx["state"], sp, dp, 0, T, vt=vt)
        zones = np.array([u[1:], lw[1:]] if tz else [r[1:]])
        cold, warm = zones.min(axis=0), zones.max(axis=0)
        v = float(np.sum(np.maximum(0.0, lo - cold)) * DT + np.sum(np.maximum(0.0, warm - hi)) * DT)
        if dhw:
            t = np.asarray(tk[1:])
            v += float(np.sum(np.maximum(0.0, plant_model.params.dhw_min_temp - t)[inside]) * DT + np.sum(np.maximum(0.0, t - plant_model.params.dhw_hard_max_temp)) * DT)
        end = tuple(float(x[-1]) for x in (r, sl, u, lw, tk, buf))
        return v, end

    def cost(sp, dp):
        return float(np.sum((sp + dp) * pr[:T] * DT))

    sp, dp, vt, booked = closed(1.0)
    c_real = cost(sp, dp)
    ref = score(sp, dp, vt)
    cands = [("executed", c_real)]

    # Plant-model candidate when plant_error != 1.0
    if abs(plant_error - 1.0) > 1e-12:
        sp2, dp2, vt2, _ = closed(plant_error)
        v2, _ = score(sp2, dp2, vt2)
        if v2 <= ref[0] + 1e-6:
            cands.append(("plant-model", cost(sp2, dp2)))

    # Greedy same-energy space challenger
    g = np.zeros_like(sp)
    left = float(sp.sum())
    for i in np.argsort(pr[:T], kind="stable"):
        take = min(pmax, left)
        g[i], left = take, left - take
        if left <= 1e-9:
            break
    vg, endg = score(g, dp, vt)
    if vg <= ref[0] + 1e-6 and all(a >= b - 1e-6 for a, b in zip(endg, ref[1])):
        cands.append(("greedy", cost(g, dp)))

    # All-off space challenger
    z = np.zeros_like(sp)
    vz, endz = score(z, dp, vt)
    if vz <= ref[0] + 1e-6 and all(a >= b - 1e-6 for a, b in zip(endz, ref[1])):
        cands.append(("all-off", cost(z, dp)))

    winner, c_same = min(cands, key=lambda kv: kv[1])
    regret = c_real - c_same
    model_gap = abs(c_real - booked)
    return {
        "cell": cell,
        "plant": plant,
        "profile": pp,
        "c_real": round(c_real, 5),
        "c_model": round(booked, 5),
        "c_same": round(c_same, 5),
        "winner": winner,
        "regret": round(regret, 5),
        "model_gap": round(model_gap, 5),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plant-error", type=float, default=1.0)
    ap.add_argument("--replan-h", type=float, default=2.0)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default="")
    ap.add_argument("--skip-stock", action="store_true")
    args = ap.parse_args()

    meter = C.Meter()
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0s3_m8_")) / "m8.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if not args.skip_stock:
        # 1. Stock regret_oracle.py grid --plane price-weather (40 cells)
        proc = subprocess.run(
            [sys.executable, "-I", "tools/audit/regret_oracle.py", "grid", "--plane", "price-weather",
             "--plant-error", str(args.plant_error), "--jobs", str(max(1, args.workers)), "--repo", "."],
            capture_output=True, text=True, check=False,
        )
        print(f"STOCK_GRID_RC={proc.returncode}")
        for line in proc.stdout.splitlines():
            if line.startswith(("MEAN", "RESULT")):
                print("STOCK_GRID " + line)
            elif "regret=" in line and not line.split("regret=")[1].startswith("0.0000"):
                print("STOCK_NONZERO " + line)
        # 2. Stock regret_oracle.py installs
        pi = subprocess.run(
            [sys.executable, "-I", "tools/audit/regret_oracle.py", "installs", "--repo", "."],
            capture_output=True, text=True, check=False,
        )
        print(f"STOCK_INSTALLS_RC={pi.returncode}")
        for line in pi.stdout.splitlines():
            print("STOCK_INSTALLS " + line)

    # 3. Extended oracle on all 5 plants x all 8 profiles (representative weather/tz/dhw at 24h)
    tasks = []
    for pp in C.ALL_PROFILES:
        wp = "winter_cold" if "winter" in pp else ("summer_warm" if "summer" in pp else "shoulder")
        for pl in C.PLANTS:
            for tz in (False, True):
                for dhw in (True,):
                    tasks.append((f"{pp}/{wp}/{'two-zone' if tz else 'single-zone'}/{'dhw' if dhw else 'no-dhw'}/{pl}/24h", args.plant_error, 1, args.replan_h))

    rows = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=max(1, args.workers)) as ex:
        for r in ex.map(run_extended_cell, tasks, chunksize=1):
            rows.append(r)

    with out_path.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")

    regs = [r["regret"] for r in rows]
    gaps = [r["model_gap"] for r in rows]
    nonplain_regs = [r["regret"] for r in rows if r["plant"] != "plain"]
    for r in sorted(rows, key=lambda x: x["regret"], reverse=True)[:10]:
        if r["regret"] > 1e-4 or r["model_gap"] > 1e-4:
            print(f"TOP {r['cell']} C_real={r['c_real']:.4f} C_same={r['c_same']:.4f} ({r['winner']}) regret={r['regret']:.4f} model_gap={r['model_gap']:.4f}")

    print(f"RESULT out_path={out_path} path")
    print(f"RESULT ext_cells={len(rows)} count")
    print(f"RESULT ext_regret_gt_0={sum(1 for x in regs if x > 1e-4)} count")
    print(f"RESULT ext_mean_regret={float(np.mean(regs)):.6f} sek")
    print(f"RESULT ext_max_regret={max(regs):.6f} sek")
    print(f"RESULT ext_nonplain_regret_gt_0={sum(1 for x in nonplain_regs if x > 1e-4)} count")
    print(f"RESULT ext_nonplain_max_regret={max(nonplain_regs):.6f} sek")
    print(f"RESULT ext_max_model_gap={max(gaps):.6f} sek")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
