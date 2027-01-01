#!/usr/bin/env python3
"""D3 mutation pass, one plain process per mutant (audit round 13, D3 twin).

Metric: per site, whether some script of its measured closure (tests/closures.json) prints a FAIL
  line its clean run does not (`killed`) or runs to the end without one (`survived`).
  Script arguments and failing-check count are tests/mutation_table.py's (drive_spec, failing_count).
Command: plain.py start N (N workers, worktrees @TREES@/wK at the baseline, rows.jsonl).
Order: the sites with a recorded killer and no verdict from it yet, in one random order over all of
  them (work/order.json, random.Random(13) over the sorted site ids, written once), that script only,
  once: any finished prefix is a fair sample. A site its recorded script lets live (stale) then gets
  every other script of its closure: behaviour first, entities.py and env_drift.py, static drivers last;
  one that every script lets live is a finding candidate. Sites without a recorded killer are not run.
Null: per start and script, the same line with a comment and no mutant, same script (null.jsonl).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 16-core Linux x86_64, shared.
Rows are append-only; the last row of a (site, script) wins.
"""
import calendar, collections, hashlib, json, os, random, subprocess, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d3_runner as R

W = "@ROOT@/work/"
TREES = "@TREES@/"
STATIC = {"tests/structure.py", "tests/typing_ruler.py", "tests/harness_headers.py", "tests/arch_score.py",
          "tests/arch_score_head.py", "tests/class_ratchet.py", "tests/doc_claims.py"}
NEVER = {"tests/golden.py", "tests/stress.py", "tests/backtest.py", "tests/edge.py"}
BIG = {"tests/features.py", "tests/features_plan.py", "tests/features_model.py", "tests/features_actuation.py"}
SLOW = ["tests/entities.py", "tests/env_drift.py"]
CUT = calendar.timegm((2027, 1, 4, 8, 0, 0, 0, 0, 0))
RISK = (  # file-name prefixes, riskiest first; what matches none sits between store and text
    ("switch", "climate", "button", "services", "number", "select", "pump", "arbiter", "duty", "valve", "supply",
     "power", "boost", "away", "legionella", "runs", "coordinator", "__init__", "dhw_schedule", "actuat"),
    ("inputs", "wood", "defrost", "quiet", "silent", "flow", "approach", "room", "guard", "safety", "manual",
     "entry_config", "topology", "prefill", "drain"),
    ("optimizer", "thermal", "dhw_planner", "plan", "batchmath", "process_worker", "sysid", "tariff", "price",
     "grid_fee", "solve", "slot", "heat", "pv", "weather", "scenario"),
    ("store", "ledger", "snapshots", "dhw_learning", "accuracy", "_record", "dhw_draws", "learn", "history"),
)
TEXT = ("diagnostics", "debug", "sensor", "binary_sensor", "config_flow", "presets", "payload", "replay_doc",
        "entity", "assistant", "log", "setup_check", "wood_advisor", "explain", "report", "card")


def tier(f):
    name = f.rsplit("/", 1)[-1]
    if name.startswith(TEXT):
        return len(RISK) + 1
    for k, pre in enumerate(RISK):
        if name.startswith(pre):
            return k
    return len(RISK)


class State:
    def __init__(self):
        self.S = json.load(open(W + "sites.json"))
        self.byid = {x["id"]: x for x in self.S}
        self.clo = {s: set(v) for s, v in R.closures().items() if s.endswith(".py")}
        self.early = {e["site"] for e in json.load(open(W + "early.json"))}
        self.pos, self.rows = 0, {}
        sys.path.insert(0, "tests")
        import mutation_table as mt
        self.recorded = mt.recorded_seconds()
        path = Path(W + "order.json")
        self.order = json.loads(path.read_text()) if path.exists() else []

    def refresh(self):
        with open(W + "rows.jsonl", "rb") as f:
            f.seek(self.pos)
            data = f.read()
        end = data.rfind(b"\n") + 1
        self.pos += end
        for line in data[:end].splitlines():
            r = json.loads(line)
            self.rows[r["site"], r["script"]] = r
        self.killed = {i for (i, _), r in self.rows.items() if r["status"] == "killed"} | self.early
        self.base = {r["script"]: r for r in R.rows_of(W + "base.jsonl")}

    def sec(self, s):
        return self.base[s]["secs"] if s in self.base else self.recorded.get(s, 600.0)

    def open_(self, i, s):
        return self.rows.get((i, s), {}).get("status") not in ("survived", "killed")

    def chain(self, i):
        """The scripts still to run for a stale site: the rest of its closure."""
        x = self.byid[i]
        cl = [s for s in self.clo if x["file"] in self.clo[s] and s not in NEVER and s != "tests/env_drift.py"]
        cl.append("tests/env_drift.py")
        return [s for s in sorted(cl, key=lambda s: (2 if s in STATIC else 1 if s in SLOW else 0, self.sec(s)))
                if self.open_(i, s)]


def stale(st, i):
    """Whether the recorded script let site `i` live."""
    return st.rows.get((i, st.byid[i]["kb"]), {}).get("status") == "survived"


def claim(key):
    try:
        os.close(os.open(W + "claims/" + hashlib.sha1(key.encode()).hexdigest(), os.O_CREAT | os.O_EXCL))
        return True
    except FileExistsError:
        return False


def run_one(st, site, script, null):
    base = st.base.get(script)
    if base is None:
        t = Path(W) / "trace" / (Path(script).stem + ".json")
        if not t.exists():
            return None            # no clean run: a failure could not be told from a kill
        d = json.loads(t.read_text())
        base = {"fails": d["fails"], "failed": d["failed"], "secs": 3000}
    restore = R.swapped(site, null)
    try:
        d = R.disk_run(script, 3 * base["secs"] + 900, set(base["fails"]))
    finally:
        restore()
    status, check = R.verdict(d, base)
    return dict(site=site["id"], script=script, status=status, check=check[:200], secs=d["secs"], load=R.load1())


def drive(st, i, script, batch):
    site = st.byid[i]
    if claim(f"null {batch} {script}"):
        row = run_one(st, site, script, True)
        if row:
            R.append(W + "null.jsonl", dict(row, method="null", batch=batch))
    row = run_one(st, site, script, False)
    if row:
        R.append(W + "rows.jsonl", dict(row, method="plain", batch=batch))
        return row["status"]
    return None


def worker(k, batch, follow):
    st = State()
    while time.time() < CUT:
        st.refresh()
        task = None
        if follow:
            i = next((i for i in st.order if stale(st, i) and i not in st.killed and st.chain(i)
                      and claim("follow " + i)), None)
            task = (i, st.chain(i)) if i else None
        if task is None:
            i = next((i for i in st.order if i not in st.killed and st.open_(i, st.byid[i]["kb"])
                      and claim("ledger " + i)), None)
            task = (i, [st.byid[i]["kb"]]) if i else None
        if task is None:
            time.sleep(60)
            continue
        i, scripts = task
        for s in scripts:
            if time.time() >= CUT or drive(st, i, s, batch) == "killed":
                break


def make_order():
    st = State()
    st.refresh()
    ids = sorted(x["id"] for x in st.S if x["kb"] and x["kb"] not in NEVER and x["id"] not in st.killed
                 and st.open_(x["id"], x["kb"]))
    random.Random(13).shuffle(ids)
    Path(W + "order.json").write_text(json.dumps(ids))
    print("order", len(ids), "sites; recorded killer never run by this pass:",
          sum(1 for x in st.S if x["kb"] in NEVER))


def start(n):
    os.makedirs(W + "claims", exist_ok=True)
    for f in os.listdir(W + "claims"):
        os.unlink(W + "claims/" + f)
    batch = time.strftime("%d%H%M", time.gmtime())
    for k in range(n):
        tree, tmp = f"{TREES}w{k}", f"{TREES}tmp{k}"
        os.makedirs(tmp, exist_ok=True)
        subprocess.run(["git", "-C", tree, "checkout", "-q", "--", "custom_components"], check=True)
        env = {**os.environ, "TMPDIR": tmp, "HPO_PLANDATA": tmp + "/plandata", "PYTHONPATH": "tests/hastub"}
        with open(f"{W}logs/plain-{k}.log", "a") as log:
            subprocess.Popen(["nice", "-n", "10", sys.executable, os.path.abspath(__file__), "worker", str(k), batch],
                             cwd=tree, env=env, stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                             start_new_session=True)
    print("started", n, "workers, batch", batch)


def report():
    st = State()
    st.refresh()
    first = {i: st.rows.get((i, st.byid[i]["kb"]), {}).get("status") for i in st.order}
    got = collections.Counter(v or "not run" for v in first.values())
    done = got["killed"] + got["survived"]
    alive = [i for i in st.order if first[i] == "survived"]
    caught = [i for i in alive if i in st.killed]
    left = [i for i in alive if i not in st.killed]
    cand = [i for i in left if not st.chain(i)]
    t0 = os.path.getmtime(W + "order.json")
    hours = (time.time() - t0) / 3600
    print(f"order {len(st.order)} done {done} stale {len(alive)} (another script kills {len(caught)}, "
          f"follow-up open {len(left) - len(cand)}, candidates {len(cand)}) rate/h {done / hours:.0f} "
          f"hours {hours:.2f} other {dict((k, v) for k, v in got.items() if k not in ('killed', 'survived'))}")
    nulls = R.rows_of(W + "null.jsonl")
    bad = [(r["batch"], r["script"], r["check"][:60]) for r in nulls if r["status"] != "survived"]
    print("nulls", len(nulls), "red", len(bad), bad[:5])


def main():
    if sys.argv[1] == "worker":
        k = int(sys.argv[2])
        worker(k, sys.argv[3], follow=k >= 13)
        return
    os.chdir(TREES + "w0")
    if sys.argv[1] == "start":
        if not Path(W + "order.json").exists():
            make_order()
        start(int(sys.argv[2]))
    else:
        report()


if __name__ == "__main__":
    main()
