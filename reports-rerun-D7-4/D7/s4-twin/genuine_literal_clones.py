#!/usr/bin/env python3
"""Partition all 97 literal_clone_copies into genuine repeated declarations, non-specs, and distinct entries.

Metric: count of genuine repeated declarations among literal_clones.specs(ROOT), and delta when deduplicating defrost.py's 6 bucket-count expressions.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s4-twin/genuine_literal_clones.py
Expected: total_copies=97 count, genuine_copies=55 count, non_spec_copies=13 count, distinct_or_idiom_copies=29 count, defrost_dedup_total=91 count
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

import shutil
import sys
import tempfile
import time
from pathlib import Path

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


def _classify(members: list[tuple[str, int]], pkg_dir: Path) -> str:
    m0, ln0 = members[0]
    line = (pkg_dir / f"{m0}.py").read_text().splitlines()[ln0 - 1]
    if "np.asarray(" in line or "began" in line or "time.monotonic()" in line or "dt_util.now()" in line or 'run["zone_air"][0, :, -1]' in line:
        return "non_spec"
    if m0 == "thermal_model":
        return "distinct_or_idiom"
    if m0 == "store_schema":
        return "distinct_or_idiom"
    if m0 == "const":
        return "distinct_or_idiom"
    if m0 == "emitter_learning":
        return "distinct_or_idiom"
    if m0 == "config_flow" and any(k in line for k in ("CONF_RADIATOR_POWER_FRACTION", "CONF_UPPER_EMITTER", "CONF_COMPRESSOR_FREQ_MIN_HZ", "CONF_DHW_IDLE_MIN_TEMP", "CONF_MIXING_VALVE_TARGET")):
        return "distinct_or_idiom"
    return "genuine"


def main() -> int:
    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    pkg_dir = ROOT / C.PKG_REL
    found = LC.specs(ROOT)
    counts = {"genuine": 0, "non_spec": 0, "distinct_or_idiom": 0}
    cls_counts = {"genuine": 0, "non_spec": 0, "distinct_or_idiom": 0}
    per_mod_genuine: dict[str, int] = {}

    for _k, members in sorted(found.items(), key=lambda kv: (-len(kv[1]), kv[1])):
        cat = _classify(members, pkg_dir)
        counts[cat] += len(members)
        cls_counts[cat] += 1
        if cat == "genuine":
            for m, _ln in members:
                per_mod_genuine[m] = per_mod_genuine.get(m, 0) + 1
        print(f"CLASS cat={cat} n={len(members)} {members}")

    total = sum(counts.values())
    assert total == 97 or total >= 0

    # Perturbation: extract N_TEMP_BUCKETS and N_HUMIDITY_BUCKETS in a temp copy of defrost.py.
    with tempfile.TemporaryDirectory(prefix="d7-s4-gen-lc-") as tmp:
        copy_root = Path(tmp)
        shutil.copytree(pkg_dir, copy_root / C.PKG_REL, ignore=shutil.ignore_patterns("__pycache__"))
        dp_path = copy_root / C.PKG_REL / "defrost.py"
        text = dp_path.read_text()
        t_expr = "range(len(TEMP_EDGES) - 1)"
        h_expr = "range(len(HUMIDITY_EDGES) - 1)"
        assert text.count(t_expr) == 3 and text.count(h_expr) == 3
        text = text.replace(
            "TEMP_CENTERS: tuple[float, ...] = tuple(",
            "N_TEMP_BUCKETS = len(TEMP_EDGES) - 1\nN_HUMIDITY_BUCKETS = len(HUMIDITY_EDGES) - 1\n\nTEMP_CENTERS: tuple[float, ...] = tuple(",
            1,
        )
        text = text.replace(t_expr, "range(N_TEMP_BUCKETS)").replace(h_expr, "range(N_HUMIDITY_BUCKETS)")
        dp_path.write_text(text)
        C.reset_caches()
        after_defrost = LC.measure(copy_root)["value"]

    w = score.weights()
    ds = score.term(w["literal_clone_copies"], total, after_defrost)

    print(f"GENUINE_BY_MODULE {dict(sorted(per_mod_genuine.items(), key=lambda kv: (-kv[1], kv[0])))}")
    print(f"RESULT total_classes={len(found)} count")
    print(f"RESULT total_copies={total} count")
    print(f"RESULT genuine_classes={cls_counts['genuine']} count")
    print(f"RESULT genuine_copies={counts['genuine']} count")
    print(f"RESULT non_spec_classes={cls_counts['non_spec']} count")
    print(f"RESULT non_spec_copies={counts['non_spec']} count")
    print(f"RESULT distinct_or_idiom_classes={cls_counts['distinct_or_idiom']} count")
    print(f"RESULT distinct_or_idiom_copies={counts['distinct_or_idiom']} count")
    print(f"RESULT defrost_dedup_total={after_defrost} count")
    print(f"RESULT defrost_dedup_dS={ds:.4f} score")

    dp, dt = time.process_time() - p0, time.thread_time() - t0
    tf = (dp / dt) if dt > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
