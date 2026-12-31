#!/usr/bin/env python3
"""Exercise and measure the 4 previously unreached ``d9-solves`` call sites.

Metric definition:
  Exact line-hit verification, ``_multi_start_minimize`` / ``_lbfgsb_run`` /
  SSE counts, process CPU (``time.process_time()``), and real asyncio 1 ms
  heartbeat GIL hold across ``optimizer.py:4584`` (manual-pin safety release
  re-solve), ``optimizer.py:4615`` (forced-off pin abandonment re-solve),
  ``optimizer.py:4654`` (``_repair_throttled_buffer_caps`` re-solve), and
  ``coordinator.py:1665`` (``ProcessWorkerUnavailable`` executor fallback).

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s1-twin/unreached_solves.py
Perturbation:
  --perturb no_pins          (null control: drops manual pins -> 0 safety re-solves)
  --perturb cap_repair_cold  (null control: cold 25 C / 70 C max buffer -> 0 cap re-solves)
  --perturb cap_repair_35l   (35 L buffer at 44.5 C / 45 C max -> heavier substeps + cap repair)
  --perturb fallback_capped  (null control: worker_fallbacks == WORKER_FALLBACK_CAP -> skips line 1665)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  line_hit_opt_4584 > 0, line_hit_opt_4615 > 0,
  line_hit_opt_4654 > 0 (and line_hit_opt_5061 > 0), line_hit_coord_1665 > 0.
  Timing figures are provisional: true on shared hosts (F=5 Pi scaling).

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Intel Xeon @ 2.00GHz, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import collections
import concurrent.futures
import contextlib
import json
import math
import resource
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import golden
import harness
import stress
from homeassistant.helpers.update_coordinator import UpdateFailed
from heatpump_optimizer import (
    const,
    coordinator as coord_mod,
    optimizer as opt_mod,
    solve_gate,
)
from heatpump_optimizer.thermal_model import ThermalModel


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


def _make_inputs(case: dict[str, Any], **extra: Any) -> opt_mod.SolveInputs:
    return opt_mod.SolveInputs(
        state=case["state"],
        start_time=golden.START,
        forecast=opt_mod.ForecastSeries(
            prices=case["prices"],
            outdoor_temps=case["outdoor"],
            wind_speeds=case["wind"],
            precipitation=case["rain"],
            solar_radiation=case["solar"],
        ),
        limits=opt_mod.SolveLimits(**extra) if extra else opt_mod.SolveLimits(),
    )


class _LineTracker:
    """Lightweight sys.settrace tracking only target lines in optimizer.py/coordinator.py."""

    def __init__(self, targets: dict[tuple[str, int], str]) -> None:
        self.targets = targets
        self.hits: collections.Counter[str] = collections.Counter()
        self._opt_file = str(Path(opt_mod.__file__).resolve())
        self._coord_file = str(Path(coord_mod.__file__).resolve())
        self._names = {self._opt_file: "optimizer.py", self._coord_file: "coordinator.py"}

    def _trace_lines(self, frame, event, arg):
        if event == "line":
            short = self._names.get(frame.f_code.co_filename)
            if short is not None:
                key = (short, frame.f_lineno)
                label = self.targets.get(key)
                if label is not None:
                    self.hits[label] += 1
        return self._trace_lines

    def _trace_calls(self, frame, event, arg):
        if event == "call":
            if frame.f_code.co_filename in self._names:
                return self._trace_lines
        return None

    @contextlib.contextmanager
    def active(self, enabled: bool = True):
        if not enabled:
            yield self
            return
        prev = sys.gettrace()
        sys.settrace(self._trace_calls)
        try:
            yield self
        finally:
            sys.settrace(prev)


TARGETS = {
    ("optimizer.py", 4554): "opt_4554",
    ("optimizer.py", 4584): "opt_4584",
    ("optimizer.py", 4615): "opt_4615",
    ("optimizer.py", 4643): "opt_4643",
    ("optimizer.py", 4654): "opt_4654",
    ("optimizer.py", 5061): "opt_5061",
    ("coordinator.py", 1642): "coord_1642",
    ("coordinator.py", 1665): "coord_1665",
}


class _SolveStats:
    def __init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.msm = 0
        self.lbfgsb = 0
        self.scalar_steps = 0
        self.batch_rows = 0
        self.batch_calls = 0
        self.safety_calls = 0
        self.cap_repair_calls = 0
        self.cap_repair_solves = 0
        self.valved_calls = 0

    @contextlib.contextmanager
    def install(self):
        from heatpump_optimizer import zone_physics as zp_mod

        st = self
        orig_msm = opt_mod._multi_start_minimize
        orig_lbf = opt_mod._lbfgsb_run
        orig_step = ThermalModel.simulate_step
        orig_batch = ThermalModel.simulate_trajectory_batch
        orig_safe = opt_mod.HeatPumpOptimizer._safety_release_steps
        orig_repair = opt_mod.HeatPumpOptimizer._repair_throttled_buffer_caps
        orig_valved = zp_mod._valved_flows

        def w_msm(*a, **k):
            st.msm += 1
            return orig_msm(*a, **k)

        def w_lbf(*a, **k):
            st.lbfgsb += 1
            return orig_lbf(*a, **k)

        def w_step(*a, **k):
            st.scalar_steps += 1
            return orig_step(*a, **k)

        def w_batch(self_m, initial_state, power_matrix, *a, **k):
            st.batch_calls += 1
            st.batch_rows += int(np.atleast_2d(power_matrix).shape[0])
            return orig_batch(self_m, initial_state, power_matrix, *a, **k)

        def w_safe(self_o, *a, **k):
            st.safety_calls += 1
            return orig_safe(self_o, *a, **k)

        def w_repair(self_o, weather, init, res, caps, dt, prices, sh, vt, solve):
            st.cap_repair_calls += 1

            def w_solve(*sa, **sk):
                st.cap_repair_solves += 1
                return solve(*sa, **sk)

            return orig_repair(self_o, weather, init, res, caps, dt, prices, sh, vt, w_solve)

        def w_valved(*a, **k):
            st.valved_calls += 1
            return orig_valved(*a, **k)

        opt_mod._multi_start_minimize = w_msm
        opt_mod._lbfgsb_run = w_lbf
        ThermalModel.simulate_step = w_step
        ThermalModel.simulate_trajectory_batch = w_batch
        opt_mod.HeatPumpOptimizer._safety_release_steps = w_safe
        opt_mod.HeatPumpOptimizer._repair_throttled_buffer_caps = w_repair
        zp_mod._valved_flows = w_valved
        try:
            yield st
        finally:
            opt_mod._multi_start_minimize = orig_msm
            opt_mod._lbfgsb_run = orig_lbf
            ThermalModel.simulate_step = orig_step
            ThermalModel.simulate_trajectory_batch = orig_batch
            opt_mod.HeatPumpOptimizer._safety_release_steps = orig_safe
            opt_mod.HeatPumpOptimizer._repair_throttled_buffer_caps = orig_repair
            zp_mod._valved_flows = orig_valved


def _run_opt_case(
    name: str,
    case: dict[str, Any],
    stats: _SolveStats,
    tracker: _LineTracker,
    ref_proc_ms: float,
    *,
    use_trace: bool = True,
    **extra_inputs: Any,
) -> dict[str, Any]:
    stats.reset()
    before_hits = dict(tracker.hits)
    inp = _make_inputs(case, **extra_inputs)
    p0 = time.process_time()
    t0 = time.thread_time()
    with tracker.active(use_trace):
        res = case["optimizer"].optimize(inputs=inp)
    proc_ms = (time.process_time() - p0) * 1000.0
    thr_ms = (time.thread_time() - t0) * 1000.0
    delta_hits = {k: tracker.hits[k] - before_hits.get(k, 0) for k in tracker.hits if tracker.hits[k] > before_hits.get(k, 0)}
    return {
        "case": name,
        "status": res.status,
        "msm": stats.msm,
        "lbfgsb": stats.lbfgsb,
        "total_sse": stats.scalar_steps + stats.batch_rows,
        "valved_calls": stats.valved_calls,
        "safety_calls": stats.safety_calls,
        "cap_repair_calls": stats.cap_repair_calls,
        "cap_repair_solves": stats.cap_repair_solves,
        "released_space": len(res.manual_released_space),
        "released_dhw": len(res.manual_released_dhw),
        "proc_ms": round(proc_ms, 2),
        "thr_ms": round(thr_ms, 2),
        "pi_s": round(proc_ms * 5.0 / 1000.0, 3),
        "ref_x": round(proc_ms / max(ref_proc_ms, 1e-6), 2),
        "line_hits": delta_hits,
    }


class _RealExecutorHass(harness.FakeHass):
    def __init__(self, pool: concurrent.futures.ThreadPoolExecutor, exec_cpu_acc: list[float]) -> None:
        super().__init__()
        self._pool = pool
        self._exec_cpu_acc = exec_cpu_acc

    async def async_add_executor_job(self, target, *args):
        loop = asyncio.get_running_loop()

        def _run():
            t0 = time.thread_time()
            try:
                return target(*args)
            finally:
                self._exec_cpu_acc[0] += time.thread_time() - t0

        return await loop.run_in_executor(self._pool, _run)


async def _run_worker_fallback(
    name: str,
    case: dict[str, Any],
    tracker: _LineTracker,
    ref_proc_ms: float,
    *,
    initial_fallbacks: int = 0,
) -> dict[str, Any]:
    loop = asyncio.get_running_loop()
    exec_cpu_acc = [0.0]
    gaps_ms: list[float] = []
    done = False
    before_hits = dict(tracker.hits)
    orig_await_proc = coord_mod._await_process
    orig_opt_in_proc = coord_mod.optimize_in_process
    in_proc_calls = [0]

    async def _fail_worker(hass, fn, *args):
        raise coord_mod.ProcessWorkerUnavailable("simulated worker unavailable")

    def _count_opt_in_proc(*a, **k):
        in_proc_calls[0] += 1
        return orig_opt_in_proc(*a, **k)

    async def _heartbeat():
        prev = time.perf_counter()
        while not done:
            await asyncio.sleep(0.001)
            now = time.perf_counter()
            gaps_ms.append((now - prev) * 1000.0)
            prev = now

    gate = solve_gate.SolveGate(entry_id=f"unreached_{name}")
    gate.worker_fallbacks = initial_fallbacks
    tok = solve_gate.CURRENT.set(gate)
    coord_mod._await_process = _fail_worker
    coord_mod.optimize_in_process = _count_opt_in_proc
    raised = None
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            hass = _RealExecutorHass(pool, exec_cpu_acc)
            await loop.run_in_executor(pool, lambda: None)
            p0 = time.process_time()
            lt0 = time.thread_time()
            w0 = time.perf_counter()
            hb = asyncio.create_task(_heartbeat())
            await asyncio.sleep(0.005)
            gaps_ms.clear()
            inp = _make_inputs(case)
            try:
                with tracker.active():
                    await coord_mod._await_optimize(hass, case["optimizer"], inp)
            except UpdateFailed as err:
                raised = type(err).__name__
            finally:
                done = True
                await hb
            wall_ms = (time.perf_counter() - w0) * 1000.0
            proc_ms = (time.process_time() - p0) * 1000.0
            loop_ms = (time.thread_time() - lt0) * 1000.0
    finally:
        coord_mod._await_process = orig_await_proc
        coord_mod.optimize_in_process = orig_opt_in_proc
        solve_gate.CURRENT.reset(tok)

    exec_ms = exec_cpu_acc[0] * 1000.0
    adj_proc_ms = max(0.0, proc_ms - exec_ms)
    tf = adj_proc_ms / loop_ms if loop_ms > 0.05 else 1.0
    max_gap = max(gaps_ms) if gaps_ms else 0.0
    gt5 = [g for g in gaps_ms if g > 5.0]
    starv = sum(gt5) / wall_ms if wall_ms > 0 else 0.0
    delta_hits = {k: tracker.hits[k] - before_hits.get(k, 0) for k in tracker.hits if tracker.hits[k] > before_hits.get(k, 0)}
    return {
        "case": name,
        "raised": raised,
        "in_proc_calls": in_proc_calls[0],
        "worker_fallbacks_after": gate.worker_fallbacks,
        "wall_ms": round(wall_ms, 2),
        "exec_cpu_ms": round(exec_ms, 2),
        "loop_cpu_ms": round(loop_ms, 2),
        "adj_proc_ms": round(adj_proc_ms, 2),
        "thread_factor": round(tf, 4),
        "max_gap_ms": round(max_gap, 2),
        "starvation_share": round(starv, 4),
        "pi_s": round(exec_ms * 5.0 / 1000.0, 3),
        "ref_x": round(exec_ms / max(ref_proc_ms, 1e-6), 2),
        "line_hits": delta_hits,
    }


def _make_cap_repair_case(*, vol_l: float = 50.0, tank_c: float = 44.5, max_c: float = 45.0, weather: str = "winter_mild") -> dict[str, Any]:
    return golden.make(
        two_zone=False,
        dhw=True,
        weather_profile=weather,
        config_overrides={
            const.CONF_MIXING_VALVE_MODE: "smart_write",
            const.CONF_MIXING_VALVE_TARGET: 22.0,
            "buffer_tank_volume": vol_l,
            const.CONF_BUFFER_MAX_TEMP: max_c,
        },
        opt_overrides={"clamp_planned_levels": True},
        param_overrides={"min_electrical_power": 3.0, "max_electrical_power": 3.5},
        state_overrides={"buffer_tank_temperature": tank_c},
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--perturb",
        choices=("none", "no_pins", "cap_repair_cold", "cap_repair_35l", "fallback_capped"),
        default="none",
    )
    ap.add_argument("--only", help="Comma-separated case names")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    wanted = set(args.only.split(",")) if args.only else None
    ref_wall, ref_proc, ref_thr = stress.reference_solve()
    print(f"RESULT ref_proc_ms={ref_proc:.3f} ms")
    load_start = _load1()
    print(f"RESULT load1_start={load_start:.3f} load")

    tracker = _LineTracker(TARGETS)
    stats = _SolveStats()
    opt_rows: list[dict[str, Any]] = []
    fb_rows: list[dict[str, Any]] = []

    def _want(name: str) -> bool:
        return wanted is None or name in wanted

    with stats.install():
        if args.perturb == "no_pins":
            cs = golden.make(**golden.SCENARIOS["winter_single_dhw"])
            opt_rows.append(_run_opt_case("pin_release_null", cs, stats, tracker, ref_proc))
        elif args.perturb == "cap_repair_cold":
            cs = _make_cap_repair_case(vol_l=50.0, tank_c=25.0, max_c=70.0, weather="winter_mild")
            opt_rows.append(_run_opt_case("cap_repair_cold_null", cs, stats, tracker, ref_proc))
        elif args.perturb == "cap_repair_35l":
            cs = _make_cap_repair_case(vol_l=35.0, tank_c=44.5, max_c=45.0, weather="winter_mild")
            opt_rows.append(_run_opt_case("cap_repair_35l", cs, stats, tracker, ref_proc))
        elif args.perturb == "fallback_capped":
            cs = golden.make(**golden.SCENARIOS["winter_single_dhw"])
            fb_rows.append(
                asyncio.run(
                    _run_worker_fallback(
                        "worker_fallback_capped_null",
                        cs,
                        tracker,
                        ref_proc,
                        initial_fallbacks=coord_mod.WORKER_FALLBACK_CAP,
                    )
                )
            )
        else:
            # 1. Null control for manual pins
            if _want("pin_release_null"):
                cs = golden.make(**golden.SCENARIOS["winter_single_dhw"])
                opt_rows.append(_run_opt_case("pin_release_null", cs, stats, tracker, ref_proc))

            # 2. Natural safety release (optimizer.py:4584)
            if _want("pin_release_natural"):
                cs = golden.make(**golden.SCENARIOS["winter_single_dhw"])
                n = len(cs["prices"])
                opt_rows.append(
                    _run_opt_case(
                        "pin_release_natural", cs, stats, tracker, ref_proc,
                        space_pins=np.zeros(n, dtype=float),
                    )
                )

            # 3. Natural attempt with 4 separated off-blocks (check if 4615 triggers naturally)
            if _want("pin_abandon_natural_attempt"):
                cs = golden.make(**golden.SCENARIOS["winter_single_dhw"])
                n = len(cs["prices"])
                pins = np.full(n, np.nan, dtype=float)
                for start in (0, 14, 28, 42, 56):
                    pins[start : min(n, start + 12)] = 0.0
                opt_rows.append(
                    _run_opt_case(
                        "pin_abandon_natural_attempt", cs, stats, tracker, ref_proc,
                        space_pins=pins,
                    )
                )

            # 4. Deterministic exhaustion of _SAFETY_REPAIR_ROUNDS (optimizer.py:4615), matching tests/manual_plan.py:1343
            for lbl, scen in (
                ("pin_abandon_forced_1z", "winter_single_dhw"),
                ("pin_abandon_forced_2z", "winter_two_zone_dhw"),
            ):
                if not _want(lbl):
                    continue
                cs = golden.make(**golden.SCENARIOS[scen])
                n = len(cs["prices"])
                orig_safe = opt_mod.HeatPumpOptimizer._safety_release_steps

                def _one_per_round(self_o, res, floors, sp, dp):
                    if sp is None:
                        return [], []
                    free = [
                        i for i in range(len(sp))
                        if not math.isnan(float(sp[i])) and float(sp[i]) < 0.5
                    ]
                    return (free[:1], [])

                opt_mod.HeatPumpOptimizer._safety_release_steps = _one_per_round
                try:
                    opt_rows.append(
                        _run_opt_case(
                            lbl, cs, stats, tracker, ref_proc,
                            space_pins=np.zeros(n, dtype=float),
                        )
                    )
                finally:
                    opt_mod.HeatPumpOptimizer._safety_release_steps = orig_safe

            # 5. Natural throttled buffer cap repair (optimizer.py:4654 & 5061)
            if _want("cap_repair_cold_null"):
                cs = _make_cap_repair_case(vol_l=50.0, tank_c=25.0, max_c=70.0, weather="winter_mild")
                opt_rows.append(_run_opt_case("cap_repair_cold_null", cs, stats, tracker, ref_proc))
            if _want("cap_repair_v3"):
                cs = _make_cap_repair_case(vol_l=50.0, tank_c=44.5, max_c=45.0, weather="winter_mild")
                opt_rows.append(_run_opt_case("cap_repair_v3", cs, stats, tracker, ref_proc))

            # 6. Verify valve hold candidate re-solve (optimizer.py:4643) as sanity check
            if _want("valve_hold_check"):
                cs = golden.make(**golden.SCENARIOS["valve_storage_smart_write"])
                opt_rows.append(_run_opt_case("valve_hold_check", cs, stats, tracker, ref_proc))

            # 7. coordinator.py:1665 ProcessWorkerUnavailable executor fallback on real asyncio loop
            for lbl, scen, init_fb in (
                ("worker_fallback_capped_null", "winter_single_dhw", coord_mod.WORKER_FALLBACK_CAP),
                ("worker_fallback_single", "winter_single_dhw", 0),
                ("worker_fallback_two_zone", "winter_two_zone_dhw", 0),
                ("worker_fallback_wood_coil", "wood_coil", 0),
            ):
                if not _want(lbl):
                    continue
                cs = golden.make(**golden.SCENARIOS[scen])
                fb_rows.append(
                    asyncio.run(
                        _run_worker_fallback(lbl, cs, tracker, ref_proc, initial_fallbacks=init_fb)
                    )
                )

    print("\n=== OPTIMIZE CALL-SITE TABLE ===")
    for r in opt_rows:
        print(
            f"{r['case']:30s} msm={r['msm']:2d} lbf={r['lbfgsb']:3d} sse={r['total_sse']:6d} "
            f"valved={r['valved_calls']:7d} safe={r['safety_calls']} cap={r['cap_repair_calls']}/{r['cap_repair_solves']} "
            f"rel={r['released_space']}/{r['released_dhw']} cpu={r['proc_ms']:8.2f}ms "
            f"pi={r['pi_s']:6.2f}s ref_x={r['ref_x']:5.1f} hits={r['line_hits']}"
        )

    print("\n=== WORKER FALLBACK TABLE (real asyncio + ThreadPoolExecutor) ===")
    for r in fb_rows:
        print(
            f"{r['case']:30s} inproc={r['in_proc_calls']} raised={str(r['raised']):12s} "
            f"fb={r['worker_fallbacks_after']} wall={r['wall_ms']:7.1f}ms exec={r['exec_cpu_ms']:7.1f}ms "
            f"max_gap={r['max_gap_ms']:6.2f}ms starv={r['starvation_share']:.4f} "
            f"tf={r['thread_factor']:.3f} hits={r['line_hits']}"
        )

    for key in ("opt_4554", "opt_4584", "opt_4615", "opt_4643", "opt_4654", "opt_5061", "coord_1642", "coord_1665"):
        print(f"RESULT line_hit_{key}={tracker.hits.get(key, 0)} count")

    tot_opt_proc = sum(r["proc_ms"] for r in opt_rows)
    tot_opt_thr = sum(r["thr_ms"] for r in opt_rows)
    tot_fb_adj = sum(r["adj_proc_ms"] for r in fb_rows)
    tot_fb_loop = sum(r["loop_cpu_ms"] for r in fb_rows)
    tot_fb_exec = sum(r["exec_cpu_ms"] for r in fb_rows)
    denom = tot_opt_thr + tot_fb_loop
    tf = (tot_opt_proc + tot_fb_adj) / denom if denom > 0 else 1.0

    if opt_rows:
        print(f"RESULT max_opt_msm={max(r['msm'] for r in opt_rows)} count")
        print(f"RESULT max_opt_sse={max(r['total_sse'] for r in opt_rows)} sse")
        print(f"RESULT max_opt_valved_calls={max(r['valved_calls'] for r in opt_rows)} count")
        print(f"RESULT max_opt_pi_s={max(r['pi_s'] for r in opt_rows):.3f} s")
        print(f"RESULT max_cap_repair_solves={max(r['cap_repair_solves'] for r in opt_rows)} count")
    if fb_rows:
        print(f"RESULT max_fb_gap_ms={max(r['max_gap_ms'] for r in fb_rows):.2f} ms")
        print(f"RESULT subtracted_exec_cpu_ms={tot_fb_exec:.2f} ms")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")

    if args.json_out:
        Path(args.json_out).write_text(
            json.dumps(
                {
                    "ref_proc_ms": ref_proc,
                    "load1_start": load_start,
                    "line_hits": dict(tracker.hits),
                    "opt_rows": opt_rows,
                    "fb_rows": fb_rows,
                },
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
