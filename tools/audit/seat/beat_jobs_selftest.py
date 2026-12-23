"""The cases and mutants of beat_jobs.py's self-test, kept beside it.

Run through `beat_jobs.py`'s own flag, which CI's governance workflow names.
Every case runs in-process against a throwaway state directory, with the
instruments replaced by a recording fake runner: no network, no subprocess, no
git. Each planted case first asserts that its expected line is absent from an
empty digest, so it cannot pass vacuously; each null asserts no byte written.
MUTANTS plants one edit per row predicate (and the fold) in a temp copy of
beat_jobs.py and expects the named case to fail; a mutant that crashes the
cases is reported failed, never killed.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIXTURE = HERE / "fixtures" / "beat_jobs"
SHA = {k: (c * 40) for k, c in (("a", "a"), ("b", "b"), ("c", "c"))}
MOVES = ("checkout", "switch", "reset", "pull", "merge", "rebase", "stash", "clean", "restore")


def load(path: Path, name: str = "beat_jobs_under_test"):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Fake:
    """A runner answering per tool basename; records every argv."""

    def __init__(self, answers=None):
        self.answers, self.calls, self.cwds, self.envs = dict(answers or {}), [], [], []

    def __call__(self, argv, cwd, env):
        self.calls.append(list(argv))
        self.cwds.append(cwd)
        self.envs.append(env)
        tool = next((Path(a).name for a in argv if a.endswith((".py", ".sh"))), argv[0])
        if argv[0] == "git":
            tool = "git"
        ans = self.answers.get(tool, (0, "", ""))
        return ans(argv) if callable(ans) else ans

    def ran(self, tool):
        return sum(any(Path(a).name == tool for a in c) for c in self.calls)


OVERLAY_EXPRS = ("o", "ctx.overlay", "self.overlay")


def overlay_keys(src: str) -> tuple[set[str], list[str]]:
    """Every overlay key a beat_jobs source reads, and the reads it could not resolve to a literal.

    Reads are `need(row, *keys)` and `.get(k)` / `[k]` on the overlay; a key
    bound by a `for` over a literal tuple of tuples resolves to each tuple's
    first item; `need`'s own body is skipped, its callers being the reads.
    Any other key expression is unresolved, so a new read shape
    fails the census instead of escaping it."""
    import ast
    tree = ast.parse(src)
    keys, unresolved, loops = set(), [], {}
    # need() itself reads `self.overlay.get(k)` for the keys its callers name: its callers are the reads
    inner = {id(m) for d in ast.walk(tree) if isinstance(d, ast.FunctionDef) and d.name == "need"
             for m in ast.walk(d)}
    for n in ast.walk(tree):
        if isinstance(n, ast.For) and isinstance(n.iter, ast.Tuple) and isinstance(n.target, ast.Tuple) \
                and isinstance(n.target.elts[0], ast.Name) \
                and all(isinstance(e, ast.Tuple) and isinstance(e.elts[0], ast.Constant) for e in n.iter.elts):
            loops[n.target.elts[0].id] = {e.elts[0].value for e in n.iter.elts}

    def key(expr, where):
        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            keys.add(expr.value)
        elif isinstance(expr, ast.Name) and expr.id in loops:
            keys.update(loops[expr.id])
        else:
            unresolved.append(f"{where}: {ast.unparse(expr)}")

    for n in ast.walk(tree):
        if id(n) in inner:
            continue
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "need" \
                and ast.unparse(n.func.value) in ("ctx", "self"):
            for a in n.args[1:]:
                key(a, f"line {n.lineno} need")
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "get" \
                and ast.unparse(n.func.value) in OVERLAY_EXPRS:
            key(n.args[0], f"line {n.lineno} get")
        elif isinstance(n, ast.Subscript) and ast.unparse(n.value) in OVERLAY_EXPRS:
            key(n.slice, f"line {n.lineno} []")
    return keys, unresolved


def undeclared(keys, template: str) -> list[str]:
    """The keys sweep_render's own `declared()` does not find in the template's table."""
    spec = importlib.util.spec_from_file_location("sweep_render_for_census", HERE / "sweep_render.py")
    sr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sr)
    return sorted(set(keys) - set(sr.declared(template)))


def arg(argv, flag):
    """The word after `flag` in an argv, or None: a dropped flag fails a case, never crashes it."""
    return argv[argv.index(flag) + 1] if flag in argv[:-1] else None


def board(stamp: str, *flagged: str, plain: tuple[str, ...] = ()) -> str:
    return "\n".join([f"BOARD measured from origin/main at 0123456789ab, {stamp}", "== PRS ==",
                      *("   " + p for p in plain), *("-> " + f for f in flagged), "DISPATCH LIST: x"]) + "\n"


def cases(bj) -> dict[str, bool]:
    res: dict[str, bool] = {}
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    n = [0]

    def fresh(overlay=None, answers=None, free=None, now=1_800_000_000.0):
        n[0] += 1
        s = root / f"s{n[0]}"
        (s / "beatd").mkdir(parents=True)
        ov = {"repo": "o/r", "seat_ledger": str(s / "ledger"), "plan_json": str(s / "p.json"),
              "plan_slots": 10, "plan_seats": 99, "state_mirror": str(s / "mirror"),
              "disk_floor_gib": 20, "seat_queues": "--seat-queue merge=" + str(s / "q"),
              "intake_since": "2026-11-01T00:00:00Z", "train_log": str(s / "train.log")}
        if overlay is not None:
            ov = overlay
        (s / "sweep-overlay.json").write_text(json.dumps(ov))
        fake = Fake(answers)
        return bj.Ctx(s, root, run=fake, free_gib=free, now=now), fake

    def files(ctx):
        """Every file under the digest but plan-beat's saved liveness reads (state/plan-beat/)."""
        d = ctx.digest
        return {k: p.read_bytes() for p in d.rglob("*") if p.is_file()
                and not (k := p.relative_to(d).as_posix()).startswith("state/plan-beat/")} if d.exists() else {}

    def call(f, tool):
        """The first argv the fake ran for tool (a basename), or []."""
        return next((x for x in f.calls if any(Path(a).name == tool for a in x)), [])

    def digest(ctx):
        return bj.read(ctx.digest / "digest.txt")

    owed = "OWED handoff: refs/heads/handoff/r10-x -- no PR head carries it: open_pr.sh (opener)"

    # tick-digest
    c, _ = fresh()
    c.board.write_text(board("2026-11-01T09:00:00+00:00", "train beat stale 75m", plain=("#1 [h] GREEN",)))
    bj.tick_digest(c)
    res["tick-digest null: a board with nothing owed writes no job, no digest, no stamp"] = (
        not (c.digest / "jobs" / "tick-digest").exists() and not digest(c)
        and not (c.digest / "new.stamp").exists())
    c, _ = fresh()
    pre = owed not in digest(c)
    c.board.write_text(board("2026-11-01T09:00:00+00:00", owed, "train beat stale 75m"))
    bj.tick_digest(c)
    res["tick-digest: one OWED line gives exactly that line, and a stamp"] = (
        pre and digest(c) == owed + "\n" and bj.read(c.digest / "new.txt") == owed + "\n"
        and (c.digest / "new.stamp").exists())
    before = files(c)
    c.board.write_text(board("2026-11-01T09:04:00+00:00", owed, "train beat stale 79m"))
    bj.tick_digest(c)
    c.now += 240
    st = c.digest / "state" / "tick.json"
    res["tick-digest: a timestamp-only change writes nothing but the pass mark"] = (
        {k: v for k, v in files(c).items() if k != "state/tick.json"}
        == {k: v for k, v in before.items() if k != "state/tick.json"} and st.exists())
    stalled = "REVIEW STALLED: #7 8796a5b4 47m"
    c, _ = fresh()
    c.board.write_text(board("2026-11-01T09:00:00+00:00", stalled))
    bj.tick_digest(c)
    c.board.write_text(board("2026-11-01T09:04:00+00:00", stalled.replace("47m", "51m")))
    stamp = files(c).get("new.stamp")
    bj.tick_digest(c)
    res["tick-digest: an age-only change is no new line"] = (
        digest(c) == "REVIEW STALLED: #7 8796a5b4 <age>\n" and files(c).get("new.stamp") == stamp)
    red = "#3102: RED unanswered in ## Red checks: tests"
    c, _ = fresh()
    pre = red not in digest(c)
    c.board.write_text(board("2026-11-01T09:00:00+00:00", red))
    bj.tick_digest(c)
    once = red not in digest(c)
    c.board.write_text(board("2026-11-01T09:00:00+00:00", red))
    bj.tick_digest(c)
    same = red not in digest(c)
    c.board.write_text(board("2026-11-01T09:04:00+00:00", red))
    bj.tick_digest(c)
    res["tick-digest: a transient RED gives nothing; on a second board it appears"] = (
        pre and once and same and digest(c) == red + "\n")
    nr = "#3103: NOT REVIEWABLE head 0123abcd not fetchable"
    c, _ = fresh()
    pre = nr not in digest(c)
    c.board.write_text(board("2026-11-01T09:00:00+00:00", nr))
    bj.tick_digest(c)
    once = nr not in digest(c)
    c.board.write_text(board("2026-11-01T09:04:00+00:00", nr))
    bj.tick_digest(c)
    res["tick-digest: a transient NOT REVIEWABLE gives nothing; on a second board it appears"] = (
        pre and once and digest(c) == nr + "\n")
    c, _ = fresh()
    c.board.write_text(board("2026-11-01T09:00:00+00:00", red))
    bj.tick_digest(c)
    c.board.write_text(board("2026-11-01T09:04:00+00:00", "MERGE-READY: #9 9a8b7c6d"))
    bj.tick_digest(c)
    res["null: a RED that cleared on the next board never appears"] = (
        digest(c) == "MERGE-READY: #9 9a8b7c6d\n")
    c, _ = fresh()
    bj.tick_digest(c)
    res["tick-digest: an absent board is UNREADABLE, never clean"] = "UNREADABLE board" in digest(c)

    c, _ = fresh()
    c.board.write_text("-> OWED x\nnot a provenance line\n")
    bj.tick_digest(c)
    res["tick-digest: a board without its provenance line is UNREADABLE, never clean"] = (
        digest(c) == f"tick-digest: UNREADABLE board {c.board.name} has no provenance line\n")

    c, _ = fresh()
    b = board("2026-11-01T09:00:00+00:00", "MERGE-READY: #9 9a8b7c6d")
    c.board.write_text(b)
    bj.tick_digest(c)
    c.board.write_text("")
    bj.tick_digest(c)
    c.board.write_text(b)
    bj.tick_digest(c)
    res["tick-digest: the same board returning after an outage clears the UNREADABLE line"] = (
        digest(c) == "MERGE-READY: #9 9a8b7c6d\n")

    # the recorded-shape board: the actionable set at a persistent board
    c, _ = fresh()
    text = (FIXTURE / "board.txt").read_text()
    c.board.write_text(text)
    bj.tick_digest(c)
    c.board.write_text(text.replace("09:12:44", "09:16:44"))
    bj.tick_digest(c)
    res["the fixture board's digest is exactly its recorded actionable set"] = (
        digest(c) == (FIXTURE / "digest.txt").read_text())
    src = "".join((HERE / f).read_text() for f in ("orchestrator_tick.py", "ledger.py"))
    lits = ["OWED", "DISPATCH:", "OWNER FLAG:", "BLOCKED-UNFIXED:", "DESIGN-BUILD:", "UNREADABLE:",
            "DESIGN OWED:", "DESIGN-REVIEW OWED:", "UNDISPATCHED:", "OUTSIDE-CHAIN-IDLE ", "REVIEW OWED:", "RECORD-OWED:", "REVIEW STALLED:", "UNLEVELLED:", "APPROVAL-OWED:",
            "MERGE-READY:", "main-red ", "REQUIRED not green", "RAISE APPROVAL OWED", "NOT REVIEWABLE",
            "mergeable state DIRTY", "RED unanswered", "code-owned with no ",
            "BOARD measured from origin/main at"]
    gone = [x for x in lits if x not in src or x not in bj.FAMILY.pattern + bj.PROVENANCE.pattern]
    if gone:
        print("    literals not in the board's printers or the family: " + ", ".join(gone))
    res["every family literal is one the board's printers print"] = not gone

    # owed-check
    un = "UNACTIONED\n  pr#41  sweeps=3 first=2026-11-01T08:00Z (1.2h)\n      -> OWED x\n"
    c, f = fresh(answers={"owed_unactioned.py": (0, "owed: 0 key(s)\n", "")})
    bj.owed_check(c)
    res["owed-check null: rc 0 writes nothing"] = not files(c) and f.ran("owed_unactioned.py") == 1
    c, _ = fresh(answers={"owed_unactioned.py": (1, "owed: 1\n" + un, "")})
    pre = "UNACTIONED pr#41" not in digest(c)
    bj.owed_check(c)
    res["owed-check: an UNACTIONED exit lands in new.txt"] = (
        pre and bj.read(c.digest / "new.txt") == "UNACTIONED pr#41 sweeps=3\n")
    c, _ = fresh(answers={"owed_unactioned.py": (2, "UNREADABLE: board 31 min old\n", "")})
    bj.owed_check(c)
    res["owed-check: rc 2 is UNREADABLE"] = "owed-check: UNREADABLE UNREADABLE: board" in digest(c)
    c, f = fresh(answers={"owed_unactioned.py": (0, "owed: 0 key(s)\n", "")})
    bj.owed_check(c)
    a = f.calls[0]
    res["owed-check: the instrument is handed the board and the ledger"] = (
        arg(a, "--tick") == str(c.board) and arg(a, "--acks") == str(c.state / "ledger")
        and arg(a, "--state").endswith("owed-unactioned.json") and arg(a, "--churn") == str(c.digest / "jobs" / "churn"))
    c, f = fresh(overlay={"repo": "o/r", "seat_ledger": ""})
    bj.owed_check(c)
    res["a row whose overlay key is empty says so, and runs nothing"] = (
        digest(c) == "owed-check: UNREADABLE overlay lacks seat_ledger\n" and not f.calls)
    c, f = fresh(overlay={"repo": "o/r"})
    bj.owed_check(c)
    res["a row whose overlay key is missing says so, and runs nothing"] = (
        digest(c) == "owed-check: UNREADABLE overlay lacks seat_ledger\n" and not f.calls)

    # roster-drain: the row runs one roster_queue.py pass and relays its lines
    def drain_ev(c):
        return [ln.split(" ", 1)[-1] for ln in bj.read(c.digest / "events.txt").splitlines()]

    def drained(out, rc=0):
        return lambda argv: (rc, out, "boom\n" if rc else "")
    passed = ("roster: set-stage G1 pushed 0123abcde\n"
              "EVENT ROSTER-REFUSED k9 append-group G9 @x -- append-group: G9 after names no group: ['NOPE']\n"
              "roster: append-group G9 refused rc=2 append-group: G9 after names no group: ['NOPE']\n")
    c, f = fresh(answers={"roster_queue.py": drained(passed)})
    bj.roster_drain(c)
    res["roster-drain null: no queue writes nothing and runs nothing"] = not files(c) and not f.calls
    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
    bj.roster_drain(c)
    a = f.calls[0] if f.calls else []
    res["roster-drain: one pass per beat, handed the state, the checkout, the lint clone and the budget"] = (
        f.ran("roster_queue.py") == 1 and "pass" in a and arg(a, "--state") == str(c.state)
        and arg(a, "--edit-checkout") == str(c.repo) and arg(a, "--lint-clone") == str(c.state / "roster-lint")
        and arg(a, "--budget") == str(bj.ROSTER_PASS_BUDGET_S))
    res["roster-drain: the pass's roster lines reach the digest, its EVENT line is not a digest line"] = (
        digest(c) == "roster: set-stage G1 pushed 0123abcde\n"
        "roster: append-group G9 refused rc=2 append-group: G9 after names no group: ['NOPE']\n")
    res["roster-drain: a refusal's events line carries its reason and survives a following applied pass"] = (
        drain_ev(c) == ["ROSTER-REFUSED k9 append-group G9 @x -- append-group: G9 after names no group: ['NOPE']"])
    c2, _ = fresh(answers={"roster_queue.py": drained("roster: set-stage G1 pushed 0123abcde\n")})
    (c2.state / "roster-drain.queue").write_text("set-stage G1 done\n")
    bj.roster_drain(c2)
    res["roster-drain null: an applied pass writes no events line"] = drain_ev(c2) == []
    c, f = fresh(answers={"roster_queue.py": drained("", rc=1)})
    (c.state / "roster-drain.queue").write_text("set-stage G1 done\n")
    bj.roster_drain(c)
    res["roster-drain: a pass that fails says so in the digest"] = digest(c) == "roster: pass rc=1 boom\n"
    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "roster-drain"]
    res["roster-drain: ROSTER_PASS_BUDGET_S is at most half the row's timeout_s"] = (
        len(row) == 1 and 0 < 2 * bj.ROSTER_PASS_BUDGET_S <= row[0]["timeout_s"])
    shipped = json.loads((HERE / "beatd.jobs.json").read_text())
    longest = lambda t: max(r["timeout_s"] for r in t["jobs"] if r.get("class"))
    res["class_wait_s is at least the longest class row's timeout_s (a class job waits out its peers, not busy)"] = (
        shipped["class_wait_s"] >= longest(shipped))
    res["class_wait_s null control: a table at 60 beside a class row at 900 fails the pin"] = not (
        60 >= longest({"jobs": [{"class": "orch-checkout", "timeout_s": 900}]}))

    # postmerge-drain: one postmerge.py drain pass, its board lines relayed
    c, f = fresh(answers={"postmerge.py": (0, "drain x\n#7 done 1-7.json\n", "")})
    bj.postmerge_drain(c)
    res["postmerge-drain null: no spool directory runs nothing and writes nothing"] = not files(c) and not f.calls
    (c.state / "postmerge.spool").mkdir()
    bj.postmerge_drain(c)
    a = f.calls[0] if f.calls else []
    res["postmerge-drain null: a drain with no board line writes no digest line, its output to the drain log"] = (
        f.ran("postmerge.py") == 1 and a[-3:] == ["drain", "--queue-state", str(c.state)] and digest(c) == ""
        and "#7 done 1-7.json" in bj.read(c.state / "postmerge.drain.log"))
    board_out = ("drain x\npostmerge-drain: BACKLOG 3 oldest 14m; last sync: roster_sync rc 3: ERROR [G-1]\n"
                 "postmerge-drain: OWED #61 cccccccc carry: #61 R10-G2 text\n")
    c, f = fresh(answers={"postmerge.py": (0, board_out, "")})
    (c.state / "postmerge.spool").mkdir()
    pre = "BACKLOG" not in digest(c)
    bj.postmerge_drain(c)
    res["postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else"] = pre and digest(c) == (
        "postmerge-drain: BACKLOG 3 oldest <age>; last sync: roster_sync rc 3: ERROR [G-1]\n"
        "postmerge-drain: OWED #61 cccccccc carry: #61 R10-G2 text\n")
    c, f = fresh(answers={"postmerge.py": (1, "", "Traceback\nboom\n")})
    (c.state / "postmerge.spool").mkdir()
    bj.postmerge_drain(c)
    res["postmerge-drain: a drain that fails says so in the digest"] = digest(c) == "postmerge-drain: UNREADABLE rc=1: boom\n"
    prow = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "postmerge-drain"]
    res["postmerge-drain: the row is classless (its 1800 s timeout raises no class job's wait)"] = (
        len(prow) == 1 and prow[0]["class"] is None and prow[0]["interval_s"] == 120)

    # plan-beat
    c, f = fresh()
    bj.plan_beat(c)
    res["plan-beat null: both succeed, nothing written"] = not files(c) and f.ran("state_docs.py") == 1
    c, _ = fresh(answers={"state_docs.py": (1, "", "state_docs: PLAN.html UNAVAILABLE: stale plan\n")})
    bj.plan_beat(c)
    res["plan-beat: state_docs rc 1 is PLAN UNAVAILABLE"] = digest(c).startswith("plan-beat: PLAN UNAVAILABLE rc=1")
    c, f = fresh(answers={"replan.py": (2, "", "refused: no round\n")})
    bj.plan_beat(c)
    res["plan-beat: a replan failure is PLAN UNAVAILABLE and publishes nothing"] = (
        "PLAN UNAVAILABLE replan rc=2" in digest(c) and f.ran("state_docs.py") == 0)

    c, f = fresh(answers={"replan.py": (2, "", "refused: no round\n"), "gh": (1, "", "no network\n")})
    bj.plan_beat(c)
    res["plan-beat: a replan failure still says which liveness read failed"] = digest(c) == (
        "plan-beat: PLAN UNAVAILABLE replan rc=2: refused: no round\n"
        "plan-beat: liveness by stage word: gh pr list rc=1: no network\n")
    c, f = fresh(answers={"state_docs.py": (2, "", "state_docs: refused: dirty mirror REFUSED\n")})
    bj.plan_beat(c)
    res["plan-beat: state_docs rc 2 is REFUSED, not PLAN UNAVAILABLE"] = digest(c).startswith("plan-beat: REFUSED rc=2")
    sd = call(f, "state_docs.py")
    res["plan-beat: state_docs is handed the mirror and the plan"] = (
        arg(sd, "--mirror") == str(c.state / "mirror") and arg(sd, "--plan") == arg(call(f, "replan.py"), "--out")
        and "--push" in sd)
    a = call(f, "replan.py")
    res["plan-beat: replan is handed the plan, slots and seats"] = (
        arg(a, "--out") == str(c.state.parent / "p.json") or arg(a, "--out").endswith("p.json")) and (
        arg(a, "--slots") == "10" and arg(a, "--seats") == "99")
    res["plan-beat null: no plan_coordinator_cap leaves replan its own default"] = "--coordinator-cap" not in a
    c, f = fresh(overlay={"repo": "o/r", "plan_json": str(root / "pc.json"), "plan_slots": 10, "plan_seats": 99,
                          "state_mirror": str(root / "pcm"), "plan_coordinator_cap": 3})
    bj.plan_beat(c)
    res["plan-beat: the overlay's plan_coordinator_cap is handed to replan as --coordinator-cap"] = (
        arg(call(f, "replan.py"), "--coordinator-cap") == "3")
    pb, a = c.digest / "state" / "plan-beat", call(f, "replan.py")
    res["plan-beat: with no overlay keys the beat's own ref listing and open PRs reach replan"] = (
        arg(a, "--live-refs") == str(pb / "refs.txt") and arg(a, "--in-flight") == str(pb / "inflight.json")
        and any(x[:3] == ["git", "-C", str(root)] and x[3:] == ["ls-remote", "--heads", "origin"] for x in f.calls)
        and any(x[:3] == ["gh", "pr", "list"] and arg(x, "--json") == "number,headRefOid,headRefName,isDraft"
                and arg(x, "--repo") == "o/r" for x in f.calls))
    for tool, label, flag in (("gh", "gh pr list", "--in-flight"), ("git", "ls-remote", "--live-refs")):
        c, f = fresh(answers={tool: (1, "", "boom\nno network\n")})
        bj.plan_beat(c)
        r = call(f, "replan.py")
        other = "--live-refs" if flag == "--in-flight" else "--in-flight"
        res[f"plan-beat: a failed {label} drops {flag}, keeps {other} and says liveness by stage word"] = (
            flag not in r and other in r and f.ran("state_docs.py") == 1
            and f"plan-beat: liveness by stage word: {label} rc=1: no network\n" in digest(c))
    c, f = fresh(overlay={"repo": "o/r", "plan_json": str(root / "pe.json"), "plan_slots": 10, "plan_seats": 99,
                          "state_mirror": str(root / "pem"), "plan_live_refs": "/x/refs.txt",
                          "plan_in_flight": "/x/prs.json"})
    bj.plan_beat(c)
    res["plan-beat: the overlay's ref listing and in-flight PRs reach replan (liveness by evidence)"] = (
        arg(call(f, "replan.py"), "--live-refs") == "/x/refs.txt" and arg(call(f, "replan.py"), "--in-flight") == "/x/prs.json"
        and not any(x[:3] == ["gh", "pr", "list"] or "ls-remote" in x for x in f.calls))
    c, f = fresh(answers={"state_docs.py": (0, "pushed handoff/audit-r10-plan at abc\n", "")})
    bj.plan_beat(c)
    gh = [x for x in f.calls if x[:2] == ["gh", "workflow"]]
    res["plan-beat: a state push that landed dispatches the Pages deploy on main, once"] = (
        not files(c) and len(gh) == 1 and gh[0][1:4] == ["workflow", "run", "pages.yml"]
        and arg(gh[0], "--ref") == "main" and arg(gh[0], "--repo") == "o/r")
    c, f = fresh(answers={"state_docs.py": (0, "already current: handoff/audit-r10-plan at abc carries it\n", "")})
    bj.plan_beat(c)
    res["plan-beat null: an already-current state ref dispatches nothing"] = not any(x[:2] == ["gh", "workflow"] for x in f.calls)
    c, f = fresh(answers={"state_docs.py": (0, "pushed handoff/audit-r10-plan at abc\n", ""),
                          "gh": (1, "", "HTTP 403: Resource not accessible\n")})
    bj.plan_beat(c)
    res["plan-beat: a refused Pages dispatch reaches the digest"] = digest(c).startswith(
        "plan-beat: PAGES NOT DISPATCHED rc=1")

    # outside-intake
    c, f = fresh(answers={"outside_intake.py": (0, "", "")})
    bj.outside_intake(c)
    oi = next((x for x in f.calls if any(a.endswith("outside_intake.py") for a in x)), [])
    res["outside-intake null: nothing owed writes nothing"] = not files(c) and f.ran("outside_intake.py") == 1
    res["outside-intake: the instrument is handed the repo, the overlay's since and a cursor under state/"] = (
        arg(oi, "--repo") == "o/r" and arg(oi, "--since") == "2026-11-01T00:00:00Z"
        and (arg(oi, "--cursor") or "").endswith("state/outside-cursor.json") and "list" in oi)
    line = "OUTSIDE #3226 owed=triage pr by=Bankaifan since=2026-11-05T11:36:11Z"
    c, f = fresh(answers={"outside_intake.py": (1, "noise\n" + line + "\n", "")})
    absent = "OUTSIDE #3226" not in digest(c)
    bj.outside_intake(c)
    res["outside-intake: each OUTSIDE line reaches the digest, nothing else"] = (
        absent and digest(c).splitlines() == ["OUTSIDE #3226 owed=triage pr by=Bankaifan since=<t>"])
    c, f = fresh(answers={"outside_intake.py": (2, "outside-intake: UNREADABLE Unreadable: gh api rc=1\n", "")})
    bj.outside_intake(c)
    res["outside-intake: rc 2 is UNREADABLE, never clean"] = digest(c).startswith("outside-intake: UNREADABLE")

    # plan-beat hands the train log on to state_docs (the page's skips); none leaves the flag out
    c, f = fresh()
    bj.plan_beat(c)
    sd = next((x for x in f.calls if any(a.endswith("state_docs.py") for a in x)), [])
    c0, f0 = fresh(overlay={k: v for k, v in json.loads((c.state / "sweep-overlay.json").read_text()).items()
                            if k != "train_log"})
    bj.plan_beat(c0)
    sd0 = next((x for x in f0.calls if any(a.endswith("state_docs.py") for a in x)), [])
    res["plan-beat: state_docs is handed the overlay's train_log (null: none leaves the flag out)"] = (
        arg(sd, "--train-log") == str(c.state / "train.log") and sd0 and "--train-log" not in sd0)

    # bottleneck: the live merge-wait value survives the digest's norm() (the a7 row's "the digest
    # line equals the live value"), driven by bottleneck_check's own line, never a copy of it
    import bottleneck_check as bk
    live = bk.judge(bk._fixture(merge_wait=(([{"pr": 1, "hours": 4.2}] * 3, 0), "")))
    c, f = fresh(answers={"bottleneck_check.py": (0, "\n".join(live) + "\n", "")})
    bj.bottleneck(c)
    res["bottleneck: a merge-wait line keeps its live hours through the digest"] = (
        len(live) == 1 and "merge-wait 4.2 hours median" in digest(c))
    c, f = fresh(answers={"bottleneck_check.py": (0, "", "")})
    bj.bottleneck(c)
    bc = next((x for x in f.calls if any(a.endswith("bottleneck_check.py") for a in x)), [])
    res["bottleneck null: no breach writes nothing"] = not files(c) and f.ran("bottleneck_check.py") == 1
    res["bottleneck: the checker is handed the checkout, train_log, the plan's slot cap and a memory under state/"] = (
        arg(bc, "--checkout") == str(c.repo) and arg(bc, "--train-log") == str(c.state / "train.log")
        and arg(bc, "--wip-cap") == "10" and (arg(bc, "--memory") or "").endswith("state/bottleneck.json"))
    trip = "BOTTLENECK: wip 20 in-progress vs cap 20 -- dispatch no new group; move review and merge work first"
    blind = "BOTTLENECK-UNREADABLE: skip-share -- the train log holds no BATCH line"
    c, f = fresh(answers={"bottleneck_check.py": (0, "noise\n" + trip + "\n" + blind + "\n", "")})
    absent = "BOTTLENECK" not in digest(c)
    bj.bottleneck(c)
    res["bottleneck: each BOTTLENECK and BOTTLENECK-UNREADABLE line reaches the digest, nothing else"] = (
        absent and digest(c).splitlines() == [trip, blind] and bj.read(c.digest / "new.txt").splitlines() == [trip, blind])
    c, f = fresh(answers={"bottleneck_check.py": (1, "", "Traceback\nKeyError: 'slots'\n")})
    bj.bottleneck(c)
    res["bottleneck: a failed check is UNREADABLE, never clean"] = digest(c).startswith(
        "bottleneck: UNREADABLE rc=1: KeyError")
    c, f = fresh(overlay={"repo": "o/r", "plan_slots": 10}, answers={"bottleneck_check.py": (0, trip + "\n", "")})
    bj.bottleneck(c)
    res["bottleneck: an overlay without train_log is UNREADABLE and runs nothing"] = (
        digest(c) == "bottleneck: UNREADABLE overlay lacks train_log\n" and f.ran("bottleneck_check.py") == 0)

    # scorecard
    sc_out = "A_gate 1\nK 2\n"
    c, f = fresh(answers={"scorecard.py": (0, sc_out, "")})
    bj.scorecard(c)
    sc = next((x for x in f.calls if any(a.endswith("scorecard.py") for a in x)), [])
    res["scorecard null: a clean report leaves the digest empty and writes scorecard.txt"] = (
        not digest(c) and f.ran("scorecard.py") == 1 and bj.read(c.state / "beatd" / "scorecard.txt") == sc_out)
    res["scorecard: the instrument is handed report, its dir under state/, the train_log and the checkout"] = (
        "report" in sc and arg(sc, "--dir") == str(c.state / "scorecard")
        and arg(sc, "--train-log") == str(c.state / "train.log") and arg(sc, "--repo") == str(c.repo)
        and "--sweep-record" not in sc)
    ov = json.loads((c.state / "sweep-overlay.json").read_text())
    c, f = fresh(overlay={**ov, "sweep_record": "/x/rec.json"}, answers={"scorecard.py": (0, sc_out, "")})
    bj.scorecard(c)
    sc = next((x for x in f.calls if any(a.endswith("scorecard.py") for a in x)), [])
    res["scorecard: an overlay's sweep_record is handed on (null: none leaves the flag out)"] = (
        arg(sc, "--sweep-record") == "/x/rec.json")
    c, f = fresh(answers={"scorecard.py": (1, sc_out, "Traceback\nKeyError: 'x'\n")})
    bj.scorecard(c)
    res["scorecard: a failed instrument is UNREADABLE, never written"] = (
        digest(c) == "scorecard: UNREADABLE rc=1: KeyError: 'x'\n" and not (c.state / "beatd" / "scorecard.txt").exists())
    c, f = fresh(overlay={"repo": "o/r", "plan_slots": 10}, answers={"scorecard.py": (0, sc_out, "")})
    bj.scorecard(c)
    res["scorecard: an overlay without train_log is UNREADABLE and runs nothing"] = (
        digest(c) == "scorecard: UNREADABLE overlay lacks train_log\n" and f.ran("scorecard.py") == 0)
    c, f = fresh(answers={"scorecard.py": (0, sc_out, "")})
    bj.scorecard(c)
    pr = next((x for x in f.calls if any(a.endswith("round_metrics.py") for a in x)), [])
    tl = next((x for x in f.calls if any(a.endswith("token_ledger.py") for a in x)), [])
    res["scorecard: the token ledger runs first, into the producer's dir, reading the checkout's project dir"] = (
        f.calls and f.calls[0] == tl and "collect" in tl and arg(tl, "--out") == str(c.state / "scorecard" / "tokens.tsv")
        and arg(tl, "--projects") == bj.claude_projects(c)[0])
    res["scorecard: the default project dir is the client's name for the checkout, every non-alphanumeric a `-`"] = (
        bj.claude_projects(type("C", (), {"overlay": {}, "repo": Path("/srv/ck/heat_pump.x")})())
        == [str(Path.home() / ".claude" / "projects" / "-srv-ck-heat-pump-x")])
    res["scorecard: the producer runs next, handed produce, the dir, the checkout and the overlay's repo"] = (
        f.calls[1:2] == [pr] and "produce" in pr and arg(pr, "--dir") == str(c.state / "scorecard")
        and arg(pr, "--repo") == str(c.repo) and arg(pr, "--gh-repo") == "o/r")
    c, f = fresh(overlay={"repo": "o/r", "train_log": "/x/t.log", "claude_projects": ["/p/a", "/p/b"]},
                 answers={"token_ledger.py": (2, "", "token_ledger: refused: no project directory: /p/a\n"),
                          "scorecard.py": (0, sc_out, "")})
    bj.scorecard(c)
    tl = next((x for x in f.calls if any(a.endswith("token_ledger.py") for a in x)), [])
    res["scorecard: the overlay's claude_projects are each handed on; a failed ledger is UNREADABLE and the report "
        "still runs (its tokens line prints unread)"] = (
        [tl[i + 1] for i, a in enumerate(tl) if a == "--projects"] == ["/p/a", "/p/b"]
        and digest(c) == "scorecard: UNREADABLE token_ledger rc=2: token_ledger: refused: no project directory: /p/a\n"
        and (c.state / "beatd" / "scorecard.txt").exists())
    c, f = fresh(answers={"round_metrics.py": (1, "", "Traceback\nApiError: 502\n"), "scorecard.py": (0, sc_out, "")})
    bj.scorecard(c)
    res["scorecard: a failed producer is UNREADABLE and the report does not run on stale inputs"] = (
        digest(c) == "scorecard: UNREADABLE produce rc=1: ApiError: 502\n" and f.ran("scorecard.py") == 0
        and not (c.state / "beatd" / "scorecard.txt").exists())

    # ci-attempt: the #3287 window (dev/audit/rca/R10-RCA-SWEEP-SETTLE-LOOP.md: PR #3319's code run
    # 42469369199 reached attempt 44 and its edit run 42469369682 alternated with it)
    loop = "42469369199 44 fix/r10-x 3319\n42469369682 43 fix/r10-x 3319\n42469300000 1 main \n"
    c, f = fresh(answers={"gh": (0, loop, "")})
    bj.ci_attempt(c)
    res["ci-attempt: the #3287 window fires once per looping run, naming it and its pull request"] = (
        digest(c) == "CI-ATTEMPT: run 42469369199 at attempt >= 20 on fix/r10-x (#3319)\n"
                     "CI-ATTEMPT: run 42469369682 at attempt >= 20 on fix/r10-x (#3319)\n"
        and len(f.calls) == 1 and "repos/o/r/actions/workflows/ci.yml/runs?per_page=100" in f.calls[0])
    c, _ = fresh(answers={"gh": (0, "1 1 main \n2 19 fix/y 7\n", "")})
    bj.ci_attempt(c)
    res["ci-attempt null: runs at attempt 1 and 19 are silent"] = not digest(c)
    c, _ = fresh(answers={"gh": (0, "3 20 main \n", "")})
    bj.ci_attempt(c)
    res["ci-attempt: attempt 20 exactly fires; a run with no pull request says so"] = (
        digest(c) == "CI-ATTEMPT: run 3 at attempt >= 20 on main (no pull request)\n")
    c, _ = fresh(answers={"gh": (1, "", "boom")})
    bj.ci_attempt(c)
    res["ci-attempt: an unreadable API is UNREADABLE"] = digest(c) == "ci-attempt: UNREADABLE gh rc=1\n"
    c, f = fresh(overlay={"train_log": "/x"}, answers={"gh": (0, loop, "")})
    bj.ci_attempt(c)
    res["ci-attempt: an overlay without repo is UNREADABLE and calls no API"] = (
        digest(c) == "ci-attempt: UNREADABLE overlay lacks repo\n" and not f.calls)

    # selftest-absorb: the RCA's runs (P-R11-SELFTEST-ABSORB) as the instrument prints them
    owed_out = "SELFTEST-ABSORB OWED 738 read(s), 7 step(s) at a8efe1d1c2aa from run(s) 44922703115; table /w/t.json\n"
    c, f = fresh(answers={"selftest_absorb.py": (1, owed_out, "")})
    absent = not digest(c)
    bj.selftest_absorb(c)
    sa = next((x for x in f.calls if any(a.endswith("selftest_absorb.py") for a in x)), [])
    res["selftest-absorb: the defect run is one OWED line naming the reads, steps and standing ref, no tip"] = (
        absent and digest(c) == "OWED selftest-absorb 738 read(s) 7 step(s) on handoff/selftest-absorb\n"
        and bj.read(c.digest / "new.txt") == digest(c))
    res["selftest-absorb: the instrument is handed beat, never --push (the workflow is the one pusher), the "
        "checkout, the overlay's repo and a state work dir"] = (
        sa[3:] == ["beat", "--repo-dir", str(c.repo), "--repo", "o/r", "--work",
                   str(c.digest / "state" / "selftest-absorb")])
    s1 = files(c)
    bj.selftest_absorb(c)
    res["selftest-absorb: the same owed reads at a newer tip are no new byte"] = files(c) == s1
    c, f = fresh(answers={"selftest_absorb.py": (0, "SELFTEST-ABSORB CLEAN at 107988b792aa (run 44379511133): x\n", "")})
    bj.selftest_absorb(c)
    res["selftest-absorb null: a clean main (green run 44379511133) writes no byte"] = not files(c)
    c, f = fresh(answers={"selftest_absorb.py": (4, "SELFTEST-ABSORB RECORD-OWED drift red in run(s) 1 and absorb at "
                                                    "aaaaaaaaaaaa adds no read (2 refusal(s) remain): x\n", "")})
    bj.selftest_absorb(c)
    res["selftest-absorb: a refusal absorb cannot repair is RECORD-OWED, in the board family"] = (
        digest(c).startswith("RECORD-OWED: selftest-absorb ") and bj.FAMILY.match(digest(c)) is not None)
    c, f = fresh(answers={"selftest_absorb.py": (2, "SELFTEST-ABSORB UNREADABLE gh api actions/runs rc=1: 502\n", "")})
    bj.selftest_absorb(c)
    res["selftest-absorb: an unreadable pass is UNREADABLE with its reason, never clean"] = (
        digest(c) == "selftest-absorb: UNREADABLE gh api actions/runs rc=1: 502\n")
    c, f = fresh(answers={"selftest_absorb.py": (1, "", "Traceback\nKeyError: 'x'\n")})
    bj.selftest_absorb(c)
    res["selftest-absorb: a crash (rc 1, no OWED line) is UNREADABLE, never an OWED line"] = (
        digest(c) == "selftest-absorb: UNREADABLE rc=1: KeyError: 'x'\n")
    c, f = fresh(overlay={"train_log": "/x"}, answers={"selftest_absorb.py": (1, owed_out, "")})
    bj.selftest_absorb(c)
    res["selftest-absorb: an overlay without repo is UNREADABLE and runs nothing"] = (
        digest(c) == "selftest-absorb: UNREADABLE overlay lacks repo\n" and f.ran("selftest_absorb.py") == 0)
    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "selftest-absorb"]
    res["selftest-absorb: the table row runs every 1800 s with no App identity (it pushes nothing) and no class lock"] = (
        len(row) == 1 and row[0]["interval_s"] == 1800 and row[0]["class"] is None
        and row[0]["env_pass"] == ["GH_TOKEN"] and row[0]["argv"][3] == "selftest-absorb")

    # toolchain-promote
    moved = "PROMOTE 2026-11-15T10:00:00Z aaaaaaaaaaaa -> bbbbbbbbbbbb run=7\n"
    hold = ("PROMOTE-HELD 2026-11-15T10:00:00Z aaaaaaaaaaaa: the newest 3 concluded main runs past it read "
            "MACHINERY 9=red, 8=unread, 7=red\n")
    c, f = fresh(answers={"toolchain.py": (0, moved, "")})
    bj.toolchain_promote(c)
    tp = next((x for x in f.calls if any(a.endswith("toolchain.py") for a in x)), [])
    res["toolchain-promote null: a promotion leaves the digest empty and keeps the instrument's answer"] = (
        not digest(c) and f.ran("toolchain.py") == 1 and bj.read(c.state / "beatd" / "toolchain.txt") == moved)
    res["toolchain-promote: the instrument is handed promote, the overlay's repo and the checkout, and no sha"] = (
        tp[3:] == ["promote", "--repo", "o/r", "--dir", str(c.repo)])
    c, f = fresh(answers={"toolchain.py": (3, moved + hold, "")})
    bj.toolchain_promote(c)
    res["toolchain-promote: PROMOTE-HELD is the row's one line, beside a promotion or alone"] = (
        digest(c) == bj.norm(hold) + "\n")
    c, f = fresh(answers={"toolchain.py": (1, "", "toolchain: REFUSED origin/toolchain/stable is absent\n")})
    bj.toolchain_promote(c)
    res["toolchain-promote: a refusal or a failed read reaches the digest with its reason, never clean"] = (
        digest(c) == "toolchain-promote: rc=1: toolchain: REFUSED origin/toolchain/stable is absent\n"
        and not (c.state / "beatd" / "toolchain.txt").exists())
    c, f = fresh(overlay={"plan_slots": 10}, answers={"toolchain.py": (0, moved, "")})
    bj.toolchain_promote(c)
    res["toolchain-promote: an overlay without repo is UNREADABLE and runs nothing"] = (
        digest(c) == "toolchain-promote: UNREADABLE overlay lacks repo\n" and f.ran("toolchain.py") == 0)

    # plan-beat: PLAN MOVED
    def page(text):
        def ans(argv):
            if arg(argv, "--mirror") is None:
                return 0, "", ""
            m = Path(arg(argv, "--mirror"))
            m.mkdir(parents=True, exist_ok=True)
            (m / "PLAN.html").write_text(text["v"])
            return 0, "", ""
        return ans
    text = {"v": "<p>one</p>"}
    c, f = fresh(answers={"state_docs.py": page(text)})
    pre = "PLAN MOVED" not in digest(c)
    bj.plan_beat(c)
    first = digest(c) == f"plan-beat: PLAN MOVED {c.state / 'mirror' / 'PLAN.html'} re-rendered; republish owed\n"
    bj.plan_beat(c)
    same = digest(c) == ""
    text["v"] = "<p>two</p>"
    bj.plan_beat(c)
    res["plan-beat: a changed PLAN.html is PLAN MOVED once; an unchanged one is no line"] = (
        pre and first and same and "PLAN MOVED" in digest(c))
    def page_rc(rc, out, err, text):
        def ans(argv):
            if arg(argv, "--mirror") is None:
                return 0, "", ""
            m = Path(arg(argv, "--mirror"))
            m.mkdir(parents=True, exist_ok=True)
            (m / "PLAN.html").write_text(text)
            return rc, out, err
        return ans
    c, f = fresh(answers={"state_docs.py": page_rc(0, "pushed handoff/audit-r10-plan at abc\n", "", "<p>moved</p>")})
    bj.plan_beat(c)
    gh = [x for x in f.calls if x[:2] == ["gh", "workflow"]]
    res["plan-beat: a moved page whose push landed is PLAN MOVED and still dispatches Pages, once"] = (
        digest(c).startswith("plan-beat: PLAN MOVED") and len(gh) == 1 and gh[0][1:4] == ["workflow", "run", "pages.yml"])
    c, f = fresh(answers={"state_docs.py": page_rc(1, "", "state_docs: PLAN.html UNAVAILABLE: stale plan\n", "<p>x</p>")})
    bj.plan_beat(c)
    res["plan-beat: rc 1 with a re-rendered page is PLAN UNAVAILABLE alone, no PLAN MOVED, no page memory"] = (
        digest(c).startswith("plan-beat: PLAN UNAVAILABLE rc=1") and "PLAN MOVED" not in digest(c)
        and c.memory("plan-page.json", "") == "")
    c, f = fresh()
    bj.plan_beat(c)
    res["plan-beat null: no mirrored page is no PLAN MOVED and no byte"] = not files(c)

    # gantt
    def git_g(argv):
        if "show" in argv:
            return 0, '{"groups": []}', ""
        if "for-each-ref" in argv:
            return 0, f"{SHA['a']}\trefs/gantt/handoff/r10-x\t1800000000\n", ""
        return 0, "", ""
    gov = {"repo": "o/r", "plan_json": "/p.json", "gantt_roster": "handoff/audit-r10-roster:dev/r.json",
           "gantt_acks": "/acks.txt"}
    slip = "GANTT-SLIP IDLE:G1 starts 2026-11-01T09:00Z, nothing working on it -> ack: 2026-11-01T10:00Z IDLE:G1 act"
    c, f = fresh(overlay=gov, answers={"git": git_g, "gh": (0, "[]", ""),
                                       "sweep_gantt.py": (0, "noise\n" + slip + "\n", "")})
    pre = "GANTT-SLIP" not in digest(c)
    bj.gantt(c)
    g = next((a for a in f.calls if any(x.endswith("sweep_gantt.py") for x in a)), [])
    st = c.digest / "state" / "gantt"
    res["gantt: a GANTT-SLIP line reaches the digest, and nothing else sweep_gantt prints"] = (
        pre and digest(c) == bj.norm(slip) + "\n")
    base_record = digest(c)
    stale = "GANTT-ACK-STALE CLOSURE accept carries no value=: not honoured"
    c, f = fresh(overlay=gov, answers={"git": git_g, "gh": (0, "[]", ""),
                                       "sweep_gantt.py": (0, "noise\n" + slip + "\n" + stale + "\n", "")})
    bj.gantt(c)
    res["gantt: a GANTT-ACK-STALE line reaches the digest beside the slip, and nothing else"] = (
        digest(c) == base_record + bj.norm(stale) + "\n")
    res["gantt: sweep_gantt is handed the plan, acks, roster, open PRs, live handoff rows and the fire ledger"] = (
        arg(g, "--plan") == "/p.json" and arg(g, "--acks") == "/acks.txt"
        and bj.read(Path(arg(g, "--roster") or "/x")) == '{"groups": []}'
        and bj.read(Path(arg(g, "--handoff-rows") or "/x")) == f"{SHA['a']}\trefs/heads/handoff/r10-x\t1800000000\n"
        and arg(g, "--open-prs") == str(st / "prs.json") and arg(g, "--fired") == str(st / "fired.txt")
        and arg(g, "--baseline") == str(st / "baseline.json"))
    c, f = fresh(overlay=gov, answers={"git": git_g, "gh": (0, "[]", ""), "sweep_gantt.py": (1, slip, "boom\n")})
    bj.gantt(c)
    res["gantt: a failed sweep_gantt is UNREADABLE, never its partial lines"] = (
        digest(c) == "gantt: UNREADABLE sweep_gantt rc=1: boom\n")
    c, f = fresh(overlay=gov, answers={"git": git_g, "gh": (0, "[]", ""), "sweep_gantt.py": (0, "noise\n", "")})
    bj.gantt(c)
    res["gantt null: no slip writes no digest"] = not (c.digest / "digest.txt").exists()

    def runs_gantt(f):
        return any(any(x.endswith("sweep_gantt.py") for x in a) for a in f.calls)

    def git_with(fetch=(0, "", ""), show=(0, '{"groups": []}', "")):
        """git answering like origin: for-each-ref lists one tip per namespace the fetch named."""
        fetched = []

        def answer(argv):
            if "fetch" in argv:
                fetched.extend(a.split(":", 1)[1] for a in argv if a.startswith("+refs/heads/"))
                return fetch
            if "show" in argv:
                return show
            if "for-each-ref" in argv:
                rows = [f"{SHA['a']}\trefs/gantt/handoff/r10-x\t1800000000",
                        f"{SHA['b']}\trefs/gantt/handoff-wip/r10-y\t1800000000"]
                return 0, "".join(r + "\n" for r in rows
                                  if any(r.split("\t")[1].startswith(d.rstrip("*")) for d in fetched if d.endswith("*"))), ""
            return 0, "", ""
        return answer

    ok_ans = {"gh": (0, "[]", ""), "sweep_gantt.py": (0, "noise\n", "")}
    c, f = fresh(overlay=gov, answers={"git": git_with(), **ok_ans})
    bj.gantt(c)
    null_ok = runs_gantt(f) and not (c.digest / "digest.txt").exists()
    c, f = fresh(overlay=gov, answers={"git": git_with(), **ok_ans, "gh": (1, "", "gh: auth\n")})
    pre = "gh pr list" not in digest(c)
    bj.gantt(c)
    res["gantt: a failed gh pr list is UNREADABLE and runs no sweep_gantt (null: rc 0 runs it)"] = (
        null_ok and pre and digest(c) == "gantt: UNREADABLE gh pr list rc=1\n" and not runs_gantt(f))
    c, f = fresh(overlay=gov, answers={"git": git_with(show=(128, "", "fatal: bad ref\n")), **ok_ans})
    pre = "UNREADABLE roster" not in digest(c)
    bj.gantt(c)
    res["gantt: a failed roster git show is UNREADABLE and runs no sweep_gantt (null: rc 0 runs it)"] = (
        null_ok and pre and digest(c) == "gantt: UNREADABLE roster handoff/audit-r10-roster:dev/r.json rc=128\n"
        and not runs_gantt(f))
    c, f = fresh(overlay=gov, answers={"git": git_with(fetch=(1, "", "fatal: unable to access\n")), **ok_ans})
    pre = "UNREADABLE fetch" not in digest(c)
    bj.gantt(c)
    res["gantt: a failed fetch is UNREADABLE, never the stale refs/gantt/ roster (null: rc 0 runs it)"] = (
        null_ok and pre and digest(c) == "gantt: UNREADABLE fetch rc=1: fatal: unable to access\n"
        and not runs_gantt(f) and not any("show" in a for a in f.calls))
    c, f = fresh(overlay=gov, answers={"git": git_with(), **ok_ans})
    rows = c.digest / "state" / "gantt" / "handoff-rows.tsv"
    pre = not rows.exists()
    bj.gantt(c)
    res["gantt: a handoff-wip tip is fetched and reaches sweep_gantt beside the handoff tip"] = (
        pre and bj.read(rows) == f"{SHA['a']}\trefs/heads/handoff/r10-x\t1800000000\n"
                                f"{SHA['b']}\trefs/heads/handoff-wip/r10-y\t1800000000\n")
    led = root / "fired.ledger"
    led.write_text("2026-11-01T09:00Z fire r10-x fixer\n")
    c, f = fresh(overlay=dict(gov, fire_ledger=str(led)), answers={"git": git_with(), **ok_ans})
    fired = c.digest / "state" / "gantt" / "fired.txt"
    bj.gantt(c)
    c0, _ = fresh(overlay=gov, answers={"git": git_with(), **ok_ans})
    bj.gantt(c0)
    res["gantt: the fire ledger is copied whole for sweep_gantt (null: no fire_ledger copies nothing)"] = (
        bj.read(fired) == "2026-11-01T09:00Z fire r10-x fixer\n"
        and (c0.digest / "state" / "gantt" / "fired.txt").exists()
        and bj.read(c0.digest / "state" / "gantt" / "fired.txt") == "")

    # every overlay key a row reads is a declared sweep placeholder (#3267: the sweep and its rows fed from one overlay)
    src = Path(bj.__file__).read_text()
    template = (HERE / "sweep_template.md").read_text()
    read_keys, unresolved = overlay_keys(src)
    res["census: every overlay key beat_jobs.py reads is declared in sweep_template.md's Placeholders"] = (
        len(read_keys) > 0 and not unresolved and undeclared(read_keys, template) == [])
    cut = "\n".join(ln for ln in template.splitlines() if not ln.startswith("| `gantt_roster` |"))
    res["census null: the template without its gantt_roster row is reported missing exactly gantt_roster"] = (
        cut != template and undeclared(read_keys, cut) == ["gantt_roster"])
    res["census null: an overlay read by a computed key is unresolved, never skipped"] = (
        overlay_keys("def f(ctx, k):\n    return ctx.overlay.get(k)\n")[1] != [])

    # verdict-audit
    unheld = "UNHELD #12 no verdict ever: owed a first reviewer once the gate is green (x)"
    c, f = fresh(overlay={"repo": "o/r", "fire_ledger": "/fired", "unheld_skip": "/skip"},
                 answers={"verdict_audit.py": (0, "note\n" + unheld + "\n", "")})
    pre = "UNHELD" not in digest(c)
    bj.verdict_audit(c)
    v = (f.calls or [[]])[0]
    res["verdict-audit: an UNHELD line reaches the digest, and the repo, ledger and skip file are handed on"] = (
        pre and digest(c) == unheld + "\n" and arg(v, "--repo") == "o/r" and arg(v, "--fired") == "/fired"
        and arg(v, "--skip") == "/skip" and "--train-glob" not in v)
    c, f = fresh(answers={"verdict_audit.py": (1, unheld, "Traceback: gh\n")})
    bj.verdict_audit(c)
    res["verdict-audit: a failed run is UNREADABLE, never its partial lines"] = (
        digest(c) == "verdict-audit: UNREADABLE rc=1: Traceback: gh\n")
    c, f = fresh(answers={"verdict_audit.py": (0, "note\n", "")})
    bj.verdict_audit(c)
    res["verdict-audit null: nothing unheld writes no byte"] = not files(c)

    # cp-owed
    cpl = "CP-OWED DESIGN-REVIEW-OWED R11-X 64m past its 10m grace [OUTSIDE] -- design/R11-X at abc has no design review"
    c, f = fresh(overlay={"repo": "o/r", "fire_ledger": "/fired"},
                 answers={"owed_watch.py": (0, "note\n" + cpl + "\n", "")})
    pre = "CP-OWED" not in digest(c)
    bj.cp_owed(c)
    v = (f.calls or [[]])[0]
    res["cp-owed: a CP-OWED line reaches the digest, and the repo, ledger and checkout are handed on"] = (
        pre and digest(c) == bj.norm(cpl) + "\n" and "cp-owed" in v and arg(v, "--repo") == "o/r"
        and arg(v, "--fired") == "/fired" and arg(v, "--checkout") == str(root))
    c, f = fresh(overlay={"repo": "o/r", "fire_ledger": "/fired"},
                 answers={"owed_watch.py": (2, cpl + "\ncp-owed: UNREADABLE critical path: not JSON\n", "")})
    bj.cp_owed(c)
    res["cp-owed: rc 2 is its UNREADABLE line, never its partial lines"] = (
        digest(c) == "cp-owed: UNREADABLE critical path: not JSON\n")
    c, f = fresh(overlay={"repo": "o/r"})
    bj.cp_owed(c)
    res["cp-owed: an overlay with no fire_ledger is UNREADABLE and runs nothing"] = (
        digest(c) == "cp-owed: UNREADABLE overlay lacks fire_ledger\n" and f.ran("owed_watch.py") == 0)
    c, f = fresh(overlay={"repo": "o/r", "fire_ledger": "/fired"}, answers={"owed_watch.py": (0, "note\n", "")})
    bj.cp_owed(c)
    res["cp-owed null: nothing owed writes no byte"] = not files(c) and f.ran("owed_watch.py") == 1
    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "cp-owed"]
    res["cp-owed: the table row runs every 300 s, under the shortest grace, and takes no class lock"] = (
        len(row) == 1 and row[0]["interval_s"] <= 300 and row[0]["class"] is None)

    # churn
    ch = "CHURN-CP #3907 9a1622a9 ep=1 score=45 MAIN-ABSORB RR,LV B72=1 B24=0 H72=13 RR=3 LV=909299b6 hold-owed"
    clr = "CHURN-CLEAR #4067 ae663b90 ep=2"
    c, f = fresh(overlay={"repo": "o/r"},
                 answers={"churn_guard.py": (0, f"LEVEL {ch}\n{ch}\n{clr}\nnote\n", "")})
    pre = "CHURN" not in digest(c)
    bj.churn(c)
    v = (f.calls or [[]])[0]
    ev = [ln.split(" ", 1)[-1] for ln in bj.read(c.digest / "events.txt").splitlines()]
    res["churn: the LEVEL lines are the row's level, the repo, checkout and memory are handed on"] = (
        pre and digest(c) == ch + "\n" and "scan" in v and arg(v, "--repo") == "o/r"
        and arg(v, "--checkout") == str(root) and arg(v, "--memory") == str(c.digest / "state" / "churn.json"))
    res["churn: each transition line reaches events.txt, a LEVEL line does not"] = ev == [ch, clr]
    bj.churn(c)
    res["churn: a re-printed transition is one events line"] = (
        [ln.split(" ", 1)[-1] for ln in bj.read(c.digest / "events.txt").splitlines()] == [ch, clr])
    c, f = fresh(overlay={"repo": "o/r"},
                 answers={"churn_guard.py": (2, f"LEVEL {ch}\n{ch}\nchurn: UNREADABLE fetch: refused\n", "")})
    bj.churn(c)
    res["churn: rc 2 is its UNREADABLE line alone: no level line, no event"] = (
        digest(c) == "churn: UNREADABLE fetch: refused\n" and not (c.digest / "events.txt").exists())
    c, f = fresh(overlay={"seat_ledger": "/l"})
    bj.churn(c)
    res["churn: an overlay with no repo is UNREADABLE and runs nothing"] = (
        digest(c) == "churn: UNREADABLE overlay lacks repo\n" and f.ran("churn_guard.py") == 0)
    c, f = fresh(overlay={"repo": "o/r"}, answers={"churn_guard.py": (0, "", "")})
    bj.churn(c)
    res["churn null: nothing flagged writes no byte"] = not files(c) and f.ran("churn_guard.py") == 1
    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "churn"]
    res["churn: the table row runs every 900 s with GH_TOKEN and takes no class lock"] = (
        len(row) == 1 and row[0]["interval_s"] == 900 and row[0]["class"] is None
        and row[0]["env_pass"] == ["GH_TOKEN"] and row[0]["argv"][3] == "churn")
    table = {j["argv"][3] for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"]
             if "tools/audit/seat/beat_jobs.py" in j["argv"]}
    res["every ROWS entry has its beatd.jobs.json row, and every beat_jobs.py row is in ROWS"] = (
        table == set(bj.ROWS) and set(bj.RUN) == set(bj.ROWS))

    # pulse
    ok = "PULSE opener ok fine\npulse: 1 arms, 0 stopped, 0 unreadable at 2026-11-01T09:00:00Z\n"
    c, f = fresh(answers={"pulse.py": (0, ok, "")})
    bj.pulse(c)
    res["pulse null: nothing stopped writes no digest, but the pulse file"] = (
        set(files(c)) == set() and (c.state / "beatd" / "pulse.txt").read_text() == ok
        and "--seat-queue" in f.calls[0])
    stop = "PULSE verdict STOPPED seat merge: 1 verdict(s)\n" + ok
    c, _ = fresh(answers={"pulse.py": (1, stop, "")})
    bj.pulse(c)
    res["pulse: a STOPPED line reaches the digest"] = digest(c) == "PULSE verdict STOPPED seat merge: 1 verdict(s)\n"

    c, f = fresh(answers={"pulse.py": (3, ok, "")})
    bj.pulse(c)
    res["pulse: an rc outside 0-2 is UNREADABLE, whatever it printed"] = digest(c).startswith("pulse: UNREADABLE rc=3")
    c, f = fresh(overlay={"repo": "o/r", "seat_alives": ["merge=/x/alive"]}, answers={"pulse.py": (0, ok, "")})
    bj.pulse(c)
    a = f.calls[0]
    c, f = fresh(overlay={"repo": "o/r", "launch_ledger": "/x/launches.tsv"}, answers={"pulse.py": (0, ok, "")})
    bj.pulse(c)
    res["pulse: launch_ledger is a --launch-ledger argument"] = arg(f.calls[0], "--launch-ledger") == "/x/launches.tsv"
    res["pulse: each seat_alives entry is a --seat-alive argument"] = arg(a, "--seat-alive") == "merge=/x/alive"

    # cancel-sweep
    summ = "CANCEL-SWEEP: cancelled 1, kept 2 (live head), skipped 0 (bot head / not a PR), ghosts 0\n"
    c, _ = fresh(answers={"cancel_superseded.py": (0, "cancel_superseded: cancelled 9\n" + summ, "")})
    bj.cancel_sweep(c)
    res["cancel-sweep null: a clean sweep writes nothing"] = not files(c)
    c, _ = fresh(answers={"cancel_superseded.py": (0, "cancel_superseded: could not cancel 9\n" + summ, "")})
    bj.cancel_sweep(c)
    res["cancel-sweep: a failure reaches the digest"] = digest(c) == "cancel_superseded: could not cancel 9\n"

    c, _ = fresh(answers={"cancel_superseded.py": (0, "cancel_superseded: run list truncated at 1000\n" + summ, "")})
    bj.cancel_sweep(c)
    res["cancel-sweep: a truncated listing reaches the digest"] = (
        digest(c) == "cancel_superseded: run list truncated at 1000\n")

    c, f = fresh(answers={"cancel_superseded.py": (1, "", "boom\n")})
    bj.cancel_sweep(c)
    a = f.calls[0]
    res["cancel-sweep: a non-zero exit is a line, never silence, and gets --repo"] = (
        digest(c) == "cancel-sweep: rc=1: boom\n" and arg(a, "--repo") == "o/r")
    c, f = fresh(overlay={"repo": "o/r", "train_state": "/st/train"},
                 answers={"cancel_superseded.py": (0, summ, "")})
    bj.cancel_sweep(c)
    c2, f2 = fresh(answers={"cancel_superseded.py": (0, summ, "")})
    bj.cancel_sweep(c2)
    res["cancel-sweep: the overlay's train_state is passed as --train-state with --priority; none without it"] = (
        arg(f.calls[0], "--train-state") == "/st/train" and "--priority" in f.calls[0]
        and len(f2.calls) == 1 and "--train-state" not in f2.calls[0] and not files(c) and not files(c2))

    # loop-cwd: a real child process per arm; lsof and pgrep are the real edges
    def loop_arm(act):
        import shutil as _sh
        import signal as _sg
        import uuid as _uu
        tag = "loopcwd-" + _uu.uuid4().hex
        wd = root / ("lc-" + tag)
        wd.mkdir()
        kid = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)", tag], cwd=wd)
        try:
            for _ in range(100):  # the child's argv is visible once it has exec'd
                if subprocess.run(["pgrep", "-f", tag], capture_output=True).stdout.split():
                    break
                time.sleep(0.05)
            act(wd)
            c, _ = fresh(overlay={"loop_cwd_patterns": [tag]})
            c = bj.Ctx(c.state, root, run=bj.sh)
            bj.loop_cwd(c)
            return digest(c), tag, kid.pid
        finally:
            kid.send_signal(_sg.SIGKILL)
            kid.wait()
            _sh.rmtree(wd, ignore_errors=True)

    d, tag, pid = loop_arm(lambda wd: None)
    res["loop-cwd null: a loop whose directory is live writes nothing"] = d == ""
    d, tag, pid = loop_arm(lambda wd: shutil.rmtree(wd))
    res["loop-cwd: a removed directory writes DEAD"] = d == f"DEAD {tag} pid={pid} cwd gone\n"
    d, tag, pid = loop_arm(lambda wd: (shutil.rmtree(wd), wd.mkdir()))
    res["loop-cwd: a directory recreated at the same path writes DEAD"] = d == f"DEAD {tag} pid={pid} cwd gone\n"
    c, f = fresh(overlay={"repo": "o/r"})
    bj.loop_cwd(c)
    res["loop-cwd: a lacking overlay key prints UNREADABLE"] = digest(c) == "loop-cwd: UNREADABLE overlay lacks loop_cwd_patterns\n"
    c, f = fresh(overlay={"loop_cwd_patterns": ["x"]}, answers={"pgrep": (0, "4242\n", ""), "lsof": (0, "", "")})
    bj.loop_cwd(c)
    res["loop-cwd: an lsof that returns nothing is UNREADABLE, never DEAD"] = (
        digest(c) == "loop-cwd: UNREADABLE x pid=4242 lsof returned no cwd\n")
    c, f = fresh(overlay={"loop_cwd_patterns": ["x"]}, answers={"pgrep": (1, "", "")})
    bj.loop_cwd(c)
    res["loop-cwd null: a process absent from pgrep is no line"] = not files(c)

    # disk
    c, f = fresh(free=lambda: 50.0)
    bj.disk(c)
    res["disk null: above the floor runs no collection"] = not files(c) and not f.calls
    frees = iter([5.0, 30.0])
    c, f = fresh(free=lambda: next(frees))
    bj.disk(c)
    res["disk: a collection that frees enough writes nothing"] = not files(c) and f.ran("worktree_gc.sh") == 1
    c, _ = fresh(free=lambda: 5.0)
    bj.disk(c)
    res["disk: still under the floor after collection is a line"] = digest(c).startswith("disk: 5 GiB free")

    # opener
    out = ("START r10-a 0123abcd R10-A pid=4\nSKIP r10-b 0123abcd seen\n"
           "OWED 2026-11-01T09:00:00Z open-refused r10-c 0123abcd rc=1 REFUSE title\n"
           "STUCK r10-d 0123abcd 3 tries\n")
    c, f = fresh(answers={"open_driver.py": (0, out, "")})
    pre = "open-refused" not in digest(c)
    bj.opener(c)
    jobs = bj.read(c.digest / "jobs" / "opener")
    ev = bj.read(c.digest / "events.txt")
    res["opener: an open-refused line lands in jobs/opener, a STUCK line in events.txt too"] = (
        pre and jobs == "OWED <t> open-refused r10-c 0123abcd rc=1 REFUSE title\nSTUCK r10-d 0123abcd 3 tries\n"
        and ev.endswith(" STUCK r10-d 0123abcd 3 tries\n") and ev.count("\n") == 1
        and "--board" in f.calls[0])
    bj.opener(c)
    res["opener: a STUCK line re-printed is not a second event"] = bj.read(c.digest / "events.txt") == ev
    for word, row in (("NEEDS-TITLE", "NEEDS-TITLE r10-e 0123abcd no title line"),
                      ("STARVED", "STARVED r10-f 0123abcd no slot for 3 passes")):
        c, _ = fresh(answers={"open_driver.py": (0, "START r10-a 0123abcd R10-A pid=4\n" + row + "\n", "")})
        bj.opener(c)
        res[f"opener: a {word} line lands in jobs/opener, and is no event"] = (
            digest(c) == row + "\n" and not (c.digest / "events.txt").exists())
    c, _ = fresh(answers={"open_driver.py": (0, "START r10-a 0123abcd R10-A pid=4\n", "")})
    bj.opener(c)
    res["opener null: a pass that only starts writes nothing"] = not files(c)

    c, _ = fresh(answers={"open_driver.py": (1, "", "kaboom\n")})
    bj.opener(c)
    res["opener: a non-zero exit is a line, never silence"] = digest(c) == "opener: open_driver rc=1: kaboom\n"
    a = fresh(answers={"open_driver.py": (0, "", "")})
    bj.opener(a[0])
    b = a[1].calls[0]
    res["opener: open_driver is handed the board"] = arg(b, "--board") == str(a[0].board)

    # head-watch
    heads = {"v": f"12 {SHA['a']}\n13 {SHA['b']}\n"}
    c, _ = fresh(answers={"gh": lambda a: (0, heads["v"], "")})
    bj.head_watch(c)
    first = not (c.digest / "events.txt").exists() and (c.digest / "heads.tsv").exists()
    before = files(c)
    bj.head_watch(c)
    still = files(c) == before
    heads["v"] = f"12 {SHA['c']}\n13 {SHA['b']}\n"
    bj.head_watch(c)
    ev = bj.read(c.digest / "events.txt").splitlines()
    res["head-watch: a head move writes one line to events.txt and events.tsv stays absent"] = (
        first and still and len(ev) == 1 and ev[0].endswith(f"HEAD-MOVED #12 {SHA['a'][:12]} {SHA['c'][:12]}")
        and not (c.state / "events.tsv").exists())
    c, _ = fresh(answers={"gh": lambda a: (0, heads["v"], "")})
    for h in "abab":
        heads["v"] = f"12 {SHA[h]}\n" if h in SHA else ""
        bj.head_watch(c)
        c.now += 120
    res["head-watch: a head returning to an old sha is still a move (A->B->A->B is three events)"] = (
        len(bj.read(c.digest / "events.txt").splitlines()) == 3)
    c, _ = fresh(answers={"gh": lambda a: (0, heads["v"], "")})
    heads["v"] = f"12 {SHA['a']}\n13 {SHA['b']}\n"
    bj.head_watch(c)
    heads["v"] = f"13 {SHA['b']}\n"
    bj.head_watch(c)
    res["head-watch: a closed pull request leaves heads.tsv"] = (
        bj.read(c.digest / "heads.tsv") == f"13\t{SHA['b']}\n")
    c, _ = fresh(answers={"gh": (1, "", "boom")})
    bj.head_watch(c)
    res["head-watch: an unreadable API is UNREADABLE"] = digest(c) == "head-watch: UNREADABLE gh rc=1\n"

    # audit-dispatch
    trip = ("GUARDRAIL {a} last 20 PRs (first verdict 10-20T01:00Z..11-01T02:00Z): incidence 0/20; "
            "P(X<=0|20,0.28) = 0.0007 -> would-trip: audit the last reviews with a planted defect (report-only)")
    okl = "GUARDRAIL cloud last 20 PRs (first verdict 10-20T01:00Z..11-01T02:00Z): incidence 7/20; P(X<=7|20,0.28) = 0.7 -> ok (report-only)"
    insuf = "GUARDRAIL local insufficient: 19 reviewed PRs < N=20"
    tail = "GUARDRAIL unclassified block words (neither real nor taught): a, b"
    rs = {"text": "\n".join([trip.format(a="all"), okl, insuf, tail]) + "\n"}
    c, f = fresh(answers={"review_strength.py": lambda a: (0, rs["text"], "")})
    pre = "planted-defect-audit" not in digest(c)
    bj.audit_dispatch(c)
    res["audit-dispatch: a would-trip arm gives one DISPATCH line keyed arm and cut; ok and insufficient give none"] = (
        pre and digest(c) == "DISPATCH: planted-defect-audit arm=all cut=10-20T01:00Z..11-01T02:00Z\n"
        and "--guardrail" in f.calls[0] and "--fetch" in f.calls[0])
    stamp = files(c).get("new.stamp")
    before = files(c)
    bj.audit_dispatch(c)
    res["audit-dispatch null: a repeat of the same arm line dispatches nothing and writes no byte"] = (
        files(c) == before and files(c).get("new.stamp") == stamp)
    slid = trip.format(a="all").replace("11-01T02", "11-02T02")
    rs["text"] = "\n".join([slid, trip.format(a="local"), okl, tail]) + "\n"
    bj.audit_dispatch(c)
    res["audit-dispatch: a second arm dispatches; the still-tripped arm at a slid cut gives none"] = (
        digest(c).splitlines() == ["DISPATCH: planted-defect-audit arm=all cut=10-20T01:00Z..11-01T02:00Z",
                                   "DISPATCH: planted-defect-audit arm=local cut=10-20T01:00Z..11-01T02:00Z"])
    rs["text"] = "\n".join([okl.replace("cloud", "all"), trip.format(a="local"), tail]) + "\n"
    bj.audit_dispatch(c)
    rs["text"] = "\n".join([slid, tail]) + "\n"
    bj.audit_dispatch(c)
    res["audit-dispatch null: a trip that clears and trips again dispatches again"] = (
        digest(c).splitlines()[-1] == "DISPATCH: planted-defect-audit arm=all cut=10-20T01:00Z..11-02T02:00Z")
    rs["text"] = "\n".join([okl, insuf, tail]) + "\n"
    c, _ = fresh(answers={"review_strength.py": lambda a: (0, rs["text"], "")})
    bj.audit_dispatch(c)
    res["audit-dispatch null: only ok and insufficient arm lines write no job, no digest, no memory"] = (
        not digest(c) and not (c.digest / "jobs" / "audit-dispatch").exists()
        and not (c.digest / "state" / "audit-dispatch.json").exists())
    fail = {"v": (2, trip.format(a="all") + "\n", "boom")}
    c, _ = fresh(answers={"review_strength.py": lambda a: fail["v"]})
    bj.audit_dispatch(c)
    res["audit-dispatch: a failed run is UNREADABLE, never a dispatch"] = (
        digest(c) == "audit-dispatch: UNREADABLE review_strength boom\n")
    bj.audit_dispatch(c)
    res["audit-dispatch null: a still-failing run stays UNREADABLE"] = (
        digest(c) == "audit-dispatch: UNREADABLE review_strength boom\n")
    fail["v"] = (0, okl + "\n", "")
    bj.audit_dispatch(c)
    res["audit-dispatch: a good run after a failed one clears UNREADABLE"] = not digest(c)
    fail["v"] = (0, trip.format(a="all") + "\n", "")
    bj.audit_dispatch(c)
    fail["v"] = (2, "", "boom")
    bj.audit_dispatch(c)
    fail["v"] = (0, trip.format(a="all") + "\n", "")
    bj.audit_dispatch(c)
    res["audit-dispatch: recovering on the same trip clears UNREADABLE and keeps the DISPATCH line"] = (
        digest(c) == "DISPATCH: planted-defect-audit arm=all cut=10-20T01:00Z..11-01T02:00Z\n")
    c, _ = fresh(answers={"review_strength.py": (0, tail + "\n", "")})
    bj.audit_dispatch(c)
    res["audit-dispatch: output whose only GUARDRAIL line is the unclassified one is UNREADABLE"] = (
        digest(c).startswith("audit-dispatch: UNREADABLE"))

    # fold
    c, _ = fresh()
    bj.write_job(c, "pulse", ["PULSE a STOPPED x"])
    s1 = files(c)["new.stamp"]
    c.now += 60
    bj.write_job(c, "pulse", [])
    res["fold: a gone line is gone.txt and no new stamp"] = (
        bj.read(c.digest / "gone.txt") == "PULSE a STOPPED x\n" and files(c)["new.stamp"] == s1
        and digest(c) == "")
    res["fold: a fold that added nothing empties new.txt, and leaves the stamp"] = (
        bj.read(c.digest / "new.txt") == "" and files(c)["new.stamp"] == s1)
    c.now += 60
    bj.write_job(c, "disk", ["disk: 1 GiB"])
    res["fold: a fold that dropped nothing empties gone.txt"] = (
        bj.read(c.digest / "gone.txt") == "" and bj.read(c.digest / "new.txt") == "disk: 1 GiB\n")
    c, _ = fresh()
    bj.write_job(c, "pulse", ["PULSE a STOPPED x"])
    s1 = files(c)["new.stamp"]
    c.now += 60
    bj.write_job(c, "pulse", ["PULSE a STOPPED x", "PULSE a STOPPED x"])
    res["fold: a duplicated line is one more line, new.txt and a new stamp"] = (
        bj.read(c.digest / "new.txt") == "PULSE a STOPPED x\n" and files(c)["new.stamp"] != s1
        and digest(c) == "PULSE a STOPPED x\nPULSE a STOPPED x\n")
    c.now += 60
    bj.write_job(c, "disk", ["disk: 1 GiB"])
    bj.write_job(c, "pulse", ["PULSE a STOPPED x"])
    bj.write_job(c, "pulse", ["PULSE a STOPPED x"])
    res["fold: the digest is in row order"] = digest(c) == "PULSE a STOPPED x\ndisk: 1 GiB\n"

    # no row moves the checkout
    calls = []
    for row in bj.ROWS:
        c, f = fresh(answers={"gh": (0, "", "")}, free=lambda: 1.0)
        (c.state / "roster-drain.queue").write_text("hold a/b x G\n")
        c.board.write_text(board("2026-11-01T09:00:00+00:00", owed))
        bj.RUN[row](c)
        calls += f.calls
    git = [c for c in calls if c[0] == "git"]
    # No row runs git itself since the drain's hold read moved into roster_queue.py's pass
    # (R11-INSTR-roster-queue), so the set may be empty; any git a row adds is checked here.
    res["no row runs a git command that moves HEAD or the tree"] = (
        not any(set(c) & set(MOVES) for c in git))
    tmp.cleanup()
    # darwin-selftest
    tipa, tipb = SHA["a"], SHA["b"]

    def git_tip(tip):
        return lambda argv: (0, tip + "\n", "") if "rev-parse" in argv else (0, "", "")

    def darwin(tip=tipa, extra=None, platform="darwin", stubs=("tools/audit/seat/mutant_run.py",)):
        c, f = fresh(answers={"git": git_tip(tip), **(extra or {})})
        c.platform = platform
        bj.darwin_instruments = lambda wt: [p[len("tools/"):] for p in stubs]
        return c, f

    c, f = darwin(platform="linux")
    bj.darwin_selftest(c)
    res["darwin-selftest null: a non-Darwin host runs nothing and writes nothing"] = not f.calls and not files(c)
    c, f = darwin()
    bj.darwin_selftest(c)
    res["darwin-selftest null: a clean tip prints nothing, and every self-test ran"] = \
        digest(c) == "" and not (c.digest / "jobs" / "darwin-selftest").exists() and f.ran("prepr.sh") == 1 \
        and f.ran("mutant_run.py") == 1
    bj.darwin_selftest(c)
    res["darwin-selftest: an unchanged tip is skipped"] = f.ran("prepr.sh") == 1 and f.ran("mutant_run.py") == 1
    f.answers["git"] = git_tip(tipb)
    bj.darwin_selftest(c)
    res["darwin-selftest: a new tip runs again"] = f.ran("prepr.sh") == 2
    red = (1, "mutant_run self-test\nFAIL darwin: no /proc here\ntrailing line\n", "")
    c, f = darwin(extra={"mutant_run.py": red, "prepr.sh": (1, "", "3 checks\nlast stderr line\n")})
    bj.darwin_selftest(c)
    res["darwin-selftest: a red self-test is one RED line naming it and its first FAIL line"] = \
        digest(c).splitlines() == ["darwin-selftest: RED tools/pr/prepr.sh last stderr line",
                                   "darwin-selftest: RED tools/audit/seat/mutant_run.py FAIL darwin: no /proc here"]
    git = [a for a in f.calls if a[0] == "git"]
    take = next(i for i, a in enumerate(f.calls) if "slot-take" in a)
    drop = next((i for i, a in enumerate(f.calls) if "slot-release" in a), -1)
    add = next(i for i, a in enumerate(f.calls) if "worktree" in a and "add" in a)
    first_run = next(i for i, a in enumerate(f.calls) if a[-2] == "tools/pr/prepr.sh" and a[-1].startswith("--self"))
    res["darwin-selftest: the heavy slot is held around a detached worktree the row makes and removes"] = \
        take < add < first_run < drop and "--detach" in f.calls[add] and "worktree" in f.calls[-2] and "remove" in f.calls[-2] \
        and "slot-release" in f.calls[-1] and not any(m in a for a in git for m in MOVES)
    wtp = c.digest / "state" / "darwin-selftest-wt"
    runs = [i for i, a in enumerate(f.calls) if a[-1] == "--self" + "-test"]
    res["darwin-selftest: every self-test runs in the worktree, never the orchestrator's own checkout"] = \
        len(runs) == 2 and all(f.cwds[i] == wtp and f.cwds[i] != c.repo for i in runs)
    res["darwin-selftest: the self-tests' env never carries this digest's HPO_STATE_DIR"] = \
        len(runs) == 2 and all("HPO_STATE_DIR" not in f.envs[i] for i in runs) and "HPO_STATE_DIR" in c.env
    c, f = darwin(extra={"git": lambda a: (0, tipa + "\n", "") if "rev-parse" in a
                         else (128, "", "fatal: bad dir\n") if "worktree" in a and "add" in a else (0, "", "")})
    bj.darwin_selftest(c)
    ok1 = digest(c).startswith("darwin-selftest: UNREADABLE worktree rc=128") and f.ran("prepr.sh") == 0 \
        and any("slot-release" in a for a in f.calls)
    f.answers["git"] = git_tip(tipa)
    bj.darwin_selftest(c)
    res["darwin-selftest: a failed worktree add is UNREADABLE, releases the slot, and the tip is retried"] = \
        ok1 and f.ran("prepr.sh") == 1
    c, f = darwin(extra={"gate_lock.py": (1, "", "no slot\n")})
    bj.darwin_selftest(c)
    res["darwin-selftest: a slot-take that fails is UNREADABLE and runs nothing"] = \
        digest(c).startswith("darwin-selftest: UNREADABLE slot-take rc=1: no slot") and f.ran("prepr.sh") == 0 \
        and f.ran("mutant_run.py") == 0
    c, f = darwin(extra={"git": (128, "", "fatal: bad ref\n")})
    bj.darwin_selftest(c)
    res["darwin-selftest: an unreadable origin/main is UNREADABLE and runs nothing"] = \
        digest(c).startswith("darwin-selftest: UNREADABLE origin/main rc=128: fatal") and f.ran("prepr.sh") == 0
    res["darwin-selftest: first_fail names the first FAIL line, else the last line, else the code"] = \
        bj.first_fail("a\nFAIL x\nb", "FAIL y", 1) == "FAIL x" and bj.first_fail("a", "b", 1) == "b" \
        and bj.first_fail("", "", 7) == "rc=7 with no output"
    real = load(Path(bj.__file__) if hasattr(bj, "__file__") else HERE / "beat_jobs.py", "beat_jobs_real_instruments")
    got = real.darwin_instruments(HERE.parents[2])
    wt_tree = Path(tempfile.mkdtemp())
    (wt_tree / "tools/audit/seat").mkdir(parents=True)
    (wt_tree / ".github/workflows").mkdir(parents=True)
    for nm in ("wired.py", "unwired.py"):
        (wt_tree / "tools/audit/seat" / nm).write_text("x = '--self" + "-test'\n")
    (wt_tree / ".github/workflows/w.yml").write_text("jobs:\n  j:\n    steps:\n      - run: python3 tools/audit/seat/wired.py --self" + "-test\n")
    res["darwin-selftest: the wired filter drops a self-test no workflow runs (null: both are seat self-tests)"] = \
        real.darwin_instruments(wt_tree) == ["audit/seat/wired.py"] \
        and sorted(__import__("sys").modules["selftest_wiring"].self_testing(wt_tree)) == ["audit/seat/unwired.py", "audit/seat/wired.py"]
    res["darwin-selftest: the wired set is the real tree's seat self-tests, mutant_run.py among them"] = \
        "audit/seat/mutant_run.py" in got and all(p.startswith("audit/seat/") for p in got)
    # The Mac measured one whole run at 80 min (prepr.sh alone 1104 s), past the row's timeout_s: a pass
    # spends at most DARWIN_PASS_BUDGET_S, remembers what ran, and the next pass finishes the same tip.
    clock = {"t": 0.0}

    def slow(argv):
        clock["t"] += 600.0
        return (1, "FAIL slow red\n", "") if "red.py" in argv[-2] else (0, "", "")
    three = ("tools/audit/seat/red.py", "tools/audit/seat/a.py", "tools/audit/seat/c.sh")
    c, f = darwin(extra={"prepr.sh": slow, "a.py": slow, "red.py": slow, "c.sh": slow}, stubs=three)
    c.clock = lambda: clock["t"]
    bj.darwin_selftest(c)
    pass1 = [a[-2] for a in f.calls if a[-1] == "--self" + "-test"]
    digest1 = digest(c)
    f.answers["git"] = git_tip(tipb)  # main moves mid-cycle: the cycle still finishes its own tip
    while c.digest.joinpath("state", "darwin-selftest.json").exists() and \
            not json.loads((c.digest / "state" / "darwin-selftest.json").read_text()).get("complete", True) \
            and len(f.calls) < 200:
        bj.darwin_selftest(c)
    runs = [a[-2] for a in f.calls if a[-1] == "--self" + "-test"]
    adds = [a[-1] for a in f.calls if "worktree" in a and "add" in a]
    budget = getattr(bj, "DARWIN_PASS_BUDGET_S", 0)
    res["darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip"] = \
        0 < budget and len(pass1) == -(-budget // 600) < 4 and sorted(runs) == sorted(["tools/pr/prepr.sh", *three]) \
        and len(adds) > 1 and set(adds) == {tipa}
    res["darwin-selftest: a cycle's RED lines are written once, when it completes"] = \
        digest1 == "" and digest(c).splitlines() == ["darwin-selftest: RED tools/audit/seat/red.py FAIL slow red"]
    takes = sum("slot-take" in a for a in f.calls)
    res["darwin-selftest: each pass takes and releases its own slot"] = \
        takes == len(adds) == sum("slot-release" in a for a in f.calls) > 1
    bj.darwin_selftest(c)
    res["darwin-selftest: a completed cycle starts the next one at the newest tip"] = \
        [a[-1] for a in f.calls if "worktree" in a and "add" in a][-1] == tipb
    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "darwin-selftest"]
    res["darwin-selftest: DARWIN_PASS_BUDGET_S is at most half the row's timeout_s"] = \
        len(row) == 1 and 0 < 2 * budget <= row[0]["timeout_s"]
    c, f = darwin()
    bj.darwin_selftest(c)
    py = [a for a in f.calls if a[-2:] == ["tools/audit/seat/mutant_run.py", "--self" + "-test"]]
    res["darwin-selftest: a .py self-test runs as CI's plain python3, never -I (which drops the script dir)"] = \
        py == [["python3", "tools/audit/seat/mutant_run.py", "--self" + "-test"]]

    # a completed cycle's REDs are written with that cycle and never ride into the next one
    c, f = darwin(extra={"mutant_run.py": (1, "FAIL carried red\n", "")})
    bj.darwin_selftest(c)
    first = digest(c)
    f.answers["mutant_run.py"] = (0, "", "")
    f.answers["git"] = git_tip(tipb)
    bj.darwin_selftest(c)
    res["darwin-selftest: a new cycle starts with an empty red list after a cycle that had REDs"] = \
        first.strip() == "darwin-selftest: RED tools/audit/seat/mutant_run.py FAIL carried red" and digest(c) == "" \
        and f.ran("mutant_run.py") == 2
    # a pass killed partway keeps the runs it finished
    def killed(argv):
        raise KeyboardInterrupt("pass killed")
    c, f = darwin(extra={"mutant_run.py": killed})
    try:
        bj.darwin_selftest(c)
    except KeyboardInterrupt:
        pass
    sf = c.digest / "state" / "darwin-selftest.json"
    kept = json.loads(sf.read_text()) if sf.exists() else {}
    res["darwin-selftest: a pass killed partway keeps the runs it finished"] = \
        kept.get("done") == ["tools/pr/prepr.sh"] and kept.get("complete") is False and kept.get("tip") == tipa

    # FAMILY includes DESIGNER OWED: (P809)
    res["family: DESIGNER OWED matches tick-digest FAMILY regex"] = (
        bj.FAMILY.match("DESIGNER OWED: R12-X design-verdict/R12-X aaaaaaaaaaaa revise bbbbbbbbbbbb class-open") is not None)

    # designer-owed (P809: P-R11-DESIGN-REVISE-REFIRE, P-R11-DESIGN-VERDICT-CASE)
    def make_dgit(ls_out, tree_names=None, shows=None, times=None, ls_rc=0, fetch_rc=0, tree_rc=0, show_rc=0, log_rc=0):
        tree_names = tree_names if tree_names is not None else ["verdict.md"]
        shows = shows or {}
        times = times or {}

        def ans(argv):
            if "ls-remote" in argv:
                return (ls_rc, ls_out, "net err\n" if ls_rc else "")
            if "fetch" in argv:
                return (fetch_rc, "", "fetch err\n" if fetch_rc else "")
            if "ls-tree" in argv:
                if "dev/programme/rosters/" in argv:
                    return (0, "", "")
                return (tree_rc, "\n".join(tree_names) + "\n", "tree err\n" if tree_rc else "")
            if "show" in argv:
                spec = argv[-1]
                return (show_rc, shows.get(spec, ""), "show err\n" if show_rc else "")
            if "log" in argv:
                sha = argv[-1]
                return (log_rc, str(times.get(sha, "")), "log err\n" if log_rc else "")
            return (0, "", "")
        return ans

    da, dv, dr, dd = SHA["a"], SHA["b"], SHA["c"], "d" * 40
    t_verdict, t_old, t_new = 1_799_996_400, 1_799_996_000, 1_799_996_500
    ls_rev = (f"{da}\trefs/heads/design/R12-G1\n"
              f"{dv}\trefs/heads/design-verdict/R12-G1\n"
              f"{dd}\trefs/heads/dispatch/designer-R12-G1\n")
    c, f = fresh(answers={"git": make_dgit(
        ls_rev, tree_names=["verdict.md"],
        shows={f"{dv}:verdict.md": f"Design review: revise {da} class-open\n"},
        times={dv: t_verdict, dd: t_old})})
    bj.designer_owed(c)
    res["designer-owed: revise verdict with older designer dispatch raises DESIGNER OWED"] = (
        digest(c).startswith(f"DESIGNER OWED: R12-G1 design-verdict/R12-G1 {dv[:12]} revise {da[:12]} class-open")
        and any("fetch" in a and "--no-tags" in a for a in f.calls))

    c, _ = fresh(answers={"git": make_dgit(
        f"{da}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n",
        tree_names=["VERDICT.md"],
        shows={f"{dv}:VERDICT.md": f"Design review: revise {da} seam-gap\n"},
        times={dv: t_verdict})})
    bj.designer_owed(c)
    res["designer-owed: reads VERDICT.md case-insensitively and flags missing designer dispatch"] = (
        digest(c).startswith(f"DESIGNER OWED: R12-G1 design-verdict/R12-G1 {dv[:12]} revise {da[:12]} seam-gap"))

    c, _ = fresh(answers={"git": make_dgit(
        ls_rev, tree_names=["Verdict.md"],
        shows={f"{dv}:Verdict.md": f"Design review: revise {da} class-open\n"},
        times={dv: t_verdict, dd: t_new})})
    bj.designer_owed(c)
    res["designer-owed null: newer designer dispatch silences DESIGNER OWED"] = not digest(c)

    c, _ = fresh(answers={"git": make_dgit(
        ls_rev, tree_names=["verdict.md"],
        shows={f"{dv}:verdict.md": f"Design review: revise {da} class-open\n"},
        times={dv: t_verdict, dd: t_verdict})})
    bj.designer_owed(c)
    res["designer-owed null: same-second designer dispatch silences DESIGNER OWED"] = not digest(c)

    c, _ = fresh(answers={"git": make_dgit(
        ls_rev, tree_names=["verdict.md"],
        shows={f"{dv}:verdict.md": f"Design review: approve {da}\n"},
        times={dv: t_verdict, dd: t_old})})
    bj.designer_owed(c)
    res["designer-owed null: approve verdict owes no designer"] = not digest(c)

    c, _ = fresh(answers={"git": make_dgit(
        ls_rev, tree_names=["verdict.md"],
        shows={f"{dv}:verdict.md": f"Design review: revise {da} seat-refused\n"},
        times={dv: t_verdict, dd: t_old})})
    bj.designer_owed(c)
    res["designer-owed null: seat-refused verdict owes no designer"] = not digest(c)

    c, _ = fresh(answers={"git": make_dgit(
        f"{dr}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n",
        tree_names=["verdict.md"],
        shows={f"{dv}:verdict.md": f"Design review: revise {da} class-open\n"},
        times={dv: t_verdict})})
    bj.designer_owed(c)
    res["designer-owed null: design tip moved past revised sha owes no designer"] = not digest(c)

    c, _ = fresh(answers={"git": make_dgit(
        f"{da}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n",
        tree_names=["verdict.md"],
        shows={f"{dv}:verdict.md": f"Design review: revise {da} class-open\n"},
        times={dv: 1_800_000_600})})
    bj.designer_owed(c)
    res["designer-owed: future verdict commit time prints age unknown, never 0"] = (
        "(age unknown)" in digest(c) and "0.0h" not in digest(c))

    c, _ = fresh(answers={"git": make_dgit(
        f"{dv}\trefs/heads/design-verdict/R12-G1\n",
        tree_names=["VERDICT.md", "verdict.md"])})
    bj.designer_owed(c)
    res["designer-owed: case-colliding VERDICT.md and verdict.md is UNREADABLE, never silent"] = (
        "designer-owed: UNREADABLE ambiguous verdict files" in digest(c))

    c, _ = fresh(answers={"git": make_dgit(
        f"{dv}\trefs/heads/design-verdict/R12-G1\n{da}\trefs/heads/design-verdict/r12-g1\n")})
    bj.designer_owed(c)
    res["designer-owed: case-colliding design-verdict refs is UNREADABLE, never silent"] = (
        "designer-owed: UNREADABLE ambiguous design-verdict refs" in digest(c))

    c, _ = fresh(answers={"git": make_dgit(
        f"{da}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n",
        tree_names=["verdict.md"], shows={f"{dv}:verdict.md": "not a design review\n"})})
    bj.designer_owed(c)
    res["designer-owed: malformed verdict grammar is UNREADABLE"] = (
        "designer-owed: UNREADABLE verdict grammar" in digest(c))

    c, _ = fresh(answers={"git": make_dgit(
        f"{da}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n",
        tree_names=["README.md"])})
    bj.designer_owed(c)
    res["designer-owed: missing verdict.md is UNREADABLE"] = (
        "designer-owed: UNREADABLE missing verdict.md" in digest(c))

    c, _ = fresh(answers={"git": make_dgit("", ls_rc=1)})
    bj.designer_owed(c)
    res["designer-owed: failed ls-remote is UNREADABLE"] = (
        digest(c).startswith("designer-owed: UNREADABLE ls-remote rc=1"))

    c, _ = fresh(answers={"git": make_dgit(ls_rev, fetch_rc=1)})
    bj.designer_owed(c)
    res["designer-owed: failed fetch is UNREADABLE"] = (
        digest(c).startswith("designer-owed: UNREADABLE fetch rc=1"))

    c, _ = fresh(answers={"git": make_dgit(
        ls_rev, shows={f"{dv}:verdict.md": f"Design review: revise {da} class-open\n"}, times={dv: "bad"})})
    bj.designer_owed(c)
    res["designer-owed: unreadable verdict commit time is UNREADABLE"] = (
        "designer-owed: UNREADABLE commit time" in digest(c))

    closed_roster = json.dumps({"groups": [{"group": "R12-G1", "resume": {"stage": "done"}}]})
    def closed_git(argv):
        if "ls-remote" in argv:
            return (0, f"{da}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n"
                       f"{dr}\trefs/heads/handoff/audit-r12-roster\n", "")
        if "ls-tree" in argv:
            return (0, "verdict.md\n", "")
        if "show" in argv and argv[-1].endswith("verdict.md"):
            return (0, f"Design review: revise {da} class-open\n", "")
        if "show" in argv and argv[-1].endswith("wave-r12-groups.json"):
            return (0, closed_roster, "")
        if "log" in argv:
            return (0, str(t_verdict), "")
        return (0, "", "")
    c, _ = fresh(answers={"git": closed_git})
    bj.designer_owed(c)
    res["designer-owed null: done group in roster owes no designer"] = not digest(c)

    c, f = fresh(answers={"git": make_dgit("")})
    bj.designer_owed(c)
    res["designer-owed null: no design-verdict refs writes nothing and skips fetch"] = (
        not files(c) and not any("fetch" in a for a in f.calls))

    revised = {f"{dv}:verdict.md": f"Design review: revise {da} class-open\n", f"{dd}:verdict.md": f"Design review: approve {dr} -\n"}
    for later, silent in (("design-verdict/r12-g1-r2", True), ("design/dr-R12-G1-r3", True), ("design-verdict/R12-G10", False)):
        for at, label in ((t_new, "later"), (t_old, "older")):
            c, _ = fresh(answers={"git": make_dgit(
                f"{da}\trefs/heads/design/R12-G1\n{dv}\trefs/heads/design-verdict/R12-G1\n{dd}\trefs/heads/{later}\n",
                shows=revised, times={dv: t_verdict, dd: at})})
            bj.designer_owed(c)
            res[f"designer-owed: {later} {label} than the revise"] = (not digest(c)) == (silent and label == "later")

    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "designer-owed"]
    res["designer-owed: table row runs every 300 s with no class lock"] = (
        len(row) == 1 and row[0]["interval_s"] == 300 and row[0]["class"] is None and row[0]["env_pass"] == [])

    # pr-unowned (P809: P-R11-79-unowned-pr-line)
    now_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(1_800_000_000.0 - 3600))
    old_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(1_800_000_000.0 - 20 * 3600))
    fut_iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(1_800_000_000.0 + 3600))
    prs_json = json.dumps([
        {"number": 12, "headRefOid": SHA["a"], "headRefName": "fix/r12-a", "title": "a", "isDraft": False},
        {"number": 13, "headRefOid": SHA["b"], "headRefName": "fix/r12-b", "title": "b", "isDraft": True},
        {"number": 14, "headRefOid": SHA["c"], "headRefName": "fix/r12-c", "title": "c", "isDraft": False},
        {"number": 15, "headRefOid": "d" * 40, "headRefName": "fix/r12-d", "title": "d", "isDraft": False},
        {"number": 16, "headRefOid": "e" * 40, "headRefName": "fix/r12-e", "title": "e", "isDraft": False},
    ])
    c, f = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "pu.fired"),
                          "unheld_skip": str(root / "pu.skip"), "train_glob": str(root / "pu-train*.log")},
                 answers={"gh": (0, prs_json, "")})
    (root / "pu.fired").write_text(f"{now_iso} FIRED reviewer #120\n{now_iso} FIRED reviewer #14\n"
                                   f"{old_iso} FIRED reviewer #13\n{fut_iso} FIRED reviewer #12\n")
    (root / "pu.skip").write_text("#15 owner ruling\n")
    tlog = root / "pu-train1.log"
    tlog.write_text("queued #16\n")
    os.utime(tlog, (1_800_000_000.0 - 60, 1_800_000_000.0 - 60))
    bj.pr_unowned(c)
    res["pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train"] = (
        digest(c).splitlines() == [
            f"PR-UNOWNED #12 {SHA['a'][:8]} fix/r12-a -- no live holder",
            f"PR-UNOWNED #13 {SHA['b'][:8]} fix/r12-b -- no live holder (draft)",
        ] and f.ran("gh") == 1)

    c, _ = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "pu-ok.fired")},
                 answers={"gh": (0, json.dumps([
                     {"number": 14, "headRefOid": SHA["c"], "headRefName": "fix/r12-c", "title": "c", "isDraft": False}]), "")})
    (root / "pu-ok.fired").write_text(f"{now_iso} FIRED reviewer #14\n")
    bj.pr_unowned(c)
    res["pr-unowned null: all open PRs held writes nothing"] = not files(c)

    c, _ = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "pu-ok.fired")},
                 answers={"gh": (1, "", "rate limit\n")})
    bj.pr_unowned(c)
    res["pr-unowned: failed gh pr list is UNREADABLE"] = digest(c).startswith("pr-unowned: UNREADABLE gh pr list rc=1")

    c, _ = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "pu-ok.fired")},
                 answers={"gh": (0, "{not json", "")})
    bj.pr_unowned(c)
    res["pr-unowned: invalid JSON from gh pr list is UNREADABLE"] = "pr-unowned: UNREADABLE gh pr list bad JSON" in digest(c)

    c, _ = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "pu-ok.fired")},
                 answers={"gh": (0, json.dumps([{"number": i, "headRefOid": SHA["a"], "headRefName": f"fix/p{i}",
                                                 "title": "x", "isDraft": False} for i in range(300)]), "")})
    bj.pr_unowned(c)
    res["pr-unowned: truncated gh pr list (300 items) is UNREADABLE"] = "truncated at 300" in digest(c)

    c, _ = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "no-such-fired.log")},
                 answers={"gh": (0, prs_json, "")})
    bj.pr_unowned(c)
    res["pr-unowned: missing fire_ledger is UNREADABLE, never clean"] = "pr-unowned: UNREADABLE fire_ledger" in digest(c)

    c, _ = fresh(overlay={"repo": "o/r", "fire_ledger": str(root / "pu-ok.fired"),
                          "unheld_skip": str(root / "no-such-skip.txt")},
                 answers={"gh": (0, prs_json, "")})
    bj.pr_unowned(c)
    res["pr-unowned: unreadable unheld_skip is UNREADABLE"] = "pr-unowned: UNREADABLE unheld_skip" in digest(c)

    c, f = fresh(overlay={"repo": "o/r"}, answers={"gh": (0, prs_json, "")})
    bj.pr_unowned(c)
    res["pr-unowned: overlay without fire_ledger is UNREADABLE and calls no gh"] = (
        digest(c) == "pr-unowned: UNREADABLE overlay lacks fire_ledger\n" and not f.calls)

    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "pr-unowned"]
    res["pr-unowned: table row runs every 1800 s (2 list calls/h) with GH_TOKEN and no class lock"] = (
        len(row) == 1 and row[0]["interval_s"] == 1800 and row[0]["class"] is None and row[0]["env_pass"] == ["GH_TOKEN"])

    # carry-base-recheck (P846)
    r_open = {"groups": [
        {"group": "R12-A", "resume": {"stage": "not-started"}, "carry": [
            "TRAIN-POLICY-REASON-STALE-CONTEXT in merge_train.py",
            "From r12-x, body item abcd1234: all-off-arm-breach-priced: in optimizer.py",
            "UNSEEN-KEY-ABSENT-FROM-MAIN in foo.py",
            "ALREADY-DONE-KEY [implemented: 11111111]",
            "Duplicate mention of TRAIN-POLICY-REASON-STALE-CONTEXT in same group",
            "Mention of group R12-OTHER-GROUP should not trigger",
        ]},
        {"group": "R12-CLOSED", "resume": {"stage": "done"}, "carry": [
            "CLOSED-GROUP-KEY-ON-MAIN in bar.py",
        ]},
    ]}
    log_text = (f"{SHA['a']}\x1ffix: close TRAIN-POLICY-REASON-STALE-CONTEXT\x1fbody\x1e"
                f"{SHA['b']}\x1ffix: all-off-arm-breach-priced landed\x1fbody\x1e"
                f"{SHA['c']}\x1fchore: ALREADY-DONE-KEY R12-OTHER-GROUP CLOSED-GROUP-KEY-ON-MAIN\x1fbody\x1e")

    def make_cb_git(roster_obj, log_out, ls_rc=0, show_rc=0, log_rc=0):
        def ans(argv):
            if "ls-tree" in argv:
                return (ls_rc, "dev/programme/rosters/wave-r12-groups.json\n", "ls err\n" if ls_rc else "")
            if "rev-parse" in argv:
                return (0, SHA["a"] + "\n", "")
            if "show" in argv:
                return (show_rc, json.dumps(roster_obj) if not isinstance(roster_obj, str) else roster_obj, "show err\n" if show_rc else "")
            if "log" in argv:
                return (log_rc, log_out, "log err\n" if log_rc else "")
            return (0, "", "")
        return ans

    c, _ = fresh(answers={"git": make_cb_git(r_open, log_text)})
    bj.carry_base_recheck(c)
    want_cb = (f"CARRY-CLOSED-CANDIDATE R12-A key=TRAIN-POLICY-REASON-STALE-CONTEXT hit={SHA['a'][:12]}\n"
               f"CARRY-CLOSED-CANDIDATE R12-A key=all-off-arm-breach-priced hit={SHA['b'][:12]}\n")
    first_cb = files(c)
    # Second pass adds a newer commit also mentioning the same key: hit sha stays pinned, zero bytes rewritten
    log_text2 = f"{'d' * 40}\x1fchore: TRAIN-POLICY-REASON-STALE-CONTEXT note\x1fbody\x1e" + log_text
    c.run = Fake({"git": make_cb_git(r_open, log_text2)})
    bj.carry_base_recheck(c)
    res["carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent"] = (
        digest(c) == want_cb and files(c) == first_cb)

    # Once disposed, the line disappears
    r_disp = {"groups": [{"group": "R12-A", "resume": {"stage": "not-started"}, "carry": [
        "TRAIN-POLICY-REASON-STALE-CONTEXT [implemented: aaaaaaaa]",
        "From r12-x, body item abcd1234: all-off-arm-breach-priced [dismissed: done]",
    ]}]}
    c.run = Fake({"git": make_cb_git(r_disp, log_text2)})
    bj.carry_base_recheck(c)
    res["carry-base-recheck: disposed carries leave the digest"] = digest(c) == ""

    c, _ = fresh(answers={"git": make_cb_git(
        {"groups": [{"group": "R12-A", "resume": {"stage": "not-started"}, "carry": ["NEVER-IN-MAIN-LOG-KEY x"]}]},
        log_text)})
    bj.carry_base_recheck(c)
    res["carry-base-recheck null: carry whose key is absent from main log prints nothing"] = not files(c)

    c, _ = fresh(answers={"git": make_cb_git(r_open, log_text, ls_rc=1)})
    bj.carry_base_recheck(c)
    res["carry-base-recheck: failed ls-tree is UNREADABLE"] = digest(c).startswith("carry-base-recheck: UNREADABLE ls-tree")

    c, _ = fresh(answers={"git": make_cb_git("{bad json", log_text)})
    bj.carry_base_recheck(c)
    res["carry-base-recheck: invalid roster JSON is UNREADABLE"] = "carry-base-recheck: UNREADABLE roster" in digest(c)

    c, _ = fresh(answers={"git": make_cb_git(r_open, "", log_rc=1)})
    bj.carry_base_recheck(c)
    res["carry-base-recheck: failed git log is UNREADABLE"] = digest(c).startswith("carry-base-recheck: UNREADABLE git log")

    row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "carry-base-recheck"]
    res["carry-base-recheck: table row runs every 1800 s with no class lock"] = (
        len(row) == 1 and row[0]["interval_s"] == 1800 and row[0]["class"] is None and row[0]["env_pass"] == [])

    # loop-effect: the check's lines reach the digest, and a check that could not run is a line
    for rc, out, want in ((0, "", ""), (1, "LOOP-EFFECT EFFECT x why\nnoise\n", "LOOP-EFFECT EFFECT x why\n"),
                          (1, "", "LOOP-EFFECT UNREADABLE the check itself rc=1: boom\n"),
                          (2, "", "LOOP-EFFECT UNREADABLE the check itself rc=2: boom\n")):
        c, _ = fresh(answers={"loop_effect.py": (rc, out, "boom\n" if rc and not out else "")})
        bj.loop_effect(c)
        res[f"loop-effect: rc {rc} with {len(out)} byte(s)"] = digest(c) == want and (
            (c.digest / "state/loop-effect.at").exists() == (rc == 0 or bool(out)))
    return res


#: (old, new, the case that must fail). Each old string appears once in beat_jobs.py.
MUTANTS = {
    "family_drops_owed": (r'r"^(?:OWED\b|', r'r"^(?:OWEDX\b|', "tick-digest: one OWED line gives exactly that line, and a stamp"),
    "no_age_norm": ('return AGE.sub("<age>", STAMP.sub("<t>", line.rstrip()))', 'return STAMP.sub("<t>", line.rstrip())',
                    "tick-digest: an age-only change is no new line"),
    "transient_counts_at_once": ("            if norm(ln) not in seen[\"transient\"]:\n                continue\n", "",
                                 "tick-digest: a transient RED gives nothing; on a second board it appears"),
    "same_board_two_passes": ('    if seen["pass"] == first:\n        return', '    if False:\n        return',
                              "tick-digest: a transient RED gives nothing; on a second board it appears"),
    "unflagged_lines_read": ('if ln.startswith("-> ") and FAMILY', 'if FAMILY',
                             "the fixture board's digest is exactly its recorded actionable set"),
    "owed_rc1_dropped": ("    if rc == 1:\n", "    if rc == 9:\n", "owed-check: an UNACTIONED exit lands in new.txt"),
    "roster_event_dropped": ('            event(ctx, ln[len("EVENT "):])', '            pass',
                             "roster-drain: a refusal's events line carries its reason and survives a following applied pass"),
    "roster_event_as_digest": ('        elif ln.startswith("roster: "):', '        if True:',
                               "roster-drain: the pass's roster lines reach the digest, its EVENT line is not a digest line"),
    "roster_rc_silent": ('    if rc != 0:\n        lines.append(f"roster: pass rc=', '    if False:\n        lines.append(f"roster: pass rc=',
                         "roster-drain: a pass that fails says so in the digest"),
    "roster_no_queue_runs": ('    if not (ctx.state / "roster-drain.queue").exists():\n        return\n', '',
                             "roster-drain null: no queue writes nothing and runs nothing"),
    "roster_budget_over_timeout": ("ROSTER_PASS_BUDGET_S = 450", "ROSTER_PASS_BUDGET_S = 451",
                                   "roster-drain: ROSTER_PASS_BUDGET_S is at most half the row's timeout_s"),
    "plan_cap_unread": ('    cap = ["--coordinator-cap", str(ctx.overlay["plan_coordinator_cap"])] if ctx.overlay.get("plan_coordinator_cap") else []',
                        "    cap = []", "plan-beat: the overlay's plan_coordinator_cap is handed to replan as --coordinator-cap"),
    "plan_rc1_silent": ("    if rc != 0:\n        said = ", "    if rc not in (0, 1):\n        said = ",
                        "plan-beat: state_docs rc 1 is PLAN UNAVAILABLE"),
    "moved_early_return": ('            lines.append(f"plan-beat: PLAN MOVED {Path(mirror) / \'PLAN.html\'} re-rendered; republish owed")',
                           '            return write_job(ctx, "plan-beat", [f"plan-beat: PLAN MOVED {Path(mirror) / \'PLAN.html\'} re-rendered; republish owed"])',
                           "plan-beat: a moved page whose push landed is PLAN MOVED and still dispatches Pages, once"),
    "moved_on_rc1": ("    if rc == 0:\n        page = read(", "    if rc in (0, 1):\n        page = read(",
                     "plan-beat: rc 1 with a re-rendered page is PLAN UNAVAILABLE alone, no PLAN MOVED, no page memory"),
    "pages_never_dispatched": ('re.search(r"^pushed ", out, re.M)', "False",
                               "plan-beat: a state push that landed dispatches the Pages deploy on main, once"),
    "pages_always_dispatched": ('    if rc in (0, 1) and re.search(r"^pushed ", out, re.M):', "    if rc in (0, 1):",
                                "plan-beat null: an already-current state ref dispatches nothing"),
    "pages_refusal_silent": ("        if drc != 0:\n", "        if False:\n",
                             "plan-beat: a refused Pages dispatch reaches the digest"),
    "bottleneck_memory_dropped": ('                          "--memory", str(ctx.digest / "state" / "bottleneck.json"))',
                                  '                          )',
                                  "bottleneck: the checker is handed the checkout, train_log, the plan's slot cap and a memory under state/"),
    "bottleneck_rc_clean": ('    if rc != 0:\n        return write_job(ctx, "bottleneck"', '    if False:\n        return write_job(ctx, "bottleneck"',
                            "bottleneck: a failed check is UNREADABLE, never clean"),
    "bottleneck_unreadable_dropped": ('ln.startswith(("BOTTLENECK: ", "BOTTLENECK-UNREADABLE: "))',
                                      'ln.startswith(("BOTTLENECK: ",))',
                                      "bottleneck: each BOTTLENECK and BOTTLENECK-UNREADABLE line reaches the digest, nothing else"),
    "absorb_owed_dropped": ('    if rc == 1 and m:\n', '    if rc == 9 and m:\n',
                            "selftest-absorb: the defect run is one OWED line naming the reads, steps and standing ref, no tip"),
    "absorb_owed_any_rc1": ('    m = ABSORB_OWED.search(out)\n', '    m = ABSORB_OWED.search(out) or ABSORB_OWED.search("SELFTEST-ABSORB OWED 0 read(s), 0 step(s)")\n',
                            "selftest-absorb: a crash (rc 1, no OWED line) is UNREADABLE, never an OWED line"),
    "absorb_record_owed_silent": ("    if rc == 4:\n", "    if rc == 44:\n",
                                  "selftest-absorb: a refusal absorb cannot repair is RECORD-OWED, in the board family"),
    "absorb_pushes": ('"--work", str(ctx.digest / "state" / "selftest-absorb"))',
                      '"--work", str(ctx.digest / "state" / "selftest-absorb"), "--push")',
                      "selftest-absorb: the instrument is handed beat, never --push (the workflow is the one pusher), "
                      "the checkout, the overlay's repo and a state work dir"),
    "ci_attempt_cmp": ("int(m[2]) >= CI_ATTEMPT_ALARM", "int(m[2]) > CI_ATTEMPT_ALARM",
                       "ci-attempt: attempt 20 exactly fires; a run with no pull request says so"),
    "ci_attempt_off": ("if m and int(m[2])", "if m and 0 * int(m[2])",
                       "ci-attempt: the #3287 window fires once per looping run, naming it and its pull request"),
    "ci_attempt_pr": ('or "no pull request"', 'and "no pull request"',
                      "ci-attempt: the #3287 window fires once per looping run, naming it and its pull request"),
    "scorecard_produce_rc": ('        return write_job(ctx, "scorecard", lines + [f"scorecard: UNREADABLE produce rc=',
                             '        pass  # write_job(ctx, "scorecard", lines + [f"scorecard: UNREADABLE produce rc=',
                             "scorecard: a failed producer is UNREADABLE and the report does not run on stale inputs"),
    "scorecard_tokens_rc_dropped": ('    lines = [] if rc == 0 else [f"scorecard: UNREADABLE token_ledger rc=',
                                    '    lines = [] if True else [f"scorecard: UNREADABLE token_ledger rc=',
                                    "scorecard: the overlay's claude_projects are each handed on; a failed ledger is UNREADABLE and the report "
                                    "still runs (its tokens line prints unread)"),
    "scorecard_rc_clean": ('    if rc != 0 or not out.strip():\n        return write_job(ctx, "scorecard"',
                           '    if not out.strip():\n        return write_job(ctx, "scorecard"',
                           "scorecard: a failed instrument is UNREADABLE, never written"),
    "scorecard_sweep_dropped": ('if ctx.overlay.get("sweep_record"):', "if False:",
                                "scorecard: an overlay's sweep_record is handed on (null: none leaves the flag out)"),
    "scorecard_write_dropped": ('    atomic(ctx.state / "beatd" / "scorecard.txt", out)\n', "    pass\n",
                                "scorecard null: a clean report leaves the digest empty and writes scorecard.txt"),
    "toolchain_overlay_unread": ('    if got is None:\n        return\n    rc, out, err = ctx.py("tools/audit/seat/toolchain.py"',
                                 '    if got is None:\n        got = ["o/r"]\n    rc, out, err = ctx.py("tools/audit/seat/toolchain.py"',
                                 "toolchain-promote: an overlay without repo is UNREADABLE and runs nothing"),
    "toolchain_held_dropped": ('if ln.startswith("PROMOTE-HELD ")]', 'if ln.startswith("PROMOTE-HELDX ")]',
                               "toolchain-promote: PROMOTE-HELD is the row's one line, beside a promotion or alone"),
    "toolchain_rc_clean": ("    if rc != 0 and not held:\n", "    if False:\n",
                           "toolchain-promote: a refusal or a failed read reaches the digest with its reason, never clean"),
    "toolchain_answer_dropped": ('        atomic(ctx.state / "beatd" / "toolchain.txt", out)\n', "        pass\n",
                                 "toolchain-promote null: a promotion leaves the digest empty and keeps the instrument's answer"),
    "toolchain_sha_pinned": ('"promote", "--repo", got[0], "--dir", str(ctx.repo))', '"promote", "HEAD", "--repo", got[0], "--dir", str(ctx.repo))',
                             "toolchain-promote: the instrument is handed promote, the overlay's repo and the checkout, and no sha"),
    "plan_train_dropped": ('"--plan", plan, *train)', '"--plan", plan)',
                           "plan-beat: state_docs is handed the overlay's train_log (null: none leaves the flag out)"),
    "outside_lines_dropped": ('if ln.startswith("OUTSIDE ")]', 'if ln.startswith("OUTSIDEX ")]',
                              "outside-intake: each OUTSIDE line reaches the digest, nothing else"),
    "outside_rc2_clean": ("    if rc in (0, 1):\n        return write_job(ctx, \"outside-intake\"",
                          "    if rc in (0, 1, 2):\n        return write_job(ctx, \"outside-intake\"",
                          "outside-intake: rc 2 is UNREADABLE, never clean"),
    "pulse_stopped_dropped": ('(?:STOPPED|UNREADABLE) ', '(?:UNREADABLE) ', "pulse: a STOPPED line reaches the digest"),
    "cancel_failure_dropped": ('r"could not (?:cancel|re-run)| rc=', 'r"could not (?:cancelX|re-run)| rc=',
                               "cancel-sweep: a failure reaches the digest"),
    "disk_no_recheck": ("    free = ctx.free_gib()\n", "    free = floor - 1\n",
                        "disk: a collection that frees enough writes nothing"),
    "opener_no_event": ('        if ln.startswith("STUCK "):', '        if ln.startswith("STUCKX "):',
                        "opener: an open-refused line lands in jobs/opener, a STUCK line in events.txt too"),
    "head_no_compare": ("        if n in old and old[n] != heads[n]:", "        if False:",
                        "head-watch: a head move writes one line to events.txt and events.tsv stays absent"),
    "fold_stamp_always": ("    if new:\n        atomic(ctx.digest / \"new.stamp\"", "    if True:\n        atomic(ctx.digest / \"new.stamp\"",
                          "fold: a gone line is gone.txt and no new stamp"),
    "null_pass_writes": ("    if read(path) == text:\n        return\n    with Locked(ctx):",
                         "    with Locked(ctx):",
                         "tick-digest null: a board with nothing owed writes no job, no digest, no stamp"),
    "tick_provenance_any_text": ("    if not PROVENANCE.match(first):\n", "    if not text:\n",
                                 "tick-digest: a board without its provenance line is UNREADABLE, never clean"),
    "owed_tick_wrong": ('"--tick", str(ctx.board)', '"--tick", str(ctx.state)',
                        "owed-check: the instrument is handed the board and the ledger"),
    "plan_rc2_unavailable": ('word = "PLAN UNAVAILABLE" if rc == 1 else "REFUSED"', 'word = "PLAN UNAVAILABLE"',
                             "plan-beat: state_docs rc 2 is REFUSED, not PLAN UNAVAILABLE"),
    "plan_replan_args_dropped": ('"--out", plan, "--slots", slots, "--seats", seats,\n                        *cap, *evidence)', '"--out", plan,\n                        *cap, *evidence)',
                                 "plan-beat: replan is handed the plan, slots and seats"),
    "plan_replan_fail_liveness_dropped": (': {last}", *liveness])', ': {last}"])',
                                          "plan-beat: a replan failure still says which liveness read failed"),
    "plan_own_reads_dropped": ("        flags += [flag, str(d / name)]\n", "",
                               "plan-beat: with no overlay keys the beat's own ref listing and open PRs reach replan"),
    "plan_failed_read_passed": ("            continue\n        atomic(d / name, out)", "        atomic(d / name, out)",
                                "plan-beat: a failed gh pr list drops --in-flight, keeps --live-refs and says liveness by stage word"),
    "plan_liveness_line_dropped": ("    write_job(ctx, \"plan-beat\", lines + liveness)", "    write_job(ctx, \"plan-beat\", lines)",
                                   "plan-beat: a failed ls-remote drops --live-refs, keeps --in-flight and says liveness by stage word"),
    "plan_overlay_read_anyway": ("            flags += [flag, str(ctx.overlay[key])]\n            continue\n", "            flags += [flag, str(ctx.overlay[key])]\n",
                                 "plan-beat: the overlay's ref listing and in-flight PRs reach replan (liveness by evidence)"),
    "plan_evidence_dropped": ('            flags += [flag, str(ctx.overlay[key])]', '            pass',
                              "plan-beat: the overlay's ref listing and in-flight PRs reach replan (liveness by evidence)"),
    "pulse_unreadable_ignored": ("    if rc not in (0, 1, 2) or not out:", "    if not out:",
                                 "pulse: an rc outside 0-2 is UNREADABLE, whatever it printed"),
    "pulse_alive_dropped": ('        args += ["--seat-alive", e]', '        pass',
                            "pulse: each seat_alives entry is a --seat-alive argument"),
    "cancel_rc_ignored": ("    if rc != 0:\n        bad.append(f\"cancel-sweep", "    if False:\n        bad.append(f\"cancel-sweep",
                          "cancel-sweep: a non-zero exit is a line, never silence, and gets --repo"),
    "opener_rc_ignored": ("    if rc != 0:\n        lines.append(f\"opener", "    if False:\n        lines.append(f\"opener",
                          "opener: a non-zero exit is a line, never silence"),
    "opener_board_dropped": ('"tools/audit/seat/open_driver.py", "--board", str(ctx.board))', '"tools/audit/seat/open_driver.py")',
                             "opener: open_driver is handed the board"),
    "head_dedupe_whole_file": ('            if same and same[-1] == line:', '            if line in kept:',
                              "head-watch: a head returning to an old sha is still a move (A->B->A->B is three events)"),
    "tick_unreadable_sticks": ('        ctx.remember("tick.json", {"pass": "", "transient": seen_before["transient"]}, {"pass": "", "transient": []})\n', "",
                               "tick-digest: the same board returning after an outage clears the UNREADABLE line"),
    "event_dedupe_dropped": ("        elif line in kept:\n            return\n", "",
                             "opener: a STUCK line re-printed is not a second event"),
    "transient_not_reviewable_dropped": ('TRANSIENT = re.compile(r"^#\\d+: (?:NOT REVIEWABLE|RED unanswered)")',
                                         'TRANSIENT = re.compile(r"^#\\d+: (?:RED unanswered)")',
                                         "tick-digest: a transient NOT REVIEWABLE gives nothing; on a second board it appears"),
    "plan_mirror_dropped": ('"--push", "--mirror", mirror, "--plan", plan, *train)', '"--push", "--plan", plan, *train)',
                            "plan-beat: state_docs is handed the mirror and the plan"),
    "pulse_ledger_dropped": ('        args += ["--launch-ledger", str(o["launch_ledger"])]', '        pass',
                             "pulse: launch_ledger is a --launch-ledger argument"),
    "cancel_truncated_dropped": ("unreadable|truncated", "unreadable",
                                 "cancel-sweep: a truncated listing reaches the digest"),
    "opener_needs_title_dropped": ("|NEEDS-TITLE |STARVED |STUCK ", "|STARVED |STUCK ",
                                   "opener: a NEEDS-TITLE line lands in jobs/opener, and is no event"),
    "opener_starved_dropped": ("|NEEDS-TITLE |STARVED |STUCK ", "|NEEDS-TITLE |STUCK ",
                               "opener: a STARVED line lands in jobs/opener, and is no event"),
    "head_closed_kept": ('    text = "".join(f"{n}\\t{heads[n]}\\n" for n in sorted(heads, key=int))',
                         '    text = "".join(f"{n}\\t{v}\\n" for n, v in sorted({**old, **heads}.items(), key=lambda kv: int(kv[0])))',
                         "head-watch: a closed pull request leaves heads.tsv"),
    "audit_trip_any_arm": ('.* -> would-trip\\b")', '.* -> (?:would-trip|ok)\\b")',
                           "audit-dispatch: a would-trip arm gives one DISPATCH line keyed arm and cut; ok and insufficient give none"),
    "audit_no_memory": ('        if m and f"{m[1]} {m[2]}" not in sent:', '        if m:',
                        "audit-dispatch null: a repeat of the same arm line dispatches nothing and writes no byte"),
    "audit_no_memory": ('        if m and arm not in tripped:', '        if m:',
                        "audit-dispatch null: a repeat of the same arm line dispatches nothing and writes no byte"),
    "audit_key_by_span": ('        if m and arm not in tripped:\n            tripped.append(arm)',
                          '        if m and f"{arm} {m[2]}" not in tripped:\n            tripped.append(f"{arm} {m[2]}")',
                          "audit-dispatch: a second arm dispatches; the still-tripped arm at a slid cut gives none"),
    "audit_trip_never_clears": ("        elif not m and arm in tripped:", "        elif False:",
                                "audit-dispatch null: a trip that clears and trips again dispatches again"),
    "audit_no_clearing_write": ('    write_job(ctx, "audit-dispatch", kept + new)', '    if new:\n        write_job(ctx, "audit-dispatch", kept + new)',
                                "audit-dispatch: a good run after a failed one clears UNREADABLE"),
    "audit_unclassified_kept": (' and " unclassified " not in ln]', ']',
                                "audit-dispatch: output whose only GUARDRAIL line is the unclassified one is UNREADABLE"),
    "audit_rc_ignored": ("    if rc != 0 or not arms:", "    if not arms:",
                         "audit-dispatch: a failed run is UNREADABLE, never a dispatch"),
    "plan_moved_dropped": ("        moved = sha and sha != ctx.memory(", "        moved = False and sha != ctx.memory(",
                           "plan-beat: a changed PLAN.html is PLAN MOVED once; an unchanged one is no line"),
    "plan_moved_every_pass": ('        ctx.remember("plan-page.json", sha, "")\n', "",
                              "plan-beat: a changed PLAN.html is PLAN MOVED once; an unchanged one is no line"),
    "gantt_stale_filtered": ('r"^GANTT-(?:SLIP|BASELINE|ACK-STALE) "', 'r"^GANTT-(?:SLIP|BASELINE) "',
                             "gantt: a GANTT-ACK-STALE line reaches the digest beside the slip, and nothing else"),
    "gantt_filter_dropped": ('write_job(ctx, "gantt", [ln for ln in out.splitlines() if re.match(',
                             'write_job(ctx, "gantt", [ln for ln in out.splitlines() if True or re.match(',
                             "gantt: a GANTT-SLIP line reaches the digest, and nothing else sweep_gantt prints"),
    "gantt_rc_ignored": ('    if rc != 0:\n        return write_job(ctx, "gantt", [f"gantt: UNREADABLE sweep_gantt',
                         '    if False:\n        return write_job(ctx, "gantt", [f"gantt: UNREADABLE sweep_gantt',
                         "gantt: a failed sweep_gantt is UNREADABLE, never its partial lines"),
    "gantt_rows_unmapped": ('out.replace("\\trefs/gantt/", "\\trefs/heads/")', "out",
                            "gantt: sweep_gantt is handed the plan, acks, roster, open PRs, live handoff rows and the fire ledger"),
    "verdict_filter_dropped": ('if ln.startswith("UNHELD ")])', "])",
                               "verdict-audit: an UNHELD line reaches the digest, and the repo, ledger and skip file are handed on"),
    "cp_owed_filter_dropped": ('    write_job(ctx, "cp-owed", [ln for ln in out.splitlines() if ln.startswith("CP-OWED ")])',
                               '    write_job(ctx, "cp-owed", out.splitlines())',
                               "cp-owed: a CP-OWED line reaches the digest, and the repo, ledger and checkout are handed on"),
    "cp_owed_rc_ignored": ('    if rc != 0:\n        why = next((ln for ln in out.splitlines() if ln.startswith("cp-owed: UNREADABLE"))',
                           '    if False:\n        why = next((ln for ln in out.splitlines() if ln.startswith("cp-owed: UNREADABLE"))',
                           "cp-owed: rc 2 is its UNREADABLE line, never its partial lines"),
    "churn_level_unfiltered": ('    write_job(ctx, "churn", [ln[len("LEVEL "):] for ln in out.splitlines() if ln.startswith("LEVEL CHURN")])',
                               '    write_job(ctx, "churn", out.splitlines())',
                               "churn: the LEVEL lines are the row's level, the repo, checkout and memory are handed on"),
    "churn_rc_ignored": ('    if rc != 0:\n        why = next((ln for ln in out.splitlines() if ln.startswith("churn: UNREADABLE"))',
                         '    if False:\n        why = next((ln for ln in out.splitlines() if ln.startswith("churn: UNREADABLE"))',
                         "churn: rc 2 is its UNREADABLE line alone: no level line, no event"),
    "churn_no_event": ('            event(ctx, ln)\n    write_job(ctx, "churn"', '            pass\n    write_job(ctx, "churn"',
                       "churn: each transition line reaches events.txt, a LEVEL line does not"),
    "owed_check_no_churn": ('"--acks", got[0],\n                          "--churn"', '"--acks", got[0],\n                          "--churn-x"',
                            "owed-check: the instrument is handed the board and the ledger"),
    "cp_owed_ledger_optional": ('got = ctx.need("cp-owed", "repo", "fire_ledger")', 'got = ctx.need("cp-owed", "repo", "repo")',
                                "cp-owed: an overlay with no fire_ledger is UNREADABLE and runs nothing"),
    "verdict_rc_ignored": ('    if rc != 0:\n        return write_job(ctx, "verdict-audit",', '    if False:\n        return write_job(ctx, "verdict-audit",',
                           "verdict-audit: a failed run is UNREADABLE, never its partial lines"),
    "gantt_gh_rc_ignored": ('    if rc != 0:\n        return write_job(ctx, "gantt", [f"gantt: UNREADABLE gh pr list',
                            '    if False:\n        return write_job(ctx, "gantt", [f"gantt: UNREADABLE gh pr list',
                            "gantt: a failed gh pr list is UNREADABLE and runs no sweep_gantt (null: rc 0 runs it)"),
    "gantt_show_rc_ignored": ("    if rc != 0 or not path:", "    if not path:",
                              "gantt: a failed roster git show is UNREADABLE and runs no sweep_gantt (null: rc 0 runs it)"),
    "gantt_fetch_rc_ignored": ("    if rc != 0:  # refs/gantt/ would still hold", "    if False:  # refs/gantt/ would still hold",
                               "gantt: a failed fetch is UNREADABLE, never the stale refs/gantt/ roster (null: rc 0 runs it)"),
    "gantt_wip_refspec_dropped": (', "+refs/heads/handoff-wip/*:refs/gantt/handoff-wip/*"]', "]",
                                  "gantt: a handoff-wip tip is fetched and reaches sweep_gantt beside the handoff tip"),
    "gantt_ledger_not_copied": ('read(Path(str(ledger))) if ledger else ""', '""',
                                "gantt: the fire ledger is copied whole for sweep_gantt (null: no fire_ledger copies nothing)"),
    "loop_path_only": ('            if now != int(fields["i"]):', '            if now is None:',
                       "loop-cwd: a directory recreated at the same path writes DEAD"),
    "loop_lsof_empty_dead": ('                lines.append(f"loop-cwd: UNREADABLE {name} pid={pid} lsof returned no cwd")\n                continue',
                             '                lines.append(f"DEAD {name} pid={pid} cwd gone")\n                continue',
                             "loop-cwd: an lsof that returns nothing is UNREADABLE, never DEAD"),
    "fold_counter_to_set": ("    was, now = collections.Counter(old.splitlines()), collections.Counter(text.splitlines())",
                            "    was, now = collections.Counter(set(old.splitlines())), collections.Counter(set(text.splitlines()))",
                            "fold: a duplicated line is one more line, new.txt and a new stamp"),
    "need_accepts_empty": ('if self.overlay.get(k) in (None, "")]', 'if self.overlay.get(k) is None]',
                           "a row whose overlay key is empty says so, and runs nothing"),
    "fold_new_kept_stale": ('    atomic(ctx.digest / "new.txt", "".join(ln + "\\n" for ln in new))  # empty when the fold added nothing\n    atomic(ctx.digest / "gone.txt", "".join(ln + "\\n" for ln in gone))\n    if new:\n',
                            '    if new:\n        atomic(ctx.digest / "new.txt", "".join(ln + "\\n" for ln in new))\n    if gone:\n        atomic(ctx.digest / "gone.txt", "".join(ln + "\\n" for ln in gone))\n    if new:\n',
                            "fold: a fold that added nothing empties new.txt, and leaves the stamp"),
    "darwin_gate_dropped": ('    if ctx.platform != "darwin":\n        return\n', "",
                            "darwin-selftest null: a non-Darwin host runs nothing and writes nothing"),
    "darwin_first_fail_is_last_line": ('next((ln for ln in lines if "FAIL" in ln), lines[-1] if lines else f"rc={rc} with no output")',
                                       '(lines[-1] if lines else f"rc={rc} with no output")',
                                       "darwin-selftest: a red self-test is one RED line naming it and its first FAIL line"),
    "darwin_tip_not_skipped": ('.get("tip") == tip:\n            return', '.get("tip") == "":\n            return',
                               "darwin-selftest: an unchanged tip is skipped"),
    "darwin_red_dropped": ('            if rc != 0:\n                mem["red"].append', '            if False:\n                mem["red"].append',
                           "darwin-selftest: a red self-test is one RED line naming it and its first FAIL line"),
    "darwin_cwd_repo": ("            rc, out, err = ctx.run(argv, wt, env)", "            rc, out, err = ctx.run(argv, ctx.repo, env)",
                        "darwin-selftest: every self-test runs in the worktree, never the orchestrator's own checkout"),
    "darwin_keep_state_dir": ('if k != "HPO_STATE_DIR"}', 'if True}',
                              "darwin-selftest: the self-tests' env never carries this digest's HPO_STATE_DIR"),
    "darwin_wired_filter_dropped": (" and p in wired]", "]",
                                    "darwin-selftest: the wired filter drops a self-test no workflow runs (null: both are seat self-tests)"),
    "darwin_remember_on_wt_fail": ('        if rc != 0:\n            return write_job(ctx, "darwin-selftest",\n                             [f"darwin-selftest: UNREADABLE worktree',
                                   '        if rc != 0:\n            ctx.remember("darwin-selftest.json", {"tip": tip})\n            return write_job(ctx, "darwin-selftest",\n                             [f"darwin-selftest: UNREADABLE worktree',
                                   "darwin-selftest: a failed worktree add is UNREADABLE, releases the slot, and the tip is retried"),
    "darwin_slot_take_ignored": ("    if rc != 0:  # no lease", "    if False:  # no lease",
                                 "darwin-selftest: a slot-take that fails is UNREADABLE and runs nothing"),
    "darwin_budget_ignored": ("            if ctx.clock() - start >= DARWIN_PASS_BUDGET_S:", "            if False:",
                              "darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip"),
    "darwin_cycle_follows_main": ('    if mem.get("complete", True):  # no cycle', '    if True:  # no cycle',
                                  "darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip"),
    "darwin_done_rerun": ('            if name in mem["done"]:\n                continue', '            if False:\n                continue',
                          "darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip"),
    "darwin_red_each_pass": ('    if mem["complete"]:\n        write_job', '    if True:\n        write_job',
                             "darwin-selftest: a cycle's RED lines are written once, when it completes"),
    "darwin_py_isolated": ('["python3" if p.endswith(".py") else "bash", f"tools/{p}"',
                           '["python3" if p.endswith(".py") else "bash", *(["-I"] if p.endswith(".py") else []), f"tools/{p}"',
                           "darwin-selftest: a .py self-test runs as CI's plain python3, never -I (which drops the script dir)"),
    "red_carried_to_next_cycle": ('mem = {"tip": tip, "done": [], "red": [], "complete": False}',
                                  'mem = {"tip": tip, "done": [], "red": mem.get("red", []), "complete": False}',
                                  "darwin-selftest: a new cycle starts with an empty red list after a cycle that had REDs"),
    "no_per_run_remember": ('            ctx.remember("darwin-selftest.json", mem)  # after every run: a killed pass keeps what it ran\n', "",
                            "darwin-selftest: a pass killed partway keeps the runs it finished"),
    "postmerge_relay_all": ('lines = [ln for ln in out.splitlines() if ln.startswith("postmerge-drain: ")]  # mut:pmrelay',
                            'lines = [ln for ln in out.splitlines() if ln]  # mut:pmrelay',
                            "postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else"),
    "darwin_lease_not_released": ('        ctx.run([*gate, "slot-release"', '        (lambda *a: None)([*gate, "slot-release"',
                                  "darwin-selftest: the heavy slot is held around a detached worktree the row makes and removes"),
    "family_drops_designer_owed": ("|DESIGNER OWED:|", "|",
                                   "family: DESIGNER OWED matches tick-digest FAMILY regex"),
    "verdict_case_sensitive": ('n.lower() == "verdict.md"', 'n == "verdict.md"',
                               "designer-owed: reads VERDICT.md case-insensitively and flags missing designer dispatch"),
    "verdict_ambig_takes_first": ("    if len(hits) == 1:", "    if hits:",
                                  "designer-owed: case-colliding VERDICT.md and verdict.md is UNREADABLE, never silent"),
    "designer_owed_always_fires": ("            if dct >= vct:\n                continue", "            if False:\n                continue",
                                   "designer-owed null: newer designer dispatch silences DESIGNER OWED"),
    "designer_owed_no_family": ('return re.sub(r"-r\\d+$", "", key.removeprefix("dr-"))', "return key",
                                "designer-owed: design-verdict/r12-g1-r2 later than the revise"),
    "loop_effect_silent_crash": ("(rc == 1 and not lines)", "False", "loop-effect: rc 1 with 0 byte(s)"),
    "designer_owed_strict_time": ("            if dct >= vct:", "            if dct > vct:",
                                  "designer-owed null: same-second designer dispatch silences DESIGNER OWED"),
    "designer_owed_flags_approve": ('        if kind != "revise" or tail.split()[-1:] == ["seat-refused"]:', "        if False:",
                                    "designer-owed null: approve verdict owes no designer"),
    "designer_owed_flags_seat_refused": ('or tail.split()[-1:] == ["seat-refused"]:', "or False:",
                                         "designer-owed null: seat-refused verdict owes no designer"),
    "designer_owed_ignores_moved_design": ("        if design and design[1] != rev_sha:", "        if False:",
                                           "designer-owed null: design tip moved past revised sha owes no designer"),
    "designer_owed_future_age_zero": ('age = "age unknown" if vct > ctx.now else', 'age = "0.0h" if vct > ctx.now else',
                                      "designer-owed: future verdict commit time prints age unknown, never 0"),
    "designer_owed_ls_remote_ignored": ('        return write_job(ctx, "designer-owed", [f"designer-owed: UNREADABLE ls-remote rc={rc}: {_last_err(err, rc)}"])',
                                        '        return write_job(ctx, "designer-owed", [])',
                                        "designer-owed: failed ls-remote is UNREADABLE"),
    "designer_owed_closed_kept": ("lines.extend(line for key, line in candidates if key not in closed)",
                                  "lines.extend(line for key, line in candidates)",
                                  "designer-owed null: done group in roster owes no designer"),
    "designer_owed_ref_ambig_ignored": ("if key in families[fam] and families[fam][key][2] != ref:", "if False:",
                                        "designer-owed: case-colliding design-verdict refs is UNREADABLE, never silent"),
    "designer_owed_vct_unread_ignored": ('            lines.append(f"designer-owed: UNREADABLE commit time design-verdict/{orig_topic} {vsha[:12]}")',
                                         "            pass",
                                         "designer-owed: unreadable verdict commit time is UNREADABLE"),
    "pr_unowned_future_fire": ("and cut <= w.timestamp() <= ctx.now]", "and cut <= w.timestamp()]",
                               "pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train"),
    "pr_unowned_skip_ignored": ("        if n in skip:\n            continue", "        if False:\n            continue",
                                "pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train"),
    "pr_unowned_train_ignored": ('        if re.search(rf"#{n}\\b", trains):', "        if False:",
                                 "pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train"),
    "pr_unowned_truncated_ignored": ("    if len(prs) >= 300:", "    if False:",
                                     "pr-unowned: truncated gh pr list (300 items) is UNREADABLE"),
    "pr_unowned_fire_missing_clean": ('        return write_job(ctx, "pr-unowned",\n                         [f"pr-unowned: UNREADABLE fire_ledger {fire_path.name}: {e.strerror or e.__class__.__name__}"])',
                                      "        fire_lines = []",
                                      "pr-unowned: missing fire_ledger is UNREADABLE, never clean"),
    "pr_unowned_gh_rc_clean": ('        return write_job(ctx, "pr-unowned", [f"pr-unowned: UNREADABLE gh pr list rc={rc}: {_last_err(err, rc)}"])',
                               '        return write_job(ctx, "pr-unowned", [])',
                               "pr-unowned: failed gh pr list is UNREADABLE"),
    "carry_base_recheck_no_pin": ("if not (isinstance(hit, str) and HEX12.fullmatch(hit)):", "if True:",
                                  "carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent"),
    "carry_base_recheck_keeps_marked": ("if not isinstance(c, str) or roster_lib.carry_mark(c) is not None:", "if not isinstance(c, str):",
                                        "carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent"),
    "carry_base_recheck_group_id_matched": (r'r"\b(?!R\d+-)[A-Z][A-Z0-9]*(?:-[A-Z0-9]+){2,}\b"',
                                            r'r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+){2,}\b"',
                                            "carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent"),
    "carry_base_recheck_log_rc_clean": ('        return write_job(ctx, "carry-base-recheck", [f"carry-base-recheck: UNREADABLE git log rc={rc}: {_last_err(err, rc)}"])',
                                        '        return write_job(ctx, "carry-base-recheck", [])',
                                        "carry-base-recheck: failed git log is UNREADABLE"),
    "carry_base_recheck_item_key_dropped": ("for pat in (CARRY_UPPER_KEY, CARRY_ITEM_KEY):", "for pat in (CARRY_UPPER_KEY,):",
                                            "carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent"),
}


def run(target: Path, mutants: bool = True) -> int:
    bj = load(target)
    res = cases(bj)
    failed = 0
    for name, ok in res.items():
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
        failed += not ok
    total = len(res)
    if mutants:
        src = target.read_text()
        with tempfile.TemporaryDirectory() as d:
            for i, (mname, (old, new, case)) in enumerate(MUTANTS.items()):
                total += 1
                if src.count(old) != 1:
                    print(f"  FAIL mutant {mname}: its site appears {src.count(old)} times")
                    failed += 1
                    continue
                p = Path(d) / f"m{i}.py"
                p.write_text(src.replace(old, new))
                try:
                    killed = cases(load(p, f"beat_jobs_m{i}")).get(case) is False
                except Exception as e:  # a crash is no kill
                    print(f"    mutant {mname} crashed: {e.__class__.__name__}: {e}")
                    killed = False
                print(f"  {'ok  ' if killed else 'FAIL'} mutant {mname} killed by: {case}")
                failed += not killed
    print(f"beat_jobs self-test: {total} checks, {failed} failed")
    return 1 if failed else 0
