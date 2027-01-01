#!/usr/bin/env python3
"""Does tests/doc_claims.py read every count of a tree-measurable set? (docs/architecture.md#f467fbba3d)

Metric: wrong counts planted in docs/architecture.md that the script's scan leaves unread or unrefused, of four sets the tree
measures (sensors, switches, actions, services in words); the null control plants '99 services', which it refuses.
Instrumented: tests/doc_claims.py:prose_count_census. RUN from a git checkout of the baseline:
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D6/s10/count_scan.py [--perturb]
Perturbation --perturb: the scan also reads '<n> actions' as the service count; the number falls by one. Expected exact.
Machine: linux x86_64 cloud container; counts only. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os, re, sys
for p in ("tests/hastub", "tests", "custom_components"):
    sys.path.insert(0, p)
import doc_claims as D
if "--perturb" in sys.argv:
    D._PROSE_COUNT_SHAPES += (("actions", re.compile(r"\b(?P<n>\d+) actions\b"), (("n", "services"),)),)
facts = D.tree_count_facts(); page = D.CORPUS["architecture.md"]


def refused(text):
    rows, _ = D.prose_count_census({"architecture.md": page + "\n" + text + "\n"}, facts)
    return any(stated != measured for _d, _l, _q, stated, measured in rows)


assert not refused("")
plants = ("The integration has 99 sensors.", "The integration has 99 switches.", "The integration has 99 actions.", "The integration has ninety-nine services.")
missed = [t for t in plants if not refused(t)]
for t in plants: print("missed " if t in missed else "refused", t)
print(f"RESULT stale_counts_missed={len(missed)} counts"); print(f"RESULT null_99_services_refused={int(refused('The integration has 99 services.'))} bool")
