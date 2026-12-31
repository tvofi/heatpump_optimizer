#!/usr/bin/env python3
"""D3-s3 M1+M5 static audit of mutation universe, closures, and recorded yield.

Metric: D3-s3 M1 site counts, unratcheted/AnnAssign gaps, M5 closure size and recorded-second killer yield (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_m1_m5_audit.py
Expected: m15_sites=8764 m234_sites=5813 m234_debt=18 m234_triaged=176 m234_except_off=122 m234_while_off=18 m234_annassign_missed=13 store_version_triaged=2 (exact at baseline)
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
import json
import subprocess
import sys
import time
from collections import Counter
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


def _scope_files(root: Path, seat: str = "D3-s3") -> tuple[set[str], set[str]]:
    # Use HEAD's tree via check_scopes.py only when HEAD matches or fall back to scopes.json globs.
    # Running check_scopes.py against the pinned baseline works in any clone containing that commit.
    base = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
    out = subprocess.check_output(
        [sys.executable, str(root / "tools/audit/check_scopes.py"), "--repo", str(root), "--ref", base, "--seat", seat],
        text=True,
    )
    m15, m234 = set(), set()
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            if parts[0] == "M1+M5":
                m15.add(parts[2])
            elif parts[0] == "M2+M3+M4":
                m234.add(parts[2])
    return m15, m234


def main() -> int:
    perturb = "--perturb-unratcheted" in sys.argv[1:]
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    root = Path.cwd()
    sys.path.insert(0, str(root / "tests"))
    import mutation_table as m

    m15, m234 = _scope_files(root)

    if perturb:
        # Perturbation: promote LISTED (EXCEPT_OFF + WHILE_OFF) into RATCHETED in memory.
        with patch.object(m, "RATCHETED", m.LISTED):
            inv = m.inventory(kinds=m.RATCHETED)
    else:
        inv = m.inventory()
    inv_listed = m.inventory(kinds=m.LISTED)

    b = m.load_budgets()
    kb, tr, sv = b.get("killed_by", {}), b.get("survivor_triage", {}), m.load_survivors()

    def classify(s: dict) -> str:
        a = s["anchor"]
        if m.disposition_matches(kb.get(a), s):
            return "killed"
        if m.disposition_matches(tr.get(a), s):
            rec = tr[a]
            if rec.get("verdict") == "gap" and str(rec.get("owner", "")).startswith("debt:D3-"):
                return str(rec["owner"])
            return "triaged"
        srec = sv.get(a)
        if srec and srec.get("old") == s["old"] and str(srec.get("owner", "")).startswith("debt:D3-"):
            return str(srec["owner"])
        return "unrecorded"

    c15 = Counter(classify(s) for s in inv if s["file"] in m15)
    c234 = Counter(classify(s) for s in inv if s["file"] in m234)
    eo234 = sum(1 for s in inv_listed if s["file"] in m234 and s["kind"] == "EXCEPT_OFF")
    wo234 = sum(1 for s in inv_listed if s["file"] in m234 and s["kind"] == "WHILE_OFF")

    ann_missed = 0
    for rel in sorted(m234):
        if not (rel.startswith("custom_components/") and rel.endswith(".py")):
            continue
        p = root / rel
        if not p.is_file():
            continue
        tree = ast.parse(p.read_text())
        for n in tree.body:
            if (
                isinstance(n, ast.AnnAssign)
                and isinstance(n.target, ast.Name)
                and n.target.id.isupper()
                and isinstance(n.value, ast.Constant)
                and isinstance(n.value.value, (int, float))
                and not isinstance(n.value.value, bool)
            ):
                ann_missed += 1

    store_ver_total = 0
    store_ver_triaged = 0
    for s in inv:
        if s["kind"] == "CONST" and "STORE_VERSION" in s["old"]:
            store_ver_total += 1
            if classify(s) == "triaged":
                store_ver_triaged += 1

    # M5 closures and recorded seconds
    cl = json.loads((root / "tests/closures.json").read_text())["closures"]
    rec_total_s = 0.0
    rec_rc1 = 0
    for sc in sorted(cl):
        rp = root / "tests/closures_recorded/tests" / f"{Path(sc).name}.json"
        if rp.is_file():
            d = json.loads(rp.read_text())
            rec_total_s += float(d.get("seconds", 0.0))
            if d.get("rc") == 1:
                rec_rc1 += 1

    m234_py = sorted(f for f in m234 if f.startswith("custom_components/") and f.endswith(".py"))
    fanouts = [sum(1 for sc, fs in cl.items() if f in fs) for f in m234_py]
    always_triggered = len(set.intersection(*({sc for sc, fs in cl.items() if f in fs} for f in m234_py)))

    naked_true = 0
    for rel in ("tests/entities.py",):
        tree = ast.parse((root / rel).read_text())
        for node in tree.body:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                call = node.value
                if (
                    isinstance(call.func, ast.Attribute)
                    and call.func.attr == "check"
                    and isinstance(call.func.value, ast.Name)
                    and call.func.value.id == "R"
                    and len(call.args) >= 2
                    and isinstance(call.args[1], ast.Constant)
                    and call.args[1].value is True
                ):
                    naked_true += 1

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT m15_sites={sum(c15.values())} count")
    print(f"RESULT m15_killed={c15['killed']} count")
    print(f"RESULT m15_triaged={c15['triaged']} count")
    print(f"RESULT m15_debt_s3={c15['debt:D3-s3']} count")
    print(f"RESULT m234_sites={sum(c234.values())} count")
    print(f"RESULT m234_killed={c234['killed']} count")
    print(f"RESULT m234_triaged={c234['triaged']} count")
    print(f"RESULT m234_debt_s3={c234['debt:D3-s3']} count")
    print(f"RESULT m234_unrecorded={c234['unrecorded']} count")
    print(f"RESULT m234_except_off={eo234} count")
    print(f"RESULT m234_while_off={wo234} count")
    print(f"RESULT m234_annassign_missed={ann_missed} count")
    print(f"RESULT store_version_total={store_ver_total} count")
    print(f"RESULT store_version_triaged={store_ver_triaged} count")
    print(f"RESULT closure_scripts={len(cl)} count")
    print(f"RESULT closures_recorded_seconds={rec_total_s:.1f} s")
    print(f"RESULT closures_recorded_rc1={rec_rc1} count")
    print(f"RESULT class_ratchet_closure_files={len(cl['tests/class_ratchet.py'])} count")
    print(f"RESULT entities_closure_files={len(cl['tests/entities.py'])} count")
    print(f"RESULT harness_headers_closure_files={len(cl['tests/harness_headers.py'])} count")
    print(f"RESULT m234_py_min_fanout={min(fanouts)} count")
    print(f"RESULT m234_py_max_fanout={max(fanouts)} count")
    print(f"RESULT m234_py_always_triggered={always_triggered} count")
    print(f"RESULT entities_top_level_naked_true={naked_true} count")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
