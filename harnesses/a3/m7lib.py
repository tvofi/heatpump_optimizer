"""Shared helpers for the M7 counter-hole harnesses (finder sub-seat a3).

Run a harness from the worktree root:  PYTHONPATH=tests/hastub python3 harnesses/<name>.py
Every plant is applied to a temp COPY of custom_components/heatpump_optimizer, never in place.
The reading is tools/audit/archscore/vector.py's own ``measure(root, only=...)``, so the counter is
measured exactly as score.py measures it (flattened coordinator, counters on).
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "VECLIB_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

REPO = Path.cwd()
if not (REPO / "tools/audit/archscore/vector.py").exists():
    raise SystemExit("run from the worktree root")
sys.path.insert(0, str(REPO / "tools" / "audit"))

from archscore import vector  # noqa: E402

PKG = "custom_components/heatpump_optimizer"


def fresh(tmp: Path, name: str) -> Path:
    root = tmp / name
    shutil.copytree(REPO / PKG, root / PKG, ignore=shutil.ignore_patterns("__pycache__"))
    return root


def edit(root: Path, rel: str, anchor: str, new: str) -> None:
    p = root / PKG / rel
    t = p.read_text()
    assert t.count(anchor) == 1, f"anchor occurs {t.count(anchor)}x in {rel}: {anchor[:60]!r}"
    p.write_text(t.replace(anchor, new))


def append(root: Path, rel: str, code: str) -> None:
    p = root / PKG / rel
    p.write_text(p.read_text() + "\n\n" + code.strip("\n") + "\n")


def read(root: Path, metric: str, job: str | None = None):
    v = vector.measure(root, only={job or metric})
    err = {k: x for k, x in v.items() if k.endswith("_error")}
    if err:
        raise SystemExit(f"metric error: {err}")
    return v[metric]


def run(metric: str, arms: dict, job: str | None = None) -> dict:
    """arms: name -> callable(root) applying the plant (None for the baseline). Prints one RESULT line per arm."""
    out = {}
    with tempfile.TemporaryDirectory(prefix="m7a3-") as t:
        tmp = Path(t)
        for name, apply in arms.items():
            root = fresh(tmp, name)
            if apply is not None:
                apply(root)
            out[name] = read(root, metric, job)
            print(f"RESULT {metric} [{name}] = {out[name]}", flush=True)
    return out


def verdict(res: dict, control: str, respelled: list[str], base: str = "baseline") -> None:
    ok_control = res[control] > res[base]
    holes = [r for r in respelled if res[r] == res[base]]
    print(f"control moves the counter: {ok_control} ({res[base]} -> {res[control]})")
    for r in respelled:
        print(f"respelled [{r}]: {res[base]} -> {res[r]} {'(HOLE: counter did not move)' if r in holes else '(seen)'}")
    print("HOLE" if ok_control and holes else "NO-HOLE")


def run_multi(metrics: list[str], job: str, arms: dict) -> dict:
    """As ``run``, reading several metrics one job fills. Returns name -> {metric: value}."""
    out = {}
    with tempfile.TemporaryDirectory(prefix="m7a3-") as t:
        tmp = Path(t)
        for name, apply in arms.items():
            root = fresh(tmp, name)
            if apply is not None:
                apply(root)
            v = vector.measure(root, only={job})
            err = {k: x for k, x in v.items() if k.endswith("_error")}
            if err:
                raise SystemExit(f"metric error: {err}")
            out[name] = {m: v[m] for m in metrics}
            print(f"RESULT [{name}] " + " ".join(f"{m}={v[m]}" for m in metrics), flush=True)
    return out
