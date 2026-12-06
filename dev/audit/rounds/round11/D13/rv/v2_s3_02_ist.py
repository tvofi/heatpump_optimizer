"""RV-D13 V2 for D13-s3-02 -- instrument-self-tests red at merge commit vs. its PR head, counted from raw check runs.
METRIC: v2_fail_merge_pass_head = window merges whose LATEST-COMPLETED (by completed_at, not started_at) check run whose
  name ends in 'instrument-self-tests' concluded failure at the merge commit while the latest such run at the PR head
  (pulls[0].head.sha from /commits/<merge>/pulls) concluded success; v2_only_red = merges where it is the only failing name.
COMMAND: cd <tree> && D13S3_CACHE=<cache> python3 /root/rv-D13/seat/v2_s3_02_ist.py
EXPECTED: finder 186 / 162; tolerance exact. SHA main c6e70c0b. MACHINE: cloud container 4 vCPU Linux 6.18.44.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import glob, json, re, time
t0p, t0t = time.process_time(), time.thread_time()
C = os.environ["D13S3_CACHE"]
def runs(sha):
    out = []
    for p in sorted(glob.glob(f"{C}/*commits_{sha}_check-runs_per_page_100_page_*.json")):
        d = json.load(open(p)); out += d.get("check_runs", [])
    return out
def latest(rs):
    L = {}
    for r in rs:
        k = r["name"]
        if k not in L or (r.get("completed_at") or "") > (L[k].get("completed_at") or ""): L[k] = r
    return L
fmph = fm = fh = only = nohead = n = 0
for p in glob.glob(f"{C}/*_pulls.json"):
    sha = re.search(r"commits_([0-9a-f]{40})_pulls", p).group(1)
    pl = json.load(open(p))
    if not pl: continue
    pr = [x for x in pl if x.get("merge_commit_sha") == sha] or pl
    head = pr[0]["head"]["sha"]
    n += 1
    M = latest(runs(sha)); H = latest(runs(head))
    if not H: nohead += 1
    im = [r for k, r in M.items() if k.endswith("instrument-self-tests")]
    ih = [r for k, r in H.items() if k.endswith("instrument-self-tests")]
    mf = any(r.get("conclusion") == "failure" for r in im)
    hs = any(r.get("conclusion") == "success" for r in ih)
    hf = any(r.get("conclusion") == "failure" for r in ih)
    fm += mf; fh += hf; fmph += mf and hs
    failing = {k for k, r in M.items() if r.get("conclusion") == "failure"}
    if mf and all(k.endswith("instrument-self-tests") for k in failing): only += 1
R = lambda k, v, u="count": print(f"RESULT {k}={v} {u}")
R("merges", n); R("merges_without_head_listing", nohead)
R("v2_fail_merge", fm); R("v2_fail_head", fh); R("v2_fail_merge_pass_head", fmph); R("v2_only_red_merges", only)
R("thread_factor", round((time.process_time()-t0p)/max(time.thread_time()-t0t,1e-9),3), "")
R("load1", f"{os.getloadavg()[0]:.2f}", "")
# NULL: the same fail-at-merge/pass-at-head count for every other check-run name present at both surfaces
import collections
per = collections.Counter(); both = collections.Counter()
for p in glob.glob(f"{C}/*_pulls.json"):
    sha = re.search(r"commits_([0-9a-f]{40})_pulls", p).group(1)
    pl = json.load(open(p)); pr = [x for x in pl if x.get("merge_commit_sha") == sha] or pl
    M = latest(runs(sha)); H = latest(runs(pr[0]["head"]["sha"]))
    for k in set(M) & set(H):
        both[k] += 1
        if M[k].get("conclusion") == "failure" and H[k].get("conclusion") == "success": per[k] += 1
top = [(k, v, both[k]) for k, v in per.most_common(6)]
print("null per-name fail_merge_pass_head (name, count, merges with both):", top)
R("null_max_other_name_fail_merge_pass_head", max((v for k, v in per.items() if not k.endswith("instrument-self-tests")), default=0))
