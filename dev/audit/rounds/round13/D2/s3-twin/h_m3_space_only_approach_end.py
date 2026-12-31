"""Verify _solve_space_only replays optimal_power instead of heat_space for end state (deferred_energy_cost / predicted_savings).

Metric: end_slab_diff_k (|replay_end.slab_temperature - slab_temp_trajectory[-1]| with real runs.Approach on 3 kW pump).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/h_m3_space_only_approach_end.py [--perturb]
Expected: end_slab_diff_k>0.0 K (baseline), 0.0 K under --perturb (tolerance: ±1e-6).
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
import platform
import resource
import sys
import tempfile
import time
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

_TMP_ROOT = tempfile.mkdtemp(prefix="hpo_m3_ap_")
os.environ["HPO_PLANDATA"] = os.path.join(_TMP_ROOT, "plandata")

import numpy as np

import golden
from profiles import solve_inputs
from heatpump_optimizer import runs as runs_mod
from heatpump_optimizer.optimizer import HeatPumpOptimizer


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap

    spec = dict(golden.SCENARIOS["winter_single_no_dhw"])
    spec["config_overrides"] = {"heat_pump_max_power": 3.0}
    built = golden.make(**spec)
    opt: HeatPumpOptimizer = built["optimizer"]
    # Real Approach: entry ramp draws extra power up to p_max on pause exit (e.g. 2.8 kW entry for 2 quarters)
    approach = runs_mod.Approach(
        entry=np.array([2.8, 2.4]),
        ramp=np.array([0.8, 0.4]),
        age_h=0.0,
        bin_h=0.25,
    )
    si = replace(
        solve_inputs(
            initial_state=built["state"],
            prices=built["prices"],
            outdoor_temps=built["outdoor"],
            wind_speeds=built["wind"],
            precipitation=built["rain"],
            solar_radiation=built["solar"],
            start_time=golden.START,
        ),
        approach=approach,
    )

    orig_replay = opt._replay_end_state
    captured: dict = {}
    calls = 0

    def _spy_replay(initial_state, power_schedule, weather, dt, valve_targets=None):
        nonlocal calls
        calls += 1
        p_used = (
            runs_mod.received(
                power_schedule, 0.0, approach, dt=dt, p_max=opt.model.params.max_electrical_power
            )
            if args.perturb
            else power_schedule
        )
        out = orig_replay(initial_state, p_used, weather, dt, valve_targets=valve_targets)
        captured["end"] = out
        return out

    with mock.patch.object(opt, "_replay_end_state", side_effect=_spy_replay):
        res = opt.optimize(inputs=si)

    end = captured["end"]
    room_diff = abs(end.room_temperature - res.room_temp_trajectory[-1])
    slab_diff = abs(end.slab_temperature - res.slab_temp_trajectory[-1])

    t_proc = time.process_time() - t_proc0
    t_thr = time.thread_time() - t_thr0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - swap0
    tf = t_proc / t_thr if t_thr > 0 else 1.0

    print(f"RESULT perturbed={int(args.perturb)} flag")
    print(f"RESULT hooked_calls={calls} count")
    print(f"RESULT end_room_diff_k={round(room_diff, 6)} K")
    print(f"RESULT end_slab_diff_k={round(slab_diff, 6)} K")
    print(f"RESULT deferred_energy_cost={round(res.deferred_energy_cost, 6)} currency")
    print(f"RESULT predicted_savings={round(res.predicted_savings, 6)} currency")
    print(f"RESULT machine={platform.platform()} info")
    print(f"RESULT thread_factor={round(tf, 4)} ratio")
    print(f"RESULT load1={round(os.getloadavg()[0], 2)} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
