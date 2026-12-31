"""Reviewer's own, for step 1a. argv: <main tree> <1a tree>.
A: the readiness facts and head_ready's answer, old against new, over random check states with no receipt.
B: what gate_at / record_row / selftest_absorb's reading answer for check-run listings, one row each."""
import importlib.util, json, random, sys
from pathlib import Path


def load(tree):
    d = Path(tree) / "tools/audit/seat"
    for m in ("head_ready", "merge_train", "record_row", "ledger", "review_carry"):
        sys.modules.pop(m, None)
    sys.path.insert(0, str(d))
    s = importlib.util.spec_from_file_location("merge_train", d / "merge_train.py")
    m = importlib.util.module_from_spec(s); sys.modules["merge_train"] = m; s.loader.exec_module(m)
    import head_ready
    return m, head_ready


H = "a" * 40
def cr(n, status, concl, i, started, suite=None, **kw):
    return {"name": n, "id": i, "status": status, "conclusion": concl, "started_at": started, "check_suite": {"id": suite or i}, **kw}


def answers(m, hr, cases, old):
    out = []
    class T:
        base = "main"
        run = staticmethod(lambda argv, *a, **k: (0, ""))
        repo = "o/r"
        wall = staticmethod(lambda: 0.0)
        sleep = staticmethod(lambda s: None)
        log = staticmethod(lambda s: None)
        def __init__(s, c): s.c = c
        def introduced(s, sha, runs):
            r = m.latest_runs(runs).get(m.SELFTESTS)
            if r and r["conclusion"] == "cancelled": raise m.Stop("selftests", "x concluded cancelled, which reads no step")
            return s.c["intro"], ""
        def _check_runs(s, h): return s.c["runs"]
        def __getattr__(s, n):
            real = getattr(m.Train, n)
            return real.__get__(s) if callable(real) else real
    m.approval_owed = lambda *a, **k: None
    for c in cases:
        args = [T(c), H, 7, c["runs"], c["req"], c["row"], (lambda c=c: c["main"]), (lambda *_: "")] + ([False] if old else [])
        try:
            f, st, pend, red = m._build_readiness_facts(*args)
            out.append([st, sorted(pend), sorted(red)] + [
                (a.answer, a.cause, sorted(a.reds)) for a in (hr.decide(f, s) for s in ("review", "verdict", "train", "merge"))])
        except Exception as e:  # the refusal is the answer
            out.append(f"{type(e).__name__} {str(e)[:60]}")
    return out


rnd = random.Random(20261231)
m0, h0 = load(sys.argv[1])
names = [m0.GATE, "tests / fast", m0.MUTATION_CONTEXT, m0.RAISE_GATE, "pr-contract / pr-contract", "codeql / x", "other", m0.SELFTESTS]
cases = []
for _ in range(12000):
    runs = []
    for i, n in enumerate(names):
        for k in range(rnd.choice((0, 1, 1, 1, 2))):
            c = rnd.choice(["success"] * 6 + ["failure", "cancelled", "timed_out", "skipped", "startup_failure", "neutral", "action_required", None])
            runs.append(cr(n, "completed" if c else "in_progress", c, i * 10 + k + 1, str(k)))
    cases.append({"runs": runs, "req": rnd.choice(([m0.GATE], [m0.GATE, "tests / fast"], ["tests / fast"])),
                  "row": {"state": "OPEN", "headRefOid": H, "mergeStateStatus": rnd.choice(("CLEAN", "BLOCKED", "BEHIND", "UNSTABLE", "UNKNOWN"))},
                  "intro": rnd.choice(([], [], None, ["step"])),
                  "main": {n: rnd.choice(("green", "red", "cancelled")) for n in names}})
o = answers(m0, h0, cases, True)
m1, h1 = load(sys.argv[2])
w = answers(m1, h1, cases, False)
diff = [i for i in range(len(cases)) if o[i] != w[i]]
print(f"RESULT readiness_cases={len(cases)} distinct={len({json.dumps(x) for x in o})} "
      f"refusals={sum(isinstance(x, str) for x in o)} diff={len(diff)}")
print({x for x in o if isinstance(x, str)})
for i in diff[:3]: print(o[i], w[i])

ok = lambda i, t, **kw: cr("gate", "completed", "success", i, t, **kw)
LISTS = {
    "one green": [ok(1, "1")], "none": [], "unreadable": None,
    "neutral": [cr("gate", "completed", "neutral", 1, "1")], "skipped": [cr("gate", "completed", "skipped", 1, "1")],
    "stale": [cr("gate", "completed", "stale", 1, "1")],
    "green, then its re-run in the same suite is queued": [ok(1, "1", suite=5), cr("gate", "queued", None, 2, "2", 5)],
    "the same, the queued run has no start time": [ok(1, "1", suite=5), cr("gate", "queued", None, 2, None, 5)],
    "red older suite, green newer": [cr("gate", "completed", "failure", 1, "1"), ok(2, "2")],
    "green older suite, red newer": [ok(1, "1"), cr("gate", "completed", "failure", 2, "2")],
    "green, and a later CI run whose prelude still runs, its gate not listed": [ok(1, "1"), cr("prelude", "in_progress", None, 9, "2")],
    "green, posted by another app, none by Actions": [ok(1, "1", app={"id": 999, "slug": "some-app"})],
    "green by Actions from another workflow file's job, ci.yml's red": [ok(1, "1"), cr("gate", "completed", "failure", 2, "0")],
    "name `ci / gate`": [cr("ci / gate", "completed", "success", 1, "1")],
}
for k, runs in LISTS.items():
    t = m1.Train("o/r", Path("."), None, "", (), 1, run=lambda *a, **k: (0, ""), log=lambda s: None)
    t._check_runs = lambda h, r=runs: r
    t._sweep_busy = lambda *a: None; t._gate_busy = lambda *a: None
    try: ans = t.gate_at(H)
    except Exception as e: ans = (type(e).__name__, str(e)[:80])
    g = m1.latest_runs(runs or []).get("gate")
    print(f"{'MERGES ' if ans[0] == 'green' else 'refuses'} land/merge_pr | {'MERGES ' if g and m1.run_state(g) == 'green' else 'refuses'} record_row/absorb | {k}: {ans[1]}")
