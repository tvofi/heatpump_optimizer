"""D9.M2 harness: stress-gate structural gap checks (parted(), wood allowance, blas_ratios detection, retention topology, vouched compounding).

Metric: binary detection (1=caught, 0=missed) and observed channel ratios of `tests/stress.py`
verdict functions under targeted structural perturbations.

Command (from the repository root):
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_stress_gaps.py

Expected: armG reports kernel/cpu/calls ratios when `thermal_model.parted` is disabled; armH reports
wood-two-tank simulate_allowance factor at pre-change vs live base_sim; armI reports detection ratio
with and without `blas_ratios`; armJ reports DHW-gated 2 KiB/solve leak slope on `summer/1z/space`
vs `summer/1z/dhw`; armK reports vouched 1.75x * 1.70x = 2.975x verdict. Tolerance: exact for counts/bools,
provisional for CPU ratios.
Perturbation: patches `thermal_model.parted`, synthetic `blas_ratios` table copy, `HeatPumpOptimizer.optimize`
DHW-gated retention leak, and `work_drift_compare` vouched inputs (all in memory, restored via try/finally).
Instrumented symbols: thermal_model:parted, zone_physics:parted, tests/stress.py:{simulate_work_factor,
scenario_recorded_ratio,retained_slope_b_per_solve,retention_over_budget,_traced_current_per_solve,
work_drift_compare,solve_cpu_median,sweep_budget_verdict,production_calls,scenario_verdict}.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: 4-core Linux x86_64.
"""
from __future__ import annotations

import os
import sys
import time

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

ROOT = os.getcwd()
for _p in (os.path.join(ROOT, "tests"), os.path.join(ROOT, "tests", "hastub"),
           os.path.join(ROOT, "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import gc  # noqa: E402
import tracemalloc  # noqa: E402
import numpy as np  # noqa: E402
import stress  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer import thermal_model as tm_mod  # noqa: E402
from heatpump_optimizer import zone_physics as zp_mod  # noqa: E402

PKG_DIR = os.path.dirname(os.path.abspath(opt_mod.__file__))


def emit(name: str, value: object, unit: str) -> None:
    text = f"{value:.6g}" if isinstance(value, float) else str(value)
    print(f"RESULT {name}={text} {unit}", flush=True)


def swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            return next(int(ln.split()[1]) for ln in fh if ln.startswith("pswpin"))
    except (OSError, StopIteration):
        return -1


def run_combo(combo: dict) -> dict:
    spec = {k: v for k, v in combo.items() if k != "label"}
    return stress.build_case(**spec)


def main() -> int:
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    combos = stress.sweep_combinations()
    by_label = {c["label"]: c for c in combos}
    table = stress.load_budget_table()
    pop_labels = {c["label"] for c in stress.calls_population(combos, table)}

    # Arm G: disable thermal_model.parted() prefix sharing across 4 representative scenarios
    orig_parted = tm_mod.parted
    for glb in ("winter/1z/space", "winter/2z/space", "shoulder/tariff+pv+cycle", "winter/1z/space/valve-hybrid"):
        gb_kms, gp_kms, gb_cpu, gp_cpu = [], [], [], []
        last_b = last_p = None
        for _ in range(3):
            rb = run_combo(by_label[glb])
            gb_kms.append(float(rb["solver_kernel_ms"]))
            gb_cpu.append(float(rb["solve_cpu_ms"]))
            last_b = rb

            def _no_part(plans):
                return np.zeros(plans.shape[0], dtype=np.intp)

            tm_mod.parted = _no_part
            zp_mod.parted = _no_part
            try:
                rp = run_combo(by_label[glb])
            finally:
                tm_mod.parted = orig_parted
                zp_mod.parted = orig_parted
            gp_kms.append(float(rp["solver_kernel_ms"]))
            gp_cpu.append(float(rp["solve_cpu_ms"]))
            last_p = rp
        # Single bytecode call pair (outside timing loop)
        _, cb = stress.production_calls(lambda: run_combo(by_label[glb]), PKG_DIR)
        tm_mod.parted = lambda plans: np.zeros(plans.shape[0], dtype=np.intp)
        zp_mod.parted = tm_mod.parted
        try:
            _, cp = stress.production_calls(lambda: run_combo(by_label[glb]), PKG_DIR)
        finally:
            tm_mod.parted = orig_parted
            zp_mod.parted = orig_parted

        gtag = glb.replace("/", "_")
        med_bk, med_pk = float(np.median(gb_kms)), float(np.median(gp_kms))
        med_bc, med_pc = float(np.median(gb_cpu)), float(np.median(gp_cpu))
        sim_r = last_p["solver_simulate_steps"] / max(last_b["solver_simulate_steps"], 1)
        emit(f"armG_no_parted.{gtag}.kernel_ratio", med_pk / max(med_bk, 1e-9), "ratio")
        emit(f"armG_no_parted.{gtag}.solve_cpu_ratio", med_pc / max(med_bc, 1e-9), "ratio")
        emit(f"armG_no_parted.{gtag}.sim_ratio", sim_r, "ratio")
        emit(f"armG_no_parted.{gtag}.calls_ratio", sum(cp.values()) / max(sum(cb.values()), 1), "ratio")
        emit(f"armG_no_parted.{gtag}.in_calls_pop", int(glb in pop_labels), "bool")

    # Arm H: wood-two-tank simulate_allowance (live vs pre-68093)
    wood_lb = "summer/2z/space/wood-two-tank"
    wood_run = run_combo(by_label[wood_lb])
    wood_sim = int(wood_run["solver_simulate_steps"])
    emit("armH_wood.live_sim", wood_sim, "count")
    emit("armH_wood.factor_live", stress.simulate_work_factor(table, wood_lb, wood_sim), "ratio")
    emit("armH_wood.factor_pre68093", stress.simulate_work_factor(table, wood_lb, 37824), "ratio")
    base_pre = {wood_lb: {"evals": int(wood_run["solver_evals"]), "simulate": 37824,
                          "objective": float(wood_run["result"].objective_value),
                          "kernel_ms": float(wood_run["solver_kernel_ms"])}}
    drift_pre = stress.work_drift_compare(
        {wood_lb: int(wood_run["solver_evals"])},
        {wood_lb: 37824 * 3},
        {wood_lb: float(wood_run["result"].objective_value)},
        {wood_lb: float(wood_run["solver_kernel_ms"])},
        base_pre, table=table,
    )
    emit("armH_wood.pre68093_3x_sim_over", int(bool(drift_pre.sim_over)), "bool")

    # Arm I: blas_ratios ignored in stress.py detection check (lines 6388-6408)
    syn_table = {k: dict(v) for k, v in table.items()}
    syn_table["winter/tariff+cycle"] = {**table["winter/tariff+cycle"], "blas_ratios": {"Haswell": 250.0}}
    rec_plain = [float(e["ratio"]) for e in syn_table.values() if isinstance(e, dict) and float(e.get("ratio", 0.0)) > 0.0]
    rec_haswell = [stress.scenario_recorded_ratio(k, syn_table, blas_arch="Haswell")
                   for k, e in syn_table.items() if isinstance(e, dict)]
    emit("armI_blas_det.plain_detect_x", stress.SOLVE_BUDGET_RATIO / max(rec_plain), "ratio")
    emit("armI_blas_det.haswell_250_detect_x", stress.SOLVE_BUDGET_RATIO / max(rec_haswell), "ratio")
    emit("armI_blas_det.live_haswell_max_ratio", max(
        stress.scenario_recorded_ratio(k, table, blas_arch="Haswell") for k, e in table.items() if isinstance(e, dict)
    ), "ratio")
    emit("armI_blas_det.live_plain_max_ratio", max(
        float(e["ratio"]) for e in table.values() if isinstance(e, dict)
    ), "ratio")

    # Arm J: retention arm only runs on min(ratio) = summer/1z/space (DHW-gated 2 KiB/solve leak)
    mem_labels = [lb for lb, e in table.items() if isinstance(e, dict) and lb in by_label]
    retain_label = min(mem_labels, key=lambda lb: float(table[lb].get("ratio", 0.0)))
    emit("armJ_retain.retain_label", retain_label, "label")
    emit("armJ_retain.retain_is_dhw", int(bool(by_label[retain_label].get("dhw"))), "bool")
    emit("armJ_retain.retain_is_2z", int(bool(by_label[retain_label].get("two_zone"))), "bool")
    orig_opt = opt_mod.HeatPumpOptimizer.optimize
    held_j: list[bytes] = []

    def _leak_if_dhw(self, *a, **k):
        if self.model.params.dhw_enabled:
            held_j.append(bytes(stress.RETAIN_PERTURB_BYTES))
        return orig_opt(self, *a, **k)

    def measure_slope(label: str, warmup: int = 30, traced_warmup: int = 30, window: int = 30) -> float:
        spec = {k: v for k, v in by_label[label].items() if k != "label"}
        opt_mod.HeatPumpOptimizer.optimize = _leak_if_dhw
        try:
            held_j.clear()
            for _ in range(warmup):
                stress.build_case(**spec)
            gc.collect()
            tracemalloc.start()
            try:
                readings = stress._traced_current_per_solve(spec, traced_warmup, window)
            finally:
                tracemalloc.stop()
        finally:
            opt_mod.HeatPumpOptimizer.optimize = orig_opt
            held_j.clear()
        return stress.retained_slope_b_per_solve(readings)

    slope_space = measure_slope(retain_label)
    slope_dhw = measure_slope("summer/1z/dhw")
    emit("armJ_retain.budget_b_per_solve", stress.RETAIN_BUDGET_B_PER_SOLVE, "B/solve")
    emit("armJ_retain.dhw_leak_slope_on_retain_label", slope_space, "B/solve")
    emit("armJ_retain.dhw_leak_caught_on_retain_label", int(stress.retention_over_budget(slope_space)), "bool")
    emit("armJ_retain.dhw_leak_slope_on_dhw", slope_dhw, "B/solve")
    emit("armJ_retain.dhw_leak_caught_on_dhw", int(stress.retention_over_budget(slope_dhw)), "bool")

    # Arm K: vouched compounding (1.75x simulate * 1.70x per-call kernel = 2.975x total kernel CPU on one scenario)
    k_vic = "shoulder/cycle"
    k_run = run_combo(by_label[k_vic])
    # Synthetic 55-row baseline anchored on real k_run
    k_base = {
        c["label"]: {
            "evals": int(k_run["solver_evals"]),
            "simulate": int(k_run["solver_simulate_steps"]),
            "objective": float(k_run["result"].objective_value),
            "kernel_ms": float(k_run["solver_kernel_ms"]),
            "solve_cpu_ms": float(k_run["solve_cpu_ms"]),
        }
        for c in combos
    }
    k_obs = {lb: dict(r) for lb, r in k_base.items()}
    k_obs[k_vic]["simulate"] = int(k_base[k_vic]["simulate"] * 1.75)
    k_obs[k_vic]["kernel_ms"] = k_base[k_vic]["kernel_ms"] * 1.75 * 1.70
    k_obs[k_vic]["solve_cpu_ms"] = k_base[k_vic]["solve_cpu_ms"] * 2.975
    drift_k = stress.work_drift_compare(
        {lb: r["evals"] for lb, r in k_obs.items()},
        {lb: r["simulate"] for lb, r in k_obs.items()},
        {lb: r["objective"] for lb, r in k_obs.items()},
        {lb: r["kernel_ms"] for lb, r in k_obs.items()},
        k_base, table=table,
    )
    med_k, _ = stress.solve_cpu_median(
        {lb: r["solve_cpu_ms"] for lb, r in k_obs.items()},
        {lb: r["evals"] for lb, r in k_obs.items()},
        {lb: r["simulate"] for lb, r in k_obs.items()},
        k_base, drift_k.covered,
    )
    sw_ok_k, _, _ = stress.sweep_budget_verdict(0.0, {lb: r["solve_cpu_ms"] for lb, r in k_obs.items()}, k_base)
    rec_k = float(table[k_vic]["ratio"])
    scen_over_k = (rec_k * 2.975) > (rec_k * stress.SCENARIO_BUDGET_FACTOR)
    emit("armK_vouched_2_975x.sim_over", int(bool(drift_k.sim_over)), "bool")
    emit("armK_vouched_2_975x.cost_over", int(bool(drift_k.cost_over)), "bool")
    emit("armK_vouched_2_975x.solve_median_over", int(med_k is not None and stress.solve_cpu_over_verdict(med_k)), "bool")
    emit("armK_vouched_2_975x.sweep_sum_ok", int(sw_ok_k), "bool")
    emit("armK_vouched_2_975x.scen_over_at_recorded", int(scen_over_k), "bool")

    d_cpu = time.process_time() - t_cpu0
    d_thr = time.thread_time() - t_thr0
    emit("thread_factor", d_cpu / max(d_thr, 1e-9), "ratio")
    emit("load1", float(os.getloadavg()[0]), "load")
    emit("swapins", swapins(), "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
