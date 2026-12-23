#!/usr/bin/env python3
"""D11.M3 / D11.M2 (Scorecard Branch-Protection, NIST GOVERN 3.2, 4.3): merges to main with no green required check.

Metric: merged pulls of the window whose merged head has NO check-run of the required context (tools/policy/fixtures/
required-contexts.json, job `gate` of .github/workflows/ci.yml) that concluded success before merged_at. Any earlier
success at the head counts as green, so a later deferral red is not counted.
Key: GitHub's own check-run conclusion and completed_at at head.sha, never a body or a comment.
 recorded  of those, pulls where a comment on the pull or a #3394 line says the merge went round the gate (REASON below)
Perturbation: --grant N plants a success run at the head of the first N such pulls: the count falls by exactly N.
Null control: the same count for `pr-contract / pr-contract`-independent job `prelude` (runs on every pull, fails rarely).
Run (export root): python3 dev/audit/rounds/round12/D11/s2/red_gate_merges.py --cache DIR [--grant N] [--context NAME] [--show]
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, window 92d38ecb..baseline; counts, contention-immune.
"""
import envtail  # thread pin and the contract's tail lines
import argparse, collections, json, pathlib, re
p = argparse.ArgumentParser(); p.add_argument("--cache", required=True); p.add_argument("--grant", type=int, default=0); p.add_argument("--context", default="gate"); p.add_argument("--show", action="store_true"); a = p.parse_args()
wf = pathlib.Path(".github/workflows/ci.yml").read_text(); assert re.search(r"^  gate:\s*$", wf, re.M), "ci.yml has no `gate` job"
C = pathlib.Path(a.cache); J = lambda n: json.loads((C / f"{n}.json").read_text()); W = J("window"); rec = J("3394.comments")
REASON = re.compile(r"ruleset[- ](path|disabled|window)|admin (bypass|mer)|bypass of|--allow-red|agy-cloud-admin-merge|owner(?:'s)? ruling[^.\n]*cloud", re.I)
bad = []; tot = 0; grant = a.grant
for n in sorted({c["pr"] for c in W["commits"] if c["pr"]}):
    q = J(f"{n}.pull"); t = q["merged_at"]; tot += 1
    r = [c for c in J(f"{n}.checks") if c["name"] == a.context and c["app"] == "github-actions"]
    if any(c["conclusion"] == "success" and c["completed_at"] <= t for c in r): continue
    if grant: grant -= 1; continue
    done = [c for c in r if c["completed_at"] and c["completed_at"] <= t]
    why = any(REASON.search(c["body"] or "") for c in J(f"{n}.comments")) or any(re.search(rf"(?:#|pull/){n}\b", l) and REASON.search(l) for c in rec for l in (c["body"] or "").split("\n"))
    bad.append(dict(n=n, at=t, by=q["merged_by"]["login"], prod=any(f.startswith("custom_components/") for f in J(f"{n}.files")), concluded_red=any(c["conclusion"] == "failure" for c in done), why=why, title=q["title"][:60]))
L = len(bad); s = lambda k: sum(b[k] for b in bad)
print(f"RESULT merged_pulls={tot} pulls\nRESULT merged_without_green_{a.context}={L} pulls\nRESULT concluded_red={s('concluded_red')} pulls\nRESULT touching_production={s('prod')} pulls\nRESULT reason_recorded={s('why')} pulls\nRESULT unrecorded={L - s('why')} pulls")
wk = collections.Counter(b["at"][:7] + "-" + "abc"[min(2, (int(b["at"][8:10]) - 1) // 10)] for b in bad); print("INFO by_decade", dict(sorted(wk.items())), "merged_by", dict(collections.Counter(b["by"] for b in bad)))
if a.show:
    for b in bad: print(b)
