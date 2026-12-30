#!/usr/bin/env python3
"""Sequences of the second review, none in attack.py or attack2.py.   own.py <spike folder> <today's tools/ci> <patched tools/ci>
The gate half runs the note's own judge(); the record half is a small reader of V3 to V5 as Appendix A words them, on a throwaway repository."""
import os, subprocess, sys, tempfile
from pathlib import Path
spike = Path(sys.argv[1]); sys.argv = ["attack2.py", sys.argv[2], sys.argv[3]]
src = (spike / "attack2.py").read_text().split('print("== the review\'s sequences')[0]
exec(compile(src.replace("Path(__file__).resolve().parent", "spike"), "attack2-head", "exec"))
def show(label, me, runs, record=FULL, base="main"):
    """Prints the answers; expects nothing."""
    def j(g, rec):
        real = g.gate
        def bent(ctx, api):
            api["live_pr"]["base_ref"] = base; ctx["base_ref"] = ctx["input_base"] = next(r for r in runs if r["id"] == me)["base"]
            return real(ctx, api)
        g.gate = bent
        try: return judge(g, me, runs, rec)
        finally: g.gate = real
    t = j(OLD, None) if all(r["kind"] != "record" for r in runs) else ("-", [])
    n0, n1 = j(NEW, None), j(NEW, record)
    print(f"{label}\n    today {t[0]} | new, no record {n0[0]} | new, full record {n1[0]}  {'; '.join(n1[1])[:200]}")
W = run(1, "code", WAITING())
print("== S1 a run started again by hand")
again = lambda js, **k: run(1, "code", WAITING(), js, **k)
running = swap(green("t6"), typing={"status": "in_progress", "conclusion": None})
show("S1a A gave way, record run green, A re-run by hand and still running: the record run's gate", 9, [again(running, status="in_progress"), RECORD_RUN()])
show("S1b the same, A's typing ended red: the record run's gate", 9, [again(swap(green("t6"), typing={"conclusion": "failure"})), RECORD_RUN()])
show("S1c the same, A cancelled by hand while typing tested", 9, [again(STARTED("t6", typing=dict(runner=True, steps=INSUITE))), RECORD_RUN()])
show("S1d the same, A cancelled by hand before any runner", 9, [again(STARTED("t6")), RECORD_RUN()])
show("S1e only the red job re-run by hand, then cancelled unstarted", 9, [run(1, "code", STARTED("t1", typing={"conclusion": "failure"}), [cut("tests / typing", "t6")]), RECORD_RUN()])
show("S1f the record run re-run by hand, its codeql red the second time", 9, [W, run(9, "record", RECORD_RUN()["attempts"][0], swap(RECORD_RUN(at="t7")["attempts"][0], codeql={"conclusion": "failure"}), created="t2")])
print("== S2 the pull request is given another base; the record was made against main")
X = run(2, "code", WAITING("t6"), base="batch/x", created="t5")
show("S2a the run for the new base cancelled waiting, a record run for the new base", 9, [W, X, run(9, "record", RECORD_RUN(at="t7")["attempts"][0], base="batch/x", created="t6")], base="batch/x")
show("S2b null: no record", 9, [W, X, run(9, "record", RECORD_RUN(at="t7")["attempts"][0], base="batch/x", created="t6")], None, base="batch/x")
print("== S3 a red shard under another shard count, then a run that never expanded")
show("S3a 2/3 red, newer run cancelled with an unexpanded matrix", 9, [run(1, "code", swap(green(n=3), **{"2/3": {"conclusion": "failure"}})), run(2, "code", STARTED("t3")), RECORD_RUN()])
show("S3b one shard green, the others cancelled unstarted, record full", 9, [run(1, "code", [job("prelude")] + [cut(x) for x in REQ] + [job(SH(4)[0], at="t2")] + [cut(x) for x in SH(4)[1:]]), RECORD_RUN()])
print("== S4 two records in turn at one head: the reader sees only the last")
RED = {"names": {**FULL["names"], "tests / typing": False}}
show("S4a first record red in typing", 9, [W, RECORD_RUN()], RED)
show("S4b the box tests again, the ref now holds a green one", 9, [W, RECORD_RUN()], FULL)
print("== S5 a name with no scripts")
show("S5 a record in which owed.py mapped nothing to typing, so it is green with an empty list", 9, [W, RECORD_RUN()], {"names": {n: all([]) if "typing" in n else True for n in TESTS}})
print("== S6 approval dismissed after a green record run, dismissal run still waiting")
LATER = run(10, "review", [job(n, None, "", False, st="queued") for n in ("prelude", "gate")], created="t5", status="queued")
show("S6 record run's gate, re-run while the dismissal run is queued", 9, [W, RECORD_RUN(), LATER])
show("S6b today's way beside it: a code run's gate", 1, [A, LATER])
print("== the record's base (V3 to V5), git")
with tempfile.TemporaryDirectory() as t:
    E = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    def g(*a, ok=False):
        r = subprocess.run(["git", "-C", t, *a], capture_output=True, text=True, env=E)
        return r.returncode == 0 if ok else r.stdout.strip()
    def put(f, s, m): Path(t, f).write_text(s); g("add", "-A"); g("commit", "-qm", m); return g("rev-parse", "HEAD")
    g("init", "-q", "-b", "main"); M1 = put("limit", "10\n", "M1")
    g("checkout", "-qb", "pr"); H = put("code", "uses 9\n", "H")
    g("checkout", "-q", "main"); M2 = put("limit", "8\n", "M2 lowers the limit"); M2b = (g("commit", "-q", "--allow-empty", "-m", "M2b"), g("rev-parse", "HEAD"))[1]; M3 = put("other", "x\n", "M3")
    g("checkout", "-qb", "batch/x", M1); B = put("limit", "5\n", "base of a batch")
    g("checkout", "-q", "pr"); g("merge", "-q", "--no-edit", "main"); H2 = g("rev-parse", "HEAD")
    tree = lambda b, h: g("merge-tree", "--write-tree", b, h).splitlines()[0]
    def valid(rec, head):
        b = rec["base"]
        if rec["head"] != head: return "refused: V3"
        if not g("merge-base", "--is-ancestor", b, "main", ok=True): return "refused: V4, base not on main"
        if not g("merge-base", "--is-ancestor", g("merge-base", head, "main"), b, ok=True): return "refused: V4, base older than the merge base"
        return "valid" if rec["tree"] == tree(b, head) else "refused: V5"
    R = lambda b, h, tr=None: {"base": b, "head": h, "tree": tr or tree(b, h)}
    print("T1 record at M1, then two pushes to main, the first lowers a limit the head breaks:", valid(R(M1, H), H), "| tree tested equals tree merged:", tree(M1, H) == tree(M3, H))
    print("T2 null, record at the newest main:", valid(R(M3, H), H), "| equal:", True)
    print("T3 same tree at another base (M2 and M2b):", tree(M2, H) == tree(M2b, H), "| signed for M2, base field changed to M2b:", valid(R(M2b, H, tree(M2, H)), H), "(only V2, the signature over the bytes, refuses the edit)")
    print("T4 tree of M1 under base M3:", valid(R(M3, H, tree(M1, H)), H))
    print("T5 main merged into the head, old record at M1 for the new head:", valid(R(M1, H2), H2))
    print("T6 base changed to batch/x, record against main:", valid(R(M3, H), H), "| tree tested equals tree merged into batch/x:", tree(M3, H) == tree(B, H))
