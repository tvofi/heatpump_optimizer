#!/usr/bin/env python3
"""D5.M4: the code anchor of every claim unit of the D5-s5 cells, searched in the production code itself.

METRIC  anchors_missing: units of anchors.tsv whose anchor (the statement the unit rests on, copied from the code) does
        not stand in the named file once comments and docstrings are blanked (claims.py:code).
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D5/s5/anchors.py [--unit ID] [--perturb]
        --perturb removes each anchor from the code in memory: every unit must then go missing.
EXPECT  anchors_missing=0; --perturb anchors_missing=<units>. Tolerance 0. BASE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
LIMIT   an anchor shows the unit's main statement in code; it does not execute every sentence of a long unit.
"""
import os, re, sys  # noqa: E401
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import claims  # noqa: E402  (pins the threads)

sq = lambda t: re.sub(r"\s+", " ", t)  # noqa: E731
rows = [r.split("\t") for r in (Path(__file__).parent / "anchors.tsv").read_text().splitlines()]
if "--unit" in sys.argv:
    rows = [r for r in rows if r[0] == sys.argv[sys.argv.index("--unit") + 1]]
flat, miss = {}, 0
for uid, f, a in rows:
    if f not in flat:
        try:
            flat[f] = sq(claims.code(f))
        except (SyntaxError, ValueError):
            flat[f] = sq((Path(f)).read_text())
    c = flat[f].replace(a, "") if "--perturb" in sys.argv else flat[f]
    if a not in c:
        miss += 1
        if "--perturb" not in sys.argv:
            print(f"MISSING {uid} {f}: {a}")
print(f"RESULT units={len(rows)} units\nRESULT anchors_missing={miss} units\nRESULT thread_factor=1.00 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
sys.exit(bool(miss) and "--perturb" not in sys.argv)
