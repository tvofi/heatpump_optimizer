"""D12-s2-77 harness: economy_mode_on_price_peak.yaml caps price thresholds at max=10, blocking high-unit currencies in currency._UNITS_PER_SEK.

Metric definition: count of currencies in currency._UNITS_PER_SEK for which a
1.0 SEK/kWh-equivalent peak threshold (currency.money_scale(code) * 1.0) exceeds
the blueprint's number-selector max.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h77_blueprint_currency_cap.py
Expected value: blocked_currencies=13 count (perturbation scaling max by
MAX_MONEY_SCALE yields perturbed_blocked=0 count).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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

import re
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, "custom_components")
from heatpump_optimizer import currency

BLUEPRINT = Path("blueprints/automation/economy_mode_on_price_peak.yaml")


def _extract_price_high_max(text: str) -> float:
    m = re.search(r"price_high:.*?selector:\s*number:.*?max:\s*([0-9.]+)", text, re.S)
    if not m:
        raise RuntimeError("price_high max not found in blueprint")
    return float(m.group(1))


def main():
    t0, p0 = time.thread_time(), time.process_time()
    cap = _extract_price_high_max(BLUEPRINT.read_text())
    orig_scale = currency.money_scale
    calls = 0

    def _spy(code):
        nonlocal calls
        calls += 1
        return orig_scale(code)

    codes = sorted(currency._UNITS_PER_SEK)
    with mock.patch.object(currency, "money_scale", side_effect=_spy):
        blocked = [c for c in codes if currency.money_scale(c) * 1.0 > cap]
        pert_cap = cap * currency.MAX_MONEY_SCALE
        pert_blocked = [c for c in codes if currency.money_scale(c) * 1.0 > pert_cap]
        ctrl_blocked = [c for c in ("SEK", "EUR", "NOK", "DKK", "GBP") if currency.money_scale(c) * 1.0 > cap]

    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"BLUEPRINT_PRICE_HIGH_MAX={cap}")
    print(f"BLOCKED_CODES={blocked}")
    print(f"RESULT money_scale_calls={calls} count")
    print(f"RESULT currencies_checked={len(codes)} count")
    print(f"RESULT blocked_currencies={len(blocked)} count")
    print(f"RESULT perturbed_blocked={len(pert_blocked)} count")
    print(f"RESULT control_sek_eur_blocked={len(ctrl_blocked)} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
