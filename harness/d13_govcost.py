#!/usr/bin/env python3
"""D13 r12pre slice 3 (step M5) -- drives the PRODUCTION
tools/audit/round4/D11/governance_cost.py:main (GOV, bare, dur) over the window
2026-12-12T14:15:42Z .. 2026-12-19T14:15:42Z (116 first-parent merges of baseline
20d2f3a9e5), d11lib.merged_prs/check_runs fed from d13_collect.py's REST cache.

COMMAND (from a worktree at the baseline):
  D13_CACHE=<cache> python3 d13_govcost.py [--perturb=MODE]
MODES
  none            production as is.
  twins           G1 perturbation: GOV += {sweep-self, arch-score} -> governance_share rises.
  twins-null      G1 null control: GOV += {fast (3.14, 1/4)} (a code-gate leg) -- moves
                  the share too, showing the share reads names; the claim rests on the
                  workflow-file rule, quoted in the finding, not on the move alone.
  executed-rounds G2 perturbation: skipped check runs dropped before main() reads them
                  -> body_rounds_mean falls from the skipped-caller-inflated value.
  merge-surface   G3 perturbation: the merge commit's CI check runs (ci.yml job ids and
                  `<unit> / ` names) are added to each merge's runs -> seconds/merge rise.
KEY: a merge is its PR number from REST commits/<merge sha>/pulls; seconds are GitHub's
completed_at - started_at (contention-immune), skipped runs excluded from gate seconds
as production does.
"""
import json, os, sys, pathlib
CACHE = pathlib.Path(os.environ.get("D13_CACHE", "cache"))
MODE = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--perturb=")), "none")
os.environ.setdefault("D11_WINDOW_START", "2026-12-12T14:15:42Z")
os.environ.setdefault("D11_WINDOW_END", "2026-12-19T14:15:42Z")
os.environ["D11_CACHE"] = str(CACHE / "d11")
sys.path.insert(0, "tools/audit/round4/D11")
import governance_cost as G  # noqa
L = G.L
rows = json.load(open(CACHE / "window.json"))
CI = {"prelude", "cancel-superseded", "tests", "codeql", "governance", "hassfest", "validate",
      "kernel-points", "arch-score", "budget-raise-gate", "pr-contract", "gate", "sweep-self"}
if MODE == "twins":
    G.GOV |= {"sweep-self", "arch-score"}
if MODE == "twins-null":
    G.GOV |= {"fast (3.14, 1/4)"}
by_head = {}
for r in rows:
    rs = list(r["runs_head"])
    if MODE == "merge-surface":
        rs += [c for c in r["runs_merge"] if c["name"] in CI or c["name"].split(" / ")[0] in CI]
    if MODE == "executed-rounds":
        rs = [c for c in rs if c["conclusion"] != "skipped"]
    by_head[r["head"]] = rs
L.check_runs = lambda sha: by_head.get(sha)
L.merged_prs = lambda cache=True: {r["pr"]: {"number": r["pr"], "mergedAt": r["merged_at"],
                                             "headRefOid": r["head"]} for r in rows}
print(f"MODE={MODE}")
G.main()
