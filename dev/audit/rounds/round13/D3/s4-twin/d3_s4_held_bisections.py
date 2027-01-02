#!/usr/bin/env python3
"""Verify D3-s4-75: valve_store.py:40 CONST (HELD_BISECTIONS = 40 -> 80) is NOT equivalent under env_drift.py --all.

Metric definition: number of golden scenarios drifted under `tests/env_drift.py --capture <tree> <out> --all` judged by `env_drift.judge_drift` against the unmutated baseline capture when `valve_store.HELD_BISECTIONS` is changed from 40 to 80 (mutant) vs kept at 40 (null control).
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_held_bisections.py --perturb mutant --baseline-json <baseline.json>
Expected value: env_drift_drifted=0 (baseline / --perturb null), env_drift_drifted=2 (--perturb mutant).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

ROOT = Path.cwd()
BASELINE_SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
TARGET_REL = "custom_components/heatpump_optimizer/valve_store.py"
OLD_LINE = "HELD_BISECTIONS = 40"
NEW_LINE = "HELD_BISECTIONS = 80"


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text(encoding="utf-8").splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def _capture(copy_dir: Path, out_json: Path, tmp_dir: Path, timeout_s: int) -> tuple[int, float, str]:
    env = {
        **os.environ,
        "TMPDIR": str(tmp_dir),
        "PYTHONPATH": str(copy_dir / "tests" / "hastub"),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    t0 = time.monotonic()
    p = subprocess.run(
        [sys.executable, str(copy_dir / "tests" / "env_drift.py"), "--capture", str(copy_dir), str(out_json), "--all"],
        cwd=copy_dir,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout_s,
    )
    return p.returncode, time.monotonic() - t0, (p.stdout + "\n" + p.stderr).strip()


def _diff_leaves(a: object, b: object, prefix: str = "") -> list[tuple[str, object, object]]:
    out: list[tuple[str, object, object]] = []
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            p = f"{prefix}.{k}" if prefix else str(k)
            if k not in a or k not in b:
                out.append((p, a.get(k), b.get(k)))
            else:
                out.extend(_diff_leaves(a[k], b[k], p))
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((f"{prefix}.len", len(a), len(b)))
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                out.extend(_diff_leaves(x, y, f"{prefix}[{i}]"))
    elif a != b:
        out.append((prefix, a, b))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("mutant", "null"), default="mutant")
    ap.add_argument("--baseline-json", default="", help="Optional cached baseline capture JSON")
    ap.add_argument("--timeout", type=int, default=900)
    args = ap.parse_args()

    t0_p, t0_t = time.process_time(), time.thread_time()
    t0_wall = time.monotonic()
    tmp_root = Path(tempfile.mkdtemp(prefix="d3s4_hbis_", dir="/tmp"))
    try:
        copy_dir = tmp_root / "repo"
        shutil.copytree(ROOT, copy_dir, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "dev"))
        if args.perturb == "mutant":
            dst = copy_dir / TARGET_REL
            text = dst.read_text(encoding="utf-8")
            if text.count(OLD_LINE) != 1:
                raise RuntimeError(f"Expected exactly 1 occurrence of {OLD_LINE!r} in {TARGET_REL}")
            dst.write_text(text.replace(OLD_LINE, NEW_LINE, 1), encoding="utf-8")

        sys.path.insert(0, str(ROOT / "tests"))
        import env_drift as ed  # noqa: PLC0415

        may_drift = ed._may_drift(str(ROOT))
        if args.baseline_json and Path(args.baseline_json).is_file():
            baseline = json.loads(Path(args.baseline_json).read_text(encoding="utf-8"))
        else:
            base_dir = tmp_root / "base"
            shutil.copytree(ROOT, base_dir, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc", "dev"))
            base_json = tmp_root / "base.json"
            brc, _bdt, btail = _capture(base_dir, base_json, tmp_root, args.timeout)
            if brc != 0 or not base_json.is_file():
                raise RuntimeError(f"baseline capture failed rc={brc}: {btail[-240:]}")
            baseline = json.loads(base_json.read_text(encoding="utf-8"))

        branch_json = tmp_root / "branch.json"
        rc, dt_cap, tail = _capture(copy_dir, branch_json, tmp_root, args.timeout)
        if rc != 0 or not branch_json.is_file():
            raise RuntimeError(f"branch capture failed rc={rc}: {tail[-240:]}")
        branch = json.loads(branch_json.read_text(encoding="utf-8"))

        drifted, claimed, _may = ed.judge_drift(branch, baseline, {}, may_drift, BASELINE_SHA)
        base_sc = baseline.get("scenarios", baseline)
        br_sc = branch.get("scenarios", branch)
        changed_scenarios: list[str] = []
        sample_diffs: list[str] = []
        for name in sorted(set(base_sc) | set(br_sc)):
            if base_sc.get(name) != br_sc.get(name):
                changed_scenarios.append(name)
                if len(sample_diffs) < 12:
                    for path_s, va, vb in _diff_leaves(base_sc.get(name), br_sc.get(name))[:3]:
                        sample_diffs.append(f"{name}:{path_s}: base={va!r} branch={vb!r}")
        for d in sample_diffs:
            print(f"DIFF {d}")
        print(f"RESULT perturb={args.perturb} mode")
        print(f"RESULT env_drift_drifted={drifted} count")
        print(f"RESULT env_drift_claimed={claimed} count")
        print(f"RESULT scenarios_changed={len(changed_scenarios)} count")
        print(f"RESULT changed_names={','.join(changed_scenarios[:10]) or 'none'} names")
        print(f"RESULT capture_s={dt_cap:.2f} s")
        wall_s = time.monotonic() - t0_wall
        dp = max(time.process_time() - t0_p, 1e-9)
        dt = max(time.thread_time() - t0_t, 1e-9)
        load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
        print(f"RESULT wall_s={wall_s:.2f} s")
        print(f"RESULT thread_factor={dp / dt:.4f} ratio")
        print(f"RESULT load1={load1:.2f} load")
        print(f"RESULT swapins={_swapins()} count")
        return 0
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
