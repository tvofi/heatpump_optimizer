#!/usr/bin/env python3
"""Spike, never merged: the note's two rules over the captured check runs and the published records.
   python3 replay.py <repository root>   (heads.json beside it; the records are read from origin's refs)"""
import collections, json, re, subprocess, sys
from pathlib import Path
ROOT, HERE = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools/ci"))
import gate, shards  # noqa: E402
D = json.load(open(HERE / "heads.json"))
GITHUB_ONLY = {"codeql / Analyze (actions)", "codeql / Analyze (javascript-typescript)", "codeql / Analyze (python)",
               "hassfest / hassfest", "validate / validate-hacs", "governance / policy-docs",
               "budget-raise-gate / budget-raise-gate", "pr-contract / pr-contract"}
FIELDS = ("pr", "head", "base", "tree", "machine", "versions", "owed", "rows", "draw", "signature")
def state(checks, name):
    """green, red or waiting: the newest attempt that ended by itself decides; a cancelled or timed-out one judged nothing."""
    own = sorted((c for c in checks if c[1] == name), key=lambda c: c[4])
    for c in reversed(own):
        if c[2] == "completed" and c[3] not in ("cancelled", "timed_out", "skipped"):
            return "green" if c[3] == "success" else "red"
    return "waiting"
def names(h):
    fast = f"tests / {shards.FAST}"
    listed = {c[1] for c in h["checks"]}
    for n in gate.REQUIRED["pr-cc" if h["reaches_cc"] else "pr"]:
        if n != fast: yield n; continue
        ks = sorted(x for x in listed if re.fullmatch(r"tests / fast \(3\.14, \d+/\d+\)", x))
        yield from ks or [fast]
def git(*a): return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True).stdout
def record(pr, head):
    """The published record's fields, in the new names; None when no ref holds one."""
    for ref, f in ((f"ciproxy/{pr}-{head[:8]}", "RESULT.md"), (f"probe/ci-{pr}-{head[:8]}", "CI-RECEIPT.md")):
        sha = git("ls-remote", "origin", f"refs/heads/{ref}")[:40]
        t = git("show", f"{sha}:{f}") if sha else ""
        if t: return {m[1].lower() for m in re.finditer(r"^(\w[\w-]*)\s*[=:]", t, re.M)}
def door(h, have, complete=False):
    st = {n: state(h["checks"], n) for n in names(h)}
    red = [n for n in st if st[n] == "red"]; wait = [n for n in st if st[n] == "waiting"]
    why = [f"red: {n}" for n in red]
    if wait and not complete:
        why.append("no record" if have is None else "record lacks " + ",".join(f for f in FIELDS if f not in have))
    gh = [n for n in wait if n in GITHUB_ONLY]
    if gh: why.append(f"{len(gh)} GitHub-only waiting: " + ", ".join(n.split(" / ")[1] for n in gh))
    return ("REFUSE" if why else "PASS"), why, len(wait)
def main():
    bad = 0
    def show(tag, n, want, got, why):
        nonlocal bad; ok = want == got; bad += not ok
        print(f"{'ok  ' if ok else 'DIFF'} {tag:10} #{n} want {want} got {got}  {'; '.join(why)[:330]}")
    for n in (5013, 5022, 5024, 5026, 4994):
        h = D["heads"][str(n)]; show("door", n, "REFUSE", *door(h, record(n, h["head"]))[:2])
    for n in [4975] + D["healthy"]:
        g, why, w = door(D["heads"][str(n)], None); show("door", n, "PASS", g, why or [f"{w} waiting"])
    # The perturbation: were the same records complete, what would still refuse them?
    for n in (5013, 5022, 5024, 5026, 4994):
        g, why, _ = door(D["heads"][str(n)], None, complete=True); print(f"     if-complete #{n} {g}  {'; '.join(why)[:300]}")
    print("DIFF", bad); return bad
if __name__ == "__main__": sys.exit(bool(main()))
