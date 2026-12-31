"""Where a head's CI time goes: scope, critical path split, lane times. Offline but for `git`.

    python3 analyse.py --repo REPO [--out rows.json]

A run counts when attempt 1 ran to a `gate` that concluded success or failure and that no sibling run cut short.
For the job chain that ended last (walked back from `gate` through the need that ended last):
  queue   job start minus the end of its last need (waiting for a runner and for GitHub to schedule)
  setup   steps that prepare the machine (SETUP)          work    every other step
Scope comes from the tree, not the log: tests/closure.py's select() at the current main over the run's own diff;
light by prelude.light(); a push is full unless its diff is light.
"""
import argparse, collections, importlib.util, json, math, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--data", default=os.path.dirname(os.path.abspath(__file__)))
ap.add_argument("--out", default="rows.json")
A = ap.parse_args()
R = A.repo
SETUP = re.compile(r"^(Set up job|Set up |Run actions/|Pre |Post |Complete job|Install|Restore|Cache|Save|Key |Probe|Resolve|Upload|Download|Fetch|Stage|Carry|Report the lane|Say )")


def git(*a):
    return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True)


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp() if s else None


def q(v, p):
    v = sorted(v)
    return v[max(0, math.ceil(p * len(v)) - 1)] if v else float("nan")


sys.path[:0] = [R + "/tests", R + "/tools/ci"]
os.chdir(R)
import closure, prelude  # noqa: E402

_wf = {}


def graph(day):
    """{job display key: [need keys]} of ci.yml and the workflows it calls, as main had them at `day`."""
    if day in _wf:
        return _wf[day]
    sha = git("rev-list", "-1", f"--before={day}T23:59:59Z", "origin/main").stdout.strip()
    ci = yaml.safe_load(git("show", f"{sha}:.github/workflows/ci.yml").stdout)
    needs, members = {}, collections.defaultdict(list)
    for u, j in ci["jobs"].items():
        n = j.get("needs") or []
        n = [n] if isinstance(n, str) else n
        if "uses" not in j:
            needs[u] = n
            members[u] = [u]
            continue
        sub = yaml.safe_load(git("show", f"{sha}:{j['uses'][2:]}").stdout)
        for k, b in sub["jobs"].items():
            m = b.get("needs") or []
            m = [m] if isinstance(m, str) else m
            needs[f"{u} / {k}"] = [f"{u} / {x}" for x in m] + n
            members[u].append(f"{u} / {k}")
    flat = {k: sorted({m for x in v for m in members.get(x, [x])}) for k, v in needs.items()}
    _wf[day] = flat
    return flat


def through(G, k, by, seen=None):
    """The needs of `k` that ran; a need that was skipped still waited for its own needs, so walk through it."""
    seen = set() if seen is None else seen
    out = []
    for n in G.get(k, []):
        if n in seen:
            continue
        seen.add(n)
        out += [n] + ([] if n in by else through(G, n, by, seen))
    return out


def key(name):
    return re.sub(r" \([^)]*\)$", "", name.split(" (${{")[0])


def scope(run):
    head = run["head_sha"]
    if run["event"] == "push":
        base = git("rev-parse", "-q", "--verify", head + "^1").stdout.strip()
    else:
        tip = git("rev-list", "-1", "--first-parent", f"--before={run['created_at']}", "origin/main").stdout.strip()
        base = git("merge-base", tip, head).stdout.strip()
    if not base:
        return "unknown", 0, []
    files = [f for f in git("diff", "--name-only", base, head).stdout.split("\n") if f]
    if not files:
        return "unknown", 0, []
    if prelude.light(files):
        light = True
    else:
        light = False
        if run["event"] == "push":
            return "full", len(files), files
    b = json.loads(git("show", f"{base}:tests/closures.json").stdout or "{}").get("closures")
    p = closure.select(files, b)
    return ("full" if p["mode"] == "full" else "light" if light else "scoped"), len(files), (p["run"] if p["mode"] != "full" else ["*"]) + [p["reason"][:90]]


runs = {r["id"]: r for r in json.load(open(A.data + "/ci.yml.json"))}
rows = []


def one(f):
    rid = int(f.split("-")[0])
    r = runs[rid]
    js = [j for j in json.load(open(f"{A.data}/jobs/{f}")) if j["conclusion"] != "skipped" and j["started_at"] and j["completed_at"]]
    js = [j for j in js if ts(j["completed_at"]) > ts(j["started_at"]) or j["name"] == "gate"]
    g = [j for j in js if j["name"] == "gate"]
    if not g or g[0]["conclusion"] not in ("success", "failure") or not any(j["name"].startswith("tests / closures") for j in js):
        return None
    t0, G = ts(r["created_at"]), graph(r["created_at"][:10])
    by = collections.defaultdict(list)
    for j in js:
        by[key(j["name"])].append(j)
    chain, cur = [], g[0]
    while cur:
        prev = [j for k in through(G, key(cur["name"]), by) for j in by.get(k, []) if ts(j["completed_at"]) <= ts(cur["started_at"]) + 5]
        last = max(prev, key=lambda j: ts(j["completed_at"]), default=None)
        ready = ts(last["completed_at"]) if last else t0
        su = sum(max(0, (ts(e) or 0) - (ts(b) or 0)) for n, b, e, _ in cur["steps"] if SETUP.match(n) and b and e)
        d = ts(cur["completed_at"]) - ts(cur["started_at"])
        chain.append((key(cur["name"]), cur["name"], ts(cur["started_at"]) - ready, min(su, d), max(0, d - su)))
        cur = last
    sc, nf, sel = scope(r)
    jobs = {j["name"]: (round(ts(j["started_at"]) - t0), round(ts(j["completed_at"]) - ts(j["started_at"])), j["conclusion"],
                        round(sum(max(0, (ts(e) or 0) - (ts(b) or 0)) for n, b, e, _ in j["steps"] if SETUP.match(n) and b and e)),
                        max(((round(ts(e) - ts(b)), n) for n, b, e, _ in j["steps"] if b and e), default=(0, ""))) for j in js}
    return dict(id=rid, event=r["event"], day=r["created_at"][:10], head=r["head_sha"], branch=r["head_branch"], concl=g[0]["conclusion"], attempts=r["run_attempt"],
                total=ts(g[0]["completed_at"]) - t0, scope=sc, files=nf, sel=sel, chain=chain[::-1], jobs=jobs, bot=r["actor"].endswith("[bot]"), msg=r["msg"])


fs = [f for f in os.listdir(A.data + "/jobs") if int(f.split("-")[0]) in runs]
for d in {runs[int(f.split("-")[0])]["created_at"][:10] for f in fs}:
    graph(d)
with ThreadPoolExecutor(4) as t:
    rows = [x for x in t.map(one, fs) if x]
json.dump(rows, open(os.path.join(A.data, A.out), "w"))


def table(label, xs):
    if not xs:
        return print(f"{label:<34} n=0")
    T = [x["total"] / 60 for x in xs]
    s = lambda i: q([sum(c[i] for c in x["chain"]) / 60 for x in xs], .5)
    print(f"{label:<34} n={len(xs):<4} p50={q(T,.5):6.1f} p80={q(T,.8):6.1f} | on the path, medians: queue={s(2):5.1f} setup={s(3):5.1f} work={s(4):6.1f}")


pr = [x for x in rows if x["event"] == "pull_request"]
pu = [x for x in rows if x["event"] == "push"]
print("rows", len(rows), "days", min(x["day"] for x in rows), max(x["day"] for x in rows))
for lab, S in (("PR head", pr), ("push to main", pu)):
    table(lab + " all", S)
    for s in ("full", "scoped", "light", "unknown"):
        table(f"{lab} {s}", [x for x in S if x["scope"] == s])
    for w in (("2026-12-09", "2026-12-16"), ("2026-12-16", "2026-12-23"), ("2026-12-23", "2026-12-31")):
        table(f"{lab} {w[0][5:]}..{w[1][5:]}", [x for x in S if w[0] <= x["day"] < w[1]])
print("\nlast job before pr-contract/gate on the path (what decides the end):")
for lab, S in (("PR", pr), ("push", pu)):
    c = collections.Counter()
    m = collections.defaultdict(list)
    for x in S:
        k = [z for z in x["chain"] if z[0] not in ("gate", "pr-contract / pr-contract")]
        if k:
            c[k[-1][0]] += 1
            m[k[-1][0]].append(x["total"] / 60)
    for k, n in c.most_common(9):
        print(f"  {lab:<5}{k:<44}{n:>4} ({100*n/len(S):.0f} %)  median total {q(m[k],.5):.0f}")
print("\nlane end (min after the push) and duration, median / p80:")
for lab, S in (("PR", pr), ("push", pu)):
    e, d, u, big = (collections.defaultdict(list) for _ in range(4))
    for x in S:
        for n, (st, du, c, su, b) in x["jobs"].items():
            k = key(n)
            e[k].append((st + du) / 60); d[k].append(du / 60); u[k].append(su / 60); big[k].append(b[1])
    for k in sorted(e, key=lambda k: -q(e[k], .5))[:24]:
        print(f"  {lab:<5}{k:<42} n={len(e[k]):<4} end {q(e[k],.5):6.1f}/{q(e[k],.8):6.1f}  dur {q(d[k],.5):6.1f}/{q(d[k],.8):6.1f}  setup {q(u[k],.5):4.1f}  {collections.Counter(big[k]).most_common(1)[0][0][:48]}")
