#!/usr/bin/env python3
"""Metric: judging refusals of the Python instruments (a site that refuses what it judged, not a usage error or a failed external call)
of the CI-wired governance instruments that no self-test of the instrument pins, over the judging refusals measured.

Command (export root): python3 dev/audit/rounds/round13/D11/s1/classify.py   (reads refusals.jsonl and reach.jsonl)
Hooks: the instruments' own refusals, measured by refusals.py (neutered one at a time) and reach.py (never entered).
Perturbation: a self-test case that trips a listed site -> uncovered_judging falls by one after re-measuring (down).
Leave-one-out: the share with each instrument dropped. Expected: see REPORT.md, exact.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux container.
"""
import collections, json, os, re, sys
from pathlib import Path
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H))
import controls as C, refusals as R  # noqa: E402
USAGE = re.compile(r"usage|__doc__|argv|unknown option|len\(pos\)|is required|needs --|needs exactly", re.I)
CALL = re.compile(r"^rc raise|^code raise|returncode|HTTP|status != 200|st != 200|\brc != 0|rc_rdy|stderr|could not (read|run|check out)|which\(|mktemp|\|\| (return|exit) [0-9]|exited", re.I)
CONTROL = re.compile(r"selftest|self_test|mutants")
rows = []
for l in (H / "refusals.jsonl").open():
    r = json.loads(l); rows.append((r["tool"], r["line"], r["test"], r["body"], r["rc"] == 0, "neutered", r["kind"]))
if (H / "reach.jsonl").exists():
    for l in (H / "reach.jsonl").open():
        r = json.loads(l)
        miss = [tuple(x) for x in r["unreached"]]
        if r["rc"]:              # refusals.py --from-reach neutered its never-entered sites; the entered ones are covered
            if "owner_only" in r["tool"]: continue
            got = {(x[1], x[2]) for x in rows if x[0] == r["tool"]}
            if any(s not in got for s in miss if s in {(y[0], y[2]) for y in R.sites(C.ROOT, r["tool"])}): print("PENDING", r["tool"]); continue
            rows += [(r["tool"], s[0], s[2], s[3], False, "reach", s[1]) for s in R.sites(C.ROOT, r["tool"]) if (s[0], s[2]) not in miss]; continue
        for s in R.sites(C.ROOT, r["tool"]):
            rows.append((r["tool"], s[0], s[2], s[3], (s[0], s[2]) in miss, "reach", s[1]))
APPEND = re.compile(r"(err|bad|fail|problem|refus|finding|miss|violat|why|reason)\w*\.append\(", re.I)
# Shell sites stay out: text alone does not part a refusal from self-test code or from `|| return 1` after a failed
# call (read by hand in bus.sh, app_approve.sh, open_pr.sh). An `append` counts only on a list named for refusals.
rows = [r for r in rows if r[0].endswith(".py") and (r[6] != "append" or APPEND.search(r[3]))]
kind = lambda r: "control" if CONTROL.search(r[0]) else "usage" if USAGE.search(r[2] + r[3]) else "call" if CALL.search(r[2] + " " + r[3]) else "judging"
if (H / "driven_elsewhere.txt").exists():     # files whose refusals another CI program drives (gate_controls.py)
    drv = (H / "driven_elsewhere.txt").read_text().split(); rows = [r for r in rows if r[0] not in drv]
t, u = collections.Counter(), collections.Counter(); per = collections.defaultdict(lambda: [0, 0])
for r in rows:
    k = kind(r); t[k] += 1; u[k] += r[4]
    if k == "judging": per[r[0]][0] += 1; per[r[0]][1] += r[4]
for r in rows:
    if r[4] and kind(r) == "judging": print("UNCOVERED", f"{r[0]}:{r[1]}", r[5], "|", r[2][:80], "|", r[3][:90])
(H / "uncovered.txt").write_text("\n".join(sorted({f"{r[0]}:{r[1]}" for r in rows if r[4] and kind(r) == "judging"})) + "\n")
for k in t: print(f"RESULT {k}_sites={t[k]} count\nRESULT uncovered_{k}={u[k]} count")
T, U = t["judging"], u["judging"]
loo = {x: (U - b) / (T - a) for x, (a, b) in per.items() if T > a}
print(f"RESULT instruments={len(per)} count\nRESULT instruments_with_gap={sum(b > 0 for a, b in per.values())} count\nRESULT share={U / T:.3f} ratio")
print(f"RESULT loo_min={min(loo.values()):.3f} ratio ({min(loo, key=loo.get)})\nRESULT loo_max={max(loo.values()):.3f} ratio")
C.footer()
