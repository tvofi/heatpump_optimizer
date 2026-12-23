import ast, contextlib, datetime as dt, inspect, io, json, random, re, subprocess, tempfile
from pathlib import Path

import plan_page as M

F = "tools/audit/seat/plan_page.py"
ROOT = Path(M.__file__).resolve().parents[3]
CHECKS = {}
START = dt.datetime(2026, 1, 5)


def add(h, fn, flags=(), why="", truth=None):
    CHECKS[F + "#" + h] = {"check": fn, "flags": set(flags), "why": why}
    if truth:
        CHECKS[F + "#" + h]["truth"] = truth


def noclaim(h, reason):
    CHECKS[F + "#" + h] = {"noclaim": reason, "flags": set(), "why": ""}


def grp(g, lane="Docs", after=(), stage="not-started", branch="", commit=None, issues=(), **kw):
    r = {"stage": stage}
    if branch:
        r["branch"] = branch
    if commit:
        r["commit"] = commit
    return {"group": g, "lane": lane, "kind": "defect", "size": "S", "after": list(after),
            "issues": list(issues), "fixes": [], "brief": f"Does {g}. More.", "resume": r, **kw}


def durations():
    return json.loads((ROOT / "tools/plan/durations.json").read_text())


def mkplan(roster, **kw):
    return M.replan.build_plan(roster, durations(), dict(M.replan.DEFAULT_CAPS), START,
                               "v1.0.0", "main", "a" * 40, round_n=9, **kw)


def base():
    return {"groups": [grp("R9-A", issues=(1,)), grp("R9-B", after=("R9-A",), issues=(2,)),
                       grp("R9-C", stage="done", commit="abcdef12")]}


SNAP = {"issues": [{"number": 1, "title": "one", "state": "OPEN"},
                   {"number": 2, "title": "two", "state": "OPEN"}],
        "open_prs": [], "merged_prs": []}
SRC = "main:dev/programme/rosters/wave-r9-groups.json"


def page(roster=None, plan=None, snap=SNAP, **kw):
    roster = roster or base()
    return M.render(roster, SRC, plan or mkplan(roster), snap, **kw)


def rows_of(roster, snap=SNAP, plan=None):
    return {r["g"]: r for r in M.build_rows(roster, plan or mkplan(roster), snap)}


def pr(n, ref, title="x", sha=None, at="2026-01-01T00:00:00Z"):
    return {"number": n, "head_ref": ref, "title": title, "merge_commit_sha": sha, "merged_at": at}


def done(bad, ok):
    assert not bad, "; ".join(bad)
    return ok


def t(s):
    return M._t(s)


@contextlib.contextmanager
def patched(obj, **kw):
    old = {k: getattr(obj, k) for k in kw}
    for k, v in kw.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(obj, k, v)


def run_main(extra=(), ref="origin/x", stale=None, bad=(), plan=None, fetch_rc=0):
    """main() over a fixture plan, git and the roster reads patched out."""
    roster = base()
    plan = plan or mkplan(roster)
    calls, flows = [], []

    def fake_run(cmd, **kw):
        calls.append(list(cmd))
        return subprocess.CompletedProcess(cmd, fetch_rc, "", "boom")
    with tempfile.TemporaryDirectory() as td:
        pf, out, sf = Path(td, "p.json"), Path(td, "o.html"), Path(td, "s.json")
        pf.write_text(json.dumps(plan))
        sf.write_text(json.dumps(SNAP))
        out.write_text("STALE PAGE")
        with patched(M.subprocess, run=fake_run), \
                patched(M.replan, check_plan=lambda p: list(bad), stale_reason=lambda *a: stale), \
                patched(M.roster_lib, roster_path=lambda *a: SRC.split(":")[1],
                        show_roster=lambda *a: roster), \
                patched(M, flow_metrics=lambda *a: flows.append(a)), \
                contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            rc = M.main(["--plan", str(pf), "--html", str(out), "--repo", td, "--roster-ref", ref,
                         "--github-snapshot", str(sf), *extra], fetch=lambda r: SNAP)
        return rc, out.read_text(), calls, flows


def c_module():
    bad = []
    doc = M.__doc__
    for p in ("tools/plan/replan.py", "tools/audit/seat/plan_page.py", "tools/audit/seat/plan_table.py",
              "tools/audit/seat/plan_phases.py", "tools/audit/seat/state_docs.py"):
        assert (ROOT / p).is_file(), f"missing {p}"
    src = Path(M.__file__).read_text()
    for flag in re.findall(r"--[a-z][a-z-]+", doc):
        assert any(flag in (ROOT / p).read_text() for p in (
            F, "tools/plan/replan.py", "tools/audit/seat/state_docs.py")), flag
    assert "plan.json" not in (ROOT / "tools/audit/seat/plan_table.py").read_text()
    assert "stale_reason(" in inspect.getsource(M.replan.main)
    # refusals
    for kw in (dict(stale="x"), dict(bad=["v"]), dict(fetch_rc=1)):
        rc, text, _, _ = run_main(**kw)
        assert rc == 1 and "PLAN UNAVAILABLE" in text and "<table" not in text and "STALE" not in text, kw
    nomodel = mkplan(base())
    del nomodel["generated"]["model"]
    assert any("model" in v for v in M.replan.check_plan(nomodel))
    rc, _, calls, _ = run_main()
    assert rc == 0 and calls[0][3] == "fetch", "origin ref not fetched first"
    assert not run_main(extra=("--no-fetch",))[2], "--no-fetch still ran git"
    # the listed examples of branch resolution
    r10 = json.loads((ROOT / "dev/programme/rosters/wave-r10-groups.json").read_text())
    assert M.group_of_branch(r10, "fix/r10-ci-layout-g") == "R10-CI-LAYOUT"
    assert M.roster_lib.group_for_branch(r10, "fix/r10-ci-layout-g") is None
    # -pr suffix
    r = {"groups": [grp("R9-Z", branch="fix/abune")]}
    if M.group_of_branch(r, "fix/ab-prune") == "R9-Z":
        bad.append("'-pr' is removed anywhere, not only as a suffix: fix/ab-prune maps to tail abune")
    # status classes
    d = {"groups": [grp("R9-D", stage="carries-open", commit="fffffff1")]}
    st = rows_of(d)["R9-D"]["st"]
    if st != "held":
        bad.append(f"a discharged carries-open group (a disposition, not a done stage) renders {st}")
    ev = {"groups": [grp("R9-E")]}
    p = mkplan(ev)
    p["groups"]["R9-E"]["live"] = True
    if rows_of(ev, plan=p)["R9-E"]["st"] == "live":
        bad.append("live is plan groups[g].live, not resume.stage in LIVE_STAGES")
    # phases
    fx = M.plan_phases.fixture()
    html_ = page(phases=(fx, [], "dev/programme/round9/phases.json"))
    if html_.index('id="phases"') > html_.index("<h2>Swimlanes</h2>"):
        bad.append("the phases section is drawn below the group lanes, not above")
    with tempfile.TemporaryDirectory() as td:
        q = Path(td, "dev/programme/round11")
        q.mkdir(parents=True)
        (q / "phases.json").write_text(json.dumps(fx))
        if M.plan_phases.discover(td, round_n=9) is None and "discover(a.repo, round_n=plan" in src:
            bad.append("without --phases only the plan round's file is read, not the checkout's newest")
    assert "PHASES UNAVAILABLE" in page(phases=(fx, ["v"], "f"))
    # state_docs keeps the last good page
    import state_docs
    s = inspect.getsource(state_docs.draw_plan_page)
    assert "return ({} if held else" in s
    # self-test never reaches gh
    calls = [n for n in ast.walk(ast.parse(inspect.getsource(M._self_test)))
             if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "main"]
    assert calls and all(any(k.arg == "fetch" for k in c.keywords) for c in calls)
    return done(bad, "docstring claims hold")


add("8f745459c1", c_module, truth="carries-open discharged renders done; live comes from plan groups[g].live; "
    "phases are drawn below the lanes and only for the plan's round; '-pr' removed anywhere in the tail")


def c_noqa_readers():
    src = Path(M.__file__).read_text()
    assert "import roster_lib" in src and "import replan" in src
    assert "def stale_reason" not in src and "def show_roster" not in src
    assert "replan.stale_reason(" in src and "roster_lib.show_roster(" in src
    return "roster read via roster_lib.show_roster; freshness via replan.stale_reason"


add("d749d0e0e0", c_noqa_readers)


def c_noqa_imports():
    assert callable(M.mt.bottleneck_metrics) and callable(M.plan_phases.load) and callable(M.plan_phases.section)
    th = M.bottleneck_check.THRESHOLDS
    src = inspect.getsource(M.flow_section)
    lits = [s for s in ("alert below 0.6", "0.7 * takt", "alert above 2 h") if s in src]
    assert not lits, f"plan_page restates alert thresholds as literals: {lits} (THRESHOLDS {th['yield']}, {th['merge-wait']})"
    return "thresholds owned by bottleneck_check only"


add("563b8f77fe", c_noqa_imports, truth="flow_section types the thresholds 0.6, 0.7 and 2 h as its own literals")


def c_record():
    import budget_raise_gate as b
    assert b.RECORD_ISSUES[0] == 201 and M.TRACKING_ISSUES == frozenset(b.RECORD_ISSUES)
    assert M.TRACKING_ISSUE == b.RECORD_ISSUES[-1]
    snap = dict(SNAP, issues=SNAP["issues"] + [{"number": n, "title": "r", "state": "OPEN"}
                                               for n in b.RECORD_ISSUES])
    h = page(snap=snap)
    assert "<b>2</b><span>open issues" in h, "record issues counted"
    assert f"tracking issue #{b.RECORD_ISSUES[-1]}" in h
    return f"count 2 with record issues open; page names #{M.TRACKING_ISSUE}"


add("0028242caf", c_record)


def c_gid():
    assert M._GROUP_ID.findall("x R11-SEAM-store-cells y") == ["R11-SEAM-store-cells"]
    assert M.roster_lib.GROUP_NAME in M._GROUP_ID.pattern
    assert M._DELIVERY_TITLE.match("R11-SEAM-store-cells: t").group(1) == "R11-SEAM-store-cells"
    return "lower-case segment read whole via roster_lib.GROUP_NAME"


add("1e00faff32", c_gid)


def c_floor():
    roster = base()
    p = mkplan(roster)
    p["summary"]["closure"] = "2026-03-05T00:00:00Z"
    svg, _ = M.swimlanes(p, M.build_rows(roster, p, SNAP))
    mw = int(re.search(r"min-width:(\d+)px", svg).group(1))
    now, end = M.time_axis(p)
    per_h = mw / 1180 * (1180 - M.plan_phases.AXIS_LW - 20) / ((end - now).total_seconds() / 3600)
    assert per_h >= M.LANE_MIN_PX_PER_HOUR == 6, per_h
    return f"min-width {mw}px = {per_h:.2f} px/h"


add("b87ed1d6a9", c_floor)


def c_short():
    assert M.short("R10-CI-LAYOUT") == "CI-LAYOUT" and M.short("CI-R10-X") == "CI-R10-X"
    return "short('R10-CI-LAYOUT') = CI-LAYOUT"


add("75a3232945", c_short, why="function short over _ROUND_PREFIX states the same; the example only illustrates")
noclaim("64b713d37d", "section banner")


def c_fetch():
    calls = []
    pulls = [{"number": i, "title": "t", "head": {"ref": "r"}, "merge_commit_sha": "s",
              "merged_at": "2026" if i % 2 else None} for i in range(2500)]

    def fake(cmd, **kw):
        calls.append(cmd)
        out = "[]" if cmd[1] != "api" else json.dumps(pulls[:100]) + "\n" + json.dumps(pulls[100:])
        return subprocess.CompletedProcess(cmd, 0, out, "")
    with patched(M.subprocess, run=fake):
        snap = M.fetch_github("o/r")
    assert all(c[0] == "gh" for c in calls) and len(calls) == 3
    assert set(snap) == {"issues", "open_prs", "merged_prs"}
    api = next(c for c in calls if c[1] == "api")
    assert "--paginate" in api and "state=closed" in api[-1]
    assert len(snap["merged_prs"]) == 1250, len(snap["merged_prs"])
    return snap


def c_8a2d():
    c_fetch()
    rc, _, calls, _ = run_main()
    net = [c for c in calls if c[0] == "git" and "fetch" in c]
    assert rc == 0 and not net, f"main also reaches the network: {net[0][0]} {' '.join(net[0][3:])}"
    return "gh is the only network edge"


add("8a2d59a551", c_8a2d, truth="main() also runs `git fetch -q origin` for an origin/ roster ref")


def c_f0e1():
    c_fetch()
    return "paginated closed pulls, 1250 of 2500 with merged_at kept, no --limit"


add("f0e1e4e068", c_f0e1)


def c_offline():
    for exc in (FileNotFoundError("gh"), subprocess.CalledProcessError(1, "gh")):
        def boom(repo, exc=exc):
            raise exc
        with contextlib.redirect_stderr(io.StringIO()):
            s = M._fetch_or_offline(boom, "o/r")
        assert s == {"issues": [], "open_prs": [], "merged_prs": [], "offline": True}, s
        h = page(snap=s)
        assert "Omitted" in h and "<h2>Swimlanes" in h
    assert M._fetch_or_offline(lambda r: {"k": r}, "o/r") == {"k": "o/r"}
    return "offline snapshot on missing or refusing gh; page draws, chart omitted"


add("4ae5743559", c_offline)
noclaim("f5ed9b80bc", "section banner")


def c_branch():
    r = {"groups": [grp("R9-A"), grp("R9-B", branch="handoff/r9-a")]}
    assert M.group_of_branch(r, "fix/r9-a") == "R9-A", "roster_lib lookup not first"
    r = {"groups": [grp("R9-CI-LAYOUT", branch="handoff/r9-ci-layout-g")]}
    assert M.roster_lib.group_for_branch(r, "fix/r9-ci-layout-g") is None
    assert M.group_of_branch(r, "fix/r9-ci-layout-g") == "R9-CI-LAYOUT"
    r10 = json.loads((ROOT / "dev/programme/rosters/wave-r10-groups.json").read_text())
    assert M.group_of_branch(r10, "fix/r10-ci-layout-g") == "R10-CI-LAYOUT"
    return "roster_lib first, tail fallback maps fix/r10-ci-layout-g"


add("7316c3a518", c_branch)


def c_pr():
    r = {"groups": [grp("R9-A"), grp("R9-B")]}
    assert M.group_of_pr(r, "fix/r9-a", "R9-B") == "R9-A"
    assert M.group_of_pr(r, "x", "y (R9-B)") == "R9-B"
    assert M.group_of_pr(r, "x", "R9-A and R9-B") is None
    assert M.group_of_pr(r, "x", "R9-NOPE") is None
    return "branch first, else the single roster id in the title"


add("38ca371147", c_pr)


def c_merged():
    assert M.merged_pr("G", "abcdef1", {"abcdef1" + "0" * 33: 5}, {"G": 9}) == 5
    assert M.merged_pr("G", "1234567", {"abcdef1": 5}, {"G": 9}) == 9
    assert M.merged_pr("G", None, {"abcdef1": 5}, {"G": 9}) == 9
    return "merge commit first, else the group's branch entry"


add("5826795c1a", c_merged)


def c_key():
    got = M._plain_key([None, 4, "R9-X"])
    assert got == "—, 4, R9-X", got
    roster = base()
    p = mkplan(roster)
    for n in ("R9-A", "R9-B"):
        assert isinstance(p["groups"][n]["sort_key"], list)
    return got


add("7a2733162f", c_key)


def c_wave():
    assert M._wave_text(None) == "—" and M._wave_text(3) == "3" and M._wave_text(0) == "0"
    return "None -> dash, 0 -> '0'"


add("f91651f2cd", c_wave)


def c_rows():
    roster = base()
    rows = M.build_rows(roster, mkplan(roster), SNAP)
    assert sorted(r["g"] for r in rows) == ["R9-A", "R9-B", "R9-C"]
    for k in ("st", "pr", "issues", "blk", "wave", "start", "finish"):
        assert all(k in r for r in rows), k
    return "3 groups, 3 rows with status, PR, issues, blockers, schedule"


add("ae7c9263d2", c_rows)


def c_closed():
    bad = []
    R = M.roster_lib
    for st in ("refused", "deferred"):
        r = {"groups": [grp("R9-X", stage=st), grp("R9-Y")]}
        if not R.is_open(r["groups"][0]) and st not in R.DONE_STAGES + ("absorbed",):
            bad.append(f"the closed predicate also covers {st}")
    r = {"groups": [dict(grp("R9-H", stage="absorbed"), absorbed_into="R9-Y"), grp("R9-Y"),
                    grp("R9-W", after=("R9-H",)),
                    grp("R9-D", stage="carries-open", commit="fffffff1"),
                    grp("R9-E", after=("R9-D",))]}
    rows = rows_of(r)
    assert rows["R9-H"]["st"] == "held" and rows["R9-H"]["label"] == "absorbed into Y"
    assert rows["R9-H"]["start"] is None and rows["R9-W"]["blk"] == []
    assert rows["R9-D"]["st"] == "done" and rows["R9-E"]["blk"] == []
    assert r["groups"][3]["resume"]["stage"] == "carries-open"
    return done(bad, "closed = done stages and absorbed")


add("2d99575227", c_closed, truth="not is_open is CLOSED_STAGES: done, rca-done, absorbed, refused, deferred")


def c_latest():
    r = {"groups": [grp("R9-C", stage="done", commit="0000000")]}
    snap = dict(SNAP, merged_prs=[pr(8, "fix/r9-c", at="2026-01-03T00:00:00Z"),
                                  pr(7, "fix/r9-c", at="2026-01-02T00:00:00Z")])
    got = rows_of(r, snap)["R9-C"]["pr"]
    assert got == "#8", got
    return "latest merged_at wins (#8)"


add("d24ef7dc9b", c_latest)


def c_hot():
    def hot(stage, discharged=False):
        r = {"groups": [grp("R9-H", stage=stage, commit="fffffff1" if discharged else None, hotfix=True),
                        grp("R9-CRIT", after=("R9-H",)), grp("R9-N", hotfix=True),
                        grp("R9-O", after=("R9-N",))]}
        p = mkplan(r)
        p["critical_path"] = ["R9-CRIT"]
        return {k for k, v in rows_of(r, plan=p).items() if v["hot"]}
    assert hot("not-started") == {"R9-H"}, hot("not-started")
    assert hot("refuted") == set() == hot("deferred")
    assert hot("carries-open", True) == set()
    return "marked by the crit group's gating edge only; released and discharged unmarked"


add("f2a94e7544", c_hot)


def c_gates():
    def blk(stage, commit=None):
        r = {"groups": [grp("R9-P", stage=stage, commit=commit), grp("R9-Q", after=("R9-P",))]}
        return rows_of(r)["R9-Q"]["blk"]
    assert blk("not-started") == ["R9-P"] and blk("refuted") == [] and blk("absorbed") == []
    assert blk("carries-open") == ["R9-P"] and blk("carries-open", "fffffff1") == []
    return "gating follows roster_lib.gates; discharged releases"


add("33b16a3225", c_gates)


def c_waits():
    r = {"groups": [grp("R9-P"), grp("R9-M", stage="done", commit="abcdef12", after=("R9-P",)),
                    dict(grp("R9-H", stage="absorbed", after=("R9-P",)), absorbed_into="R9-P"),
                    grp("R9-O", stage="carries-open")]}
    snap = dict(SNAP, merged_prs=[pr(3, "z", "R9-H: part"), pr(4, "z", "R9-O: part")])
    rows = rows_of(r, snap)
    assert rows["R9-M"]["blk"] == []
    assert not rows["R9-H"]["part"] and "part merged" not in rows["R9-H"]["label"]
    assert rows["R9-O"]["part"] and "part merged #4" in rows["R9-O"]["label"]
    assert "not yet done" in M._TEMPLATE
    return "done rows: no blockers, no part; open held row: part and label agree"


add("8d987a986c", c_waits)


def c_live():
    roster = {"groups": [grp("R9-L", stage="in-progress"), grp("R9-E")]}
    p = mkplan(roster, evidence=None)
    assert p["groups"]["R9-L"]["live"] and not p["groups"]["R9-E"]["live"]
    src = inspect.getsource(M.replan.build_plan)
    assert "topic_evidence" in src and "ev_live" in src
    p["groups"]["R9-E"]["live"] = True
    row = rows_of(roster, plan=p)["R9-E"]
    assert row["st"] == "live" and row["label"].startswith("running (open PR or work ref)"), row["label"]
    return "row is live iff groups[g].live (stage word or evidence)"


add("dc70fca7e9", c_live)


def c_tier():
    roster = base()
    p = mkplan(roster)
    rows = rows_of(roster, plan=p)
    g = p["groups"]["R9-A"]
    assert g["tier"] == M.replan.dispatch_tier(roster["groups"][0], "R9-A" in p["critical_path"], None)[0]
    assert g["tier"] in M.replan.TIER_LEGEND and rows["R9-A"]["tier"] == g["tier"]
    assert rows["R9-C"]["tier"] is None
    assert g["tier_reason"] in rows["R9-A"]["why"] and g["start_reason"] in rows["R9-A"]["why"]
    return f"tier {g['tier']} copied; done group none; why carries both reasons"


add("051599e332", c_tier)


def c_owner():
    r = {"groups": [grp("R9-P", owner_price_minutes=240, owner_price_cite="price"), grp("R9-Q")]}
    rows = M.build_rows(r, mkplan(r), SNAP)
    out = M.group_rows(rows)
    assert out.count("owner-stated price, not measured") == 1
    return "one tag, on the priced row"


add("9772530841", c_owner)


def c_pgdone():
    r = {"groups": [grp("R9-DEF", stage="deferred"), grp("R9-HB", after=("R9-DEF",))]}
    p = mkplan(r)
    g = p["groups"]["R9-HB"]
    row = rows_of(r, plan=p)["R9-HB"]
    assert row["start"] is None and row["wave"] is None
    assert not (g.get("done") and "held_behind" in g), (
        f"pg.done is also set for a group held behind a deferred one ({g['held_behind']}), not absorbed; "
        "absorbed groups are already nulled by `g in done`")
    return "only absorbed"


add("a96f497f5e", c_pgdone, truth="the only rows this clause changes are groups held behind a deferred one")
noclaim("7a9f8a34f8", "section banner")


def c_px():
    css = re.search(r"\.stamplab\{([^}]*)\}", M._TEMPLATE).group(1)
    assert "font-size:10px" in css and "font-weight:600" in css
    pz = re.search(r"\.pauselab,\.pausetxt\{([^}]*)\}", M._TEMPLATE).group(1)
    assert "font-size:10px" in pz and "font-weight:600" in pz
    assert M.STAMP_LABEL_PX_PER_CHAR == 6.4 and "/ 6.4)" in inspect.getsource(M.swimlanes)
    return "6.4 px for both 10px bold labels"


add("edb73ccdd0", c_px)


def c_layout():
    rnd = random.Random(1)
    for _ in range(500):
        marks = [(rnd.uniform(136, 1160), "v%d.%d.%d" % (rnd.randint(1, 20), rnd.randint(0, 99), rnd.randint(0, 9)))
                 for _ in range(rnd.randint(1, 15))]
        out = M.stamp_label_layout(marks, max_x=1178)
        spans = []
        for tx, row, v, anchor, lx in out:
            w = len(v) * 6.4
            a, b = (tx - w, tx) if anchor == "end" else (tx, tx + w)
            assert anchor in ("start", "end") and a >= 0 and b <= 1178, (a, b)
            assert all(r != row or b <= c or d <= a for r, c, d in spans), "overlap"
            spans.append((row, a, b))
    assert M.stamp_label_layout([(1170, "v1.0.0")], max_x=1178)[0][3] == "end"
    return "500 random layouts: no overlap, no clip, end anchor near max_x"


add("7959d3e233", c_layout)


def c_lrows():
    marks = [(200, "v1.0.1"), (201, "v1.0.2"), (400, "v1.0.3")]
    got = M.stamp_label_rows(list(reversed(marks)))
    assert got == [(200, 0, "v1.0.1"), (201, 1, "v1.0.2"), (400, 0, "v1.0.3")], got
    r = base()
    p = mkplan(r)
    p["stamps"] = [{"at": p["generated"]["start"], "version": f"v1.0.{i}", "kind": "patch", "carries": []}
                   for i in range(3)]
    svg, _ = M.swimlanes(p, M.build_rows(r, p, SNAP))
    ys = [float(y) for y in re.findall(r'y="([\d.]+)" class="stamplab"', svg)]
    assert [b - a for a, b in zip(ys, ys[1:])] == [12, 12], ys
    return "first free row, 12px apart"


add("a719ea7736", c_lrows)


def c_axis():
    p = {"generated": {"start": "2026-01-05T00:00:00Z"},
         "summary": {"closure": "2026-01-06T00:00:00Z", "post_closure_finish": "2026-01-07T00:00:00Z"}}
    assert M.time_axis(p) == (t("2026-01-05T00:00:00Z"), t("2026-01-07T00:00:00Z"))
    r = {"groups": base()["groups"] + [grp("R9-S", kind="owner-step")]}
    r["groups"][-1]["kind"] = "owner-step"
    r["groups"][-1]["resume"]["next_step"] = "after the stamp"
    q = mkplan(r)
    assert q["summary"]["post_closure_finish"]
    _, end = M.time_axis(q)
    assert all(t(s["at"]) <= end for s in q["stamps"]), "a stamp lies past the axis"
    assert "time_axis(plan)" in inspect.getsource(M.render) and "time_axis(plan)" in inspect.getsource(M.swimlanes)
    return "end = later of closure and post-closure finish; no stamp past it"


add("961010158a", c_axis)


def chart(r, plan, pauses=None):
    return M.swimlanes(plan, M.build_rows(r, plan, SNAP), pauses)


def c_swim():
    r = {"groups": [grp("R9-A"), grp("R9-B", after=("R9-A",))]}
    p = mkplan(r)
    p["critical_path"] = ["R9-A", "R9-B"]
    p["groups"]["R9-A"].update(start="2026-01-05T00:00:00Z", finish="2026-01-05T05:00:00Z", lane="Learners")
    def links(gap, lane):
        p["groups"]["R9-B"].update(start=(t("2026-01-05T05:00:00Z") + dt.timedelta(hours=gap)).strftime(M._ISO),
                                   finish="2026-01-05T20:00:00Z", lane=lane)
        svg, n = chart(r, p)
        assert n == svg.count('class="critline"')
        return n
    assert (links(1, "Core model"), links(3, "Core model"), links(1, "Product UX")) == (1, 0, 0)
    p["capacity"] = {"pauses": [{"from": "2026-01-05T06:00:00Z", "to": "2026-01-05T12:00:00Z", "reason": "spent"}]}
    svg, _ = chart(r, p)
    assert svg.count('class="pauseband"') == 1 and "paused: spent" in svg and 'class="pauselab"' in svg
    assert chart(r, p, [])[0].count("pauseband") == 0
    h = float(re.search(r'y="22" width="[\d.]+" height="([\d.]+)" class="pauseband"', svg).group(1))
    lanes = [float(y) + float(hh) for y, hh in re.findall(r'y="(\d+)" width="1180" height="(\d+)" class="lane"', svg)]
    assert 22 + h >= max(lanes), "pause band stops short of a lane"
    # no seat runs inside a pause, on a plan replan scheduled with capacity
    pz = (t("2026-01-05T02:00:00Z"), t("2026-01-05T08:00:00Z"), "spent")
    cap = {"doc": {"windows": []}, "pauses": [pz]}
    q = M.replan.apply_capacity(mkplan(r, capacity=M.replan.capacity_run(cap, START)), cap)
    assert any(len(g.get("segments") or []) > 1 for g in q["groups"].values())
    for g in q["groups"].values():
        if g.get("start"):
            for a, b in g.get("segments") or [[g["start"], g["finish"]]]:
                assert t(b) <= pz[0] or t(a) >= pz[1], (a, b)
    return "links: adjacent/near 1, far 0, two lanes 0; pauses shaded over all lanes"


add("0331975023", c_swim)


def c_phone():
    r = base()
    for days in (1, 60):
        p = mkplan(r)
        p["summary"]["closure"] = (START + dt.timedelta(days=days)).strftime(M._ISO)
        svg, _ = chart(r, p)
        mw = int(re.search(r"min-width:(\d+)px", svg).group(1))
        now, end = M.time_axis(p)
        assert mw >= 1180
        assert mw / 1180 * (1180 - 156) / ((end - now).total_seconds() / 3600) >= 6
    assert "svg.lanes{max-width:none" in M._TEMPLATE and ".scroll{overflow-x:auto}" in M._TEMPLATE
    assert 'height="24" rx="3"' in svg
    return "min-width >= own width and 6 px/h; scroll container"


add("9afd0559cc", c_phone)


def c_occ():
    r = {"groups": [grp("R9-A"), grp("R9-B")]}
    p = mkplan(r)
    for g in p["groups"].values():
        g.update(start="2026-01-05T00:00:00Z", finish="2026-01-05T05:00:00Z")
    p["summary"]["closure"] = "2026-01-05T10:00:00Z"
    p["summary"]["post_closure_finish"] = None
    p["stamps"] = []
    svg, _ = chart(r, p)
    ys = [pt.split(",")[1] for pt in re.search(r'points="([^"]+)" class="occ"', svg).group(1).split()]
    cap = p["generated"]["caps"]["slots"]
    want = ["%.1f" % (86 - (2 if h < 5 else 0) / cap * 46) for h in range(11)]
    assert ys == want, ys
    assert 'class="slotcap"' in svg and f"cap {cap}" in svg
    return "2 in flight for hours 0-4, 0 after, against the cap line"


add("f4031937cc", c_occ)


def c_label():
    r = {"groups": [grp("R9-LONGGROUPNAMEXXXXXXX")]}
    p = mkplan(r)
    g = p["groups"]["R9-LONGGROUPNAMEXXXXXXX"]
    p["summary"]["closure"] = "2026-01-09T04:00:00Z"
    p["stamps"] = []
    for hours in (1, 6, 12, 40):
        g.update(start="2026-01-05T00:00:00Z", finish=(START + dt.timedelta(hours=hours)).strftime(M._ISO))
        svg, _ = chart(r, p)
        x, w = map(float, re.search(r'<rect x="([\d.]+)" y="\d+" width="([\d.]+)" height="24" rx', svg).groups())
        lab = re.search(r'<text x="([\d.]+)" y="\d+" class="barlab">([^<]*)<', svg)
        if lab:
            assert float(lab.group(1)) + len(lab.group(2)) * 6.6 <= x + w, hours
    g.update(start="2026-01-05T00:00:00Z", finish="2026-01-06T16:00:00Z",
             segments=[["2026-01-05T00:00:00Z", "2026-01-05T01:00:00Z"],
                       ["2026-01-06T15:00:00Z", "2026-01-06T16:00:00Z"]])
    svg, _ = chart(r, p)
    boxes = [tuple(map(float, b)) for b in re.findall(r'<rect x="([\d.]+)" y="\d+" width="([\d.]+)" height="24" rx', svg)]
    lab = re.search(r'<text x="([\d.]+)" y="\d+" class="barlab">([^<]*)<', svg)
    if lab:
        end = float(lab.group(1)) + len(lab.group(2)) * 6.6
        assert any(x <= float(lab.group(1)) and end <= x + w for x, w in boxes), (
            f"on a segmented bar the label runs to x={end:.0f}, past the first box (ends {sum(boxes[0]):.0f}), into the pause gap")
    return "label inside its box or absent"


add("c3f9788329", c_label, truth="the label is fitted to the whole start-finish span, so on a segmented bar it lies over the gap outside any box")


def c_hover():
    r = {"groups": [grp("R9-A")]}
    p = mkplan(r)
    p["summary"]["closure"] = "2026-01-25T00:00:00Z"
    p["stamps"] = []
    p["groups"]["R9-A"].update(start="2026-01-05T00:00:00Z", finish="2026-01-05T01:00:00Z")
    svg, _ = chart(r, p)
    hit = float(re.search(r'width="([\d.]+)" height="24" fill="transparent"', svg).group(1))
    bar = float(re.search(r'width="([\d.]+)" height="24" rx="3" class="bar', svg).group(1))
    assert hit > bar and bar < 16, (hit, bar)
    return f"bar {bar}px, hover target {hit}px"


add("56f132cf96", c_hover)


def c_seg():
    r = {"groups": [grp("R9-A")]}
    p = mkplan(r)
    g = p["groups"]["R9-A"]
    g.update(start="2026-01-05T00:00:00Z", finish="2026-01-05T09:00:00Z",
             segments=[["2026-01-05T00:00:00Z", "2026-01-05T03:00:00Z"],
                       ["2026-01-05T06:00:00Z", "2026-01-05T09:00:00Z"]])
    p["summary"]["closure"] = "2026-01-05T10:00:00Z"
    b = [tuple(map(float, x)) for x in re.findall(
        r'<rect x="([\d.]+)" y="\d+" width="([\d.]+)" height="24" rx="3" class="bar', chart(r, p)[0])]
    assert len(b) == 2 and sum(b[0]) < b[1][0], b
    del g["segments"]
    assert chart(r, p)[0].count('class="bar ') == 1
    return "2 segments 2 rects with a gap; none 1 rect"


add("c6dfdb120d", c_seg)


def c_touch():
    r = {"groups": [grp("R9-A"), grp("R9-B")]}
    p = mkplan(r)
    p["critical_path"] = ["R9-A", "R9-B"]
    p["groups"]["R9-A"].update(start="2026-01-05T00:00:00Z", finish="2026-01-05T05:00:00Z", lane="Docs")
    p["groups"]["R9-B"].update(start="2026-01-05T05:00:00Z", finish="2026-01-05T09:00:00Z", lane="Docs")
    svg, n = chart(r, p)
    xs = re.findall(r'<rect x="([\d.]+)" y="(\d+)" width="([\d.]+)" height="24" rx', svg)
    assert n == 0 and xs[0][1] == xs[1][1] and abs(float(xs[0][0]) + float(xs[0][2]) - float(xs[1][0])) < 2
    return "touching bars on one track: no link path"


add("b1063bb198", c_touch)
noclaim("35e404240f", "section banner")


def c_proj():
    ir = {"groups": [grp("R9-E", issues=(1, 2, 5)), grp("R9-L", issues=(1,)), grp("R9-N", issues=(3, 5)),
                     grp("R9-G", stage="done", issues=(6,)), dict(grp("R9-F"), fixes=[8])]}
    ip = {"groups": {"R9-E": {"finish": "2026-01-05T10:00:00Z"}, "R9-L": {"finish": "2026-01-06T10:00:00Z"},
                     "R9-N": {"finish": None}, "R9-G": {"finish": "2026-01-05T01:00:00Z"},
                     "R9-F": {"finish": "2026-01-05T12:00:00Z"}}}
    openn = {1, 3, 5, 6, 8, 99, *M.TRACKING_ISSUES}
    before = set(openn)
    o = M.project_issues(ir, ip, openn)
    assert o["close_at"] == {1: t("2026-01-06T10:00:00Z"), 8: t("2026-01-05T12:00:00Z")}, o["close_at"]
    assert o["unplanned"] == {3, 5} and o["other"] == {6, 99, *M.TRACKING_ISSUES}
    assert o["orphans"] == {6: ["R9-G"], 99: []} and openn == before
    return "latest finish, closed dropped, unplanned flat, other/orphans as stated"


add("040ab329d1", c_proj)


def c_one_unplanned():
    ir = {"groups": [grp("R9-E", issues=(5,)), grp("R9-N", issues=(5,))]}
    for order in (ir["groups"], ir["groups"][::-1]):
        o = M.project_issues({"groups": order}, {"groups": {"R9-E": {"finish": "2026-01-05T10:00:00Z"},
                                                          "R9-N": {"finish": None}}}, {5})
        assert not o["close_at"] and o["unplanned"] == {5}
    return "either order: flat"


add("084efb33c9", c_one_unplanned)


def c_sentence():
    f = M._other_issues_sentence
    assert f({"other": {5}, "orphans": {5: []}}) == "1 other open issue is on no open group: the 1 listed below as unplanned."
    got = f({"other": {201}, "orphans": {}})
    assert got.startswith("1 other open issue is") and "unplanned" not in got
    assert f({"other": {201, 7, 8}, "orphans": {7: [], 8: []}}).startswith("3 other open issues are")
    return got


add("f38bf06bda", c_sentence)


def c_first():
    h = page()
    heads = re.findall(r"<h2>([^<]*)</h2>", h)
    s = M.issues_section(base(), mkplan(base()), dict(SNAP, offline=True))
    assert "Omitted" in s and "<svg" not in s
    r = base()
    p = mkplan(r)
    svg = M.issues_section(r, p, SNAP)
    assert "<polyline" in svg
    assert heads[0] == "Projected open issues", f"first section is {heads[0]!r}; headings: {heads[:3]}"
    return "first section"


add("270364f06b", c_first, truth="Swimlanes is the first section; the issues chart follows the status strip and phases")
noclaim("4d59547364", "section banner")


def c_pill():
    h = M.pill("blocked", "waiting on A, B, C, D, E")
    assert ">waiting on A, B, C +2 more<" in h and 'title="waiting on A, B, C, D, E"' in h
    assert "more" not in M.pill("blocked", "waiting on A, B, C") and "title" not in M.pill("blocked", "waiting on A")
    return "3 shown + '+2 more', full list in title"


add("7175de7f81", c_pill)


def c_flow():
    r = base()
    p = mkplan(r)
    p["critical_path"] = ["R9-A", "R9-B"]
    rows = M.build_rows(r, p, SNAP)

    class C(dict):
        def most_common(self):
            return list(self.items())
    good = {"until": "u", "takt": 1.0, "wip_cap": 6, "closed": (6, ""), "yield": ((3, 4), ""),
            "classes": (C(ci=2), ""), "lead": (({"S": [1.0]}, 0), ""), "wip": ([1, 2], ""),
            "merge_wait": (([{"pr": 7, "kind": "group", "hours": 3.0, "at_head": True}], 0), ""),
            "batches": ([{"tag": "T1", "queue": 2, "skips": [(5, "red")], "done": True}], "")}
    h = M.flow_section(p, rows, good)
    for s in ("takt 1/h", "0.75 (3/4", "ci 2", "S 1.0 h", "2 vs cap 6", "#7", "T1", "1/2"):
        assert s in h, s
    assert h.count('<td class="g">') == 2 and 'class="pill' in h
    assert all(a.replace("'", "&#x27;") in h or M.html.escape(a) in h for a in M.bottleneck_check.judge(good))
    for k in ("closed", "yield", "classes", "lead", "wip", "merge_wait", "batches"):
        u = M.flow_section(p, rows, dict(good, **{k: (None, "WHY-" + k)}))
        assert "WHY-" + k in u and "UNAVAILABLE" in u.upper(), (
            f"with {k} unreadable the page's text has no UNAVAILABLE: its table shows a dash and the reason "
            "appears only as a BOTTLENECK-UNREADABLE alert")
    assert "mt.bottleneck_metrics(" in inspect.getsource(M.flow_metrics)
    return "all metrics drawn; each None shows its reason"


add("886805dda7", c_flow, truth="an unreadable train log draws the skips table as a dash, not UNAVAILABLE; "
    "the reason shows in a BOTTLENECK-UNREADABLE line")


def c_grows():
    r = base()
    rows = M.build_rows(r, mkplan(r), SNAP)
    out = M.group_rows(rows)
    assert out.count("<tr ") == len(rows) == 3
    src = Path(M.__file__).read_text().split("def _self_test")[0]
    assert src.count('<tr class="{r["st"]}"') == 1
    return "3 rows for 3 groups; one definition"


add("3bb080f8ae", c_grows)


def c_next():
    r = {"groups": base()["groups"] + [grp("R10-N", issues=(7,))]}
    p = M.replan.build_round_plan(r, durations(), dict(M.replan.DEFAULT_CAPS), START, "v1.0.0", "main",
                                  "a" * 40, round_n=9)
    nr = p["next_round"]
    assert nr["starts_at"] == p["summary"]["closure"] == nr["plan"]["generated"]["start"]
    assert nr["plan"]["generated"]["model"] == p["generated"]["model"]
    assert nr["plan"]["generated"]["caps"] == p["generated"]["caps"]
    before = json.dumps([r, p], sort_keys=True)

    def no(*a, **k):
        raise AssertionError("impure")
    with patched(M.subprocess, run=no):
        h = M.next_round_pane(r, p, SNAP)
    assert "N</td>" in h and 'class="lanes"' in h and ">A</td>" not in h
    assert json.dumps([r, p], sort_keys=True) == before
    assert 'hidden>\n<section id="next-round">' in M.render(r, SRC, p, SNAP)
    return "next round's group only, from this closure, same model and caps"


add("b951a4a1a6", c_next)
noclaim("069571f4b7", "section banner")


def capplan():
    r = base()
    p = mkplan(r)
    p["summary"]["closure"] = "2026-01-10T00:00:00Z"
    p["capacity"] = {"measured_at": "2026-01-05T00:00:00Z", "straddle_resume_minutes": 45,
                     "pauses": [{"from": "2026-01-06T00:00:00Z", "to": "2026-01-07T00:00:00Z",
                                 "reason": "SPENT", "hours": 24.0}],
                     "paused_hours": 24.0, "cut": {"R9-A": 2}, "deferred": ["R9-B"],
                     "runs": [{"from": "2026-01-05T00:00:00Z", "to": "2026-01-06T00:00:00Z", "account": "A"}],
                     "accounts": [{"id": "A", "weekly_used_pct": 50, "resets_at": "2026-01-08T00:00:00Z"},
                                  {"id": "B", "resets_at": "2026-02-01T00:00:00Z"}],
                     "burn_pct_per_hour": {"A": 2.5}, "exhaustion": {"A": "2026-01-06T00:00:00Z"},
                     "closure_without_pauses": "2026-01-09T00:00:00Z",
                     "allocation": [{"account": "A", "from": "2026-01-05T00:00:00Z", "to": "2026-01-06T00:00:00Z",
                                     "open_ended": False, "budget_basis": "b", "budget_pct": 10.0,
                                     "overhead_pct": 1.0, "p50_pct": 2.0, "p90_pct": 3.0, "left_pct": 7.0,
                                     "groups": ["R9-A"], "unpriced": []}],
                     "costs": {"scale": 1.5, "classes": {"defect": {"prior": 4.25, "samples": 3}}}}
    return r, p


def c_strip():
    r, p = capplan()
    h = M.capacity_strip(p)
    for s in ("account A runs", "paused: SPENT", "A resets", "resets Sun 01 Feb", "A burns 2.5 %",
              "A reaches 100 % at Tue 06 Jan"):
        assert s in h, s
    assert M.capacity_strip(mkplan(r)) == ""
    assert '"--capacity"' in Path(M.replan.__file__).read_text()
    return "runs, pauses, resets, burn, exhaustion; empty without capacity"


add("cff00aa420", c_strip)


def c_section():
    r, p = capplan()
    h = M.capacity_section(p)
    for s in ("Cut by a pause (1)", "A ×2", "45 min to resume", "Waiting for the next window (1)",
              "Per run window", "10 %", "Cost per class", "4.25"):
        assert s in h, s
    assert M.capacity_section(mkplan(r)) == ""
    pg = page(r, p)
    assert pg.index("<h2>Swimlanes") < pg.index('id="capacity"')
    return "cut, deferred, allocation and costs from plan.json, below the lanes"


add("aa8d29ef98", c_section)


def c_hero():
    r, p = capplan()
    p["binding"] = {"critical_path_hours": 12.5, "critical_path_slack_hours": 3.5}
    h = M.hero(p)
    for s in ("Sat 10 Jan", "Fri 09 Jan", "close without pauses", "12.5 h", "slack 3.5 h"):
        assert s in h, s
    del p["capacity"]
    h = M.hero(p)
    assert "without pauses" not in h and "with token pauses" not in h and "12.5 h" in h
    return "closure with/without pauses, critical path length and slack"


add("6319871aad", c_hero)
