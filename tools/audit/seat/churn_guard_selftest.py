"""The cases and mutants of churn_guard.py's self-test, kept beside it.

Run through churn_guard.py's own flag, which governance.yml's
gantt-and-verdict-audit step names. Hermetic: the rules, the emission and the
action run in-process on literal worlds with the train's stop read and live-train
read injected; the reader runs over a throwaway origin with gh and owed-reds
answered by a fake and every git read real; the replay reads the tracked frozen
world under fixtures/churn_3907/. Each planted case is paired with its null.
MUTANTS plants one edit per decided site in a temp copy of churn_guard.py and
expects the named case to fail; a mutant that crashes the cases is no kill.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
NOW = 1_800_000_000.0
H = 3600.0
REDS = ["tests / fast (3.14)", "tests / mutation", "governance / policy-docs", "gate", "codeql / Analyze (python)"]


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(i) -> str:
    return f"{i:040x}"


def mk(n=1, cp=0, created=NOW - 100 * H, verdicts=(), commits=None, failed=None, deps=(0, 0), held=0):
    commits = commits if commits is not None else [[sha(900 + n), NOW - H, "dev", False]]
    return {"number": n, "created": created, "head": commits[0][0] if commits else sha(1), "gid": None, "cp": cp,
            "cp_dependents": deps[0], "other_dependents": deps[1], "held": held,
            "verdicts": [list(v) for v in verdicts], "commits": commits, "failed": failed or {}}


def blocks(k, cls=None, age=H):
    return [[NOW - age - i, "blocked", sha(500 + i), cls or f"c{i}"] for i in range(k)]


def push_commits(k, gap=601.0):
    return [[sha(100 + i), NOW - 60 - i * gap, "dev", False] for i in range(k)]


def merges(k, failed_names):
    cs = [[sha(300 + i), NOW - (i + 1) * H, "dev", True] for i in range(k)]
    return cs, {c[0]: list(failed_names) for c in cs}


def fired(cg, pr, reds=REDS):
    return cg.rules(cg.counts(pr, reds, NOW))


def cases(cg) -> "dict[str, bool]":
    res: dict = {}

    # -- the rules at threshold and threshold - 1
    res["B72: three blocked verdicts in 72 h fire"] = "B72" in fired(cg, mk(verdicts=blocks(3)))
    res["B72 null: two do not"] = fired(cg, mk(verdicts=blocks(2))) == []
    res["B24: two blocked verdicts of one class in 24 h fire"] = "B24" in fired(cg, mk(verdicts=blocks(2, "tests-red")))
    res["B24 null: three blocks of three classes in 24 h are no B24"] = (
        fired(cg, mk(verdicts=blocks(3))) == ["B72"])
    res["B24 null: two of one class 25 h ago are no B24"] = (
        fired(cg, mk(verdicts=blocks(2, "tests-red", age=25 * H))) == [])
    res["H72: fifteen pushes fire"] = fired(cg, mk(commits=push_commits(15))) == ["H72"]
    res["H72 null: fourteen pushes do not"] = fired(cg, mk(commits=push_commits(14))) == []
    res["H72 null: thirty commits 599 s apart are a few pushes"] = (
        cg.counts(mk(commits=push_commits(30, gap=599.0)), REDS, NOW)["H72"] == 1)
    cs, fl = merges(3, ["tests / fast (3.14, 2/4)"])
    res["RR: three main merges red on an owed tests job fire"] = fired(cg, mk(commits=cs, failed=fl)) == ["RR"]
    cs2, fl2 = merges(2, ["tests / fast (3.14, 2/4)"])
    res["RR null: two remerge-reds do not"] = fired(cg, mk(commits=cs2, failed=fl2)) == []
    _, green = merges(3, [])
    res["RR perturbation: the same merges with a green gate flag nothing"] = fired(cg, mk(commits=cs, failed=green)) == []
    _, excl = merges(3, ["tests / mutation", "gate", "codeql / Analyze (python)", "tests / nightly-status"])
    res["RR null: mutation, the gate, an unprefixed and an unowed red count nothing"] = (
        fired(cg, mk(commits=cs, failed=excl)) == [])
    named = [[NOW - 10 * H, "blocked", c[0], "tests-red"] for c in cs]
    res["RR: a main merge a blocked verdict names counts"] = (
        cg.counts(mk(commits=cs, failed=green, verdicts=named), REDS, NOW)["RR"] == 3)
    res["red_hit: a matrix leg of an owed red counts, a longer name does not"] = (
        cg.red_hit(["tests / fast (3.14, 1/4)"], ["tests / fast (3.14)"])
        and not cg.red_hit(["tests / fastest"], ["tests / fast"]) and cg.red_hit(["tests / fast"], ["tests / fast"]))
    off = [[NOW - 6 * H, "merge", sha(77), ""]]
    res["LV: a merge verdict off the live head, 6 h old, fires"] = fired(cg, mk(verdicts=off)) == ["LV"]
    res["LV null: the same verdict 5 h old does not"] = fired(cg, mk(verdicts=[[NOW - 5 * H, "merge", sha(77), ""]])) == []
    res["LV null: a merge verdict at the live head does not"] = (
        fired(cg, mk(verdicts=[[NOW - 9 * H, "merge", sha(901), ""]])) == [])
    res["window: blocked verdicts older than the pull request count nothing"] = (
        cg.counts(mk(created=NOW - 2 * H, verdicts=blocks(3, age=3 * H)), REDS, NOW)["B72"] == 0)
    res["window: blocked verdicts older than 72 h count nothing"] = (
        cg.counts(mk(verdicts=blocks(3, age=73 * H)), REDS, NOW)["B72"] == 0)
    res["replay: a verdict after now counts nothing"] = (
        cg.counts(mk(verdicts=blocks(3, age=-H)), REDS, NOW)["B72"] == 0)
    null_pr = mk(verdicts=blocks(3)[:1] + [[NOW - 2 * H, "blocked", sha(1), "x"], [NOW - 3 * H, "merge", sha(77), ""]],
                 commits=push_commits(14) + cs2, failed=fl2)
    res["null set: a non-looping pull request (two classes, 14 pushes, 2 reds, a 3 h verdict) is silent"] = (
        cg.emit(cg.evaluate({"reds": REDS, "prs": [null_pr]}, NOW), {}, NOW)[:2] == ([], []))

    tie = [[NOW - H - i, "blocked", sha(600 + i), c] for i, c in enumerate(["zeta", "alpha", "zeta", "alpha"])]
    res["B24: two classes tied in 24 h name the first in sorted order, whatever the list order"] = (
        cg.counts(mk(verdicts=tie), REDS, NOW)["cls"] == "alpha")
    old_rr = [[sha(310 + i), NOW - (73 + i) * H, "dev", True] for i in range(3)]
    res["RR window: three red main merges older than 72 h count nothing"] = cg.counts(
        mk(commits=[[sha(909), NOW - H, "dev", False]] + old_rr,
           failed={c[0]: ["tests / fast (3.14, 1/4)"] for c in old_rr}), REDS, NOW)["RR"] == 0

    # -- the boundaries: a commit at now, a merge at lo, two merge verdicts in list order, a bot commit at the verdict
    res["boundary: a commit stamped exactly now is the live head"] = (
        cg.counts(mk(commits=[[sha(950), NOW, "dev", False], [sha(951), NOW - H, "dev", False]]), REDS, NOW)["head"]
        == sha(950))
    at_lo = [[sha(300 + i), NOW - 10 * H + i, "dev", True] for i in range(3)]
    res["boundary: a main merge exactly at the window floor counts"] = cg.counts(
        mk(created=NOW - 10 * H, commits=at_lo, failed={c[0]: ["tests / fast (3.14, 1/4)"] for c in at_lo}),
        REDS, NOW)["RR"] == 3
    res["boundary: a push exactly at the window floor counts toward H72"] = cg.counts(
        mk(created=NOW - 10 * H, commits=[[sha(960), NOW - H, "dev", False], [sha(961), NOW - 10 * H, "dev", False]]),
        REDS, NOW)["H72"] == 2
    at_now = mk(n=5, verdicts=[[NOW, "merge", sha(905), ""]])
    res["boundary: a merge verdict stamped exactly now is the newest verdict at the head"] = (
        cg.counts(at_now, REDS, NOW)["merge_at_head"] is True)
    res["LV null: the newest of two merge verdicts is at the head, whatever the list order"] = fired(cg, mk(
        verdicts=[[NOW - 9 * H, "merge", sha(77), ""], [NOW - 7 * H, "merge", sha(901), ""]])) == []
    at_v = mk(commits=[[sha(903), NOW - 5 * H, "dev", False], [sha(902), NOW - 6 * H, cg.BOT, False],
                       [sha(901), NOW - 8 * H, "dev", False]], verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
    av = cg.counts(at_v, REDS, NOW)
    res["cause null: a bot commit stamped at the verdict itself is no move after it (HEAD-CHURN)"] = (
        cg.cause(av, cg.rules(av)) == "HEAD-CHURN")

    # -- cause and score
    c = cg.counts(mk(verdicts=off), REDS, NOW)
    res["cause: LV alone is HEAD-CHURN"] = cg.cause(c, ["LV"]) == "HEAD-CHURN"
    race = mk(commits=[[sha(902), NOW - 5 * H, cg.BOT, False], [sha(901), NOW - 7 * H, "dev", False]],
              verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
    rc_ = cg.counts(race, REDS, NOW)
    res["cause: LV whose first move after the verdict is the bot is AUTOFIX-RACE"] = (
        cg.cause(rc_, cg.rules(rc_)) == "AUTOFIX-RACE")
    race2 = mk(commits=[[sha(903), NOW - H, "dev", False], [sha(902), NOW - 5 * H, cg.BOT, False],
                        [sha(901), NOW - 7 * H, "dev", False]], verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
    late = mk(commits=[[sha(903), NOW - H, cg.BOT, False], [sha(902), NOW - 5 * H, "dev", False],
                       [sha(901), NOW - 7 * H, "dev", False]], verdicts=[[NOW - 6 * H, "merge", sha(901), ""]])
    r2, l2 = cg.counts(race2, REDS, NOW), cg.counts(late, REDS, NOW)
    res["cause: the FIRST move after the verdict decides: bot then dev is AUTOFIX-RACE, dev then bot is not"] = (
        cg.cause(r2, cg.rules(r2)) == "AUTOFIX-RACE" and cg.cause(l2, cg.rules(l2)) == "HEAD-CHURN")
    res["cause: RR outranks everything (MAIN-ABSORB), blocks are REVIEW-BLOCK"] = (
        cg.cause(c, ["B72", "RR", "LV"]) == "MAIN-ABSORB" and cg.cause(c, ["B24", "H72"]) == "REVIEW-BLOCK")
    res["score: 30 cp + 10 cp dependents + 3 others + 2 held"] = cg.score(mk(cp=1, deps=(1, 2), held=1)) == 48

    # -- emission
    def one(pr, mem, now=NOW):
        return cg.emit(cg.evaluate({"reds": REDS, "prs": [pr] if pr else []}, now), mem, now)
    flag = mk(n=7, verdicts=blocks(3))
    lv1, ev1, m1 = one(flag, {})
    res["emission: a first flag prints one line at ep=1, the level holds it"] = (
        len(ev1) == 1 and ev1[0].startswith("CHURN #7 ") and " ep=1 " in ev1[0] and lv1 == ev1)
    lv2, ev2, m2 = one(flag, m1)
    res["emission: an unchanged key prints nothing and keeps its level"] = ev2 == [] and lv2 == lv1
    moved = mk(n=7, verdicts=blocks(3), commits=[[sha(950), NOW - 60, "dev", False]] + flag["commits"])
    _, ev3, _ = one(moved, m2)
    res["emission: a new head re-emits"] = len(ev3) == 1 and f" {sha(950)[:8]} " in ev3[0]
    flag6 = mk(n=7, verdicts=[[v[0] + 6 * H, *v[1:]] for v in blocks(3)])
    _, ev4, m4 = one(flag6, m2, NOW + 6 * H)
    res["emission: the reminder bucket re-emits with remind=1"] = len(ev4) == 1 and ev4[0].count(" remind=1") == 1
    _, ev4b, _ = one(flag6, m4, NOW + 7 * H)
    res["emission: a reminder already printed is not printed again in its bucket"] = ev4b == []
    _, ev5, m5 = one(mk(n=7), m4, NOW + 6 * H)
    _, ev6, _ = one(mk(n=7), m5, NOW + 6 * H)
    res["emission: a drop prints one CHURN-CLEAR, then nothing"] = (
        ev5 == [f"CHURN-CLEAR #7 {sha(907)[:8]} ep=1"] and ev6 == [])
    _, ev7, m7 = one(flag, m5)
    _, ev8, _ = one(mk(n=7), m7)
    res["emission: a re-flag at an earlier key prints at ep=2, its CLEAR differs by ep"] = (
        len(ev7) == 1 and " ep=2 " in ev7[0] and ev7[0] not in ev1 and ev8 == [f"CHURN-CLEAR #7 {sha(907)[:8]} ep=2"])
    _, ev9, _ = one(None, m1)
    res["emission: a flagged pull request that closed is cleared"] = ev9 == [f"CHURN-CLEAR #7 {sha(907)[:8]} ep=1"]
    hi, lo_ = mk(n=9, verdicts=blocks(3)), mk(n=3, cp=1, verdicts=blocks(3))
    lvo, _, _ = cg.emit(cg.evaluate({"reds": REDS, "prs": [hi, lo_]}, NOW), {}, NOW)
    res["emission: lines are highest score first, CHURN-CP for cp 1"] = (
        [ln.split()[:2] for ln in lvo] == [["CHURN-CP", "#3"], ["CHURN", "#9"]])
    bj = load(HERE / "beat_jobs.py", "beat_jobs_for_churn")
    with tempfile.TemporaryDirectory() as d:
        ctx = bj.Ctx(Path(d), Path(d), run=lambda *a: (0, "", ""))
        for ln in ev1 + ev5 + ev7 + ev8:
            bj.event(ctx, ln)
        got = [ln.split(" ", 1)[1] for ln in bj.read(ctx.digest / "events.txt").splitlines()]
    res["emission: both episodes and both CLEARs at one head reach events.txt through beat_jobs.event"] = (
        got == ev1 + ev5 + ev7 + ev8 and len(got) == 4)

    # -- the action
    v_head = [[NOW - 20 * H, "merge", sha(901), ""]]
    cp_pr = mk(n=5, cp=1, verdicts=v_head, commits=[[sha(901), NOW - 60, "dev", False]] + push_commits(15)[1:]
               + [[sha(990), NOW - 30 * H, "dev", False]])  # 16 pushes, the head at a merge verdict

    class Unreadable(Exception):
        pass

    def acted(pr, stops=(), live="LIVE", rc=0, out="ADDED #5\n", mem=None, raise_=False):
        calls, events = [], []
        d = tempfile.mkdtemp()
        live_dir = os.path.join(d, "train") if live == "LIVE" else live
        if live == "LIVE":
            os.makedirs(live_dir)

        def stop_read():
            if raise_:
                raise Unreadable("bad row")
            return list(stops)
        hooks = lambda: (stop_read, lambda repo: live_dir)
        run = lambda argv, cwd=None: (calls.append(argv), (rc, out))[1]
        mem = mem if mem is not None else {}
        act = cg.actor("o/r", "/co", mem, events, run, hooks)
        level, _, mem = cg.emit(cg.evaluate({"reds": REDS, "prs": [pr]}, NOW), mem, NOW, act)
        return calls, level or [""], events, mem, live_dir  # an unflagged pass fails a case, never crashes it
    calls, level, events, mem, live_dir = acted(cp_pr)
    a = calls[0] if calls else []
    res["action: all four preconditions run exactly one train.sh add --front --only into the live train"] = (
        len(calls) == 1 and a[:2] == ["bash", "/co/tools/audit/seat/train.sh"] and a[2:5] == ["add", "5", sha(901)]
        and "--front" in a and "--only" in a and a[a.index("--state-dir") + 1] == live_dir
        and a[a.index("--checkout") + 1] == "/co" and a[a.index("--repo") + 1] == "o/r"
        and events == [f"CHURN-ACT #5 front {sha(901)[:8]} rc=0 ADDED #5"] and "front-owed" not in level[0])
    calls2, _, _, _, _ = acted(cp_pr, mem=mem)
    res["action: a second pass at the same (n, head40) adds nothing"] = calls2 == []
    calls, level, _, _, _ = acted(cp_pr, stops=[("train-stop", "12", sha(2), "t", "x")])
    res["action: an open train-stop adds nothing, the line owes front-owed train-stop"] = (
        calls == [] and level[0].endswith(" front-owed train-stop"))
    calls, level, _, _, _ = acted(cp_pr, raise_=True)
    res["action: an unreadable ledger adds nothing, front-owed ledger-unreadable"] = (
        calls == [] and level[0].endswith(" front-owed ledger-unreadable"))
    def boom():
        raise KeyError("a defect, not an unreadable ledger")
    try:
        cg.actor("o/r", "/co", {}, [], lambda *a, **k: (0, ""), lambda: (boom, lambda r: None))(cp_pr, cg.counts(
            cp_pr, REDS, NOW), "HEAD-CHURN")
        res["action: a stop read failing with anything but Unreadable propagates"] = False
    except KeyError:
        res["action: a stop read failing with anything but Unreadable propagates"] = True
    calls, level, _, _, _ = acted(cp_pr, live=None)
    res["action: no live train adds nothing and starts nothing, front-owed no-live-train"] = (
        calls == [] and level[0].endswith(" front-owed no-live-train"))
    off_head = dict(cp_pr, verdicts=[[NOW - 20 * H, "merge", sha(990), ""], [NOW - 30 * H, "merge", sha(901), ""]])
    calls, level, _, _, _ = acted(off_head)
    res["action: a newest verdict off the live head adds nothing and owes nothing"] = (
        calls == [] and "front-owed" not in level[0])
    newer_block = dict(cp_pr, verdicts=v_head + [[NOW - 2 * H, "blocked", sha(901), "x"]])
    res["action: a newer blocked verdict at the head adds nothing"] = acted(newer_block)[0] == []
    calls, level, ev_f, mem3, _ = acted(cp_pr, rc=2, out="mandate: none\n\ntrain.sh: checkout behind origin/main\n")
    calls4 = acted(cp_pr, mem=mem3)[0]
    res["action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"] = (
        len(calls) == 1 and level[0].endswith(" front-owed add-rc2") and len(calls4) == 1)
    res["action: CHURN-ACT quotes the add's first line past the mandate banner and blank lines"] = (
        ev_f == [f"CHURN-ACT #5 front {sha(901)[:8]} rc=2 train.sh: checkout behind origin/main"])
    calls, level, _, _, _ = acted(cp_pr, rc=1, out="ADD REFUSED #5 admit: x\n")
    res["action: ADD REFUSED owes front-owed add-rc1"] = level[0].endswith(" front-owed add-rc1")
    calls, level, _, _, _ = acted(dict(cp_pr, cp=0))
    res["action null: a CHURN line (cp 0) adds nothing"] = calls == [] and level[0].startswith("CHURN #5")
    rr_cp = mk(n=6, cp=1, commits=cs, failed=fl)
    _, level, _, _, _ = acted(rr_cp)
    _, level0, _, _, _ = acted(dict(rr_cp, cp=0))
    res["hold: a CHURN-CP MAIN-ABSORB line carries hold-owed, a CHURN one does not"] = (
        level[0].endswith(" hold-owed") and "hold-owed" not in level0[0])
    with tempfile.TemporaryDirectory() as tmp:
        # A path under a private directory the test never creates: absent when the child runs.
        out = subprocess.run([sys.executable, "-I", "-c",
                              "import os, signal, sys; sys.path.insert(0, sys.argv[1]); before = signal.getsignal(signal.SIGTERM);"
                              " import churn_guard; s, l = churn_guard.train_hooks();"
                              " print(callable(s), callable(l), signal.getsignal(signal.SIGTERM) == before,"
                              " os.path.exists(os.environ['HPO_STATE_DIR']))", str(HERE)],
                             capture_output=True, text=True,
                             env=dict(os.environ, HPO_STATE_DIR=os.path.join(tmp, "state")))
    res["import: merge_train under python3 -I gives both reads, no signal handler, no state dir (n10)"] = (
        out.returncode == 0 and out.stdout.split() == ["True", "True", "True", "False"] and out.stderr == "")

    with tempfile.TemporaryDirectory() as d:
        rc_sh, out_sh = cg.sh([os.path.join(d, "no-such-binary")])
    res["sh: a command that cannot start is rc 127 and its exception, never a crash"] = (
        rc_sh == 127 and out_sh.startswith("FileNotFoundError: "))
    res.update(self_test_reads(cg))
    res.update(self_test_cli(cg))
    res.update(self_test_reader(cg))
    res.update(self_test_ci_priority())
    res.update(self_test_replay(cg))
    res.update(self_test_backoff(cg))
    return res


def self_test_backoff(cg) -> "dict[str, bool]":
    """A rate-limit refusal (R11-CI-RATE-BUDGET-P2): the reset read once, no read before it, the next
    pass held with zero calls; any other failure is today's UNREADABLE line; a pass at the reset reads."""
    res = {}
    NOT_BEFORE = "not_before"  # the memory's key, literal: the persisted format a renamed constant must not move
    utc = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))  # noqa: E731
    primary = "{\"message\":\"API rate limit exceeded for user ID 1.\"}\ngh: API rate limit exceeded for user ID 1. (HTTP 403)\n"
    refusals = {"a primary-limit 403": (primary, 900), "a 429": ("gh: HTTP 429\n", 900),
                "a secondary-limit 403": ("gh: You have exceeded a secondary rate limit. (HTTP 403)\n", 60)}
    others = {"a permission 403": "gh: Resource not accessible by integration (HTTP 403)\n",
              "a 404": "gh: Not Found (HTTP 404)\n", "a 502": "gh: HTTP 502\n",
              "a transport error": 'Get "https://api.github.com/x": net/http: timeout\n', "no output": ""}

    def fake(answer, rc=1):
        calls, reset = [], int(time.time()) + 900

        def run(argv, cwd=None):
            calls.append(argv)
            if argv == ["gh", "api", "rate_limit"]:
                return 0, json.dumps({"resources": {"core": {"limit": 5000, "remaining": 0, "reset": reset}}})
            return rc, answer
        return run, calls

    def scan(run, mem_path, now=NOW):
        lines = []
        rc = cg.scan("o/r", "/no/checkout", str(mem_path), "origin/main", now, run,
                     lambda: (lambda: [], lambda r: None), lines.append)
        return rc, lines
    with tempfile.TemporaryDirectory() as d:
        for name, (text, wait) in refusals.items():
            mem = Path(d) / f"m-{len(res)}.json"
            mem.write_text(json.dumps({"checks": {"x": []}, "prs": {"7": {"ep": 1, "flagged": False}}}))
            run, calls = fake(text)
            rc, lines = scan(run, mem)
            kept = json.loads(mem.read_text())
            until = kept.get(NOT_BEFORE, 0)
            res[f"backoff: {name} on the open pull requests is one UNREADABLE line naming the reset, rc 2"] = (
                rc == 2 and len(lines) == 1
                and lines[0] == f"churn: UNREADABLE open pull requests: rate limited, no read before {utc(until)}")
            res[f"backoff: {name} reads rate_limit at most once and nothing after it"] = (
                calls[:1] != [] and calls[0][:2] == ["gh", "api"] and "/pulls?" in calls[0][2]
                and calls[1:] in ([], [["gh", "api", "rate_limit"]]))
            res[f"backoff: {name} persists not-before = now + {wait} s, the memory otherwise kept"] = (
                wait - 2 <= until - NOW <= wait + 1 and {k: v for k, v in kept.items() if k != NOT_BEFORE}
                == {"checks": {"x": []}, "prs": {"7": {"ep": 1, "flagged": False}}})
            run2, calls2 = fake(text)
            rc2, lines2 = scan(run2, mem, NOW + wait - 5)
            res[f"backoff: after {name}, a pass before the reset is one held line and zero calls"] = (
                rc2 == 2 and calls2 == [] and lines2 == [f"churn: UNREADABLE held: rate limited, no read before {utc(until)}"]
                and json.loads(mem.read_text()) == kept)
        for name, text in others.items():
            mem = Path(d) / f"o-{len(res)}.json"
            run, calls = fake(text)
            rc, lines = scan(run, mem)
            res[f"backoff null: {name} is today's UNREADABLE line, no rate_limit read, no memory"] = (
                rc == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE open pull requests: rc=1 ")
                and "rate limited" not in lines[0] and len(calls) == 1 and not mem.exists())
        body = json.dumps([{"title": "gh: API rate limit exceeded for user ID 1. (HTTP 403)"}])
        run, calls = fake(body, rc=0)
        res["backoff null: a page read with rc 0 whose body quotes a rate-limit status line is read, not refused"] = (
            cg.gh_pages(run, "p?", "w") == json.loads(body) and len(calls) == 1)
        run, calls = fake(primary)
        try:
            cg.check_reds("o/r", sha(1), {}, run)
            got = None
        except cg.Unreadable as e:  # an Unreadable that is no RateLimited fails the case, never crashes it
            got = (str(e), 899 <= getattr(e, "wait_s", -1) <= 900)
        res["backoff: a refused check-runs read raises RateLimited naming it, rate_limit read once"] = (
            got == (f"check-runs {sha(1)[:12]}: rate limited", True) and len(calls) == 2)
        real, seen = cg.read_world, []
        cg.read_world = lambda *a: (seen.append(a), {"reds": REDS, "prs": [mk(n=7, verdicts=blocks(3))]})[1]
        try:
            for when, name in ((NOW + 100, "exactly at the reset"), (NOW + 101, "past the reset")):
                mem = Path(d) / f"r-{len(res)}.json"
                mem.write_text(json.dumps({NOT_BEFORE: NOW + 100}))
                rc, lines = scan(lambda *a, **k: (1, ""), mem, when)
                res[f"backoff: a pass {name} reads, levels and clears not-before"] = (
                    rc == 0 and len(seen) == 1 and (lines or [""])[0].startswith("LEVEL CHURN #7 ")
                    and NOT_BEFORE not in json.loads(mem.read_text()))
                seen.clear()
        finally:
            cg.read_world = real
    return res


def self_test_reads(cg) -> "dict[str, bool]":
    """The read helpers on fake answers: pagination, the failed-read message, check-runs, hot files, standing."""
    res = {}

    def pager(total, rc=0):
        """The API's slicing: `total` rows served `per_page` at a time, the page size the read asks for."""
        asked = []

        def run(argv, cwd=None):
            q = dict(kv.split("=", 1) for kv in argv[2].split("?", 1)[1].split("&") if "=" in kv)
            per, page = int(q["per_page"]), int(q["page"])
            asked.append((per, page))
            return rc, json.dumps(list(range(total))[(page - 1) * per:page * per])
        return run, asked
    run, asked = pager(203)
    got = cg.gh_pages(run, "repos/o/r/pulls?state=open&", "w")
    res["pages: 203 rows read as pages 1, 2, 3 of 100 and stop at the short one"] = (
        asked == [(100, 1), (100, 2), (100, 3)] and got == list(range(203)))
    run, asked = pager(99)
    res["pages null: a short first page is the last"] = (
        cg.gh_pages(run, "p?", "w") == list(range(99)) and asked == [(100, 1)])

    def why(run, what="w", pick=lambda g: g):
        try:
            cg.gh_pages(run, "p?", what, pick)
        except cg.Unreadable as e:
            return str(e)
        return None
    long_out = json.dumps({"message": "x" * 300 + "END"})
    res["pages: a page that is no list is Unreadable quoting the output's last TAIL characters"] = (
        why(lambda a, cwd=None: (0, long_out)) == f"w: rc=0 {long_out[-120:]}" and cg.TAIL == 120)
    res["pages: a nonzero gh exit is Unreadable"] = why(lambda a, cwd=None: (1, "[]")) is not None
    res["pages: check-runs whose body lacks the list is Unreadable"] = all(
        why(lambda a, cwd=None, o=o: (0, o), "c", lambda g: g["check_runs"]) is not None
        for o in ("{}", "[]", json.dumps({"check_runs": {}}), "not json"))
    try:
        cg.git_read(lambda a, cwd=None: (128, "  fatal: " + "y" * 200 + "  "), "/co", "fetch", "fetch")
        res["git_read: a nonzero git exit is Unreadable naming the read"] = False
    except cg.Unreadable as e:
        res["git_read: a nonzero git exit is Unreadable naming the read"] = str(e) == "fetch: " + "y" * 120
    res["git_read null: rc 0 returns the output"] = cg.git_read(lambda a, cwd=None: (0, "out"), "/co", "w") == "out"

    def checks(runs):
        return lambda a, cwd=None: (0, json.dumps({"check_runs": runs}))
    cache: dict = {}
    pending = [{"name": "tests / a", "status": "completed", "conclusion": "timed_out"},
               {"name": "tests / b", "status": "in_progress", "conclusion": None},
               {"name": "tests / c", "status": "completed", "conclusion": "success"}]
    got = cg.check_reds("o/r", sha(1), cache, checks(pending))
    res["check-runs: timed_out is red, success is not, and a sha with a run in progress is not cached"] = (
        got == ["tests / a"] and cache == {})
    done = [dict(r, status="completed", conclusion="failure" if r["name"] == "tests / b" else r["conclusion"])
            for r in pending]
    res["check-runs null: once every run completed the sha is cached"] = (
        cg.check_reds("o/r", sha(1), cache, checks(done)) == ["tests / a", "tests / b"]
        and cache == {sha(1): ["tests / a", "tests / b"]})

    # literal, never read from cg.NO_DRIVER: dropping a member there must fail here (git prints `merge: ` for `merge=`)
    values = {"unspecified": True, "unset": True, "set": True, "text": True, "binary": True, "": True,
              "ledgermerge": False, "union": False, "claimnotes": False}
    roster = {"groups": [{"group": f"G{i}", "hot_files": [f"f{i}.py"], "files": [f"d/f{i}.py"],
                          "resume": {"stage": "fixing"}} for i in range(len(values) + 1)]}
    answers = {f"d/f{i}.py": (0, f"d/f{i}.py: merge: {v}\n") for i, v in enumerate(values)}
    answers[f"d/f{len(values)}.py"] = (1, "fatal: not a git repository")
    hot = cg.hot_files(roster, "/co", lambda a, cwd=None: answers[a[-1]])
    want = {f"G{i}": ({f"f{i}.py"} if keep else set()) for i, keep in enumerate(values.values())}
    want[f"G{len(values)}"] = {f"f{len(values)}.py"}
    res[f"hot files: {len(values)} merge values plus a failed read, held unless a named driver resolves"] = hot == want

    groups = [{"group": "G-A", "resume": {"stage": "fixing"}},
              {"group": "G-B", "resume": {"stage": "fixing"}},
              {"group": "G-D", "after": ["G-A"], "resume": {"stage": "not-started"}},
              {"group": "G-E", "after": ["G-A"], "resume": {"stage": "not-started"}},
              {"group": "G-F", "after": ["G-A"], "resume": {"stage": "done"}}]
    gids = {1: "G-A", 2: "G-B", 3: "G-A", 4: None}
    hot = {"G-A": {"h.py"}, "G-B": {"h.py"}}
    st = cg.standing({"groups": groups}, {"g-a", "g-d"}, gids, hot, 1)
    res["standing: cp, one cp dependent and one other (a done one neither), held by the other group only"] = (
        st == {"cp": 1, "cp_dependents": 1, "other_dependents": 1, "held": 1})
    res["standing null: a pull request with no group is cp 0, no dependents, holds nobody"] = (
        cg.standing({"groups": groups}, {"g-a"}, gids, hot, 4)
        == {"cp": 0, "cp_dependents": 0, "other_dependents": 0, "held": 0})
    return res


def self_test_cli(cg) -> "dict[str, bool]":
    """main()'s argument contract, and the script's exit through `python3 -I`."""
    res = {}
    fixture, iso = str(HERE / "fixtures" / "churn_3907"), "2026-12-04T21:00:00Z"

    def cli(argv):
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
                rc = cg.main(argv)
        except SystemExit as e:
            rc = ("exit", e.code)
        except Exception as e:  # a crash fails the case, never the run
            rc = ("crash", e.__class__.__name__)
        return rc, buf.getvalue().splitlines()
    want: list = []
    rc_r = cg.replay(fixture, cg._t(iso), want.append)
    res["replay: rc 0, the level lines and the first-flag events both printed"] = (
        rc_r == 0 and any(ln.startswith("LEVEL ") for ln in want)
        and [ln for ln in want if not ln.startswith("LEVEL ")] == [ln[6:] for ln in want if ln.startswith("LEVEL ")])
    res["cli: replay --fixture --now prints replay's lines, rc 0"] = cli(["replay", "--fixture", fixture, "--now", iso]) == (
        0, want)
    res["cli: replay without --now or --fixture, scan without --repo or --memory, an unknown command exit 2"] = all(
        cli(a)[0] == ("exit", 2) for a in (["replay", "--fixture", fixture], ["replay", "--now", iso],
                                           ["scan", "--repo", "o/r"], ["scan", "--memory", "m"], ["bogus"]))
    rc_h, help_ = cli(["--help"])
    res["cli: --help exits 0 with the module's first line"] = (
        rc_h == ("exit", 0) and " ".join(cg.__doc__.splitlines()[0].split()) in " ".join(" ".join(help_).split()))
    got = []
    real = cg.scan
    cg.scan = lambda *a: (got.append(a), 7)[1]
    try:
        t0 = time.time()
        rc1, _ = cli(["scan", "--repo", "o/r", "--memory", "m.json", "--checkout", "co", "--roster-ref", "R", "--now", iso])
        rc2, _ = cli(["scan", "--repo", "o/r", "--memory", "m.json"])
        t1 = time.time()
    finally:
        cg.scan = real
    res["cli: scan passes repo, the absolute checkout, memory, roster ref and --now, and returns scan's rc"] = (
        rc1 == 7 and got[:1] == [("o/r", os.path.abspath("co"), "m.json", "R", cg._t(iso))])
    res["cli: scan with no --now or --checkout reads now from the clock and the checkout as ."] = (
        rc2 == 7 and len(got) == 2 and got[1][:4] == ("o/r", os.path.abspath("."), "m.json", None)
        and t0 - 1 <= got[1][4] <= t1 + 1)
    p = subprocess.run([sys.executable, "-I", cg.__file__, "replay", "--fixture", fixture, "--now", iso],
                       capture_output=True, text=True)
    res["cli: the script under python3 -I prints replay's lines and exits 0"] = (
        p.returncode == 0 and p.stdout.splitlines() == want)
    p = subprocess.run([sys.executable, "-I", cg.__file__, "replay", "--now", iso], capture_output=True, text=True)
    res["cli null: the script exits 2 on a refused argument"] = p.returncode == 2
    with tempfile.TemporaryDirectory() as d:
        bad = Path(d) / "mem.json"
        bad.write_text("{not json")
        p = subprocess.run([sys.executable, "-I", cg.__file__, "scan", "--repo", "o/r", "--memory", str(bad),
                            "--checkout", d], capture_output=True, text=True)
    res["cli: the script's exit status is scan's: an unreadable memory exits 2 with its one line"] = (
        p.returncode == 2 and p.stdout.startswith(f"churn: UNREADABLE memory {bad}") and len(p.stdout.splitlines()) == 1)
    return res


def self_test_ci_priority() -> "dict[str, bool]":
    """The guard's cp (dispatch_rank) against ci_priority's cp-hotfix tier over one fixture roster."""
    import ci_priority
    import roster_lib as rl
    roster = {"groups": [{"group": "R1-HOTFIX-A", "resume": {"stage": "not-started"}},
                         {"group": "R1-OUT", "source": "outside", "resume": {"stage": "not-started"}},
                         {"group": "R1-CP", "resume": {"stage": "not-started"}},
                         {"group": "R1-PLAIN", "resume": {"stage": "not-started"}}]}
    crit = {"r1-cp", "r1-gone"}
    setting = {"major_savings_h": 1}
    agree = all((rl.dispatch_rank(roster, g["group"], crit) <= rl.RANK_TOP)
                == (ci_priority.tier(g["group"], crit, roster, setting) == "cp-hotfix") for g in roster["groups"])
    return {"ci_priority: cp-hotfix is the guard's cp floor on every rostered group": agree,
            "ci_priority: the one pinned difference, a critical id the roster does not hold (RANK_TOP, not cp-hotfix)": (
                rl.dispatch_rank(roster, "R1-GONE", crit) == rl.RANK_TOP
                and ci_priority.tier("R1-GONE", crit, roster, setting) != "cp-hotfix")}


def self_test_replay(cg) -> "dict[str, bool]":
    lines: list = []
    cg.replay(str(HERE / "fixtures" / "churn_3907"), cg._t("2026-12-04T21:00:00Z"), lines.append)
    p = lines[0].split() if lines else []
    world = json.loads((HERE / "fixtures" / "churn_3907" / "world.json").read_text())
    pr = next(x for x in world["prs"] if x["number"] == 3907)
    green = dict(pr, failed={k: [] for k in pr["failed"]}, verdicts=[v for v in pr["verdicts"] if v[1] == "merge"])
    t1 = cg._t("2026-12-04T21:00:00Z")
    quiet: list = []
    cg.replay(str(HERE / "fixtures" / "churn_3907"), cg._t("2026-12-05T19:55:00Z"), quiet.append)
    return {"replay: #3907 frozen at 2026-12-04T21:00Z fires CHURN-CP MAIN-ABSORB with LV 909299b6 and RR 3": (
                p[:2] == ["LEVEL", "CHURN-CP"] and p[2] == "#3907" and "MAIN-ABSORB" in p
                and set(p[p.index("MAIN-ABSORB") + 1].split(",")) == {"RR", "LV"} and "RR=3" in p
                and "LV=909299b6" in p and "score=45" in p),
            "replay perturbation: #3907's merges with a green gate and no blocks lose RR": (
                "RR" not in cg.rules(cg.counts(green, world["reds"], t1))),
            "replay null: the clean control #4106 at 2026-12-05T19:55Z is silent": (
                not any("#4106" in ln for ln in quiet) and any("#3907" in ln for ln in quiet))}


def self_test_reader(cg) -> "dict[str, bool]":
    """scan over a throwaway origin: every git read real, gh and owed-reds faked."""
    sys.path.insert(0, str(HERE.parents[2] / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_environ, throwaway_git_init
    import roster_lib
    res = {}
    with tempfile.TemporaryDirectory() as d, throwaway_git_environ():
        o, co = Path(d) / "o", Path(d) / "c"
        throwaway_git_init(o, "-q", "-b", "main")

        def g(*a, when=None):
            env = dict(os.environ, **({"GIT_COMMITTER_DATE": f"@{int(when)} +0000",
                                       "GIT_AUTHOR_DATE": f"@{int(when)} +0000"} if when else {}))
            return subprocess.run(["git", *a], cwd=o, capture_output=True, text=True, check=True, env=env).stdout.strip()

        def commit(name, text, when, msg="c"):
            (o / name).parent.mkdir(parents=True, exist_ok=True)
            (o / name).write_text(text)
            g("add", "-A")
            g("commit", "-qm", msg, when=when)
            return g("rev-parse", "HEAD")
        groups = [{"group": "G-A", "hot_files": ["hot.py", "shared.json"], "files": ["x/hot.py", "x/shared.json"],
                   "after": [], "resume": {"stage": "fixing", "branch": "fix/g-a"}},
                  {"group": "G-B", "hot_files": ["hot.py"], "files": ["x/hot.py"], "after": [],
                   "resume": {"stage": "fixing", "branch": "fix/g-b"}},
                  {"group": "G-C", "hot_files": ["shared.json"], "files": ["x/shared.json"], "after": [],
                   "resume": {"stage": "fixing", "branch": "fix/g-c"}},
                  {"group": "G-D", "after": ["G-A"], "resume": {"stage": "not-started"}},
                  {"group": "G-E", "after": ["G-A"], "resume": {"stage": "done"}}]
        # A bare `merge` is git's own text merge, no driver: x/hot.py still holds its sharer.
        (o / ".gitattributes").write_text("x/shared.json merge=ledgermerge\nx/hot.py merge\n")
        (o / roster_lib.CRITICAL_PATH_NAME).parent.mkdir(parents=True)
        (o / roster_lib.CRITICAL_PATH_NAME).write_text(json.dumps({"critical": ["G-A"]}))
        base = commit(f"{roster_lib.ROSTERS_DIR}/wave-r11-groups.json", json.dumps({"groups": groups}), NOW - 90 * H)
        g("checkout", "-qb", "fix/g-a")
        a1 = commit("a.txt", "1", NOW - 50 * H)
        g("checkout", "-q", "main")
        m2 = commit("m.txt", "2", NOW - 40 * H)
        g("checkout", "-q", "fix/g-a")
        g("merge", "-q", "--no-ff", "-m", "Merge main", "main", when=NOW - 30 * H)
        am = g("rev-parse", "HEAD")
        a3 = commit("a.txt", "3", NOW - 20 * H)
        g("update-ref", "refs/pull/11/head", a3)
        g("checkout", "-q", "--orphan", "verdict/11")
        g("rm", "-rqf", ".")
        for i, (when, subj) in enumerate([(NOW - 10 * H, f"verdict: #11 Fix review: blocked {a1} tests-red: x"),
                                          (NOW - 9 * H, f"verdict: #11 Fix review: merge {am}"),
                                          (NOW - 8 * H, "verdict: #11 a note with no verdict")]):
            commit("VERDICT.md", str(i), when, msg=subj)
        g("checkout", "-q", "-b", "side", base)
        commit("side.txt", "s", NOW - 45 * H)
        g("checkout", "-q", "-b", "fix/g-b", base)
        g("merge", "-q", "--no-ff", "-m", "Merge side", "side", when=NOW - 44 * H)
        bm = g("rev-parse", "HEAD")
        g("update-ref", "refs/pull/12/head", commit("12.txt", "x", NOW - 5 * H))
        g("checkout", "-q", "-b", "fix/g-c", base)
        g("merge", "-q", "--no-ff", "-m", "Merge main", "main", when=NOW - 80 * H)
        c_old = g("rev-parse", "HEAD")
        g("checkout", "-q", "main")
        commit("m.txt", "3", NOW - 75 * H)
        g("checkout", "-q", "fix/g-c")
        g("merge", "-q", "--no-ff", "-m", "Merge main", "main", when=NOW - 72 * H)  # exactly at the window floor
        c_lo = g("rev-parse", "HEAD")
        g("update-ref", "refs/pull/13/head", commit("13.txt", "x", NOW - 5 * H))
        g("checkout", "-q", "--orphan", "bare")
        g("rm", "-rqf", ".")
        commit("README", "no roster here", NOW - 90 * H)
        g("checkout", "-q", "-b", "badcrit", "main")
        commit(roster_lib.CRITICAL_PATH_NAME, "not json", NOW - 90 * H)
        g("checkout", "-q", "main")
        throwaway_git_clone(o, co, "-q")
        pulls = [{"number": n, "created_at": "2026-01-15T00:00:00Z", "draft": False, "head": {"sha": h, "ref": r}}
                 for n, h, r in ((11, a3, "fix/g-a"), (12, g("rev-parse", "refs/pull/12/head"), "fix/g-b"),
                                 (13, g("rev-parse", "refs/pull/13/head"), "fix/g-c"))]
        seen = []

        def fake(pulls_rc=0, reds_rc=0, extra=(), fail=None):
            def run(argv, cwd=None):
                seen.append(argv)
                if argv[0] == "git" and fail and fail in argv:
                    return 128, "fatal: the planted failure"
                if argv[0] == "gh" and "/pulls?" in argv[2]:
                    return pulls_rc, json.dumps(pulls + list(extra)) if not pulls_rc else "HTTP 502"
                if argv[0] == "gh" and "/check-runs" in argv[2]:
                    return 0, json.dumps({"check_runs": [{"name": "tests / fast (3.14, 1/4)", "status": "completed",
                                                          "conclusion": "failure"},
                                                         {"name": "gate", "status": "completed", "conclusion": "failure"}]})
                if any(str(x).endswith("merge_train.py") for x in argv):
                    return (2, "REFUSE ruleset: unreadable\n") if reds_rc else (0, "tests / fast (3.14)\ngate\n")
                return cg.sh(argv, cwd)
            return run
        cache: dict = {}
        world = cg.read_world("o/r", str(co), "origin/main", cache, NOW, fake())
        w = {p["number"]: p for p in world["prs"]}
        a = w[11]
        res["reader: first-parent commits off main, the main merge marked by its second parent"] = (
            [c[0] for c in a["commits"]] == [a3, am, a1] and [c[3] for c in a["commits"]] == [False, True, False])
        res["reader: verdict subjects parsed, a note with none skipped"] = (
            [v[1:] for v in a["verdicts"]] == [["merge", am, ""], ["blocked", a1, "tests-red"]])
        res["reader: a main merge's failed check-runs read and cached once all completed"] = (
            a["failed"] == {am: ["gate", "tests / fast (3.14, 1/4)"]} and cache[am] == a["failed"][am])
        res["reader: a two-parent commit whose second parent is off main is no main merge"] = (
            [c[0] for c in w[12]["commits"]][1:] == [bm] and w[12]["commits"][1][3] is False
            and w[12]["failed"] == {} and bm not in cache)
        res["reader: check-runs read for a main merge exactly at the window floor, none for one before it"] = (
            [c[3] for c in w[13]["commits"]] == [False, True, True] and set(w[13]["failed"]) == {c_lo}
            and c_old not in cache)
        res["reader: cp from the critical path, a dependent counted, a done one not"] = (
            a["cp"] == 1 and a["cp_dependents"] == 0 and a["other_dependents"] == 1 and w[12]["cp"] == 0)
        res["reader: a shared hot file holds its sharer, one under a merge= driver holds nobody"] = (
            a["held"] == 1 and w[12]["held"] == 1 and w[13]["held"] == 0)
        res["reader: the red set is owed-reds' output"] = world["reds"] == ["tests / fast (3.14)", "gate"]
        before = len(seen)
        cg.read_world("o/r", str(co), "origin/main", cache, NOW, fake())
        res["reader: a cached sha reads no check-runs again"] = not any(
            x[0] == "gh" and "/check-runs" in x[2] for x in seen[before:])
        for name, run in (("a pull request with no head ref (the fetch refspec missing)",
                           fake(extra=[{"number": 14, "created_at": "2026-01-15T00:00:00Z",
                                        "head": {"sha": a3, "ref": "fix/x"}}])),
                          ("gh rc 1", fake(pulls_rc=1)), ("owed-reds rc 2", fake(reds_rc=2))):
            mem, lines = Path(d) / f"mem-{len(res)}.json", []
            rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, run, lambda: (lambda: [], lambda r: None),
                         lines.append)
            res[f"UNREADABLE: {name} is exactly one line, rc 2, no memory"] = (
                rc == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE ") and not mem.exists())
        for what, fail, ref in (("roster at origin/bare", None, "origin/bare"),
                                ("critical path", None, "origin/badcrit"),
                                ("ls-remote verdict", "ls-remote", "origin/main"),
                                ("fetch", "fetch", "origin/main"),
                                ("#11 commits", "--first-parent", "origin/main"),
                                ("verdict/11", f"{cg.TMP_REF}/verdict/11", "origin/main")):
            mem, lines = Path(d) / f"mem-{len(res)}.json", []
            rc = cg.scan("o/r", str(co), str(mem), ref, NOW, fake(fail=fail), lambda: (lambda: [], lambda r: None),
                         lines.append)
            res[f"UNREADABLE: a failed {what} read is exactly one line naming it, rc 2, no memory"] = (
                rc == 2 and len(lines) == 1 and lines[0].startswith(f"churn: UNREADABLE {what}") and not mem.exists())
        mem, lines = Path(d) / "bad-mem.json", []
        mem.write_text("{not json")
        rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, fake(), lambda: (lambda: [], lambda r: None),
                     lines.append)
        res["UNREADABLE: a memory file that does not parse is one line, rc 2, the file untouched"] = (
            rc == 2 and len(lines) == 1 and lines[0].startswith(f"churn: UNREADABLE memory {mem}")
            and mem.read_text() == "{not json")
        mem, lines = Path(d) / "new" / "dir" / "mem.json", []
        rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, fake(), lambda: (lambda: [], lambda r: None),
                     lines.append)
        lv = [ln for ln in lines if ln.startswith("LEVEL ")]
        res["scan: a readable pass levels and emits #11's stale merge verdict (LV), #12 and #13 silent, memory written"] = (
            rc == 0 and len(lv) == 1 and lv[0].startswith(f"LEVEL CHURN-CP #11 {a3[:8]} ep=1 score=35 HEAD-CHURN LV ")
            and lines[1:] == [lv[0][len("LEVEL "):]] and mem.exists())
        written = json.loads(mem.read_text()) if mem.exists() else {}
        res["scan: the memory, under a directory it creates, holds #11 flagged at ep 1 and the check cache, keys sorted"] = (
            written.get("prs", {}).get("11", {}).get("flagged") is True and written["prs"]["11"]["ep"] == 1
            and set(written.get("checks", {})) == set(cache) and mem.read_text() == json.dumps(written, sort_keys=True))
    return res


MUTANTS = {
    "b72_threshold": ('("B72", c["B72"] >= B72_MIN)', '("B72", c["B72"] > B72_MIN)', "B72: three blocked verdicts in 72 h fire"),
    "b24_threshold": ('("B24", c["B24"] >= B24_MIN)', '("B24", c["B24"] > B24_MIN)',
                      "B24: two blocked verdicts of one class in 24 h fire"),
    "b24_one_class": ('by = collections.Counter(v[3] for v in blocked if v[0] >= day)',
                      'by = collections.Counter("" for v in blocked if v[0] >= day)',
                      "B24 null: three blocks of three classes in 24 h are no B24"),
    "b24_day": ("day = max(lo, now - DAY_S)", "day = lo", "B24 null: two of one class 25 h ago are no B24"),
    "h72_threshold": ('("H72", c["H72"] >= H72_MIN)', '("H72", c["H72"] > H72_MIN)', "H72: fifteen pushes fire"),
    "h72_gap": ("t - ts[i - 1] > PUSH_GAP_S", "t - ts[i - 1] > 0", "H72 null: thirty commits 599 s apart are a few pushes"),
    "rr_threshold": ('("RR", c["RR"] >= RR_MIN)', '("RR", c["RR"] > RR_MIN)',
                     "RR: three main merges red on an owed tests job fire"),
    "rr_red_filter": ('if red.startswith(RED_PREFIXES) and red not in EXCLUDED_REDS]', 'if True]',
                      "RR null: mutation, the gate, an unprefixed and an unowed red count nothing"),
    "rr_red_dropped": ("(red_hit(pr[\"failed\"].get(c[0], []), reds) or c[0] in named)", "(c[0] in named)",
                       "RR: three main merges red on an owed tests job fire"),
    "rr_leg_boundary": ('and name[len(red.removesuffix(")")):][:1] in (",", " ", ")"))', ")",
                        "red_hit: a matrix leg of an owed red counts, a longer name does not"),
    "lo_floor": ("lo = max(pr[\"created\"], now - WINDOW_S)", "lo = now - WINDOW_S",
                 "window: blocked verdicts older than the pull request count nothing"),
    "future_ignored": ("vs = [v for v in pr[\"verdicts\"] if lo <= v[0] <= now]",
                       "vs = [v for v in pr[\"verdicts\"] if lo <= v[0]]", "replay: a verdict after now counts nothing"),
    "lv_age": ("now - newest[0] >= LV_AGE_S", "now - newest[0] >= 0", "LV null: the same verdict 5 h old does not"),
    "lv_head": ("newest[2] != head and", "", "LV null: a merge verdict at the live head does not"),
    "emission_key": ("        if m.get(\"key\") != k:", "        if m.get(\"key\") is None:", "emission: a new head re-emits"),
    "ep_increment": ('m.update(ep=m["ep"] + 1, flagged=True, key=None)', 'm.update(ep=1, flagged=True, key=None)',
                     "emission: a re-flag at an earlier key prints at ep=2, its CLEAR differs by ep"),
    "reminder": ('tell = f" remind={r}" if r > m["remind"] else None', "tell = None",
                 "emission: the reminder bucket re-emits with remind=1"),
    "unreadable_partial": ("    except Unreadable as e:\n        out(f\"churn: UNREADABLE {e}\")\n        return 2\n    mem",
                           "    except Unreadable as e:\n        out(f\"churn: UNREADABLE {e}\")\n        out(\"LEVEL x\")\n"
                           "        return 2\n    mem", "UNREADABLE: gh rc 1 is exactly one line, rc 2, no memory"),
    "owed_reds_rc": ("    if rc != 0:\n        raise Unreadable(f\"owed-reds", "    if False:\n        raise Unreadable(f\"owed-reds",
                     "UNREADABLE: owed-reds rc 2 is exactly one line, rc 2, no memory"),
    "merge_driver": ('not in NO_DRIVER', 'in ()',
                     "reader: a shared hot file holds its sharer, one under a merge= driver holds nobody"),
    "pre_b": ('if not pr["cp"] or not c["merge_at_head"]:', 'if not pr["cp"]:',
              "action: a newest verdict off the live head adds nothing and owes nothing"),
    "pre_c": ("            if stops():", "            if False:",
              "action: an open train-stop adds nothing, the line owes front-owed train-stop"),
    "pre_d": ("if not live or not os.path.isdir(live):", "if False:",
              "action: no live train adds nothing and starts nothing, front-owed no-live-train"),
    "only_flag": ('"--front", "--only", "--checkout"', '"--front", "--checkout"',
                  "action: all four preconditions run exactly one train.sh add --front --only into the live train"),
    "add_rc": ('if rc != 0 or "ADD REFUSED" in out:', 'if "ADD REFUSED" in out:',
               "action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"),
    "tried_pair": ("        if pair in tried:\n            return tails\n", "",
                   "action: a second pass at the same (n, head40) adds nothing"),
    "rate_classify": ("        raise RateLimited(what, wait)\n", "        pass\n",
                      "backoff: a primary-limit 403 on the open pull requests is one UNREADABLE line naming the reset, rc 2"),
    "rate_reset_arith": ("until = now + e.wait_s", "until = now",
                         "backoff: after a primary-limit 403, a pass before the reset is one held line and zero calls"),
    "rate_held": ("    if now < held:", "    if False:",
                  "backoff: after a 429, a pass before the reset is one held line and zero calls"),
    "rate_held_boundary": ("    if now < held:", "    if now <= held:",
                           "backoff: a pass exactly at the reset reads, levels and clears not-before"),
    "rate_cleared": ("held = mem.pop(NOT_BEFORE, now)", "held = mem.get(NOT_BEFORE, now)",
                     "backoff: a pass past the reset reads, levels and clears not-before"),
    "rate_persisted": ("        save(memory, dict(mem, **{NOT_BEFORE: until}))\n", "",
                       "backoff: after a secondary-limit 403, a pass before the reset is one held line and zero calls"),
}


def run(target: Path) -> int:
    cg = load(target, "churn_guard_under_test")
    res = cases(cg)
    failed = 0
    for name, ok in res.items():
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")
        failed += not ok
    total = len(res)
    src = target.read_text()
    with tempfile.TemporaryDirectory() as d:
        for i, (mname, (old, new, case)) in enumerate(MUTANTS.items()):
            total += 1
            if src.count(old) != 1 or case not in res:
                print(f"  FAIL mutant {mname}: its site appears {src.count(old)} times or its case is unknown")
                failed += 1
                continue
            p = Path(d) / f"m{i}.py"
            p.write_text(src.replace(old, new))
            try:
                killed = cases(load(p, f"churn_guard_m{i}")).get(case) is False
            except Exception as e:  # a crash is no kill
                print(f"    mutant {mname} crashed: {e.__class__.__name__}: {e}")
                killed = False
            print(f"  {'ok  ' if killed else 'FAIL'} mutant {mname} killed by: {case}")
            failed += not killed
    print(f"churn_guard self-test: {total} checks, {failed} failed")
    if failed:  # raised here, so the exit status does not rest on churn_guard.py's own `sys.exit(main())` line
        raise SystemExit(1)
    return 0


if __name__ == "__main__":  # a second entry, so a mutant of churn_guard.py's own `__main__` lines meets a check
    sys.path.insert(0, str(HERE))
    sys.exit(run(HERE / "churn_guard.py"))
