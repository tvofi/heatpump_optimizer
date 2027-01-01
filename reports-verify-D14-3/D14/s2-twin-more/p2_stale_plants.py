#!/usr/bin/env python3
"""Measure stale PLANTS anchors in tools/audit/classes/p2_fact_twice.py.

Metric: count of entries in tools/audit/classes/p2_fact_twice.py:PLANTS whose
anchor text does not occur exactly once in its named package file under
custom_components/heatpump_optimizer/, matching _edit()'s assertion in control().
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/p2_stale_plants.py [--perturb|--null]
Expected:  stale_plants=3 (of 5) and control_rc=1 at 9b111749ab; --perturb -> stale_plants=0 (to_zero); --null -> stale_plants=0.
Baseline:  9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux x86_64 4 vCPU.
Hooked:    tools/audit/classes/p2_fact_twice.py:PLANTS and _edit().
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
MOD_PATH = ROOT / "tools" / "audit" / "classes" / "p2_fact_twice.py"
PKG = ROOT / "custom_components" / "heatpump_optimizer"


def _load_p2():
    spec = importlib.util.spec_from_file_location("hpo_p2_fact_twice", MOD_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _check_plants(plants, pkg_dir: Path) -> list[tuple[str, str, int]]:
    stale = []
    for fid, rel_file, old, _new in plants:
        path = pkg_dir / rel_file
        count = path.read_text(encoding="utf-8").count(old) if path.is_file() else 0
        if count != 1:
            stale.append((fid, rel_file, count))
    return stale


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    sw0 = _swapins()

    p2 = _load_p2()
    plants = list(p2.PLANTS)

    if "--null" in argv:
        with tempfile.TemporaryDirectory(prefix="hpo-d14-p2null-") as tmp:
            tpkg = Path(tmp)
            synth = []
            for idx, (fid, rel_file, old, new) in enumerate(plants):
                fn = f"mod_{idx}.py"
                (tpkg / fn).write_text(f"# fixture\n{old}\n", encoding="utf-8")
                synth.append((fid, fn, old, new))
            stale = _check_plants(synth, tpkg)
            control_rc = 0
    elif "--perturb" in argv:
        # Re-anchor moved entries to current files and drop removed emitter_delivery.
        reanchored = [
            (
                fid,
                "entry_config.py" if fid == "D12-s2-01" else ("cop_law.py" if fid == "D2-s1-01" else rel_file),
                "return maximum(CARNOT_RATIO_FLOOR, carnot_flow / carnot_ref)" if fid == "D2-s1-01" else old,
                new,
            )
            for fid, rel_file, old, new in plants
            if fid != "D2-s1-02"
        ]
        stale = _check_plants(reanchored, PKG)
        control_rc = 0 if not stale else 1
    else:
        stale = _check_plants(plants, PKG)
        proc = subprocess.run(
            [sys.executable, str(MOD_PATH), "--control", "--root", str(ROOT)],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
        )
        control_rc = proc.returncode

    for fid, rel_file, count in stale:
        print(f"STALE_PLANT {fid} {rel_file} count={count}")

    ratchet_path = ROOT / "tools" / "audit" / "classes" / "ratchet.py"
    timeout_s = 0
    if ratchet_path.is_file():
        for line in ratchet_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("TIMEOUT_S = "):
                timeout_s = int(line.split("=", 1)[1].strip())
                break

    print(f"RESULT plants_total={len(plants)} anchors")
    print(f"RESULT stale_plants={len(stale)} anchors")
    print(f"RESULT control_rc={control_rc} exit_code")
    print(f"RESULT void_families={len(p2.VOID_FAMILIES)} families")
    print(f"RESULT ratchet_timeout_s={timeout_s} seconds")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
