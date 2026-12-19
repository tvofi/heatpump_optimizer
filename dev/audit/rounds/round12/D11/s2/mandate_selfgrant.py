#!/usr/bin/env python3
"""OWASP LLM06/LLM01 x NIST GOVERN 3.2: approvals in the window that budget_raise_gate accepts under a
mandate grant whose own text declares it was written by an agent seat, not the owner.

Metric: number of window approving reviews (state APPROVED, by the owner account, citing a mandate id)
for which tools/policy/budget_raise_gate.py:mandate_state returns in-force at the review's submission
AND the cited mandate comment's body matches the same module's AGENT_DECLARED pattern.
Count key: the review (pull request, review id); the predicate is the production mandate_state verdict.
Instrumented symbol: tools/policy/budget_raise_gate.py:mandate_state (via mandate_grant), _mandate, AGENT_DECLARED.
Command (from the worktree root): python3 dev/audit/rounds/round12/D11/s2/mandate_selfgrant.py [--perturb]
  --perturb applies, in memory, the one-line fix: mandate_grant returns None when the body past its grammar line matches AGENT_DECLARED.
Inputs: the window's reviews, fetched read-only by fetch_window.py into $TMPDIR/d11s2_window (fetched if absent).
Expected at baseline 20d2f3a9e5 (2026-12-19, linux sandbox): agent_declared_mandates_in_force=2,
accepted_reviews_under_agent_mandate>=40; --perturb: both 0. Tolerance: exact (counts).
"""
import glob, json, os, re, resource, subprocess, sys, tempfile, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
t0p, t0t = time.process_time(), time.thread_time()
sys.path.insert(0, "tools/policy")
import budget_raise_gate as g
def _rest(c):
    """The mandate body past its grammar line (the grammar itself names 'mandate')."""
    return "\n".join(((c or {}).get("body") or "").strip().splitlines()[1:])
if "--perturb" in sys.argv:
    _orig = g.mandate_grant
    g.mandate_grant = lambda c: None if g.AGENT_DECLARED.search(_rest(c)) else _orig(c)
W = os.path.join(tempfile.gettempdir(), "d11s2_window")
if not glob.glob(os.path.join(W, "rev_*.json")):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch_window.py"), W], check=True)
reviews = []
for f in glob.glob(os.path.join(W, "rev_*.json")):
    pr = re.search(r"rev_(\d+)", f).group(1)
    for r in json.load(open(f)):
        if r["state"] == "APPROVED" and g._is_owner(r["user"]):
            m = g.MANDATE_CITE.search(r.get("body") or "")
            if m:
                reviews.append((pr, r, int(m.group(1) or m.group(2))))
cache, declared_in_force, accepted_agent, accepted_any = {}, set(), 0, 0
for pr, r, cid in reviews:
    if cid not in cache:
        cache[cid] = g._mandate(g.DEFAULT_REPO, cid)
    comment, thread = cache[cid]
    ok, why = g.mandate_state(cid, comment, thread, g._when(r["submitted_at"]), r["submitted_at"],
                              covers=g.MANDATE_COVERS_CODE_OWNED, what="code-owned approval")
    if ok:
        accepted_any += 1
        if comment and g.AGENT_DECLARED.search(_rest(comment)):
            accepted_agent += 1
            declared_in_force.add(cid)
print(f"RESULT owner_account_reviews_citing_mandate={len(reviews)} reviews")
print(f"RESULT distinct_mandates_cited={len(cache)} comments")
print(f"RESULT accepted_reviews_any_mandate={accepted_any} reviews")
print(f"RESULT accepted_reviews_under_agent_mandate={accepted_agent} reviews")
print(f"RESULT agent_declared_mandates_in_force={len(declared_in_force)} comments ({sorted(declared_in_force)})")
# Null control: the same grammar with no agent declaration must stay in force in both arms.
_plain = {"id": 1, "user": {"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE},
          "issue_url": f"https://api.github.com/repos/{g.DEFAULT_REPO}/issues/{g.RECORD_ISSUE}",
          "created_at": "2026-12-16T06:14:04Z", "updated_at": "2026-12-16T06:14:04Z",
          "body": f"MANDATE: agents may approve as {g.OWNER_LOGIN}, scope all, from 2026-12-16T06:14Z until 2027-01-15T06:14Z"}
_ok, _ = g.mandate_state(1, _plain, [], g._when("2026-12-17T00:00:00Z"), "2026-12-17T00:00:00Z",
                         covers=g.MANDATE_COVERS_CODE_OWNED, what="code-owned approval")
print(f"RESULT null_control_plain_mandate_in_force={int(_ok)} (must be 1 in both arms)")
tp, tt = time.process_time() - t0p, time.thread_time() - t0t
print(f"RESULT thread_factor={tp / tt if tt else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
