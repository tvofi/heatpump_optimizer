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

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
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
    calls, level, _, _, _ = acted(cp_pr, live=None)
    res["action: no live train adds nothing and starts nothing, front-owed no-live-train"] = (
        calls == [] and level[0].endswith(" front-owed no-live-train"))
    off_head = dict(cp_pr, verdicts=[[NOW - 20 * H, "merge", sha(990), ""], [NOW - 30 * H, "merge", sha(901), ""]])
    calls, level, _, _, _ = acted(off_head)
    res["action: a newest verdict off the live head adds nothing and owes nothing"] = (
        calls == [] and "front-owed" not in level[0])
    newer_block = dict(cp_pr, verdicts=v_head + [[NOW - 2 * H, "blocked", sha(901), "x"]])
    res["action: a newer blocked verdict at the head adds nothing"] = acted(newer_block)[0] == []
    calls, level, _, mem3, _ = acted(cp_pr, rc=2, out="mandate: none\ntrain.sh: checkout behind origin/main\n")
    calls4 = acted(cp_pr, mem=mem3)[0]
    res["action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"] = (
        len(calls) == 1 and level[0].endswith(" front-owed add-rc2") and len(calls4) == 1)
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

    res.update(self_test_reader(cg))
    res.update(self_test_ci_priority())
    res.update(self_test_replay(cg))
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
        (o / ".gitattributes").write_text("x/shared.json merge=ledgermerge\n")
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
        for n, br in ((12, "fix/g-b"), (13, "fix/g-c")):
            g("checkout", "-q", "-b", br, base)
            g("update-ref", f"refs/pull/{n}/head", commit(f"{n}.txt", "x", NOW - 5 * H))
        g("checkout", "-q", "main")
        throwaway_git_clone(o, co, "-q")
        pulls = [{"number": n, "created_at": "2026-01-15T00:00:00Z", "draft": False, "head": {"sha": h, "ref": r}}
                 for n, h, r in ((11, a3, "fix/g-a"), (12, g("rev-parse", "refs/pull/12/head"), "fix/g-b"),
                                 (13, g("rev-parse", "refs/pull/13/head"), "fix/g-c"))]
        seen = []

        def fake(pulls_rc=0, reds_rc=0, extra=()):
            def run(argv, cwd=None):
                seen.append(argv)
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
            a["failed"] == {am: ["gate", "tests / fast (3.14, 1/4)"]} and cache == {am: a["failed"][am]})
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
        mem, lines = Path(d) / "mem.json", []
        rc = cg.scan("o/r", str(co), str(mem), "origin/main", NOW, fake(), lambda: (lambda: [], lambda r: None),
                     lines.append)
        lv = [ln for ln in lines if ln.startswith("LEVEL ")]
        res["scan: a readable pass levels and emits #11's stale merge verdict (LV), #12 and #13 silent, memory written"] = (
            rc == 0 and len(lv) == 1 and lv[0].startswith(f"LEVEL CHURN-CP #11 {a3[:8]} ep=1 score=35 HEAD-CHURN LV ")
            and lines[1:] == [lv[0][len("LEVEL "):]] and mem.exists())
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
    "merge_driver": ('not in ("unspecified", "unset", "")', 'in ()',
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
    return 1 if failed else 0
