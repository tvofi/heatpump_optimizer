"""Own replay. usage: replay2.py <head tree> <cache dir>. FIRST attempt of each run only (a re-run mixes clocks). Fetches the jobs and the closures log.
Per run: end of the tests jobs measured from the run's first job; `closures` replaced by N shards (this run's own per-script seconds from its log,
packed by the head's own plan over the committed prices) and a join job; the rest stays as measured. entities.py is also priced at the head's saving."""
import json, re, subprocess, sys, statistics as st, random
from datetime import datetime
from pathlib import Path
HEAD, C = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); sys.path.insert(0, str(HEAD/"tests"))
import closure as cl
R = "repos/tvofi/heatpump_optimizer"
def api(key, path):
    p = C/key
    if not p.exists():
        r = subprocess.run(["gh","api",path],capture_output=True,text=True); p.write_text(r.stdout if r.returncode==0 else "ERR"+r.stderr[:100])
    return p.read_text()
rows = []
for page in range(1,9):
    t = api(f"pg{page}.json", f"{R}/actions/workflows/ci.yml/runs?event=pull_request&per_page=100&page={page}")
    if not t.startswith("ERR"): rows += json.loads(t)["workflow_runs"]
T = lambda s: datetime.fromisoformat(s.replace("Z","+00:00")).timestamp()/60
table = cl.recorded_table(); picked = []; seen = set(); why = {}
for r in rows:
    if len(picked) == 30: break
    if r["head_sha"] in seen or r["created_at"] > "2026-12-31T15:00": continue
    t = api(f"a1-{r['id']}.json", f"{R}/actions/runs/{r['id']}/attempts/1/jobs?per_page=100")
    if t.startswith("ERR"): continue
    js = {j["name"]: j for j in json.loads(t)["jobs"]}; c = js.get("tests / closures")
    if not c or not c.get("completed_at") or c["conclusion"] not in ("success","failure") or (T(c["completed_at"])-T(c["started_at"])) < 3: continue
    log = api(f"log-{c['id']}.txt", f"{R}/actions/jobs/{c['id']}/logs")
    seen.add(r["head_sha"]); picked.append((r, js, c, log))
print("runs", len(picked), "from", picked[-1][0]["created_at"], "to", picked[0][0]["created_at"])
smp = next((l for *_, l in picked if "recorded" in l or "tests/" in l), "")
print("\n".join([l[29:180] for l in smp.splitlines() if "tests/" in l and re.search(r"\d+(\.\d+)? ?s", l)][:12]))

# ---- the replay ----
START = 3.0                       # minutes from a shard's start to its first recording: measured per run below
def secs(log):
    s, o = {}, {}
    for l in log.splitlines():
        m = re.match(r"(\S+Z)\s+\[[\d:]+\] (record|done)\s+(\S+)", l)
        if m: (s if m[2] == "record" else o).setdefault(m[3], T(m[1]))
    return {k: o[k]-s[k] for k in s if k in o}, (min(s.values()) if s else None), (max(o.values()) if o else None)
def lanes_wall(own, sec):         # the head's own lane planner, committed prices, this run's own minutes
    if not own: return 0.0
    return max(sum(sec.get(x, 0) for x in lane) for lane in cl.lane_plan(own, cl.shard_prices(own, table), cl.LANE_CAP_CI))
SAVE = 1069/1965                  # the builder's statement time of tests/entities.py after/before; swept below
def one(js, c, log, k=None, save=SAVE, split=True):
    sec, a, b = secs(log); t0 = min(T(j["created_at"]) for j in js.values()); done = lambda j: T(j["completed_at"])-t0
    tests = {n: j for n, j in js.items() if n.startswith("tests / ") and j.get("completed_at") and j["conclusion"] != "skipped"}
    rest = max([done(j) for n, j in tests.items() if n not in ("tests / closures","tests / closures-autofix","tests / ci-ratchet")] or [0])
    before = max(rest, done(c))
    if not sec: return before, before, 0, done(c), rest, 0
    setup, tail = a-T(c["started_at"]), T(c["completed_at"])-b
    s2 = dict(sec); 
    if "tests/entities.py" in s2: s2["tests/entities.py"] *= save
    own = sorted(sec); plan = cl.shard_plan(own, table, k) if split else [own]
    walls = [setup+lanes_wall(p, s2)+0.3 for p in plan]
    lag = T(c["started_at"])-t0
    after_c = lag + max(walls) + ((0.3 + 1.5 + tail) if split else tail)   # queue and checkout of the join job
    mins = sum(walls) + (1.8 + tail if split else tail) - (T(c["completed_at"])-T(c["started_at"]))
    return before, max(rest, after_c), len(plan), done(c), rest, mins
def table_of(**kw): return [one(js, c, log, **kw) for _, js, c, log in picked]
def line(name, rows):
    b, a = st.median(r[0] for r in rows), st.median(r[1] for r in rows)
    random.seed(1); d = []
    for _ in range(4000):
        s = [random.choice(rows) for _ in rows]; x, y = st.median(r[0] for r in s), st.median(r[1] for r in s); d.append(100*(x-y)/x)
    d.sort(); print(f"{name:44} {b:6.1f} -> {a:6.1f}  {100*(b-a)/b:5.1f} %  [{d[100]:.1f}, {d[-100]:.1f}]  runner minutes, median {st.median(r[5] for r in rows):+.1f}")
print("\nrun          head        before  after shards closures  rest")
R0 = table_of()
for (r, js, c, log), x in zip(picked, R0): print(r["id"], r["head_sha"][:10], f"{x[0]:6.1f} {x[1]:6.1f}  {x[2]}  {x[3]:6.1f} {x[4]:6.1f} {'recorded' if secs(log)[0] else 'nothing recorded'}")
print("\nend of the tests jobs, minutes:            before -> after    saving  [95 % of resamples]")
line("as built (plan's own count)", R0); line("the once-measured tree alone, one job", table_of(split=False)); line("the split alone, entities.py as today", table_of(save=1.0))
line("two shards forced off (one shard + join)", table_of(k=1)); line("entities.py saves half as much", table_of(save=(1+SAVE)/2))
rec = [(p, x) for p, x in zip(picked, R0) if secs(p[3])[0]]
globals()["picked"] = [p for p, _ in rec]; line(f"only the {len(rec)} runs that recorded", [x for _, x in rec])
usual = [x for x in R0 if x[2]]; print("runs whose end `closures` decided:", sum(x[3] > x[4] for x in R0), "of", len(R0), "| shards drawn:", {k: sum(x[2]==k for x in R0) for k in (0,1,2,3,4)})
