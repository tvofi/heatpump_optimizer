"""Checks for tools/audit/seat/roster_lib.py units below line 841."""
import ast, contextlib, inspect, io, json, os, re, subprocess, sys, tempfile
from pathlib import Path

import roster_lib as R

F = "tools/audit/seat/roster_lib.py"
CHECKS = {}
ROOT = Path.cwd()
SEAT = ROOT / "tools/audit/seat"


def reg(h, truth=None, flags=(), why=""):
    def deco(fn):
        d = {"check": fn, "flags": set(flags), "why": why}
        if truth:
            d["truth"] = truth
        CHECKS[F + "#" + h] = d
        return fn
    return deco


def noclaim(h, reason):
    CHECKS[F + "#" + h] = {"noclaim": reason, "flags": set(), "why": ""}


def src(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def fn_src(rel, name):
    s = src(rel)
    for n in ast.walk(ast.parse(s)):
        if isinstance(n, ast.FunctionDef) and n.name == name:
            return ast.get_source_segment(s, n)
    raise AssertionError(f"{rel} has no function {name}")


def G(name, stage=None, **kw):
    res = kw.pop("res", {})
    if stage:
        res = {"stage": stage, **res}
    return {"group": name, "resume": res, **kw}


def git(repo, *a):
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@x", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, env=env)


@contextlib.contextmanager
def temp_repo(files=()):
    with tempfile.TemporaryDirectory() as td:
        r = Path(td) / "repo"
        r.mkdir()
        git(r, "init", "-q", "-b", "main")
        commit(r, {"README.md": "x\n", **dict(files)}, "0")
        yield r


def commit(r, files, msg):
    for rel, body in files.items():
        p = r / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else body.encode())
    git(r, "add", "-A")
    assert git(r, "commit", "-q", "-m", msg).returncode == 0
    return git(r, "rev-parse", "HEAD").stdout.strip()


def refused(call):
    try:
        call()
    except R.RosterNotFound as e:
        return str(e)
    return ""


@reg("d9a3174abc")
def c_waves():
    ro = {"groups": [G("B", after=["A"]), G("A"), G("C"), G("D", after=["A"])]}
    got = R.waves_of(ro)
    assert got == {2: ["B", "D"], 1: ["A", "C"]}, got
    return f"waves_of = {got}"


@reg("bb30929635")
def c_brief():
    f = R.one_line_brief
    a = f({"brief": "tvofi, 2026-10-04 (card 3): Fix a|b now. Second sentence."})
    assert a == "Fix a/b now.", a
    b = f({"brief": "x" * 200})
    assert len(b) == 160 and b.endswith("..."), b
    c = f({"brief": "abcdefghij"}, limit=8)
    assert c == "abcde...", c
    assert f({}) == "" and f({"brief": "y" * 160}) == "y" * 160
    return f"first sentence {a!r}; 200 chars cut to {len(b)}"


@reg("0949e0dd9e")
def c_heading():
    got = R.one_line_brief({"brief": "## Title of it\nBody line one.\nMore."})
    assert got == "Title of it", got
    return got


@reg("6d13f93314")
def c_list():
    got = [R.one_line_brief({"brief": m + "Do the thing. Then more."}) for m in ("1. ", "2) ", "- ")]
    assert got == ["Do the thing."] * 3, got
    assert re.split(r"(?<=\.)\s", "1. Do the thing.", maxsplit=1)[0] == "1."
    return f"markers stripped: {got}"


@reg("0036bf144a")
def c_lookup():
    rr = src("tools/audit/seat/record_row.py")
    assert "roster_lib.group_for_branch(" in rr, "record_row does not import the lookup"
    import record_row
    assert record_row.row_path(7) == "dev/programme/delivery/7.md", record_row.row_path(7)
    line = record_row.row_line(7, "t", "abcdef012", "R10-X")
    assert line.endswith("(R10-X)."), line
    assert not re.search(r"def group_for_branch", rr)
    return line


@reg("8da163ea82")
def c_branch_of():
    import topic_grammar as T
    assert R.branch_of(G("R11-A", res={"branch": "fix/Z"})) == "fix/Z"
    got = R.branch_of(G("R11-INSTR-Ref"))
    assert got == "handoff/" + T.ref_topic("R11-INSTR-Ref") == "handoff/r11-instr-ref", got
    return got


@reg("5868872654")
def c_design_sizes():
    assert R.DESIGN_SIZES == ("L", "XL")
    s = src("tools/audit/seat/cloud_dispatch.py")
    assert 'role == "fixer" and roster_lib.needs_design(group)' in s and "design_approved(repo_dir, group_id)" in s
    return "fixer of L/XL refused without approved design (cloud_dispatch)"


@reg("48b39d2d24")
def c_needs_design():
    got = [R.needs_design({"size": s}) for s in ("XS", "S", "M", "L", "XL", None)]
    assert got == [False, False, False, True, True, False], got
    s = src("tools/audit/seat/cloud_dispatch.py")
    assert '"--design-exempt"' in s and "DESIGN_ROLES" in s
    keys = {k for p in (ROOT / "dev/programme/rosters").glob("wave-*.json")
            for g in json.loads(p.read_text())["groups"] for k in g if "exempt" in k.lower() or "design" in k.lower()}
    assert not keys, keys
    return f"{got}; no design marker key in any roster"


@reg("dbd6efeb0d", truth="one pass in roster order mixes after-edge groups and file sharers (a file sharer listed earlier precedes a reverse after-edge); excluded stages are all CARRY_CLOSED: done, rca-done, absorbed, refused, deferred")
def c_consumers():
    ro = {"groups": [G("ME", files=["f"]), G("SHARE", files=["f"]), G("AFTER", after=["ME"]),
                     G("DONE", "done", after=["ME"]), G("ABS", "absorbed", files=["f"])]}
    got = R.consumers_of(ro, "ME")
    assert "ME" not in got and "DONE" not in got and "ABS" not in got and set(got) == {"SHARE", "AFTER"}, got
    extra = R.consumers_of({"groups": [G("ME"), G("REF", "refused", after=["ME"]), G("DEF", "deferred", after=["ME"])]}, "ME")
    assert got == ["AFTER", "SHARE"] and set(R.CARRY_CLOSED) <= {"done", "rca-done", "absorbed"}, (
        f"doc: after-edges then file sharers, excluding done/absorbed; code order {got}, CARRY_CLOSED={R.CARRY_CLOSED}, refused/deferred consumers {extra}")
    return str(got)


@reg("0d5360f2cd")
def c_brief_lines():
    ro = {"groups": [G("A", enumeration="grep x"), G("B", after=["A"]), G("C")]}
    got = R.brief_lines(ro, "A")
    assert len(got) == 2 and "Carry:" in got[0] and got[0].endswith(": B") and got[1].endswith("grep x"), got
    assert R.brief_lines(ro, "C") == []
    import cloud_dispatch as C
    g = {"group": "C", "brief": "b"}
    assert C.group_brief(g, ro, fixer=True) == C.group_brief(g, ro, fixer=False)
    a = ro["groups"][0]
    assert got[0] in C.group_brief(a, ro, fixer=True) and "brief-lines" in src("tools/pr/prepr.sh")
    return f"{len(got)} lines; none for a group with neither"


@reg("37291225d2", truth="tools/plan/group_costs.py also reads a roster group's model field (g.get('model') -> fixer/reviewer, lines 234, 381, 478) without group_model")
def c_group_model():
    m = R.group_model
    assert m({"model": {"fixer": "a"}, "fixerModel": "b"}, "fixer") == ("a", "model.fixer")
    assert m({"model": "s", "fixerModel": "b"}, "fixer") == ("s", "model")
    assert m({"model": "s"}, "reviewer") == (None, "")
    assert m({"reviewerModel": "h"}, "reviewer") == ("h", "reviewerModel")
    r10 = json.loads(src("dev/programme/rosters/wave-r10-groups.json"))
    assert [g["model"] for g in r10["groups"] if g["group"] == "R10-REPLAY-OPEN-LOG"] != [] and all(isinstance(g.get("model"), str) for g in r10["groups"] if g["group"] == "R10-REPLAY-OPEN-LOG")
    for f in ("cloud_dispatch", "review_strength"):
        assert "roster_lib.group_model(" in src(f"tools/audit/seat/{f}.py")
    others = []
    for p in sorted((ROOT / "tools").rglob("*.py")):
        if p.name in ("roster_lib.py", "review_strength.py"):  # the latter reads it only in its self-test census
            continue
        for i, l in enumerate(p.read_text().splitlines(), 1):
            if re.search(r"""\bg\.get\(["']model["']\)""", l):
                others.append(f"{p.relative_to(ROOT)}:{i}")
    assert not others, f"doc: the one reader; also read at {others}"
    return "one reader"


@reg("c48a1cb41f")
def c_norm():
    assert R.norm_group("R10_Ab_c") == "r10-ab-c"
    assert R.group_for_branch({"groups": [G("R10_X")]}, "fix/r10-x") == "R10_X"
    assert "norm_group(i)" in inspect.getsource(R.critical_path_read)
    return "lowercase, _ to -"


@reg("405dd5a6f7")
def c_gfb():
    f = R.group_for_branch
    ro = {"groups": [G("R9-FR-10"), G("R9-FR-4"), G("X", res={"branch": "weird/name"})]}
    assert f(ro, "weird/name") == "X"
    assert f(ro, "fix/r9_fr_4") == "R9-FR-4" and f(ro, "a/b/R9-FR-4") == "R9-FR-4"
    assert f(ro, "fix/r9-fr-1") is None and f(ro, "") is None and f(ro, "fix/other") is None
    assert f({"groups": [G("R10-X")]}, "handoff/r10-x-p2") == "R10-X"
    assert f({"groups": [G("R10-X"), G("R10-X-P2")]}, "handoff/r10-x-p2") == "R10-X-P2"
    ex = {"groups": [G("r9-z"), G("Q", res={"branch": "fix/r9-z"})]}
    assert f(ex, "fix/r9-z") == "Q"
    return "exact branch, then tail equality, then phase suffix"


@reg("39f3c6a989")
def c_phase():
    got = R.group_for_branch({"groups": [G("R10-X")]}, "handoff/r10-x-p12")
    assert got == "R10-X", got
    return got


@reg("14b7b04875", truth="a second value is read: source 'user' (roster_edit.py _hotfix_by_why for user-production-bug, and set-field refuses to move source off 'user' under that rule)")
def c_source():
    assert R.OUTSIDE == "outside" and (SEAT / "outside_intake.py").is_file()
    e = src("tools/audit/seat/roster_edit.py")
    assert "def op_set_source" in e or "set-source" in e
    assert "not in roster_lib.SOURCES" in e
    reads = re.findall(r"""(?:source"\)|source", \{\}\))\s*(?:==|!=)\s*["'](\w+)["']""", e)
    assert not reads, f"doc: one value is read, OUTSIDE; roster_edit also compares source with {reads}"
    return "only OUTSIDE read"


@reg("177a51a281")
def c_sources():
    assert R.SOURCES == ("outside", "user", "audit", "programme"), R.SOURCES
    import roster_edit
    why = roster_edit._hotfix_by_why({"source": "user"}, None)
    assert why
    assert not R.is_hotfix({"group": "A", "source": "user"})
    return str(R.SOURCES)


@reg("6f63ec277d")
def c_rules():
    import roster_edit as E
    assert len(R.HOTFIX_RULES) == 5, R.HOTFIX_RULES
    assert "is none of" in E._hotfix_by_why({}, {"rule": "other", "evidence": "x"})
    assert E._hotfix_by_why({}, {"rule": "owner-called", "evidence": "x"}) is None
    assert 'field == "hotfix" and new is True' in src("tools/audit/seat/roster_edit.py")
    return str(R.HOTFIX_RULES)


@reg("d8aca14fdb")
def c_outside():
    f = R.is_outside
    assert f({"source": "outside"}) and not any(f(g) for g in ({}, {"source": "user"}, {"source": "Outside"}, None, "outside"))
    ro = {"groups": [G("H", hotfix=True), G("O", source="outside"), G("C"), G("N")]}
    got = [R.dispatch_rank(ro, g, {"c"}) for g in ("H", "O", "C", "N")]
    assert got == [0, 1, 1, 2], got
    body = fn_src(F, "is_outside")
    assert "open(" not in body and "subprocess" not in body
    return f"ranks {got}"


@reg("c272f52988")
def c_hotfix():
    f = R.is_hotfix
    assert f({"group": "G", "hotfix": True}) and f({"group": "R1-HOTFIX-a"})
    assert not f({"group": "G", "kind": "bug"}) and not f({"group": "G", "kind": "hotfix"}) and not f({"group": "G", "hotfix": "true"})
    ro = {"groups": [G("H", hotfix=True), G("O", source="outside")]}
    assert R.dispatch_rank(ro, "H", set()) < R.dispatch_rank(ro, "O", set())
    e = src("tools/audit/seat/roster_edit.py")
    assert "hotfix true needs a valid hotfix_by first" in e
    import roster_edit as E
    assert "evidence" in E._hotfix_by_why({}, {"rule": "owner-called"})
    return "flag or HOTFIX name; outranks outside"


@reg("53b035bc2a")
def c_prod():
    f = R.touches_production
    assert f({"class": "production"}) and f({"class": "owner,production"}) and f({"files": ["x", "custom_components/a.py"]})
    assert not f({"class": "instrument", "files": ["tools/custom_components.py"]}) and not f(None)
    return "class or custom_components/ file"


@reg("f7028d479f")
def c_conv():
    assert R.CONVERGENCE_FIELDS == ("found_by", "owned_by", "caused_by", "family", "cm_kind", "parent", "follows")
    e = src("tools/audit/seat/roster_edit.py")
    assert re.search(r"field in roster_lib\.CONVERGENCE_FIELDS:[\s\S]{0,300}roster_lib\.convergence_why\(", e)
    l = src("tools/audit/seat/loop_ledger.py")
    assert "roster_lib.CONVERGENCE_FIELDS" in l and '"found_by"' in l and '"caused_by"' in l
    return "7 fields; set-field validates, loop_ledger reads"


@reg("568fa134b3")
def c_found():
    r = R._ROOT
    for v in R.FOUND_BY + ("D3",):
        assert R.convergence_why("found_by", v, {}, ()) is None, v
    assert R.FOUND_BY == ("reviewer", "ci-main", "owner", "outside")
    assert R.convergence_why("found_by", "ci", {}, ())
    return str(R.FOUND_BY)


@reg("4d9010e209")
def c_causes():
    assert R.CAUSES == ("external", "original")
    f = R.is_cause
    assert f("external", ()) and f("original", ()) and f("#12", ()) and f("G", {"G"}) and not f("other", {"G"})
    return str(R.CAUSES)


@reg("7daa6ed954")
def c_cm():
    assert all(R.convergence_why("cm_kind", v, {}, ()) is None for v in R.CM_KINDS)
    assert R.convergence_why("cm_kind", "add", {}, ())
    return str(R.CM_KINDS)


@reg("754a6ebb48")
def c_stem():
    m = R._RCA_ID.match
    assert m("R10-N-log.flood") and not any(m(x) for x in ("a/b", "../x", "/x", "a..b", ".x", "x/"))
    assert not R.rca_lists("../rca/R10-N-vocabulary-drift", {"rca": ["../rca/R10-N-vocabulary-drift"]})
    return "paths refused"


@reg("3ba9afc4e8")
def c_dim():
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        d = r / "dev/governance/dimensions"
        d.mkdir(parents=True)
        for n in ("D3.md", "D12.md", "E1.md"):
            (d / n).write_text("x")
        got = [R._dimension(x, r) for x in ("D3", "D12", "D4", "E1", "D3.md", None)]
    assert got == [True, True, False, False, False, False], got
    return str(got)


@reg("8d9dfd041d")
def c_rca_lists():
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        (r / "dev/audit/rca").mkdir(parents=True)
        (r / "dev/audit/rca/X.md").write_text("Cause of R1-S.\n\nAlso R1-BODY.\n| R1-T |\n")
        f = R.rca_lists
        assert f("X", {"group": "Z", "rca": ["X"]}, r)
        assert not f("Y", {"group": "Z", "rca": ["Y"]}, r), "missing file"
        assert f("X", {"group": "R1-S"}, r) and f("X", {"group": "R1-S", "rca": True}, r)
        assert not f("X", {"group": "Z", "rca": True}, r) and not f("X", {"group": "R1-BODY"}, r) and not f("X", {"group": "R1-T"}, r)
        old = R._ROOT
        try:
            R._ROOT = r
            assert f("X", {"group": "R1-S"})
        finally:
            R._ROOT = old
    r9 = json.loads(src("dev/programme/rosters/wave-r9-groups.json"))
    assert any(isinstance(g.get("rca"), bool) for g in r9["groups"])
    return "own list or declared subject"


@reg("c04baabbe4", truth="tokens are stripped of leading dots and dashes too (t.strip('.-')), not trailing only")
def c_subjects():
    f = R.rca_subjects
    assert f("# T R1-A\n\nseat for R1-B.\n\nR1-C later.") == {"T", "R1-A", "seat", "for", "R1-B"}
    assert f("seat R1-B\n\nR1-C") == {"seat", "R1-B"}
    assert f("# T\nmore R1-B\n\nR1-C") == {"T", "more", "R1-B"}
    assert f("a\n| R1-T | x |") == {"a"} and f("w.x-- y...") == {"w.x", "y"}
    got = f("-lead .dot")
    assert got == {"-lead", ".dot"}, f"doc: trailing dots/dashes stripped; code gives {sorted(got)}"
    return str(got)


@reg("b77ef6ddbd")
def c_is_cause():
    f = R.is_cause
    n = {"G", "H"}
    assert f("#1", n, "G") and f("H", n, "G") and not f("G", n, "G") and f("external", n, "G")
    assert not f("#0", n) and not f("1", n) and not f(None, n)
    assert "roster_lib.is_cause(" in src("tools/audit/seat/loop_ledger.py")
    assert "is_cause(cause, names, me)" in fn_src(F, "convergence_why")
    return "PR, other group, or CAUSES; shared with loop_ledger"


@reg("4b05c8c139")
def c_why():
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        (r / "dev/audit/rca").mkdir(parents=True)
        (r / "dev/audit/rca/X.md").write_text("Cause of R1-S.\n")
        f = R.convergence_why
        g = {"group": "R1-S"}
        ok = {"cause": "#2", "rca": "X"}
        assert f("caused_by", ok, g, set(), r) is None
        assert f("caused_by", ok, {"group": "R1-Q"}, set(), r)
        assert f("caused_by", {"cause": "#2"}, g, set(), r) and f("caused_by", {**ok, "x": 1}, g, set(), r)
        assert f("parent", "P", g, {"P"}, r) is None and f("follows", "Q", g, {"P"}, r)
        assert f("caused_by", {"cause": "P", "rca": "X"}, g, {"P"}, r) is None
        assert f("nope", 1, g, set(), r)
        old = R._ROOT
        try:
            R._ROOT = r
            assert f("caused_by", ok, g, set()) is None
        finally:
            R._ROOT = old
    return "refusals and admits as stated"


@reg("60add2bd10", flags={"C3"}, why="restates all(f in group and convergence_why(...) is None for f in fields)")
def c_recorded():
    g = {"group": "G", "found_by": "owner", "cm_kind": "bad"}
    assert R.recorded(g, ("found_by",), set()) and not R.recorded(g, ("found_by", "cm_kind"), set())
    assert not R.recorded(g, ("parent",), set())
    return "present and admissible"


@reg("1461ca5242", flags={"C3"}, why="the field name, the bool/number test and both returns are in the two lines below")
def c_savings():
    got = [R.savings_h(g) for g in ({"savings": 2}, {}, {"savings": "2"}, {"savings": True}, None)]
    assert got == [2.0, None, None, None, None], got
    return str(got)


@reg("e9b3dab7fb")
def c_replan_prod():
    assert R._replan_production({"group": "X"}) is True
    assert R._replan_production({"group": "X", "files": ["tools/audit/seat/x.py"]}) is False
    old = R._ROOT
    try:
        with tempfile.TemporaryDirectory() as td:
            R._ROOT = Path(td)
            assert R._replan_production({"group": "X"}) is False
    finally:
        R._ROOT = old
    assert "mod.roster_lane(group) in mod.PRODUCTION" in fn_src(F, "_replan_production")
    return "lane in replan.PRODUCTION; False when unreadable"


@reg("77fe0fa6e5")
def c_noqa_replan():
    old = R._ROOT
    try:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tools/plan"
            p.mkdir(parents=True)
            (p / "replan.py").write_text("raise RuntimeError('broken')\n")
            R._ROOT = Path(td)
            got = R._replan_production({"group": "X"})
    finally:
        R._ROOT = old
    assert got is False
    return "broken replan gives False"


@reg("aaa31f086a")
def c_class():
    f = R.group_class
    assert f({"class": "owner,P2"}) == "owner,P2"
    assert f({"group": "X"}) == "production" and f({"group": "X", "files": ["tools/audit/seat/x.py"]}) == "instrument"
    assert f({"group": "X", "class": ""}) == "production"
    return "class as written, else replan lane"


@reg("9bbc9d071b")
def c_ranks():
    assert R.RANK_HOTFIX < R.RANK_TOP < R.RANK_OTHER
    return "0 < 1 < 2"


@reg("6c069534e3", truth="a gid the roster does not hold ranks RANK_TOP when its normalized id is in `critical`; replan's tiers also have a main tier above hotfix that dispatch_rank lacks (a -MAIN-FIX group is RANK_OTHER)")
def c_rank():
    ro = {"groups": [G("H", hotfix=True), G("O", source="outside"), G("C"), G("N"), G("R1-MAIN-FIX")]}
    got = [R.dispatch_rank(ro, g, {"c"}) for g in ("H", "O", "C", "N", None)]
    assert got == [0, 1, 1, 2, 2], got
    ghost = R.dispatch_rank(ro, "GHOST", {"ghost"})
    main = R.dispatch_rank(ro, "R1-MAIN-FIX", set())
    sys.path.insert(0, str(ROOT / "tools/plan"))
    import replan
    tier = replan.dispatch_tier({"group": "R1-MAIN-FIX"}, False, None)[0]
    assert ghost == R.RANK_OTHER and not (tier == replan.TIER_MAIN and main == R.RANK_OTHER), (
        f"doc: a group the roster does not hold is RANK_OTHER, and replan's tiers less production; "
        f"code: unheld critical id ranks {ghost}; -MAIN-FIX replan tier {tier} (main) vs dispatch_rank {main}")
    return "ranks as stated"


@reg("e3f97cfcf3")
def c_pr():
    ro = {"groups": [G("A", res={"pr": "7"}), G("B", res={"pr": 8}), G("C", res={"pr": True}), G("D")]}
    f = R.group_for_pr
    got = [f(ro, x) for x in (7, "7", "8", 9, True, "x", None, 1)]
    assert got == ["A", "A", "B", None, None, None, None, None], got
    assert R.group_for_branch(ro, "someone/patch-1") is None
    return str(got)


def _crit_read(body):
    with temp_repo({R.CRITICAL_PATH_NAME: body}) as r:
        return R.critical_path_read(str(r), "HEAD"), R.critical_path_groups(str(r), "HEAD")


def _never_raises():
    try:
        return _crit_read(b'{"critical": ["\xff"]}')
    except UnicodeDecodeError as e:
        raise AssertionError(f"a critical-path.json that is not UTF-8 raises {type(e).__name__} "
                             "instead of being reported unreadable (None)")


NONUTF = "a critical-path file that is not UTF-8 raises UnicodeDecodeError out of _git (subprocess text=True), from critical_path_read and critical_path_groups"


@reg("6b712a38d5", truth=NONUTF)
def c_cp_comment():
    assert R.CRITICAL_PATH_NAME == "dev/programme/rosters/critical-path.json"
    assert set(json.loads(src(R.CRITICAL_PATH_NAME))) == {"at", "critical"}
    assert '"at"' not in inspect.getsource(R.critical_path_read)
    with temp_repo() as r:
        assert R.critical_path_read(str(r), "HEAD") == (set(), "")
    for bad in ("not json", "[]", '{"critical": "A"}', '{"critical": [1]}'):
        (s, why), g = _crit_read(bad)
        assert s is None and why and g is None, (bad, s, why)
    _never_raises()
    return "as stated"


@reg("a7ecafdb82", truth=NONUTF)
def c_cp_read():
    with temp_repo() as r:
        assert R.critical_path_read(str(r), "HEAD") == (set(), "")
        s, why = R.critical_path_read(str(r), "nope")
        assert s is None and why
    (s, why), _ = _crit_read('{"critical": ["R1_A"]}')
    assert (s, why) == ({"r1-a"}, ""), s
    (s, why), _ = _crit_read("{")
    assert s is None and why
    _never_raises()
    return "as stated"


@reg("30d2778253", truth=NONUTF)
def c_cp_groups():
    assert _crit_read('{"critical": ["R1_A"]}')[1] == {"r1-a"}
    for bad in ("x", "[]", '{"critical": 1}'):
        assert _crit_read(bad)[1] is None
    with temp_repo() as r:
        assert R.critical_path_groups(str(r), "HEAD") is None
        assert R.critical_path_groups(str(r / "nope"), "HEAD") is None
    assert "roster_lib.critical_path_groups(" in src("tools/pr/gate_priority.py")
    _never_raises()
    return "as stated"


@reg("200930cd7c", truth=NONUTF)
def c_cp_test():
    assert R.norm_group("R10_A") == "r10-a"
    assert _crit_read('{"critical": ["R10_A"]}')[1] == {"r10-a"}
    assert _crit_read("not json")[1] is None
    _never_raises()
    return "None for every failure"


@reg("3bd4991f16")
def c_lease_comment():
    for f in ("roster_queue.py", "carry_fold.py"):
        assert "writer_lease" in src("tools/audit/seat/" + f), f
    q = src("tools/audit/seat/roster_queue.py")
    assert re.search(r"lease = roster_lib\.writer_lease\(state, 0\)\s*\n\s*if lease is None:\s*\n\s*return", q)
    c = src("tools/audit/seat/carry_fold.py")
    assert "--push" in q and "--push" in c
    import carry_fold, json as j
    row = [x for x in j.loads(src("tools/audit/seat/beatd.jobs.json"))["jobs"] if x["name"] == "roster-drain"]
    assert carry_fold.LEASE_WAIT_S > row[0]["timeout_s"]
    with tempfile.TemporaryDirectory() as st:
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import roster_lib as R; "
                "assert R.writer_lease(sys.argv[2], 0) is not None")
        subprocess.run([sys.executable, "-B", "-c", code, str(SEAT), st], check=True)
        fd = R.writer_lease(st, 0)
        assert fd is not None
        os.close(fd)
    return "drain skips when held; dead holder leaves no lease"


@reg("3fdb089ef6")
def c_lease():
    with tempfile.TemporaryDirectory() as st:
        a = R.writer_lease(st, 0)
        assert a is not None and (Path(st) / "roster-writer.lease").is_file()
        t, waits = [0], []
        def sleep(s):
            waits.append(s); t[0] += s
        assert R.writer_lease(st, 3, sleep=sleep, clock=lambda: t[0]) is None and t[0] == 3
        os.close(a)
        b = R.writer_lease(st, 0)
        assert b is not None
        os.close(b)
    return f"None after waits {waits}; close releases"


@reg("c9b353648e")
def c_gate_comment():
    s = fn_src("tools/audit/seat/cloud_dispatch.py", "stage_refusal")
    assert "tree_gate_unmet" in s and 'f"origin/main:{p}"' in s and "role" not in s.split("unmet =")[1]
    g = G("A", "not-started", tree_gate="nope")
    assert R.gates(g) == R.gates(G("A", "not-started")) and R.gates(G("A", "done", tree_gate="nope")) is False
    assert R.TREE_GATE == "tree_gate"
    return "cloud_dispatch refuses every role on an unmet gate; gates() ignores it"


@reg("fdedfee4e7", flags={"C3"}, why="name, regex check and returned message literal state it")
def c_gate_why():
    f = R.tree_gate_why
    assert f("a/b.py") is None and f(".github/x") is None
    assert all(f(v) for v in ("/a", "..", "a/../b", "", None, "a b", "a\n"))
    return "relative path only"


@reg("537d2fc08b")
def c_unmet():
    f = R.tree_gate_unmet
    assert f({"tree_gate": "x"}, lambda p: False) == "x" and f({"tree_gate": "x"}, lambda p: True) is None
    assert f({}, lambda p: False) is None and f(None, lambda p: False) is None
    s = src("tools/audit/seat/cloud_dispatch.py")
    assert re.search(r'"cat-file", "-e", f"origin/main:\{p\}"', s)
    return "absent path or None"


noclaim("eede6b36f4", "section banner")


@reg("636b558c41")
def c_selftest():
    d = R.ROSTERS_DIR
    with temp_repo() as r:
        assert refused(lambda: R.roster_path(str(r), "HEAD")) and refused(lambda: R.roster_path(str(r)))
        for n in (9, 10):
            commit(r, {f"{d}/wave-r{n}-groups.json": '{"groups":[]}'}, str(n))
        want = f"{d}/wave-r10-groups.json"
        assert R.roster_path(str(r), "HEAD") == want == R.roster_path(str(r))
        nine = f"{d}/wave-r9-groups.json"
        assert R.roster_path(str(r), "HEAD", nine) == nine == R.roster_path(str(r), None, nine)
    body = fn_src(F, "_self_test")
    assert "throwaway_git_init" in body
    return "newest numeric at ref and disk; override wins; none refuses"


@reg("075e87d620")
def c_model_comment():
    m = R.group_model
    got = [m({"model": {"fixer": "a"}}, "fixer"), m({"model": "b"}, "fixer"), m({"model": "b"}, "reviewer"), m({"fixerModel": "c"}, "fixer")]
    assert got == [("a", "model.fixer"), ("b", "model"), (None, ""), ("c", "fixerModel")], got
    return str(got)


@reg("abf81e3be3")
def c_gate_stub():
    seen = []
    R.tree_gate_unmet({"tree_gate": "p"}, lambda p: seen.append(p) or True)
    body = fn_src(F, "_self_test")
    assert seen == ["p"] and "present.__contains__" in body
    return "exists() is the stubbed reader"


@reg("4d150be25f")
def c_groupname():
    m = lambda s: bool(re.fullmatch(R.GROUP_NAME, s))
    yes = ("R11-SEAM-store-cells", "R8-I1a", "R9-F1.10", "R11-CARRY-PREDICT")
    no = ("CI-only", "R11", "R11A")
    assert all(map(m, yes)) and not any(map(m, no)), [m(x) for x in yes + no]
    return "4 shapes match; prose and undashed do not"


def _nested(name, **ns):
    tree = ast.parse(src(F))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    env = {"RosterNotFound": R.RosterNotFound, "SchemaError": R.SchemaError, "DURATIONS": R.DURATIONS, **ns}
    exec(compile(ast.Module(body=[node], type_ignores=[]), F, "exec"), env)
    return env[name]


def _raiser(e):
    def f():
        raise e
    return f


@reg("dedee5865c")
def c_refuses():
    f = _nested("refuses")
    got = [f(_raiser(R.RosterNotFound("why"))), f(lambda: 1), f(_raiser(KeyError("k")))]
    assert got == ["why", "", "CRASH, not a refusal: KeyError"], got
    return str(got)


@reg("ae3329f817")
def c_crash():
    got = _nested("refuses")(_raiser(ValueError()))
    assert got.startswith("CRASH, not a refusal")
    return got


@reg("3b9631211f", flags={"C3"}, why="except SchemaError: return DURATIONS in str(e) says it")
def c_schema_refuses():
    f = _nested("schema_refuses")
    got = [f(_raiser(R.SchemaError(R.DURATIONS))), f(_raiser(R.SchemaError("x"))), f(lambda: 1)]
    assert got == [True, False, False], got
    return str(got)


@reg("86c0a324b6", truth="five module views are comprehensions over STAGE_KIND: STAGES, DERIVABLE, LIVE_CLAIM, DONE_STAGES, DISPOSITION")
def c_views():
    views = [n.targets[0].id for n in ast.parse(src(F)).body if isinstance(n, ast.Assign)
             and any(isinstance(x, ast.Name) and x.id == "STAGE_KIND" for x in ast.walk(n.value))]
    assert set(R.DERIVABLE) | set(R.DISPOSITION) == set(R.STAGES)
    assert len(views) == 3, f"doc: the three views; views drawn from the tuple: {views}"
    return str(views)


@reg("c06dbadcf5")
def c_ledger():
    assert "roster_lib.closing_stage(" in fn_src("tools/audit/seat/roster_edit.py", "_closing")
    assert "roster_lib.closing_stage(" in src("tools/audit/seat/roster_sync.py")
    assert "roster_lib.stranded(" in fn_src("tools/audit/carry_audit.py", "roster_report")
    for f in ("closing_stage", "stranded"):
        assert "pending_carries(" in fn_src(F, f)
    return "all three go through pending_carries"


@reg("10ded66415")
def c_discharged():
    g = G("G", "carries-open", res={"commit": "0123abcd"}, carry=["a [moved: X]"])
    assert R.discharged(g, {})
    assert not R.discharged({**g, "carry": ["a"]}, {})
    assert not R.discharged(G("G", "review", res={"commit": "0123abcd"}), {})
    assert not R.discharged(G("G", "carries-open"), {})
    return "merged, carries-open, none pending"


@reg("9addb2ee16")
def c_sink():
    f = R.carry_receivable
    assert f(G("A", "queued", files=["x"])) and not f(G("A", "queued", files=[])) and f(G("A", "queued"))
    assert not any(f(G("A", s, files=["x"])) for s in R.CARRY_DEST_CLOSED)
    assert f(G("A", "queued", files=[], issues=[1])) and f(G("A", "queued", files=[], res={"pr": 1}))
    return "sink and closed destinations refused"


@reg("7a74de29eb")
def c_phase_test():
    ro = {"groups": [G("R10-PH", res={"branch": "handoff/other"})]}
    got = R.group_for_branch(ro, "handoff/r10-ph-p2")
    assert got == "R10-PH", got
    return got


@reg("d81e094569")
def c_noid():
    got = R.dispatch_rank({"groups": [{"group": None, "hotfix": True}]}, None, set())
    assert got == R.RANK_OTHER, got
    return str(got)


@reg("80641ec331")
def c_bug():
    ro = {"groups": [G("B", kind="bug"), G("O", kind="bug", source="outside"), G("O2", source="outside"), G("P")]}
    got = [R.dispatch_rank(ro, g, set()) for g in ("O", "O2", "B", "P")]
    assert got == [1, 1, 2, 2], got
    return str(got)


@reg("1c6feb971b")
def c_froot():
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        (r / "dev/governance/dimensions").mkdir(parents=True)
        (r / "dev/governance/dimensions/D99.md").write_text("x")
        (r / "dev/audit/config").mkdir(parents=True)
        (r / "dev/audit/config/bugclasses.json").write_text('{"Planted": {}}')
        real = next(iter(json.loads(src("dev/audit/config/bugclasses.json"))))
        f = R.convergence_why
        assert f("found_by", "D99", {}, (), r) is None and f("found_by", "D3", {}, (), r)
        assert f("family", "Planted", {}, (), r) is None and f("family", real, {}, (), r)
    assert 'froot = Path(td) / "vocab"' in src(F)
    return "planted vocabulary only"


@reg("b537fab7b3")
def c_status():
    t = ("# R10-RCA-STATUS: why the board missed a dispatch\n\nThis is the root-cause seat for R10-S.\n"
         "| group | state |\n|---|---|\n| R10-T | dispatched |\n\n## 1. Cases\n\nR10-U waited.\n")
    got = R.rca_subjects(t)
    assert "R10-S" in got and "R10-T" not in got and "R10-U" not in got, got
    return "R10-S only"


noclaim("d23e6647e6", "noqa pragma")


@reg("3f530a53d8")
def c_norca():
    with tempfile.TemporaryDirectory() as td:
        r = Path(td)
        (r / "dev/audit/rca").mkdir(parents=True)
        (r / "dev/audit/rca/N.md").write_text("Cause of R10-D, found again.\n")
        assert R.rca_lists("N", {"group": "R10-D"}, r) and not R.rca_lists("N", {"group": "R10"}, r)
    return "admitted by whole token"


@reg("bcf92afc21")
def c_which_ref():
    def mk(has, ahead, ls="wave-r10-groups.json"):
        def g(a):
            if a[0] == "ls-tree":
                return 0, ls
            if a[0] == "rev-parse":
                return (0 if has else 1), ""
            return (1 if ahead else 0), ""
        return R.default_roster_ref(g)
    br = "origin/handoff/audit-r10-roster"
    assert mk(True, False) == (br, "")
    a = mk(True, True); b = mk(False, False); c = mk(True, False, "")
    assert a[0] == br and a[1] and b[0] == "origin/main" and b[1] and c[0] == "origin/main" and c[1]
    return "branch if present else main; note when not current"


@reg("41e22e5926")
def c_unreadable():
    with temp_repo({"d/f.txt": "unique-1\n"}) as r:
        blob = git(r, "rev-parse", "HEAD:d/f.txt").stdout.strip()
        tree = git(r, "rev-parse", "HEAD:d").stdout.strip()
        obj = lambda s: r / ".git/objects" / s[:2] / s[2:]
        absent = git(r, "cat-file", "-e", "HEAD:d/nope").returncode
        assert obj(blob).is_file()
        obj(blob).unlink()
        gone = git(r, "cat-file", "-e", "HEAD:d/f.txt").returncode
        assert absent and gone, (absent, gone)
        assert obj(tree).is_file()
        obj(tree).unlink()
        a = git(r, "rev-parse", "--verify", "--quiet", "HEAD:zz").returncode
        b = git(r, "rev-parse", "--verify", "--quiet", "HEAD:d/f.txt").returncode
        assert a == 1 and b == 1, (a, b)
        assert R.blob_at(str(r), "HEAD", "d/f.txt")[0] is None
    body = fn_src(F, "_self_test")
    last = body.index('"not \'is not a file\'"')
    assert body.index("def drop(") < last and "had = p.is_file()" in body
    return f"cat-file -e {absent}/{gone}; rev-parse {a}/{b}"


@reg("e17c7b99b2")
def c_finders():
    ro = {"groups": [G("C", "in-progress", gates_finders=True), G("N", "queued", gates_finders=False),
                     G("U", "queued"), G("D", "done")]}
    got = R.architect_groups(ro)
    assert got == (["N", "U"], ["U"]), got
    return str(got)


@reg("74ef894786")
def c_plants():
    lit = "audit-r" + "10"
    h = R.round_literal_hits
    plants = {
        "argparse default": f'ap.add_argument("--d", default="{lit}")\n',
        "argparse help": f'ap.add_argument("--d", help="{lit}")\n',
        "parameter default": f'def f(r="{lit}"):\n    pass\n',
        "parameter fallback": f'def f(r=None):\n    if not r:\n        r = "{lit}"\n',
        "or fallback": f'def f(r):\n    return r or "{lit}"\n',
        ".get fallback": f'def f(d):\n    return d.get("r", "{lit}")\n',
        "conditional fallback": f'def f(x):\n    return x if x else "{lit}"\n',
        "module constant": f'REF = "{lit}"\n',
        "docstring default": f'"""default {lit}"""\n',
    }
    for shape, s in plants.items():
        got = h("tools/x/p.py", s)
        assert len(got) == 1 and f": {shape}: " in got[0], (shape, got)
    implemented = set(re.findall(r'hit\([^\n]*?, "([^"]+)"\)', inspect.getsource(h)))
    assert implemented <= set(plants), implemented
    body = fn_src(F, "_self_test")
    assert all(f'"{s}": f' in body for s in plants) and 'r10 = "audit-r" + "10"' in body
    assert h("tools/x/p.py", f'def _self_test():\n    R = x or "{lit}"\n') == []
    assert h("tools/audit/round4/p.py", plants["module constant"]) == []
    assert h("tools/release/stamp.py", f'REGISTER_DIR = "{lit}"\n') == []
    assert h("tools/x/p.py", 'def f(n):\n    return n or f"audit-r{n}"\n') == []
    return f"{len(plants)} shapes refused; nulls pass"


def _cli(*args):
    env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(ROOT.parent)}
    return subprocess.run([sys.executable, "-I", "-B", str(SEAT / "roster_lib.py"), "brief-lines", *args],
                          capture_output=True, text=True, cwd=str(ROOT), env=env)


@reg("693cedb9ee")
def c_cli():
    assert "roster_lib.py brief-lines" in src("tools/pr/prepr.sh")
    with temp_repo({f"{R.ROSTERS_DIR}/wave-r1-groups.json": json.dumps({"groups": [G("A", enumeration="E"), G("B", after=["A"])]})}) as r:
        def run(br):
            return subprocess.run([sys.executable, "-I", "-B", str(SEAT / "roster_lib.py"), "brief-lines", "HEAD", br],
                                  capture_output=True, text=True, cwd=str(r))
        a, b = run("handoff/a"), run("nobody")
    c = _cli("origin/nope", "x")
    assert (a.returncode, b.returncode, c.returncode) == (0, 0, 0) and "Valid `Carry:`" in a.stdout and "no roster group" in b.stdout
    return "rc 0 for hit, miss and bad ref"


@reg("e27a866646")
def c_missing_ref():
    c = _cli("origin/no-such-ref", "x")
    assert c.returncode == 0 and c.stdout.startswith("unreadable:") and "Traceback" not in c.stderr, (c.returncode, c.stdout, c.stderr)
    return c.stdout.strip()
