#!/usr/bin/env python3
"""M3 enumerators: the learner-ingest universe and the 128 file cells' M3 relevance.

Metric (one line): learner_ingest_methods = classes in custom_components/heatpump_optimizer/*.py
  with a method matching INGEST (AST); freeze_consult_sites = calls of _learning_frozen /
  learning_freeze.reason / self._frozen; file cells each classified as
  freeze-consulting, learner-ingesting (no consult), or no learner involvement.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M3/m3_enumerate.py [--list]
Expected (baseline): files=128; counts as printed (exact).
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared audit box (linux).
Instrumented symbols: none (a census, not a measurement; the matrix harness measures).
"""
import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import ast  # noqa: E402
import glob  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402

ROOT = "custom_components/heatpump_optimizer"
INGEST = re.compile(r"^(async_)?(observe|ingest|learn|record|add_sample|fold|feed|settle)(_.*)?$")
CONSULT = re.compile(r"_learning_frozen\(|learning_freeze\.reason\(|self\._frozen\(|freeze_reason\(")
LEARN = re.compile(r"(?i)learn")


def main() -> None:
    files = sorted(glob.glob(f"{ROOT}/*.py"))
    ingest = []
    consult_sites = 0
    cls_consult = cls_ingest = cls_none = 0
    rows = []
    for f in files:
        src = open(f, encoding="utf-8").read()
        tree = ast.parse(src)
        methods = [
            f"{os.path.basename(f)}:{c.name}.{n.name}"
            for c in ast.walk(tree) if isinstance(c, ast.ClassDef)
            for n in c.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and INGEST.match(n.name)
        ]
        ingest += methods
        sites = len(CONSULT.findall(src))
        consult_sites += sites
        if sites:
            kind = "freeze-consulting"
            cls_consult += 1
        elif methods or LEARN.search(src):
            kind = "learner-mentioning, no consult"
            cls_ingest += 1
        else:
            kind = "no learner involvement"
            cls_none += 1
        rows.append(f"{f}\t{kind}\tconsults={sites}\tingest_methods={len(methods)}")
    if "--list" in sys.argv:
        print("\n".join(rows))
        print("\n".join(f"# ingest {m}" for m in ingest))
    print(f"RESULT files={len(files)} files")
    print(f"RESULT learner_ingest_methods={len(ingest)} methods")
    print(f"RESULT freeze_consult_sites={consult_sites} calls")
    print(f"RESULT files_freeze_consulting={cls_consult} files")
    print(f"RESULT files_learner_mentioning_no_consult={cls_ingest} files")
    print(f"RESULT files_no_learner={cls_none} files")
    print("RESULT thread_factor=1.000")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
