#!/usr/bin/env python3
"""D11.M3's universe, one item per line: every first-parent commit of the window (each maps to a merged pull or to none),
every policy-set file, every rulings entry, and the four single readings (budgets, friction histogram, handover, plan).
Run (export root): python3 dev/audit/rounds/round12/D11/s2/m3_universe.py --repo <checkout>
Hooks tools/policy/policy_lint.mjs --corpus-filter. Window 92d38ecb640bd462f2e19c0814d0f0b7df1ee692..3b7bae2f984dbdc4b29666e326816db30af4c2ce.
"""
import argparse, pathlib, subprocess
p = argparse.ArgumentParser(); p.add_argument("--repo", required=True); a = p.parse_args(); B = "3b7bae2f984dbdc4b29666e326816db30af4c2ce"
g = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True, check=True).stdout.split("\n")[:-1]
for s in g("log", "--first-parent", "--format=%H", f"92d38ecb640bd462f2e19c0814d0f0b7df1ee692..{B}"): print("commit", s)
ls = g("ls-tree", "-r", "--name-only", B)
c = subprocess.run(["node", "tools/policy/policy_lint.mjs", "--corpus-filter"], input="\n".join(ls), capture_output=True, text=True, check=True).stdout.split()
for f in sorted(set(c) | {f for f in ls if f.startswith("dev/governance/decisions/") or f == "dev/programme/RULINGS.md"}): print("policy-file", f)
n = 0
for i, l in enumerate(pathlib.Path("dev/programme/RULINGS.md").read_text().split("\n"), 1):
    if l.startswith("## Superseded"): break
    if l.startswith("- "): print("rulings-entry line", i)
for x in ("policy_lint --budgets", "policy_lint --stats", "dev/programme/HANDOVER.md", "dev/programme/plan-2026-09-open-issues.md"): print("reading", x)
