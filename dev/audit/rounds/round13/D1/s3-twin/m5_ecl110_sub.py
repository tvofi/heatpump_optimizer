"""D1.M5 harness (D1-s3-78): ECL110 MQTT state subscription failure is logged only at DEBUG with no retry.

Metric: count of WARNING/ERROR log records emitted when mqtt.async_subscribe fails at setup.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_ecl110_sub.py
Expected: RESULT silent_sub_failures=1 count (tolerance: exact) | RESULT warning_or_error_logs=0 count
Perturbation: --perturb patches coordinator._async_setup_ecl110_state_subscription handler to log at WARNING (silent_sub_failures drops to 0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import logging
import sys
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, "custom_components")
from heatpump_optimizer import coordinator


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


async def _run(perturb: bool) -> tuple[int, int]:
    records: list[tuple[str, str]] = []

    class _Cap(logging.Handler):
        def emit(self, r: logging.LogRecord) -> None:
            records.append((r.levelname, r.getMessage()))

    lg = logging.getLogger("heatpump_optimizer.coordinator")
    handler = _Cap()
    lg.addHandler(handler)
    old_lvl = lg.level
    lg.setLevel(logging.DEBUG)
    try:
        fc = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        fc._ecl110_state_topic = "ecl/state"
        fc._entry_released = False
        fc._unsub_ecl110_state = None
        fc._ctx = SimpleNamespace(_config=SimpleNamespace(ecl110_mqtt_qos=0))
        fc.hass = object()

        async def _boom(*_a: object, **_kw: object) -> object:
            raise RuntimeError("mqtt integration unavailable")

        async def _warn_sub(self: object) -> None:
            try:
                await coordinator.mqtt.async_subscribe(self.hass, self._ecl110_state_topic, lambda _m: None, qos=0)  # type: ignore[attr-defined]
            except Exception as err:
                lg.warning("ECL110 MQTT state subscription failed: %s", err)

        with patch.object(coordinator.mqtt, "async_subscribe", _boom):
            if perturb:
                await _warn_sub(fc)
            else:
                await fc._async_setup_ecl110_state_subscription()
    finally:
        lg.removeHandler(handler)
        lg.setLevel(old_lvl)

    warns = sum(1 for lvl, _m in records if lvl in ("WARNING", "ERROR", "CRITICAL"))
    silent = 1 if (fc._unsub_ecl110_state is None and warns == 0) else 0
    print(f"LOGS={records}")
    return silent, warns


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    silent, warns = asyncio.run(_run(args.perturb))
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    print(f"RESULT silent_sub_failures={silent} count")
    print(f"RESULT warning_or_error_logs={warns} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
