"""D0.M4 & D0.M5 targeted deep mechanism probes for seat D0-s2-twin.

Measures: exact objective delta (SEK-eq) between shipped production solver and in-memory perturbations of (1) _derive_hold_schedule, (2) _descend continuation on two-zone DHW, (3) _RESOLVED_CANDIDATES / runs.BANDS on clamped and cycling solves, (4) _cap_tighten_starts multi-start and hold-after-repair order, and (5) D0.md step-4 plant invariants (manual-valve-buffer differs from plain; flow-setpoint-behind-valve leaves minimum level).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2-twin/m4_deep_audit.py --probe all --out $TMPDIR/d0_s2_deep.jsonl
Expected: emits per-probe gaps on winter profiles beside flat-price null controls; tolerance +/-0.01 SEK-eq.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux container (4 vCPU, 15 GiB RAM, Python 3.14, numpy 2.5.5, scipy 1.18.1, threads pinned to 1)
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
import json
import sys
import tempfile
from pathlib import Path
from typing import Any
from unittest import mock

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import numpy as np

from d0_s2_common import (
    PLANTS,
    TimingTracker,
    WINTER_PROFILES,
    build_coordinator_cell,
    build_grid_cell,
    comfort_violation,
)
from profiles import DT, solve_inputs
from heatpump_optimizer import optimizer as opt_mod, runs
from heatpump_optimizer.thermal_model import WeatherSeries


def _run_opt(built: dict[str, Any]):
    kw = dict(
        initial_state=built["state"],
        prices=built["prices"],
        outdoor_temps=built["outdoor"],
        wind_speeds=built["wind"],
        precipitation=built["rain"],
        solar_radiation=built["solar"],
        start_time=built["start"],
    )
    if "price_known" in built:
        kw["price_known"] = built["price_known"]
    if "pv_surplus" in built:
        kw["pv_surplus"] = built["pv_surplus"]
    return built["optimizer"].optimize(inputs=solve_inputs(**kw))


def _alt_hold_schedule(variant: str, opt, power, prices, temp_min_bounds):
    n = len(power)
    if n == 0 or len(prices) != n:
        return None
    p = opt.model.params
    default_target = float(p.mixing_valve_target or p.comfort_ceiling)
    floors = np.asarray(temp_min_bounds, dtype=float)
    if floors.ndim > 1:
        floors = floors.max(axis=0)
    p25, p40, p75, p85 = np.percentile(prices, [25, 40, 75, 85])
    targets = np.full(n, default_target, dtype=float)
    if variant == "all_floor":
        return floors.copy()
    if variant == "below_p85":
        targets[prices < p85] = floors[prices < p85]
        return targets
    if variant == "below_p75":
        targets[prices < p75] = floors[prices < p75]
        return targets
    if variant == "below_p50":
        p50 = float(np.percentile(prices, 50))
        targets[prices < p50] = floors[prices < p50]
        return targets
    if variant == "charge_015":
        if p85 <= p25 * 1.05:
            return None
        p_max = p.max_electrical_power
        expensive = prices >= p85
        charging = (power > 0.15 * p_max) & (prices <= p40)
        if not bool(expensive.any()) or not bool(charging.any()):
            return None
        after = np.maximum.accumulate(charging)
        before = np.maximum.accumulate(expensive[::-1])[::-1]
        hold = after & before & ~charging & ~expensive
        if not bool(hold.any()):
            return None
        targets[hold] = floors[hold]
        return targets
    if variant == "low_target_const":
        return np.full(n, float(opt.config.target_temp), dtype=float)
    if variant == "charge_hold_too":
        if p85 <= p25 * 1.05:
            return None
        p_max = p.max_electrical_power
        expensive = prices >= p85
        charging = (power > 0.25 * p_max) & (prices <= p40)
        if not bool(expensive.any()) or not bool(charging.any()):
            return None
        after = np.maximum.accumulate(charging)
        before = np.maximum.accumulate(expensive[::-1])[::-1]
        hold = after & before & ~expensive
        targets[hold] = floors[hold]
        return targets
    return None


def probe_valve_hold(profiles, weathers, topos, dhw_modes, plants, fh=None) -> list[dict[str, Any]]:
    """Compare production _derive_hold_schedule against alternative valve schedules."""
    rows = []
    variants = ("below_p85", "below_p75", "below_p50", "all_floor", "charge_015", "charge_hold_too", "low_target_const")
    for prof in profiles:
        for weath in weathers:
            for tz in topos:
                for dhw_m in dhw_modes:
                    for pl in plants:
                        if pl not in ("valve-storage", "flow-setpoint-behind-valve"):
                            continue
                        built = build_grid_cell(prof, weath, tz, dhw_m, pl, 24, settled=True)
                        r_prod = _run_opt(built)
                        best_var = "prod"
                        best_obj = float(r_prod.objective_value)
                        best_cost = float(r_prod.predicted_cost)
                        best_vt_active = len(r_prod.valve_target_schedule) > 0
                        w = WeatherSeries(outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
                                          precipitation=built["rain"], solar_radiation=built["solar"])
                        dt = built["opt_cfg"].dt_hours
                        lo_b = np.array([built["opt_cfg"].get_temp_bounds((i * dt) % 24, built["start"])[0] for i in range(len(built["prices"]))])
                        hi_b = np.array([built["opt_cfg"].get_temp_bounds((i * dt) % 24, built["start"])[1] for i in range(len(built["prices"]))])
                        vt_p = np.asarray(r_prod.valve_target_schedule, dtype=float) if r_prod.valve_target_schedule else None
                        pb, pa = comfort_violation(built["model"], built["state"], np.asarray(r_prod.power_schedule), w, dt, lo_b, hi_b, vt_p)
                        for v in variants:
                            def _alt(self_opt, power, prices, temp_min_bounds, _v=v):
                                return _alt_hold_schedule(_v, self_opt, power, prices, temp_min_bounds)
                            with mock.patch.object(opt_mod.HeatPumpOptimizer, "_derive_hold_schedule", _alt):
                                r_v = _run_opt(built)
                            ov = float(r_v.objective_value)
                            if ov < best_obj - 1e-4:
                                vt_v = np.asarray(r_v.valve_target_schedule, dtype=float) if r_v.valve_target_schedule else None
                                cb, ca = comfort_violation(built["model"], built["state"], np.asarray(r_v.power_schedule), w, dt, lo_b, hi_b, vt_v)
                                if cb <= pb + 1e-5 and ca <= pa + 1e-5:
                                    best_obj = ov
                                    best_var = v
                                    best_cost = float(r_v.predicted_cost)
                        gap = float(r_prod.objective_value) - best_obj
                        rec = {
                            "probe": "valve_hold",
                            "cell_id": f"{prof}/{weath}/{tz}/{dhw_m}/{pl}/24h",
                            "profile": prof,
                            "plant": pl,
                            "topology": tz,
                            "dhw": dhw_m == "dhw",
                            "prod_vt_adopted": best_vt_active,
                            "prod_obj": round(float(r_prod.objective_value), 6),
                            "prod_cost": round(float(r_prod.predicted_cost), 6),
                            "best_variant": best_var,
                            "best_obj": round(best_obj, 6),
                            "best_cost": round(best_cost, 6),
                            "gap_obj": round(gap, 6),
                            "gap_pct": round(100.0 * gap / max(abs(float(r_prod.objective_value)), 1e-9), 4),
                            "is_flat": prof == "flat",
                        }
                        rows.append(rec)
                        if fh is not None:
                            fh.write(json.dumps(rec) + "\n")
                            fh.flush()
                        print(f"  [valve_hold] {rec['cell_id']} vt={best_vt_active} gap={rec['gap_obj']:.4f} ({rec['gap_pct']:.2f}%) best={best_var}", flush=True)
    return rows


def probe_dhw_continuation(profiles, weathers, plants, fh=None) -> list[dict[str, Any]]:
    """Test whether adding _with_continuation to _descend improves two-zone DHW solves."""
    rows = []
    from functools import partial

    def descend_with_cont(opt, scope, starts, dhw_plan, descent):
        bounds, objective, objective_batch, _ = scope
        pair = opt_mod._descent_pair(opt, objective, objective_batch, descent)
        free_batch = partial(pair[1], held=False)
        def move_cont(cands, maxiter):
            if not opt.model.params.several_zones:
                return cands
            opt._breach_width_k = opt_mod._CONTINUATION_WIDTH_K
            try:
                moved = [
                    np.asarray(opt_mod._lbfgsb_run(pair[0], free_batch, s, bounds, (dhw_plan,), maxiter).x, dtype=float)
                    for s in cands
                ]
            finally:
                opt._breach_width_k = 0.0
            kept = sorted(moved, key=lambda x: float(pair[0](x, dhw_plan)))[: opt_mod._CONTINUATION_KEPT]
            return [*cands, *kept]
        return opt_mod._multi_start_minimize(
            pair[0], starts, bounds, args=(dhw_plan,), maxiter=300,
            batch_objective=pair[1], free_batch=free_batch, move_starts=move_cont,
        )

    for prof in profiles:
        for weath in weathers:
            for pl in plants:
                built = build_grid_cell(prof, weath, "two-zone", "dhw", pl, 24, settled=True)
                r_prod = _run_opt(built)
                with mock.patch.object(opt_mod, "_descend", descend_with_cont):
                    r_cont = _run_opt(built)
                gap = float(r_prod.objective_value) - float(r_cont.objective_value)
                rec = {
                    "probe": "dhw_two_zone_continuation",
                    "cell_id": f"{prof}/{weath}/two-zone/dhw/{pl}/24h",
                    "profile": prof,
                    "plant": pl,
                    "prod_obj": round(float(r_prod.objective_value), 6),
                    "cont_obj": round(float(r_cont.objective_value), 6),
                    "prod_cost": round(float(r_prod.predicted_cost), 6),
                    "cont_cost": round(float(r_cont.predicted_cost), 6),
                    "gap_obj": round(gap, 6),
                    "gap_pct": round(100.0 * gap / max(abs(float(r_prod.objective_value)), 1e-9), 4),
                    "is_flat": prof == "flat",
                }
                rows.append(rec)
                if fh is not None:
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                print(f"  [dhw_cont] {rec['cell_id']} gap={rec['gap_obj']:.4f} ({rec['gap_pct']:.2f}%)", flush=True)
    return rows


def probe_commit_runs(profiles, weathers, topos, dhw_modes, fh=None) -> list[dict[str, Any]]:
    """Test whether expanding _RESOLVED_CANDIDATES (2->32) and runs.BANDS beats production."""
    rows = []
    targets = []
    for prof in profiles:
        for weath in weathers:
            for tz in topos:
                for dhw_m in dhw_modes:
                    targets.append(("grid", f"{prof}/{weath}/{tz}/{dhw_m}/flow-setpoint-behind-valve/24h", (prof, weath, tz, dhw_m, "flow-setpoint-behind-valve", 24)))
        targets.append(("coord", f"coord/coord_all_features/{prof}", ("coord_all_features", prof)))

    for kind, cid, sp in targets:
        built = build_grid_cell(*sp, settled=True) if kind == "grid" else build_coordinator_cell(*sp)
        r_prod = _run_opt(built)
        with mock.patch.object(opt_mod, "_RESOLVED_CANDIDATES", 32):
            r_all_res = _run_opt(built)
        with mock.patch.object(opt_mod, "_RESOLVED_CANDIDATES", 32), mock.patch.object(runs, "BANDS", (1, 2, 4, 6, 12, 24, 48)):
            r_bands = _run_opt(built)
        g_res = float(r_prod.objective_value) - float(r_all_res.objective_value)
        g_bands = float(r_prod.objective_value) - float(r_bands.objective_value)
        rec = {
            "probe": "commit_runs",
            "cell_id": cid,
            "is_flat": cid.startswith("flat/") or cid.endswith("/flat"),
            "prod_obj": round(float(r_prod.objective_value), 6),
            "all_resolved_obj": round(float(r_all_res.objective_value), 6),
            "expanded_bands_obj": round(float(r_bands.objective_value), 6),
            "gap_all_resolved": round(g_res, 6),
            "gap_bands": round(g_bands, 6),
            "gap_best_pct": round(100.0 * max(g_res, g_bands) / max(abs(float(r_prod.objective_value)), 1e-9), 4),
            "prod_starts": int(r_prod.compressor_starts),
            "bands_starts": int(r_bands.compressor_starts),
        }
        rows.append(rec)
        if fh is not None:
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
        print(f"  [commit_runs] {cid} g_res={rec['gap_all_resolved']:.4f} g_bands={rec['gap_bands']:.4f}", flush=True)
    return rows


def probe_cap_repair_starts(profiles, weathers, topos, plants, fh=None) -> list[dict[str, Any]]:
    """Test whether _repair_throttled_buffer_caps loses basins via 2-start _cap_tighten_starts."""
    rows = []
    orig_starts = opt_mod._cap_tighten_starts

    def richer_cap_starts(prev, power_caps, prices, dt, p_max):
        base = list(orig_starts(prev, power_caps, prices, dt, p_max))
        e_cap = float(np.sum(power_caps) * dt)
        e_prev = float(np.sum(np.minimum(prev, power_caps)) * dt)
        base.append(np.zeros_like(power_caps))
        base.append(power_caps * 0.5)
        for frac in (0.20, 0.35, 0.60, 0.85):
            base.append(np.minimum(opt_mod._price_ranked_start(prices, e_cap * frac, p_max, dt), power_caps))
        for frac in (0.20, 0.35):
            base.append(np.minimum(opt_mod._price_ranked_start(prices, e_prev * frac, p_max, dt), power_caps))
        return tuple(opt_mod._unique_starts(base))

    for prof in profiles:
        for weath in weathers:
            for tz in topos:
                for pl in plants:
                    if pl not in ("manual-valve-buffer", "valve-storage", "flow-setpoint-behind-valve", "wood"):
                        continue
                    built = build_grid_cell(prof, weath, tz, "no-dhw", pl, 24, settled=True)
                    called = [0]
                    def _spy(*a, **kw):
                        called[0] += 1
                        return orig_starts(*a, **kw)
                    with mock.patch.object(opt_mod, "_cap_tighten_starts", _spy):
                        r_prod = _run_opt(built)
                    if called[0] == 0:
                        rec = {
                            "probe": "cap_repair_starts",
                            "cell_id": f"{prof}/{weath}/{tz}/no-dhw/{pl}/24h",
                            "repair_triggered": False,
                            "is_flat": prof == "flat",
                            "gap_obj": 0.0,
                        }
                    else:
                        with mock.patch.object(opt_mod, "_cap_tighten_starts", richer_cap_starts):
                            r_rich = _run_opt(built)
                        gap = float(r_prod.objective_value) - float(r_rich.objective_value)
                        rec = {
                            "probe": "cap_repair_starts",
                            "cell_id": f"{prof}/{weath}/{tz}/no-dhw/{pl}/24h",
                            "repair_triggered": True,
                            "repair_calls": called[0],
                            "is_flat": prof == "flat",
                            "prod_obj": round(float(r_prod.objective_value), 6),
                            "rich_obj": round(float(r_rich.objective_value), 6),
                            "gap_obj": round(gap, 6),
                            "gap_pct": round(100.0 * gap / max(abs(float(r_prod.objective_value)), 1e-9), 4),
                        }
                    rows.append(rec)
                    if fh is not None:
                        fh.write(json.dumps(rec) + "\n")
                        fh.flush()
                    print(f"  [cap_repair] {rec['cell_id']} trig={rec['repair_triggered']} gap={rec['gap_obj']:.4f}", flush=True)
    return rows


def probe_plant_invariants() -> list[dict[str, Any]]:
    """D0.md step 4 plant checks: manual-valve-buffer != plain, flow-setpoint leaves min level."""
    rows = []
    for prof in (*WINTER_PROFILES, "flat"):
        for weath in ("winter_cold", "winter_mild", "shoulder"):
            for tz in ("single-zone", "two-zone"):
                b_plain = build_grid_cell(prof, weath, tz, "no-dhw", "plain", 24, settled=True)
                b_mv = build_grid_cell(prof, weath, tz, "no-dhw", "manual-valve-buffer", 24, settled=True)
                b_fs = build_grid_cell(prof, weath, tz, "no-dhw", "flow-setpoint-behind-valve", 24, settled=True)
                rp = _run_opt(b_plain)
                rm = _run_opt(b_mv)
                rf = _run_opt(b_fs)
                mv_diff = float(np.max(np.abs(np.asarray(rm.power_schedule) - np.asarray(rp.power_schedule))))
                fs_pw = np.asarray(rf.power_schedule, dtype=float)
                p_min = float(b_fs["params"].min_electrical_power)
                fs_above_min = int(np.sum(fs_pw > p_min + 0.05))
                rows.append({
                    "probe": "plant_invariants",
                    "cell_id": f"{prof}/{weath}/{tz}/no-dhw/24h",
                    "is_flat": prof == "flat",
                    "mv_diff_from_plain_kw": round(mv_diff, 5),
                    "mv_differs_from_plain": mv_diff > 1e-3,
                    "fs_steps_above_min": fs_above_min,
                    "fs_max_kw": round(float(np.max(fs_pw)), 4),
                    "fs_leaves_min": fs_above_min > 0,
                })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", choices=("valve_hold", "dhw_cont", "commit_runs", "cap_repair", "invariants", "all"), default="all")
    ap.add_argument("--profiles", default=",".join((*WINTER_PROFILES, "flat")))
    ap.add_argument("--weathers", default="winter_cold,winter_mild,shoulder")
    ap.add_argument("--topos", default="single-zone,two-zone")
    ap.add_argument("--dhw", default="no-dhw,dhw")
    ap.add_argument("--plants", default=",".join(PLANTS))
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    profiles = [x for x in args.profiles.split(",") if x]
    weathers = [x for x in args.weathers.split(",") if x]
    topos = [x for x in args.topos.split(",") if x]
    dhw_modes = [x for x in args.dhw.split(",") if x]
    plants = [x for x in args.plants.split(",") if x]
    out_path = Path(args.out) if args.out else Path(tempfile.mkdtemp(prefix="d0_s2_deep_")) / "deep.jsonl"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tt = TimingTracker()

    with out_path.open("w", encoding="utf-8") as fh:
        if args.probe in ("invariants", "all"):
            r = probe_plant_invariants()
            for row in r:
                fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(f"RESULT invariants_cells={len(r)} count", flush=True)
            print(f"RESULT mv_same_as_plain={sum(1 for x in r if not x['mv_differs_from_plain'])} count", flush=True)
            print(f"RESULT fs_never_leaves_min_nonflat={sum(1 for x in r if not x['is_flat'] and not x['fs_leaves_min'])} count", flush=True)
        if args.probe in ("valve_hold", "all"):
            r = probe_valve_hold(profiles, weathers, topos, dhw_modes, plants, fh=fh)
            nf = [x for x in r if not x["is_flat"]]
            fl = [x for x in r if x["is_flat"]]
            mx = max(nf, key=lambda x: x["gap_obj"]) if nf else {"gap_obj": 0.0, "gap_pct": 0.0, "cell_id": "none"}
            print(f"RESULT valve_hold_cells={len(r)} count", flush=True)
            print(f"RESULT valve_hold_nonflat_gt_0_1={sum(1 for x in nf if x['gap_obj'] > 0.1)} count", flush=True)
            print(f"RESULT valve_hold_flat_gt_0_1={sum(1 for x in fl if x['gap_obj'] > 0.1)} count", flush=True)
            print(f"RESULT valve_hold_max_gap_obj={mx['gap_obj']:.4f} sek_eq", flush=True)
            print(f"RESULT valve_hold_max_gap_cell={mx['cell_id']} cell", flush=True)
        if args.probe in ("dhw_cont", "all"):
            r = probe_dhw_continuation(profiles, weathers, plants, fh=fh)
            nf = [x for x in r if not x["is_flat"]]
            fl = [x for x in r if x["is_flat"]]
            mx = max(nf, key=lambda x: x["gap_obj"]) if nf else {"gap_obj": 0.0, "gap_pct": 0.0, "cell_id": "none"}
            print(f"RESULT dhw_cont_cells={len(r)} count", flush=True)
            print(f"RESULT dhw_cont_nonflat_gt_0_1={sum(1 for x in nf if x['gap_obj'] > 0.1)} count", flush=True)
            print(f"RESULT dhw_cont_flat_gt_0_1={sum(1 for x in fl if x['gap_obj'] > 0.1)} count", flush=True)
            print(f"RESULT dhw_cont_max_gap_obj={mx['gap_obj']:.4f} sek_eq", flush=True)
            print(f"RESULT dhw_cont_max_gap_cell={mx['cell_id']} cell", flush=True)
        if args.probe in ("commit_runs", "all"):
            r = probe_commit_runs(profiles, weathers, topos, dhw_modes, fh=fh)
            nf = [x for x in r if not x["is_flat"]]
            fl = [x for x in r if x["is_flat"]]
            mx = max(nf, key=lambda x: max(x["gap_all_resolved"], x["gap_bands"])) if nf else {"gap_all_resolved": 0.0, "gap_bands": 0.0, "cell_id": "none"}
            print(f"RESULT commit_runs_cells={len(r)} count", flush=True)
            print(f"RESULT commit_runs_res_gt_0_05={sum(1 for x in nf if x['gap_all_resolved'] > 0.05)} count", flush=True)
            print(f"RESULT commit_runs_bands_gt_0_05={sum(1 for x in nf if x['gap_bands'] > 0.05)} count", flush=True)
            print(f"RESULT commit_runs_flat_gt_0_05={sum(1 for x in fl if max(x['gap_all_resolved'], x['gap_bands']) > 0.05)} count", flush=True)
            print(f"RESULT commit_runs_max_gap_obj={max(mx['gap_all_resolved'], mx['gap_bands']):.4f} sek_eq", flush=True)
            print(f"RESULT commit_runs_max_gap_cell={mx['cell_id']} cell", flush=True)
        if args.probe in ("cap_repair", "all"):
            r = probe_cap_repair_starts(profiles, weathers, topos, plants, fh=fh)
            trig = [x for x in r if x.get("repair_triggered")]
            nf = [x for x in trig if not x["is_flat"]]
            fl = [x for x in trig if x["is_flat"]]
            mx = max(nf, key=lambda x: x["gap_obj"]) if nf else {"gap_obj": 0.0, "gap_pct": 0.0, "cell_id": "none"}
            print(f"RESULT cap_repair_cells={len(r)} count", flush=True)
            print(f"RESULT cap_repair_triggered={len(trig)} count", flush=True)
            print(f"RESULT cap_repair_nonflat_gt_0_05={sum(1 for x in nf if x['gap_obj'] > 0.05)} count", flush=True)
            print(f"RESULT cap_repair_flat_gt_0_05={sum(1 for x in fl if x['gap_obj'] > 0.05)} count", flush=True)
            print(f"RESULT cap_repair_max_gap_obj={mx['gap_obj']:.4f} sek_eq", flush=True)
            print(f"RESULT cap_repair_max_gap_cell={mx['cell_id']} cell", flush=True)

    print(f"RESULT out_path={out_path} path", flush=True)
    tt.emit()


if __name__ == "__main__":
    main()
