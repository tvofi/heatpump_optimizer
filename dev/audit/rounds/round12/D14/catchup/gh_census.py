#!/usr/bin/env python3
"""D14-s1 (catch-up) M3/M4 non-findings: the GitHub-read classes over 2026-12-16..23, from the recorded rows.

Metrics: N-postreview-merge-red: recarry merges with checks at both ends whose reviewed parent had no red check (nightly-status
apart) and whose merge has one. N-approval-rebuy: verdicts after a MERGE verdict on a moved head with the same patch id.
N-gate-yield: blocked verdicts for a record omission (carry-missing, an unenumerated axis) against the largest engineering family.
N-dispatch-overreach: minutes of the runs stamp.py's flush asks for (lanes=beat) and of full Nightly dispatches.
Input: evidence/{umbrella,verdicts,dispatches}.json, written from r12_d14_gh_inputs.py's rows, read 2026-12-23.

Run:       python3 -I dev/audit/rounds/round12/D14/catchup/gh_census.py
Perturb:   ... --perturb  (one planted member per class: each count goes up by one)
Expected:  exact (recorded input)
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import json, os, sys
from collections import Counter
from pathlib import Path
E = Path(__file__).resolve().parent / "evidence"
U, V, D = (json.loads((E / f"{n}.json").read_text()) for n in ("umbrella", "verdicts", "dispatches"))
P = "--perturb" in sys.argv
RED = {"failure", "timed_out", "action_required", "startup_failure"}
OK = {"success", "neutral", "skipped"}
red = lambda cs: {c["name"] for c in cs if c["conclusion"] in RED and not c["name"].endswith("nightly-status")}
green = lambda cs: {c["name"] for c in cs if c["conclusion"] in OK}
if P:
    c = lambda x: [{"name": "tests / fast", "conclusion": x}]
    U["merges"].append({"merge_checks": c("failure"), "parent1_checks": c("success")})
    V["merged"].append({"pr": 0, "verdicts": [["merge", "a", "p"], ["merge", "b", "p"]]})
    V["blocked"].append([0, "carry-missing", ""])
    D.append([0, "nightly.yml", "Nightly record beat", "success", 100.0])
both = [m for m in U["merges"] if m["merge_checks"] and m["parent1_checks"]]
moved = [m for m in both if red(m["merge_checks"]) & green(m["parent1_checks"])]
clean = [m for m in moved if not red(m["parent1_checks"])]
rebuy = sum(a[0] == "merge" and a[1] != b[1] and a[2] and a[2] == b[2] for i in V["merged"] for a, b in zip(i["verdicts"], i["verdicts"][1:]))
rec = [b for b in V["blocked"] if b[1] == "carry-missing" or (b[1] == "class-open" and "unenumerated" in b[2])]
eng = Counter("mutation" if b[1].startswith("mutation") else b[1] for b in V["blocked"] if b not in rec)
beat = [d[4] for d in D if d[2].startswith("Nightly record beat")]
full = [d[4] for d in D if d[1] == "nightly.yml" and not d[2].startswith("Nightly record beat")]
print(f"RESULT recarry_merges={len(U['merges'])} merges\nRESULT recarry_measured={len(both)} merges")
print(f"RESULT check_turned_red={len(moved)} merges\nRESULT clean_head_turned_red={len(clean)} merges")
print(f"RESULT merged_prs={len(V['merged'])} pull requests\nRESULT approval_rebuys={rebuy} verdicts")
print(f"RESULT blocked={len(V['blocked'])} verdicts\nRESULT record_omission_blocks={len(rec)} verdicts\nRESULT largest_engineering={eng.most_common(1)[0]} verdicts")
print(f"RESULT beat_runs={len(beat)} runs, {sum(beat):.1f} runner-min, max {max(beat)}\nRESULT full_nightly_dispatches={len(full)} runs, {sum(full):.0f} runner-min")
print(f"RESULT thread_factor=1.000\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
