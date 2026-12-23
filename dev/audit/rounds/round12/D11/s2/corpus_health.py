#!/usr/bin/env python3
"""D11.M3 size, direction and the rulings file.

Metrics: (1) rulings entries (the brief's awk rule) and bytes at two refs; (2) lines added / deleted over the policy corpus
between the refs (git diff --numstat --no-renames, the corpus of policy_lint.mjs --corpus-filter plus decisions and RULINGS);
(3) corpus files, words and bytes at each ref.
Hooks tools/policy/policy_lint.mjs (--corpus-filter) and dev/programme/RULINGS.md.
Perturbation: --drop-entries N removes N rulings entries in memory: rulings_entries falls by N.
Run (export root): python3 dev/audit/rounds/round12/D11/s2/corpus_health.py --repo <checkout> --since <ref> --base <ref> [--drop-entries N]
Counts and bytes: contention-immune.
"""
import envtail  # thread pin and the contract's tail lines
import argparse, subprocess
p = argparse.ArgumentParser(); [p.add_argument(x, required=True) for x in ("--repo", "--since", "--base")]; p.add_argument("--drop-entries", type=int, default=0); a = p.parse_args()
g = lambda *x: subprocess.run(["git", "-C", a.repo, *x], capture_output=True, text=True, check=True).stdout
RUL = "dev/programme/RULINGS.md"
def corpus(ref):
    ls = g("ls-tree", "-r", "--name-only", ref)
    c = subprocess.run(["node", "tools/policy/policy_lint.mjs", "--corpus-filter"], input=ls, capture_output=True, text=True, check=True).stdout.split()
    return sorted(set(c) | {f for f in ls.split() if f.startswith("dev/governance/decisions/") or f == RUL})
def rulings(ref, drop=0):
    t = g("show", f"{ref}:{RUL}"); n = 0
    for l in t.splitlines():
        if l.startswith("## Superseded"): break
        n += l.startswith("- ")
    return n - drop, len(t.encode())
C = {}
for tag, ref in (("since", a.since), ("base", a.base)):
    C[tag] = corpus(ref); T = [g("show", f"{ref}:{f}") for f in C[tag]]; n, b = rulings(ref, a.drop_entries if tag == "base" else 0)
    print(f"RESULT {tag}_corpus={len(C[tag])} files\nRESULT {tag}_corpus_words={sum(len(t.split()) for t in T)} words\nRESULT {tag}_corpus_bytes={sum(len(t.encode()) for t in T)} bytes\nRESULT {tag}_rulings_entries={n} entries\nRESULT {tag}_rulings_bytes={b} bytes")
A = D = 0; top = []
for l in g("diff", "--numstat", "--no-renames", a.since, a.base, "--", *sorted(set(C["since"]) | set(C["base"]))).splitlines():
    x, y, f = l.split("\t"); A += int(x); D += int(y); top.append((int(x) - int(y), f))
print(f"RESULT lines_added={A} lines\nRESULT lines_deleted={D} lines\nRESULT added_per_deleted={A / max(D, 1):.2f} ratio")
for d, f in sorted(top, reverse=True)[:8]: print("INFO grew", d, f)
