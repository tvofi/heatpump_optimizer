#!/usr/bin/env python3
"""R11-CARRY-PREDICT-P2: the round-10 HEAD-ONLY census of cited reds, re-run at today's data.

Input: every `Fix review: blocked <sha> ... (ci-red|root-cause-unanswered)` line in an
issue comment created on or after 2026-11-15 (the literal below). A cited red is a failed check run at the
blocked head whose name (or its part after the last ` / `) the verdict line names.
Each is PR-CONTRACT (pr-contract itself) or RED-AT-EARLIER (the same name failed on an
earlier commit of the pull request, so prepr's step 7c could read it). Otherwise it is HEAD-ONLY
(failed only at the blocked head: no reading arm sees it, only a predicting one).

  <pr> <sha> <check> <class>                 one line per cited red
  RESULT verdicts=<n> cited=<n> head_only=<n> pr_contract=<n> red_at_earlier=<n>
  HEAD-ONLY <count> <check>
  RESULT uncited_failures=<n>                null control: failures no verdict named

The bare name `gate` matches by substring, so its count is an upper bound. Network:
`gh api` REST reads only, minutes; run it in the background.

    python3 -I dev/audit/harnesses/r11_head_only_census.py
"""
import json, re, subprocess, collections
R = "repos/tvofi/heatpump_optimizer"
def api(p):
    return json.loads(subprocess.run(["gh", "api", p], capture_output=True, text=True, check=True).stdout)
def pages(base):
    out, n = [], 1
    while True:
        d = api(f"{base}{'&' if '?' in base else '?'}per_page=100&page={n}")
        if isinstance(d, dict): d = d.get("check_runs", [])
        out += d
        if len(d) < 100: return out
        n += 1
RX = re.compile(r"^Fix review: blocked ([0-9a-f]{7,40})\b.*\b(ci-red|root-cause-unanswered)\b", re.M)
comments = pages(f"{R}/issues/comments?since=2026-11-15T00:00:00Z")
comments = [c for c in comments if c["created_at"] >= "2026-11-15T00:00:00Z"]
cache = {}
def runs(sha):
    if sha not in cache:
        cache[sha] = pages(f"{R}/commits/{sha}/check-runs")
    return cache[sha]
rows, verdicts, uncited, seen = [], 0, 0, set()
for c in comments:
    for m in RX.finditer(c["body"]):
        verdicts += 1
        pr = c["issue_url"].rsplit("/", 1)[1]
        sha = api(f"{R}/commits/{m.group(1)}")["sha"]
        line = c["body"][m.start():].split("\n",1)[0]
        fails = sorted({r["name"] for r in runs(sha) if r["conclusion"] == "failure"})
        cited = [n for n in fails if n in line or n.rsplit(" / ", 1)[-1] in line]
        uncited += len(fails) - len(cited)
        if not cited: continue
        key = (pr, sha)
        if key in seen: continue
        seen.add(key)
        commits = [x["sha"] for x in pages(f"{R}/pulls/{pr}/commits")]
        earlier = commits[:commits.index(sha)] if sha in commits else []
        for n in cited:
            if "pr-contract" in n: cl = "PR-CONTRACT"
            elif any(r["name"] == n and r["conclusion"] == "failure" for e in earlier for r in runs(e)): cl = "RED-AT-EARLIER"
            else: cl = "HEAD-ONLY"
            rows.append((pr, sha, n, cl))
for r in rows: print("\t".join(r))
cnt = collections.Counter(r[3] for r in rows)
print(f"RESULT verdicts={verdicts} cited={len(rows)} head_only={cnt['HEAD-ONLY']} pr_contract={cnt['PR-CONTRACT']} red_at_earlier={cnt['RED-AT-EARLIER']}")
print(f"RESULT uncited_failures={uncited}")
for n, k in collections.Counter(r[2] for r in rows if r[3] == "HEAD-ONLY").most_common():
    print(f"HEAD-ONLY {k} {n}")
