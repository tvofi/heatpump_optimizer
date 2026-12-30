#!/usr/bin/env python3
"""Spike, never merged. Named cases for gate.py's self-test, then the real heads of runs.json.gz.
   python3 attack2.py <today's tools/ci> <patched tools/ci>     Exit 0: every case has the answer written beside it."""
import collections, gzip, json, sys
from pathlib import Path
from importlib import util
HERE = Path(__file__).resolve().parent
def load(d):
    """gate.py of one tree, with that tree's prelude and shards."""
    for m in ("gate", "prelude", "shards", "ghapi"): sys.modules.pop(m, None)
    sys.path.insert(0, d); s = util.spec_from_file_location("gate", Path(d) / "gate.py"); g = util.module_from_spec(s); s.loader.exec_module(g)
    sys.path.remove(d); g.pre = sys.modules["prelude"]; return g
OLD, NEW = load(sys.argv[1]), load(sys.argv[2])
TESTS = [f"tests / {n}" for n in NEW.pre.UNITS["tests"]]; FAST = "tests / fast (3.14)"
SH = lambda n: [f"tests / fast (3.14, {k}/{n})" for k in range(1, n + 1)]
REQ = [n for n in NEW.REQUIRED["pr-cc"] if n != FAST]
FULL = {"names": {n: True for n in TESTS}}
CHECKOUT = [[1, "Set up job", "success", "", ""], [2, "Run actions/checkout@x", "cancelled", "", ""]]
ECHO = CHECKOUT + [[7, "Size the shard matrix from the sites the diff added", "failure", "", ""]]
INSUITE = [[1, "Set up job", "success", "", ""], [2, "Run actions/checkout@x", "success", "", ""], [9, "Run the suite", "cancelled", "", ""]]
def job(n, c="success", at="t1", runner=True, steps=(), st="completed"): return {"name": n, "status": st, "conclusion": c, "start": at, "runner": runner, "steps": list(steps)}
def cut(n, at="t3"): return job(n, "cancelled", at, False)
def green(at="t1", n=4, only=None): return [job("prelude", at=at)] + [job(x, at=at) for x in REQ + SH(n) if not only or x.split(" / ")[0] in only]
def swap(js, **by): return [dict(j, **by[k]) if (k := next((k for k in by if k.replace("_", "-") in j["name"]), None)) else j for j in js]
def run(i, kind, *attempts, status="completed", base="main", created="t0"):
    return {"id": i, "kind": kind, "base": base, "attempts": [list(a) for a in attempts], "status": status, "created": created}
RECORD_RUN = lambda i=9, at="t4", **k: run(i, "record", green(at, only=("prelude", "codeql", "governance", "hassfest", "validate", "arch-score", "budget-raise-gate", "pr-contract")), created="t2", **k)
# a run cancelled while its prelude waits: the bare callers, skipped (run 52246406008, attempt 1)
WAITING = lambda at="t3": [cut("prelude", at), cut("gate", at)] + [job(u, "skipped", at, False) for u in NEW.pre.UNITS]
# a run cancelled after its prelude, the matrix never expanded (run 52526565268)
STARTED = lambda at="t3", **by: swap([job("prelude")] + [cut(x, at) for x in REQ] + [cut("tests / fast (${{ matrix.python-version }})", at)], **by)
def judge(g, me, runs, record):
    """gate.gate() of the run `me` over `runs`, as read_api would hand them over."""
    m = next(r for r in runs if r["id"] == me); last = m["attempts"][-1]
    ev = {"review": "pull_request_review", "record": "workflow_dispatch", "code": "pull_request", "edit": "pull_request", "label": "pull_request"}[m["kind"]]
    ctx = {"event_name": ev, "action": {"edit": "edited", "label": "labeled"}.get(m["kind"], "submitted"), "label": "", "pr_number": 7, "base_ref": "main", "input_pr": "7", "input_base": "main",
           "input_record": m["kind"] == "record" and "c", "run_id": me, "sha": "H", "head": "H", "repo": "o/r", "run_attempt": len(m["attempts"])}
    def view(r):
        a = r["attempts"][-1]
        return {"id": r["id"], "title": g.title(r["kind"], "7", r["base"], "H"), "status": r["status"], "jobs": {j["name"]: (j["status"], j["conclusion"]) for j in a},
                "starts": {j["name"]: j["start"] for j in a}, "history": hist(r)}
    hist = lambda r: [{j["name"]: (j["status"], j["conclusion"], j["runner"], j["steps"], j["start"]) for j in a} for a in reversed(r["attempts"])]
    v, pre = view(m), next((j["conclusion"] for j in last if j["name"] == "prelude"), None)
    kind, pr, _ = g.derive(ctx)
    claim = {"kind": kind, "pr": pr} if pre == "success" else {"kind": "", "pr": "", "workset": set()}
    n = max((int(x["name"][:-1].split("/")[-1]) for x in last if x["name"].startswith("tests / fast (3.14, ")), default=0)
    api = {"prelude": {"status": "completed", "conclusion": pre, "fast_shards": [f"{k}/{n}" for k in range(1, n + 1)], **claim}, "jobs": v["jobs"], "starts": v["starts"], "history": v["history"],
           "created": m["created"], "record": record, "runs_at_head": [view(r) for r in runs if r["id"] != me], "open_pr_heads": set(), "reaches_cc": True,
           "live_pr": {"head_sha": "H", "base_ref": "main", "state": "open", "same_repo": True}}
    ok, why = g.gate(ctx, api); return "PASS" if ok else "REFUSE", why
bad = 0
def case(label, want, me, runs, record=FULL):
    """`want` is the new rule's answer with `record`. Without one the new rule must answer as today, always."""
    global bad
    t, z, (n, why) = judge(OLD, me, runs, None) if all(r["kind"] != "record" for r in runs) else ("-", []), judge(NEW, me, runs, None), judge(NEW, me, runs, record)
    ok = n == want and (t[0] == "-" or t == z); bad += not ok
    print(f"{'ok  ' if ok else 'DIFF'} {label}\n       today {t[0]}, new without a record {z[0]}, new with one {n}  {'; '.join(why)[:170]}")
R = run(8, "review", [job("prelude", at="t2")] + [job("budget-raise-gate / budget-raise-gate", at="t2")])
A = run(1, "code", green())
print("== the review's sequences, a full record beside each")
case("0a every name green", "PASS", 8, [A, R])
case("0b one required name red", "REFUSE", 8, [run(1, "code", swap(green(), typing={"conclusion": "failure"})), R])
case("1 a shard never listed", "REFUSE", 8, [run(1, "code", [j for j in green() if "2/4" not in j["name"]]), R])
case("2 older red in 2/3, newer 4/4 green", "PASS", 8, [run(1, "code", swap(green(n=3), **{"2/3": {"conclusion": "failure"}})), run(2, "code", green("t2")), R])
case("3 older green, newer attempt timed out", "REFUSE", 8, [A, run(2, "code", swap(green("t2"), mutation={"conclusion": "timed_out"})), R])
case("4 older green, newer still running that job", "REFUSE", 8, [A, run(2, "code", swap(green("t2"), typing={"status": "in_progress", "conclusion": None}), status="in_progress"), R])
case("5 green approval check, approval dismissed, that review run cancelled waiting; its own gate re-run", "REFUSE", 8, [A, run(8, "review", swap(R["attempts"][0], budget=dict(conclusion="cancelled", runner=False, start="t3")), created="t2")])
case("5b the same, and a record run read the reviews afterwards", "PASS", 8, [A, run(8, "review", swap(R["attempts"][0], budget=dict(conclusion="cancelled", runner=False, start="t5")), created="t2"), RECORD_RUN()])
case("5c the same, prelude never started, record run judged before the dismissal", "REFUSE", 8, [A, run(8, "review", WAITING("t6"), created="t5"), RECORD_RUN()])
case("6 every green judged another base", "REFUSE", 8, [run(1, "code", green(), base="batch/x"), R])
case("7 older green, newer red with cancelled siblings", "REFUSE", 8, [A, run(2, "code", swap([cut(j["name"], "t2") if j["name"] != "prelude" else j for j in green("t2")], typing={"conclusion": "failure"})), R])
case("8 a required job skipped", "REFUSE", 8, [run(1, "code", swap(green(), typing={"conclusion": "skipped"})), R])
case("9 skipped in the newer run, green in the older", "REFUSE", 8, [A, run(2, "code", swap(green("t2"), typing={"conclusion": "skipped"})), R])
STOOD = run(9, "record", green("t4"))
case("10 only a record run, its tests jobs stood down as success, no record", "REFUSE", 9, [STOOD], None)
case("10b the same with a record: nothing here ever owed the tests", "REFUSE", 9, [STOOD])
print("== giving way")
W1, W2 = run(1, "code", WAITING()), run(1, "code", STARTED())
case("11 cancelled while its prelude waits: the record run's gate", "PASS", 9, [W1, RECORD_RUN()])
case("11b its own gate, re-run", "PASS", 1, [W1, RECORD_RUN()])
case("12 cancelled after its prelude, matrix never expanded: the record run's gate", "PASS", 9, [W2, RECORD_RUN()])
case("12b its own gate, re-run", "PASS", 1, [W2, RECORD_RUN()])
case("12c its units cancelled after the record run's began: own gate", "PASS", 1, [run(1, "code", STARTED("t6")), RECORD_RUN()])
for l, r in (("no record", None), ("a record without tests / typing", {"names": {n: True for n in TESTS if "typing" not in n}}), ("a record red in tests / typing", {"names": {**FULL["names"], "tests / typing": False}})):
    case(f"13 {l}", "REFUSE", 9, [W2, RECORD_RUN()], r)
case("14 the waiting run was not cancelled", "REFUSE", 9, [run(1, "code", green(only=("prelude",)), status="queued"), RECORD_RUN()])
case("15 a never-replaced name red in the record run", "REFUSE", 9, [W2, run(9, "record", swap(RECORD_RUN()["attempts"][0], policy={"conclusion": "failure"}))])
case("15b a record that names a never-replaced check", "REFUSE", 8, [run(1, "code", [cut(j["name"]) if j["name"].startswith("hassfest") else j for j in green()]), R], {"names": {**FULL["names"], "hassfest / hassfest": True}})
print("== cancelled jobs (points 4 and 5)")
case("16 cancelled in checkout, a later step failed by the cancel", "PASS", 9, [run(1, "code", STARTED(mutation=dict(runner=True, steps=ECHO))), RECORD_RUN()])
case("17 cancelled inside the suite", "REFUSE", 9, [run(1, "code", STARTED(typing=dict(runner=True, steps=INSUITE))), RECORD_RUN()])
case("18 a step failed before the cancel", "REFUSE", 9, [run(1, "code", STARTED(typing=dict(runner=True, steps=[CHECKOUT[0], [2, "Run the ruler", "failure", "", ""], [3, "x", "cancelled", "", ""]]))), RECORD_RUN()])
case("19 a runner and no steps listed", "REFUSE", 9, [run(1, "code", STARTED(typing=dict(runner=True))), RECORD_RUN()])
print("== red before the record")
case("20 red, then its re-run cancelled unstarted", "REFUSE", 9, [run(1, "code", STARTED("t1", typing={"conclusion": "failure"}), STARTED("t3")), RECORD_RUN()])
case("21 red in an older run whose matrix never expanded", "REFUSE", 9, [run(1, "code", STARTED("t1", typing={"conclusion": "failure"})), run(2, "code", STARTED("t3")), RECORD_RUN()])
case("22 red, re-run green, a newer run cancelled unstarted", "PASS", 9, [run(1, "code", STARTED("t1", typing={"conclusion": "failure"}), swap(STARTED("t1"), typing=dict(conclusion="success", start="t2"))), run(2, "code", STARTED("t3")), RECORD_RUN()])
print("== the real heads")
D = json.loads(gzip.open(HERE / "runs.json.gz").read()); tally = collections.Counter()
def real(h):
    out = []
    for r in h["runs"]:
        by = collections.defaultdict(list)
        for j in r["jobs"]: by[j["attempt"]].append(j)
        k, pr, base = NEW.pre.parse_title(r["title"])
        out.append({"id": r["id"], "kind": k, "base": base, "status": r["status"], "created": r["created"], "attempts": [by[a] for a in sorted(by)]})
    return out
def newest(rs): return max(rs, key=lambda r: r["id"])["id"]
for pr, h in D.items():
    for r in real(h):
        a, b = judge(OLD, r["id"], real(h), None), judge(NEW, r["id"], real(h), None); c = judge(NEW, r["id"], real(h), FULL)
        tally["runs"] += 1; tally["without a record, not as today"] += a != b; tally["a green that a record turns red"] += a[0] == "PASS" != c[0]
        bad += a != b or a[0] == "PASS" != c[0]
print("   ", dict(tally))
# #5026: fast, mutation and closures were cancelled while testing, so they are run again before a record can stand in
for pr, want in (("5013", "PASS"), ("5022", "REFUSE"), ("5024", "REFUSE"), ("5026", "REFUSE"), ("4994", "REFUSE")):
    rs = real(D[pr]); rec = RECORD_RUN(9 * 10 ** 11, "2027"); before = judge(NEW, newest(rs), rs, FULL)
    for l, got, w in (("as published, a full record", before, "REFUSE"), ("and a green record run", judge(NEW, rec["id"], rs + [rec], FULL), want)):
        ok = got[0] == w; bad += not ok; print(f"{'ok  ' if ok else 'DIFF'} #{pr} {l}: {got[0]}  {'; '.join(got[1])[:260]}")
print("DIFF", bad); sys.exit(bool(bad))
