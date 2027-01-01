#!/usr/bin/env python3
"""D3-s3 instrument defect: tests/mutation_table.py CONST corrupts scientific notation literals.

Metric: count of D3-s3 M2+M3+M4 CONST mutants whose mutated literal is zero or deviates from 2x by >0.1% (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_const_bug.py
Perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_const_bug.py --perturb
Expected: const_distorted=2 count (baseline); const_distorted=0 count (--perturb with full-literal regex and unrounded double)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container, Python 3.14.7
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

import ast
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return -1.0


def _m234_py(root: Path) -> list[Path]:
    base = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
    out = subprocess.check_output(
        [sys.executable, str(root / "tools/audit/check_scopes.py"), "--repo", str(root), "--ref", base, "--seat", "D3-s3"],
        text=True,
    )
    files = []
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] == "M2+M3+M4" and parts[2].startswith("custom_components/") and parts[2].endswith(".py"):
            p = root / parts[2]
            if p.is_file():
                files.append(p)
    return files


def _measure(m, files: list[Path]) -> tuple[int, int, list[str]]:
    total = 0
    distorted = 0
    details = []
    for s in m.inventory(files=files):
        if s["kind"] != "CONST":
            continue
        total += 1
        old_rhs = s["old"].split("=", 1)[1].split("#", 1)[0].strip()
        new_rhs = s["new"].split("=", 1)[1].split("#", 1)[0].strip()
        ov = ast.literal_eval(old_rhs)
        nv = ast.literal_eval(new_rhs)
        if ov != 0 and (nv == 0 or abs(nv / ov - 2.0) > 1e-3):
            distorted += 1
            details.append(f"{s['file']}:{s['line']} {old_rhs} ({ov}) -> {new_rhs} ({nv}) ratio={nv/ov}")
    return total, distorted, details


def main() -> int:
    perturb = "--perturb" in sys.argv[1:]
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    root = Path.cwd()
    sys.path.insert(0, str(root / "tests"))
    import mutation_table as m

    files = _m234_py(root)
    if perturb:
        # Fixed literal regex matching full scientific notation plus unrounded float doubling.
        sci_re = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
        orig_round = round

        def no_round(x, ndigits=None):
            return x if ndigits == 6 else orig_round(x, ndigits)

        with patch.object(m, "_NUM", sci_re), patch("builtins.round", no_round):
            total, distorted, details = _measure(m, files)
    else:
        total, distorted, details = _measure(m, files)

    # Also test synthetic probe for visibility.
    with tempfile.TemporaryDirectory(prefix="hpo-const-") as td:
        tp = Path(td) / "sci.py"
        tp.write_text("A = 1e6\nB = 1e-7\n")
        if perturb:
            sci_re = re.compile(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
            orig_round = round

            def no_round(x, ndigits=None):
                return x if ndigits == 6 else orig_round(x, ndigits)

            with patch.object(m, "_NUM", sci_re), patch("builtins.round", no_round):
                _, syn_dist, syn_details = _measure(m, [tp])
        else:
            _, syn_dist, syn_details = _measure(m, [tp])

    for d in details:
        print(f"DISTORTED {d}")
    for d in syn_details:
        print(f"SYNTHETIC {d}")

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT const_total={total} count")
    print(f"RESULT const_distorted={distorted} count")
    print(f"RESULT synthetic_distorted={syn_dist} count")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
