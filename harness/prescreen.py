#!/usr/bin/env python3
"""R12 D3-s3 pre-screen: drive this seat's unpinned / debt mutants against
their measured closures, cheapest-first, with reach-skip.

Run (from the repo root of a checkout at the baseline):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D3/s3/prescreen.py baselines OUT
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D3/s3/prescreen.py drive OUT [--max-driver-s S]
Universe: `python3 tools/audit/enumerate.py d3-sites` rows whose file is in
`check_scopes.py --seat D3-s3` and whose state is `unrecorded` or `debt:*`
(written to OUT/universe.txt by the caller).
Key: a mutant is killed when tests/mutation_table.py:killed() says so for one
driver run on the mutated copy, judged against that driver's own baseline.
RESULT lines: `RESULT <file>:<line> <kind> killed_by=<script>|LIVES drivers=<n> skipped=<n>`.
Thread pin: OMP/OPENBLAS/MKL_NUM_THREADS=1.
"""
import json, os, sys, time, threading, queue, tempfile
from pathlib import Path
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
sys.path.insert(0, "tests")
import mutation_table as mt  # noqa: E402

SKIP = {"tests/stress.py", "tests/edge.py", "tests/backtest.py", "tests/golden.py",
        "tests/env_drift.py", "tests/card.mjs", "tests/card_drift.mjs"}
OUT = Path(sys.argv[2]).resolve()
UNIV = [l.split()[:2] for l in (OUT / "universe.txt").read_text().splitlines() if l.strip()]
FILES = sorted({u[0].split(":")[0] for u in UNIV})
CL = mt.load_closures()
REC = json.load(open("tests/closures.json"))["recorded"]
BUDGETS = mt.load_budgets()
ROWS_AT = mt.ledger_dir().relative_to(mt.ROOT)


def drivers(rel):
    return [s for s in sorted(CL) if rel in CL[s] and s not in SKIP]


def baselines():
    need = sorted({s for f in FILES for s in drivers(f)},
                  key=lambda s: -REC.get(s, {}).get("seconds", 0))
    bdir = OUT / "baselines"; bdir.mkdir(exist_ok=True)
    q = queue.Queue()
    for s in need:
        if not (bdir / (s.replace("/", "_") + ".json")).exists():
            q.put(s)
    root = Path.cwd()

    def work():
        while True:
            try:
                s = q.get_nowait()
            except queue.Empty:
                return
            t = mt.driver_timeout(1800, REC.get(s, {}).get("seconds", 60))
            run, reach = mt.traced_baseline(mt.run_script, s, root, t, None, None)
            if reach:
                reach["hits"] = {k: v for k, v in reach["hits"].items() if k in FILES}
            rec = dict(script=s, rc=run.rc, failed=run.failed, seconds=round(run.seconds, 1),
                       timed_out=run.timed_out, reach=reach,
                       problems=mt.reach_problems(reach),
                       tail=(run.stdout + run.stderr)[-1500:])
            (bdir / (s.replace("/", "_") + ".json")).write_text(json.dumps(rec))
            print(f"BASELINE {s} rc={run.rc} failed={run.failed} {run.seconds:.0f}s "
                  f"problems={rec['problems']}", flush=True)
    ts = [threading.Thread(target=work) for _ in range(int(os.environ.get("JOBS", "4")))]
    [t.start() for t in ts]; [t.join() for t in ts]


def load_baselines():
    b = {}
    for p in (OUT / "baselines").glob("*.json"):
        r = json.loads(p.read_text()); b[r["script"]] = r
    return b


def mutants():
    want = {}
    for loc, kind in UNIV:
        f, ln = loc.split(":"); want.setdefault((f, int(ln), kind), True)
    out = []
    for f in FILES:
        for m in mt.candidates(mt.ROOT / f, mt.RATCHETED):
            if (m["file"], m["line"], m["kind"]) in want:
                out.append(m)
    found = {(m["file"], m["line"], m["kind"]) for m in out}
    missing = [k for k in want if k not in found]
    return out, missing


def drive(max_driver_s):
    base = load_baselines()
    muts, missing = mutants()
    for k in missing:
        print("MISSING", k, flush=True)
    done = set()
    res = OUT / "results.jsonl"
    if res.exists():
        for l in res.read_text().splitlines():
            r = json.loads(l); done.add((r["file"], r["line"], r["kind"], r["new"]))
    q = queue.Queue()
    state = {}
    for l in (OUT / "universe.txt").read_text().splitlines():
        if l.strip():
            a = l.split(); state[(a[0], a[1])] = a[2]
    rank = {"GUARD_OFF": 0, "CONST": 1, "RETURN_DEL": 2, "CLAMP_DROP": 3, "BOOLOP": 4, "CMP_BOUND": 5}
    muts.sort(key=lambda m: (state.get((f"{m['file']}:{m['line']}", m["kind"]), "").startswith("debt"),
                             rank[m["kind"]], m["file"], m["line"]))
    for m in muts:
        if (m["file"], m["line"], m["kind"], m["new"]) not in done:
            q.put(m)
    lock = threading.Lock()

    def work(i):
        tree = Path(tempfile.mkdtemp(prefix=f"d3s3-w{i}-")) / "t"
        mt.clone_tree(tree)
        try:
            while True:
                try:
                    m = q.get_nowait()
                except queue.Empty:
                    return
                ds = drivers(m["file"])
                order, skipped, costly = [], [], []
                for s in ds:
                    b = base.get(s)
                    if b is None or b["rc"] != 0:
                        skipped.append((s, "baseline-not-green")); continue
                    if mt.never_reaches(b["reach"], m["file"], m["line"],
                                        mt.executable_lines(mt.ROOT / m["file"])):
                        skipped.append((s, "never-reaches")); continue
                    if b["seconds"] > max_driver_s:
                        costly.append(s); continue
                    order.append(s)
                order.sort(key=lambda s: base[s]["seconds"])
                path = tree / m["file"]
                original = path.read_text()
                lines = original.splitlines(True)
                assert lines[m["line"] - 1].rstrip("\n") == m["old"]
                lines[m["line"] - 1] = m["new"] + "\n"
                after = "".join(lines)
                # R10 trap: a ledger row the mutant itself makes stale is hidden,
                # so tests/entities.py cannot "kill" for the row's sake.
                hidden = mt.invalidated_rows(BUDGETS, m["file"], original, after)
                rows = {p: p.read_text() for p in (tree / ROWS_AT / r for r in hidden) if p.is_file()}
                for p in rows:
                    p.unlink()
                killer, ran, detail = None, [], ""
                try:
                  with mt.source_swapped(path, after):
                    for s in order:
                        b = base[s]
                        t = mt.driver_timeout(600, b["seconds"])
                        run = mt.run_script(s, tree, t)
                        bl = mt.ScriptRun(b["rc"], b["failed"], b["seconds"])
                        ran.append([s, run.rc, run.failed, round(run.seconds, 1), run.timed_out])
                        if mt.killed(s, run, bl):
                            killer = s
                            detail = "; ".join(mt.failed_checks(run))[:300]
                            break
                finally:
                    for p, text in rows.items():
                        p.write_text(text)
                r = dict(hidden=len(hidden), file=m["file"], line=m["line"], kind=m["kind"], old=m["old"],
                         new=m["new"], killed_by=killer, detail=detail, ran=ran,
                         skipped=skipped, costly_not_run=costly)
                with lock:
                    with open(res, "a") as fh:
                        fh.write(json.dumps(r) + "\n")
                print(f"RESULT {m['file']}:{m['line']} {m['kind']} "
                      f"{'killed_by=' + killer if killer else 'LIVES'} drivers={len(ran)} "
                      f"skipped={len(skipped)} costly={len(costly)}", flush=True)
        finally:
            mt.drop_tree(tree)
    ts = [threading.Thread(target=work, args=(i,)) for i in range(int(os.environ.get("JOBS", "4")))]
    [t.start() for t in ts]; [t.join() for t in ts]


if __name__ == "__main__" and sys.argv[1] not in ("tier", "verify"):
    if sys.argv[1] == "baselines":
        baselines()
    else:
        mx = float(sys.argv[sys.argv.index("--max-driver-s") + 1]) if "--max-driver-s" in sys.argv else 1e9
        drive(mx)


def run_mutant(tree, m, order, base):
    """Drive one mutant through `order` on `tree`, stale ledger rows hidden."""
    path = tree / m["file"]
    original = path.read_text()
    lines = original.splitlines(True)
    assert lines[m["line"] - 1].rstrip("\n") == m["old"]
    lines[m["line"] - 1] = m["new"] + "\n"
    after = "".join(lines)
    hidden = mt.invalidated_rows(BUDGETS, m["file"], original, after)
    rows = {p: p.read_text() for p in (tree / ROWS_AT / r for r in hidden) if p.is_file()}
    for p in rows:
        p.unlink()
    killer, ran, detail = None, [], ""
    try:
        with mt.source_swapped(path, after):
            for s in order:
                b = base[s]
                run = mt.run_script(s, tree, mt.driver_timeout(600, b["seconds"]))
                ran.append([s, run.rc, run.failed, round(run.seconds, 1), run.timed_out])
                if mt.killed(s, run, mt.ScriptRun(b["rc"], b["failed"], b["seconds"])):
                    killer = s
                    detail = "; ".join(mt.failed_checks(run))[:300]
                    break
    finally:
        for p, text in rows.items():
            p.write_text(text)
    return killer, ran, detail, len(hidden)


def tier(src, dst, max_s, extra=(), only=None):
    """Re-drive each LIVES row of `src` through its deferred drivers <= max_s
    (plus `extra` scripts with their own args), appending to `dst`."""
    base = load_baselines()
    done = set()
    if (OUT / dst).exists():
        for l in (OUT / dst).read_text().splitlines():
            r = json.loads(l); done.add((r["file"], r["line"], r["kind"], r["new"]))
    q = queue.Queue()
    for l in (OUT / src).read_text().splitlines():
        r = json.loads(l)
        if r["killed_by"] or (r["file"], r["line"], r["kind"], r["new"]) in done:
            continue
        if only and f"{r['file']}:{r['line']} {r['kind']}" not in only:
            continue
        order = sorted([s for s in r["costly_not_run"] if base[s]["seconds"] <= max_s],
                       key=lambda s: base[s]["seconds"])
        q.put((r, order))
    lock = threading.Lock()

    def work(i):
        tree = Path(tempfile.mkdtemp(prefix=f"d3s3-t{i}-")) / "t"
        mt.clone_tree(tree)
        try:
            while True:
                try:
                    r, order = q.get_nowait()
                except queue.Empty:
                    return
                killer, ran, detail, nh = run_mutant(tree, r, order, base)
                o = dict(r, killed_by=killer, detail=detail, ran=r["ran"] + ran, hidden=nh,
                         costly_not_run=[s for s in r["costly_not_run"] if s not in order])
                with lock:
                    with open(OUT / dst, "a") as fh:
                        fh.write(json.dumps(o) + "\n")
                print(f"RESULT2 {r['file']}:{r['line']} {r['kind']} "
                      f"{'killed_by=' + killer if killer else 'LIVES'} ran={len(order)}", flush=True)
        finally:
            mt.drop_tree(tree)
    ts = [threading.Thread(target=work, args=(i,)) for i in range(int(os.environ.get("JOBS", "4")))]
    [t.start() for t in ts]; [t.join() for t in ts]


if __name__ == "__main__" and sys.argv[1] == "tier":
    tier(sys.argv[3], sys.argv[4], float(sys.argv[5]))


def verify(keys, dst):
    """Each (mutant, deferred driver) pair of the LIVES rows named by `keys`
    ("<file>:<line> <KIND>"), longest driver first, one pair per job."""
    base = load_baselines()
    rows = {}
    for l in (OUT / "results.jsonl").read_text().splitlines():
        r = json.loads(l)
        k = f"{r['file'].split('/')[-1]}:{r['line']} {r['kind']}"
        if k in keys and not r["killed_by"]:
            rows[k] = r
    pairs = sorted(((k, s) for k, r in rows.items() for s in r["costly_not_run"]),
                   key=lambda p: -base[p[1]]["seconds"])
    q = queue.Queue()
    [q.put(p) for p in pairs]
    print(f"VERIFY {len(rows)} mutant(s), {len(pairs)} pair(s)", flush=True)
    lock = threading.Lock()

    def work(i):
        tree = Path(tempfile.mkdtemp(prefix=f"d3s3-v{i}-")) / "t"
        mt.clone_tree(tree)
        try:
            while True:
                try:
                    k, s = q.get_nowait()
                except queue.Empty:
                    return
                killer, ran, detail, nh = run_mutant(tree, rows[k], [s], base)
                with lock:
                    with open(OUT / dst, "a") as fh:
                        fh.write(json.dumps(dict(key=k, driver=s, killed=bool(killer), ran=ran,
                                                 detail=detail, hidden=nh)) + "\n")
                print(f"VERIFY {k} {s} {'KILLED ' + detail if killer else 'LIVES'} {ran}", flush=True)
        finally:
            mt.drop_tree(tree)
    ts = [threading.Thread(target=work, args=(i,)) for i in range(int(os.environ.get("JOBS", "3")))]
    [t.start() for t in ts]; [t.join() for t in ts]


if __name__ == "__main__" and sys.argv[1] == "verify":
    verify(set(sys.argv[4:]), sys.argv[3])
