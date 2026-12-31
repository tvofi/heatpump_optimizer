"""Offline replay of 2 x 30 PR runs (cache/ filled by fetch.py). builder = prev/harness/shardreplay.py+r3.py over the
DAG of harness/dag.py (metric: gate minus run creation); reviewer = rev/harness/replay2.py (metric: end of tests jobs minus first job)."""
import argparse, heapq, json, random, re, sys, statistics as st
from datetime import datetime
from pathlib import Path
H = Path(__file__).resolve().parent; C = H/"cache"; sys.path.insert(0, str(H/"head/tests")); sys.dont_write_bytecode = True
import closure as cl
ap = argparse.ArgumentParser(description=__doc__)
for n, v in (("features", "0.257"), ("plan", "0.304,0.245,0.245,0.245")): ap.add_argument(f"--shares-{n}", default=v, help="one share (x4) or a comma list, one per lane")
A = ap.parse_args()
def shares(s): v = [float(x) for x in s.split(",")]; return v*4 if len(v) == 1 else v
CUT = {"tests/features.py": shares(A.shares_features), "tests/features_plan.py": shares(A.shares_plan)}
E = "tests/entities.py"; ESC = {"builder": .58, "reviewer": 1069/1965}
START, CLOSE, COVL = 2.5, {"builder": 2.5, "reviewer": 1.8}, 4
ids = json.loads((C/"ids.json").read_text()); SEC = json.loads((H.parent/"prev/harness/scripts.json").read_text())
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()/60
load = lambda n: json.loads((C/n).read_text())
def jobs(i): return {j["name"]: j for j in load(f"jobs-{i}.json")["jobs"]}
def expand(d, cut): return {k: v for s, x in d.items() for k, v in ([(f"{s}#{n}", x*f) for n, f in enumerate(CUT[s])] if cut and s in CUT else [(s, x)])}
def rule(wall):                      # smallest N<=4 after which one more shard saves <=180 s
    n = 1
    while n < 4 and wall(n) - wall(n+1) > 3: n += 1
    return n

# ---- harness/dag.py, unchanged logic ----
NEED = {'coverage':['closure-scope'],'coverage-ratchet':['coverage'],'graders-head-copy':['coverage'],'closures':['closure-scope'],
 'mutation-pins':['mutation'],'mutation-autofix':['mutation','mutation-pins'],'closures-autofix':['closures'],'claims-autofix':['fast'],
 'ci-ratchet':['fast','coverage','closures'],'lane-proofs':['closure-scope','fast','arch-instrument','coverage','browser'],
 **{k: ['closure-scope'] for k in ('fast','arch-instrument','browser','typing','replay')}}
key = lambda n: n.split(' / ', 1)[-1].split(' (')[0]
def dag(js, scale):
    W = {n: (ts(j["started_at"]), max(ts(j["completed_at"]), ts(j["started_at"]))) for n, j in js.items()
         if j["conclusion"] not in ("skipped", None) and key(n) not in ('pr-contract','gate','sweep-self','cancel-superseded')}
    by, memo = {}, {}
    for n in W: by.setdefault(key(n), []).append(n)
    def end(n):
        if n not in memo:
            s, e = W[n]; ds = [x for d in NEED.get(key(n), []) for x in by.get(d, [])]
            old = max([W[x][1] for x in ds], default=None); t = s
            if old is not None and s >= old-1.5: t = s-old+max(end(x) for x in ds)
            memo[n] = t+(e-s)*(1-scale.get(key(n), 0))
        return memo[n]
    return {n: end(n) for n in W}

def efix(d, k):                      # minutes the entities.py fix takes off an unsharded coverage job (4 lanes)
    fixed = {s: x*(ESC[k] if s == E else 1) for s, x in d.items()}
    return bmk(d, 1, COVL)[0]-bmk(fixed, 1, COVL)[0]

# ---- builder model ----
def bmk(d, n, l):                    # LPT over n*l lanes: (longest, per-shard walls)
    h = [(0, k) for k in range(n) for _ in range(l)]; wall = [0]*n
    for v in sorted(d.values(), reverse=True):
        t, k = heapq.heappop(h); wall[k] = max(wall[k], t+v); heapq.heappush(h, (t+v, k))
    return max(wall), wall
def builder(i, cc_cut, cov, cov_cut, argmin, fix=False):
    js = jobs(i); sc, run = {}, 0
    j = js.get("tests / coverage"); d = SEC[i].get("coverage")
    if fix and d and j and j["conclusion"] not in ("skipped", None):
        x = efix({s: v/60 for s, v in d.items()}, "builder"); old = ts(j["completed_at"])-ts(j["started_at"]); sc["coverage"] = min(x, old)/old; run -= x
    for k, l, on, cut in (("closures", 3, True, cc_cut), ("coverage", COVL, cov, cov_cut)):
        d = SEC[i].get(k); j = js.get("tests / "+k)
        if not on or not d or not j or j["conclusion"] in ("skipped", None): continue
        d = expand({s: v/60*(ESC["builder"] if s == E else 1) for s, v in d.items()}, cut)
        old = ts(j["completed_at"])-ts(j["started_at"])
        def new(n): return START+bmk(d, n, l)[0]+(CLOSE["builder"] if n > 1 or cc_cut or k == "coverage" else 0)
        n = min(range(1, 4), key=new) if argmin else rule(lambda n: bmk(d, n, l)[0])
        sc[k] = 1-min(new(n), old)/old
        run += sum(START+w for w in bmk(d, n, l)[1])+(CLOSE["builder"] if n > 1 or cc_cut or k == "coverage" else 0)-old
    base = max(dag(js, {}).values()); gate = ts(js["gate"]["completed_at"])
    return max(dag(js, sc).values())+gate-base-ts(load(f"run-{i}.json")["created_at"]), run

# ---- reviewer model ----
table = cl.recorded_table(H/"head/tests/closures.json")
def closure_secs(log):
    s, o = {}, {}
    for l in log.splitlines():
        m = re.match(r"(\S+Z)\s+\[[\d:]+\] (record|done)\s+(\S+)", l)
        if m: (s if m[2] == "record" else o).setdefault(m[3], ts(m[1]))
    return {k: o[k]-s[k] for k in s if k in o}, min(s.values(), default=None), max(o.values(), default=None)
def cov_secs(i):
    p = C/f"log-{i}-coverage.txt"
    return {m[1]: int(m[2])/60 for m in re.finditer(r"ran (tests/\S+) exit=\S+ wall=(\d+)s", p.read_text(errors="replace"))} if p.exists() else {}
def walls(plan, sec, price, lanes):
    return [max(sum(sec[x] for x in lane) for lane in cl.lane_plan(p, price, lanes)) for p in plan]
def reviewer(i, cc_cut, cov, cov_cut, argmin, fix=False):
    js = jobs(i); t0 = min(ts(j["created_at"]) for j in js.values()); c = js["tests / closures"]; run = 0; scale = {}
    sec, a, b = closure_secs((C/f"log-{i}-closures.txt").read_text(errors="replace"))
    cs = cov_secs(i); v = js.get("tests / coverage")
    if cov and cs and v and v["conclusion"] not in ("skipped", None):
        d = expand({s: x*(ESC["reviewer"] if s == E else 1) for s, x in cs.items()}, cov_cut)
        price = {k: {"seconds": max(x*60, .001)} for k, x in d.items()}
        def w(n): return walls(cl.lane_plan(list(d), price, n), d, price, COVL)
        n = rule(lambda n: max(w(n))); old = ts(v["completed_at"])-ts(v["started_at"])
        scale["coverage"] = 1-(START+max(w(n))+CLOSE["reviewer"])/old
        run += sum(START+x for x in w(n))+CLOSE["reviewer"]-old
    if fix and cs and v and v["conclusion"] not in ("skipped", None):
        x = efix(cs, "reviewer"); old = ts(v["completed_at"])-ts(v["started_at"]); scale["coverage"] = min(x, old)/old; run -= x
    ends = dag(js, scale)
    rest = max([ends[n]-t0 for n in ends if n.startswith("tests / ") and n not in ("tests / closures", "tests / closures-autofix", "tests / ci-ratchet")] or [0])
    done = ts(c["completed_at"])-t0
    if not sec: return max(rest, done), run
    setup, tail = a-ts(c["started_at"]), ts(c["completed_at"])-b
    own = sorted(sec); base = cl.shard_prices(own, table)
    price = {k: {"seconds": x} for k, x in expand({s: base[s]["seconds"] for s in own}, cc_cut).items()}
    s2 = expand({s: x*(ESC["reviewer"] if s == E else 1) for s, x in sec.items()}, cc_cut); items = list(price)
    n = rule(lambda n: max(walls(cl.lane_plan(items, price, n), {k: p["seconds"] for k, p in price.items()}, price, cl.LANE_CAP_CI)))
    if argmin: n = len(cl.shard_plan(own, table))
    w = [setup+x+0.3 for x in walls(cl.lane_plan(items, price, n), s2, price, cl.LANE_CAP_CI)]
    after = ts(c["started_at"])-t0+max(w)+0.3+1.5+tail
    run += sum(w)+CLOSE["reviewer"]+tail-(ts(c["completed_at"])-ts(c["started_at"]))
    return max(rest, after), run

# arm: (closures cut, coverage sharded, coverage cut, as-published shard count, entities fix credited in unsharded coverage)
ARMS = {"A": (False, False, False, True), "A+fix": (False, False, False, True, True), "C": (True, True, True, False),
        "D": (False, True, False, False), "E": (False, True, True, False)}
out = []
def say(t): print(t); out.append(t)
def boot(x, base):
    rnd, n, mins, pct = random.Random(1), len(x), [], []
    for _ in range(10000):
        ix = rnd.choices(range(n), k=n); b = st.median(base[i] for i in ix); d = b-st.median(x[i] for i in ix); mins.append(d); pct.append(100*d/b)
    return sorted(mins), sorted(pct)
say(f"shares features {CUT['tests/features.py']} plan {CUT['tests/features_plan.py']}; saving and runner minutes are against A+fix")
for name, f in (("builder", builder), ("reviewer", reviewer)):
    R = {a: [f(i, *p) for i in ids[name]] for a, p in ARMS.items()}
    logs = [n for n, i in enumerate(ids[name]) if (SEC[i].get("coverage") if name == "builder" else cov_secs(i))]
    say(f"\n{name}: published arm A median {st.median(v for v, _ in R['A']):.1f}")
    for label, sel in (("all 30", range(30)), (f"{len(logs)} with coverage logs", logs)):
        say(f"{label:22} median    q1    q3  saving min [95 %]        saving % [95 %]     slower runner")
        base = [R["A+fix"][i][0] for i in sel]
        for a in ("A+fix", "C", "D", "E"):
            x = [R[a][i][0] for i in sel]; q = st.quantiles(x, n=4); m, p = boot(x, base); d = st.median(base)-st.median(x)
            run = st.median(R[a][i][1]-R["A+fix"][i][1] for i in sel)
            say(f"  {a:20} {st.median(x):6.1f} {q[0]:5.1f} {q[2]:5.1f}  {d:5.1f} [{m[250]:5.1f},{m[9749]:5.1f}]  {100*d/st.median(base):5.1f} [{p[250]:5.1f},{p[9749]:5.1f}]  {sum(v > w+.05 for v, w in zip(x, base)):4}  {run:+5.1f}")
(H/"replay3.txt").write_text("\n".join(out)+"\n")
