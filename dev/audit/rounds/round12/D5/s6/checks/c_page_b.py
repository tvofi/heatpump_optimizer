"""Executed checks for the units of plan_page.py below line 986."""
from pathlib import Path
import ast, contextlib, copy, datetime as dt, html, inspect, io, json, random, re, subprocess, sys, tempfile, types

import plan_page as M
import plan_phases
import roster_lib
import replan

F = "tools/audit/seat/plan_page.py"
ROOT = Path(M.__file__).resolve().parents[3]
CHECKS = {}
RP = "dev/programme/rosters/wave-r9-groups.json"
SRC = "main:" + RP
START = dt.datetime(2026, 1, 5)


def reg(h, flags=(), why="", truth=None):
    def deco(fn):
        CHECKS[f"{F}#{h}"] = {"check": fn, "flags": set(flags), "why": why}
        if truth:
            CHECKS[f"{F}#{h}"]["truth"] = truth
        return fn
    return deco


def noclaim(h, why):
    CHECKS[f"{F}#{h}"] = {"noclaim": why, "flags": set(), "why": ""}


def grp(gid, lane, after=(), stage="not-started", branch="", commit=None, issues=(), fixes=(), **kw):
    resume = {"stage": stage}
    if branch:
        resume["branch"] = branch
    if commit:
        resume["commit"] = commit
    return {"group": gid, "lane": lane, "kind": "defect", "size": "S", "after": list(after),
            "issues": list(issues), "fixes": list(fixes), "brief": f"Does {gid}. More.",
            "resume": resume, **kw}


def roster():
    return {"groups": [
        grp("R9-DONE-SHA", "CO", stage="done", commit="aaaaaaa1", issues=(11,), fixes=(11,)),
        grp("R9-DONE-BR", "CO", stage="done", commit="bbbbbbbb"),
        grp("R9-DONE-NONE", "LE", stage="done", commit="cccccccc"),
        grp("R9-LIVE", "LE", stage="in-progress", branch="fix/r9-live-g", issues=(12,)),
        grp("R9-PART", "UX"),
        grp("R9-BLOCK", "UX", after=("R9-LIVE",)),
        grp("R9-READY", "IN", after=("R9-DONE-SHA",), issues=(13,), fixes=(13,), source=roster_lib.OUTSIDE),
        dict(grp("R9-HELD", "IN", stage="absorbed"), absorbed_into="R9-DONE-SHA")]}


def snap():
    def m(n, title, head, sha, day):
        return {"number": n, "title": title, "head_ref": head, "merge_commit_sha": sha,
                "merged_at": f"2026-01-0{day}T00:00:00Z"}
    return {"issues": [{"number": 11, "title": "eleven", "state": "CLOSED"},
                       {"number": 12, "title": "twelve", "state": "OPEN"},
                       {"number": 13, "title": "thirteen", "state": "OPEN"},
                       {"number": M.TRACKING_ISSUE, "title": "tracking", "state": "OPEN"}],
            "open_prs": [{"number": 31, "head_ref": "handoff/r9-live-g-pr", "title": "x"},
                         {"number": 32, "head_ref": "fix/other", "title": "ci: y (R9-READY)"},
                         {"number": 33, "head_ref": "fix/two", "title": "R9-READY and R9-PART"}],
            "merged_prs": [m(21, "x", "elsewhere", "aaaaaaa1" + "0" * 32, 1),
                           m(22, "y", "fix/r9-done-br", "d" * 40, 2),
                           m(23, "R9-PART: part one", "fix/r9-part-1", "e" * 40, 3)]}


def durations():
    return json.loads((ROOT / "tools/plan/durations.json").read_text(encoding="utf-8"))


def mkplan(r=None, **kw):
    return replan.build_plan(r or roster(), durations(), dict(replan.DEFAULT_CAPS), START, "v1.0.0",
                             "main", "0" * 40, round_n=9, **kw)


def rows_of(r, p, s=None):
    return {x["g"]: x for x in M.build_rows(r, p, s or snap())}


def page(r=None, p=None, s=None, flow=None, phases=None):
    r = r or roster()
    return M.render(r, SRC, p or mkplan(r), s or snap(), flow, phases)


def fx():
    return (plan_phases.fixture(), [], "dev/programme/round9/phases.json")


def capacity(p, frac_from=1 / 3, frac_to=1 / 2, reason="A spent", closure=True):
    a, z = M.time_axis(p)
    f, t = a + (z - a) * frac_from, a + (z - a) * frac_to
    cap = {"measured_at": M.iso_(a), "straddle_resume_minutes": 60,
           "pauses": [{"from": M.iso_(f), "to": M.iso_(t), "reason": reason, "hours": 1.0}],
           "paused_hours": 1.0, "deferred": [], "cut": {},
           "runs": [{"from": M.iso_(a), "to": M.iso_(f), "account": "A"}],
           "accounts": [{"id": "A", "weekly_used_pct": 90, "resets_at": M.iso_(t)}],
           "burn_pct_per_hour": {"A": 2.0}, "exhaustion": {"A": M.iso_(f)}}
    if closure:
        cap["closure_without_pauses"] = M.iso_(z - (t - f))
    return dict(p, capacity=cap)


def self_test(mutate=None, patch=None):
    """Run `_self_test` of a copy of the module compiled from (mutated) source."""
    src = Path(M.__file__).read_text(encoding="utf-8")
    if mutate:
        old, new = mutate
        assert src.count(old) == 1, f"anchor {old!r} occurs {src.count(old)} times"
        src = src.replace(old, new)
    mod = types.ModuleType("plan_page_copy")
    mod.__file__ = M.__file__
    path0 = list(sys.path)
    exec(compile(src, M.__file__, "exec"), mod.__dict__)
    if patch:
        patch(mod)
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = mod._self_test()
    finally:
        sys.path[:] = path0
    return rc, out.getvalue()


def nested(name, env):
    """Compile a helper nested inside `_self_test`, with `env` as its globals."""
    tree = ast.parse(Path(M.__file__).read_text(encoding="utf-8"))
    node = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name)
    ns = dict(env)
    exec(compile(ast.Module(body=[node], type_ignores=[]), M.__file__, "exec"), ns)
    return ns[name]


@reg("bb22dbaf92", truth="the template places {{phases}} after the swimlanes, waves of the lanes come first: the phases are drawn BELOW the group lanes")
def c_bb22():
    r, p = roster(), mkplan()
    before = json.dumps([r, p])
    one, two = page(r, p, phases=fx()), page(r, p, phases=fx())
    assert one == two and json.dumps([r, p]) == before, "not pure"
    bad = page(phases=(None, ["boom"], "where/phases.json"))
    assert "PHASES UNAVAILABLE" in bad and "where/phases.json" in bad
    lanes, ph = one.index("<h2>Swimlanes</h2>"), one.index('id="phases"')
    assert ph < lanes, f"doc says the phases are drawn above the lanes; offsets phases={ph} lanes={lanes}"
    return "phases above lanes"


@reg("fd803f53cc")
def c_fd803():
    r = roster()
    r["groups"] += [grp("R10-NEXT-A", "IN", issues=(77, 13))]
    s = snap()
    s["issues"] += [{"number": 77, "title": "n", "state": "OPEN"}]
    p = replan.build_round_plan(r, durations(), dict(replan.DEFAULT_CAPS), START, "v1.0.0", "main",
                                "0" * 40, round_n=9)
    out = page(r, p, s)
    cur, nxt = out.split('<div id="tab-next"')
    cur = cur[cur.index('<div id="tab-cur"'):]
    assert "NEXT-A" not in cur and "NEXT-A" in nxt
    n = re.search(r"<b>(\d+)</b><span>open issues", out).group(1)
    assert n == "2", f"open issues {n}; 77 is carried only by the next round, 13 by both"
    return f"current tab excludes R10, open issues {n}"


@reg("3a65881d74")
def c_3a65():
    r = roster()
    r["groups"] += [grp("R9-CO", "CO", stage="carries-open"), grp("R9-BP", "CO", after=("R9-LIVE",)),
                    grp("R9-LP", "CO", stage="in-progress")]
    s = snap()
    for i, g in enumerate(("R9-CO", "R9-BP", "R9-LP", "R9-DONE-SHA", "R9-HELD")):
        s["merged_prs"].append({"number": 40 + i, "title": f"{g}: part", "head_ref": "z",
                                "merge_commit_sha": "f" * 40, "merged_at": "2026-01-04T00:00:00Z"})
    p = mkplan(r)
    rows = rows_of(r, p, s)
    lab = {g for g, x in rows.items() if "part merged" in x["label"]}
    flag = {g for g, x in rows.items() if x["part"]}
    n = int(re.search(r"<b>(\d+)</b><span>part merged", page(r, p, s)).group(1))
    assert lab == flag == {"R9-PART", "R9-CO", "R9-BP", "R9-LP"} and n == len(lab), (lab, flag, n)
    return f"strip {n} = labels {sorted(lab)}"


@reg("9254e87b80")
def c_9254():
    out = M.unavailable_page("x <y>")
    figs = re.findall(r"<b>(.*?)</b>", out)
    assert figs and set(figs) == {"—"} and "<table" not in out and "x &lt;y&gt;" in out, figs
    assert "UNAVAILABLE" in out
    return f"{len(figs)} dashes, no table"


@reg("a61cee78b1")
def c_a61():
    with tempfile.TemporaryDirectory() as td, contextlib.redirect_stderr(io.StringIO()):
        f = Path(td) / "p.html"
        rc = M._refuse(str(f), "why", ["d"])
        assert rc == 1 and f.read_text(encoding="utf-8") == M.unavailable_page("why"), rc
    return "returns 1, page written"


noclaim("7896235bdd", "section banner")
noclaim("eede6b36f4", "section banner")


@reg("fec04c9dbd")
def c_fec0():
    seen = {}
    mt = M.mt
    old = mt.bottleneck_metrics, mt.critical_read, mt.flow_default_until
    mt.bottleneck_metrics = lambda ctx, until, log, cap: seen.update(r=ctx.roster, cap=cap) or {"ok": 1}
    mt.critical_read = lambda *a: (None, "x")
    mt.flow_default_until = lambda *a: None
    try:
        r = roster()
        got = M.flow_metrics(".", "main", RP, r, {"generated": {"caps": {"slots": 7}}}, None)
    finally:
        mt.bottleneck_metrics, mt.critical_read, mt.flow_default_until = old
    assert got == {"ok": 1} and seen["r"] is r and seen["cap"] == 7, seen
    return "bottleneck_metrics(roster passed in, wip_cap=plan slots 7)"


@reg("259ab3ef31", truth="an <svg> without a viewBox is skipped entirely (no overlap check), as is a <text> holding child elements")
def c_259a():
    two = '<text x="10" y="20">aaaa</text><text x="12" y="20">bbbb</text>'
    got = M.svg_geometry_issues(f'<svg viewBox="0 0 100 100">{two}</svg>')
    assert any(x.startswith("OVERLAP") for x in got), got
    clip = M.svg_geometry_issues('<svg viewBox="0 0 30 30"><text x="10" y="20">abcdefgh</text></svg>')
    assert any(x.startswith("CLIP") for x in clip), clip
    nov = M.svg_geometry_issues(f"<svg>{two}</svg>")
    assert nov, f"doc says every <svg> is checked; overlapping texts in an svg without viewBox give {nov}"
    return "every svg checked"


@reg("991d3a9c2c")
def c_991d():
    import socket
    calls, real = [], subprocess.run

    def spy(a, *x, **k):
        calls.append([str(v) for v in a])
        return real(a, *x, **k)

    def no_net(*a, **k):
        raise AssertionError("network")
    old = socket.socket.connect
    socket.socket.connect, subprocess.run = no_net, spy
    try:
        rc, out = self_test()
    finally:
        socket.socket.connect, subprocess.run = old, real
    assert rc == 0, out[-500:]
    assert not [c for c in calls if c[0] == "gh"], "gh was run"
    src = inspect.getsource(M._self_test)
    for word in ('"done", 3', '"held", 1', "maps by", "is struck", "summary strip counts",
                 "methodology states", "a stale plan is refused"):
        assert word in src, word
    return out.strip().splitlines()[-1]


@reg("dea5787473")
def c_dea5():
    import plan_public
    assert plan_public.refusal(page(phases=fx())) is None
    assert plan_public.refusal("<p>/" + "home/u/x</p>") is not None
    assert "plan_public.refusal(text)" in inspect.getsource(M._self_test)
    return "plan_public.refusal: None on the page, refuses a home path"


@reg("9df324d7df")
def c_9df3():
    low, up = "R11-SEAM-store-cells", "R11-CARRY-PREDICT"
    r = {"groups": [grp("R11-SEAM", "a"), grp(low, "a"), grp(up, "a")]}
    for g in (low, up):
        assert M.group_of_pr(r, "", f"{g}: x") == g
        assert M._DELIVERY_TITLE.match(f"{g}: x").group(1) == g
    assert M.group_of_pr({"groups": [grp("R11-SEAM", "a")]}, "", f"{low}: x") is None
    assert roster_lib.GROUP_NAME in M._GROUP_ID.pattern and roster_lib.GROUP_NAME in M._DELIVERY_TITLE.pattern
    return "lower-case segment read whole"


@reg("aa3331bc1b")
def c_aa33():
    r, head = roster(), "handoff/r9-live-g-pr"
    assert roster_lib.group_for_branch(r, head) is None
    assert M.group_of_pr(r, head, "x") == "R9-LIVE"
    for g in r["groups"]:
        g["resume"].pop("branch", None)
    assert M.group_of_pr(r, head, "x") is None
    return "only the resume.branch tail answers"


@reg("0cf2766bfe")
def c_0cf2():
    r = roster()
    assert M.group_of_pr(r, "elsewhere", "x") is None
    assert rows_of(r, mkplan(r))["R9-DONE-SHA"]["pr"] == "#21"
    next(g for g in r["groups"] if g["group"] == "R9-DONE-SHA")["resume"].pop("commit")
    got = rows_of(r, mkplan(r))["R9-DONE-SHA"]["pr"]
    assert got != "#21", got
    return f"with commit #21, without {got}"


@reg("ee203f0898")
def c_ee20():
    r = {"groups": [grp("R9-A", "CO", issues=(1,))]}
    p = {"groups": {"R9-A": {"finish": "2026-01-05T10:00:00Z"}}}
    o, before = {1, 2}, json.dumps([r, p])
    a, b = M.project_issues(r, p, o), M.project_issues(r, p, o)
    assert a == b and json.dumps([r, p]) == before and o == {1, 2}
    assert a["close_at"] == {1: dt.datetime(2026, 1, 5, 10)} and a["other"] == {2}
    return "pure: same result, arguments unchanged"


@reg("87e764b3a5")
def c_87e7():
    rc, out = self_test(mutate=("    page = re.sub(r\"\\{\\{(\\w+)\\}\\}\"",
                                "    raise RuntimeError('boom')\n    page = re.sub(r\"\\{\\{(\\w+)\\}\\}\""))
    assert rc == 1 and "FAIL the fixture arms ran to the end (got: RuntimeError: boom" in out, out[-400:]
    rc2, out2 = self_test(mutate=("    page = re.sub(r\"\\{\\{(\\w+)\\}\\}\"",
                                  "    raise RuntimeError('boom')\n    page = re.sub(r\"\\{\\{(\\w+)\\}\\}\""),
                          patch=lambda m: setattr(m, "group_of_pr", lambda *a: None))
    fails = [l for l in out2.splitlines() if l.startswith("FAIL")]
    assert rc2 == 1 and len(fails) > 1, fails
    return f"crash reported as FAIL, with {len(fails) - 1} earlier failures"


@reg("19f6fb8e9f", truth="no orch-machinery DESIGN.md is in the tree; the harness file and the five defect mutants exist and each fails its arm")
def c_19f6():
    h = ROOT / "dev/audit/harnesses/r10_plan_page_mutants.py"
    assert h.is_file(), "mutant harness missing"
    tree = ast.parse(h.read_text(encoding="utf-8"))
    lst = next(n.value for n in tree.body if isinstance(n, ast.Assign)
               and getattr(n.targets[0], "id", "") == "MUTANTS")
    found = 0
    for t in lst.elts:
        name = ast.literal_eval(t.elts[0])
        if not name.startswith("defect-"):
            continue
        found += 1
        rc, out = self_test(mutate=(ast.literal_eval(t.elts[2]), ast.literal_eval(t.elts[3])))
        num = name.split("-")[1]
        assert rc == 1 and f"FAIL defect {num}" in out, f"{name} does not fail its arm"
    assert found == 5, found
    docs = [p for p in ROOT.rglob("DESIGN.md") if p.parent.name == "orch-machinery"]
    assert docs, "doc cites orch-machinery DESIGN.md S8 and 6.7; no such file is in the tree (5 mutants do fail their arms)"
    return "5 mutants fail their arms"


@reg("2f1fe90f4a")
def c_2f1f():
    r = roster()
    after = next(g for g in r["groups"] if g["group"] == "R9-READY")["after"]
    assert after == ["R9-DONE-SHA"]
    assert rows_of(r, mkplan(r))["R9-READY"]["blk"] == []
    assert 'scratch_edges = {"R9-READY": ["R9-LIVE"]}' in inspect.getsource(M._self_test)
    next(g for g in r["groups"] if g["group"] == "R9-READY")["after"] = ["R9-LIVE"]
    assert rows_of(r, mkplan(r))["R9-READY"]["blk"] == ["R9-LIVE"]
    return "blk follows the roster's after"


@reg("92dae478c7")
def c_92da():
    s = snap()
    op = [i for i in s["issues"] if i["state"] == "OPEN" and i["number"] not in M.TRACKING_ISSUES]
    assert len(s["issues"]) - 1 == 3 and len(op) == 2
    out = page()
    assert "<b>2</b><span>open issues" in out
    row = rows_of(roster(), mkplan())["R9-DONE-NONE"]
    assert row["pr"] == "merged" and "#cccccccc" not in out, row["pr"]
    return "len-1 = 3, page says 2; no-PR done row reads 'merged'"


@reg("2fa71401e4")
def c_2fa7():
    out = page()
    row = rows_of(roster(), mkplan())["R9-HELD"]
    assert row["st"] == "held" and row["label"] == "absorbed into DONE-SHA", row
    assert '<span class="pill held">absorbed into DONE-SHA</span>' in out
    assert "<b>3</b><span>groups merged" in out
    return "held pill and label, merged count 3"


@reg("8ee6d13a8f")
def c_8ee6():
    r = roster()
    next(g for g in r["groups"] if g["group"] == "R9-READY").update(
        owner_price_minutes=240, owner_price_cite="x: Price it at 4h")
    out = page(r)
    hit = [t for t in re.findall(r"<tr class=.*?</tr>", out) if "owner-stated price, not measured" in t]
    assert len(hit) == 1 and ">READY<" in hit[0], len(hit)
    assert "owner-stated price" not in page()
    return "tag on READY's row only"


@reg("a44bcd3679")
def c_a44b():
    def run(carry, issues=(12,), commit="fffffff1"):
        r = {"groups": roster()["groups"] + [
            dict(grp("R9-DIS", "CO", stage="carries-open", commit=commit, issues=issues), carry=carry),
            grp("R9-AFTER", "CO", after=("R9-DIS",))]}
        p = mkplan(r)
        rows = rows_of(r, p)
        return p["groups"]["R9-DIS"], rows["R9-DIS"], rows["R9-AFTER"]["blk"]
    pg, row, blk = run(["a [moved: R9-READY]", "b [dismissed: dup]"])
    assert pg.get("discharged") and row["st"] == "done" and blk == [], row
    assert "record owed: close or re-own #12" in row["label"], row["label"]
    assert "record owed: set-stage done" in run(["a [moved: R9-READY]"], issues=())[1]["label"]
    pg, row, blk = run(["a [moved: R9-READY]", "b"])
    assert not pg.get("discharged") and row["st"] == "held" and blk == ["R9-DIS"], row
    pg, row, blk = run(["a [moved: R9-READY]"], commit=None)
    assert row["st"] == "held", "unmerged group rendered merged"
    return "discharged renders done; unmarked carry or no merge stays held"


def flow_dict():
    import bottleneck_check
    f = bottleneck_check._fixture(closed=(4, ""), batches=(None, "no train log named"),
                                  merge_wait=(([{"pr": 7, "hours": 3.0, "kind": "group", "at_head": True}], 0), ""))
    f.update(until="2026-01-05 00:00:00+00:00", lead=(({"S": [1.5, 2.5]}, 0), ""))
    return f


@reg("bc10cacdf4")
def c_bc10():
    import bottleneck_check
    p, f = mkplan(), flow_dict()
    out = page(p=p, flow=f)
    for a in bottleneck_check.judge(f):
        assert html.escape(a) in out, a
    for w in ("0.67/h", "S 2.5 h (n 2)", "19 vs cap 20", "#7</td>", f["until"], "no train log named"):
        assert w in out, w
    sec = out[out.index("Critical-path lane"):out.index("Bottlenecks")]
    got = re.findall(r'<td class="g">([^<]*)</td><td class="st">', sec)
    want = [M.short(g) for g in p["critical_path"]]
    assert got == want, (got, want)
    return f"lane {got}, {len(bottleneck_check.judge(f))} alerts drawn"


@reg("b3a78cf3aa")
def c_b3a7():
    r = {"groups": roster()["groups"] + [
        dict(grp("R9-DIS", "CO", stage="carries-open", commit="fffffff1"), carry=[])]}
    p = mkplan(r)
    rows, out = rows_of(r, p), page(r, p)
    for g in ("R9-DONE-SHA", "R9-DONE-BR", "R9-DONE-NONE", "R9-HELD", "R9-DIS"):
        x = rows[g]
        assert x["tier"] is None and x["finish"] is None and x["why"] == "", (g, x["tier"], x["why"])
        assert f'data-name="{M.short(g)}"' not in out and p["groups"][g].get("done"), g
    return "merged, absorbed, discharged: no bar, tier or reason"


@reg("2daf409e03")
def c_2daf():
    r = roster()
    next(g for g in r["groups"] if g["group"] == "R9-PART")["hotfix"] = True
    next(g for g in r["groups"] if g["group"] == "R9-BLOCK")["after"].append("R9-PART")
    p = mkplan(r)
    off = dict(p, critical_path=["R9-BLOCK"])
    on = dict(p, critical_path=["R9-PART", "R9-BLOCK"])
    for q in (off, on):
        rows = rows_of(r, q)
        assert [g for g, x in rows.items() if x["hot"]] == ["R9-PART"], q["critical_path"]
    assert not any(x["hot"] for x in rows_of(r, dict(p, critical_path=["R9-PART"])).values())
    return "marked off and on the chain; not without a waiting critical group"


@reg("e1ea9c2d8e")
def c_e1ea():
    a = roster_lib.is_hotfix({"group": "R9-PART", "kind": "bug"})
    b = roster_lib.is_hotfix({"group": "R9-PART", "kind": "bug", "hotfix": True})
    assert a is False and b is True, (a, b)
    return "bug without flag False, with flag True"


@reg("6582666972")
def c_6582():
    r = roster()
    next(g for g in r["groups"] if g["group"] == "R9-PART")["hotfix"] = True
    next(g for g in r["groups"] if g["group"] == "R9-BLOCK")["after"].append("R9-PART")
    p = mkplan(r)
    p["critical_path"] = ["R9-PART", "R9-BLOCK"]
    marked = nested("marked", {"re": re, "render": M.render, "roster_lib": roster_lib,
                               "snap": snap(), "plan": p})
    got = marked(r, p)
    assert got == ["PART"], got
    assert marked(roster(), p) == []
    return f"marked() = {got} (row also carrying the critical mark)"


@reg("4b1de7f2a2")
def c_4b1d():
    p, rnd = mkplan(), random.Random(1)
    a, z = M.time_axis(p)
    rows = M.build_rows(roster(), p, snap())
    for trial in range(200):
        n = rnd.randint(2, 15)
        base = a + (z - a) * rnd.random()
        ats = [min(z, max(a, base + dt.timedelta(minutes=rnd.randint(-90, 90)))) for _ in range(n)]
        if trial % 3 == 0:
            ats = [z - dt.timedelta(minutes=rnd.randint(0, 60)) for _ in range(n)]
        q = dict(p, stamps=[dict(p["stamps"][0], version=f"v{rnd.randint(1, 30)}.{i}.0", at=M.iso_(t))
                            for i, t in enumerate(ats)])
        svg, _ = M.swimlanes(q, rows)
        labs = re.findall(r'<text x="([\d.]+)" y="([\d.]+)" class="stamplab"(?: text-anchor="(end)")?>([^<]*)<', svg)
        assert len(labs) == n, (len(labs), n)
        boxes = []
        for x, y, anc, v in labs:
            x, y, w = float(x), float(y), len(v) * M.STAMP_LABEL_PX_PER_CHAR
            x0 = x - w if anc else x
            assert x0 >= 0 and x0 + w <= 1180, "clipped"
            boxes.append((x0, y - 10, x0 + w, y))
        for i, u in enumerate(boxes):
            for v in boxes[i + 1:]:
                assert not (u[0] < v[2] and v[0] < u[2] and u[1] < v[3] and v[1] < u[3]), (u, v)
    return "200 clustered stamp sets: no label box intersects or clips"


def _links():
    p = mkplan()
    apart = copy.deepcopy(p)
    apart["groups"]["R9-BLOCK"]["lane"] = "Product UX"
    out = []
    for q in (p, apart):
        s = page(p=q)
        out.append((s.count('class="critline"'), len(q["critical_path"]) - 1,
                    re.search(r"(\d+) of (\d+) critical-path links", s).groups()))
    return out


@reg("0b8c8568a4")
def c_0b8c():
    got = _links()
    for drawn, total, cap in got:
        assert cap == (str(drawn), str(total)), got
    assert [(d, t - d) for d, t, _ in got] == [(0, 1), (1, 0)], got
    return f"(drawn, total, caption) = {got}"


@reg("716998e4d4")
def c_7169():
    p = mkplan()
    a, b = p["critical_path"]
    lanes = list(replan.LANES) + sorted({g["lane"] for g in p["groups"].values()
                                         if not g.get("done")} - set(replan.LANES))
    far = abs(lanes.index(p["groups"][a]["lane"]) - lanes.index(p["groups"][b]["lane"]))
    near = abs(lanes.index(p["groups"][a]["lane"]) - lanes.index("Product UX"))
    got = _links()
    assert near == 1 and b == "R9-BLOCK" and got[0][0] == 0 and got[1][0] == 1, (far, near, got)
    return f"lane distance {far} (not drawn) -> {near} (drawn)"


@reg("fd34be0706", truth="a pause band too narrow for 6 characters is drawn with no label; its reason is only in the hover title")
def c_fd34():
    p = mkplan()
    out = page(p=capacity(p))
    assert out.count('class="pauseband"') == 1 and ">paused: A spent</text>" in out
    assert 'id="capacity-strip"' in out and "close without pauses" in out and "projected programme close" in out
    none = page(p=p)
    body = none.split("</style>", 1)[1]
    assert "pauseband" not in body and 'id="capacity' not in none and "close without pauses" not in none
    a, z = M.time_axis(p)
    narrow = page(p=capacity(p, 0.5, 0.5 + 1800 / (z - a).total_seconds()))
    assert narrow.count('class="pauseband"') == 1
    g = re.search(r'<g class="pause">.*?</g>', narrow).group(0)
    assert 'class="pauselab"' in g, "a 30 min pause band is drawn with no label text, only a <title>"
    return "every band labelled"


@reg("aa4246d958")
def c_aa42():
    p = mkplan()
    q = copy.deepcopy(p)
    n = "R9-LIVE" if p["groups"]["R9-LIVE"].get("finish") else "R9-PART"
    g = q["groups"][n]
    s, f = M._t(g["start"]), M._t(g["finish"])
    g["segments"] = [[g["start"], M.iso_(s + (f - s) / 3)], [M.iso_(s + 2 * (f - s) / 3), g["finish"]]]

    def bars(plan):
        svg = M.swimlanes(plan, M.build_rows(roster(), plan, snap()))[0]
        m = re.search(r'<g class="grp"[^>]*data-name="%s".*?</g>' % M.short(n), svg)
        return [(float(x), float(w)) for x, w in re.findall(
            r'<rect x="([\d.]+)" y="[\d.]+" width="([\d.]+)" height="[\d.]+" rx="3" class="bar', m.group(0))]
    two, one = bars(q), bars(p)
    assert len(two) == 2 and len(one) == 1 and sum(two[0]) < two[1][0], (two, one)
    return f"segments {two}, none {one}"


@reg("3cd68f3165")
def c_3cd6():
    p = mkplan()
    long = copy.deepcopy(p)
    long["summary"]["closure"] = M.iso_(START + dt.timedelta(days=60))
    for q in (p, long):
        svg = M.swimlanes(q, M.build_rows(roster(), q, snap()))[0]
        w, mw = map(int, re.search(r'viewBox="0 0 (\d+) .*?min-width:(\d+)px', svg).groups())
        a, z = M.time_axis(q)
        pxh = mw * (w - plan_phases.AXIS_LW - 20) / w / ((z - a).total_seconds() / 3600)
        assert mw >= w and pxh >= M.LANE_MIN_PX_PER_HOUR - 0.01, (w, mw, pxh)
    out = page()
    assert "svg.lanes{max-width:none" in out and ".scroll{overflow-x:auto}" in out
    assert '<div class="scroll"><svg' in out
    return f"60-day axis: min-width {mw}px of {w}, {pxh:.2f} px/h"


@reg("ba3cb50495")
def c_ba3c():
    f = M._other_issues_sentence
    a = f({"other": {5}, "orphans": {}})
    b = f({"other": {5, 6}, "orphans": {5: [], 6: []}})
    z = f({"other": set(), "orphans": {}})
    assert a == "1 other open issue is on no open group." and "listed" not in a, a
    assert b.startswith("2 other open issues are") and "the 2 listed below" in b, b
    assert "listed" not in z
    return f"{a} | {b}"


@reg("4779b7075b")
def c_4779():
    p = mkplan()
    for g in p["groups"].values():
        if not g.get("done"):
            g.update(wave=None, sort_key=[None, 4, None])
    out = page(p=p, flow=flow_dict())
    body = out.split("<script>")[0]
    assert "None" not in body, re.findall(r".{30}None.{20}", body)[:3]
    assert "sort key —, 4, —" in out
    return "no 'None' on the page"


@reg("d390a8f6d5")
def c_d390():
    return c_3a65()


@reg("f182b67617")
def c_f182():
    got = [roster_lib.one_line_brief({"brief": b}) for b in ("# Fixer brief\n\nDo it.", "### Land X\nmore.")]
    assert got == ["Fixer brief", "Land X"], got
    r = roster()
    r["groups"][4]["brief"] = "## Heading here\nbody."
    out = page(r)
    assert '<td class="d">Heading here</td>' in out
    return f"{got}"


@reg("3a1c4a06eb")
def c_3a1c():
    empty = replan.build_plan({"groups": []}, durations(), dict(replan.DEFAULT_CAPS), START, "v1.0.0",
                              "main", "", round_n=9)
    both, groups = page(phases=fx()), page()
    ph = M.render({"groups": []}, SRC, empty, snap(), None, fx())
    assert 'id="phases"' in both and ">LIVE<" in both
    assert 'id="phases"' not in groups and ">LIVE<" in groups
    assert 'id="phases"' in ph and '<tbody id="rows"></tbody>' in ph
    return "both, groups only, phases only all render"


@reg("2a7c93128a")
def c_2a7c():
    main_src = inspect.getsource(replan.main)
    assert "build_round_plan(" in main_src and "durations.json" in main_src
    assert "build_plan(" in inspect.getsource(replan.build_round_plan)
    assert "render(" in inspect.getsource(M.main)
    d = dict(durations(), phase_hours={"finders": 7.5})
    p = replan.build_round_plan(roster(), d, dict(replan.DEFAULT_CAPS), START, "v1.0.0", "main",
                                "0" * 40, round_n=9)
    out = page(p=p, phases=fx())
    assert "7.5 h (plan model)" in out
    return "durations -> build(_round)_plan -> render carries 7.5 h"


@reg("c5ecd2c479")
def c_c5ec():
    r = roster()
    two = {"groups": r["groups"] + [grp("R10-NEXT-A", "IN"), grp("R10-NEXT-B", "IN", after=("R10-NEXT-A", "R9-LIVE"))]}

    def plan(x):
        return replan.build_round_plan(x, durations(), dict(replan.DEFAULT_CAPS), START, "v1.0.0",
                                       "main", "0" * 40, round_n=9)
    p0, p2 = plan(r), plan(two)
    assert {k: v for k, v in p2.items() if k != "next_round"} == p0
    sub = p2["next_round"]["plan"]
    assert sub["generated"]["start"] == p2["summary"]["closure"] and p2["next_round"]["preliminary"]
    out = page(two, p2)
    cur, nxt = out.split('<div id="tab-next"')
    assert "NEXT-" not in cur[cur.index('<div id="tab-cur"'):] and "Preliminary: round 10" in nxt and "NEXT-B" in nxt
    return "round 9 unchanged; round 10 on second tab from round 9 closure"


@reg("0e932f8e05")
def c_0e93():
    p = mkplan()
    e = copy.deepcopy(p)
    e["groups"]["R9-READY"]["live"] = True
    e["groups"]["R9-LIVE"]["live"] = False
    e["generated"].update(liveness="evidence", demoted_live=["R9-LIVE"])
    rows = rows_of(roster(), e)
    assert rows["R9-READY"]["st"] == "live" and rows["R9-LIVE"]["st"] != "live", rows["R9-LIVE"]
    clause = "read from refs and open pull requests"
    assert clause in page(p=e) and clause not in page(p=p)
    return f"READY live, LIVE {rows['R9-LIVE']['st']}; refs clause only on evidence"


@reg("197d7f46fb")
def c_197d():
    r = roster()
    r["groups"] += [grp("R9-DEF", "CO", stage="deferred"),
                    dict(grp("R9-DIS", "CO", stage="carries-open", commit="fffffff1"), carry=[])]
    p = mkplan(r)
    out = page(r, p)
    trs = re.findall(r'<tr class="(\w+)" data-st="\w+" data-part="(\d)">', out)
    for cls, lab in M._STRIP.items():
        n = int(re.search(rf"<b>(\d+)</b><span>{lab}", out).group(1))
        want = sum(1 for c, part in trs if (part == "1" if cls == "partial" else c == cls))
        assert n == want, (cls, n, want)
    m = re.search(r"(\d+) scheduled open groups \(the lanes\), of the (\d+) the table lists as not "
                  r"merged; the other (\d+) are held", out)
    sched, notm, held = map(int, m.groups())
    bars = out.count('<g class="grp"')
    assert notm == sum(1 for c, _ in trs if c != "done") and sched == bars and held == notm - sched, \
        (sched, notm, held, bars)
    return f"strip = rows; lede {sched}+{held}={notm}, bars {bars}"


@reg("d5061456a1")
def c_d506():
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "dev/programme/round11"
        d.mkdir(parents=True)
        (d / "phases.json").write_text("{}", encoding="utf-8")
        a, b = plan_phases.discover(td, round_n=12), plan_phases.discover(td, round_n=11)
    assert a is None and b is not None, (a, b)
    assert 'plan_phases.discover(a.repo, round_n=plan["generated"].get("round"))' in inspect.getsource(M.main)
    return "discover(round_n=12) is None with only round11"


@reg("ac4aea59e7")
def c_ac4a():
    seen = {}

    def patch(mod):
        real = mod.svg_geometry_issues

        def spy(h):
            seen["html"], seen["bad"] = h, real(h)
            return seen["bad"]
        mod.svg_geometry_issues = spy
    rc, out = self_test(patch=patch)
    h = seen["html"]
    labels = re.findall(r'<svg\b[^>]*aria-label="([^"]*)"', h)
    for w in ("Swimlanes", "Projected open issues", "Token capacity"):
        assert w in labels, labels
    assert len(labels) >= 4 and 'id="phases"' in h and len(re.findall(r'data-st="\w+" data-part="\d"><td', h)) == 131
    assert rc == 0 and seen["bad"] == [], seen["bad"][:3]
    ph = h[h.index('id="phases"'):]
    ph = ph[:ph.index("</section>")]
    assert "nstrument" in ph and "start " in ph
    return f"131 rows, svgs {labels}: 0 issues"


@reg("342da61b13")
def c_342d():
    trees, real = [], subprocess.run

    def spy(a, *x, **k):
        res = real(a, *x, **k)
        a = [str(v) for v in a]
        if "commit" in a and a[-1] in ("r", "restore"):
            repo = a[a.index("-C") + 1]
            show = real(["git", "-C", repo, "ls-tree", "-r", "HEAD"], capture_output=True, text=True).stdout
            trees.append((a[-1], show))
        return res
    subprocess.run = spy
    try:
        rc, out = self_test()
    finally:
        subprocess.run = real
    first = trees[0][1]
    restored = next(t for m, t in trees if m == "restore")
    assert rc == 0 and first == restored, (first, restored)
    return "tree after 'restore' equals the first round-9 commit"


@reg("e485b5dcf4")
def c_e485():
    rc, out = self_test(mutate=("    except (OSError, subprocess.CalledProcessError) as exc:\n        print(",
                                "    except subprocess.CalledProcessError as exc:\n        print("))
    want = "FAIL no gh binary: the page is still written, chart omitted, no crash (got: raised FileNotFoundError)"
    assert rc == 1 and want in out, out[-400:]
    return "a crash reports as that check failing"


def _refused(main_fn, td):
    unavailable = nested("unavailable", {"re": re})
    out = Path(td) / "page.html"
    argv = ["--plan", "p", "--html", str(out)]
    return nested("refused", {"json": json, "Path": Path, "td": td, "io": io, "contextlib": contextlib,
                              "main": main_fn, "argv": argv, "out": out, "fetch_refused": None,
                              "unavailable": unavailable}), out


@reg("edea3ba73a")
def c_edea():
    with tempfile.TemporaryDirectory() as td:
        seen = {}

        def fake(argv, fetch=None):
            seen["v"] = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
            return M._refuse(argv[-1] if argv[-2] == "--html" else argv[3], "why-x", [])
        refused, out = _refused(fake, td)
        got = refused({"a": 1}, "why-x")
        assert got == (1, True, True) and seen["v"] == {"a": 1} and not out.exists(), got
    return f"refused() = {got} (rc, refusal page, message)"


@reg("962627662e")
def c_9626():
    with tempfile.TemporaryDirectory() as td:
        def boom(argv, fetch=None):
            raise KeyError("x")
        got = _refused(boom, td)[0]({}, "why")
    assert got[0] == "raised KeyError" and got != (1, True, True), got
    return f"crash gives {got}"


@reg("74d6b7f4e0")
def c_74d6():
    u = nested("unavailable", {"re": re})
    good = M.unavailable_page("w")
    assert u(good)
    assert not u(good + "<table>") and not u(good + "<b>0</b>")
    assert not u(good.replace("PLAN UNAVAILABLE — ", "")) and not u(page())
    return "accepts the refusal page; rejects table, figure, missing heading"


@reg("012c900232")
def c_012c():
    def patch(mod):
        def boom(*a, **k):
            raise ValueError("zz")
        mod.render = boom
    rc, out = self_test(patch=patch)
    assert rc == 1 and "FAIL the fixture arms ran to the end (got: ValueError: zz" in out, out[-300:]
    return "exception reported as a FAIL, rc 1"


@reg("d39f7e1baa")
def c_d39f():
    tpl = M._TEMPLATE
    names = set(re.findall(r"\{\{(\w+)\}\}", tpl))
    assert names and "fill[m.group(1)]" in inspect.getsource(M.render)
    assert not re.search(r"\{\{\w+\}\}", page(roster())), "a {{name}} is left unfilled"
    return f"{len(names)} names filled by render"

