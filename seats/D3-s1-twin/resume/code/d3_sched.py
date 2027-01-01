#!/usr/bin/env python3
"""Job queue of d3_runner.py (D3 twin, round 13): keeps DIR/procs jobs running, niced (19; 10 once others are quiet).

Metric: none of its own; it orders d3_runner.py jobs and holds no verdict rule but `agree`
  (a sampled earlier row is reproduced when the same script kills the same site on disk).
Command: PYTHONPATH=tests/hastub <python> .../d3_runner.py sched --work DIR
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Resumable: rows already in DIR are skipped.
"""
import collections, json, os, random, subprocess, sys, time
from pathlib import Path

import d3_runner as R

NOT_PRE = {"tests/stress.py", "tests/edge.py", "tests/backtest.py", "tests/golden.py"}
DISK_ONLY = {"tests/env_drift.py", "tests/typing_ruler.py", "tests/structure.py",
             "tests/harness_headers.py", "tests/class_ratchet.py", "tests/arch_score.py",
             "tests/arch_score_head.py", "tests/doc_claims.py", "tests/ha_contract.py"}
TREES = Path("@TREES@")   # on disk: /tmp is a small memory disk

# modules that act on the pump or decide the plan are driven first
FIRST = ("coordinator", "optimizer", "thermal_model", "dhw_planner", "plan", "tariff", "price", "grid_fee",
         "switch", "climate", "button", "services", "arbiter", "duty", "valve", "pump", "supply", "power",
         "boost", "away", "legionella", "runs", "solve", "slot", "prefill", "quiet", "silent", "room",
         "heat", "flow", "defrost", "wood", "pv", "manual", "__init__", "inputs", "scenario", "number", "select")


HEAVY = ("tests/features.py", "tests/features_plan.py", "tests/features_model.py",
         "tests/features_actuation.py", "tests/entities.py")


def tier(f):
    return 0 if f.rsplit("/", 1)[-1].startswith(FIRST) else 1


class Alive:
    """A base job a previous scheduler started and this one left running: its slot and script stay taken."""
    returncode = None

    def __init__(self, pid):
        self.pid = pid

    def poll(self):
        try:
            args = Path(f"/proc/{self.pid}/cmdline").read_bytes()
        except OSError:
            return 0
        return None if b"d3_runner.py" in args else 0


def procs_now():
    """(pid, argv) of every process of this user."""
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                if d.stat().st_uid == os.getuid():
                    yield int(d.name), (d / "cmdline").read_bytes().split(b"\0")
            except OSError:
                pass


def others_running():
    """Runnable processes at normal priority: all of this seat's are niced."""
    n = 0
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                f = (d / "stat").read_text().rsplit(") ", 1)[1].split()
            except OSError:
                continue
            n += f[0] in "RD" and int(f[16]) <= 0
    return n - 1     # not counting this scheduler


class Tail:
    def __init__(self, path):
        self.path, self.pos, self.rows = path, 0, []

    def read(self):
        if os.path.exists(self.path):
            with open(self.path, "rb") as f:
                f.seek(self.pos)
                data = f.read()
            end = data.rfind(b"\n") + 1
            self.pos += end
            self.rows += [json.loads(l) for l in data[:end].splitlines() if l.strip()]
        return self.rows


def run(work, runner):
    w = Path(work)
    for d in ("jobs", "trace", "logs"):
        (w / d).mkdir(exist_ok=True)
    S = R.sites(work)
    byid = {s["id"]: s for s in S}
    clo = R.closures()
    scripts = sorted(s for s in clo if s.endswith(".py") and s != "tests/golden.py")
    cost = {}
    sys.path.insert(0, "tests")
    import mutation_table as mt
    rec = mt.recorded_seconds()
    base_t, rows_t, ver_t, chk_t = (Tail(str(w / n)) for n in
                                    ("base.jsonl", "rows.jsonl", "verify.jsonl", "check.jsonl"))
    early = json.loads((w / "early.json").read_text())      # [{site, script, check, part}]
    sample = json.loads((w / "sample.json").read_text())    # {part: [site, ...]}
    earlyby = {e["site"]: e for e in early}
    running = {}  # slot -> (Popen, key, claimed [(site,script)], out)
    claimed = collections.Counter()
    tried = collections.Counter()
    seq = 0
    nice = "10" if (w / "nice10").exists() else "19"
    quiet = collections.deque(maxlen=40)
    for pid, a in procs_now():
        if b"base" in a and any(x.endswith(b"d3_runner.py") for x in a) and b"--script" in a:
            try:
                k = int(Path(os.readlink(f"/proc/{pid}/cwd")).name[1:])
            except (OSError, ValueError):
                continue
            s = a[a.index(b"--script") + 1].decode()
            running[k] = (Alive(pid), ("base", s, [], None), None)
            claimed["base", s] += 1

    def sec(s):
        b = cost.get(s)
        return b if b is not None else rec.get(s, 100.0)

    def load():
        return R.load1()

    while True:
        base = {r["script"]: r for r in base_t.read()}
        for s, r in base.items():
            cost[s] = r["secs"]
        rows = {}
        killers = collections.defaultdict(set)
        for r in rows_t.read():
            rows[r["site"], r["script"]] = r
            if r["status"] == "killed":
                killers[r["site"]].add(r["script"])
        ver = {(r["site"], r["script"]): r for r in ver_t.read()}
        chk = {(r["site"], r["script"]): r for r in chk_t.read()}
        traces = {s for s in scripts if (w / "trace" / (Path(s).stem + ".json")).exists()}
        # adoption per part
        state = {}
        for part, ids in sample.items():
            got = [ver.get((i, earlyby[i]["script"])) for i in ids]
            n = sum(1 for g in got if g and g["status"] == "killed")
            differs = any(g and g["status"] not in ("killed", "timeout") for g in got)
            state[part] = "differs" if differs else "adopted" if sum(1 for _ in ver) >= 60 else "pending"
        held = {e["site"] for e in early if state.get(e["part"]) == "pending"}
        adopted = {e["site"]: e for e in early if state.get(e["part"]) == "adopted"}
        for i, e in adopted.items():
            killers[i].add(e["script"])

        def free(i, s):
            return not claimed[i, s]

        def disk_job(ids, s, out="rows.jsonl"):
            return ("disk", s, ids, out)

        def chunks(ids, s, n):
            for k in range(0, len(ids), n):
                c = [i for i in ids[k:k + n] if free(i, s)]
                if c:
                    yield ("fork", s, c, "rows.jsonl")

        light = (w / "noheavy").exists()
        top = set(json.loads((w / "prio.json").read_text())) if (w / "prio.json").exists() else set()

        def held_back(s):
            return light and (s in traces or s in HEAVY) and s not in DISK_ONLY

        def jobs():
            """Yield ready jobs, best first. At most 4 slots sample earlier rows; the rest drive open sites."""
            sampling = sum(1 for v in running.values() if v[2] == "verify.jsonl")
            todo = [(sec(earlyby[i]["script"]), part, i) for part, ids in sample.items() for i in ids
                    if ver.get((i, earlyby[i]["script"]), {}).get("status", "timeout") == "timeout"
                    and tried["v", i] < 4 and free(i, earlyby[i]["script"])
                    and earlyby[i]["script"] in base]
            for _, _, i in sorted(todo):
                if sampling < 4:
                    sampling += 1
                    tried["v", i] += 1
                    yield disk_job([i], earlyby[i]["script"], "verify.jsonl")
            # a clean run of the scripts whose green output the forked runs need
            for s in scripts:
                if s != "tests/stress.py" and (s not in HEAVY or s == "tests/entities.py") \
                        and s not in base and not claimed["base", s] and tried["base", s] < 2:
                    yield ("base", s, [], None)
            # every time limit again, on disk, once the box is quieter
            for (i, s), r in rows.items():
                if r["status"] == "timeout" and not killers[i] and s in base and free(i, s) \
                        and load() < 16 and tried["t", i, s] < 2:
                    yield disk_job([i], s)
            # first the sites that can tell most (no ledger entry, or a changed line), then the others
            for G in ([x for x in S if x["id"] in top], [x for x in S if x["id"] not in top]):
                # the ledger's killing script on every open site, cheapest script first; forked
                open_ = collections.defaultdict(list)
                for x in G:
                    i, s = x["id"], x["kb"]
                    if s and not killers[i] and i not in held and (i, s) not in rows and s != "tests/stress.py":
                        open_[s].append(x)
                for t, s in sorted(((t, s) for t in (0, 1) for s in open_), key=lambda k: (k[0], sec(k[1]))):
                    if held_back(s):
                        continue
                    xs = sorted((x for x in open_[s] if tier(x["file"]) == t),
                                key=lambda x: (x["seat"] != 4, x["file"], x["line"]))
                    if not xs:
                        continue
                    ids = [x["id"] for x in xs]
                    if s in DISK_ONLY or s in NOT_PRE:
                        if s in base:
                            for i in ids:
                                if free(i, s):
                                    yield disk_job([i], s)
                    elif s in traces or (s not in HEAVY and s in base):
                        # one parent per chunk; as many chunks as the script can use without paying its prefix often
                        n = 100 if s in HEAVY else max(12, min(150, len(ids) // 12 + 1)) if sec(s) > 100 else 150
                        yield from chunks(ids, s, n)
                # the rest of the closure for survivors and unledgered sites, cheapest script first
                want = collections.defaultdict(list)
                drift = []
                for x in sorted(G, key=lambda x: (tier(x["file"]), x["seat"] != 4)):
                    i, kb = x["id"], x["kb"]
                    if killers[i] or i in held or (kb and (i, kb) not in rows and kb != "tests/stress.py"):
                        continue
                    if any(claimed[i, s] for s in scripts):
                        continue
                    left = [s for s in scripts if x["file"] in clo[s] and (i, s) not in rows
                            and s not in NOT_PRE and s != "tests/env_drift.py"]
                    if (i, "tests/env_drift.py") not in rows:
                        drift.append(i)
                    if left:
                        want[min(left, key=sec)].append(i)
                for s in sorted(want, key=sec):
                    if held_back(s):
                        continue
                    if s in DISK_ONLY:
                        if s in base:
                            for i in want[s]:
                                if free(i, s):
                                    yield disk_job([i], s)
                    elif s in traces or (s not in HEAVY and s in base):
                        yield from chunks(want[s], s, 25 if sec(s) > 300 else 120)
            # a forked run that tripped on a skipped statement, again skipping none
            again = collections.defaultdict(list)
            for (i, s), r in rows.items():
                if r["status"] == "skip_error" and not killers[i] and free(i, s):
                    again[s].append(i)
            for s, ids in again.items():
                for k in range(0, len(ids), 10):
                    c = [i for i in ids[k:k + 10] if free(i, s)]
                    if c:
                        yield ("forkn", s, c, "rows.jsonl")
            # what fork cannot decide, on disk
            for (i, s), r in list(rows.items()):
                if r["method"] == "fork" and not killers[i] and s in base and free(i, s) and i not in held \
                        and r["status"] in ("unreached", "needs_disk", "error", "survived") and sec(s) < 150:
                    yield disk_job([i], s)
            if "tests/env_drift.py" in base:
                for i in drift:
                    if free(i, "tests/env_drift.py"):
                        yield disk_job([i], "tests/env_drift.py")
            # a sample of the forked kills, on disk
            mine = collections.defaultdict(list)
            for (i, s), r in rows.items():
                if r["method"] == "fork" and r["status"] == "killed":
                    mine[byid[i]["seat"]].append((i, s))
            for seat, l in mine.items():
                if len(l) >= 100:
                    pick = w / f"ownsample-{seat}.json"
                    if not pick.exists():
                        pick.write_text(json.dumps(random.Random(13).sample(sorted(l), 40)))
                    for i, s in json.loads(pick.read_text()):
                        if s in base and (i, s) not in chk and free(i, s):
                            yield disk_job([i], s, "check.jsonl")
            # M5: every other script on every site
            for s in scripts:
                if held_back(s) or s in DISK_ONLY or s in NOT_PRE or (s not in traces and (s in HEAVY or s not in base)):
                    continue
                ids = [x["id"] for x in S if x["file"] in clo[s] and (x["id"], s) not in rows
                       and x["id"] not in held and free(x["id"], s) and (killers[x["id"]] or not x["kb"])]
                if ids:
                    yield from chunks(ids, s, 150)

        cache = {}

        def tr(s):
            if s not in cache:
                cache[s] = json.loads((w / "trace" / (Path(s).stem + ".json")).read_text())["reach"]
            return cache[s]

        try:
            procs = int((w / "procs").read_text())
        except (OSError, ValueError):
            procs = 16
        quiet.append(others_running())
        if nice == "19" and len(quiet) == quiet.maxlen and sum(quiet) / len(quiet) < 20:
            nice = "10"
            (w / "nice10").write_text(time.strftime("%H:%M:%S"))
            for v in running.values():
                subprocess.run(["renice", "-n", "10", "-g", str(v[0].pid)], capture_output=True)
        done = [k for k, v in running.items() if v[0].poll() is not None]
        for k in done:
            p, job, out = running.pop(k)
            kind, s, ids, _ = job
            if kind in ("base", "trace"):
                claimed[kind, s] -= 1
            for i in ids:
                claimed[i, s] -= 1
            if kind in ("fork", "forkn", "disk"):
                have = {(r["site"], r["script"]): r["status"] for r in Tail(str(w / out)).read()}
                for i in ids:
                    if (i, s) not in have or (kind == "forkn" and have[i, s] == "skip_error"):
                        R.append(str(w / out), dict(site=i, script=s, status="error",
                                                    check=f"job rc={p.returncode}", method=kind, load=load()))
        free_slots = [k for k in range(procs) if k not in running]
        if free_slots and not done:
            it = jobs()
            for k in free_slots:
                job = next(it, None)
                if job is None:
                    break
                kind, s, ids, out = job
                tree, tmp = TREES / f"w{k}", TREES / f"tmp{k}"
                tmp.mkdir(parents=True, exist_ok=True)
                seq += 1
                if kind in ("base", "trace"):
                    claimed[kind, s] += 1
                    tried[kind, s] += 1
                for i in ids:
                    claimed[i, s] += 1
                    r = rows.get((i, s))
                    if r and r["status"] == "timeout":
                        tried["t", i, s] += 1
                args = ["nice", "-n", nice, sys.executable, runner, kind.replace("forkn", "fork"),
                        "--work", work, "--script", s] + (["--noskip"] if kind == "forkn" else [])
                if ids:
                    jf = w / "jobs" / f"{seq}-{os.getpid()}.json"
                    jf.write_text(json.dumps(ids))
                    args += ["--ids", str(jf), "--out", out]
                env = {**os.environ, "TMPDIR": str(tmp), "HPO_PLANDATA": str(tmp / "plandata"),
                       "PYTHONPATH": "tests/hastub"}
                with open(w / "logs" / f"{seq}-{kind}-{Path(s).stem}.log", "w") as log:
                    p = subprocess.Popen(args, cwd=tree, env=env, stdout=log, stderr=log,
                                         start_new_session=True)
                running[k] = (p, job, out)
        (w / "status.json").write_text(json.dumps(dict(
            t=time.strftime("%H:%M:%S"), load=load(), nice=nice, others=quiet[-1], running=[f"{v[1][0]}:{Path(v[1][1]).stem}:{len(v[1][2])}" for v in running.values()],
            adoption=state, base=len(base), traces=len(traces), rows=len(rows), verify=len(ver),
            sites_killed=sum(1 for x in S if killers[x["id"]]), sites=len(S))))
        if not running and not free_slots:
            pass
        if not running and next(jobs(), None) is None:
            print("queue empty", flush=True)
            return
        time.sleep(3)
