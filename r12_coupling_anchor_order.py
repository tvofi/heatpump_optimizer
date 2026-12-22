#!/usr/bin/env python3
"""N-order-coupling / N-period-rollover detector for flow_lift.advance_coupling in coordinator._record_accuracy.

Metric: wood-tank rate (K/h) and resulting coupling_phi sample folded into
FlowCurveBias.coupling after one cycle with no pending prediction (e.g., failed
or skipped solve), driven through coordinator.HeatPumpOptimizerCoordinator._record_accuracy.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/r12_coupling_anchor_order.py
Perturbation: --arm advance-every-cycle calls coord._flow_bias.advance_coupling(now, wood_c)
on every _record_accuracy cycle (matching _defrost_window.close(now) on line 9734),
moving dt_h from 0.50 h back to 0.25 h and d_wood_k_per_h from 2.00 to 8.00 K/h.
Expected on baseline 3b7bae2f98: base dt_h=0.50 h, d_wood=2.00 K/h, phi=0.0328 (3.76x low);
advance-every-cycle dt_h=0.25 h, d_wood=8.00 K/h, phi=0.1234. Tolerance: +-0.001.
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_nswap


def run_arm(advance_every_cycle: bool) -> tuple[float, float, float, float]:
    from homeassistant.util import dt as dt_util
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import coordinator as cm
    from heatpump_optimizer import flow_lift

    hass = FakeHass()
    entry = FakeEntry(
        data={},
        options={
            "topology_layout": "two_tank_4way",
            "two_zone_mode": "on",
            "mixing_valve_mode": "smart_write",
            "wood_furnace_enabled": True,
            "external_heat_enabled": True,
            "tank_coupling": "joined",
            "pump_inlet": "joining_pipe",
            "wood_tank_volume": 500,
            "buffer_tank_volume": 200,
            "buffer_tank_temp_entity": "sensor.buf",
            "wood_tank_top_entity": "sensor.wt",
            "wood_tank_bottom_entity": "sensor.wb",
            "heat_pump_supply_temp_entity": "sensor.sup",
            "heat_pump_power_entity": "sensor.pwr",
            "optimization_interval": 15,
        },
    )
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    coord._flow_bias.observe_temps(55.0, heat_output_kw=8.0, returned=40.0)
    coord._measured_power = 2.5
    coord._current_state.outdoor_temperature = 0.0
    coord._current_state.buffer_tank_temperature = 50.0
    coord._current_action = {"power": 2.5, "dhw_power": 0.0}
    coord._thermal_params.charge_offset_space_k = 5.0

    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
    # Cycle 0 (t=0): normal pending -> sets initial anchor at t=15m when cycle 1 runs.
    seq = [
        (t0 + timedelta(minutes=15), 30.0, {"when": t0, "split": (2.5, 0.0), "power": 2.5}),
        # Cycle 2 (t=30m): no pending prediction (failed/skipped solve); wood cooled to 29.0.
        (t0 + timedelta(minutes=30), 29.0, None),
        # Cycle 3 (t=45m): pump heated wood 29.0 -> 31.0 during [30m, 45m].
        (t0 + timedelta(minutes=45), 31.0, {"when": t0 + timedelta(minutes=30), "split": (2.5, 0.0), "power": 2.5}),
    ]
    orig_fold = cm._fold_flow_lift
    seen_rate: list[tuple[float, float] | None] = []

    def spy_fold(c, now, split):
        out = orig_fold(c, now, split)
        seen_rate.append(c._flow_bias.coupling.rate)
        return out

    cm._fold_flow_lift = spy_fold
    try:
        for now, wood_c, pending in seq:
            dt_util.freeze(now)
            coord._current_state.wood_tank_temperature = wood_c
            coord._flow_bias.observe_temps(55.0, heat_output_kw=8.0, returned=40.0)
            coord._pending_prediction = pending
            if advance_every_cycle and pending is None:
                coord._flow_bias.advance_coupling(now, wood_c)
            coord._record_accuracy()
    finally:
        dt_util.freeze(None)
        cm._fold_flow_lift = orig_fold

    rate = seen_rate[-1] if seen_rate and seen_rate[-1] is not None else (0.0, 0.0)
    dt_h, d_wood = rate
    phi = flow_lift.coupling_phi_sample(0.58, d_wood, 0.1, 0.0, 8.0, 5.0, 55.0, 31.0) or 0.0
    # True single-interval rate for [30m, 45m] is (31.0 - 29.0) / 0.25 = 8.0 K/h.
    err_ratio = (8.0 / d_wood) if d_wood > 0 else 0.0
    return dt_h, d_wood, phi, err_ratio


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=("all", "base", "advance-every-cycle"), default="all")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    arms = (("base", False), ("advance-every-cycle", True)) if args.arm == "all" else (
        (("base", False),) if args.arm == "base" else (("advance-every-cycle", True),)
    )
    for label, flag in arms:
        dt_h, d_wood, phi, err = run_arm(flag)
        key = label.replace("-", "_")
        print(f"RESULT {key}_dt_h={dt_h:.4f} h")
        print(f"RESULT {key}_d_wood_k_per_h={d_wood:.4f} K/h")
        print(f"RESULT {key}_coupling_phi={phi:.4f} ratio")
        print(f"RESULT {key}_rate_underestimate_factor={err:.4f} ratio")

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
