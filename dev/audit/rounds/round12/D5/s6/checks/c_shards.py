"""Executed checks for the comment and docstring units of tools/ci/shards.py."""
import ast
import contextlib
import inspect
import io
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import shards as M

F = "tools/ci/shards.py"
ROOT = Path.cwd()
sys.path.append(str(ROOT / "tests"))
import closure  # noqa: E402

CHECKS = {}


def reg(h, truth="", flags=(), why=""):
    def deco(fn):
        CHECKS[F + "#" + h] = {"check": fn, "flags": set(flags), "why": why, "truth": truth}
        return fn
    return deco


def noclaim(h, reason):
    CHECKS[F + "#" + h] = {"noclaim": reason, "flags": set(), "why": ""}


def read(rel):
    return (ROOT / rel).read_text()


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


def quiet(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        r = fn(*a, **kw)
    return r, out.getvalue(), err.getvalue()


def real_scripts():
    return M.suite_scripts(M.RUN_SH.read_text())


@reg("38db400953", truth="the count is the number of non-empty lanes, which can be below the clamped estimate (one heavy "
     "selected script gives n=2, not 4), and the 'every script' estimate omits FAST_SKIPS")
def c_module():
    scripts, always = real_scripts()
    sec = {s: 100.0 for s in scripts}
    p = M.plan(scripts, always, sec, None)
    assert M.check(p) and sorted(p["s"]) == sorted(scripts)
    plan_text = json.dumps(p)
    with patched(os, environ={**os.environ, "HPO_FAST_PLAN": plan_text}):
        rc, out, _ = quiet(M.main, ["route", "--shard", f"1/{p['n']}"])
    assert rc == 0 and sorted(out.split("\n")[:-1]) == sorted(f"{s}\t{v}" for s, v in p["s"].items())
    with patched(M, outputs=lambda c, r: {"fast_shards": "A", "fast_plan": r}):
        rc, out, _ = quiet(M.main, ["plan", "--ref", "R"])
    assert rc == 0 and out == "fast_shards=A\nfast_plan=R\n"
    assert "fast=shards.outputs" in read("tools/ci/prelude.py")
    four = [s for s in scripts if s != "tests/case_select.py"]  # the span runner, never the script run
    ran = [M.run_sh_routes(p, f"{k}/{p['n']}", four) for k in range(1, p["n"] + 1)]
    flat = [s for rc, r in ran for s in r]
    assert all(rc == 0 for rc, _ in ran) and sorted(flat) == sorted(four), "union differs"
    assert M.run_sh_routes(p, "", four)[1] == four
    g = {s: p["s"][s] for s in ("tests/plan_view.py", "tests/card.mjs", "tests/card_drift.mjs",
                                "tests/setup_qa_render.mjs")}
    assert len(set(g.values())) == 1, g
    seen = []
    with patched(M, _show=lambda ref, rel: seen.append((ref, rel))):
        with patched(closure, recorded_table_at=lambda ref, cwd: seen.append((ref, "rec"))):
            M.outputs(None, "REF")
    assert ("REF", "rec") in seen and ("REF", "tests/case_closures.json") in seen
    big = {s: 0.0 for s in scripts}
    heavy = "tests/features.py"
    big[heavy] = 4000.0
    q = M.plan(scripts, set(), big, [heavy])
    wrong = []
    if q["n"] != M.shard_count(4000.0):
        wrong.append(f"one selected 4000 s script: n={q['n']}, clamped ceil={M.shard_count(4000.0)}")
    sk = {s: 0.0 for s in scripts}
    sk["tests/rolling.py"] = 1e5
    if M.plan(scripts, set(), sk, None)["n"] == M.MIN_SHARDS and M.shard_count(1e5) != M.MIN_SHARDS:
        wrong.append("unscoped estimate leaves out FAST_SKIPS")
    assert not wrong, "; ".join(wrong)
    return "assignment, union, routing, sources and count hold"


@reg("e543681663")
def c_consts():
    assert M.shard_count(3 * M.TARGET_S) == 3 and M.shard_count(3 * M.TARGET_S + 1) == 4
    assert M.shard_count(1e9) == M.MAX_SHARDS and M.shard_count(0) == M.MIN_SHARDS
    c = closure.CLOSURES_COMMENT
    named = set(re.findall(r"tests/\w+\.py", c.split("differential guards")[1].split("time the")[0]))
    assert named == set(M.STUB_TIMED) and "stub" in c and "#934" in c, named
    return f"TARGET_S={M.TARGET_S}; CLOSURES_COMMENT names {sorted(named)} as stub-timed"


@reg("bdd1c2f2f0")
def c_skips():
    scripts, always = real_scripts()
    assert set(M.FAST_SKIPS) <= set(scripts), set(M.FAST_SKIPS) - set(scripts)
    run, yml = read("tests/run.sh"), read(".github/workflows/tests.yml")
    for s in ("tests/arch_score.py", "tests/arch_score_head.py", "tests/golden.py", "tests/rolling.py"):
        assert f"skip {s}" in run, s
    assert '"$RUN_PART" = fast' in run and '"${SLOW:-0}" = "1"' in run and '"$GOLDEN_MODE" = "drift"' in run
    assert "RUN_PART: fast" in yml and "RUN_PART: arch" in yml and "GOLDEN_MODE: drift" in yml
    assert not re.search(r"^\s*SLOW:\s*['\"]?1", yml, re.M)
    sec = {s: 1.0 for s in scripts}
    sec.update({s: 1e6 for s in M.FAST_SKIPS})
    p = M.plan(scripts, always, sec, None)
    assert M.check(p) and set(M.FAST_SKIPS) <= set(p["s"]) and p["n"] == M.MIN_SHARDS
    return "4 skips are named by run.sh, assigned, and weigh nothing"


@reg("26706aed53", truth="replan.ci_batch_minutes (durations['ci']) and policy data such as inherited_reds.json name the "
     "job by literal, not through FAST/is_fast/owed_fast; replan reads ci['fast (3.14)']")
def c_fastname():
    assert M.FAST == "fast (3.14)"
    assert M.owed_fast([]) == ["tests / fast (3.14)"]
    assert M.is_fast("tests / fast (3.14, 1/2)") and M.is_fast("fast (3.14, 1/2)")
    yml = read(".github/workflows/tests.yml")
    assert "name: fast (${{ matrix.python-version }}${{ matrix.shard && format(', {0}', matrix.shard) || '' }})" in yml
    lit = [n for n, l in enumerate(read("tools/plan/replan.py").split("\n"), 1) if 'ci["fast (3.14)"]' in l]
    assert not lit, f"tools/plan/replan.py:{lit} reads the job name as a literal"
    return "every reader goes through the three helpers"


@reg("f60b83569f")
def c_is_fast():
    yes = ["fast (3.14)", "tests / fast (3.14)", "fast (3.14, 1/2)", "tests / fast (3.14, 12/12)"]
    no = ["", None, "fast (3.13)", "tests / fast (3.14, 0/2)", "x / fast (3.14)", "fast (3.14, 1)", "fast (3.14) x"]
    assert [M.is_fast(x) for x in yes] == [True] * len(yes)
    assert [M.is_fast(x) for x in no] == [False] * len(no)
    return "unsharded and shard names, with or without the prefix"


@reg("0310a41daa")
def c_owed():
    p = "tests / "
    assert M.owed_fast([p + "fast (3.14, 3/3)", "gate"]) == [f"{p}fast (3.14, {k}/3)" for k in (1, 2, 3)]
    assert M.owed_fast([p + "fast (3.14)"]) == [p + "fast (3.14)"] == M.owed_fast([])
    mixed = [p + "fast (3.14, 1/2)", p + "fast (3.14, 1/3)"]
    got = M.owed_fast(mixed)
    assert got == [p + "fast (3.14)"] and got[0] not in mixed
    assert M.owed_fast(["fast (3.14, 1/2)"], prefix="") == ["fast (3.14, 1/2)", "fast (3.14, 2/2)"]
    return "all K/N of one count, else the unsharded name"


def naming_files():
    out = set()
    for top in ("tools", "tests", ".github"):
        for p in (ROOT / top).rglob("*"):
            if p.is_file() and "__pycache__" not in p.parts:
                if b"fast (3.14" in p.read_bytes():
                    out.add(p.relative_to(ROOT).as_posix())
    return out


@reg("2e820ab477", truth="tools/plan/durations.json is classed fixture but is the live duration model replan reads "
     "(its ci['fast (3.14)'] median)")
def c_readers():
    found = naming_files()
    assert found == set(M.READERS), (sorted(found - set(M.READERS)), sorted(set(M.READERS) - found))
    with patched(M, census=lambda: (["x"], [])):
        rc = quiet(M.self_test)[0]
    assert rc == 1, "self-test does not refuse an unrouted file"
    assert set(M.READERS.values()) <= {"sharded", "ruleset", "generic", "label", "fixture", "prose"}
    for f, k in M.READERS.items():
        if k == "prose" and f.endswith((".py", ".sh")):
            tree_lines = [l for l in read(f).split("\n") if "fast (3.14" in l]
            docs = [ast.get_docstring(n, clean=False) or "" for n in ast.walk(ast.parse(read(f)))
                    if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef))] if f.endswith(".py") else []
            assert all(l.lstrip().startswith("#") or any(l in d for d in docs) for l in tree_lines), (f, tree_lines)
    live = json.loads(read("tools/plan/durations.json"))["ci"]
    assert not (M.READERS["tools/plan/durations.json"] == "fixture" and M.FAST in live
                and 'durations["ci"]' in read("tools/plan/replan.py")), \
        "durations.json is classed fixture but replan reads its ci['fast (3.14)'] as live input"
    return f"{len(found)} files routed"


@reg("d7b59b4dd7")
def c_census():
    def fake(out, rc):
        return lambda *a, **k: subprocess.CompletedProcess(a, rc, out, "boom")
    with patched(subprocess, run=fake("tools/new.py\ntests/run.sh\n", 0)):
        missing, stale = M.census()
    assert missing == ["tools/new.py"] and stale == sorted(set(M.READERS) - {"tests/run.sh"})
    with patched(subprocess, run=fake("", 128)):
        assert M.census() == (["git grep failed: boom"], [])
    return "(unrouted, stale); a git failure is reported in the first list"


@reg("2512ac61db")
def c_closure_names():
    c = M._closure()
    assert Path(c.__file__) == M.ROOT / "tests/closure.py"
    assert all(callable(getattr(c, n)) for n in ("lane_plan", "select", "lane_edges"))
    return "lane_plan, select, lane_edges in tests/closure.py"


@reg("e9d884ec68")
def c_suite():
    text = ('run "$PYTHON" tests/b.py\n  run_always "$PYTHON" tests/a.py x\n run node tests/c.mjs\n'
            '# run "$PYTHON" tests/no.py\nskip tests/no.py x\nrun "$PYTHON" tests/a.py\n')
    assert M.suite_scripts(text) == (["tests/b.py", "tests/a.py", "tests/c.mjs"], {"tests/a.py"})
    joined = M.RUN_SH.read_text().replace("\\\n", " ")
    lines = [l for l in joined.split("\n") if re.match(r"\s*(run|run_always)\s", l)]
    want = list(dict.fromkeys(m for l in lines for m in re.findall(r"tests/[\w.-]+\.(?:py|mjs)", l)
))
    got = real_scripts()[0]
    assert got == want, (set(want) ^ set(got))
    return f"{len(got)} scripts in file order"


@reg("0210bd4873")
def c_timings():
    rec = {"tests/a.py": {"seconds": 3, "rc": 0}}
    for i, v in enumerate((0, -1, float("nan"), float("inf"), True, "9", None)):
        rec[f"tests/bad{i}.py"] = {"seconds": v}
    rec["tests/rc.py"] = {"seconds": 5, "rc": 2}
    for s in M.STUB_TIMED:
        rec[s] = {"seconds": 1, "rc": 0}
    cs = {"scripts": {"tests/f.py": {"spans": {"x": {"seconds": 1}, "y": {"seconds": 2}}},
                      "tests/n.py": {"spans": {"x": {"seconds": float("nan")}}},
                      "tests/z.py": {"spans": {"x": {"seconds": 0}}}}}
    got = M.timings(rec, cs)
    assert got == {"tests/a.py": 3.0, "tests/f.py": 3.0}, got
    assert M.timings(None, None) == {}
    assert "closure().recorded_table_at(ref" in inspect.getsource(M.outputs)
    return f"timings = {got}"


@reg("d5c79c1f76")
def c_priced():
    for n in range(1, 30):
        known = {f"k{i}": float(i + 1) for i in range(n)}
        d = M.priced(["new", "k0"], known)
        med = sorted(known.values())[(n - 1) // 2]
        assert d["k0"] == 1.0 and d["new"] >= med, (n, d)
        assert d["new"] == sorted(known.values())[min(n - 1, 3 * n // 4)]
    return "timing kept; untimed at index 3n//4, never below the median (n 1..29)"


@reg("e8c86b107e")
def c_plan():
    scripts = [f"tests/s{i}.py" for i in range(8)]
    sec = {s: 100.0 * (i + 1) for i, s in enumerate(scripts)}
    p = M.plan(scripts, set(), sec, None)
    assert set(p) == {"n", "s"} and sorted(p["s"]) == sorted(scripts) and M.check(p)
    loads = [sum(sec[s] for s, k in p["s"].items() if k == i) for i in range(1, p["n"] + 1)]
    assert max(loads) - min(loads) <= max(sec.values())
    return f"n={p['n']}, loads {loads}"


@reg("84eeff1719")
def c_weight():
    seen = {}
    real = closure.lane_plan

    def spy(s, w, n):
        seen.update(w)
        return real(s, w, n)
    scripts = [f"tests/s{i}.py" for i in range(6)]
    sec = {s: 1000.0 for s in scripts}
    with patched(closure, lane_plan=spy):
        p = M.plan(scripts, {scripts[1]}, sec, [scripts[0]])
    assert {s: v["seconds"] for s, v in seen.items()} == {s: (1000.0 if s in scripts[:2] else 0.0) for s in scripts}
    assert sorted(p["s"]) == scripts
    return "selected and run_always weigh their seconds, the rest 0 and still assigned"


@reg("a072c9cf61")
def c_lanes():
    scripts, _ = real_scripts()
    w = {s: {"seconds": 1.0} for s in scripts}
    for n in (1, 3, 4, 60):
        lanes = closure.lane_plan(scripts, w, n)
        assert all(lanes) and sorted(x for ln in lanes for x in ln) == sorted(scripts)
        for a, b in closure.lane_edges(scripts):
            assert any(a in ln and b in ln for ln in lanes), (a, b)
    p = M.plan(scripts, set(), {s: 1.0 for s in scripts}, None)
    assert p["n"] == len(set(p["s"].values()))
    return "edge groups stay whole, no empty lane"


@reg("5ca3e7603d")
def c_outputs():
    def boom(*a, **k):
        raise RuntimeError("x")
    empty = {"fast_shards": "", "fast_plan": ""}
    for name in ("suite_scripts", "timings", "_show", "priced", "plan", "check", "_closure"):
        with patched(M, **{name: boom}):
            assert quiet(M.outputs, ["a"], "HEAD")[0] == empty, name
    with patched(M, check=lambda p: False):
        assert quiet(M.outputs, None, "HEAD")[0] == empty
    got = quiet(M.outputs, None, "HEAD")[0]
    assert set(got) == set(empty) and json.loads(got["fast_shards"]) and M.check(json.loads(got["fast_plan"]))
    assert "fromJSON(inputs.fast_shards || '[\"\"]')" in read(".github/workflows/tests.yml")
    return "any raised step or bad plan gives two empty strings"


@reg("6fbb7b53b0")
def c_fallback():
    def boom(*a, **k):
        raise KeyError("x")
    with patched(M, plan=boom):
        got, _, err = quiet(M.outputs, None, "HEAD")
    assert got == {"fast_shards": "", "fast_plan": ""} and "unsharded" in err
    four = ["tests/a.py", "tests/b.py"]
    assert M.run_sh_routes({"n": 1, "s": {}}, "", four) == (0, four)
    return "fallback is unsharded; run.sh with no shard runs every script"


@reg("45841dbe91")
def c_check():
    ok = {"n": 2, "s": {"tests/a": 1, "tests/b": 2}}
    assert M.check(ok)
    bad = [None, [], {"n": 2}, dict(ok, x=1), {"n": 0, "s": {}}, {"n": True, "s": {"tests/a": 1}},
           {"n": 1.0, "s": {"tests/a": 1}}, {"n": 1, "s": []}, {"n": 1, "s": {"a": 1}},
           {"n": 1, "s": {"tests/a": True}}, {"n": 1, "s": {"tests/a": 2}}, {"n": 1, "s": {"tests/a": 0}},
           {"n": 2, "s": {"tests/a": 1}}, {"n": 1, "s": {}}]
    got = [b for b in bad if M.check(b)]
    assert not got, got
    return f"{len(bad)} malformed plans refused"


@reg("7f4e93eee0")
def c_route():
    good = json.dumps({"n": 2, "s": {"tests/b": 2, "tests/a": 1}})
    assert M.route(good, "1/2") == (["tests/a\t1", "tests/b\t2"], "")
    for t, s in ((good, "3/2"), (good, "1/3"), (good, "0/2"), (good, ""), (good, None), ("", "1/2"),
                 (None, "1/2"), ("[]", "1/2")):
        lines, why = M.route(t, s)
        assert lines == [] and why, (t, s)
    with patched(os, environ={**os.environ, "HPO_FAST_PLAN": ""}):
        assert quiet(M.main, ["route", "--shard", "1/2"])[0] == 2
    assert "shard_setup || exit 1" in read("tests/run.sh")
    return "lines and '' when sound; reason and exit 2 when refused"


noclaim("bc842b2456", "noqa pragma")


@reg("00bafa2fda")
def c_run_sh_routes():
    run = read("tests/run.sh")
    for fn in ("shard_setup", "shard_of", "run_always", "skip"):
        assert re.search(r"(?m)^%s\(\) \{" % fn, run), fn
    src = inspect.getsource(M.run_sh_routes)
    assert 'leased() { "$@"; }' in src and "run_always true" in src
    two = {"n": 2, "s": {"tests/a.py": 1, "tests/b.py": 2}}
    both = ["tests/a.py", "tests/b.py"]
    assert M.run_sh_routes(two, "2/2", both) == (0, ["tests/b.py"])
    assert M.run_sh_routes(two, "", both) == (0, both)
    assert M.run_sh_routes(two, "1/3", both) == (1, [])
    return "drives run.sh's own functions; (status, ran)"


noclaim("993323e748", "noqa pragma")


@reg("e8a503db51")
def c_unnamed():
    two = {"n": 2, "s": {"tests/a.py": 1, "tests/b.py": 2}}
    four = ["tests/a.py", "tests/d.mjs"]
    assert M.run_sh_routes(two, "1/2", four) == (0, four)
    assert M.run_sh_routes(two, "2/2", four) == (0, [])
    assert '"tests/d.mjs"' in inspect.getsource(M.self_test)
    return "an unnamed script runs in shard 1 only"
