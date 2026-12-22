#!/usr/bin/env python3
"""D14-s1 detector for N-order-coupling (C8, C20, C30, C42, C50, C61).

Metric: count of destructively-consumed shared interval/tracker attributes read
by multiple sibling functions plus order-permutation divergence probes.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_order_coupling.py
Expected: divergent_pairs count on baseline; increases under --perturb.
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
import ast
from datetime import datetime, timedelta, timezone

from custom_components.heatpump_optimizer import const
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from tests.harness import FakeEntry, FakeHass


def _scan_destructive_shared_intervals(pkg: Path) -> tuple[list[str], list[str]]:
    """Enumerate methods named _close_*/consume*/drain*/take*/pop* and sibling readers of the mutated attrs."""
    destructors: dict[str, set[str]] = {}
    readers: dict[str, set[str]] = {}
    destr_names = ("_close_", "consume", "drain", "take_", "flush", "_pop_")
    for py in sorted(pkg.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            qual = f"{py.as_posix()}:{fn.lineno}:{fn.name}"
            is_destr = any(tok in fn.name for tok in destr_names)
            for node in ast.walk(fn):
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in ("self", "coord"):
                    attr = node.attr
                    if not any(k in attr for k in ("interval", "sample", "window", "pending", "accum", "last_", "queue", "hold")):
                        continue
                    key = f"{py.name}:{attr}"
                    if is_destr and isinstance(node.ctx, ast.Store):
                        destructors.setdefault(key, set()).add(qual)
                    elif isinstance(node.ctx, ast.Load):
                        readers.setdefault(key, set()).add(qual)
    seams: list[str] = []
    destr_list: list[str] = []
    for key, dset in sorted(destructors.items()):
        rset = readers.get(key, set()) - dset
        destr_list.append(f"{key} destructors={len(dset)}")
        if len(rset) >= 2:
            seams.append(f"COUPLED {key} destructors={sorted(dset)[:2]} sibling_readers={len(rset)}")
    return destr_list, seams


def _probe_close_fabric_interval_order(*, perturb: bool, clean: bool) -> tuple[int, str]:
    """Check whether calling _close_fabric_interval twice or before a sibling reader loses the interval."""
    hass = FakeHass()
    hass.states.set("sensor.indoor", "21.0")
    hass.states.set("sensor.outdoor", "0.0")
    entry = FakeEntry(data={
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
    }, entry_id="d14_order_probe")
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    if not hasattr(coord, "_close_fabric_interval"):
        return 0, "no_close_fabric_interval"
    t0 = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
    if clean:
        # Clean synthetic non-destructive snapshot pair: order does not matter.
        state = {"dt": 0.5}
        r1 = (state["dt"], state["dt"])
        r2 = (state["dt"], state["dt"])
        if perturb:
            v1 = state.pop("dt", None)
            v2 = state.get("dt")
            return int((v1, v2) != r1), f"clean_perturb={(v1, v2)}"
        return int(r1 != r2), f"clean_order_ok={r1}"

    # Seed _last_house_sample, _last_house_sample_time, and space power so _close_fabric_interval closes a real interval.
    from custom_components.heatpump_optimizer.thermal_model import ThermalState
    from unittest import mock
    from homeassistant.util import dt as dt_util
    now = dt_util.now()
    coord._last_house_sample = ThermalState()
    coord._last_house_sample_time = now - timedelta(minutes=30)
    with mock.patch.object(coord, "_interval_space_power", return_value=1.5):
        seen_reader_first = coord._last_house_sample
        iv1 = coord._close_fabric_interval()
        seen_reader_after = coord._last_house_sample
        diverged = int(iv1 is not None and seen_reader_after is not seen_reader_first)
        if perturb:
            # Perturbation: invoke a second destructive consumer on the already-advanced baseline.
            iv2 = coord._close_fabric_interval()
            diverged += int(iv1 is not None and iv2 is None)
    return diverged, f"iv1={iv1 is not None} baseline_replaced={seen_reader_after is not seen_reader_first}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Permute/repeat destructive close call")
    ap.add_argument("--clean", action="store_true", help="Non-destructive synthetic control")
    args = ap.parse_args()

    meter = _common.Meter()
    destr_list, seams = ([], []) if args.clean else _scan_destructive_shared_intervals(Path("custom_components/heatpump_optimizer"))
    for s in seams[:25]:
        print(s)

    div, det = _probe_close_fabric_interval_order(perturb=args.perturb, clean=args.clean)
    print(f"PROBE _close_fabric_interval diverged={div} {det}")

    m = meter.finish()
    _common.emit_results([
        ("destructive_interval_attrs", len(destr_list), "count"),
        ("coupled_sibling_seams", len(seams), "count"),
        ("divergent_pairs", div, "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
