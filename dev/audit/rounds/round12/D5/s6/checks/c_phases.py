"""Executed checks for the comment and docstring units of tools/audit/seat/plan_phases.py."""
import contextlib
import copy
import datetime as dt
import html
import inspect
import io
import json
import re
import tempfile
from pathlib import Path

import plan_page as PP
import plan_phases as M
import plan_public
import replan

F = "tools/audit/seat/plan_phases.py"
ROOT = Path.cwd()
CHECKS = {}
T = dt.datetime
Z = "2026-01-02T00:00:00Z"


def reg(h, truth="", flags=(), why=""):
    def deco(fn):
        CHECKS[F + "#" + h] = {"check": fn, "flags": set(flags), "why": why, "truth": truth}
        return fn
    return deco


def noclaim(h, reason):
    CHECKS[F + "#" + h] = {"noclaim": reason, "flags": set(), "why": ""}


def doc(*phases, **kw):
    return dict({"round": 1, "as_of": "2026-01-05T12:00:00Z", "phases": list(phases)}, **kw)


def ph(pid, st="done", **kw):
    return dict({"phase": pid, "status": st}, **kw)


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = M.main(argv)
    return rc, out.getvalue(), err.getvalue()


def rows_html(s):
    return {m.group(1): m.group(0) for m in re.finditer(r'<tr data-phase="([a-z-]+)".*?</tr>', s, re.S)}


@reg("78de88b88a", truth="plan_page draws the phases section below the group lanes, not above; waiting_on is accepted on a phase that is not waiting; an unlisted finders, verify-judge or "
     "plan row prints 'duration unmeasured' or the plan model's hours, not a dash; an accepted year-9999 date makes "
     "section raise OverflowError; strptime accepts dates that are not zero-padded ISO-8601")
def c_module():
    readme = (ROOT / "dev/audit/README.md").read_text()
    assert "## Running a round: the playbook" in readme and "## Round start" in readme, "README headings missing"
    assert (ROOT / "tools/audit/seat/plan_page.py").is_file()
    tpl = PP._TEMPLATE
    assert "plan_phases.section(" in inspect.getsource(PP.render), "render does not use section"
    good = M.fixture()
    assert M.violations(good) == []
    with tempfile.TemporaryDirectory() as td:
        f, h = Path(td) / "phases.json", Path(td) / "page.html"
        f.write_text(json.dumps(good))
        assert run_main(["--check", str(f)])[0] == 0
        assert run_main(["--phases", str(f), "--html", str(h)])[0] == 0 and 'id="phases"' in h.read_text()
        f.write_text(json.dumps(doc(ph("nope"))))
        assert run_main(["--check", str(f)])[0] == 1, "--check does not exit 1"
    refused = {
        "status": doc(ph("plan", "x")), "unknown": doc(ph("x")), "repeat": doc(ph("plan"), ph("plan")),
        "order": doc(ph("plan"), ph("finders")), "waiting": doc(ph("plan", "waiting")),
        "iso": doc(ph("plan", started="2026-01-02T00:00:00+01:00")),
        "ns-start": doc(ph("plan", "not-started", started=Z)),
        "ns-fin": doc(ph("plan", "not-started", finished=Z)),
        "fin": doc(ph("plan", "running", finished=Z)),
        "basis": doc(ph("plan", forecast={"start_from": Z, "start_to": Z})),
        "note": doc(note=5), "wo": doc(ph("plan", waiting_on=5)), "entry": doc(ph("plan", entry=5)),
        "exit": doc(ph("plan", exit=[])), "iname": doc(ph("plan", items=[{"name": 5, "status": "done"}])),
        "iwo": doc(ph("plan", items=[{"name": "a", "status": "done", "waiting_on": 5}])),
        "idet": doc(ph("plan", items=[{"name": "a", "status": "done", "detail": 5}])),
        "fbasis": doc(ph("plan", forecast={"start_from": Z, "start_to": Z, "basis": 5})),
        "items": doc(ph("plan", items="x")),
    }
    missed = [k for k, d in refused.items() if not M.violations(d)]
    assert not missed, f"not refused: {missed}"
    bad = M.section(doc(ph("x")), M.violations(doc(ph("x"))), "f")
    assert "PHASES UNAVAILABLE" in bad and "unknown phase" in bad and bad.count("<section") == 1
    wrong = []
    if tpl.index("{{phases}}") > tpl.index("{{svg}}"):
        wrong.append("plan page template places {{phases}} after the swimlanes {{svg}}")
    if M.violations(doc(ph("plan", "done", waiting_on="q"))) == []:
        wrong.append("waiting_on accepted on a done phase (schema says iff waiting)")
    rows = rows_html(M.section(doc(), [], "f", phase_hours={"finders": 7.5}))
    assert list(rows) == [p for p, _ in M.PHASES]
    cells = {p: rows[p] for p in ("finders", "verify-judge")}
    if not all("<td>—</td>" in v for v in cells.values()):
        wrong.append("unlisted finders prints '7.5 h (plan model)', verify-judge 'duration unmeasured'")
    if M.violations(doc(ph("plan", started="2026-1-2T0:0:0Z"))) == []:
        wrong.append("non-ISO '2026-1-2T0:0:0Z' accepted")
    far = doc(as_of="9999-12-31T23:59:59Z")
    if M.violations(far) == []:
        try:
            M.section(far, [], "f")
        except OverflowError:
            wrong.append("accepted as_of 9999-12-31 makes section raise OverflowError")
    assert not wrong, "; ".join(wrong)
    return "all stated refusals and drawing hold"


@reg("04ae2e4d0b")
def c_phases():
    readme = (ROOT / "dev/audit/README.md").read_text()
    ids = [p for p, _ in M.PHASES]
    assert ids.index("round-start") == 0 and ids.index("fix-waves") > ids.index("plan")
    assert ids.index("instrument-triage") == ids.index("closure") - 1
    nums = re.findall(r"^\| (\d+b?) ([^|]*)\|([^|]*)\|", readme, re.M)
    d = {n: (name, entry) for n, name, entry in nums}
    assert all(str(n) in d for n in range(5, 11)), "phases 5-10 missing"
    assert "about 24 h before closeout" in d["12b"][1], d["12b"]
    assert "closure" in d["13"][0]
    start = readme.split("## Round start", 1)[1].split("\n## ", 1)[0]
    assert "Pickup" in start and "Evaluation before the baseline" in start
    return f"order {ids}; README 12b entry about 24 h before closeout"


@reg("fa6da15967")
def c_pills():
    missing = [v for v in M._PILL.values() if not re.search(r"\.pill\.%s\b" % v, PP._TEMPLATE)]
    assert not missing, f"not plan page pill classes: {missing}"
    assert set(M._PILL) == set(M.STATUSES)
    return f"{M._PILL} all defined as .pill classes in the plan page"


@reg("6b1deed666")
def c_text():
    for v in (5, []):
        try:
            html.escape(v)
        except AttributeError:
            pass
        else:
            raise AssertionError(f"escape({v!r}) does not crash")
    src = inspect.getsource(M.section) + inspect.getsource(M.timeline) + inspect.getsource(M._label) \
        + inspect.getsource(M._model_duration)
    read = set(re.findall(r'\b(?:r|it|fc|x|doc)(?:\["|\.get\(")(\w+)', src))
    text = set(M._TEXT_DOC) | set(M._TEXT_PHASE) | set(M._TEXT_ITEM) | {"name", "basis"}
    other = {"status", "phase", "title", "started", "finished", "forecast", "start_from", "start_to",
             "items", "round", "as_of"}
    assert read - other <= text, f"printed but unchecked: {read - other - text}"
    for d in (doc(note=5), doc(ph("plan", entry=[])), doc(ph("plan", items=[{"name": "a", "status": "done", "detail": 5}]))):
        assert M.violations(d), d
    return f"printed text fields {sorted(read - other)} are all refused when not strings"


@reg("78eed795be")
def c_violations():
    assert M.violations(M.fixture()) == []
    got = M.violations({"note": 1, "round": "x", "as_of": "y", "phases": [ph("x"), ph("plan", "bad", entry=2)]})
    order = ["note", "round", "as_of", "phases[0]", "status", "entry"]
    assert len(got) == 6 and all(k in g for k, g in zip(order, got)), got
    return f"{len(got)} refusals in reading order; sound fixture gives []"


@reg("920cb1eafc")
def c_load():
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "p.json"
        for raw in (b"{", b"\xff\xfe\x00", b""):
            f.write_bytes(raw)
            d, bad = M.load(f)
            assert d is None and len(bad) == 1, (raw, d, bad)
        d, bad = M.load(Path(td) / "absent")
        assert d is None and len(bad) == 1
        f.write_text("{}")
        assert M.load(f) == ({}, M.violations({}))
    return "unparsed or unreadable: (None, one violation); parsed: (doc, violations)"


@reg("97dd35cf27")
def c_discover():
    with tempfile.TemporaryDirectory() as td:
        assert M.discover(td) is None
        base = Path(td) / "dev/programme"
        for n in ("round9", "round10", "round11b", "roundx"):
            (base / n).mkdir(parents=True)
            (base / n / "phases.json").write_text("{}")
        (base / "round12").mkdir()
        assert M.discover(td) == base / "round10/phases.json", M.discover(td)
        assert M.discover(td, 9) == base / "round9/phases.json"
        assert M.discover(td, 12) is None and M.discover(td, 8) is None
    return "highest numeric round, or exactly the asked round, else None"


@reg("f9bd742fa1")
def c_axis_lw():
    assert "plan_phases.AXIS_LW" in inspect.getsource(PP.swimlanes)
    for axis in (None, (T(2026, 1, 1), T(2026, 1, 8))):
        svg = M.timeline(M.fixture(), M.rows_of(M.fixture()), axis)
        xs = [float(x) for x in re.findall(r'<line x1="([\d.]+)"', svg)]
        assert min(xs) >= M.AXIS_LW, (axis, min(xs))
    return f"AXIS_LW={M.AXIS_LW} is the left column of swimlanes and timeline"


@reg("3330907d6a")
def c_ticks():
    n = 0
    lw = M.AXIS_LW
    for hours in (1, 5, 12, 23, 47, 100, 169, 400, 900, 3000, 20000):
        for w in (400, 700, 1180, 2400):
            for centered in (False, True):
                for off in (0, 5):
                    t0 = T(2026, 1, 5) + dt.timedelta(hours=off)
                    got = M.time_axis_ticks(t0, hours * 3600, lw, w, centered=centered, base=T(2026, 1, 5))
                    boxes = []
                    for t, x, tx, a in got:
                        x0 = {"start": tx, "end": tx - 45.5, "middle": tx - 22.75}[a]
                        boxes.append((x0, x0 + 45.5))
                        assert x0 >= lw - 1e-9 and x0 + 45.5 <= w, (hours, w, centered, a, x0)
                        assert len(t.strftime("%a %Hh")) == 7
                    assert all(b[0] >= a[1] for a, b in zip(boxes, boxes[1:])), (hours, w, centered, boxes)
                    n += len(got)
    pw = 1180 - lw - 20
    got = M.time_axis_ticks(T(2026, 1, 5), 200 * 3600, lw, 1180)
    step = (got[1][0] - got[0][0]).total_seconds() / 3600
    want = next(s for s in M._TICK_STEPS if s / 200 * pw >= 45.5 + 18)
    assert step == want, (step, want)
    return f"{n} ticks over sweep: no overlap, none clipped or in the label column; step {step:g} h at 200 h"


noclaim("eb42fc99c1", "section banner")


@reg("b4e1fb5826")
def c_rows():
    d = doc(ph("plan", "running", entry="E"))
    rows = M.rows_of(d)
    assert [r["phase"] for r in rows] == [p for p, _ in M.PHASES]
    for r in rows:
        if r["phase"] == "plan":
            assert r["entry"] == "E" and r["status"] == "running"
        else:
            assert set(r) == {"phase", "status", "title"} and r["status"] == "not-started", r
    return f"{len(rows)} rows in order; unlisted ones carry only phase, status, title"


def _tl(d, axis=None):
    return M.timeline(d, M.rows_of(d), axis)


@reg("bdf1e4a9c2", truth="the plan page draws the group lanes above the phases, not under them; only a cut at the left of a started bar, or a bar or forecast wholly off the axis at one side, "
     "is said; a bar or forecast running past the right end, and a forecast wholly before the start, are clamped with no note")
def c_timeline():
    own = _tl(doc(ph("finders", "running", started=Z), ph("plan", "not-started",
                  forecast={"start_from": "2026-01-08T00:00:00Z", "start_to": "2026-01-09T00:00:00Z", "basis": "b"})))
    assert 'class="bar forecast"' in own and "bar live open" in own and "no date" in own
    nowx = float(re.search(r'<line x1="([\d.]+)"[^>]*class="nowline"', own).group(1))
    x, w = map(float, re.search(r'<rect x="([\d.]+)" y="\d+" width="([\d.]+)"[^>]*class="bar live', own).groups())
    assert abs(x + w - nowx) < 0.2 and abs(x - M.AXIS_LW) < 0.5, (x, w, nowx)
    assert "stroke-dasharray" in re.search(r"\.bar\.forecast\{[^}]*\}", M._CSS).group(0)
    axis = (T(2026, 1, 3), T(2026, 1, 6))
    left = _tl(doc(ph("finders", "running", started=Z)), axis)
    assert "since Fri 02 Jan" in left
    right = _tl(doc(ph("finders", started="2026-01-04T00:00:00Z", finished="2026-01-20T00:00:00Z"),
                    as_of="2026-01-21T00:00:00Z"), axis)
    visible = " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", right))
    before = _tl(doc(ph("plan", "not-started", forecast={"start_from": "2026-01-01T00:00:00Z",
                     "start_to": "2026-01-02T00:00:00Z", "basis": "b"})), axis)
    bvis = " ".join(re.findall(r"<text[^>]*>([^<]*)</text>", before))
    wrong = []
    if PP._TEMPLATE.index("{{phases}}") > PP._TEMPLATE.index("{{svg}}"):
        wrong.append("group lanes are above the phases, not under them")
    if "axis" not in visible and "20 Jan" not in visible:
        wrong.append("bar cut at the right end, no visible text says so")
    if "axis" not in bvis:
        wrong.append("forecast wholly before the axis is clamped, not said")
    assert not wrong, "; ".join(wrong)
    return "cuts at both ends are said"


@reg("cfe4e920c8")
def c_model_timed():
    assert "phase_hours" in replan.MODEL_FIELDS
    src = inspect.getsource(replan.build_plan)
    assert "for k in MODEL_FIELDS if k in durations" in src and '"model"' in src
    assert 'model.get("phase_hours")' in inspect.getsource(PP.render)
    for p in M.MODEL_TIMED:
        r = {"phase": p, "status": "not-started"}
        for hrs in (None, {}, {p: 0}, {"other": 3}):
            assert M._model_duration(r, hrs) == "duration unmeasured"
        assert M._model_duration(r, {p: 3}) == "3 h (plan model)"
    return f"{M.MODEL_TIMED} priced from phase_hours, else 'duration unmeasured'"


@reg("629bdc1779")
def c_model_duration():
    hrs = {p: 4 for p, _ in M.PHASES}
    for p, _ in M.PHASES:
        for st in M.STATUSES:
            got = M._model_duration({"phase": p, "status": st}, hrs)
            want = "4 h (plan model)" if p in M.MODEL_TIMED and st != "done" else "—"
            assert got == want, (p, st, got)
    for bad in (True, "4", -1, 0, None):
        assert M._model_duration({"phase": "plan", "status": "running"}, {"plan": bad}) == "duration unmeasured"
    return "priced not-done: hours or unmeasured; all others a dash"


@reg("3ee8e0474e", truth="items are drawn under every phase that is not done (waiting and not-started too), and with an "
     "axis only the intro note mentions the group lanes; the fix-waves row is unchanged")
def c_section():
    bad = M.section(None, ["first X", "second"], "f")
    assert "PHASES UNAVAILABLE" in bad and "first X" in bad and "second" not in bad and "<table" not in bad
    d = M.fixture()
    axis = (T(2026, 1, 1), T(2026, 1, 8))
    s, a = M.section(d, [], "f"), M.section(d, [], "f", axis=axis)
    assert "<svg" in s and list(rows_html(s)) == [p for p, _ in M.PHASES]
    assert M.timeline(d, M.rows_of(d), axis) in a
    wrong = []
    for st in ("waiting", "not-started"):
        out = M.section(doc(ph("plan", st, waiting_on="q", items=[{"name": "ITEMX", "status": "done"}])), [], "f")
        if "ITEMX" in out:
            wrong.append(f"items drawn under a {st} phase")
    if rows_html(s)["fix-waves"] == rows_html(a)["fix-waves"]:
        wrong.append("fix-waves row identical with and without axis; only the intro note points at the lanes")
    assert not wrong, "; ".join(wrong)
    return "as documented"


@reg("b7873c882b")
def c_shown():
    with tempfile.TemporaryDirectory() as td:
        assert M.shown(Path(td) / "a/b.json", td) == "a/b.json"
        assert M.shown("/elsewhere/x/b.json", td) == "b.json"
        assert M.shown(Path(td) / "a/../../z.json", td) == "z.json"
    assert callable(plan_public.refusal)
    return "relative inside the checkout, bare name outside"


noclaim("b62b7a6314", "section banner")


@reg("de91266a61")
def c_fixture():
    d = M.fixture()
    assert {p["status"] for p in d["phases"]} == set(M.STATUSES)
    assert {i["status"] for p in d["phases"] for i in p.get("items", [])} == set(M.STATUSES)
    fc = [p["forecast"] for p in d["phases"] if "forecast" in p]
    assert len(fc) == 1 and fc[0]["basis"]
    missing = [p for p, _ in M.PHASES if p not in {x["phase"] for x in d["phases"]}]
    assert missing == ["fix-waves", "instrument-triage", "closure"], missing
    return f"all statuses on phases and items; unlisted {missing}"


@reg("57f58cfaa0", truth="several refusals have no arm: file not an object, round not an integer, as_of, phases not a "
     "list, text not a string, items not a list, item with no name, bad forecast dates")
def c_fixture_checks():
    got = []
    M.fixture_checks(lambda name, ok, g=None: got.append((name, ok)))
    assert all(ok for _, ok in got), [n for n, ok in got if not ok]
    assert "plan_phases.fixture_checks(check)" in (ROOT / "tools/audit/seat/plan_page.py").read_text()
    src = inspect.getsource(M.fixture_checks)
    refusals = ["not a JSON object", "not an integer", "as_of", "phases: not a list", "not text",
                "items not a list", "no name", "start_from/start_to"]
    arms = re.findall(r'refuses\(.*?"([^"]+)"\)', src, re.S)
    missing = [r for r in refusals if not any(r in a for a in arms)]
    assert not missing, f"refusals with no arm: {missing}"
    return f"{len(got)} arms, every refusal has one"


noclaim("d23e6647e6", "noqa pragma")


@reg("efe602284c", truth="on the plan axis a bar running past the right end is cut with no visible note")
def c_cut():
    axis = (T(2026, 1, 3), T(2026, 1, 6))
    left = _tl(doc(ph("finders", "running", started=Z)), axis)
    assert "since Fri 02 Jan" in left
    d = doc(ph("finders", started="2026-01-04T00:00:00Z", finished="2026-01-20T00:00:00Z"), as_of="2026-01-21T00:00:00Z")
    svg = _tl(d, axis)
    w = max(float(x) + float(y) for x, y in re.findall(r'<rect x="([\d.]+)" y="\d+" width="([\d.]+)"', svg))
    assert abs(w - 1160) < 0.2, w
    vis = [t for t in re.findall(r"<text[^>]*>([^<]*)</text>", svg) if "axis" in t or "until" in t or "▸" in t]
    assert vis, "bar cut at x=1160 (the right end) and no visible text says so"
    return "both ends say so"


@reg("62983c981c")
def c_nodes():
    got = list(M._nodes({"a": [1, {"b": 2}], "c": None}))
    assert got == [(), ("a",), ("a", 0), ("a", 1), ("a", 1, "b"), ("c",)], got
    return f"{len(got)} paths, root included"


@reg("e5ce65a275")
def c_census():
    got = {}
    M._census(lambda name, ok, g=None: got.__setitem__(name, ok))
    assert len(got) == 3 and all(got.values()), got
    src = inspect.getsource(M._census)
    assert "section(d, [], \"f.json\", axis)" in src and "section(d, [], \"f.json\")" in src
    assert "paths = list(_nodes(full))" in src
    full = M.fixture()
    keys = {p[-1] for p in M._nodes(full) if p}
    assert {"entry", "exit", "detail", "name", "basis"} <= keys
    return "no accepted junk file crashes the section, violations never raised"


@reg("3eafb74141")
def c_crash():
    real, got = M.section, {}

    def boom(*a, **k):
        raise KeyError("x")
    M.section = boom
    try:
        with contextlib.suppress(KeyError):
            M._census(lambda name, ok, g=None: got.__setitem__(name, ok))
    finally:
        M.section = real
    assert got.get("phases census: no accepted file crashes the section, no check crashes") is False, got
    return "a raised KeyError is recorded as a finding and fails the arm"


@reg("ddb6ad5e73")
def c_page():
    p = M.page(M.fixture(), [], "f")
    style = re.search(r"<style>.*?</style>", PP._TEMPLATE, re.S).group(0)
    assert style in p and p.startswith("<!doctype html>") and M.section(M.fixture(), [], "f") in p
    assert p.count("<section") == 1
    return "one phases section inside the plan page's stylesheet"


@reg("9fd7795fe0")
def c_import():
    assert PP.plan_phases is M and "<style>" in PP._TEMPLATE
    assert "import plan_page" in inspect.getsource(M.page)
    return "plan_page owns _TEMPLATE's style and imports plan_phases"
