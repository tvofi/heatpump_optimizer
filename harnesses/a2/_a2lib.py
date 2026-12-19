"""Shared helpers for the D7 M7 dead/unused-family counter-hole harnesses (finder sub-seat a2).

Run from the worktree root with PYTHONPATH=tests/hastub. Every plant is applied to a temp COPY of
custom_components/heatpump_optimizer; the working tree is never edited.

``measure(root)`` reads the six zero-floor metrics exactly as ``tools/audit/archscore/vector.py``
does (same flatten, same structure_rows with C5, same public_surface/unread_private_globals calls),
with one speed-only substitution: the clone census (C3 ``gapped_clones``) is stubbed to [] because
``duplication_copies`` is not one of the metrics read here and costs ~18 s per run.
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

REPO = Path.cwd()
if not (REPO / "tools" / "audit" / "archscore" / "vector.py").exists():
    raise SystemExit("run from the worktree root")
sys.path.insert(0, str(REPO / "tools" / "audit"))

from archscore import counters as K  # noqa: E402
from archscore import vector  # noqa: E402
from archscore.metrics import common as C  # noqa: E402
from archscore.metrics import public_surface, footprint  # noqa: E402

PKG = "custom_components/heatpump_optimizer"
K.gapped_clones = lambda S, trees, gap=None: []  # speed only; duplication_copies is not read here


def copy_tree() -> Path:
    d = Path(tempfile.mkdtemp(prefix="a2plant-"))
    shutil.copytree(REPO / PKG, d / PKG, ignore=shutil.ignore_patterns("__pycache__"))
    return d


def edit(root: Path, rel: str, old: str, new: str) -> None:
    p = root / PKG / rel
    s = p.read_text()
    if s.count(old) != 1:
        raise SystemExit(f"anchor not unique in {rel}: {old[:60]!r} ({s.count(old)})")
    p.write_text(s.replace(old, new, 1))


def append(root: Path, rel: str, text: str) -> None:
    p = root / PKG / rel
    p.write_text(p.read_text() + text)


def measure(root: Path, with_footprint: bool = False) -> dict:
    out = {}
    with tempfile.TemporaryDirectory(prefix="a2flat-") as tmp:
        flat = Path(tmp)
        out["_inlined_bases"] = K.flatten(root, flat, inline=True)
        rows = vector.structure_rows(flat)
        for k in ("dead_members", "coordinator_private_reach", "import_cycle_modules",
                  "coordinator_multiassigned_attrs"):
            out[k] = rows[k]
        out["public_unused"] = public_surface.measure(flat)["details"]["unused"]
        out["unread_private_globals"] = K.unread_private_globals(K.trees(flat))
        if with_footprint:
            out["coord_footprint"] = footprint.measure(flat)["coord_footprint"]
        C.reset_caches()
    return out


def show(label: str, m: dict, keys) -> None:
    print(f"RESULT {label}: " + " ".join(f"{k}={m[k]}" for k in keys))
