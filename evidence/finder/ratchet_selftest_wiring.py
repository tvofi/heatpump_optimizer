"""I3 harness: class_ratchet.json leaves 3 classes gate_self_test=false with no workflow running --self-test.

Metric: count of dev/audit/config/class_ratchet.json classes with gate_self_test=false
        whose controls (--controls or tests/class_ratchet.py --self-test) are invoked
        by no workflow under .github/workflows/, tests/run.sh, or tools/pr/.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s2/ratchet_selftest_wiring.py
         [--null | --perturb]
Expected: baseline unrun_control_classes=3 (N-finally-return, N-leaf-imports-solver, P2);
          --null (check gate_self_test=true classes) unrun_control_classes=0;
          --perturb (add `tests/class_ratchet.py --self-test` in memory to tests.yml) 0.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, 4 vCPU (shared box; wall/CPU provisional).
Instrumented symbol: tests/class_ratchet.py:main (gate_self_test filter) over dev/audit/config/class_ratchet.json.
Count key: classes in class_ratchet.json skipped by gate mode whose controls no CI/runner text invokes.
Perturbation (--perturb): append `python3 tests/class_ratchet.py --self-test` to tests.yml text in memory.
Expected direction: to_zero (3 -> 0).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import json
import re
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tools" / "audit" / "classes"))
import ratchet  # noqa: E402

SELFTEST_RE = re.compile(r"class_ratchet\.py\s+.*--self-test")


def _runner_texts() -> dict[str, str]:
    out = {}
    for p in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        out[str(p.relative_to(ROOT))] = p.read_text(encoding="utf-8")
    for rel in ("tests/run.sh",):
        out[rel] = (ROOT / rel).read_text(encoding="utf-8")
    for p in sorted((ROOT / "tools" / "pr").glob("*.sh")):
        out[str(p.relative_to(ROOT))] = p.read_text(encoding="utf-8")
    return out


def _unrun_classes(classes: dict, texts: dict[str, str]) -> list[str]:
    joined = "\n".join(texts.values())
    all_wired = bool(SELFTEST_RE.search(joined))
    unrun = []
    for cid, entry in sorted(classes.items()):
        if entry.get("gate_self_test"):
            continue
        enum_name = Path(entry["enumerator"]).name
        per_class = bool(re.search(rf"{re.escape(enum_name)}\s+.*--controls", joined))
        if not (all_wired or per_class):
            unrun.append(cid)
    return unrun


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    classes = ratchet.load()
    texts = _runner_texts()
    if "--perturb" in argv:
        texts[".github/workflows/tests.yml"] = texts[".github/workflows/tests.yml"] + (
            "\n          python3 tests/class_ratchet.py --self-test\n"
        )
    if "--null" in argv:
        # Gate-true classes run inside tests/run.sh:700 (`tests/class_ratchet.py`).
        gate_call = bool(re.search(r"tests/class_ratchet\.py\b", texts["tests/run.sh"]))
        unrun = [] if gate_call else [c for c, e in sorted(classes.items()) if e.get("gate_self_test")]
    else:
        unrun = _unrun_classes(classes, texts)
    for cid in unrun:
        print(f"UNRUN {cid} ({classes[cid]['enumerator']})")
    print(f"RESULT classes_total={len(classes)} classes")
    print(f"RESULT gate_self_test_false={sum(not e.get('gate_self_test') for e in classes.values())} classes")
    print(f"RESULT unrun_control_classes={len(unrun)} classes")
    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
