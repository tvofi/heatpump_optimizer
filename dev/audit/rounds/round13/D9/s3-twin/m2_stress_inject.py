"""D9.M2 harness: stress-gate 2x-work injection and blind-spot measurements across tests/stress.py channels.

Metric: binary detection (1=caught, 0=missed) and observed channel ratios of `tests/stress.py`
verdict functions (`work_drift_compare`, `solve_cpu_median`, `sweep_budget_verdict`, `calls_drift`,
`scenario_verdict`, `retention_over_budget`, `live_solve_budget_ratio`) under named 2x work/CPU/memory injections.

Command (from the repository root):
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_stress_inject.py

Expected: positive controls (optimize 2x, _batch_fd_gradient 2x, kernel cpu_scaler 2x on space) return caught=1;
blind-spot arms are measured honestly without assuming outcomes (tolerance: exact for counts/bools, provisional for CPU/wall).
Perturbation: each arm patches a named production symbol in memory (try/finally restored) and compares against the unperturbed baseline.
Instrumented symbols: optimizer:HeatPumpOptimizer.optimize, optimizer:_batch_fd_gradient,
thermal_model:ThermalModel.{simulate_step,simulate_trajectory_batch,simulate_dhw_step},
zone_physics:parted, tariff:peak_cost_batch, tests/stress.py:{SolverWork,work_drift_compare,
solve_cpu_median,sweep_budget_verdict,calls_drift,calls_population,project_warm_calls,
scenario_verdict,simulate_work_factor,retention_over_budget,cpu_scaler,production_calls}.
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

import numpy as np  # noqa: E402
import stress  # noqa: E402
from heatpump_optimizer import optimizer as opt_mod  # noqa: E402
from heatpump_optimizer import tariff as tariff_mod  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel  # noqa: E402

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


def run_warm(run: dict, warm_work: stress.SolverWork | None = None) -> tuple[object, dict[str, int]]:
    wm = ThermalModel(run["params"])
    wo = opt_mod.HeatPumpOptimizer(wm, run["config"])
    wo._prev_shipped_plan = np.asarray(run["result"].power_schedule, dtype=float).copy()
    w = warm_work or stress.SolverWork()

    def _go():
        with w:
            return wo.optimize(inputs=stress.solve_inputs(
                initial_state=run["initial"],
                prices=run["prices"],
                outdoor_temps=run["outdoor"],
                wind_speeds=run["wind"],
                precipitation=run["rain"],
                solar_radiation=run["solar"],
                start_time=stress.START,
                pv_surplus=run["surplus"],
                space_pins=run["space_pins"],
                power_caps_extra=run["power_caps_extra"],
                second_source=run["second_source"],
                source_cost=run["source_cost"],
            ))

    res, files = stress.production_calls(_go, PKG_DIR)
    return res, files


def judge_full_sweep(
    base_rows: dict[str, dict],
    obs_rows: dict[str, dict],
    table: dict,
    unit_ms: float,
    calls_pop_labels: set[str],
    calls_base: dict[str, dict] | None = None,
    calls_obs: dict[str, dict] | None = None,
) -> dict[str, object]:
    """Run every stress.py verdict channel on a 55-scenario observation against base_rows."""
    ev = {k: int(v["evals"]) for k, v in obs_rows.items()}
    sim = {k: int(v["simulate"]) for k, v in obs_rows.items()}
    obj = {k: float(v["objective"]) for k, v in obs_rows.items()}
    kms = {k: float(v["kernel_ms"]) for k, v in obs_rows.items()}
    cpu = {k: float(v["solve_cpu_ms"]) for k, v in obs_rows.items()}

    drift = stress.work_drift_compare(ev, sim, obj, kms, base_rows, table=table)
    med, n_med = stress.solve_cpu_median(cpu, ev, sim, base_rows, drift.covered)
    med_over = med is not None and stress.solve_cpu_over_verdict(med)
    sweep_ok, _sum, _det = stress.sweep_budget_verdict(0.0, cpu, base_rows)
    ceil_over = [k for k, v in cpu.items() if v / unit_ms > stress.live_solve_budget_ratio()]
    scen_over = []
    for k, v in cpu.items():
        vd = stress.scenario_verdict(k, v / unit_ms, table)
        if vd and vd[0]:
            scen_over.append(k)
    calls_over: list[str] = []
    if calls_base is not None and calls_obs is not None:
        calls_over = stress.calls_drift(calls_obs, calls_base)["over"]

    # Note: scenario_verdict uses recorded ratio on this host's unit_ms, so only
    # count channels that actually fired AND flag whether baseline itself tripped.
    caught_work_only = bool(
        drift.over or drift.sim_over or drift.cost_over or med_over
        or (not sweep_ok) or calls_over
    )
    return {
        "over": drift.over,
        "sim_over": drift.sim_over,
        "cost_over": drift.cost_over,
        "cost_doubt": drift.cost_doubt,
        "replanned": drift.replanned,
        "solve_median": med,
        "solve_median_n": n_med,
        "solve_median_over": med_over,
        "sweep_sum_ok": sweep_ok,
        "ceil_over": ceil_over,
        "scen_over": scen_over,
        "calls_over": calls_over,
        "caught_work_only": caught_work_only,
    }


def main() -> int:
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    combos = stress.sweep_combinations()
    by_label = {c["label"]: c for c in combos}
    table = stress.load_budget_table()
    pop = stress.calls_population(combos, table)
    pop_labels = {c["label"] for c in pop}
    emit("sweep_count", len(combos), "count")
    emit("calls_pop_count", len(pop), "count")
    emit("not_in_calls_pop_count", len(combos) - len(pop), "count")

    # Warm up ruler and capture clean 55-scenario baseline once (in memory)
    cal = stress.Calibration(stress.CALIBRATION_WINDOW)
    cal.warm_up()
    unit_ms = max(cal.unit_ms, 1e-6)
    emit("ref_unit_ms", unit_ms, "ms")

    base_rows: dict[str, dict] = {}
    base_ratios: dict[str, float] = {}
    total_ref = 0.0
    total_cpu = 0.0
    for c in combos:
        s_ms = cal.sample()
        u_ms = max(cal.unit_ms, 1e-6)
        r = run_combo(c)
        lb = c["label"]
        base_rows[lb] = {
            "evals": int(r["solver_evals"]),
            "simulate": int(r["solver_simulate_steps"]),
            "objective": float(r["result"].objective_value),
            "kernel_ms": float(r["solver_kernel_ms"]),
            "solve_cpu_ms": float(r["solve_cpu_ms"]),
        }
        base_ratios[lb] = float(r["solve_cpu_ms"]) / u_ms
        total_ref += s_ms
        total_cpu += float(r["solve_cpu_ms"])

    worst_lb = max(base_ratios, key=base_ratios.get)
    emit("host_worst_label", worst_lb, "label")
    emit("host_worst_ratio", base_ratios[worst_lb], "ratio")
    emit("host_sweep_ratio", total_cpu / max(total_ref, 1e-6), "ratio")
    emit("live_solve_budget_ratio", stress.live_solve_budget_ratio(), "ratio")
    emit("sweep_budget_ratio", stress.SWEEP_BUDGET_RATIO, "ratio")
    emit("wood_base_sim", base_rows["summer/2z/space/wood-two-tank"]["simulate"], "count")
    emit("wood_sim_factor_live", stress.simulate_work_factor(
        table, "summer/2z/space/wood-two-tank",
        base_rows["summer/2z/space/wood-two-tank"]["simulate"]), "ratio")
    emit("wood_sim_factor_pre_68093", stress.simulate_work_factor(
        table, "summer/2z/space/wood-two-tank", 37824), "ratio")
    # Also check baseline's own recorded-table false positives on this host
    base_scen_over = [k for k, rt in base_ratios.items() if (vd := stress.scenario_verdict(k, rt, table)) and vd[0]]
    emit("base_recorded_scen_over_count", len(base_scen_over), "count")
    if base_scen_over:
        print(f"  base recorded scen over: {base_scen_over}", flush=True)

    # Null control: base against base
    null_v = judge_full_sweep(base_rows, base_rows, table, unit_ms, pop_labels)
    emit("null.caught_work_only", int(null_v["caught_work_only"]), "bool")

    def replace_one(label: str, run: dict) -> dict[str, dict]:
        obs = dict(base_rows)
        obs[label] = {
            "evals": int(run["solver_evals"]),
            "simulate": int(run["solver_simulate_steps"]),
            "objective": float(run["result"].objective_value),
            "kernel_ms": float(run["solver_kernel_ms"]),
            "solve_cpu_ms": float(run["solve_cpu_ms"]),
        }
        return obs

    # Arm A: positive control — optimize() 2x on shoulder/cycle
    vic = "shoulder/cycle"
    orig_opt = opt_mod.HeatPumpOptimizer.optimize

    def _opt_twice(self, *a, **k):
        orig_opt(self, *a, **k)
        return orig_opt(self, *a, **k)

    opt_mod.HeatPumpOptimizer.optimize = _opt_twice
    try:
        r_a = run_combo(by_label[vic])
    finally:
        opt_mod.HeatPumpOptimizer.optimize = orig_opt
    va = judge_full_sweep(base_rows, replace_one(vic, r_a), table, unit_ms, pop_labels)
    emit("armA_opt2x.eval_ratio", r_a["solver_evals"] / base_rows[vic]["evals"], "ratio")
    emit("armA_opt2x.sim_ratio", r_a["solver_simulate_steps"] / base_rows[vic]["simulate"], "ratio")
    emit("armA_opt2x.caught", int(va["caught_work_only"]), "bool")

    # Arm B: positive control — _batch_fd_gradient 2x on winter/1z/space
    vic_b = "winter/1z/space"
    orig_bfg = opt_mod._batch_fd_gradient

    def _bfg_twice(*a, **k):
        orig_bfg(*a, **k)
        return orig_bfg(*a, **k)

    opt_mod._batch_fd_gradient = _bfg_twice
    try:
        r_b = run_combo(by_label[vic_b])
    finally:
        opt_mod._batch_fd_gradient = orig_bfg
    vb = judge_full_sweep(base_rows, replace_one(vic_b, r_b), table, unit_ms, pop_labels)
    emit("armB_bfg2x.eval_ratio", r_b["solver_evals"] / base_rows[vic_b]["evals"], "ratio")
    emit("armB_bfg2x.sim_ratio", r_b["solver_simulate_steps"] / base_rows[vic_b]["simulate"], "ratio")
    emit("armB_bfg2x.caught", int(vb["caught_work_only"]), "bool")

    # Arm C: positive control — cpu_scaler(2.0) on simulate_step + simulate_trajectory_batch (space)
    saved_b = stress.SolverWork._batch_wrapped
    saved_s = stress.SolverWork._step_wrapped
    saved_d = stress.SolverWork._dhw_step_wrapped
    scaler2 = stress.cpu_scaler(2.0)

    def interleaved_kernel_test(label: str, wrap_step: bool, wrap_batch: bool, wrap_dhw: bool, rounds: int = 5):
        b_kms, p_kms, b_cpu, p_cpu = [], [], [], []
        last_p = None
        for _ in range(rounds):
            rb = run_combo(by_label[label])
            b_kms.append(float(rb["solver_kernel_ms"]))
            b_cpu.append(float(rb["solve_cpu_ms"]))
            if wrap_step:
                stress.SolverWork._step_wrapped = scaler2(saved_s)
            if wrap_batch:
                stress.SolverWork._batch_wrapped = scaler2(saved_b)
            if wrap_dhw:
                stress.SolverWork._dhw_step_wrapped = scaler2(saved_d)
            try:
                rp = run_combo(by_label[label])
            finally:
                stress.SolverWork._step_wrapped = saved_s
                stress.SolverWork._batch_wrapped = saved_b
                stress.SolverWork._dhw_step_wrapped = saved_d
                ThermalModel.simulate_step = saved_s
                ThermalModel.simulate_trajectory_batch = saved_b
                ThermalModel.simulate_dhw_step = saved_d
            p_kms.append(float(rp["solver_kernel_ms"]))
            p_cpu.append(float(rp["solve_cpu_ms"]))
            last_p = rp
        med_bk = float(np.median(b_kms))
        med_pk = float(np.median(p_kms))
        med_bc = float(np.median(b_cpu))
        med_pc = float(np.median(p_cpu))
        b_copy = dict(base_rows)
        b_copy[label] = {**base_rows[label], "kernel_ms": med_bk, "solve_cpu_ms": med_bc}
        p_copy = replace_one(label, {**last_p, "solver_kernel_ms": med_pk, "solve_cpu_ms": med_pc})
        vd = judge_full_sweep(b_copy, p_copy, table, unit_ms, pop_labels)
        return med_pk / max(med_bk, 1e-9), med_pc / max(med_bc, 1e-9), vd

    c_kr, c_cr, vc = interleaved_kernel_test("winter/1z/space", True, True, False, rounds=3)
    emit("armC_space_kernel2x.kernel_ratio", c_kr, "ratio")
    emit("armC_space_kernel2x.solve_cpu_ratio", c_cr, "ratio")
    emit("armC_space_kernel2x.caught", int(vc["caught_work_only"]), "bool")

    # Arm D: cpu_scaler(2.0) on simulate_dhw_step ALONE across DHW scenarios
    dhw_missed = 0
    for dlb in ("summer/1z/dhw", "winter/1z/dhw", "shoulder/2z/dhw"):
        d_kr, d_cr, vd = interleaved_kernel_test(dlb, False, False, True, rounds=3)
        tag = dlb.replace("/", "_")
        emit(f"armD_dhw2x.{tag}.kernel_ratio", d_kr, "ratio")
        emit(f"armD_dhw2x.{tag}.solve_cpu_ratio", d_cr, "ratio")
        emit(f"armD_dhw2x.{tag}.cost_over", int(bool(vd["cost_over"])), "bool")
        emit(f"armD_dhw2x.{tag}.caught", int(vd["caught_work_only"]), "bool")
        if not vd["caught_work_only"]:
            dhw_missed += 1
    emit("armD_dhw2x.missed_count", dhw_missed, "count")

    # Arm E: non-kernel 2x CPU slowdown (pure CPU burn matching solve CPU, zero extra simulate/evals,
    # 1 extra bytecode call) on (1) a scenario NOT in calls_population, (2) a scenario IN calls_population,
    # and (3) minority of sweep (all 8 tariff scenarios).
    def burn_non_kernel(label: str, extra_factor: float = 1.0, rounds: int = 3):
        b_cpu, p_cpu = [], []
        last_p = None
        orig_pgw = opt_mod._price_guess_weights
        for _ in range(rounds):
            rb = run_combo(by_label[label])
            b_cpu.append(float(rb["solve_cpu_ms"]))
            target_burn_s = (float(rb["solve_cpu_ms"]) * extra_factor) / 1000.0
            burned = [False]

            def _pgw_burn(prices_arr):
                res = orig_pgw(prices_arr)
                if not burned[0]:
                    burned[0] = True
                    until = time.process_time() + target_burn_s
                    while time.process_time() < until:
                        pass
                return res

            opt_mod._price_guess_weights = _pgw_burn
            try:
                rp = run_combo(by_label[label])
            finally:
                opt_mod._price_guess_weights = orig_pgw
            p_cpu.append(float(rp["solve_cpu_ms"]))
            last_p = rp
        # Single bytecode call count pair outside the timing loop
        rb_c, cb = stress.production_calls(lambda: run_combo(by_label[label]), PKG_DIR)
        burned = [False]
        burn_s = (float(rb_c["solve_cpu_ms"]) * extra_factor) / 1000.0

        def _pgw_burn_c(prices_arr):
            res = orig_pgw(prices_arr)
            if not burned[0]:
                burned[0] = True
                until = time.process_time() + burn_s
                while time.process_time() < until:
                    pass
            return res

        opt_mod._price_guess_weights = _pgw_burn_c
        try:
            rp_c, cp = stress.production_calls(lambda: run_combo(by_label[label]), PKG_DIR)
        finally:
            opt_mod._price_guess_weights = orig_pgw

        med_bc = float(np.median(b_cpu))
        med_pc = float(np.median(p_cpu))
        b_copy = dict(base_rows)
        b_copy[label] = {**base_rows[label], "solve_cpu_ms": med_bc}
        p_copy = replace_one(label, {**last_p, "solve_cpu_ms": med_pc})
        c_base = c_obs = None
        if label in pop_labels:
            c_base = {label: {"calls": cb, "evals": base_rows[label]["evals"],
                              "simulate": base_rows[label]["simulate"], "objective": base_rows[label]["objective"]}}
            c_obs = {label: {"calls": cp, "evals": int(rp_c["solver_evals"]),
                             "simulate": int(rp_c["solver_simulate_steps"]),
                             "objective": float(rp_c["result"].objective_value)}}
        vd = judge_full_sweep(b_copy, p_copy, table, unit_ms, pop_labels, c_base, c_obs)
        call_ratio = sum(cp.values()) / max(sum(cb.values()), 1)
        return med_pc / max(med_bc, 1e-9), call_ratio, vd

    e1_lb = "shoulder/tariff+pv+cycle"  # NOT in calls_population
    e1_cr, e1_clr, ve1 = burn_non_kernel(e1_lb, extra_factor=1.0, rounds=3)
    emit("armE1_nonkernel_not_in_pop.in_calls_pop", int(e1_lb in pop_labels), "bool")
    emit("armE1_nonkernel_not_in_pop.cpu_ratio", e1_cr, "ratio")
    emit("armE1_nonkernel_not_in_pop.calls_ratio", e1_clr, "ratio")
    emit("armE1_nonkernel_not_in_pop.caught_work_only", int(ve1["caught_work_only"]), "bool")
    emit("armE1_nonkernel_not_in_pop.scen_over", int(e1_lb in ve1["scen_over"]), "bool")
    emit("armE1_nonkernel_not_in_pop.ceil_over", int(e1_lb in ve1["ceil_over"]), "bool")

    e2_lb = "winter/tariff+pv+cycle"  # IN calls_population
    e2_cr, e2_clr, ve2 = burn_non_kernel(e2_lb, extra_factor=1.0, rounds=3)
    emit("armE2_nonkernel_in_pop.in_calls_pop", int(e2_lb in pop_labels), "bool")
    emit("armE2_nonkernel_in_pop.cpu_ratio", e2_cr, "ratio")
    emit("armE2_nonkernel_in_pop.calls_ratio", e2_clr, "ratio")
    emit("armE2_nonkernel_in_pop.calls_over", int(bool(ve2["calls_over"])), "bool")
    emit("armE2_nonkernel_in_pop.caught_work_only", int(ve2["caught_work_only"]), "bool")
    emit("armE2_nonkernel_in_pop.base_ratio_on_host", base_ratios[e2_lb], "ratio")
    emit("armE2_nonkernel_in_pop.recorded_ratio", float(table[e2_lb]["ratio"]), "ratio")
    emit("armE2_nonkernel_in_pop.scen_over", int(e2_lb in ve2["scen_over"]), "bool")

    # Arm E3: 2x non-kernel CPU across ALL 8 tariff scenarios (synthetic exact 2x CPU on real base_rows)
    tariff_labels = [c["label"] for c in combos if c.get("tariff")]
    obs_e3 = {k: (dict(v, solve_cpu_ms=v["solve_cpu_ms"] * 2.0) if k in tariff_labels else v)
              for k, v in base_rows.items()}
    ve3 = judge_full_sweep(base_rows, obs_e3, table, unit_ms, pop_labels)
    emit("armE3_tariff_8_of_55_2x_cpu.tariff_count", len(tariff_labels), "count")
    emit("armE3_tariff_8_of_55_2x_cpu.solve_median", float(ve3["solve_median"]), "ratio")
    emit("armE3_tariff_8_of_55_2x_cpu.solve_median_over", int(ve3["solve_median_over"]), "bool")
    emit("armE3_tariff_8_of_55_2x_cpu.sweep_sum_ok", int(ve3["sweep_sum_ok"]), "bool")
    emit("armE3_tariff_8_of_55_2x_cpu.caught_work_only", int(ve3["caught_work_only"]), "bool")

    # Arm E4: non-kernel peak_cost_batch 2x real CPU on winter/tariff (checking calls_drift & kernel_ms)
    orig_pcb = opt_mod.peak_cost_batch
    pcb_b_kms, pcb_p_kms, pcb_b_cpu, pcb_p_cpu = [], [], [], []
    for _ in range(3):
        rb = run_combo(by_label["winter/tariff"])
        pcb_b_kms.append(float(rb["solver_kernel_ms"]))
        pcb_b_cpu.append(float(rb["solve_cpu_ms"]))
        opt_mod.peak_cost_batch = scaler2(orig_pcb)
        tariff_mod.peak_cost_batch = opt_mod.peak_cost_batch
        try:
            rp = run_combo(by_label["winter/tariff"])
        finally:
            opt_mod.peak_cost_batch = orig_pcb
            tariff_mod.peak_cost_batch = orig_pcb
        pcb_p_kms.append(float(rp["solver_kernel_ms"]))
        pcb_p_cpu.append(float(rp["solve_cpu_ms"]))
    _, pcb_b_calls = stress.production_calls(lambda: run_combo(by_label["winter/tariff"]), PKG_DIR)
    opt_mod.peak_cost_batch = scaler2(orig_pcb)
    tariff_mod.peak_cost_batch = opt_mod.peak_cost_batch
    try:
        _, pcb_p_calls = stress.production_calls(lambda: run_combo(by_label["winter/tariff"]), PKG_DIR)
    finally:
        opt_mod.peak_cost_batch = orig_pcb
        tariff_mod.peak_cost_batch = orig_pcb
    emit("armE4_peak_cost_batch_2x.kernel_ratio", float(np.median(pcb_p_kms)) / max(float(np.median(pcb_b_kms)), 1e-9), "ratio")
    emit("armE4_peak_cost_batch_2x.cpu_ratio", float(np.median(pcb_p_cpu)) / max(float(np.median(pcb_b_cpu)), 1e-9), "ratio")
    emit("armE4_peak_cost_batch_2x.calls_ratio", sum(pcb_p_calls.values()) / max(sum(pcb_b_calls.values()), 1), "ratio")
    emit("armE4_peak_cost_batch_2x.calls_over", int(bool(stress.calls_over_verdict(pcb_p_calls, pcb_b_calls, 1.0))), "bool")

    # Arm F: warm-start kernel 2x ONLY (self._prev_shipped_plan is not None) through CALLS_PROBE_DRIVER's checks
    w_lb = "winter/1z/space"
    w_cold = run_combo(by_label[w_lb])
    wb_kms, wp_kms, wb_cpu, wp_cpu = [], [], [], []
    ww_b2 = ww_p = w_res_b2 = w_res_p = w_files_b2 = w_files_p = None
    for _ in range(3):
        t0 = time.process_time()
        ww_b2 = stress.SolverWork()
        w_res_b2, w_files_b2 = run_warm(w_cold, ww_b2)
        wb_cpu.append((time.process_time() - t0) * 1000.0)
        wb_kms.append(float(ww_b2.kernel_ms))
        stress.SolverWork._batch_wrapped = scaler2(saved_b)
        stress.SolverWork._step_wrapped = scaler2(saved_s)
        try:
            t0 = time.process_time()
            ww_p = stress.SolverWork()
            w_res_p, w_files_p = run_warm(w_cold, ww_p)
            wp_cpu.append((time.process_time() - t0) * 1000.0)
            wp_kms.append(float(ww_p.kernel_ms))
        finally:
            stress.SolverWork._batch_wrapped = saved_b
            stress.SolverWork._step_wrapped = saved_s
            ThermalModel.simulate_trajectory_batch = saved_b
            ThermalModel.simulate_step = saved_s
    warm_base_wrap = {w_lb: {"calls": {}, "evals": 1, "simulate": 1, "objective": 1.0,
                             "warm": {"calls": w_files_b2, "evals": ww_b2.evaluations,
                                      "simulate": ww_b2.simulate_steps, "objective": float(w_res_b2.objective_value)}}}
    warm_obs_wrap = {w_lb: {"calls": {}, "evals": 1, "simulate": 1, "objective": 1.0,
                            "warm": {"calls": w_files_p, "evals": ww_p.evaluations,
                                     "simulate": ww_p.simulate_steps, "objective": float(w_res_p.objective_value)}}}
    wp_b, wp_p = stress.project_warm_calls(warm_base_wrap), stress.project_warm_calls(warm_obs_wrap)
    wcd = stress.calls_drift(wp_p, wp_b)
    wwd = stress.work_drift_compare(
        {w_lb: ww_p.evaluations}, {w_lb: ww_p.simulate_steps},
        {w_lb: float(w_res_p.objective_value)}, {}, wp_b,
    )
    warm_caught = bool(wcd["over"] or wwd.over or wwd.sim_over or wwd.cost_over)
    emit("armF_warm_kernel2x.kernel_ratio", float(np.median(wp_kms)) / max(float(np.median(wb_kms)), 1e-9), "ratio")
    emit("armF_warm_kernel2x.solve_cpu_ratio", float(np.median(wp_cpu)) / max(float(np.median(wb_cpu)), 1e-9), "ratio")
    emit("armF_warm_kernel2x.eval_ratio", ww_p.evaluations / max(ww_b2.evaluations, 1), "ratio")
    emit("armF_warm_kernel2x.sim_ratio", ww_p.simulate_steps / max(ww_b2.simulate_steps, 1), "ratio")
    emit("armF_warm_kernel2x.calls_ratio", sum(w_files_p.values()) / max(sum(w_files_b2.values()), 1), "ratio")
    emit("armF_warm_kernel2x.caught", int(warm_caught), "bool")

    d_cpu = time.process_time() - t_cpu0
    d_thr = time.thread_time() - t_thr0
    emit("thread_factor", d_cpu / max(d_thr, 1e-9), "ratio")
    emit("load1", float(os.getloadavg()[0]), "load")
    emit("swapins", swapins(), "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
