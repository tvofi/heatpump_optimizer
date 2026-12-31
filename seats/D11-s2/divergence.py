#!/usr/bin/env python3
"""Policy text against the owner's rulings file: mandates that differ, mandates stated twice, and the file's growth.

Metrics: diverging = pairs below, read by hand, whose two quotes are BOTH present in the tree under test and state different
         obligations; restated = pairs whose two quotes are both present and state the same one.
         rulings_entries / rulings_bytes at --ref and at --prev (D11.md M3's awk count).
A pair leaves the count when either side is rewritten, which is what a fix does.
Hooks:   dev/programme/RULINGS.md and the policy files that `policy_lint.mjs --corpus-filter` prints.
Run:     python3 dev/audit/rounds/round13/D11/s2/divergence.py [--repo <clone with history>] [--perturb]
--perturb: in memory, removes the sentence "Absent is not green." from every policy file -> diverging falls by 1.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact.
"""
import re, subprocess, sys

RUL = "dev/programme/RULINGS.md"
O = "dev/governance/roles/orchestrator.md"
DIVERGE = [
    ("a merge without GitHub's gate", RUL, "cloud tests stand in for GitHub at every step, review start, mint, posting the signed verdict, approval and merge",
     O, "`gate` passed at the head. Absent is not green."),
    ("a merge outside the train", RUL, "admin merges with ruleset disable for instrument only errors",
     "dev/programme/HANDOVER.md", "**No merge outside the train** (tvofi, 2026-10-26)"),
    ("which groups pass the cap", RUL, "Critical path, outside and owner groups are never on hold, they go above the cap",
     O, "**The soft cap gates only dispatching a new roster group**"),
]
RESTATE = [
    ("finders cover everything", RUL, "check everything in their dimension", "dev/governance/roles/COMMON.md", "check everything in their dimension"),
    ("AI only where no mechanical check can", RUL, "the AI should only do things no reasonably simple mechanical check can do",
     "dev/governance/roles/designer.md", "the AI should only do things no reasonably simple mechanical check can do"),
    ("four branches at round end", RUL, "maximum 4 branches", "dev/audit/README.md", "leaving at most four branches on `origin`"),
]


def norm(t):
    return re.sub(r"\s+", " ", t)


def main():
    repo = sys.argv[sys.argv.index("--repo") + 1] if "--repo" in sys.argv else "."
    read = lambda f: norm(open(f).read())
    def text(f):
        t = read(f)
        return t.replace("Absent is not green.", "") if "--perturb" in sys.argv and f != RUL else t
    n = {}
    for kind, pairs in (("diverging", DIVERGE), ("restated", RESTATE)):
        n[kind] = 0
        for what, fa, a, fb, b in pairs:
            both = norm(a) in text(fa), norm(b) in text(fb)
            n[kind] += all(both)
            print(f"{kind} {'BOTH PRESENT' if all(both) else both} {what}\n    {fa}: {a}\n    {fb}: {b}")
    for name, ref in (("prev", "8178ae9f363ace2c6a66a59ee2322d0c08012cb7"), ("baseline", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894")):
        t = subprocess.run(["git", "-C", repo, "show", f"{ref}:{RUL}"], capture_output=True, text=True, check=True).stdout
        k = 0
        for l in t.splitlines():
            if l.startswith("## Superseded"):
                break
            k += l.startswith("- ")
        print(f"RESULT rulings_entries_{name}={k} count")
        print(f"RESULT rulings_bytes_{name}={len(t.encode())} bytes")
    for k, v in n.items():
        print(f"RESULT {k}={v} count")


if __name__ == "__main__":
    main()
