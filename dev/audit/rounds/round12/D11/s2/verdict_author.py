#!/usr/bin/env python3
"""OWASP LLM01/LLM06 governance check: does tools/pr/cancel_superseded.py:has_merge_verdict (run by
ci.yml's `cancel-superseded` step with the workflow token) take a `Fix review: merge` comment as a
verdict whatever account wrote it? proof_watch.py, the verdict reader the merge path uses, accepts
only VERDICT_AUTHORS (hpo-approver[bot]).

Metric: of 3 fixture comment authors {stranger User, hpo-author[bot], hpo-approver[bot]}, each posting
'Fix review: merge <40-hex>', the number has_merge_verdict accepts as a verdict (count key: author).
Instrumented symbol: tools/pr/cancel_superseded.py:has_merge_verdict.
Command (from the worktree root): python3 dev/audit/rounds/round12/D11/s2/verdict_author.py [--perturb]
  --perturb swaps in the one-line fix: accept only comments whose user.login is in proof_watch's
  VERDICT_AUTHORS (read from tools/pr/app_approve.sh as proof_watch reads it).
Expected at baseline 20d2f3a9e5: accepted=3 (non_approver_accepted=2); --perturb: accepted=1 (0). Exact.
"""
import os, re, resource, sys, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
t0p, t0t = time.process_time(), time.thread_time()
sys.path.insert(0, "tools/pr")
import cancel_superseded as cs
authors = set(re.search(r'^VERDICT_AUTHORS="(.*)"$', open("tools/pr/app_approve.sh").read(), re.M).group(1).split())
if "--perturb" in sys.argv:
    def has_merge_verdict(api, repo, pr):
        got = api(["--paginate", "--slurp", f"repos/{repo}/issues/{pr}/comments?per_page=100"])
        if not isinstance(got, list):
            return None
        return any(str(c.get("body") or "").startswith("Fix review: merge") and (c.get("user") or {}).get("login") in authors
                   for page in got for c in (page if isinstance(page, list) else []))
    cs.has_merge_verdict = has_merge_verdict
H = "a" * 40
acc = nonappr = 0
for login in ("stranger", "hpo-author[bot]", "hpo-approver[bot]"):
    api = lambda argv, login=login: [[{"user": {"login": login}, "body": f"Fix review: merge {H}"}]]
    ok = cs.has_merge_verdict(api, "o/r", 7)
    acc += bool(ok); nonappr += bool(ok) and login not in authors
null = cs.has_merge_verdict(lambda argv: [[{"user": {"login": "hpo-approver[bot]"}, "body": "Fix review: blocked x"}]], "o/r", 7)
print(f"RESULT verdict_authors={len(authors)} ({sorted(authors)})")
print(f"RESULT accepted={acc} authors")
print(f"RESULT non_approver_accepted={nonappr} authors")
print(f"RESULT null_control_blocked_verdict_accepted={int(bool(null))} (must be 0 in both arms)")
tp, tt = time.process_time() - t0p, time.thread_time() - t0t
print(f"RESULT thread_factor={tp / tt if tt else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
