"""RV-D13 V2 for D13-s3-03 -- what the check-runs the default listing hides at a final PR head are, and a vanishing null.
METRIC: v2_head_hidden_seconds_share = 1 - (concluded seconds, default listing at final head) / (concluded seconds, filter=all
  at final head), merge commit and earlier commits excluded; v2_hidden_by_suite = hidden runs grouped by check_suite id:
  how many hidden runs share a (suite, name) with a listed run (true re-run attempts) vs. sit in a suite the default
  listing does not show at all. Null: single-commit PRs, head only, filter=all vs filter=all (must be 0.0).
COMMAND: cd <tree> && D13S3_CACHE=<cache> python3 /root/rv-D13/seat/v2_s3_03_attempts.py
EXPECTED: finder's hidden seconds 5,331,965 s / 37,189 attempts; tolerance exact on counts. SHA main c6e70c0b.
MACHINE: cloud container 4 vCPU Linux 6.18.44.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import glob, json, re, time, datetime, collections
t0p, t0t = time.process_time(), time.thread_time()
C = os.environ["D13S3_CACHE"]
def ts(x): return datetime.datetime.fromisoformat(x.replace("Z", "+00:00"))
def dur(r):
    if r.get("status") != "completed" or not r.get("started_at") or not r.get("completed_at"): return 0.0
    return max(0.0, (ts(r["completed_at"]) - ts(r["started_at"])).total_seconds())
def runs(sha, all_=False):
    pat = f"{C}/*commits_{sha}_check-runs_per_page_100_{'filter_all_' if all_ else ''}page_*.json"
    out = []
    for p in sorted(glob.glob(pat)):
        if not all_ and "filter_all" in p: continue
        out += json.load(open(p)).get("check_runs", [])
    return {r["id"]: r for r in out}
dS = aS = 0.0; hidden = 0; same_suite_name = 0; other_suite = 0; zero = 0
names = collections.Counter(); events = collections.Counter(); per_head = []
for p in glob.glob(f"{C}/*_pulls.json"):
    sha = re.search(r"commits_([0-9a-f]{40})_pulls", p).group(1)
    pl = json.load(open(p)); pr = [x for x in pl if x.get("merge_commit_sha") == sha] or pl
    head = pr[0]["head"]["sha"]
    D = runs(head); A = runs(head, True)
    dS += sum(dur(r) for r in D.values()); aS += sum(dur(r) for r in A.values())
    suites = {(r["check_suite"]["id"], r["name"]) for r in D.values()}
    dsu = {r["check_suite"]["id"] for r in D.values()}
    h = [r for i, r in A.items() if i not in D]
    per_head.append(len(h)); hidden += len(h)
    for r in h:
        if (r["check_suite"]["id"], r["name"]) in suites: same_suite_name += 1
        elif r["check_suite"]["id"] in dsu: pass
        else: other_suite += 1
        if dur(r) == 0: zero += 1
        names[re.sub(r" \(.*\)$", "", r["name"])] += 1
R = lambda k, v, u="count": print(f"RESULT {k}={v} {u}")
R("heads", len(per_head)); R("v2_hidden_runs", hidden); R("v2_hidden_seconds", round(aS - dS), "s")
R("v2_head_hidden_seconds_share", round(1 - dS / aS, 3) if aS else 0.0, "ratio")
R("v2_hidden_same_suite_same_name", same_suite_name); R("v2_hidden_in_suite_not_listed", other_suite); R("v2_hidden_zero_duration", zero)
ph = sorted(per_head); R("v2_hidden_per_head_median", ph[len(ph)//2]); R("v2_hidden_per_head_max", ph[-1])
print("top hidden names:", names.most_common(8))
R("thread_factor", round((time.process_time()-t0p)/max(time.thread_time()-t0t,1e-9),3), "")
R("load1", f"{os.getloadavg()[0]:.2f}", "")
# how many merges the finder's null control (single-commit PR, no hidden attempt at the head) rests on
nn = 0
for p in glob.glob(f"{C}/*_pulls.json"):
    sha = re.search(r"commits_([0-9a-f]{40})_pulls", p).group(1)
    pl = json.load(open(p)); pr = [x for x in pl if x.get("merge_commit_sha") == sha] or pl
    num = pr[0]["number"]; head = pr[0]["head"]["sha"]
    cs = []
    for q in sorted(glob.glob(f"{C}/repos_tvofi_heatpump_optimizer_pulls_{num}_commits_per_page_100_page_*.json")):
        cs += json.load(open(q))
    D = runs(head); A = runs(head, True)
    if len(cs) == 1 and not (set(A) - set(D)): nn += 1
R("null_control_merges", nn)
