#!/usr/bin/env python3
"""Measure ledger-vs-ratchet drift between bugclasses.json and class_ratchet.json.

Metric: count of non-refused class entries whose status, detector, barrier, or
recorded residual/barrier seam count in dev/audit/config/bugclasses.json disagrees
with dev/audit/config/class_ratchet.json (excluding classes with an explicit
barrier_refusal keeping status="open").
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/ledger_ratchet_drift.py [--perturb]
Expected:  drift=8 (exact: 2 open_but_ratcheted + 6 stale_count) at 9b111749ab; --perturb -> drift=0 (to_zero).
Baseline:  9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux x86_64 4 vCPU.
Hooked:    tools/audit/fold_ledger.py:check and dev/audit/config/bugclasses.json + class_ratchet.json.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util
import json
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
BUGCLASSES = ROOT / "dev" / "audit" / "config" / "bugclasses.json"
RATCHET = ROOT / "dev" / "audit" / "config" / "class_ratchet.json"
FOLD_LEDGER = ROOT / "tools" / "audit" / "fold_ledger.py"


def _load_fold_ledger():
    spec = importlib.util.spec_from_file_location("hpo_fold_ledger", FOLD_LEDGER)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _measure(bc: dict, cr: dict) -> tuple[list[str], list[str]]:
    open_but_ratcheted: list[str] = []
    stale_counts: list[str] = []
    classes = cr["classes"]
    for cid in sorted(classes):
        actual = classes[cid]["count"]
        entry = bc.get(cid, {})
        status = entry.get("status")
        if status != "barriered":
            if not entry.get("barrier_refusal"):
                open_but_ratcheted.append(f"{cid}:status={status}:ratchet={actual}")
            continue
        res = str(entry.get("residual") or "")
        bar = str(entry.get("barrier") or "")
        m_res = re.search(r"(\d+)\s+(?:seam|datetime ordering)", res)
        m_bar = re.search(r"class_ratchet\.json \((\d+)", bar)
        res_n = int(m_res.group(1)) if m_res else None
        bar_n = int(m_bar.group(1)) if m_bar else None
        if (res_n is not None and res_n != actual) or (bar_n is not None and bar_n != actual):
            stale_counts.append(f"{cid}:residual={res_n}:barrier={bar_n}:ratchet={actual}")
    return open_but_ratcheted, stale_counts


def _sync_copy(bc: dict, cr: dict) -> dict:
    out = json.loads(json.dumps(bc))
    for cid, cval in cr["classes"].items():
        actual = cval["count"]
        entry = out.get(cid)
        if not isinstance(entry, dict):
            continue
        if entry.get("status") != "barriered" and not entry.get("barrier_refusal"):
            entry["status"] = "barriered"
            entry["barrier"] = f"tests/class_ratchet.py ({actual} at synced)"
            entry["detector"] = f"python3 {cval['enumerator']}"
        if isinstance(entry.get("residual"), str):
            entry["residual"] = re.sub(
                r"(\d+)(\s+(?:seam|datetime ordering))", f"{actual}\\2", entry["residual"], count=1
            )
        if isinstance(entry.get("barrier"), str):
            entry["barrier"] = re.sub(
                r"(class_ratchet\.json \()(\d+)", f"\\g<1>{actual}", entry["barrier"], count=1
            )
    return out


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    sw0 = _swapins()

    bc = json.loads(BUGCLASSES.read_text(encoding="utf-8"))
    cr = json.loads(RATCHET.read_text(encoding="utf-8"))
    fold_mod = _load_fold_ledger()
    fold_mentions_ratchet = "class_ratchet" in FOLD_LEDGER.read_text(encoding="utf-8")
    _ = fold_mod.classes(bc)

    if "--perturb" in argv:
        with tempfile.TemporaryDirectory(prefix="hpo-d14-drift-") as tmp:
            synced = _sync_copy(bc, cr)
            p = Path(tmp) / "bugclasses.json"
            p.write_text(json.dumps(synced), encoding="utf-8")
            bc = json.loads(p.read_text(encoding="utf-8"))

    open_r, stale_c = _measure(bc, cr)
    drift = len(open_r) + len(stale_c)
    for item in open_r:
        print(f"OPEN_RATCHETED {item}")
    for item in stale_c:
        print(f"STALE_COUNT {item}")
    print(f"RESULT fold_ledger_checks_class_ratchet={int(fold_mentions_ratchet)} flag")
    print(f"RESULT open_but_ratcheted={len(open_r)} classes")
    print(f"RESULT stale_count={len(stale_c)} classes")
    print(f"RESULT drift={drift} classes")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
