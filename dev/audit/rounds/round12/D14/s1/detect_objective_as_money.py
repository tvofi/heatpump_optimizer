#!/usr/bin/env python3
"""D14-s1 detector for N-objective-as-money.

Metric: absolute delta in published baseline_cost, predicted_cost, and
OptimizationResult.prices when price_risk_lambda shifts from 0.0 (null control)
to 1.0 on identical unknown-price steps with price_sigma=2.0.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_objective_as_money.py
Expected: money_leak_seams=0 on baseline; increases under --perturb.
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
from datetime import datetime, timezone
from unittest import mock

import numpy as np

from custom_components.heatpump_optimizer.optimizer import ForecastSeries, HeatPumpOptimizer, OptimizationConfig, SolveInputs
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState


def _run_solve(*, lam: float, perturb: bool) -> dict[str, object]:
    n = 16
    params = ThermalParameters()
    model = ThermalModel(params)
    cfg = OptimizationConfig(horizon_hours=8.0, price_risk_lambda=lam)
    opt = HeatPumpOptimizer(model, cfg)
    raw = np.full(n, 1.0, dtype=float)
    sigma = np.full(n, 2.0, dtype=float)
    known = np.zeros(n, dtype=bool)
    inp = SolveInputs(
        state=ThermalState(),
        forecast=ForecastSeries(
            prices=raw,
            outdoor_temps=np.full(n, 0.0, dtype=float),
            wind_speeds=np.zeros(n, dtype=float),
            precipitation=np.zeros(n, dtype=float),
            solar_radiation=np.zeros(n, dtype=float),
            price_known=known,
            price_sigma=sigma,
        ),
        start_time=datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc),
    )
    if perturb:
        # Perturbation: overwrite _stash_price_horizon output onto raw_prices consumer via OptimizationResult.
        orig_stash = HeatPumpOptimizer._stash_price_horizon

        def _leaky_stash(self, initial_state, n_steps, price_known, price_sigma, prices, pv_surplus):
            res = orig_stash(self, initial_state, n_steps, price_known, price_sigma, prices, pv_surplus)
            # Mutate the caller's raw_prices array in place so money figures absorb the risk premium.
            prices[:] = res
            return res

        with mock.patch.object(HeatPumpOptimizer, "_stash_price_horizon", _leaky_stash):
            out = opt.optimize(inputs=inp)
    else:
        out = opt.optimize(inputs=inp)
    return {
        "baseline_cost": float(out.baseline_cost),
        "predicted_cost": float(out.predicted_cost),
        "dhw_heating_cost": float(getattr(out, "dhw_heating_cost", 0.0)),
        "prices_max": float(np.max(out.prices)) if getattr(out, "prices", None) is not None and len(out.prices) else 0.0,
        "deferred_energy_cost": float(getattr(out, "deferred_energy_cost", 0.0)),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Let _stash_price_horizon leak risk premium into raw money prices")
    ap.add_argument("--clean", action="store_true", help="Run null control (lambda=0 vs lambda=0)")
    args = ap.parse_args()

    meter = _common.Meter()
    null_arm = _run_solve(lam=0.0, perturb=False)
    test_lam = 0.0 if args.clean else 1.0
    test_arm = _run_solve(lam=test_lam, perturb=args.perturb)

    # Check whether prices_max or baseline_cost jumped above raw price 1.0 due to risk premium.
    price_leak = abs(float(test_arm["prices_max"]) - float(null_arm["prices_max"])) > 1e-6
    baseline_jump = abs(float(test_arm["baseline_cost"]) - float(null_arm["baseline_cost"])) > 1e-4
    # Note: predicted_cost can legitimately shift if the optimizer chooses a different schedule,
    # whereas raw published prices and constant-temp baseline_cost MUST NOT carry lambda*sigma.
    print(f"NULL {null_arm}")
    print(f"TEST {test_arm}")

    seams = int(price_leak) + int(baseline_jump)
    m = meter.finish()
    _common.emit_results([
        ("null_prices_max", round(float(null_arm["prices_max"]), 4), "money/kWh"),
        ("test_prices_max", round(float(test_arm["prices_max"]), 4), "money/kWh"),
        ("null_baseline_cost", round(float(null_arm["baseline_cost"]), 4), "money"),
        ("test_baseline_cost", round(float(test_arm["baseline_cost"]), 4), "money"),
        ("price_risk_leak", int(price_leak), "count"),
        ("baseline_risk_leak", int(baseline_jump), "count"),
        ("money_leak_seams", seams, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
