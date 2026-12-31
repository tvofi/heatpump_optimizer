"""True next-window continuation [T, 2T] test of terminal credit across all 50 golden scenarios (answering C1).

Metric: per-scenario comparison of window-1 terminal-cost delta d_term_model = tc1(x_opt) - tc1(x_ref)
against true next-window continuation [T, 2T] money delta dMoney_true, comfort delta dComf_true, and total delta dJ_true.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m3_terminal_credit.py [--only name1,name2] [--shard i/k] [--out path.json]
Expected: terminal credit agrees in sign and magnitude with dMoney_true on unconstrained houses; C1 cells explicitly separated into money vs comfort penalty.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux-6.18.65-x86_64-with-glibc2.39
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
from dataclasses import replace
from datetime import timedelta
import json
import math
import platform
import resource
import sys
import tempfile
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m3_tc_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

import golden
from profiles import solve_inputs
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer.optimizer import HeatPumpOptimizer
from heatpump_optimizer.thermal_model import ThermalState

C1_CELLS = (
    "shoulder",
    "shoulder_two_zone",
    "mild_windy_rain",
    "precip_snow",
    "cool_rainy_summer",
    "confidence_margins",
    "direct_flow_carnot",
)


class _Captured(Exception):
    def __init__(self, h):
        self.h = h


def _capture_horizon(opt: HeatPumpOptimizer, si):
    def _hook(o, h, planner):
        raise _Captured(h)

    try:
        opt.optimize(inputs=replace(si, instead=_hook))
    except _Captured as exc:
        return exc.h
    raise RuntimeError("instead hook was not invoked")


def _build_golden_inputs(name: str, spec: dict, *, start_time=golden.START):
    built = golden.make(**spec)
    opt = built["optimizer"]
    n = len(built["prices"])

    price_known = None
    if name in golden.PARTIAL_PRICE_SCENARIOS:
        price_known = golden.known_mask(n, int(n * 0.55))
    price_sigma = None
    if name in golden.RISK_SCENARIOS and price_known is not None:
        price_sigma = np.where(price_known, 0.0, 0.5)
    surplus = None
    if name in golden.PV_SCENARIOS:
        surplus = golden.pv_surplus_for(n, built["solar"])
    ext = None
    if name in golden.EXTERNAL_HEAT_SCENARIOS:
        ext = golden.external_heat_for(n)
    caps = None
    if name in golden.CAP_SCENARIOS:
        caps = np.full(n, opt.model.params.max_electrical_power * 0.6)
    if name in golden.ENVELOPE_CAP_SCENARIOS:
        p_max = opt.model.params.max_electrical_power
        caps = np.clip(p_max * np.linspace(1.0, 0.6, n), 0.6 * p_max, p_max)
    rain = np.asarray(built["rain"], dtype=float)
    if name in golden.SNOW_SCENARIOS:
        liquid = np.where(np.arange(n) < n // 2, 0.0, 1.0)
        rain = rain * liquid
    margins = None
    floors = None
    if name in golden.MARGIN_SCENARIOS:
        margins = np.minimum(0.1 + np.arange(n) * (0.7 / max(n - 1, 1)), 0.8)
        floors = np.full(n, 18.5)

    si = solve_inputs(
        initial_state=built["state"],
        prices=built["prices"],
        outdoor_temps=built["outdoor"],
        wind_speeds=built["wind"],
        precipitation=rain,
        solar_radiation=built["solar"],
        start_time=start_time,
        price_known=price_known,
        pv_surplus=surplus,
        external_heat_kw=ext,
        price_sigma=price_sigma,
        power_caps_extra=caps,
        min_temp_margins=margins,
        min_temp_floors=floors,
    )
    return built, si, {
        "price_known": price_known,
        "price_sigma": price_sigma,
        "surplus": surplus,
        "ext": ext,
        "caps": caps,
        "margins": margins,
        "floors": floors,
        "rain": rain,
    }


def _end_state_from_res(r, outdoor_last: float, base_st: ThermalState, hours: int) -> ThermalState:
    return ThermalState(
        room_temperature=float(r.room_temp_trajectory[-1]),
        slab_temperature=float(r.slab_temp_trajectory[-1]),
        outdoor_temperature=outdoor_last,
        upper_floor_temperature=float(r.upper_temp_trajectory[-1]) if r.upper_temp_trajectory else float(r.room_temp_trajectory[-1]),
        lower_floor_temperature=float(r.lower_temp_trajectory[-1]) if r.lower_temp_trajectory else float(r.room_temp_trajectory[-1]),
        dhw_temperature=float(r.dhw_temp_trajectory[-1]) if r.dhw_temp_trajectory else base_st.dhw_temperature,
        dhw_hours_since_legionella=base_st.dhw_hours_since_legionella + hours,
        buffer_tank_temperature=float(r.buffer_temp_trajectory[-1]) if r.buffer_temp_trajectory else base_st.buffer_tank_temperature,
        wood_tank_temperature=float(r.wood_temp_trajectory[-1]) if r.wood_temp_trajectory else base_st.wood_tank_temperature,
    )


def _eval_tc(tc, st: ThermalState) -> float:
    return float(
        tc(
            np.array([st.room_temperature]),
            np.array([st.slab_temperature]),
            np.array([st.upper_floor_temperature]),
            np.array([st.lower_floor_temperature]),
            np.array([st.buffer_tank_temperature]),
        )
    )


def _eval_one(name: str) -> dict:
    spec = golden.SCENARIOS[name]
    built1, si1, extra1 = _build_golden_inputs(name, spec, start_time=golden.START)
    opt1: HeatPumpOptimizer = built1["optimizer"]
    h1 = _capture_horizon(opt1, si1)
    res1 = opt1.optimize(inputs=si1)
    dt = opt1.config.dt_hours
    n = len(built1["prices"])
    hours = int(round(n * dt))
    start2 = golden.START + timedelta(hours=hours)

    # opt1 now has _initial_buffer_temp set from window 1
    tc1, _ = opt1._terminal_cost(
        h1.prices, h1.outdoor_temps, h1.solar_gains, h1.humidity,
        opt_mod.end_price(h1.second_source, h1.source_cost), h1.room_heat_kw,
    )
    caps1 = opt1._settlement_caps(h1.outdoor_temps, humidity=h1.humidity, room_heat_kw=h1.room_heat_kw)

    x_opt = _end_state_from_res(res1, float(built1["outdoor"][-1]), built1["state"], hours)
    w1 = opt_mod.WeatherSeries.from_horizon(h1)
    _, x_base_raw = opt1._compute_baseline_power(w1, h1.initial_state, dt, h1.comfort_targets)
    x_ref = replace(
        x_base_raw,
        dhw_temperature=float(opt1.model.params.dhw_tank_setpoint) if opt1.model.params.dhw_enabled else x_opt.dhw_temperature,
        dhw_hours_since_legionella=built1["state"].dhw_hours_since_legionella + hours,
    )

    d_term_model = _eval_tc(tc1, x_opt) - _eval_tc(tc1, x_ref)
    temp_gap = max(
        abs(x_opt.room_temperature - x_ref.room_temperature),
        abs(x_opt.slab_temperature - x_ref.slab_temperature),
        abs(x_opt.upper_floor_temperature - x_ref.upper_floor_temperature),
        abs(x_opt.lower_floor_temperature - x_ref.lower_floor_temperature),
        abs(x_opt.buffer_tank_temperature - x_ref.buffer_tank_temperature),
    )
    perturbed_ref = False
    if abs(d_term_model) < 0.05 and temp_gap < 0.2:
        perturbed_ref = True
        x_ref = replace(
            x_ref,
            room_temperature=x_opt.room_temperature - 1.5,
            slab_temperature=x_opt.slab_temperature - 1.5,
            upper_floor_temperature=x_opt.upper_floor_temperature - 1.5,
            lower_floor_temperature=x_opt.lower_floor_temperature - 1.5,
            buffer_tank_temperature=max(25.0, x_opt.buffer_tank_temperature - 5.0),
        )
        d_term_model = _eval_tc(tc1, x_opt) - _eval_tc(tc1, x_ref)

    d_def_model = opt1._deferred_energy_cost(
        x_ref, x_opt, h1.money_prices, h1.outdoor_temps, caps=caps1, humidity=h1.humidity,
        source_price=opt_mod.end_price(h1.second_source, h1.source_cost),
    )

    # True next-window continuation [T, 2T]:
    # - Diurnal weather & prices continue smoothly from start2 = START + T
    # - Non-periodic ramps (snow liquid mask, envelope cap ramp, margins) continue from their T value
    built2, _, _ = _build_golden_inputs(name, spec, start_time=start2)
    opt2: HeatPumpOptimizer = built2["optimizer"]
    caps2 = None if extra1["caps"] is None else np.full(n, float(extra1["caps"][-1]))
    margins2 = None if extra1["margins"] is None else np.full(n, float(extra1["margins"][-1]))
    floors2 = extra1["floors"]
    rain2 = np.asarray(built1["rain"], dtype=float) if name in golden.SNOW_SCENARIOS else extra1["rain"]
    # Keep DHW initialized at dhw_setpoint (or x_opt.dhw_temperature) identically across both arms when
    # testing space/slab/buffer terminal credit, so DHW scheduling noise does not confound house term.
    common_dhw = x_opt.dhw_temperature
    ext2 = None if extra1["ext"] is None else np.zeros(n)

    def _solve_w2(init_st: ThermalState):
        st = replace(init_st, outdoor_temperature=float(built1["outdoor"][0]), dhw_temperature=common_dhw)
        si2 = solve_inputs(
            initial_state=st,
            prices=built1["prices"],
            outdoor_temps=built1["outdoor"],
            wind_speeds=built1["wind"],
            precipitation=rain2,
            solar_radiation=built1["solar"],
            start_time=start2,
            price_known=np.ones(n, dtype=bool) if extra1["price_known"] is not None else None,
            pv_surplus=extra1["surplus"],
            external_heat_kw=ext2,
            price_sigma=None,
            power_caps_extra=caps2,
            min_temp_margins=margins2,
            min_temp_floors=floors2,
        )
        h2 = _capture_horizon(opt2, si2)
        r2 = opt2.optimize(inputs=si2)
        _, obj2, _, _ = opt2._solve_objectives(h2)
        sc_list: list = []
        dhw2 = np.asarray(r2.dhw_power_schedule, dtype=float) if r2.dhw_power_schedule else None
        tot2 = float(obj2(np.asarray(r2.power_schedule, dtype=float), dhw2, None, None, sc_list))
        sc2 = sc_list[0]
        e2 = float(sc2.terms.get(("energy", ""), 0.0))
        g2 = float(sc2.terms.get(("grid", ""), 0.0))
        eh2 = float(sc2.terms.get(("end_heat", ""), 0.0))
        comf2 = tot2 - e2 - g2 - eh2
        return {
            "energy": e2,
            "grid": g2,
            "end_heat": eh2,
            "money": e2 + g2 + eh2,
            "money_no_end": e2 + g2,
            "comfort": comf2,
            "total": tot2,
            "pred_cost": float(r2.predicted_cost),
            "peak_cost": float(r2.peak_cost),
            "status": r2.status,
        }

    w2_opt = _solve_w2(x_opt)
    w2_ref = _solve_w2(x_ref)

    d_money = w2_opt["money"] - w2_ref["money"]
    d_money_no_end = w2_opt["money_no_end"] - w2_ref["money_no_end"]
    d_end2 = w2_opt["end_heat"] - w2_ref["end_heat"]
    d_comf = w2_opt["comfort"] - w2_ref["comfort"]
    d_total = w2_opt["total"] - w2_ref["total"]
    r_money = d_term_model / d_money if abs(d_money) > 1e-6 else None
    r_total = d_term_model / d_total if abs(d_total) > 1e-6 else None
    sign_ok_money = (abs(d_term_model) < 1e-6) or (abs(d_money) < 1e-6) or (d_term_model * d_money > 0.0)
    sign_ok_total = (abs(d_term_model) < 1e-6) or (abs(d_total) < 1e-6) or (d_term_model * d_total > 0.0)

    return {
        "cell": name,
        "is_c1": name in C1_CELLS,
        "perturbed_ref": perturbed_ref,
        "x_opt_room": round(x_opt.room_temperature, 3),
        "x_ref_room": round(x_ref.room_temperature, 3),
        "x_opt_slab": round(x_opt.slab_temperature, 3),
        "x_ref_slab": round(x_ref.slab_temperature, 3),
        "x_opt_buf": round(x_opt.buffer_tank_temperature, 3),
        "x_ref_buf": round(x_ref.buffer_tank_temperature, 3),
        "cap_buf": round(caps1["buffer"], 3),
        "d_term_model": round(d_term_model, 4),
        "d_def_model": round(d_def_model, 4),
        "d_money_true": round(d_money, 4),
        "d_money_no_end": round(d_money_no_end, 4),
        "d_end2_diff": round(d_end2, 4),
        "d_comf_true": round(d_comf, 4),
        "d_total_true": round(d_total, 4),
        "abs_over_credit_money": round(abs(d_term_model - d_money), 4),
        "r_money": round(r_money, 4) if r_money is not None and math.isfinite(r_money) else None,
        "r_total": round(r_total, 4) if r_total is not None and math.isfinite(r_total) else None,
        "sign_ok_money": bool(sign_ok_money),
        "sign_ok_total": bool(sign_ok_total),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", default="")
    parser.add_argument("--shard", default="")
    parser.add_argument("--out", default="")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    names = sorted(golden.SCENARIOS)
    if args.only:
        want = {s.strip() for s in args.only.split(",") if s.strip()}
        names = [n for n in names if n in want]
    elif args.shard:
        idx_s, tot_s = args.shard.split("/")
        idx, tot = int(idx_s), int(tot_s)
        names = [n for i, n in enumerate(names) if i % tot == idx]

    rows = []
    for name in names:
        row = _eval_one(name)
        rows.append(row)
        print("ROW " + json.dumps(row), flush=True)

    if args.out:
        out_path = args.out
        if not os.path.isabs(out_path):
            out_path = os.path.join(_TMP_ROOT, out_path)
        with open(out_path, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=2)

    sign_flips_m = [r["cell"] for r in rows if not r["sign_ok_money"] and abs(r["d_money_true"]) > 0.2 and abs(r["d_term_model"]) > 0.2]
    max_abs_m = max((r["abs_over_credit_money"] for r in rows), default=0.0)
    worst_cell = max(rows, key=lambda r: r["abs_over_credit_money"])["cell"] if rows else "none"

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT examined={len(rows)} cells")
    print(f"RESULT max_abs_diff_money={round(max_abs_m, 4)} currency")
    print(f"RESULT worst_cell_money={worst_cell} cell")
    print(f"RESULT sign_flips_money={len(sign_flips_m)} count")
    if sign_flips_m:
        print("SIGN_FLIPS:", sign_flips_m)
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
