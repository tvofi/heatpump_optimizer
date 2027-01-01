#!/usr/bin/env python3
"""Standalone harness for D0-s3-73: closed-loop 24h MPC yields higher money and objective than same-energy challengers.

Metric: regret_sek = C_real - C_same (SEK/day, >= 0) and obj_gap = prod_obj(exec) - prod_obj(challenger)
        on the exact same plant, energy, comfort bounds, and terminal heat (flat price null control).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/finding_closed_loop_regret.py
Expected: Positive regret and lower prod_obj on summer_typical/winter_cold (0.2865 SEK, -0.3388 obj)
          and summer_negative/winter_mild (0.2663 SEK, -0.2136 obj); 0.0000 on flat null control.
          Perturbation: --perturb-horizon-48h widens rolling horizon 24h->48h and cuts
          summer_typical/winter_cold regret down (~0.2865 -> ~0.0150 SEK).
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
from unittest import mock

import d0_s3_common as C

C.setup_paths()
sys.path.insert(0, os.path.abspath("tools/audit"))

import numpy as np  # noqa: E402
import regret_oracle as ro  # noqa: E402

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from profiles import solve_inputs  # noqa: E402


def eval_case(cell: str, horizon_h: int) -> dict:
    lv = ro.cell_levels(cell)
    lv["horizon_h"] = horizon_h
    L = ro.Loop(".", lv, 1.0, 1)
    sp, dh, _ = L.closed(1.0)
    c_real = L.cost(sp, dh)
    ref = L.score(sp, dh)

    ev_cfg = OptimizationConfig(
        horizon_hours=24, time_step_minutes=15,
        target_temp=21.0, min_temp=17.0, max_temp=23.0,
    )
    ev_opt = HeatPumpOptimizer(L.ThermalModel(L.params(1.0)), ev_cfg)
    caps = []

    class _Done(Exception):
        pass

    orig_so = opt_mod.HeatPumpOptimizer._solve_objectives

    def grab(self_opt, h):
        caps.append(orig_so(self_opt, h)[1])
        raise _Done()

    with mock.patch.object(opt_mod.HeatPumpOptimizer, "_solve_objectives", grab):
        try:
            ev_opt.optimize(
                inputs=solve_inputs(
                    initial_state=L.s0, prices=L.price[:96], outdoor_temps=L.out[:96],
                    wind_speeds=L.wind[:96], precipitation=L.rain[:96], solar_radiation=L.solar[:96],
                    start_time=ro.START,
                )
            )
        except _Done:
            pass
    obj = caps[0]
    exec_obj = float(obj(sp, dh))

    cands = [("executed", sp, c_real, exec_obj)]
    g = ro.greedy(sp, L.price[:L.T], L.pmax, np)
    if L.admits(g, dh, ref):
        cands.append(("greedy", g, L.cost(g, dh), float(obj(g, dh))))
    p_best, p_c = ro.perturbed(L, sp, dh, ref)
    if L.admits(p_best, dh, ref) and p_c < c_real - 1e-9:
        cands.append(("perturbed", p_best, p_c, float(obj(p_best, dh))))

    winner, _, c_same, win_obj = min(cands, key=lambda t: t[2])
    # Also best candidate that strictly improves BOTH money AND production objective
    both = [t for t in cands if t[2] <= c_real + 1e-9 and t[3] <= exec_obj + 1e-9]
    b_win, _, b_cost, b_obj = min(both, key=lambda t: t[3])
    return {
        "cell": cell,
        "horizon_h": horizon_h,
        "c_real": c_real,
        "c_same": c_same,
        "regret_sek": c_real - c_same,
        "winner": winner,
        "exec_obj": exec_obj,
        "win_obj": win_obj,
        "both_winner": b_win,
        "both_regret_sek": c_real - b_cost,
        "both_obj_gap": exec_obj - b_obj,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb-horizon-48h", action="store_true")
    args = ap.parse_args()
    _ = np.zeros(1)
    meter = C.Meter()

    h = 48 if args.perturb_horizon_48h else 24
    cells = [
        "summer_typical/winter_cold/single-zone/dhw/plain/24h",
        "summer_negative/winter_mild/single-zone/dhw/plain/24h",
        "summer_typical/winter_mild/single-zone/dhw/plain/24h",
    ]
    rows = []
    for c in cells:
        r = eval_case(c, h)
        rows.append(r)
        print(
            f"CASE {c} H={h}h: C_real={r['c_real']:.4f} C_same={r['c_same']:.4f} ({r['winner']}) "
            f"regret={r['regret_sek']:.4f} SEK | both({r['both_winner']}): "
            f"d_sek={r['both_regret_sek']:.4f} d_obj={r['both_obj_gap']:.4f}"
        )

    nf = eval_case("flat/winter_cold/single-zone/dhw/plain/24h", h)
    print(f"NULL flat/winter_cold H={h}h: regret={nf['regret_sek']:.6f} both_d_sek={nf['both_regret_sek']:.6f} both_d_obj={nf['both_obj_gap']:.6f}")

    st_wc = rows[0]
    print(f"RESULT st_wc_regret_sek={st_wc['regret_sek']:.6f} sek")
    print(f"RESULT st_wc_both_obj_gap={st_wc['both_obj_gap']:.6f} obj")
    print(f"RESULT sn_wm_both_obj_gap={rows[1]['both_obj_gap']:.6f} obj")
    print(f"RESULT sn_wm_regret_sek={rows[1]['regret_sek']:.6f} sek")
    print(f"RESULT max_regret_sek={max(r['regret_sek'] for r in rows):.6f} sek")
    print(f"RESULT null_flat_regret_sek={nf['regret_sek']:.6f} sek")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
