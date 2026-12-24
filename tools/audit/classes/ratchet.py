#!/usr/bin/env python3
"""The class ratchet's driver: runs each audit class's enumerator, and its controls.

`dev/audit/config/class_ratchet.json` holds one entry per class (bugclasses.json id).
Each entry names its enumerator (a module beside this one), the arguments of its
tree run, the scopes of the files that run reads (`reads`, from which
`tools/pr/ci_predict.py` picks the classes a diff can move), the `key=N` it prints
for the class's count, the regex of a seam line, and its two controls:

  null      arguments under which the enumerator reads a known-clean input; the
            entry's `key` (or the null's own `key`) must read 0.
  perturb   arguments under which it plants one instance; the read must be the
            count of `base` ("tree" or "null") plus one, or, where the enumerator
            checks its own plants, the literal `expect`.
  refuse    (optional) runs on an input the enumerator cannot read: each must exit
            non-zero and print `says`. Run on the gate for every class that has one.

A class whose perturbation does not move its count by exactly one is void
(judge.md step 2): `--controls` fails for it, and the ratchet holds no count.

Usage (from the repository root):
  python3 tools/audit/classes/ratchet.py [--class ID ...]      tree counts
  python3 tools/audit/classes/ratchet.py --controls [ID ...]  null + perturbation per class
`tests/class_ratchet.py` refuses a count above its recorded value.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CONFIG = ROOT / "dev" / "audit" / "config" / "class_ratchet.json"
TIMEOUT_S = 900


def load() -> dict:
    """The ratcheted classes: id -> entry."""
    return json.loads(CONFIG.read_text())["classes"]


def void() -> dict:
    """The void classes: id -> the measurement that voided each (no count is held)."""
    return json.loads(CONFIG.read_text()).get("void", {})


def undeclared_reads(classes: dict) -> list[str]:
    """The classes whose `reads` is not a non-empty list of scopes: no diff could be scoped to them."""
    return sorted(c for c, e in classes.items() if not (
        isinstance(e.get("reads"), list) and e["reads"] and all(isinstance(s, str) and s for s in e["reads"])))


def run(entry: dict, args: list[str]) -> tuple[str, int]:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(
        [str(ROOT / "tests" / "hastub"), str(ROOT / "custom_components")])}
    for pin in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env.setdefault(pin, "1")
    p = subprocess.run([sys.executable, str(ROOT / entry["enumerator"]), *args], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=TIMEOUT_S)
    return p.stdout + p.stderr, p.returncode


def read_key(text: str, key: str) -> int | None:
    """The last `key=N` the enumerator printed; None when it printed none."""
    hits = re.findall(r"(?:^|[\s(])" + re.escape(key) + r"=(\d+)\b", text, re.M)
    return int(hits[-1]) if hits else None


def count(entry: dict) -> tuple[int | None, list[str], str]:
    out, rc = run(entry, entry.get("args", []))
    if rc != 0:
        return None, [], f"EXIT {rc}\n{out}"
    seams = [m.group(1).strip() for m in re.finditer(entry["seam"], out, re.M)]
    return read_key(out, entry["key"]), seams, out


def self_test(cid: str, entry: dict | None = None, tree: int | None = None) -> tuple[list[str], list[str]]:
    """The class's null control and perturbation: (one line per run, the failures, empty when both
    hold). `tree` is the class's tree count when the caller has it (a perturbation based on the tree
    reads it plus one)."""
    entry = entry or load()[cid]
    bad, lines = [], []
    null = entry["null"]
    out, rc = run(entry, null["args"])
    got_null = read_key(out, null.get("key", entry["key"]))
    lines.append(f"CONTROL {cid} null {' '.join(null['args'])}: {null.get('key', entry['key'])}={got_null} rc={rc} (want 0)")
    if rc != 0:
        bad.append(f"{cid}: null control exited {rc}")
    elif got_null != 0:
        bad.append(f"{cid}: null control read {got_null}, not 0")
    for pert in entry["perturb"] if isinstance(entry["perturb"], list) else [entry["perturb"]]:
        out, rc = run(entry, pert["args"])
        key = pert.get("key", entry["key"])
        got = read_key(out, key)
        if "expect" in pert:
            want = pert["expect"]
        else:
            if pert.get("base", "tree") == "null":
                base = got_null
            else:
                tree = count(entry)[0] if tree is None else tree
                base = tree
            want = None if base is None else base + 1
        lines.append(f"CONTROL {cid} perturb {' '.join(pert['args'])}: {key}={got} rc={rc} (want {want})")
        if rc != 0:
            bad.append(f"{cid}: perturbation {' '.join(pert['args'])} exited {rc}")
        elif got is None or got != want:
            bad.append(f"{cid}: perturbation {' '.join(pert['args'])} read {got}, not {want} -- the harness "
                       "does not move under its own perturbation (void, judge.md step 2)")
    return lines, bad


def refusals(cid: str, entry: dict) -> tuple[list[str], list[str]]:
    """The class's broken inputs: (one line per run, the failures). A silent zero there is a pass on nothing."""
    bad, lines = [], []
    for r in entry.get("refuse", []):
        out, rc = run(entry, r["args"])
        lines.append(f"CONTROL {cid} refuse {' '.join(r['args'])}: rc={rc} (want non-zero, {r['says']!r})")
        if rc == 0 or r["says"] not in out:
            bad.append(f"{cid}: broken input {' '.join(r['args'])} exited {rc} without {r['says']!r}")
    return lines, bad


def main(argv: list[str]) -> int:
    classes = load()
    ids = [a for a in argv if not a.startswith("--")] or sorted(classes)
    if "--controls" in argv:
        bad = []
        for cid in ids:
            for lines, fails in (self_test(cid, classes[cid]), refusals(cid, classes[cid])):
                print("\n".join(lines)) if lines else None
                bad += fails
        for b in bad:
            print("FAIL", b)
        print(f"RESULT controls_classes={len(ids)} failed={len(bad)}")
        return 1 if bad else 0
    failed = 0
    for cid in ids:
        n, seams, out = count(classes[cid])
        if n is None:
            print(f"FAIL {cid}: enumerator failed or emitted no {classes[cid]['key']}= line")
            print(out.strip()[:400], file=sys.stderr)
            failed += 1
            continue
        for s in seams:
            print(f"SEAM {cid} {s}")
        print(f"RESULT {cid} {classes[cid]['key']}={n} recorded={classes[cid]['count']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
