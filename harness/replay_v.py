"""What each move would have done to the 21 days of graded heads: the run's own job graph replayed with lanes changed.

    python3 replay.py --repo REPO [--blocks blocks.json]

Held fixed: every start offset GitHub gave (queue and set-up of the untouched jobs) and every duration not named by a move.
A changed lane's wall: its observed main step, taken as a 3-lane longest-first packing of the scripts the diff selects
(recorded seconds, scaled so that the packing gives the observed wall), re-packed as blocks over N shards of 3 lanes.
The host's speed on the day is thus kept. Nothing here is a promise about queues: --slots replays the 40-slot limit's cost
as the extra shards' wait measured from the runs' own queues.
"""
import argparse, collections, glob, heapq, json, math, os, re, sys

ALLCUT = "--only-tried" not in sys.argv
if not ALLCUT: sys.argv.remove("--only-tried")
ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--data", default=os.path.dirname(os.path.abspath(__file__)))
ap.add_argument("--blocks", default="blocks.json")
ap.add_argument("--both", type=float, default=1.0, help="cost of recording and tracing in one pass / recording alone")
A = ap.parse_args()
sys.path[:0] = [A.repo + "/tests"]
os.chdir(A.repo)
import closure, random  # noqa: E402
V=set(os.environ.get("V","").split())

rows = json.load(open(A.data + "/rows.json"))
BL = json.load(open(os.path.join(A.data, A.blocks)))  # {script: [share of the script's time per block]}
sec = {}
for f in glob.glob("tests/closures_recorded/**/*.json", recursive=True):
    sec[os.path.relpath(f, "tests/closures_recorded")[:-5]] = float(json.load(open(f)).get("seconds") or 0)
ALL = closure.selectable_scripts()
q = lambda v, p: sorted(v)[max(0, math.ceil(p * len(v)) - 1)] if v else float("nan")
key = lambda n: re.sub(r" \([^)]*\)$", "", n.split(" (${{")[0])


def lpt(ws, n):
    h = [0.0] * n
    for w in sorted(ws, reverse=True):
        heapq.heapreplace(h, h[0] + w)
    return max(h)


CAP = 180.0  # recorded seconds: the largest block a script may hold once cut (part 3 of the design)


def blocks(sel, cut, whole=False):
    out = []
    for s in sel:
        for x in ([1.0] if whole else BL.get(s, [1.0])):
            w = sec.get(s, 0) * x
            k = max(1, math.ceil(w / CAP)) if cut and "notcut" not in V and (s in BL or ALLCUT) else 1
            out += [w / k] * k
    return out


SETUP = 2.0  # minutes of set-up a shard pays again: the lanes' measured medians


def lane(x, name):
    j = x["jobs"].get(name)
    return j and (j[0] / 60, j[1] / 60, j[4][0] / 60)


def waits(x):
    out=[]
    for n,j in x["jobs"].items():
        o=[m for m in need0(key(n), x)]
        if n in("gate","prelude","cancel-superseded","sweep-self") or not o: continue
        out.append(max(0,j[0]-max(o))/60)
    return out
def need0(k,x):
    ends={}
    for m,j in x["jobs"].items(): ends.setdefault(key(m),[]).append(j[0]+j[1])
    seen,st,out=set(),list(GRAPH.get(k,[])),[]
    while st:
        m=st.pop()
        if m in seen: continue
        seen.add(m)
        if m in ends: out+=ends[m]
        else: st+=GRAPH.get(m,[])
    return out
def xq(x,N,nm):
    """The last of N shards starts later than one job does: expected max of N of this run's own waits, less their mean; plus one wait for the closing job."""
    w=sorted(waits(x)); n=len(w)
    if not n: return 0
    mx=sum(v*(((i+1)/n)**N-(i/n)**N) for i,v in enumerate(w)); mean=sum(w)/n
    return mx-mean+(q(w,.5) if "close" in V else 0)


def end_of(x, moves, N):
    """The replayed minute of gate's end."""
    J = {n: [j[0] / 60, j[1] / 60] for n, j in x["jobs"].items()}
    sel = [s for s in (ALL if x["scope"] == "full" else x["sel"][:-1]) if s in sec]
    main = x["event"] == "push"
    if "table" in moves and TABLE.get(x["id"]) is not None:
        sel = [s for s in TABLE[x["id"]] if s in sec]
        share = sum(sec[s] for s in sel) / sum(sec[s] for s in ALL if s in sec)
        for n in J:
            if n.startswith(("tests / closures", "tests / coverage", "tests / fast", "tests / arch-instrument", "tests / replay")) and J[n][1] > 3:
                J[n][1] = 2.0 + (J[n][1] - 2.0) * min(1.0, share)
    elif "measure" in moves and sel:
        for nm in ("tests / closures", "tests / coverage"):
            j = lane(x, nm)
            if j and j[2] > 5:
                scale = j[2] / max(1e-9, lpt([sec[s] for s in sel], 3))
                f = A.both if "onepass" in moves else 1.0
                w = lpt(blocks(sel, "cut" in moves, "whole" in moves), 3 * N) * scale * f
                J[nm][1] = SETUP + w + 0.7
                if "close" in V: J[nm][1] += 1.6   # a closing job of its own: checkout without old contents, set-up, download, grade
                if "queue" in V: J[nm][1] += xq(x, N, nm)
        if "onepass" in moves and "tests / closures" in J and "tests / coverage" in J:
            J["tests / coverage"][1] = J["tests / closures"][1] if "same" in V else min(J["tests / coverage"][1], J["tests / closures"][1])
    if "selftests" in moves:
        j = J.get("governance / instrument-self-tests")
        if j and j[1] > 5:
            work = (j[1] - 1.3)
            longest = work * (738 / 4850 if main else 343 / 2109)
            k = 4 if main else 2
            j[1] = 1.3 + max(longest, work / k * 1.08)
    if "pool" in moves:  # the fast shards and the arch pair, cut into blocks, end together at the mean of what they do now
        F = [n for n in J if n.startswith("tests / fast") or n.startswith("tests / arch-instrument")]
        F = [n for n in F if J[n][1] > 3]
        if F:
            m = 2.0 + sum(J[n][1] - 2.0 for n in F) / len(F) * 1.05
            for n in F: J[n][1] = min(J[n][1], m) if len(F) > 1 else J[n][1]
    if "checkout" in moves:
        for n, j in J.items():
            if any(n.startswith(p) for p in ("prelude", "gate", "pr-contract", "tests / graders", "tests / mutation", "governance", "tests / closures", "tests / coverage")):
                j[1] = max(0.2, j[1] - 0.8)
    # replay: a job starts when its needs have ended plus the queue it had
    G = GRAPH
    if "headcopy" in moves:
        G = dict(G); G["tests / graders-head-copy"] = ["prelude"]
    if "pins" in moves:
        for n in J:
            if n.startswith(("tests / mutation-pins", "tests / mutation")) and "autofix" not in n:
                J[n][1] = min(J[n][1], 1.5 + max(0, J[n][1] - 1.5) * PIN)
    by = collections.defaultdict(list)
    for n in J:
        by[key(n)].append(n)

    def needs(k, g, seen):
        out = []
        for m in g.get(k, []):
            if m not in seen:
                seen.add(m)
                out += by[m] if m in by else needs(m, g, seen)
        return out
    old = {n: (j[0] / 60, (j[0] + j[1]) / 60) for n, j in x["jobs"].items()}
    new = {}

    def end(n):
        if n in new:
            return new[n]
        o = [m for m in needs(key(n), GRAPH, set()) if old[m][1] <= old[n][0] + .1]
        ready = max([old[m][1] for m in o], default=0)
        wait = max(0, old[n][0] - ready)
        ne = [m for m in needs(key(n), G, set()) if m in o or G is not GRAPH and key(n) == "tests / graders-head-copy"]
        new[n] = max([end(m) for m in ne], default=0) + wait + J[n][1]
        return new[n]
    e = end("gate")
    if DEC is not None:
        c = "gate"
        while True:  # the job that decides the end, past the two closing jobs
            m = [y for y in needs(key(c), G, set()) if y in new]
            if not m:
                break
            c = max(m, key=lambda y: new[y])
            if not c.startswith(("pr-contract", "tests / lane-proofs")):
                break
        DEC[key(c)] += 1
    return e


DEC = None
PIN = 0.5
import importlib.util  # noqa: E402
spec = open(A.data + "/graph.json")
GRAPH = json.load(spec)

TABLE = {int(k): v for k, v in json.load(open(A.data + "/tableonly.json")).items()}
P1 = ("checkout", "headcopy", "selftests", "table")
ARMS = [("as it was", ()), ("history-light checkout alone", ("checkout",)), ("self-tests sharded alone", ("selftests",)),
        ("self-test table forces nothing alone", ("table",)), ("measured lanes sharded, whole scripts, alone", ("measure", "whole")),
        ("measured lanes sharded, blocks, alone", ("measure", "cut")),
        ("part 1", P1), ("1+2 one pass", P1+("measure","whole","onepass")), ("1+2+3 one pass", P1+("measure","cut","onepass")), ("1-3+pins one pass", P1+("measure","cut","onepass","pins")), ("1-5 one pass", P1+("measure","cut","onepass","pool","pins")), ("1+3 no sharding, no merge", P1+("measure","cut")), ("no selftest shards: 1abc+3", ("checkout","headcopy","table","measure","cut")), ("1abc", ("checkout","headcopy","table")), ("headcopy alone", ("headcopy",)), ("parts 1+2", P1 + ("measure", "whole")), ("parts 1+2+3", P1 + ("measure", "cut")),
        ("parts 1-4 (fast, arch pair in the same pool)", P1 + ("measure", "cut", "pool")),
        ("parts 1-5 (pins, mutation by reached blocks)", P1 + ("measure", "cut", "pool", "pins"))]
for lab, S in (("pull request", [x for x in rows if x["event"] == "pull_request"]), ("push to main", [x for x in rows if x["event"] == "push"])):
    for N in map(int,os.environ.get("NS","1 2 3").split()):
        base = None
        print(f"\n{lab}, {len(S)} heads, {N} shards of the measured lanes")
        for name, mv in ARMS:
            t = [end_of(x, mv, N) for x in S]
            m, e = q(t, .5), q(t, .8)
            base = base or (m, e)
            DEC = collections.Counter(); [end_of(x, mv, N) for x in S]; d = " ".join(f"{k.split(' / ')[-1]}={v}" for k, v in DEC.most_common(5)); DEC = None
            print(f"  {name:<46} p50 {m:6.1f} ({100*(1-m/base[0]):3.0f} %)   p80 {e:6.1f} ({100*(1-e/base[1]):3.0f} %)  {d}")
