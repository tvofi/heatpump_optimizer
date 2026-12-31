#!/usr/bin/env python3
"""Standalone harness for D0-s3-72: _deferred_energy_cost omits buffer_survival, diverging from _terminal_cost.

Metric: tc_vs_dec_gap_sek = |terminal_cost(plan) - deferred_energy_cost(caps_state, clamped_plan_end)| (SEK),
        measured on identical end states capped at _settlement_caps (no DHW, single-zone).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/finding_deferred_survival.py
Expected: On valve-storage and manual-valve-buffer, gap > 0.2 SEK across seasons (up to ~2.62 SEK in
          summer where buffer_survival=0.0); on plain (buffer_is_store=False) and flat null control
          wait: persists on flat (0.86 SEK), so it is a settlement-law divergence (P2), not price arbitrage.
          Perturbation: --perturb-apply-survival scales buffer gap by buffer_survival and moves gap -> 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: heatpump_optimizer.optimizer:HeatPumpOptimizer._deferred_energy_cost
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
from datetime import timedelta
from unittest import mock

import d0_s3_common as C

C.setup_paths()

import numpy as np  # noqa: E402

from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState, WeatherSeries  # noqa: E402
from profiles import DT, solve_inputs  # noqa: E402


def _measure_case(price_p: str, weather_p: str, plant: str, horizon_h: int, start_hr: int, apply_survival: bool) -> dict:
    st_dt = C.START + timedelta(hours=start_hr)
    ctx = C.build_grid_cell(price_p, weather_p, False, False, plant, horizon_h, start=st_dt)
    opt = ctx["opt"]
    n = ctx["n_h"]
    pr = ctx["prices"][:n]
    ot = ctx["outdoor_temps"][:n]
    wi = ctx["wind_speeds"][:n]
    ra = ctx["precipitation"][:n]
    so = ctx["solar_radiation"][:n]
    inp = solve_inputs(
        initial_state=ctx["state"], prices=pr, outdoor_temps=ot,
        wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=st_dt,
    )
    res = opt.optimize(inputs=inp)
    sp = np.asarray(res.power_schedule, float)
    ws = WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so)
    solar_gains = np.array([opt.model.compute_solar_gain(sr) for sr in so])
    caps = opt._settlement_caps(ot)
    room, slab, up, low, buf, _, _, _, _ = opt.model.simulate_trajectory(ctx["state"], sp, ws, dt_hours=DT)
    tc_fn, _ = opt._terminal_cost(pr, ot, solar_gains)
    tc_val = float(tc_fn(room, slab, up, low, buf))
    end_st = opt._replay_end_state(ctx["state"], sp, ws, DT)
    full_st = ThermalState(
        room_temperature=caps["room"], slab_temperature=caps["slab"],
        outdoor_temperature=float(ot[-1]), upper_floor_temperature=caps["room"],
        lower_floor_temperature=caps["room"], buffer_tank_temperature=caps["buffer"],
        dhw_temperature=ctx["state"].dhw_temperature,
    )
    clamped_end = ThermalState(
        room_temperature=min(end_st.room_temperature, caps["room"]),
        slab_temperature=min(end_st.slab_temperature, caps["slab"]),
        outdoor_temperature=float(ot[-1]),
        upper_floor_temperature=min(end_st.upper_floor_temperature, caps["room"]),
        lower_floor_temperature=min(end_st.lower_floor_temperature, caps["room"]),
        buffer_tank_temperature=min(end_st.buffer_tank_temperature, caps["buffer"]),
        dhw_temperature=ctx["state"].dhw_temperature,
    )
    surv = float(opt._buffer_survival(ot, solar_gains, caps.get("buffer")))
    if apply_survival and opt.model.params.buffer_is_store:
        # Perturbation: match _terminal_cost by discounting buffer mass by _buffer_survival
        orig_mass = opt.model.params.buffer_tank_thermal_mass
        with mock.patch.object(type(opt.model.params), "buffer_tank_thermal_mass", property(lambda _s: orig_mass * surv)):
            dec_val = float(opt._deferred_energy_cost(full_st, clamped_end, pr, ot, include_dhw=False, caps=caps))
    else:
        dec_val = float(opt._deferred_energy_cost(full_st, clamped_end, pr, ot, include_dhw=False, caps=caps))
    return {
        "surv": surv,
        "tc_val": tc_val,
        "dec_val": dec_val,
        "gap_sek": abs(tc_val - dec_val),
        "buf_end": float(buf[-1]),
        "buf_cap": float(caps["buffer"]),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb-apply-survival", action="store_true")
    args = ap.parse_args()
    # Warm-up import before starting CPU timer
    _ = np.zeros(1)
    meter = C.Meter()

    cases = [
        ("summer_typical", "summer_warm", "valve-storage", 6, 15),
        ("summer_typical", "summer_warm", "valve-storage", 24, 0),
        ("summer_typical", "summer_warm", "manual-valve-buffer", 24, 0),
        ("summer_negative", "summer_warm", "valve-storage", 24, 0),
        ("shoulder", "shoulder", "valve-storage", 24, 0),
        ("shoulder", "shoulder", "valve-storage", 6, 18),
        ("flat", "shoulder", "valve-storage", 6, 18),
        ("winter_moderate", "shoulder", "valve-storage", 6, 15),
    ]
    gaps = []
    for pp, wp, pl, h, hr in cases:
        r = _measure_case(pp, wp, pl, h, hr, args.perturb_apply_survival)
        gaps.append(r["gap_sek"])
        print(f"CASE {pp}/{wp}/{pl}/{h}h+{hr:02d}h surv={r['surv']:.4f} tc={r['tc_val']:.4f} dec={r['dec_val']:.4f} gap={r['gap_sek']:.4f} buf={r['buf_end']:.2f}/{r['buf_cap']:.2f}")

    plain_r = _measure_case("summer_typical", "summer_warm", "plain", 24, 0, args.perturb_apply_survival)
    print(f"NULL_PLAIN summer_typical/summer_warm/plain/24h gap={plain_r['gap_sek']:.6f}")

    gs = sorted(gaps, reverse=True)
    loo = float(np.mean(gs[1:])) if len(gs) > 1 else 0.0
    print(f"RESULT cases={len(gaps)} count")
    print(f"RESULT min_gap_sek={min(gaps):.6f} sek")
    print(f"RESULT max_gap_sek={max(gaps):.6f} sek")
    print(f"RESULT loo_mean_gap_sek={loo:.6f} sek")
    print(f"RESULT flat_gap_sek={gaps[6]:.6f} sek")
    print(f"RESULT plain_null_gap_sek={plain_r['gap_sek']:.6f} sek")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
