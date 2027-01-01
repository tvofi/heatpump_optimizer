#!/usr/bin/env python3
"""D3 mutation pass, scheduler of the plain and the forked runs (audit round 13, D3 twin).

Metric, scripts and site order: plain.py's. A site whose recorded killer is one of BIG runs in ckpt.py, a chunk
  of sites per clean run; any other, and any the fork gives no verdict on, runs in a process of its own.
  First every site against its recorded script, in the one random order (front to back, or back to front on
  the second machine); then each site that script let live against the rest of its closure.
Commands: pass2.py start N; pass2.py report; pass2.py compare IDS.json OUT (a list of [site, script] run again).
Environment: D3_ROOT (work/, bin/), D3_TREES, D3_CLASS ("second": the field `machine` of its rows, and the
  order backwards).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import collections, json, os, subprocess, sys, time
from pathlib import Path

ROOT = os.environ.get("D3_ROOT", "@ROOT@")
TREES = os.environ.get("D3_TREES", "@TREES@/")
CLASS = os.environ.get("D3_CLASS", "")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import d3_runner as R
import plain as P

W = P.W = ROOT + "/work/"
P.TREES = TREES
CHUNK = {"tests/features.py": 36, "tests/features_plan.py": 36, "tests/features_model.py": 60,
         "tests/features_actuation.py": 60, "tests/features_surface.py": 40, "tests/features_dhw.py": 30,
         "tests/entities.py": 13, "tests/finite_boundary.py": 20}
NOT_HERE = {"tests/typing_ruler.py", "tests/env_drift.py", "tests/entities.py", "tests/doc_claims.py",
            "tests/structure.py", *CHUNK} if CLASS else set()
if CLASS:       # shared with builders, 5 to 15 times slower: the same verdicts, a longer limit
    _run = R.disk_run
    R.disk_run = lambda script, timeout, *a, **k: _run(script, 8 * timeout, *a, **k)
DONE = ("killed", "survived")


def tag(row):
    return dict(row, machine=CLASS) if CLASS else row


def forks(script):
    return script in CHUNK and os.path.exists(W + "ctrace/" + Path(script).stem + ".json")


def status(st, i, s):
    return st.rows.get((i, s), {}).get("status")


def chunk(st, script, sites, k, batch, second=False):
    """A forked run of `script` over `sites`; its rows go to rows.jsonl as they come. In the second pass a
    script that never executes the line counts as letting it live (method `unreached`): a site every script
    lets live is run again in processes of its own before it is called a finding."""
    ids, out = f"{W}jobs/c{k}.json", f"{W}jobs/c{k}.jsonl"
    Path(ids).write_text(json.dumps(sites))
    Path(out).write_text("")
    env = {**os.environ, "D3_WORK": W, "D3_SCRATCH": f"{TREES}scr{k}"}
    python = sys.executable
    if os.path.exists(ROOT + "/memo/ready"):
        python = ROOT + "/venv-memo/bin/python3"
        env.update(D3MEMO=ROOT + "/memo", D3MEMO_MODE="use")
    p = subprocess.Popen([python, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ckpt.py"), "run",
                          script, ids, out], env=env)
    pos = 0
    while True:
        over = p.poll() is not None
        with open(out) as f:
            f.seek(pos)
            new = f.read()
        whole = new[:new.rfind("\n") + 1]
        pos += len(whole)
        for l in whole.splitlines():
            r = dict(json.loads(l), batch=batch)
            if second and r["status"] == "unreached" and script != "tests/entities.py":
                r.update(status="survived", method="unreached", check="")
            if r["status"] == "survived" and script == "tests/entities.py":
                r["status"] = "recheck"       # one of its self-tests is red in any run but `python entities.py`
            R.append(W + "rows.jsonl", tag(r))
        if over:
            break
        time.sleep(5)
    seen = {json.loads(l)["site"] for l in open(out)}
    for i in sites:
        if i not in seen:
            R.append(W + "rows.jsonl", tag(dict(site=i, script=script, status="nofork", method="ckpt", batch=batch,
                                                check=f"the clean run ended first, rc {p.returncode}")))


def plain(st, i, script, batch):
    site = st.byid[i]
    if P.claim(f"null {batch} {script}"):
        row = P.run_one(st, site, script, True)
        if row:
            R.append(W + "null.jsonl", tag(dict(row, method="null", batch=batch)))
    row = P.run_one(st, site, script, False)
    if row:
        R.append(W + "rows.jsonl", tag(dict(row, method="plain", batch=batch)))


def ledger(st, k, batch):
    """The next work of the first pass: a chunk of one big script, or one plain run. False when none is left."""
    order = st.order[::-1] if CLASS else st.order
    got, script = [], None
    for i in order:
        s = st.byid[i]["kb"]
        if s in NOT_HERE or i in st.killed or status(st, i, s) in DONE or (script and s != script):
            continue
        fresh = status(st, i, s) in (None, "void") and forks(s)
        if script and not fresh:
            continue
        if not P.claim(("fork " if fresh else "ledger ") + i):
            continue
        if not fresh:
            plain(st, i, s, batch)
            return True
        got.append(i)
        script = s
        if len(got) >= CHUNK[s]:
            break
    if got:
        chunk(st, script, got, k, batch)
        return True
    return False


def follow(st, k, batch):
    """The next work of the second pass: a site its recorded script let live, against the rest of its closure,
    cheapest script first; the big scripts in chunks. False when none is left."""
    wait = collections.defaultdict(list)
    for i in st.order:
        if i in st.killed or status(st, i, st.byid[i]["kb"]) != "survived":
            continue
        rest = [s for s in st.chain(i) if s not in NOT_HERE]
        if not rest:
            continue
        s = rest[0]
        if forks(s) and status(st, i, s) in (None, "void"):
            wait[s].append(i)
        elif P.claim(f"follow {i} {s}"):
            plain(st, i, s, batch)
            return True
    for s, l in sorted(wait.items(), key=lambda t: st.sec(t[0])):
        got = [i for i in l if P.claim(f"ffork {i} {s}")][:10 ** 6]
        for a in range(0, len(got), CHUNK[s]):
            chunk(st, s, got[a:a + CHUNK[s]], k, batch, True)
        if got:
            return True
    return False


def worker(k, batch):
    st = P.State()
    while time.time() < P.CUT:
        st.refresh()
        if not (ledger(st, k, batch) or follow(st, k, batch)):
            time.sleep(60)


def env_of(k):
    tmp = f"{TREES}tmp{k}"
    os.makedirs(tmp, exist_ok=True)
    return {**os.environ, "TMPDIR": tmp, "HPO_PLANDATA": tmp + "/plandata", "PYTHONPATH": "tests/hastub"}


def start(n):
    os.makedirs(W + "claims", exist_ok=True)
    os.makedirs(W + "jobs", exist_ok=True)
    for f in os.listdir(W + "claims"):
        os.unlink(W + "claims/" + f)
    batch = time.strftime("%d%H%M", time.gmtime())
    for k in range(n):
        tree = f"{TREES}w{k}"
        subprocess.run(["git", "-C", tree, "checkout", "-q", "--", "custom_components"], check=True)
        with open(f"{W}logs/pass2-{k}.log", "a") as log:
            subprocess.Popen(["nice", "-n", "15" if CLASS else "10", sys.executable, os.path.abspath(__file__),
                              "worker", str(k), batch], cwd=tree, env=env_of(k), stdout=log, stderr=log,
                             stdin=subprocess.DEVNULL, start_new_session=True)
    print("started", n, "workers, batch", batch)


def compare(path, k, n):
    """Worker k of n: run the listed (site, script, mode) again into OUT (compare.jsonl)."""
    st = P.State()
    st.refresh()
    todo = json.load(open(path))
    out = W + "compare.jsonl"
    for i, s in todo[k::n]:
        row = P.run_one(st, st.byid[i], s, False)
        R.append(out, tag(dict(row, method="plain")))


def main():
    a = sys.argv
    if a[1] == "worker":
        return worker(int(a[2]), a[3])
    if a[1] == "compare":
        return compare(a[2], int(a[3]), int(a[4]))
    os.chdir(TREES + "w0")
    sys.path.insert(0, "tests")
    if a[1] == "start":
        start(int(a[2]))
    else:
        P.report()


if __name__ == "__main__":
    main()
