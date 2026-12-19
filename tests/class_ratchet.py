#!/usr/bin/env python3
"""The class ratchet: no audit class's seam count may grow (R11-CLASS-RATCHET).

Each class in `dev/audit/config/class_ratchet.json` has an enumerator under
`tools/audit/classes/` that lists every seam of the class's shapes in the tree.
This script runs every enumerator and refuses a count above the recorded one,
printing each residual seam by name. The count is the class barrier
(defect-root-cause.md, "Except an audit class"). The seams it lists are what
the barrier still holds open. One-sided: a count below its record passes and
asks for a re-record (lower `count` in the same pull request), so the ratchet
only ever tightens. A count the enumerator does not print at all is a refusal:
an enumerator that went silent would otherwise read as a pass.

Each class whose `gate_self_test` is true also runs its null control (a
known-clean input reads 0) and its perturbation (one planted instance moves the
count by exactly one) here. A harness that stopped detecting then fails the gate
instead of freezing a blind count. `--self-test` runs every class's controls,
the slow ones included.

  PYTHONPATH=tests/hastub python3 tests/class_ratchet.py [--self-test] [CLASS ...]
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audit" / "classes"))
import ratchet  # noqa: E402


def judge_count(cid: str, entry: dict, got: int | None) -> tuple[bool, str]:
    """(passes, verdict line) for one class's tree count against its record."""
    rec = entry["count"]
    if got is None:
        return False, f"FAIL {cid}: the enumerator printed no {entry['key']}= line (a silent enumerator is no pass)"
    if got > rec:
        return False, (f"FAIL {cid}: {entry['key']}={got} above its recorded {rec} (#{entry['issue']}): "
                       f"a new seam of the class; close it, or name why it is not one")
    if got < rec:
        return True, f"ok   {cid}: {entry['key']}={got} below its recorded {rec}: re-record count={got} in class_ratchet.json"
    return True, f"ok   {cid}: {entry['key']}={got} at its recorded {rec}"


def judge_controls() -> list[str]:
    """The ratchet's own controls: a count above its record, or none at all, fails; at or below passes."""
    e = {"count": 5, "key": "seams", "issue": 0}
    want = {6: False, None: False, 5: True, 4: True}
    return [f"FAIL judge: {e['key']}={got} against {e['count']} read {'pass' if not ok else 'fail'}"
            for got, ok in want.items() if judge_count("X", e, got)[0] != ok]


def main(argv: list[str]) -> int:
    own = judge_controls()
    if own:
        print("\n".join(own))
        return 1
    classes = ratchet.load()
    ids = [a for a in argv if not a.startswith("--")] or sorted(classes)
    unknown = [c for c in ids if c not in classes]
    if unknown:
        print(f"FAIL unknown class(es): {' '.join(unknown)}")
        return 1
    full = "--self-test" in argv
    workers = max(1, min(4, os.cpu_count() or 1))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        counts = dict(zip(ids, pool.map(lambda c: ratchet.count(classes[c]), ids)))
        tested = [c for c in ids if full or classes[c].get("gate_self_test")]
        controls = dict(zip(tested, pool.map(
            lambda c: ratchet.self_test(c, classes[c], tree=counts[c][0]), tested)))
    bad = 0
    for cid in ids:
        got, seams, _out = counts[cid]
        for s in seams:
            print(f"SEAM {cid} {s}")
        ok, line = judge_count(cid, classes[cid], got)
        print(line)
        bad += not ok
        if got is not None and len(seams) != got:
            print(f"FAIL {cid}: {len(seams)} seam line(s) named for {classes[cid]['key']}={got}: "
                  "the seam regex and the count disagree")
            bad += 1
    for cid, (lines, fails) in controls.items():
        print("\n".join(lines))
        for f in fails:
            print("FAIL", f)
        bad += bool(fails)
    print(f"RESULT classes={len(ids)} controls_run={len(controls)} void={len(ratchet.void())} failed={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
