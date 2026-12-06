"""RV-D13 V2 for D13-s1-01 -- bus verdicts with no PR comment/review, and relay duplicates, keyed independently.
METRIC: v2_bus_only = distinct (PR, word, head40) parsed from bus commit subjects `verdict: #<pr> Fix review: <word> <head>`
  on origin's review/verdict refs (and archive tags), not reachable from the baseline, for window PRs, that NO comment or
  review body anywhere (any line, not only the first) of that PR names with the same word and head; split by whether the
  bus commit's author time precedes the PR's merged_at (a verdict written after the merge cannot be a pre-merge round).
  v2_nonce_dups = comments+reviews whose `bus-nonce:` value repeats an earlier one on the same PR (any first line).
COMMAND: cd <tree> && python3 /root/rv-D13/seat/v2_s1_01_bus.py <window cache json> [--base SHA]
EXPECTED: finder's 42 bus-only / 9 duplicates if the populations are as claimed; tolerance exact.
SHA: main c6e70c0b (bus read live from origin). MACHINE: cloud container, 4 vCPU, Linux 6.18.44.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, re, subprocess, sys, time, datetime
t0p, t0t = time.process_time(), time.thread_time()
w = json.load(open(sys.argv[1]))
base = w["base"]
F = w["fetched"]
prs = set(F)
ls = subprocess.run(["git", "ls-remote", "origin", "refs/heads/review/*", "refs/heads/verdict/*",
                     "refs/tags/archive/review/*", "refs/tags/archive/verdict/*"], capture_output=True, text=True, check=True).stdout
tips = []
for line in ls.splitlines():
    sha, ref = line.split("\t")
    m = re.search(r"/(?:review|verdict)/(\d+)$", ref)
    if m and m.group(1) in prs:
        tips.append(sha)
miss = [t for t in tips if subprocess.run(["git", "cat-file", "-e", t + "^{commit}"], capture_output=True).returncode]
for i in range(0, len(miss), 100):
    subprocess.run(["git", "fetch", "-q", "--no-tags", "--no-write-fetch-head", "origin", *miss[i:i+100]], capture_output=True)
miss2 = [t for t in tips if subprocess.run(["git", "cat-file", "-e", t + "^{commit}"], capture_output=True).returncode]
out = subprocess.run(["git", "log", "--format=%x1e%H%x1f%aI%x1f%s", *tips, "--not", base], capture_output=True, text=True).stdout if tips else ""
bus = {}
for rec in out.split("\x1e"):
    p = rec.strip().split("\x1f")
    if len(p) != 3: continue
    m = re.match(r"^verdict: #(\d+) Fix review: (merge|blocked) ([0-9a-f]{40})", p[2])
    if not m or m.group(1) not in prs: continue
    k = (m.group(1), m.group(2), m.group(3))
    at = datetime.datetime.fromisoformat(p[1])
    if k not in bus or bus[k] > at: bus[k] = at
LINE = re.compile(r"Fix review:\s+(merge|blocked)\s+([0-9a-f]{40})", re.I)
named = {}
for pr, f in F.items():
    s = set()
    for c in f["comments"] + f["reviews"]:
        for m in LINE.finditer(c.get("body") or ""):
            s.add((m.group(1).lower(), m.group(2).lower()))
    named[pr] = s
only = [k for k in bus if (k[1], k[2]) not in named[k[0]]]
def merged(pr):
    v = F[pr].get("merged_at")
    return datetime.datetime.fromisoformat(v.replace("Z", "+00:00")) if v else None
pre = [k for k in only if merged(k[0]) and bus[k] < merged(k[0])]
post = [k for k in only if k not in pre]
dups = 0; dprs = set()
for pr, f in F.items():
    seen = set()
    for c in sorted(f["comments"] + f["reviews"], key=lambda c: c.get("created_at") or c.get("submitted_at") or ""):
        b = c.get("body") or ""
        if not LINE.search(b): continue
        m = re.search(r"^bus-nonce:\s*([0-9a-f]+)", b, re.M)
        if not m: continue
        if m.group(1) in seen: dups += 1; dprs.add(pr)
        seen.add(m.group(1))
R = lambda k, v, u="count": print(f"RESULT {k}={v} {u}")
R("window_prs", len(F)); R("bus_tips", len(tips)); R("bus_tips_unfetchable", len(miss2))
R("v2_bus_verdicts", len(bus)); R("v2_bus_only", len(only)); R("v2_bus_only_blocked", sum(1 for k in only if k[1] == "blocked"))
R("v2_bus_only_prs", len({k[0] for k in only}))
R("v2_bus_only_written_before_merge", len(pre)); R("v2_bus_only_written_after_merge", len(post))
for k in sorted(pre, key=lambda k: int(k[0])): print(f"  before-merge #{k[0]} {k[1]} {k[2][:9]} bus={bus[k].isoformat()} merged={F[k[0]].get('merged_at')}")
for k in sorted(post, key=lambda k: int(k[0])): print(f"  after-merge #{k[0]} {k[1]} {k[2][:9]} bus={bus[k].isoformat()} merged={F[k[0]].get('merged_at')}")
R("v2_nonce_dups", dups); R("v2_nonce_dup_prs", len(dprs))
R("thread_factor", round((time.process_time()-t0p)/max(time.thread_time()-t0t,1e-9),3), "")
R("load1", f"{os.getloadavg()[0]:.2f}", "")
