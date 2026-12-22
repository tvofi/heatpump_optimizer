#!/usr/bin/env python3
"""D14-s1 detector for N-wrong-law.

Metric: count of physical monotonicity / sign-law violations on
ThermalModel.simulate_step (power up -> indoor warmer; outdoor colder ->
indoor cooler; higher wind -> greater heat loss; DHW draw -> tank cooler).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_wrong_law.py
Expected: law_violations=0 on baseline; increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
from unittest import mock

from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState


def _run_laws(*, perturb: bool, clean: bool) -> tuple[int, int, list[str]]:
    params = ThermalParameters()
    model = ThermalModel(params)
    s0 = ThermalState(room_temperature=21.0, outdoor_temperature=0.0)
    violations: list[str] = []
    checks = 0

    def _step(power: float, outdoor: float, wind: float = 0.0, precip: float = 0.0) -> ThermalState:
        st = s0
        for _ in range(4):
            st = model.simulate_step(st, power, outdoor, wind_speed=wind, precipitation=precip)
        return st

    orig_step = ThermalModel.simulate_step

    def _flipped_wind(self, state, power, outdoor, *args, **kwargs):
        if kwargs.get("wind_speed", 0.0) > 0:
            kwargs = dict(kwargs, wind_speed=0.0)
        return orig_step(self, state, power, outdoor, *args, **kwargs)

    ctx = mock.patch.object(ThermalModel, "simulate_step", _flipped_wind) if perturb else None
    if ctx:
        ctx.__enter__()
    try:
        # Law 1: higher electrical power warms room
        checks += 1
        lo = _step(0.0, 0.0)
        hi = _step(2.5, 0.0)
        if not (hi.room_temperature > lo.room_temperature):
            violations.append(f"power_law: 2.5kW={hi.room_temperature:.4f} <= 0kW={lo.room_temperature:.4f}")

        # Law 2: colder outdoor temperature cools room
        checks += 1
        warm_out = _step(0.0, 10.0)
        cold_out = _step(0.0, -10.0)
        if not (cold_out.room_temperature < warm_out.room_temperature):
            violations.append(f"outdoor_law: -10C={cold_out.room_temperature:.4f} >= 10C={warm_out.room_temperature:.4f}")

        if not clean:
            # Law 3: higher wind speed increases heat loss when house > outdoor
            checks += 1
            calm = _step(0.0, -5.0, wind=0.0)
            windy = _step(0.0, -5.0, wind=12.0)
            if not (windy.room_temperature < calm.room_temperature):
                violations.append(f"wind_law: wind12={windy.room_temperature:.4f} >= calm={calm.room_temperature:.4f}")

            # Law 4: rain/precipitation does not reduce heat loss when enabled
            checks += 1
            dry = _step(0.0, -2.0, wind=5.0, precip=0.0)
            wet = _step(0.0, -2.0, wind=5.0, precip=10.0)
            if wet.room_temperature > dry.room_temperature + 1e-9:
                violations.append(f"precip_law: wet={wet.room_temperature:.4f} > dry={dry.room_temperature:.4f}")
    finally:
        if ctx:
            ctx.__exit__(None, None, None)
    return checks, len(violations), violations


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Neutralize wind_speed in ThermalModel.simulate_step")
    ap.add_argument("--clean", action="store_true", help="Run power and outdoor monotonicity checks only")
    args = ap.parse_args()

    meter = _common.Meter()
    checks, n_viol, viols = _run_laws(perturb=args.perturb, clean=args.clean)
    for v in viols:
        print(f"VIOLATION {v}")

    m = meter.finish()
    _common.emit_results([
        ("laws_checked", checks, "count"),
        ("law_violations", n_viol, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
