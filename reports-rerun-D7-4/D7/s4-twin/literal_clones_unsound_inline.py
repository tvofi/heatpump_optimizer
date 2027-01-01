#!/usr/bin/env python3
"""Measure false literal_clone_copies caused by literal_clones._local_specs unsound inlining.

Metric: literal_clone_copies produced by literal_clones._local_specs inlining mutated containers and impure calls (plus non-declaration specs accepted by is_spec).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/literal_clones_unsound_inline.py
Expected: baseline_total=97 count, patched_local_specs_total=90 count (delta=-7), non_declaration_total=13 count, control_local_hop_kept=1 count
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
import sys
import tempfile
import time
from pathlib import Path
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from archscore import score  # noqa: E402
from archscore.metrics import common as C, literal_clones as LC  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


_MUTATING_METHODS = frozenset(
    {"append", "extend", "insert", "pop", "remove", "clear", "sort", "reverse", "update", "setdefault", "add", "discard"}
)


def _strict_local_specs(fn: ast.AST, is_spec) -> dict[str, ast.AST]:
    """Like LC._local_specs, but excludes locals mutated in-place or bound to calls/runtime expressions."""
    raw = _ORIG_LOCAL_SPECS(fn, is_spec)
    mutated: set[str] = set()
    for n in ast.walk(fn):
        if (
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr in _MUTATING_METHODS
            and isinstance(n.func.value, ast.Name)
        ):
            mutated.add(n.func.value.id)
        elif isinstance(n, ast.Subscript) and isinstance(n.ctx, (ast.Store, ast.Del)) and isinstance(n.value, ast.Name):
            mutated.add(n.value.id)
    out = {}
    for k, v in raw.items():
        if k in mutated:
            continue
        # Only inline pure literal/container/constant-op values, never calls like time.monotonic().
        if any(isinstance(y, ast.Call) for y in ast.walk(v)):
            continue
        out[k] = v
    return out


_ORIG_LOCAL_SPECS = LC._local_specs


def _is_non_decl_class(members: list[tuple[str, int]], pkg_dir: Path) -> str | None:
    m0, ln0 = members[0]
    line = (pkg_dir / f"{m0}.py").read_text().splitlines()[ln0 - 1]
    if "np.asarray(" in line:
        return "mutated_local_list"
    if "time.monotonic()" in line or "began" in line:
        return "impure_local_call"
    if "dt_util.now()" in line:
        return "runtime_clock_call"
    if 'run["zone_air"][0, :, -1]' in line:
        return "subscript_slice_tuple"
    return None


def _null_control_local_hop() -> int:
    """Confirm patched _local_specs still catches a genuine constant local hop (red-team 43 shape)."""
    code = (
        "def _number(a, b, c, unit):\n"
        "    return (a, b, c, unit)\n"
        "def f1():\n"
        "    return _number(15, 28, 0.5, 'C')\n"
        "def f2():\n"
        "    lo = 15\n"
        "    return _number(lo, 28, 0.5, 'C')\n"
    )
    with tempfile.TemporaryDirectory(prefix="d7-s4-lc-ctrl-") as tmp:
        pkg = Path(tmp) / "custom_components" / "heatpump_optimizer"
        pkg.mkdir(parents=True)
        (pkg / "__init__.py").write_text("")
        (pkg / "sample.py").write_text(code)
        C.reset_caches()
        with mock.patch.object(LC, "_local_specs", side_effect=_strict_local_specs):
            return LC.measure(Path(tmp))["value"]


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    pkg_dir = ROOT / "custom_components" / "heatpump_optimizer"
    base_specs = LC.specs(ROOT)
    base_total = sum(len(v) for v in base_specs.values())

    by_kind: dict[str, int] = {}
    for _k, members in base_specs.items():
        kind = _is_non_decl_class(members, pkg_dir)
        if kind:
            by_kind[kind] = by_kind.get(kind, 0) + len(members)
            print(f"NON_DECL {kind} n={len(members)} {members}")

    # Perturbation: patch LC._local_specs to reject mutated locals and call-valued locals.
    C.reset_caches()
    with mock.patch.object(LC, "_local_specs", side_effect=_strict_local_specs):
        pert_specs = LC.specs(ROOT)
    pert_total = sum(len(v) for v in pert_specs.values())

    # Also measure with C21 INLINE_LOCALS=False for comparison (shows how much comes from _local_specs vs module constants).
    C.reset_caches()
    with mock.patch.object(LC, "INLINE_LOCALS", False):
        no_inline_total = LC.measure(ROOT)["value"]

    ctrl_val = _null_control_local_hop()
    w = score.weights()
    ds = score.term(w["literal_clone_copies"], base_total, pert_total)

    print(f"RESULT baseline_total={base_total} count")
    print(f"RESULT baseline_classes={len(base_specs)} count")
    print(f"RESULT patched_local_specs_total={pert_total} count")
    print(f"RESULT patched_local_specs_delta={pert_total - base_total} count")
    print(f"RESULT patched_local_specs_dS={ds:.4f} score")
    print(f"RESULT inline_locals_false_total={no_inline_total} count")
    print(f"RESULT mutated_local_list_copies={by_kind.get('mutated_local_list', 0)} count")
    print(f"RESULT impure_local_call_copies={by_kind.get('impure_local_call', 0)} count")
    print(f"RESULT runtime_clock_call_copies={by_kind.get('runtime_clock_call', 0)} count")
    print(f"RESULT subscript_slice_tuple_copies={by_kind.get('subscript_slice_tuple', 0)} count")
    print(f"RESULT non_declaration_total={sum(by_kind.values())} count")
    print(f"RESULT control_local_hop_kept={1 if ctrl_val == 2 else 0} count")
    print(f"RESULT control_local_hop_value={ctrl_val} count")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
