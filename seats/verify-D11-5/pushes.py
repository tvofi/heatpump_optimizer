#!/usr/bin/env python3
"""D11-s2-01, reach of the seam rule. Metric: pushes to main in the window up to #5033 whose rule suite holds no required_status_checks
evaluation, split by whether the pushed commit is the merge commit of a window pull request. Run: python3 pushes.py <workdir> <clone>"""
import collections, glob, json, subprocess, sys
W, G = sys.argv[1:3]
S = json.load(open(W + "/suites.json")); S = S if isinstance(S, list) else list(S.values())
m = {json.load(open(f))["pr"]["merge_commit_sha"] for f in glob.glob(W + "/prs/*.json")}
x = [s for s in S if "2026-12-21T15:14" <= s["pushed_at"] < "2026-12-31T04:18"
     and not any(e["rule_type"] == "required_status_checks" for e in s["rule_evaluations"])]
o = [s for s in x if s["after_sha"] not in m]
sub = lambda s: subprocess.run(["git", "-C", G, "log", "-1", "--format=%s", s["after_sha"]], capture_output=True, text=True).stdout.strip()[:40]
print(f"RESULT unevaluated_pushes={len(x)} count\nRESULT not_a_window_pr_merge={len(o)} count")
for k, n in collections.Counter(map(sub, o)).most_common(40): print("  ", n, k or "(commit not in the clone)")
