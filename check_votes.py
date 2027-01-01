"""check_votes.py REPORT.json FINDINGS.json: every finding has one vote with executed numbers (verifier.md steps 1 to 5)."""
import json, sys
r, f = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); bad = []
votes = r.get("votes"); votes = votes if isinstance(votes, list) else []
if not votes: bad.append("REPORT.json holds no list `votes`")
ids = [x["id"] for x in f]; seen = [v.get("id") for v in votes]
for i in ids:
    n = seen.count(i)
    if n != 1: bad.append(f"{i}: {n} votes, 1 is owed"); continue
    v = votes[seen.index(i)]
    if v.get("vote") not in ("verify", "weaken", "refute", "unresolved"): bad.append(f"{i}: vote is {v.get('vote')!r}")
    for k in ("severity", "value", "metric_definition", "method", "attacks", "reproduced", "independent_value", "reachable", "class", "seam_rule_enumerates"):
        if v.get(k) in (None, "", [], {}): bad.append(f"{i}: `{k}` is empty; write the number or why it cannot be had")
for i in seen:
    if i not in ids: bad.append(f"{i}: a vote on no finding of this unit")
print("\n".join(bad) or f"OK {len(ids)} findings, {len(votes)} votes"); sys.exit(bool(bad))
