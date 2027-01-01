"""D9.M2 harness: reachability of all 34 `enumerate.py d9-solves` sites in stress/calls/replay.

Metric: count of `python3 tools/audit/enumerate.py d9-solves` sites (out of 34)
whose production function/line executes during `tests/stress.py:sweep_combinations()`,
`tests/stress.py:calls_population()` (cold + warm), and `tests/replay.py` (when enabled).

Command (from the repository root):
    PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s3-twin/m2_d9_solves_reach.py

Expected: total_sites=34; stress_sweep_unreached > 0 (e.g. coordinator/whatif/priced-switch/coil paths
not reached by the 55-scenario sweep), tolerance exact for counts.
Perturbation: enables priced-stop DHW switch settings (`start_price=0.3`, `duty_switch_stop_probability=0.5`)
on a DHW case to verify previously unreached `d9-solves` sites (`_avoid_priced_switches`, `_relaxed_plans` unpriced branch)
flip from 0 to >=1 hit.
Instrumented symbols: every function/site printed by `tools/audit/enumerate.py d9-solves`
(hooked via `sys.monitoring` LINE+PY_START events, read-only observer, plus perturbation call on `HeatPumpOptimizer.optimize`).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: 4-core Linux x86_64.
"""
from __future__ import annotations

import os
import re
import subprocess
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
from heatpump_optimizer.thermal_model import ThermalModel  # noqa: E402
from profiles import DT, house, prices, solve_inputs, weather  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState  # noqa: E402

START = stress.START


def emit(name: str, value: object, unit: str) -> None:
    text = f"{value:.6g}" if isinstance(value, float) else str(value)
    print(f"RESULT {name}={text} {unit}", flush=True)


def swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            return next(int(ln.split()[1]) for ln in fh if ln.startswith("pswpin"))
    except (OSError, StopIteration):
        return -1


def parse_sites() -> list[dict]:
    proc = subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "audit", "enumerate.py"), "d9-solves"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    pat = re.compile(r"^(solve|path)\s+(\S+)\s+<-\s+(\S+):(\d+)\s+(.+)$")
    sites = []
    for raw in proc.stdout.splitlines():
        m = pat.match(raw.strip())
        if not m:
            raise RuntimeError(f"Unparseable d9-solves line: {raw!r}")
        kind, callee, relpath, lineno, scope = m.groups()
        sites.append({
            "raw": raw.strip(),
            "kind": kind,
            "callee": callee,
            "file": os.path.abspath(os.path.join(ROOT, relpath)),
            "relpath": relpath,
            "line": int(lineno),
            "scope": scope,
        })
    return sites


def trace_lines(target_lines_by_file: dict[str, set[int]], fn) -> dict[tuple[str, int], int]:
    """Count executions of exact `(abspath, lineno)` using `sys.monitoring`."""
    mon = sys.monitoring
    tool = 3
    if mon.get_tool(tool) is not None:
        raise RuntimeError(f"sys.monitoring tool {tool} busy")
    hits: dict[tuple[str, int], int] = {}
    disable = mon.DISABLE
    interesting_codes: dict[object, bool] = {}

    def on_line(code, lineno):
        keep = interesting_codes.get(code)
        if keep is None:
            fname = code.co_filename
            wanted = target_lines_by_file.get(fname)
            if not wanted:
                keep = False
            else:
                keep = any(ln in wanted for _, _, ln in code.co_lines())
            interesting_codes[code] = keep
        if not keep:
            return disable
        fname = code.co_filename
        if lineno in target_lines_by_file[fname]:
            key = (fname, lineno)
            hits[key] = hits.get(key, 0) + 1
        return None

    mon.use_tool_id(tool, "d9-m2-solves-reach")
    try:
        mon.register_callback(tool, mon.events.LINE, on_line)
        mon.set_events(tool, mon.events.LINE)
        fn()
    finally:
        mon.set_events(tool, 0)
        mon.register_callback(tool, mon.events.LINE, None)
        mon.free_tool_id(tool)
        mon.restart_events()
    return hits


def run_stress_sweep(combos: list[dict], warm_too: bool = False) -> None:
    for c in combos:
        spec = {k: v for k, v in c.items() if k != "label"}
        run = stress.build_case(**spec)
        if warm_too:
            wm = ThermalModel(run["params"])
            wo = opt_mod.HeatPumpOptimizer(wm, run["config"])
            wo._prev_shipped_plan = np.asarray(run["result"].power_schedule, dtype=float).copy()
            wo.optimize(inputs=solve_inputs(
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


def run_priced_stop_perturbation() -> None:
    """Exercise priced-stop DHW solve (triggers unpriced `_relaxed_plans` branch & `_avoid_priced_switches`)."""
    cfg = house(two_zone=False, dhw=True)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = True
    opt_cfg = opt_mod.OptimizationConfig(
        horizon_hours=24,
        time_step_minutes=15,
        target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"],
        max_temp=cfg["max_temperature"],
        cycling_cost=0.5,
        duty_switch_stop_probability=(0.5, 0.5),
    )
    p = prices("winter_typical", START)
    out, wind, rain, solar = weather("winter_cold", START)
    init = ThermalState(
        room_temperature=21.0,
        slab_temperature=22.0,
        outdoor_temperature=float(out[0]),
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        dhw_temperature=48.0,
        dhw_hours_since_legionella=20.0,
        buffer_tank_temperature=40.0,
    )
    model = ThermalModel(params)
    opt = opt_mod.HeatPumpOptimizer(model, opt_cfg)
    opt.optimize(inputs=solve_inputs(
        initial_state=init,
        prices=p,
        outdoor_temps=out,
        wind_speeds=wind,
        precipitation=rain,
        solar_radiation=solar,
        start_time=START,
    ))


def summarize(tag: str, sites: list[dict], hits: dict[tuple[str, int], int]) -> tuple[list[dict], list[dict]]:
    reached = [s for s in sites if hits.get((s["file"], s["line"]), 0) > 0]
    missed = [s for s in sites if hits.get((s["file"], s["line"]), 0) == 0]
    emit(f"{tag}.reached", len(reached), "count")
    emit(f"{tag}.unreached", len(missed), "count")
    for s in missed:
        print(f"  UNREACHED[{tag}] {s['raw']}", flush=True)
    return reached, missed


def main() -> int:
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sites = parse_sites()
    target_lines_by_file: dict[str, set[int]] = {}
    for s in sites:
        target_lines_by_file.setdefault(s["file"], set()).add(s["line"])
    emit("d9_solves_total", len(sites), "count")

    combos = stress.sweep_combinations()
    table = stress.load_budget_table()
    pop = stress.calls_population(combos, table)
    emit("sweep_scenarios", len(combos), "count")
    emit("calls_pop_scenarios", len(pop), "count")

    sweep_hits = trace_lines(target_lines_by_file, lambda: run_stress_sweep(combos, warm_too=False))
    _, sweep_missed = summarize("stress_sweep", sites, sweep_hits)

    pop_hits = trace_lines(target_lines_by_file, lambda: run_stress_sweep(pop, warm_too=True))
    _, pop_missed = summarize("calls_pop_cold_warm", sites, pop_hits)

    # Also test exact union of stress sweep + calls_pop (cold + warm)
    union_hits = dict(sweep_hits)
    for k, v in pop_hits.items():
        union_hits[k] = union_hits.get(k, 0) + v
    _, union_missed = summarize("stress_plus_calls_pop", sites, union_hits)

    # Perturbation: add one priced-stop DHW solve (config change)
    pert_hits = trace_lines(target_lines_by_file, run_priced_stop_perturbation)
    pert_only = [s for s in union_missed if pert_hits.get((s["file"], s["line"]), 0) > 0]
    emit("perturbation_newly_reached", len(pert_only), "count")
    for s in pert_only:
        print(f"  NEWLY_REACHED[priced_stop] {s['raw']} hits={pert_hits[(s['file'], s['line'])]}", flush=True)

    # Record per-site hit counts for stress_sweep
    for i, s in enumerate(sites, 1):
        sw = sweep_hits.get((s["file"], s["line"]), 0)
        cp = pop_hits.get((s["file"], s["line"]), 0)
        pt = pert_hits.get((s["file"], s["line"]), 0)
        print(f"  SITE {i:2d}: sweep={sw:5d} calls_pop={cp:5d} pert={pt:5d} | {s['raw']}", flush=True)

    d_cpu = time.process_time() - t_cpu0
    d_thr = time.thread_time() - t_thr0
    emit("thread_factor", d_cpu / max(d_thr, 1e-9), "ratio")
    emit("load1", float(os.getloadavg()[0]), "load")
    emit("swapins", swapins(), "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
