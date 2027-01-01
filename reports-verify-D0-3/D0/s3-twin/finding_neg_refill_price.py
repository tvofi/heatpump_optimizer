#!/usr/bin/env python3
"""Standalone harness for D0-s3-71: negative _refill_price inverts _terminal_cost and _deferred_energy_cost.

Metric: neg_price_energy_lost_kwh = energy(refill_clamped>=0) - energy(production) during a negative-price
        6h horizon on winter_cold (and bill_lost_sek = realised_bill(prod) - realised_bill(clamped), plus
        buf_end_drop_k = buf_end(clamped) - buf_end(prod) on valve-storage).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3-twin/finding_neg_refill_price.py
Expected: On summer_negative/winter_cold 6h +09h, production _refill_price=-0.120 causes plain to cut
          energy 24.00 -> 12.00 kWh and valve-storage 24.00 -> 10.50 kWh (buf_end 42.93 -> 24.07 C),
          increasing open-loop and closed-loop electricity cost; under flat-price null control, delta=0.0.
          Perturbation: --perturb-clamp-zero clamps _refill_price at >= 0.0 and moves energy_lost_kwh -> 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; timings provisional).
Instrumented symbol: heatpump_optimizer.optimizer:_refill_price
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


def _eval_open_loop(price_p: str, weather_p: str, plant: str, start_hr: int, clamp_zero: bool, perturb_clamp: bool) -> dict:
    st_dt = C.START + timedelta(hours=start_hr)
    ctx = C.build_grid_cell(price_p, weather_p, False, False, plant, 6, start=st_dt)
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
    orig_rp = opt_mod._refill_price
    rp_raw = float(orig_rp(pr))
    use_clamp = clamp_zero or perturb_clamp
    if use_clamp:
        with mock.patch.object(opt_mod, "_refill_price", lambda p: max(0.0, float(orig_rp(p)))):
            res = ctx["opt"].optimize(inputs=inp)
    else:
        res = ctx["opt"].optimize(inputs=inp)

    sp = np.asarray(res.power_schedule, float)
    e_kwh = float(np.sum(sp) * DT)
    bill_sek = float(np.sum(sp * pr * DT))
    buf_end = float(res.buffer_temp_trajectory[-1]) if res.buffer_temp_trajectory else float("nan")
    room_end = float(res.room_temp_trajectory[-1])
    # Also compare _deferred_energy_cost sign on deficit
    ws = WeatherSeries(outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so)
    caps = ctx["opt"]._settlement_caps(ot)
    end_st = ctx["opt"]._replay_end_state(ctx["state"], sp, ws, DT)
    full_st = ThermalState(
        room_temperature=caps["room"], slab_temperature=caps["slab"],
        outdoor_temperature=float(ot[-1]), upper_floor_temperature=caps["room"],
        lower_floor_temperature=caps["room"], buffer_tank_temperature=caps["buffer"],
        dhw_temperature=ctx["state"].dhw_temperature,
    )
    if use_clamp:
        with mock.patch.object(opt_mod, "_refill_price", lambda p: max(0.0, float(orig_rp(p)))):
            dec = float(ctx["opt"]._deferred_energy_cost(full_st, end_st, pr, ot, include_dhw=False, caps=caps))
    else:
        dec = float(ctx["opt"]._deferred_energy_cost(full_st, end_st, pr, ot, include_dhw=False, caps=caps))
    return {
        "rp_raw": rp_raw,
        "e_kwh": e_kwh,
        "bill_sek": bill_sek,
        "room_end": room_end,
        "buf_end": buf_end,
        "dec_sek": dec,
    }


def _run_closed_loop(price_p: str, weather_p: str, plant: str, replan_h: float, clamp_zero: bool, perturb_clamp: bool) -> dict:
    """24h closed-loop rolling MPC (6h horizon) at replan_h, measuring bill and comfort."""
    ctx = C.build_grid_cell(price_p, weather_p, False, False, plant, 6, days=1)
    T = int(24 / DT)
    H = ctx["n_h"]
    every = max(1, int(round(replan_h / DT)))
    pr, ot, wi, ra, so = ctx["prices"], ctx["outdoor_temps"], ctx["wind_speeds"], ctx["precipitation"], ctx["solar_radiation"]
    model = ctx["model"]
    opt = ctx["opt"]
    orig_rp = opt_mod._refill_price
    use_clamp = clamp_zero or perturb_clamp

    st = ctx["state"]
    plan = None
    sp_exec = []
    min_room = st.room_temperature
    for k in range(T):
        if k % every == 0:
            s = slice(k, k + H)
            inp = solve_inputs(
                initial_state=st, prices=pr[s], outdoor_temps=ot[s],
                wind_speeds=wi[s], precipitation=ra[s], solar_radiation=so[s],
                start_time=C.START + timedelta(hours=k * DT),
            )
            if use_clamp:
                with mock.patch.object(opt_mod, "_refill_price", lambda p: max(0.0, float(orig_rp(p)))):
                    plan = opt.optimize(inputs=inp)
            else:
                plan = opt.optimize(inputs=inp)
        sp = float(plan.power_schedule[k % every])
        ws = WeatherSeries(outdoor_temps=ot[k:k + 1], wind_speeds=wi[k:k + 1], precipitation=ra[k:k + 1], solar_radiation=so[k:k + 1])
        r, sl, u, lw, buf, _, _, _, _ = model.simulate_trajectory(st, np.array([sp]), ws, dt_hours=DT)
        st = ThermalState(
            room_temperature=float(r[-1]), slab_temperature=float(sl[-1]),
            outdoor_temperature=float(ot[k]), upper_floor_temperature=float(u[-1]),
            lower_floor_temperature=float(lw[-1]), buffer_tank_temperature=float(buf[-1]),
            dhw_temperature=st.dhw_temperature,
        )
        min_room = min(min_room, float(r[-1]))
        sp_exec.append(sp)
    sp_arr = np.array(sp_exec, float)
    bill = float(np.sum(sp_arr * pr[:T] * DT))
    # Also compute energy bought specifically during negative-price steps
    neg_mask = pr[:T] < 0.0
    neg_kwh = float(np.sum(sp_arr[neg_mask]) * DT)
    return {
        "bill_sek": bill,
        "energy_kwh": float(np.sum(sp_arr) * DT),
        "neg_kwh": neg_kwh,
        "room_end": float(st.room_temperature),
        "buf_end": float(st.buffer_tank_temperature),
        "min_room": float(min_room),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb-clamp-zero", action="store_true")
    args = ap.parse_args()
    # Start CPU/thread timer after imports are settled
    meter = C.Meter()

    # Open-loop across 5 negative-price start hours & plants (plus flat null)
    cases = [
        ("summer_negative", "winter_cold", "plain", 9),
        ("summer_negative", "winter_cold", "valve-storage", 9),
        ("summer_negative", "winter_cold", "manual-valve-buffer", 9),
        ("summer_negative", "winter_cold", "plain", 10),
        ("summer_negative", "winter_cold", "plain", 11),
        ("summer_negative", "winter_cold", "valve-storage", 10),
        ("summer_negative", "winter_cold", "flow-setpoint-behind-valve", 9),
    ]
    e_losses = []
    b_losses = []
    print("=== OPEN-LOOP (6h horizon) ===")
    for pp, wp, pl, hr in cases:
        a = _eval_open_loop(pp, wp, pl, hr, False, args.perturb_clamp_zero)
        b = _eval_open_loop(pp, wp, pl, hr, True, args.perturb_clamp_zero)
        el = b["e_kwh"] - a["e_kwh"]
        bl = a["bill_sek"] - b["bill_sek"]
        e_losses.append(el)
        b_losses.append(bl)
        print(f"CASE {pp}/{wp}/{pl}/+{hr:02d}h rp={a['rp_raw']:+.3f} e={a['e_kwh']:.2f}->{b['e_kwh']:.2f} (lost={el:.2f} kWh) bill={a['bill_sek']:.3f}->{b['bill_sek']:.3f} (lost={bl:.3f} SEK) room={a['room_end']:.2f}->{b['room_end']:.2f} buf={a['buf_end']:.2f}->{b['buf_end']:.2f} dec={a['dec_sek']:+.3f}->{b['dec_sek']:+.3f}")

    # Flat null control
    nf_a = _eval_open_loop("flat", "winter_cold", "valve-storage", 9, False, args.perturb_clamp_zero)
    nf_b = _eval_open_loop("flat", "winter_cold", "valve-storage", 9, True, args.perturb_clamp_zero)
    print(f"NULL flat/winter_cold/valve-storage/+09h rp={nf_a['rp_raw']:+.3f} lost_e={nf_b['e_kwh']-nf_a['e_kwh']:.6f} lost_bill={nf_a['bill_sek']-nf_b['bill_sek']:.6f}")

    # Closed-loop MPC at 30m and 2h (24h rolling, 6h horizon)
    print("=== CLOSED-LOOP 24h (6h horizon) ===")
    cl_diffs = []
    for pl in ("plain", "valve-storage"):
        for rph in (0.5, 2.0):
            ca = _run_closed_loop("summer_negative", "winter_cold", pl, rph, False, args.perturb_clamp_zero)
            cb = _run_closed_loop("summer_negative", "winter_cold", pl, rph, True, args.perturb_clamp_zero)
            db = ca["bill_sek"] - cb["bill_sek"]
            cl_diffs.append(db)
            print(f"MPC summer_negative/winter_cold/{pl}/rp={rph}h: bill={ca['bill_sek']:.3f}->{cb['bill_sek']:.3f} (diff={db:+.3f} SEK) neg_kwh={ca['neg_kwh']:.2f}->{cb['neg_kwh']:.2f} buf_end={ca['buf_end']:.2f}->{cb['buf_end']:.2f} min_r={ca['min_room']:.2f}->{cb['min_room']:.2f}")

    # Closed-loop flat null
    cf_a = _run_closed_loop("flat", "winter_cold", "valve-storage", 2.0, False, args.perturb_clamp_zero)
    cf_b = _run_closed_loop("flat", "winter_cold", "valve-storage", 2.0, True, args.perturb_clamp_zero)
    print(f"MPC_NULL flat/winter_cold/valve-storage/rp=2.0h: bill_diff={cf_a['bill_sek']-cf_b['bill_sek']:+.6f}")

    # Leave-one-out on open-loop energy lost
    el_sorted = sorted(e_losses, reverse=True)
    loo_el = float(np.mean(el_sorted[1:])) if len(el_sorted) > 1 else 0.0

    # Specific headline cell: winter_cold +09h valve-storage
    vs_loss_kwh = e_losses[1]
    vs_loss_sek = b_losses[1]
    print(f"RESULT vs_09h_energy_lost_kwh={vs_loss_kwh:.4f} kwh")
    print(f"RESULT vs_09h_bill_lost_sek={vs_loss_sek:.4f} sek")
    print(f"RESULT ol_cases={len(e_losses)} count")
    print(f"RESULT ol_min_energy_lost_kwh={min(e_losses):.4f} kwh")
    print(f"RESULT ol_max_energy_lost_kwh={max(e_losses):.4f} kwh")
    print(f"RESULT ol_loo_mean_energy_lost_kwh={loo_el:.4f} kwh")
    print(f"RESULT ol_max_bill_lost_sek={max(b_losses):.4f} sek")
    print(f"RESULT mpc_max_bill_lost_sek={max(cl_diffs):.4f} sek")
    print(f"RESULT null_flat_energy_lost_kwh={nf_b['e_kwh']-nf_a['e_kwh']:.6f} kwh")
    print(f"RESULT null_flat_mpc_bill_diff_sek={cf_a['bill_sek']-cf_b['bill_sek']:.6f} sek")
    meter.report()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
