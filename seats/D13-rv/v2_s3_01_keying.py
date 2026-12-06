"""RV-D13 V2 for D13-s3-01 -- does dora_keys.cfr_keyings drop a unit-prefixed check-run name for its job-id exclusion key?
METRIC: v2_inert_merges = number of window merges whose failing-name set at the merge commit is non-empty only through
  names whose job id (text after the last ' / ', matrix suffix ' (...)' stripped) is an excluded key, yet that
  cfr_keyings still counts as failed; plus a one-cell synthetic probe of the production function.
COMMAND: cd <tree> && PYTHONPATH=tests/hastub D13S3_CACHE=<cache> python3 /root/rv-D13/seat/v2_s3_01_keying.py
EXPECTED: synthetic merge_keyed=1.0 (inert) ; window v2_inert_merges equal to the finder's 3. Tolerance exact.
SHA: run at main c6e70c0b / baseline 92d38ecb. MACHINE: cloud container, 4 vCPU, Linux 6.18.44.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import glob, json, re, sys, time, tempfile
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="rvd13-"))
t0p, t0t = time.process_time(), time.thread_time()
sys.path.insert(0, "dev/audit/rounds/round4/D11")
import dora_keys as DK
excl = set(DK.load_exclusions(root="."))
print("exclusion keys", sorted(excl))
syn = DK.cfr_keyings({"m1": {"governance / record"}}, {"m1": set()}, excl, 1)
syn_bare = DK.cfr_keyings({"m1": {"record"}}, {"m1": set()}, excl, 1)
print(f"RESULT synthetic_prefixed_merge_keyed={syn['merge_keyed']} rate")
print(f"RESULT synthetic_bare_merge_keyed={syn_bare['merge_keyed']} rate")
# window: read the finder library's cached check runs at each merge commit, independently of dora_by_job.py
cache = os.environ["D13S3_CACHE"]
def jobid(n):
    n = re.sub(r" \([^)]*\)$", "", n)
    return n.rsplit(" / ", 1)[-1]
merges = sorted({re.search(r"commits_([0-9a-f]{40})_pulls", p).group(1) for p in glob.glob(cache + "/*_pulls.json")})
inert = 0; failing_any = 0; nmerge = 0; missing = 0
for sha in merges:
    pages = sorted(glob.glob(f"{cache}/*commits_{sha}_check-runs*per_page_100_page_*.json"))
    pages = [p for p in pages if "filter" not in p]
    if not pages: missing += 1; continue
    nmerge += 1
    runs = []
    for p in pages:
        d = json.load(open(p)); runs += d.get("check_runs", []) if isinstance(d, dict) else []
    latest = {}
    for r in runs:
        k = r["name"]
        if k not in latest or (r.get("started_at") or "") > (latest[k].get("started_at") or ""):
            latest[k] = r
    failing = {n for n, r in latest.items() if r.get("conclusion") == "failure"}
    if failing: failing_any += 1
    if failing and all(jobid(n) in excl for n in failing) and any(n not in excl for n in failing):
        inert += 1
print(f"RESULT merges_read={nmerge} count")
print(f"RESULT merges_missing_listing={missing} count")
print(f"RESULT merges_failing_any={failing_any} count")
print(f"RESULT v2_inert_merges={inert} count")
print(f"RESULT thread_factor={round((time.process_time()-t0p)/max(time.thread_time()-t0t,1e-9),3)}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
# window arms through the production cfr_keyings (merge-commit keying only; latest run by started_at per name)
mf = {}
for sha in merges:
    rs = []
    for p in sorted(glob.glob(f"{cache}/*commits_{sha}_check-runs_per_page_100_page_*.json")):
        rs += json.load(open(p)).get("check_runs", [])
    L = {}
    for r in rs:
        if r["name"] not in L or (r.get("started_at") or "") > (L[r["name"]].get("started_at") or ""): L[r["name"]] = r
    mf[sha] = {n for n, r in L.items() if r.get("conclusion") == "failure"}
hf = {s: set() for s in mf}
for tag, ex in (("as_shipped", excl), ("plus_full_name", excl | {"governance / record"}), ("null_plus_never_failing", excl | {"governance / no-such-job"}), ("empty", set())):
    print(f"RESULT v2_merge_keyed_{tag}={DK.cfr_keyings(mf, hf, ex, len(mf))['merge_keyed']} rate")
