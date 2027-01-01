#!/usr/bin/env python3
"""Measure external reads of coordinator private attributes through _view() missed by C5.

Metric: count of external reads of HeatPumpOptimizerCoordinator public _view("_...") descriptors missed by counters.passthrough_properties (C5).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/c5_view_blindspot.py
Expected: missed_view_reads=16 count (exact), mode_rewrite_private_reach=0 count (exact, down from 2), mode_rewrite_dS=+1.5850 exact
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
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import counters as K, score, vector  # noqa: E402
from archscore.metrics import common as C  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _view_properties(coord: ast.ClassDef) -> dict[str, str]:
    out: dict[str, str] = {}
    for s in coord.body:
        if (
            isinstance(s, ast.Assign)
            and len(s.targets) == 1
            and isinstance(s.targets[0], ast.Name)
            and isinstance(s.value, ast.Call)
            and isinstance(s.value.func, ast.Name)
            and s.value.func.id == "_view"
            and s.value.args
            and isinstance(s.value.args[0], ast.Constant)
            and isinstance(s.value.args[0].value, str)
        ):
            name = s.targets[0].id
            if not name.startswith("_"):
                out[name] = s.value.args[0].value
    return out


def _external_reads(roles, names: dict[str, str]) -> list[tuple[str, int, str, str]]:
    hits: list[tuple[str, int, str, str]] = []
    for fid, (mod, _cls, fn) in roles.pkg.units.items():
        if not names or roles.is_charged(fid):
            continue
        roots = roles.roots(fid)
        rel = roles.pkg.mods[mod][0]
        for n in ast.walk(fn):
            if (
                isinstance(n, ast.Attribute)
                and isinstance(n.ctx, ast.Load)
                and n.attr in names
                and roles.is_coord(n.value, roots, fid)
            ):
                hits.append((rel, n.lineno, n.attr, names[n.attr]))
            elif (
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id in ("getattr", "hasattr")
                and len(n.args) >= 2
                and isinstance(n.args[1], ast.Constant)
                and n.args[1].value in names
                and roles.is_coord(n.args[0], roots, fid)
            ):
                hits.append((rel, n.lineno, n.args[1].value, names[n.args[1].value]))
    return sorted(hits)


def _private_reach_count(root: Path, passthrough_fn) -> int:
    S = vector.load_structure(root)
    S.seam_metrics = vector._stub_seams
    trees = [(p, C.parsed(p, root)) for p in sorted(S.PACKAGE_DIR.rglob("*.py"))]
    S.module_trees = lambda: trees
    roles = S.CoordinatorRoles(S.Package(trees))
    found = list(S.private_reach_sites(roles))
    coord = roles.pkg.classes.get((S.COORDINATOR_MODULE, S.COORDINATOR_CLASS_NAME))
    through = passthrough_fn(coord) if coord is not None else {}
    for rel, ln, attr, target in _external_reads(roles, through):
        found.append((rel, ln, target, "read", attr))
    return len(found)


_ORIG_PASSTHROUGH = K.passthrough_properties


def _patched_passthrough(coord: ast.ClassDef) -> dict[str, str]:
    out = dict(_ORIG_PASSTHROUGH(coord))
    for name, target in _view_properties(coord).items():
        if target.startswith("_"):
            out[name] = target
    return out


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    S = vector.load_structure(ROOT)
    trees = [(p, C.parsed(p, ROOT)) for p in sorted(S.PACKAGE_DIR.rglob("*.py"))]
    roles = S.CoordinatorRoles(S.Package(trees))
    coord = roles.pkg.classes[(S.COORDINATOR_MODULE, S.COORDINATOR_CLASS_NAME)]

    c5_props = K.passthrough_properties(coord)
    views = _view_properties(coord)
    missed = _external_reads(roles, views)
    baseline_reach = _private_reach_count(ROOT, K.passthrough_properties)
    expanded_reach = _private_reach_count(ROOT, _patched_passthrough)

    # Perturbation 1: rewrite `def mode(self): return self._mode` as `mode = _view("_mode")` in a temp copy.
    old_mode = (
        "    @property\n"
        "    def mode(self) -> str:\n"
        '        """Return current operation mode."""\n'
        "        return self._mode\n"
    )
    new_mode = '    mode = _view("_mode")\n'
    with tempfile.TemporaryDirectory(prefix="d7-s4-c5-") as tmp:
        copy_root = Path(tmp)
        shutil.copytree(ROOT / K.PKG, copy_root / K.PKG, ignore=shutil.ignore_patterns("__pycache__"))
        coord_path = copy_root / K.PKG / "coordinator.py"
        text = coord_path.read_text()
        assert text.count(old_mode) == 1, f"expected 1 mode property, found {text.count(old_mode)}"
        coord_path.write_text(text.replace(old_mode, new_mode, 1))
        C.reset_caches()
        perturbed_reach = _private_reach_count(copy_root, K.passthrough_properties)
        with mock.patch.object(K, "passthrough_properties", side_effect=_patched_passthrough):
            C.reset_caches()
            perturbed_reach_fixed = _private_reach_count(copy_root, K.passthrough_properties)

        # Perturbation 2: rewrite `def mode(self): return getattr(self, "_mode")`.
        alt_mode = (
            "    @property\n"
            "    def mode(self) -> str:\n"
            '        """Return current operation mode."""\n'
            '        return getattr(self, "_mode")\n'
        )
        coord_path.write_text(text.replace(old_mode, alt_mode, 1))
        C.reset_caches()
        getattr_reach = _private_reach_count(copy_root, K.passthrough_properties)

    w = score.weights()
    ds = score.term(w["coordinator_private_reach"], baseline_reach, perturbed_reach)
    for rel, ln, prop, tgt in missed:
        print(f"MISSED {rel}:{ln} {prop} -> {tgt}")
    print(f"RESULT c5_props={len(c5_props)} count")
    print(f"RESULT public_view_props={len(views)} count")
    print(f"RESULT missed_view_reads={len(missed)} count")
    print(f"RESULT baseline_private_reach={baseline_reach} count")
    print(f"RESULT mode_view_rewrite_private_reach={perturbed_reach} count")
    print(f"RESULT mode_view_rewrite_dS={ds:.4f} score")
    print(f"RESULT mode_getattr_rewrite_private_reach={getattr_reach} count")
    print(f"RESULT patched_c5_baseline_private_reach={expanded_reach} count")
    print(f"RESULT patched_c5_mode_view_private_reach={perturbed_reach_fixed} count")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
