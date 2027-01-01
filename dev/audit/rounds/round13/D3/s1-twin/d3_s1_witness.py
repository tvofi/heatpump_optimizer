#!/usr/bin/env python3
# Metric: Direct behavioral contract violation counts for surviving D3-s1 mutants under baseline vs mutated source
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1-twin/d3_s1_witness.py --case memo_eviction
# Expected: memo_eviction base evicted=88 len=512; --perturb evicted=0 len=600 (exact)
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64 4-vCPU container (Python 3.14.7)
# Perturbation: --perturb (applies the surviving single-line mutation in a private temp copy and re-executes the hooked symbol)
from __future__ import annotations

import argparse
import importlib.util
import os
import resource
import sys
import tempfile
import time
from pathlib import Path
from unittest import mock

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

ROOT = Path.cwd()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests" / "hastub") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests" / "hastub"))


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return -1


def _load_patched_module(rel_path: str, mod_name: str, line_no: int, old: str, new: str):
    """Load a mutated copy of a production module into a private module namespace without touching ROOT."""
    src_path = ROOT / rel_path
    lines = src_path.read_text(encoding="utf-8").splitlines(keepends=True)
    idx = line_no - 1
    nl = "\n" if lines[idx].endswith("\n") else ""
    body = lines[idx][:-1] if nl else lines[idx]
    if body != old:
        raise ValueError(f"{rel_path}:{line_no} mismatch: {body!r} != {old!r}")
    lines[idx] = new + nl
    tmpdir = Path(tempfile.mkdtemp(prefix="d3-witness-"))
    pkg_mod_path = tmpdir / Path(rel_path).name
    pkg_mod_path.write_text("".join(lines), encoding="utf-8")
    # Compile/exec inside the real package namespace so relative imports resolve cleanly.
    spec = importlib.util.spec_from_file_location(mod_name, pkg_mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    mod.__package__ = "custom_components.heatpump_optimizer"
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod, tmpdir


def _cleanup(tmpdir: Path | None) -> None:
    if tmpdir is not None:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)


def run_memo_eviction(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_perturbed",
            1459,
            "        if len(memo) > _EVAL_MEMO_MAX_ENTRIES:",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        memo: dict[bytes, object] = {}
        bounds = [(0.0, 5.0), (0.0, 5.0)]
        def _dummy_batch(x_mat: np.ndarray) -> np.ndarray:
            return np.sum(x_mat * x_mat, axis=1)
        fn = mod._memoized_value_and_gradient(_dummy_batch, bounds, 1e-4, memo)
        n_calls = 600
        for i in range(n_calls):
            fn(np.array([i * 0.005, i * 0.003], dtype=float))
        max_e = int(mod._EVAL_MEMO_MAX_ENTRIES)
        return {
            "memo_len_after_600": len(memo),
            "evicted_entries": n_calls - len(memo),
            "excess_over_cap": max(0, len(memo) - max_e),
            "cap": max_e,
        }
    finally:
        _cleanup(tmpdir)


def run_memo_hit_bypass(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_hit_perturbed",
            1454,
            "        if hit is not None:",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        memo: dict[bytes, object] = {}
        bounds = [(0.0, 5.0), (0.0, 5.0)]
        calls = 0
        def _dummy_batch(x_mat: np.ndarray) -> np.ndarray:
            nonlocal calls
            calls += 1
            return np.sum(x_mat * x_mat, axis=1)
        fn = mod._memoized_value_and_gradient(_dummy_batch, bounds, 1e-4, memo)
        x = np.array([1.2, 2.3], dtype=float)
        fn(x)
        fn(x)
        fn(x)
        return {"batch_eval_calls_for_3_identical_x": calls}
    finally:
        _cleanup(tmpdir)


def run_one_state_deg_cap(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/sysid.py",
            "hpo_sysid_deg_perturbed",
            1125,
            "    if beta2 <= 1e-12:",
            "    if False:",
        )
    else:
        from custom_components.heatpump_optimizer import sysid as mod
    try:
        sol = np.array([0.05, 0.0, 0.0, 0.0])
        gram = np.eye(4)
        col_scale = np.ones(4)
        design = np.ones((10, 4))
        try:
            val = mod._one_state_ua_halfwidth(sol, gram, col_scale, 0.1, design)
            zero_div = 0
            is_inf = int(np.isinf(val))
        except ZeroDivisionError:
            zero_div = 1
            is_inf = 0
        # Also test beta2 = 1e-13 (just above zero, below 1e-12 guard)
        sol_tiny = np.array([0.05, 1e-13, 0.0, 0.0])
        val_tiny = mod._one_state_ua_halfwidth(sol_tiny, gram, col_scale, 0.1, design)
        return {
            "zero_div_at_beta2_0": zero_div,
            "returned_inf_at_beta2_0": is_inf,
            "finite_garbage_at_beta2_1e_13": int(np.isfinite(val_tiny)),
        }
    finally:
        _cleanup(tmpdir)


def run_one_state_neg_var(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/sysid.py",
            "hpo_sysid_var_perturbed",
            1137,
            "    if not np.isfinite(var_ua) or var_ua < 0.0:",
            "    if False:",
        )
    else:
        from custom_components.heatpump_optimizer import sysid as mod
    try:
        sol = np.array([0.05, 0.1, 0.0, 0.0])
        gram = np.diag([-1.0, -1.0, 1.0, 1.0])
        col_scale = np.ones(4)
        design = np.ones((10, 4))
        val = mod._one_state_ua_halfwidth(sol, gram, col_scale, 0.1, design)
        return {
            "returned_nan": int(np.isnan(val)),
            "returned_inf": int(np.isinf(val)),
        }
    finally:
        _cleanup(tmpdir)


def run_ridged_nonfinite(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/sysid.py",
            "hpo_sysid_ridge_perturbed",
            1061,
            "        if not bool(np.all(np.isfinite(e))):",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import sysid as mod
    try:
        def _bad_error(_x: np.ndarray) -> np.ndarray:
            return np.array([0.1, float("nan"), 0.2])
        r = mod._ridged(_bad_error, 0.5, 0.2)(np.array([0.0, 0.0, 0.5]))
        return {
            "nonfinite_elements": int(np.sum(~np.isfinite(r))),
            "sentinel_elements": int(np.sum(r == 1e12)),
        }
    finally:
        _cleanup(tmpdir)


def run_bucket_index_ret_del(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/defrost.py",
            "hpo_defrost_perturbed",
            157,
            "    return len(edges) - 2 if value >= edges[-1] else 0",
            "    pass",
        )
    else:
        from custom_components.heatpump_optimizer import defrost as mod
    try:
        out = mod._bucket_index(100.0, (-10.0, 0.0, 10.0))
        return {"returned_none_oob": int(out is None)}
    finally:
        _cleanup(tmpdir)



def run_partload_clamp_0d_1d(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/thermal_model.py",
            "hpo_tm_partload_perturbed",
            2344,
            "    x = (0.0 if x < 0.0 else (1.0 if x > 1.0 else x)) if type(x) in (int, float) else (min(max(float(x), 0.0), 1.0) if np.ndim(x) == 0 else np.clip(x, 0.0, 1.0))",
            "    x = (0.0 if x < 0.0 else (1.0 if x > 1.0 else x)) if type(x) in (int, float) else (min(max(float(x), 0.0), 1.0) if np.ndim(x) == 0 else (x))",
        )
    else:
        from custom_components.heatpump_optimizer import thermal_model as mod
    try:
        params = mod.ThermalParameters(cop_partload_derate=0.2, min_electrical_power=0.0, max_electrical_power=4.0)
        vals = mod.partload_factor(params, np.array([-1.0, 0.0, 2.0, 4.0, 8.0]))
        oob = int(np.sum((vals < 0.8 - 1e-12) | (vals > 1.0 + 1e-12)))
        return {"out_of_range_count": oob, "val_neg1": round(float(vals[0]), 4), "val_8": round(float(vals[-1]), 4)}
    finally:
        _cleanup(tmpdir)


def run_upper_slab_write_guard(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/thermal_model.py",
            "hpo_tm_uslab_perturbed",
            3630,
            "            if upper_slab is not None:",
            "            if False:",
        )
    else:
        from custom_components.heatpump_optimizer import thermal_model as mod
    try:
        params = mod.ThermalParameters.from_config({
            "two_zone_mode": "on",
            "upper_floor_emitter": "floor",
            "lower_floor_emitter": "floor",
            "topology_layout": "single_tank_valve",
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 200.0,
        })
        from dataclasses import replace as _dc_replace
        params = _dc_replace(params, dhw_enabled=True, dhw_tank_volume=200.0, dhw_charge_below=1.0)
        m = mod.ThermalModel(params)
        st = mod.ThermalState(
            room_temperature=20.0,
            upper_floor_temperature=20.5,
            lower_floor_temperature=19.5,
            slab_temperature=22.0,
            upper_slab_temperature=23.0,
            outdoor_temperature=-5.0,
            dhw_temperature=50.0,
        )
        w = mod.WeatherSeries(outdoor_temps=np.array([-5.0, -5.0]))
        tr = m.simulate_trajectory_with_dhw(
            initial_state=st,
            space_power_schedule=np.array([3.0, 2.0]),
            dhw_power_schedule=np.array([1.0, 1.0]),
            weather=w,
            dhw_draw_rates=np.array([0.0, 0.0]),
            dt_hours=0.25,
        )
        last = float(tr.upper_slab[-1]) if tr.upper_slab is not None else -1.0
        return {"upper_slab_frozen_at_init": int(abs(last - 23.0) < 1e-12), "upper_slab_last_c": round(last, 4)}
    finally:
        _cleanup(tmpdir)


def run_better_arrived_ref_tie(perturb: bool) -> dict[str, int | float | str]:
    from types import SimpleNamespace
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_better_perturbed",
            1950,
            "    if abs(ref_right - ref_left) > 1e-9:",
            "    if False:",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        p_better_obj_worse_ref = SimpleNamespace(status="optimal", objective_value=8.0, dhw_breach_cost=0.0)
        p_worse_obj_better_ref = SimpleNamespace(status="optimal", objective_value=10.0, dhw_breach_cost=0.0)
        chosen = mod._better_arrived(p_better_obj_worse_ref, p_worse_obj_better_ref, 5.0, 0.0)
        return {"picked_worse_refused_kwh": int(chosen is p_better_obj_worse_ref)}
    finally:
        _cleanup(tmpdir)


def run_arm_state_return(perturb: bool) -> dict[str, int | float | str]:
    from types import SimpleNamespace
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_arm_perturbed",
            1753,
            "    return opt._space_avail, opt._dhw_requirement",
            "    pass",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        opt = SimpleNamespace(_space_avail="avail", _dhw_requirement="req")
        out = mod._arm_state(opt)
        return {"returned_none": int(out is None)}
    finally:
        _cleanup(tmpdir)


def run_self_priced_descent_boolop(perturb: bool) -> dict[str, int | float | str]:
    from types import SimpleNamespace
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_spd_perturbed",
            1854,
            "    if _failed(kept.plan[2]) and not _failed(plan[2]):",
            "    if _failed(kept.plan[2]) or not _failed(plan[2]):",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        opt = SimpleNamespace(_space_avail="a", _dhw_requirement="r", config=SimpleNamespace(duty_switch_stop_probability=0.0))
        called_avoid = 0
        def _fake_rounds(*_a, **_kw):
            return SimpleNamespace(plan=(np.zeros(2), np.zeros(2), "failed (rounds)"), walked=(None, np.zeros(2), np.zeros(2)))
        def _fake_avoid(*_a, **_kw):
            nonlocal called_avoid
            called_avoid += 1
            return (np.zeros(2), np.zeros(2), "failed (avoid)")
        planner = SimpleNamespace(_dhw_coil_wood_forecast=lambda *_a, **_kw: None)
        with (
            mock.patch.object(mod, "_self_priced_rounds", _fake_rounds),
            mock.patch.object(mod, "_avoid_priced_switches", _fake_avoid),
            mock.patch.object(mod, "_walk_inputs", lambda *_a, **_kw: (np.zeros(2), np.zeros(2), np.zeros(2))),
        ):
            try:
                mod._self_priced_descent(opt, SimpleNamespace(), planner, lambda *a: None, lambda *a: 0.0, 3.0, (np.ones(2), np.zeros(2), "failed (entry)"))
            except AssertionError:
                pass
        return {"skipped_avoid_when_entry_failed": int(called_avoid == 0)}
    finally:
        _cleanup(tmpdir)


def run_memo_wrapper_return(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_mwrap_perturbed",
            1463,
            "    return fun",
            "    pass",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        fn = mod._memoized_value_and_gradient(lambda x: np.sum(x * x, axis=1), [(0.0, 1.0)], 1e-4, {})
        return {"returned_none": int(fn is None)}
    finally:
        _cleanup(tmpdir)


def run_peak_charge_k_clamp(perturb: bool) -> dict[str, int | float | str]:
    from types import SimpleNamespace
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/tariff.py",
            "hpo_tariff_k_perturbed",
            1153,
            "    k = max(1, min(int(bill.peaks_averaged), excess.size))",
            "    k = (1)",
        )
    else:
        from custom_components.heatpump_optimizer import tariff as mod
    try:
        bill = SimpleNamespace(price_per_kw=100.0, peaks_averaged=3, distinct_days=False, window_days=None, window_minutes=60)
        excess = np.array([10.0, 8.0, 6.0, 1.0])
        with mock.patch.object(mod, "_peak_excess", lambda *_a, **_kw: excess):
            got = float(mod._peak_charge(excess, np.zeros(4), bill, mod._exact_topk_sum, 0.0))
        return {"peak_charge_value": round(got, 4), "differs_from_top3_sum": int(abs(got - 2400.0) > 1e-6)}
    finally:
        _cleanup(tmpdir)


def run_smooth_topk_k_clamp(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/tariff.py",
            "hpo_tariff_stk_perturbed",
            892,
            "    k = max(1, min(int(k), m))",
            "    k = (1)",
        )
    else:
        from custom_components.heatpump_optimizer import tariff as mod
    try:
        vals = np.array([[10.0, 8.0, 6.0, 1.0]])
        got = float(mod._smooth_topk_sum_batch(vals, 3, 1e-4)[0])
        return {"smooth_topk_val": round(got, 4), "differs_from_24": int(abs(got - 24.0) > 0.1)}
    finally:
        _cleanup(tmpdir)


def run_tap_temp_eff_one(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/thermal_model.py",
            "hpo_tm_tap_perturbed",
            2178,
            "        if self.effectiveness == 1.0:",
            "        if False:",
        )
    else:
        from custom_components.heatpump_optimizer import thermal_model as mod
    try:
        st = mod.DhwStore(capacity_kwh_per_c=0.2, ua_kw_per_c=0.002, volume_l=200.0, charge_max_temp=55.0, rating_max_temp=65.0, effectiveness=1.0, inlet_c=10.0)
        t_obj = 45.123456789
        out_id = st.tap_temp_for_store(t_obj)
        out_sub = st.tap_temp_for_store(0.1)
        return {
            "identity_lost": int(out_id is not t_obj),
            "ieee_drift_at_0_1": int(out_sub != 0.1),
        }
    finally:
        _cleanup(tmpdir)


def run_thermostat_held_eq_zero(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_thz_perturbed",
            1095,
            "    if thermostat_demand_kw(model, held_zones(model, held, weather0, target), target, weather0, dt) <= 0.0:",
            "    if thermostat_demand_kw(model, held_zones(model, held, weather0, target), target, weather0, dt) < 0.0:",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
        p = ThermalParameters(two_zone_enabled=True)
        m = ThermalModel(p)
        st = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0, slab_temperature=22.0, zone_temperatures=(20.0, 20.0), zone_slab_temperatures=(22.0, 22.0))
        w = WeatherSeries(outdoor_temps=np.array([20.0]), wind_speeds=np.array([0.0]), precipitation=np.array([0.0]), solar_radiation=np.array([0.0]))
        entered = 0
        def _fake_settled(*_a, **_kw):
            nonlocal entered
            entered += 1
            return st
        with (
            mock.patch.object(mod, "thermostat_demand_kw", lambda *_a, **_kw: 0.0),
            mock.patch.object(mod, "settled_floors", _fake_settled),
        ):
            mod._thermostat_held_state(m, st, w, (20.0, 20.0), 0.25)
        return {"entered_settled_floors_at_zero_demand": entered}
    finally:
        _cleanup(tmpdir)


def run_comparable_ts_ret_del(perturb: bool) -> dict[str, int | float | str]:
    from datetime import datetime, timezone
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/coordinator.py",
            "hpo_coord_cts_perturbed",
            464,
            "    return comparable_ts(raw, reference, local_fn=dt_util.as_local)",
            "    pass",
        )
    else:
        from custom_components.heatpump_optimizer import coordinator as mod
    try:
        ref = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
        out = mod._comparable_ts(ref, ref)
        return {"returned_none": int(out is None)}
    finally:
        _cleanup(tmpdir)


def run_realize_joint_ret_del(perturb: bool) -> dict[str, int | float | str]:
    tmpdir = None
    if perturb:
        mod, tmpdir = _load_patched_module(
            "custom_components/heatpump_optimizer/optimizer.py",
            "hpo_opt_rj_perturbed",
            186,
            "    return _realize_joint(clamp, space, dhw, p_min, p_max)",
            "    pass",
        )
    else:
        from custom_components.heatpump_optimizer import optimizer as mod
    try:
        out = mod._realize_draw(False, np.array([1.0]), np.array([0.0]), 0.0, 3.0)
        return {"returned_none": int(out is None)}
    finally:
        _cleanup(tmpdir)

CASES = {
    "memo_eviction": run_memo_eviction,
    "memo_hit_bypass": run_memo_hit_bypass,
    "one_state_deg_cap": run_one_state_deg_cap,
    "one_state_neg_var": run_one_state_neg_var,
    "ridged_nonfinite": run_ridged_nonfinite,
    "bucket_index_ret_del": run_bucket_index_ret_del,
    "partload_clamp_0d_1d": run_partload_clamp_0d_1d,
    "upper_slab_write_guard": run_upper_slab_write_guard,
    "better_arrived_ref_tie": run_better_arrived_ref_tie,
    "arm_state_return": run_arm_state_return,
    "self_priced_descent_boolop": run_self_priced_descent_boolop,
    "memo_wrapper_return": run_memo_wrapper_return,
    "peak_charge_k_clamp": run_peak_charge_k_clamp,
    "smooth_topk_k_clamp": run_smooth_topk_k_clamp,
    "tap_temp_eff_one": run_tap_temp_eff_one,
    "thermostat_held_eq_zero": run_thermostat_held_eq_zero,
    "comparable_ts_ret_del": run_comparable_ts_ret_del,
    "realize_joint_ret_del": run_realize_joint_ret_del,
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=sorted(CASES), required=True)
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()

    p0 = time.process_time()
    t0 = time.thread_time()
    metrics = CASES[args.case](args.perturb)
    dp = time.process_time() - p0
    dt = time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    load1 = os.getloadavg()[0]

    for k, v in metrics.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
