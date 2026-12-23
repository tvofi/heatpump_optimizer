#!/usr/bin/env python3
"""Verifier D11-late, s2-06 and s2-07, by git at any ref. Entries and bytes of RULINGS.md above `## Superseded`; for the six entries, whether each
remaining clause of the entry is findable in a policy file (a residual clause means `drop` would lose something). Handover statements against the
tree. Paths cited by decisions not in the tree, split by whether git ever tracked them (a moved path, against one that never existed).
Run: python3 rulings_and_records.py --repo R --ref SHA --since SHA"""
import argparse, re, subprocess
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--repo", "--ref", "--since")]; a = p.parse_args()
g = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True).stdout; sh = lambda r, f: g("show", f"{r}:{f}")
for r in (a.since, a.ref):
    t = sh(r, "dev/programme/RULINGS.md"); print(f"RESULT {r[:10]} entries={len(re.findall(r'^- ', t.split(chr(10) + '## Superseded')[0], re.M))} bytes={len(t.encode())}")
POL = ["CLAUDE.md", "dev/governance", ".claude/rules", ".claude/skills", "dev/audit/README.md"]
for name, words in {"raise": ["launder"], "denominator": ["check everything"], "fold-in": ["folds into the ongoing round"], "freeze": ["local prototype", "proposal-triage"], "re-read": ["policy-corpus.txt"], "advisory-fork": ["private fork", "2026-12-02"]}.items():
    print("INFO", name, {w: g("grep", "-lF", "-e", w, a.ref, "--", *POL).replace(a.ref + ":", "").split()[:4] for w in words})
H = re.sub(r"\s+", " ", sh(a.ref, "dev/programme/HANDOVER.md")); tree = set(g("ls-tree", "-r", "--name-only", a.ref).split("\n"))
c1 = "`CADENCE` D5:1, D6:1 in the code-owned `audit-find.js`" in H and "CADENCE" not in sh(a.ref, ".claude/workflows/audit-find.js")
co = sh(a.ref, "tools/audit/seat/closeout.py"); c2 = "the defaults are `~/hpo-orch`" in H and "--orch-root is required" in co
c3 = "which is only on the ref" in H and "dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md" in tree
print(f"RESULT handover_false={c1 + c2 + c3} cadence={c1} orch_root={c2} rca={c3}")
dirs = {"/".join(f.split("/")[:i]) for f in tree for i in range(1, f.count("/") + 1)}; top = {f.split("/")[0] for f in tree if "/" in f}; C = set()
for f in tree:
    if re.match(r"dev/governance/decisions/0.*\.md$", f): C |= {q for q in re.findall(r"`([\w.\-]+/[\w./\-]+)`", sh(a.ref, f)) if q.split("/")[0] in top and "round" not in q}
D = [q for q in C if q.rstrip("/") not in tree and q.rstrip("/") not in dirs]; ever = [q for q in D if g("log", "-1", "--format=%h", a.ref, "--", q.rstrip("/") + ("*" if re.search(r"/\d{4}$", q) else ""))]
print(f"RESULT cited={len(C)} dead={len(D)} once_tracked={len(ever)} never={[q for q in D if q not in ever]}")
