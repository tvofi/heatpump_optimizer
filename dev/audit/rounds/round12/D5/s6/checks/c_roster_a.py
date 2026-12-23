"""Executed checks for tools/audit/seat/roster_lib.py, units at lines up to 841."""
import ast
import contextlib
import importlib.util
import inspect
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import roster_lib as M
import roster_edit as E
import roster_sync as S
import topic_grammar as TG

F = "tools/audit/seat/roster_lib.py"
ROOT = Path.cwd()
CHECKS = {}


def unit(uid, truth="", flags=(), why=""):
    def reg(fn):
        CHECKS[F + "#" + uid] = {"check": fn, "flags": set(flags), "why": why}
        if truth:
            CHECKS[F + "#" + uid]["truth"] = truth
        return fn
    return reg


def src(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def exists(*rels):
    missing = [r for r in rels if not (ROOT / r).exists()]
    assert not missing, f"not in the tree: {missing}"


def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, str(ROOT / rel))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def refused(fn, exc=Exception):
    try:
        quiet(fn)
    except exc as e:
        return str(e) or type(e).__name__
    return None


def git(repo, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t",
               GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
               GIT_COMMITTER_EMAIL="t@example.invalid")
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env)
    assert r.returncode == 0, f"fixture git {args} failed: {r.stderr}"
    return r.stdout.strip()


def commit(repo, files, msg="c"):
    for rel, text in files.items():
        p = Path(repo) / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "--allow-empty", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


@contextlib.contextmanager
def repo(files=None):
    with tempfile.TemporaryDirectory() as d:
        git(d, "init", "-q", "-b", "main")
        if files is not None:
            commit(d, files)
        yield d


def G(gid, stage="not-started", after=(), **kw):
    return {"group": gid, "after": list(after), "resume": {"stage": stage}, **kw}


R = "dev/programme/rosters/"


def rost(*groups):
    return json.dumps({"groups": list(groups)})


def every_group():
    for p in sorted((ROOT / R).glob("wave-*-groups.json")) + sorted((ROOT / "dev/archive/rosters").glob("*.json")):
        for g in json.loads(p.read_text(encoding="utf-8")).get("groups", []):
            yield p.name, g


def pr(head, state="MERGED", sha="a" * 40, number=7):
    kw = dict(number=number, head=head, state=state, merge_commit=sha)
    params = inspect.signature(S.PR).parameters
    for name, p in params.items():
        if name not in kw and p.default is inspect.Parameter.empty:
            kw[name] = ""
    return S.PR(**{k: v for k, v in kw.items() if k in params})


def derived(stage, state="MERGED", **kw):
    ch = S.derive({"groups": [G("R9-A", stage, **kw)]}, [pr("handoff/r9-a", state)])[0]
    return ch[0] if ch else None


def new_stage(change):
    return None if change is None else change[1]


@unit("d0dce9e6e5", "open means stage not in CLOSED_STAGES: absorbed, refused and deferred are not in "
      "DONE_STAGES and are not open")
def c_d0dce9e6e5():
    # The export strips earlier audit rounds. The baseline does hold
    # dev/audit/rounds/round9/fixplan/gen.py and it defines longest_chain().
    wrong = [s for s in M.STAGES if M.is_open(G("A", s)) != (s not in M.DONE_STAGES)]
    assert not wrong, f"is_open differs from 'stage not in DONE_STAGES' on {wrong}"
    return "open rule holds"


@unit("8d5636d47a")
def c_8d5636d47a():
    assert TG.ref_topic("R9-A") == "r9-a" and TG.ref_topic(None) == ""
    assert "# noqa: E402" in src(F)
    saved = TG.ref_topic
    try:
        TG.ref_topic = lambda gid: "via-grammar"
        assert M.branch_of(G("R9-A")) == "handoff/via-grammar"
    finally:
        TG.ref_topic = saved
    return "the ref name here is composed by topic_grammar.ref_topic"


@unit("927bf2ab5f", "roster_sync.derive writes the disposition carries-open from a merged pull request "
      "when a carry is pending")
def c_927bf2ab5f():
    exists("dev/audit/rca/R10-N-vocabulary-drift.md", "tools/audit/seat/roster_edit.py",
           "tools/audit/seat/roster_sync.py", "tools/plan/replan.py")
    assert set(M.STAGES) == {w for w, _ in M.STAGE_KIND}
    assert {k for _, k in M.STAGE_KIND} == {"derivable", "live-claim", "done", "disposition"}
    ro = {"groups": [G("A")]}
    assert refused(lambda: E.op_set_stage(ro, "A", "bogus", None)), "set-stage accepted bogus"
    assert refused(lambda: E.op_set_resume(ro, "A", "stage", "bogus")), "set-resume accepted bogus"
    assert S.DERIVABLE_STAGES is M.DERIVABLE and S.PROTECTED_STAGES is M.DISPOSITION
    for s in M.LIVE_CLAIM:
        assert derived(s, "OPEN") is None, f"{s} rewritten while open"
        assert new_stage(derived(s)) == "done", f"{s} not closed on merge"
    for s in M.DONE_STAGES + M.DISPOSITION:
        assert derived(s) is None and derived(s, "OPEN") is None, f"{s} rewritten"
    got = new_stage(derived("in-progress", carry=["owed"]))
    assert dict(M.STAGE_KIND)[got] != "disposition", f"a repository read derived the disposition {got!r}"
    return "stage kinds hold"


@unit("67ab33395c")
def c_67ab33395c():
    kinds = dict(M.STAGE_KIND)
    assert kinds["design"] == kinds["design-review"] == "derivable"
    assert len(M.LIVE) == 4 and not {"design", "design-review"} & set(M.LIVE)
    assert not {"design", "design-review"} & set(M.LIVE_CLAIM)
    for s in ("design", "design-review"):
        assert S.derive({"groups": [G("R9-A", s)]}, [])[0] == [], f"{s} rewritten with no pull request"
    return "derivable, not live, untouched with no pull request"


@unit("c78b2eb73a")
def c_c78b2eb73a():
    assert M.STAGES == tuple(w for w, _ in M.STAGE_KIND)
    for s in M.STAGES:
        assert E._stage_why(s, "", "A") is None, f"writer refuses {s}"
    assert E._stage_why("x", "", "A")
    return f"{len(M.STAGES)} words, in registry order"


@unit("d054883d20")
def c_d054883d20():
    assert M.DERIVABLE == tuple(w for w, k in M.STAGE_KIND if k != "disposition")
    for s in M.DISPOSITION + ("bogus",):
        ch, skips, _ = S.derive({"groups": [G("R9-A", s)]}, [pr("handoff/r9-a")])
        assert not ch and skips and skips[0][1] == s, f"{s}: {ch} {skips}"
    printed = src("tools/audit/seat/roster_sync.py")
    assert re.search(r"for [^\n]* in skips", printed) and "print(" in printed
    return "non-derivable stages are skipped and listed"


@unit("c6644b010e")
def c_c6644b010e():
    assert set(M.LIVE_CLAIM) == {"review", "in-review"}
    for s in M.LIVE_CLAIM:
        assert derived(s, "OPEN") is None and derived(s, "CLOSED") is None
        assert new_stage(derived(s)) == "done"
    return str(M.LIVE_CLAIM)


@unit("13181cf03a", "DONE_STAGES is done and rca-done only; absorbed, refused and deferred are not in it yet close "
      "a group (is_open False, gates False for absorbed and refused)")
def c_13181cf03a():
    bad = [s for s in M.STAGES if s not in M.DONE_STAGES and not M.is_open(G("A", s))]
    assert not bad, f"stages outside DONE_STAGES that do not keep the group open: {bad}"
    return str(M.DONE_STAGES)


@unit("c41d3a75cb", "the after-edge closure (gates) reads RELEASING_STAGES: deferred still gates, refuted does not")
def c_c41d3a75cb():
    assert set(M.CLOSED_STAGES) == set(M.DONE_STAGES) | {"absorbed", "refused", "deferred"}
    assert all(not M.is_open(G("A", s)) for s in M.CLOSED_STAGES) and M.is_open(G("A", "refuted"))
    assert all(not M.carry_receivable(G("A", s, issues=[1])) for s in M.CLOSED_STAGES)
    for s in ("absorbed", "refused", "deferred"):
        assert s in M.DISPOSITION and derived(s) is None
    diff = [s for s in M.STAGES if M.gates(G("A", s)) != (s not in M.CLOSED_STAGES)]
    assert not diff, f"the after-edge closure differs from CLOSED_STAGES on {diff}"
    return "one set"


@unit("21c6a5385c")
def c_21c6a5385c():
    assert len(M.KINDS) == len(set(M.KINDS)) == 21
    r10 = json.loads(src(R + "wave-r10-groups.json"))["groups"]
    r11 = json.loads(src(R + "wave-r11-groups.json"))["groups"]
    used = {g.get("kind") for g in r10 + r11} - {None}
    assert used <= set(M.KINDS), f"roster kinds outside KINDS: {used - set(M.KINDS)}"
    none = sum(g.get("kind") is None for g in r10)
    assert none == 3, f"{none} r10 groups carry none"
    assert '"owner-step"' in src(F)
    sc = src("tools/audit/seat/scorecard.py")
    assert '("bug", "hotfix")' in sc
    assert '"doc"' in src("tools/plan/replan.py")
    ro = {"groups": [G("A")]}
    assert refused(lambda: E.op_set_field(ro, "A", "kind", "bugfix"))
    return f"21 kinds; {len(used)} used by the r10/r11 rosters in the tree"


@unit("b20c9d83c4", "carries-open is a disposition that closing_stage derives: roster_sync writes it on a merge with a pending carry")
def c_b20c9d83c4():
    assert M.DISPOSITION == tuple(w for w, k in M.STAGE_KIND if k == "disposition")
    for s in M.DISPOSITION:
        assert derived(s) is None and derived(s, "OPEN") is None
    got = new_stage(derived("review", carry=["owed"]))
    assert got not in M.DISPOSITION, f"derive() wrote the disposition {got!r}"
    return "never derived"


@unit("e41163b70f", "the reconciler records in-progress only; roster_sync.derive never writes fixing")
def c_e41163b70f():
    rp = load("tools/plan/replan.py", "replan_for_c_roster_a")
    assert M.LIVE == rp.LIVE_STAGES, f"{M.LIVE} vs {rp.LIVE_STAGES}"
    assert set(M.LIVE) == set(M.LIVE_CLAIM) | {"in-progress", "fixing"}
    assert not {"handoff", "in-flight"} & set(M.LIVE)
    wrote = {new_stage(derived(s, st)) for s in M.STAGES for st in ("OPEN", "MERGED", "CLOSED")}
    assert {"in-progress", "fixing"} <= wrote, f"stages the reconciler writes: {sorted(x for x in wrote if x)}"
    return str(M.LIVE)


@unit("3afef1dd4e", "an unpriced size raises PlanError naming the size, not KeyError; "
      "tests/closure.py records replan.py and durations.json in the closure although tools/plan/ is INERT")
def c_3afef1dd4e():
    exists(M.DURATIONS, "tests/closure.py")
    rp = load("tools/plan/replan.py", "replan_for_c_roster_a2")
    d = M.read_durations(ROOT)
    assert M.sizes(d) == tuple(d["sizes_hours"])
    err = None
    try:
        rp.group_hours(G("A", size="ZZ", kind="defect"), d, False, "fx")
    except Exception as e:
        err = type(e).__name__
    assert err == "KeyError", f"an unpriced size raises {err}"
    assert '"tools/plan/",' in src("tests/closure.py")
    return "one vocabulary"


@unit("c3dd5596bc")
def c_c3dd5596bc():
    with tempfile.TemporaryDirectory() as d:
        assert refused(lambda: M.read_durations(d), M.SchemaError)
        p = Path(d) / M.DURATIONS
        p.parent.mkdir(parents=True)
        p.write_text("{not json", encoding="utf-8")
        assert refused(lambda: M.read_durations(d), M.SchemaError)
    for model in ({}, {"sizes_hours": None}, None):
        assert refused(lambda: M.sizes(model), M.SchemaError), f"{model!r} gave a vocabulary"
    assert "invalid input returns `None` or refuses, never a guess" in src("dev/governance/roles/fixer.md")
    return "missing or unreadable size model refuses"


@unit("03f3abe8c5")
def c_03f3abe8c5():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / M.DURATIONS
        p.parent.mkdir(parents=True)
        p.write_text('{"sizes_hours": {"Q": 1}}')
        assert M.read_durations(d) == {"sizes_hours": {"Q": 1}}
    return "reads <root>/" + M.DURATIONS


@unit("64922132dd", flags=("C3",), why="the one return statement is tuple(durations['sizes_hours'])")
def c_64922132dd():
    assert M.sizes({"sizes_hours": {"b": 1, "a": 2}, "x": 1}) == ("b", "a")
    return "('b', 'a')"


@unit("6377e450dc")
def c_6377e450dc():
    rp, ed = src("tools/plan/replan.py"), src("tools/audit/seat/roster_edit.py")
    assert "def group_hours" in rp and "roster_lib.owner_price(group)" in rp
    assert "roster_lib.owner_price_why(" in ed and "set-price" in ed
    assert "owner_price_why(m, c)" in inspect.getsource(M.owner_price)
    ro = {"groups": [G("A")]}
    assert refused(lambda: E.op_set_price(ro, "A", "0", "cite"))
    quiet(E.op_set_price, ro, "A", "30", "the words")
    assert M.owner_price(ro["groups"][0]) == (30.0, "the words")
    return "writer and reader share owner_price_why"


@unit("04d4c1242d")
def c_04d4c1242d():
    for m in (True, False, 0, -1, "5", None, float("nan"), float("inf")):
        assert M.owner_price_why(m, "c"), f"{m!r} accepted"
    for c in ("", "  ", None, 3):
        assert M.owner_price_why(1, c), f"cite {c!r} accepted"
    assert M.owner_price_why(1, "c") is None and M.owner_price_why(0.5, "c") is None
    return "positive finite number and non-blank text only"


@unit("fd49df093b")
def c_fd49df093b():
    assert M.owner_price({}) is None
    assert M.owner_price({"owner_price_minutes": 5, "owner_price_cite": " w "}) == (5.0, "w")
    for g in ({"owner_price_minutes": 5}, {"owner_price_cite": "w"},
              {"owner_price_minutes": 0, "owner_price_cite": "w"}):
        assert refused(lambda: M.owner_price(g), M.SchemaError), f"{g} read as no price"
    return "None, pair, or SchemaError"


@unit("cd97f1fa62")
def c_cd97f1fa62():
    exists(R, "tests/layout.json", "tools/policy/brief_lint.mjs", "tools/policy/check-wave-script.mjs",
           R + "wave-r10-groups.json", R + "wave-r9-groups.json")
    assert "dev/programme/rosters/*.json" in src("tests/layout.json")
    assert r"wave-.*-groups\.json" in src("tools/policy/brief_lint.mjs")
    assert ".claude/workflows" in src("tools/policy/check-wave-script.mjs")
    names = ["wave-r9-groups.json", "wave-r10-groups.json"]
    assert M.newest_roster(names) == R + "wave-r10-groups.json"
    with repo({R + names[0]: rost(), R + names[1]: rost()}) as d:
        assert M.roster_path(d) == R + names[1] == M.roster_path(d, "HEAD")
        assert M.roster_path(d, "HEAD", R + names[0]) == R + names[0]
        assert git(d, "show", "HEAD:" + R + names[0])
    with tempfile.TemporaryDirectory() as d:
        assert refused(lambda: M.roster_path(d), M.RosterNotFound)
    hits = []
    for p in sorted((ROOT / "tools").rglob("*.py")):
        rel = p.relative_to(ROOT).as_posix()
        hits += [h for h in M.round_literal_hits(rel, p.read_text(encoding="utf-8")) if "wave-r" in h]
    assert not hits, f"tools with a roster path of their own: {hits}"
    return "newest round as integer; override wins; none refuses"


@unit("2abb1a938a")
def c_2abb1a938a():
    assert M.MAIN_REF == "origin/main"
    ref, note = M.default_roster_ref(lambda argv: (1, ""))
    assert ref == "origin/main" and note
    return "fallback reader is origin/main"


@unit("1298d71ea0")
def c_1298d71ea0():
    def g(argv):
        return (0, R + "wave-r10-groups.json") if argv[0] == "ls-tree" else (0, "")
    assert M.default_roster_ref(g) == ("origin/handoff/audit-r10-roster", "")
    return "default is the round branch"


@unit("adb8cef1be")
def c_adb8cef1be():
    with repo({R + "wave-r9-groups.json": rost()}) as d:
        for call in (lambda: M.roster_path(d, override=R + "wave-r10-groups.json"),
                     lambda: M.roster_path(d, "HEAD", R + "wave-r10-groups.json"),
                     lambda: M.show_roster(d, "nope")):
            assert refused(call, M.RosterNotFound), "fell back instead of refusing"
    return "refuses, no fallback"


@unit("5adcf40696")
def c_5adcf40696():
    assert M.roster_round("a/b/wave-r10-groups.json") == 10
    assert refused(lambda: M.roster_round("wave-ux-groups.json"), M.RosterNotFound)
    return "10"


@unit("f4dd713e60")
def c_f4dd713e60():
    rx = re.compile(M.GROUP_NAME)
    assert not M.GROUP_NAME.startswith(("^", r"\A")) and not M.GROUP_NAME.endswith(("$", r"\Z"))
    for ok in ("R9-F1.10", "R11-SEAM-store-cells", "R8-I1a"):
        assert rx.fullmatch(ok), ok
    assert not rx.search("CI-only")
    bad = sorted({g["group"] for _, g in every_group() if "-" in g["group"] and not rx.fullmatch(g["group"])})
    assert not bad, f"dashed roster ids it misses: {bad[:8]} ({len(bad)})"
    return "every dashed roster id matches"


@unit("41ca41fc3b")
def c_41ca41fc3b():
    assert M.group_round("R11-PRE-X") == 11 and M.group_round("PRE-X") is None and M.group_round("xR9-A") is None
    assert "roster_lib.group_round(" in src("tools/plan/replan.py")
    return "11 / None"


@unit("58c66f8c24")
def c_58c66f8c24():
    ro = {"groups": [G("R11-A"), G("R12-PRE"), G("R13-B"), G("X")]}
    assert list(M.next_round_groups(ro, 11)) == ["R12-PRE", "R13-B"]
    rp = src("tools/plan/replan.py")
    assert "roster_lib.round_roster(roster, round_n)" in rp
    assert "round_roster" in src("tools/audit/seat/plan_page.py")
    return "later rounds only; plan and page leave them out"


@unit("6c12d5da7e", flags=("C3",), why="name, parameters and the filter line state it")
def c_6c12d5da7e():
    ro = {"groups": [G("R11-A"), G("R12-B"), G("X")], "k": 1}
    got = M.round_roster(ro, 11)
    assert [g["group"] for g in got["groups"]] == ["R11-A", "X"] and got["k"] == 1
    return "R11-A, X"


@unit("a5c9f9d687")
def c_a5c9f9d687():
    assert M.newest_roster(["x/wave-r9-groups.json", "wave-r10-groups.json", "a"]) == R + "wave-r10-groups.json"
    assert M.newest_roster(["a", "wave-ux-groups.json"]) is None and M.newest_roster([]) is None
    return "highest round, under ROSTERS_DIR"


@unit("c08f1b7575")
def c_c08f1b7575():
    def obj(d, spec):
        h = git(d, "rev-parse", spec)
        return Path(d) / ".git/objects" / h[:2] / h[2:]
    with repo({"a/b.txt": "unique-blob-x\n"}) as d:
        assert M.blob_at(d, "HEAD", "a/b.txt") == (True, "")
        assert M.blob_at(d, "HEAD", "a/none") == (False, "")
        r = M.blob_at(d, "nope", "a/b.txt")
        assert r[0] is None and r[1]
        obj(d, "HEAD:a/b.txt").unlink()
        assert M.blob_at(d, "HEAD", "a/b.txt") == (True, ""), "unreadable blob"
        assert M._git(d, "cat-file", "-e", "HEAD:a/b.txt").returncode != 0
        assert M._git(d, "cat-file", "-e", "HEAD:a/none").returncode != 0
        obj(d, "HEAD:a").unlink()
        r = M.blob_at(d, "HEAD", "a/b.txt")
        assert r[0] is None and r[1], f"unreadable tree gave {r}"
    return "(True), (False), (None, why)"


@unit("102bd7e0b0")
def c_102bd7e0b0():
    a, b = R + "wave-r9-groups.json", R + "wave-r10-groups.json"
    with repo({a: rost()}) as d:
        (Path(d) / b).write_text(rost())
        assert M.roster_path(d) == b and M.roster_path(d, "HEAD") == a
        assert M.roster_path(d, override=a) == a
        for call in (lambda: M.roster_path(d, override="x.json"), lambda: M.roster_path(d, "HEAD", b)):
            assert refused(call, M.RosterNotFound)
    return "override, else newest at ref or on disk"


@unit("f469a280a1")
def c_f469a280a1():
    a, b = R + "wave-r9-groups.json", R + "wave-r10-groups.json"
    with repo({a: rost(G("OLD")), b: rost(G("NEW"))}) as d:
        assert M.show_roster(d, "HEAD")["groups"][0]["group"] == "NEW"
        assert M.show_roster(d, "HEAD", a)["groups"][0]["group"] == "OLD"
        assert refused(lambda: M.show_roster(d, "HEAD", "nope.json"), M.RosterNotFound)
    return "newest, or the given path; absent path refuses"


@unit("3dffa14d75")
def c_3dffa14d75():
    b = "tvofi, 2026-10-04 (note): Do the thing. More."
    assert M.one_line_brief({"brief": b}) == "Do the thing."
    assert M.one_line_brief({"brief": "Do the thing. More."}) == "Do the thing."
    return "header stripped when present"


@unit("90bf055596")
def c_90bf055596():
    assert M.round_branch(R + "wave-r10-groups.json") == "handoff/audit-r10-roster"
    return "handoff/audit-r10-roster"


@unit("d563b864e1")
def c_d563b864e1():
    with repo({"f": "x"}) as d:
        run = M.git_in(d)
        assert run(["rev-parse", "HEAD"]) == (0, git(d, "rev-parse", "HEAD") + "\n")
        code, out = run(["rev-parse", "--verify", "nope"])
        assert code != 0 and "fatal" in out
    return "(rc, output)"


@unit("800cacb1fe")
def c_800cacb1fe():
    seen = []

    def ok(argv):
        seen.append(argv)
        return 0, f"{R}wave-r9-groups.json\n{R}wave-r10-groups.json\n"
    assert M.round_ref(ok) == "origin/handoff/audit-r10-roster"
    assert len(seen) == 1 and M.MAIN_REF in seen[0], f"calls {seen}"
    assert M.round_ref(lambda a: (128, "fatal")) is None and M.round_ref(lambda a: (0, "")) is None
    return "names the ref without checking it"


@unit("0facecb634", "ci_priority.py, ci_pause.py, outside_intake.py and cancel_superseded.py take the ref with "
      "[0] or `ref, _` and drop the note, so they read a stale roster silently")
def c_0facecb634():
    def g(rev, diff):
        def run(argv):
            if argv[0] == "ls-tree":
                return 0, R + "wave-r10-groups.json"
            return (rev if argv[0] == "rev-parse" else diff), ""
        return run
    b = "origin/handoff/audit-r10-roster"
    assert M.default_roster_ref(g(0, 0)) == (b, "")
    ref, note = M.default_roster_ref(g(1, 0))
    assert ref == M.MAIN_REF and "absent" in note
    ref, note = M.default_roster_ref(g(0, 1))
    assert ref == b and "not merged" in note
    silent = [p for p, pat in (("tools/audit/seat/ci_priority.py", r"default_roster_ref\(rl\.git_in\(root\)\)\[0\]"),
                               ("tools/audit/seat/ci_pause.py", r"default_roster_ref\(rl\.git_in\(str\(root\)\)\)\[0\]"),
                               ("tools/pr/cancel_superseded.py", r"default_roster_ref\(rl\.git_in\(str\(root\)\)\)\[0\]"),
                               ("tools/audit/seat/outside_intake.py", r"ref, _ = roster_lib\.default_roster_ref"))
              if re.search(pat, src(p))]
    assert not silent, f"callers that discard the note: {silent}"
    return "every caller prints the note"


@unit("129ea2638e")
def c_129ea2638e():
    assert M.reader_ref("/nonexistent", "given") == "given"
    with repo({"f": "x"}) as d:
        err, out = io.StringIO(), io.StringIO()
        with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
            got = M.reader_ref(d, None)
        assert got == M.MAIN_REF and "roster_lib:" in err.getvalue() and not out.getvalue()
    return "given ref, else default with note on stderr"


@unit("bf1457164f")
def c_bf1457164f():
    n = "audit-" + "r10"
    plants = {"argparse default": f"ap.add_argument('--x', default='{n}')",
              "argparse help": f"ap.add_argument('--x', help='{n}')",
              "parameter default": f"def f(a='{n}'): pass",
              "parameter fallback": f"def f(a):\n    if not a:\n        a = '{n}'",
              "or fallback": f"def f(a):\n    return a or '{n}'",
              ".get fallback": f"def f(a):\n    return a.get('k', '{n}')",
              "conditional fallback": f"def f(a):\n    return a if a else '{n}'",
              "module constant": f"X = '{n}'",
              "docstring default": f'def f():\n    """the default is {n}"""'}
    for shape, s in plants.items():
        got = M.round_literal_hits("tools/a.py", s)
        assert got and shape in got[0], f"{shape}: {got}"
    for word in ("wave-" + "r3", "round" + "4"):
        assert M.round_literal_hits("tools/a.py", f"X = '{word}'")
    assert not M.round_literal_hits("tools/a.py", f"def self_test(a='{n}'): pass")
    assert not M.round_literal_hits("tools/round9/a.py", f"X = '{n}'")
    assert not M.round_literal_hits("tools/release/stamp.py", f"REGISTER_DIR = '{n}'")
    assert M.round_literal_hits("tools/release/stamp.py", f"OTHER = '{n}'")
    assert M.round_literal_hits("tools/a.py", f"REGISTER_DIR = '{n}'")
    hits = []
    for p in sorted((ROOT / "tools").rglob("*.py")):
        hits += M.round_literal_hits(p.relative_to(ROOT).as_posix(), p.read_text(encoding="utf-8"))
    assert not hits, f"tree hits: {hits[:4]}"
    return f"{len(plants)} shapes refused; tools/ has no hit"


@unit("53f7195697")
def c_53f7195697():
    want = {"CARRY_CUTOVER": "wave-r10", "REGISTER_DIR": "round4", "D6_REGISTER": "round4",
            "SEARCH": "round4 round6", "REAL_NEGATIVES": "", "STEP_GRID": "round11", "D1": "round11"}
    assert {c for _, c in M.ROUND_RECORDS} == set(want)
    got = {}
    for rel, name in M.ROUND_RECORDS:
        exists(rel)
        tree = ast.parse(src(rel))
        vals = [n.value for n in tree.body if isinstance(n, (ast.Assign, ast.AnnAssign))
                and any(getattr(t, "id", "") == name for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
        assert vals, f"{rel} has no {name}"
        strs = " ".join(c.value for c in ast.walk(vals[0]) if isinstance(c, ast.Constant) and isinstance(c.value, str))
        found = M._ROUND_LITERAL.findall(strs)
        assert found, f"{rel}:{name} names no round"
        for w in want[name].split():
            assert w in strs, f"{rel}:{name} lacks {w}: {found}"
        got[name] = strs
    assert got["REGISTER_DIR"].split()[0].rstrip("/") in got["D6_REGISTER"], "not the same register"
    return "all seven records hold the named rounds"


@unit("fc83866f75")
def c_fc83866f75():
    n = "round" + "7"
    assert M.round_literal_hits("tools/a.py", f"\nX = '{n}'") == [f"tools/a.py:2: module constant: {n}"]
    assert M.round_literal_hits("x/round7/a.py", f"X = '{n}'") == []
    return "rel:line: shape: literal"


@unit("4c008e5c41")
def c_4c008e5c41():
    n = "round" + "7"
    with repo({"tools/a.py": f"X = '{n}'\n", "tools/b.txt": n, "other.py": f"X = '{n}'\n"}) as d:
        (Path(d) / "tools/a.py").unlink()
        assert M.round_literal_defaults("HEAD", d) == [f"tools/a.py:1: module constant: {n}"]
        assert refused(lambda: M.round_literal_defaults("nope", d), RuntimeError)
    assert '["git", "grep"' in src("tools/audit/seat/tmp_paths.py")  # reads at a ref too
    assert M._ROOT == ROOT.resolve()
    return "reads objects at ref, tools/*.py only"


@unit("d7647135af")
def c_d7647135af():
    for bad in ([], "x", {"groups": {}}, {"groups": None}, {"groups": [1]}, {"groups": [{}]}, {"groups": [{"group": 1}]}):
        assert M.roster_shape(bad), f"{bad} accepted"
    assert M.roster_shape({}) == "" and M.groups_of({}) == {}
    assert M.roster_shape({"groups": [{"group": "A"}]}) == ""
    return "shape refusals; missing groups is empty"


@unit("119039a855", why="the one dict comprehension states it")
def c_119039a855():
    assert list(M.groups_of({"groups": [G("b"), G("a")]})) == ["b", "a"]
    return "['b', 'a']"


@unit("340b8b65e9")
def c_340b8b65e9():
    for v, want in ((True, True), (False, False), (1, None), ("true", None), (None, None)):
        assert M.finder_gate({"gates_finders": v}) is want
    assert M.finder_gate({}) is None
    ro = {"groups": [G("A")]}
    quiet(E.op_set_field, ro, "A", "gates_finders", "false")
    assert M.finder_gate(ro["groups"][0]) is False
    return "bool or None"


@unit("e3dec841a0")
def c_e3dec841a0():
    ro = {"groups": [G("Y", gates_finders=True), G("N", gates_finders=False), G("U"), G("D", "done")]}
    assert M.architect_groups(ro) == (["N", "U"], ["U"])
    return "(['N','U'], ['U'])"


@unit("438c50667e")
def c_438c50667e():
    ro = {"groups": [G(s, s) for s in M.STAGES]}
    got = set(M.unfinished_groups(ro))
    assert got == set(M.open_groups(ro)) | {"refused", "deferred"}
    assert "unfinished_groups(" in src("tools/audit/seat/closeout.py")
    ro = {"groups": [G("H", "deferred"), G("R", "refused")]}
    ro["groups"][1]["resume"]["host"] = "H"
    assert "R" not in M.closeout_exempt(ro)[0]
    return "open plus refused and deferred"


@unit("7f50e77125")
def c_7f50e77125():
    gs = M.groups_of({"groups": [G("X-STAMP-ROUND-MAJOR"), G("A", after=["X-STAMP-ROUND-MAJOR"]), G("B")]})
    assert M.post_closure_groups(gs, set(gs)) == {"A"}
    return "{'A'}"


@unit("2ef84ba437")
def c_2ef84ba437():
    assert M.RULED_STAGES == ("refused", "refuted") and set(M.RULED_STAGES) <= set(M.DISPOSITION)
    ro = {"groups": [G(s, s) for s in ("refused", "refuted", "deferred", "carries-open")]}
    assert M.closeout_exempt(ro)[0] == {"refused", "refuted"}
    return "refused, refuted"


@unit("595f8fdcf4")
def c_595f8fdcf4():
    assert M.RELEASING_STAGES == M.FINISHED_STAGES + M.RULED_STAGES and "deferred" not in M.RELEASING_STAGES
    for s in M.STAGES:
        assert M.gates(G("A", s)) == (s not in M.RELEASING_STAGES)
    return str(M.RELEASING_STAGES)


@unit("b6e61150a5")
def c_b6e61150a5():
    ro = {"groups": [G("A"), G("B", after=["A"])]}
    assert M.gates(ro["groups"][0]) and M.depth_of(ro)["B"] == 2
    ro["groups"][0]["resume"]["stage"] = "done"
    assert not M.gates(ro["groups"][0]) and M.depth_of(ro)["B"] == 1
    return "gates follows the stage"


@unit("62dd90fc35")
def c_62dd90fc35():
    gs = M.groups_of({"groups": [G("C", after=["B"]), G("B", after=["D"]), G("D", "deferred"),
                                 G("R", "refused"), G("E", after=["R"]), G("F", "refuted"), G("H", after=["F"])]})
    got = M.held_behind_deferred(gs)
    assert got == {"B": "D", "C": "D"}, got
    return str(got)


@unit("edc82b1203")
def c_edc82b1203():
    def own(gid, step, kind="owner-step"):
        g = G(gid, kind=kind)
        g["resume"]["next_step"] = step
        return g
    gs = M.groups_of({"groups": [own("S", "after the round stamp"), G("M", after=["R9-STAMP-ROUND-MAJOR"]),
                                 G("N", after=["M"]), G("P", after=["S"]), own("O", "when hardware arrives"),
                                 own("D", "after the round stamp", "defect"), G("Z")]})
    got = M.post_closure_groups(gs, set(gs))
    assert got == {"S", "M", "N", "P"}, got
    assert M.post_closure_groups(gs, set(gs) - {"S"}) == {"M", "N"}
    assert "post_closure_groups(" in src("tools/plan/replan.py")
    assert "closeout_exempt(" in src("tools/audit/seat/closeout.py")
    return str(sorted(got))


@unit("6df03edf31")
def c_6df03edf31():
    def ex(host_stage, ruled="refused"):
        r = G("R", ruled, issues=[9])
        r["resume"]["host"] = "H"
        return M.closeout_exempt({"groups": [G("H", host_stage), r]})
    for ruled in M.RULED_STAGES:
        assert "R" not in ex("in-progress", ruled)[0]
        # "still open" is unfinished_groups: a postponed host still owes work
        assert "R" not in ex("deferred", ruled)[0]
        assert "R" in ex("done", ruled)[0] and ex("done", ruled)[1] == set()
    assert M.closeout_exempt({"groups": [G("R", "refused")]})[0] == {"R"}
    post = G("P", after=["X-STAMP-ROUND-MAJOR"], issues=[3])
    assert M.closeout_exempt({"groups": [post]}) == ({"P"}, {3})
    return "exempt unless the host is unfinished"


@unit("3cd58e71c5", "not every roster reader refuses this way: loop_ledger and bottleneck_check exit 0 "
      "on a roster ref that does not exist, and replan prints a line with no REFUSED")
def c_3cd58e71c5():
    def missing(argv):
        raise M.RosterNotFound("why")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = M.run_refusing("tool", missing)
    assert rc == 2 and out.getvalue() == "tool: REFUSED why\n"
    assert M.run_refusing("tool", lambda a: a, 5) == 5
    exists("tools/audit/carry_audit.py")
    other = {p: M.missing_ref_probe(str(ROOT / p))[:2]
             for p in ("tools/plan/replan.py", "tools/audit/seat/loop_ledger.py",
                       "tools/audit/seat/bottleneck_check.py")}
    odd = {p: v for p, v in other.items() if v != (2, 1)}
    assert not odd, f"(rc, REFUSED lines) of other roster readers: {odd}"
    return "one line, rc 2"


@unit("621ab919c4")
def c_621ab919c4():
    with tempfile.TemporaryDirectory() as d:
        s = Path(d) / "s.py"
        s.write_text("import sys\nassert sys.argv[1:] == ['--roster-ref', 'origin/no-such-ref-xyz']\n"
                     "print('x: REFUSED no')\nsys.exit(2)\n")
        assert M.missing_ref_probe(str(s)) == (2, 1, False)
        s.write_text("raise ValueError\n")
        assert M.missing_ref_probe(str(s))[2] is True
    for p in ("plan_table", "resume_doc", "handover_prompt"):
        rel = f"tools/audit/seat/{p}.py"
        assert "missing_ref_probe(__file__)" in src(rel), rel
        got = M.missing_ref_probe(str(ROOT / rel))
        assert got == (2, 1, False), f"{rel}: {got}"
    return "(rc, refused, traceback)"


@unit("f6e8a986a9", "gate_kind returns covered for any non-blank text that lacks 'owner decision', whether or "
      "not it names a mandate or a covered prefix")
def c_f6e8a986a9():
    assert M.gate_kind("mandate 1") == M.gate_kind("policy: x") == M.gate_kind("budget: x") == "covered"
    assert M.gate_kind("owner decision after the probe") == "owner"
    tick = src("tools/audit/seat/orchestrator_tick.py")
    assert "rl.gate_kind(" in tick
    got = M.gate_kind("waiting for the hardware to arrive")
    assert got != "covered", f"text naming no mandate and no covered prefix gives {got!r}"
    return "covered only by mandate or prefix"


@unit("ade2c6a5db")
def c_ade2c6a5db():
    probe = "owner decision after the probe"
    owner = [g for _, g in every_group()
             if isinstance(g.get("owner_gate"), str) and M.gate_kind(g["owner_gate"]) == "owner"]
    assert any(g["owner_gate"].startswith(probe) for g in owner), "the named gate is on no roster"
    pending = [g["group"] for g in owner
               if M.is_open(g) and not g["owner_gate"].startswith(probe)]
    assert not pending, f"open groups with another pending owner decision: {pending}"
    return "no open group carries a different one"


@unit("8a7fa084fc", "any other non-blank text is also covered, whether or not the mandate covers it")
def c_8a7fa084fc():
    assert M.gate_kind(None) is None and M.gate_kind("  ") is None and M.gate_kind(3) is None
    assert M.gate_kind("owner decision pending") == "owner"
    assert M.gate_kind("owner decision, under mandate 1") == "covered"
    assert M.gate_kind("policy: owner decision") == "covered"
    got = M.gate_kind("merges and code-owner approvals stay with the owner")
    assert got != "covered", f"an owner-only gate with no mandate or prefix gives {got!r}"
    return "as stated"


@unit("b43e2613dd")
def c_b43e2613dd():
    exists("tools/audit/seat/roster_edit.py", "tools/audit/seat/roster_sync.py", "tools/audit/carry_audit.py")
    assert "closing_stage(" in src("tools/audit/seat/roster_edit.py")
    assert "closing_stage(" in src("tools/audit/seat/roster_sync.py")
    ca = src("tools/audit/carry_audit.py")
    assert "roster_lib.pending_carries" in ca
    assert "pending_carries(" in inspect.getsource(M.closing_stage)
    for kind, val in (("implemented", "abc1234"), ("moved", "B"), ("dismissed", "no")):
        ro = {"groups": [G("A", carry=["c"]), G("B", issues=[1])]}
        quiet(E.op_mark_carry, ro, "A", 0, None, kind, val)
        text = ro["groups"][0]["carry"][0]
        assert text == f"c [{kind}: {val}]" and M.carry_mark(text) == (kind, val)
        assert M.pending_carries(ro["groups"][0], {}) == []
    return "one predicate, three marks"


@unit("551f8f4499")
def c_551f8f4499():
    assert M.CARRY_CLOSED == M.CLOSED_STAGES
    for s in M.CARRY_CLOSED:
        ro = {"groups": [G("A", s, issues=[1])]}
        assert refused(lambda: E.op_append_carry(ro, "A", "x")), f"{s} took a carry"
    return str(M.CARRY_CLOSED)


@unit("023fc65241")
def c_023fc65241():
    assert set(M.CARRY_DEST_CLOSED) == set(M.CARRY_CLOSED) | {"carries-open", "refuted"}
    g = G("A", "carries-open", issues=[1], carry=["c"])
    assert "carries-open" not in M.CARRY_CLOSED and not M.carry_receivable(g)
    assert M.pending_carries(g, {}) == [0]
    quiet(E.op_mark_carry, {"groups": [g]}, "A", 0, None, "dismissed", "x")
    assert M.pending_carries(g, {}) == []
    return "no new carry; holds and discharges its own"


@unit("4d0472999b")
def c_4d0472999b():
    assert not M.carry_receivable(G("A", files=[]))
    for kw in ({"files": [], "issues": [1]}, {"files": [], "fixes": [1]}, {"files": ["f"]}, {}):
        assert M.carry_receivable(G("A", **kw)), kw
    p = G("A", files=[])
    p["resume"]["pr"] = 3
    assert M.carry_receivable(p)
    assert not M.carry_receivable(G("A", files=[], brief="b"))
    for s in M.CARRY_DEST_CLOSED:
        assert not M.carry_receivable(G("A", s, files=["f"]))
    with tempfile.TemporaryDirectory() as d:
        j = Path(d) / "g.json"
        j.write_text(json.dumps({"group": "N", "lane": "L", "source": "audit"}))
        msg = refused(lambda: E.op_append_group({"groups": []}, str(j)))
        assert msg and "brief" in msg, msg
    ca, ed = src("tools/audit/carry_audit.py"), src("tools/audit/seat/roster_edit.py")
    assert "roster_lib.carry_receivable(" in ca
    for fn in (E.op_append_carry, E.op_mark_carry, E._absorb_into):
        assert "carry_receivable(" in inspect.getsource(fn), fn.__name__
    return "stage and sink rules hold; four readers"


@unit("d9d20c10bd")
def c_d9d20c10bd():
    exists(*M.CARRY_CUTOVER)
    assert M.read_legacy("/nonexistent", R + "wave-r99-groups.json") == {}
    g = G("A", "done", carry=["old", "new"])
    assert M.stranded({"groups": [g]}, {"A": frozenset({"old"})}) == [("A", "done", 1, "new")]
    assert all(re.fullmatch("[0-9a-f]{40}", v) for v in M.CARRY_CUTOVER.values())
    return "legacy carries are never reported"


@unit("e57a127cdd")
def c_e57a127cdd():
    assert M.carry_mark("x [moved: B]") == ("moved", "B")
    for t in ("x", "x [moved: B] y", "x [other: 1]", None, 3):
        assert M.carry_mark(t) is None, t
    return "mark only at the end"


@unit("2fa154a848")
def c_2fa154a848():
    ro = {"groups": [G("A", "done", carry=["c", 1]), G("B", carry=["d"])]}
    assert M.legacy_carries(ro) == {"A": frozenset({"c"})} and M.legacy_carries(None) == {}
    return "closed groups' texts"


@unit("280084a716")
def c_280084a716():
    path = R + "wave-r10-groups.json"
    with repo({path: rost(G("A", "done", carry=["c"]))}) as d:
        sha = git(d, "rev-parse", "HEAD")
        commit(d, {path: rost()})
        saved = dict(M.CARRY_CUTOVER)
        try:
            M.CARRY_CUTOVER[path] = sha
            assert M.read_legacy(d, path) == {"A": frozenset({"c"})}
            M.CARRY_CUTOVER[path] = "0" * 40
            assert refused(lambda: M.read_legacy(d, path), M.RosterNotFound)
        finally:
            M.CARRY_CUTOVER.clear()
            M.CARRY_CUTOVER.update(saved)
        assert M.read_legacy(d, "other.json") == {}
    return "read at cut-over; unreadable refuses"


@unit("d8411d2b1f")
def c_d8411d2b1f():
    g = G("A", carry=["a", "b [dismissed: x]", "c"])
    assert M.pending_carries(g, {"A": frozenset({"c"})}) == [0]
    return "[0]"


@unit("cb7ce898f3")
def c_cb7ce898f3():
    g = G("A", carry=["x"])
    assert M.closing_stage(g, "done", {}) == ("carries-open", [0])
    assert M.closing_stage(G("A"), "done", {}) == ("done", [])
    assert M.closing_stage(g, "review", {}) == ("review", [])
    assert M.is_open(G("A", "carries-open"))
    rp = load("tools/plan/replan.py", "replan_for_c_roster_a3")
    assert "carries-open" not in M.CLOSED_STAGES and rp.HELD_STAGE == "carries-open"
    return "done over pending is carries-open"


@unit("8da331b625")
def c_8da331b625():
    assert M.SHA_RE.match("a" * 7) and M.SHA_RE.match("0" * 40)
    for bad in ("a" * 6, "a" * 41, "g" * 8):
        assert not M.SHA_RE.match(bad)
    assert E.SHA_RE is M.SHA_RE
    ro = {"groups": [G("A")]}
    assert refused(lambda: E.op_set_stage(ro, "A", "done", "zzzzzzzz"))
    return "7 to 40 hex"


@unit("3fd2a32772")
def c_3fd2a32772():
    def g(stage="carries-open", carry=("c [dismissed: x]",), commit_="abc1234"):
        x = G("A", stage, carry=list(carry))
        x["resume"]["commit"] = commit_
        return x
    assert M.discharged(g(), {})
    assert M.discharged(g(carry=["old"]), {"A": frozenset({"old"})})
    assert not M.discharged(g(carry=["c"]), {}) and not M.discharged(g(commit_=None), {})
    for s in M.STAGES:
        if s != "carries-open":
            assert not M.discharged(g(s), {}), s
    x = g()
    M.discharged(x, {})
    assert x["resume"]["stage"] == "carries-open"
    assert "def hold_open" in src("tools/audit/seat/roster_sync.py")
    assert "set-stage" in src("tools/audit/seat/roster_edit.py")
    return "predicate as stated"


@unit("4729fafeff")
def c_4729fafeff():
    ro = {"groups": [G("A", "done", carry=["x [dismissed: y]", "z"]), G("B", carry=["w"]),
                     G("C", "refused", carry=["q"])]}
    assert M.stranded(ro, {}) == [("A", "done", 1, "z"), ("C", "refused", 0, "q")]
    return "closed groups only"


@unit("7756c72b99", "depth_of returns a depth for every group, closed ones included, not only the open groups; "
      "gen_table_rev3.py and gen.py's refusal are not in the tree")
def c_7756c72b99():
    ro = {"groups": [G("A"), G("B", after=["A"]), G("D", "done"), G("C", after=["D"])]}
    got = M.depth_of(ro)
    assert got["B"] == 2 and got["C"] == 1
    cyc = {"groups": [G("A", after=["B"]), G("B", after=["A"])]}
    assert refused(lambda: M.depth_of(cyc), ValueError)
    assert set(got) == set(M.open_groups(ro)), f"keys {sorted(got)}; open {sorted(M.open_groups(ro))}"
    return str(got)


@unit("bcc7a43e0c")
def c_bcc7a43e0c():
    # The export strips earlier audit rounds. The baseline does hold
    # dev/audit/rounds/round9/fixplan/gen.py and it defines longest_chain().
    ro = {"groups": [G("D", "done"), G("A", after=["D"]), G("B", after=["A"]), G("C", after=["B"]),
                     G("X"), G("Y", after=["X"])]}
    assert M.critical_path(ro) == ["A", "B", "C"] and M.critical_path({}) == []
    assert M.critical_path({"groups": [G("D", "done")]}) == []
    return "['A', 'B', 'C']"
