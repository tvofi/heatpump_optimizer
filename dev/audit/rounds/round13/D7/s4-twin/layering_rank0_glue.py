#!/usr/bin/env python3
"""Measure layer_violations on baseline and test typing hass in setpoint_check.py.

Metric: count of layer_violations from archscore.metrics.layering.measure and rank-0 modules taking hass/coord or TYPE_CHECKING HA imports.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/layering_rank0_glue.py
Expected: layer_violations=1 count (exact), typed_hass_layer_violations=0 count (exact), typed_hass_dS=+1.0000 score, rank0_ha_like_modules=13 count
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7
"""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import ast
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import score  # noqa: E402
from archscore.metrics import common as C, layering  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    base = layering.measure(ROOT)
    base_v = base["layer_violations"]
    pkg = C.load(str(ROOT))
    edges, _ext, _cross = layering.graph(pkg)

    # Check callers of setpoint_check (verify no pure module reaches HA through it).
    sc_callers = sorted(m for m, dsts in edges.items() if "setpoint_check" in dsts)
    rank0 = set(base["details"]["layers"][0])
    sc_caller_ranks = {m: (0 if m in rank0 else 2 if m in base["details"]["layers"][2] else 1) for m in sc_callers}

    # Check all rank-0 modules taking hass/coord/coordinator or TYPE_CHECKING homeassistant imports.
    ha_like = []
    for m in sorted(rank0):
        mod = pkg.mods[m]
        tc_ha = any(
            isinstance(n, ast.ImportFrom)
            and id(n) in pkg.type_checking_imports
            and n.module
            and n.module.startswith("homeassistant")
            for n in ast.walk(mod.tree)
        )
        ha_arg = any(
            a.arg in ("hass", "coord", "coordinator")
            for n in ast.walk(mod.tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            for a in n.args.args + n.args.kwonlyargs
        )
        if tc_ha or ha_arg:
            ha_like.append(m)

    # Perturbation: add runtime `from homeassistant.core import HomeAssistant` and type `hass: HomeAssistant`
    # in a temp copy of setpoint_check.py (zero decoupling of dependencies).
    with tempfile.TemporaryDirectory(prefix="d7-s4-lay-") as tmp:
        copy_root = Path(tmp)
        shutil.copytree(ROOT / C.PKG_REL, copy_root / C.PKG_REL, ignore=shutil.ignore_patterns("__pycache__"))
        sc_path = copy_root / C.PKG_REL / "setpoint_check.py"
        text = sc_path.read_text()
        assert "hass: Any," in text and "from .issues import" in text
        text = text.replace(
            "from typing import Any, Callable\n",
            "from typing import Any, Callable\n\nfrom homeassistant.core import HomeAssistant\n",
            1,
        ).replace("hass: Any,", "hass: HomeAssistant,")
        sc_path.write_text(text)
        C.reset_caches()
        pert = layering.measure(copy_root)

    # Null control: verify drift.py (genuinely pure) stays rank 0 with 0 violations.
    drift_rank = 0 if "drift" in base["details"]["layers"][0] else -1
    drift_viol = sum(1 for v in base["details"]["violations"] if v.startswith("drift "))

    w = score.weights()
    ds = score.term(w["layer_violations"], base_v, pert["layer_violations"])

    print(f"VIOLATIONS {base['details']['violations']}")
    print(f"SETPOINT_CHECK_CALLERS {sc_caller_ranks}")
    print(f"RANK0_HA_LIKE {ha_like}")
    print(f"RESULT layer_violations={base_v} count")
    print(f"RESULT typed_hass_layer_violations={pert['layer_violations']} count")
    print(f"RESULT typed_hass_dS={ds:.4f} score")
    print(f"RESULT rank0_ha_like_modules={len(ha_like)} count")
    print(f"RESULT setpoint_check_pure_callers={sum(1 for r in sc_caller_ranks.values() if r == 0)} count")
    print(f"RESULT null_control_drift_rank={drift_rank} rank")
    print(f"RESULT null_control_drift_violations={drift_viol} count")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
