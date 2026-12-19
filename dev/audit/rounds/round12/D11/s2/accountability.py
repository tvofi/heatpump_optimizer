#!/usr/bin/env python3
"""NIST AI 100-1 GOVERN 2.1/3.2/4.1 accountability and oversight, read from GitHub's own records, over
the 116 first-parent merges of the D11 window (2026-12-12T14:15:42Z, 2026-12-19T14:15:42Z] at 20d2f3a9e5.

Metrics (one line each, count key = pull request number from the merge subject, cross-checked against
the API's merge_commit_sha):
  zero_approval_merges     merged PRs with no review in state APPROVED at all
  zero_approval_red_gate   of those, PRs whose merged head has no successful `gate` check run
                           (`gate` = the one required status check of ruleset main-protect-checks)
  nonauthor_approval_at_head  PRs with an APPROVED review whose user.login != PR user.login and
                           whose commit_id == the merged head sha
  provably_distinct_principal PRs with an APPROVED review at head by a login that no in-tree seat
                           instrument can post as. The seat-postable logins are DERIVED from the tree:
                           hpo-approver[bot] iff tools/pr/app_approve.sh posts event APPROVE;
                           tvofi iff tools/audit/seat/merge_pr.sh posts an owner-mode approval body
                           (owner_body) -- both checked by grep at run time.
Instrumented symbols: tools/pr/app_approve.sh (APPROVE post), tools/audit/seat/merge_pr.sh:owner_body;
the GitHub records are the measured objects.
Command (from the worktree root): python3 dev/audit/rounds/round12/D11/s2/accountability.py [WINDOW_DIR]
  WINDOW_DIR defaults to $TMPDIR/d11s2_window (fetch_window.py fills it, run here if empty).
Expected at baseline (2026-12-19, linux sandbox): merges=116 zero_approval_merges=8
zero_approval_red_gate=6 nonauthor_approval_at_head=103 provably_distinct_principal=0. Exact (counts).
"""
import glob, json, os, re, resource, subprocess, sys, tempfile, time
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
t0p, t0t = time.process_time(), time.thread_time()
W = sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), "d11s2_window")
if not glob.glob(os.path.join(W, "pr_*.json")):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch_window.py"), W], check=True)
seat_postable = set()
if re.search(r'"event": "APPROVE"', open("tools/pr/app_approve.sh").read()):
    seat_postable.add("hpo-approver[bot]")
mp = open("tools/audit/seat/merge_pr.sh").read()
if re.search(r'^\s*owner_body "\$S"', mp, re.M):
    seat_postable.add("tvofi")
R = "repos/tvofi/heatpump_optimizer"
N = zero = zero_red = nonauth = distinct = shamatch = 0
zero_list = []
for f in sorted(glob.glob(os.path.join(W, "pr_*.json"))):
    n = re.search(r"pr_(\d+)", f).group(1)
    p = json.load(open(f)); rv = json.load(open(os.path.join(W, f"rev_{n}.json")))
    ms = open(os.path.join(W, f"merge_{n}.txt")).read().strip()
    N += 1; shamatch += p.get("merge_commit_sha") == ms
    head, author = p["head"]["sha"], p["user"]["login"]
    appr = [r for r in rv if r["state"] == "APPROVED"]
    at_head = [r for r in appr if r["commit_id"] == head and r["user"]["login"] != author]
    nonauth += bool(at_head)
    distinct += any(r["user"]["login"] not in seat_postable for r in at_head)
    if not appr:
        zero += 1; zero_list.append(n)
        cf = os.path.join(W, f"gate_{n}.json")
        if not os.path.exists(cf):
            out = subprocess.run(["gh", "api", f"{R}/commits/{head}/check-runs?check_name=gate&per_page=50"],
                                 capture_output=True, text=True, check=True).stdout
            open(cf, "w").write(out)
        if not any(c.get("conclusion") == "success" for c in json.load(open(cf))["check_runs"]):
            zero_red += 1
print(f"RESULT merges={N} prs (merge_commit_sha matches git: {shamatch})")
print(f"RESULT seat_postable_logins={len(seat_postable)} ({sorted(seat_postable)})")
print(f"RESULT zero_approval_merges={zero} prs {zero_list}")
print(f"RESULT zero_approval_red_gate={zero_red} prs")
print(f"RESULT nonauthor_approval_at_head={nonauth} prs")
print(f"RESULT provably_distinct_principal={distinct} prs")
tp, tt = time.process_time() - t0p, time.thread_time() - t0t
print(f"RESULT thread_factor={tp / tt if tt else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
