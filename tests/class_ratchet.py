#!/usr/bin/env python3
"""The class ratchet: an audit class's seam count is its record (R11-CLASS-RATCHET).

Each class in `dev/audit/config/class_ratchet.json` has an enumerator under
`tools/audit/classes/` that lists every seam of the class's shapes in the tree.
This script runs every enumerator and refuses a count above the recorded one,
printing each residual seam by name. The count is the class barrier
(defect-root-cause.md, "Except an audit class"). The seams it lists are what
the barrier still holds open. A count below its record is refused too, until
`count` is lowered in the same pull request: the difference would admit that
many new seams (D14-s2-01). A count the enumerator does not print at all is a refusal:
an enumerator that went silent would otherwise read as a pass.

Each class whose `gate_self_test` is true also runs its null control (a
known-clean input reads 0) and its perturbation (one planted instance moves the
count by exactly one) here. A harness that stopped detecting then fails the gate
instead of freezing a blind count. Each class's `refuse` inputs, which its
enumerator cannot read, must exit non-zero on every run. A class that does not declare its `reads`
is refused by name. `--self-test` runs every class's controls, the slow ones included.

  PYTHONPATH=tests/hastub python3 tests/class_ratchet.py [--self-test] [CLASS ...]
"""
from __future__ import annotations

import os
import sys
import tempfile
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
        issue = f" (#{entry['issue']})" if entry.get("issue") else ""
        return False, (f"FAIL {cid}: {entry['key']}={got} above its recorded {rec}{issue}: "
                       f"a new seam of the class; close it, or name why it is not one")
    if got < rec:
        return False, (f"FAIL {cid}: {entry['key']}={got} below its recorded {rec}: set count={got} in "
                       f"{ratchet.CONFIG.name}, or the next {rec - got} new seam(s) of the class pass")
    return True, f"ok   {cid}: {entry['key']}={got} at its recorded {rec}"


def judge_controls() -> list[str]:
    """The ratchet's own controls: only a count at its record passes; above, below or none at all fails."""
    e = {"count": 5, "key": "seams"}
    want = {6: False, None: False, 5: True, 4: False}
    return [f"FAIL judge: {e['key']}={got} against {e['count']} read {'pass' if not ok else 'fail'}"
            for got, ok in want.items() if judge_count("X", e, got)[0] != ok]


def reads_controls() -> list[str]:
    """A class whose `reads` is absent, empty or no list of scopes is named; one declaring a scope is not."""
    bad = {"absent": {}, "empty": {"reads": []}, "text": {"reads": "pkg_py"}, "blank": {"reads": [""]}, "number": {"reads": [1]}}
    got = ratchet.undeclared_reads({**bad, "declared": {"reads": ["pkg_py"]}})
    return [] if got == sorted(bad) else [f"FAIL reads: {got} named of {sorted(bad)}"]


EXITER = """import sys
print("RESULT seams=" + str(int("--perturb" in sys.argv)))
sys.exit(3 if "--die" in sys.argv else 0)
"""


def exit_controls() -> list[str]:
    """An enumerator that exits non-zero while printing a clean count fails wherever the ratchet runs it."""
    with tempfile.TemporaryDirectory(prefix="class-ratchet-") as tmp:
        script = Path(tmp) / "exiter.py"
        script.write_text(EXITER, encoding="utf-8")

        def entry(dies: str) -> dict:
            args = {k: [f"--{k}"] + ["--die"] * (k == dies) for k in ("tree", "null", "perturb", "refuse")}
            return {"enumerator": str(script), "args": args["tree"], "key": "seams", "seam": "^SEAM (.+)$",
                    "null": {"args": args["null"]}, "perturb": {"args": args["perturb"], "base": "null"},
                    "refuse": [{"args": args["refuse"], "says": "RESULT"}]}
        read = {"tree": lambda e: ratchet.count(e)[0] is None, "null": lambda e: bool(ratchet.self_test("X", e)[1]),
                "perturb": lambda e: bool(ratchet.self_test("X", e)[1]),
                "refuse": lambda e: not ratchet.refusals("X", e)[1]}
        return [f"FAIL exit: the {k} run {'exiting 3 read as a pass' if dies else 'exiting 0 read as a failure'}"
                for k, fails in read.items() for dies in (True, False) if fails(entry(k if dies else "")) != dies]


def main(argv: list[str]) -> int:
    own = judge_controls() + reads_controls() + exit_controls()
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
        refused = list(pool.map(lambda c: ratchet.refusals(c, classes[c]), ids))
    bad = 0
    for cid in ratchet.undeclared_reads({c: classes[c] for c in ids}):
        print(f"FAIL {cid}: its entry in {ratchet.CONFIG.name} declares no `reads`: list the scopes its enumerator reads "
              "(the vocabulary is at `_scope_matches` in tools/pr/ci_predict.py)")
        bad += 1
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
    for lines, fails in refused:
        print("\n".join([*lines, *(f"FAIL {f}" for f in fails)])) if lines else None
        bad += len(fails)
    print(f"RESULT classes={len(ids)} controls_run={len(controls)} void={len(ratchet.void())} failed={bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
