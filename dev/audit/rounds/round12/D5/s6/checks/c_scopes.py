"""Executed checks for the comment and docstring units of tools/audit/check_scopes.py."""
import argparse, ast, contextlib, copy, inspect, io, json, subprocess, sys, tempfile
from functools import lru_cache
from pathlib import Path

import check_scopes as M

F = "tools/audit/check_scopes.py"
ROOT = Path.cwd()
if str(ROOT / "tests") not in sys.path:
    sys.path.append(str(ROOT / "tests"))
CHECKS = {}


def unit(uid, truth=None, flags=(), why=""):
    def reg(fn):
        CHECKS[F + "#" + uid] = {"check": fn, "flags": set(flags), "why": why, **({"truth": truth} if truth else {})}
        return fn
    return reg


@lru_cache(None)
def tree():
    return frozenset(p.as_posix() for p in (q.relative_to(ROOT) for q in ROOT.rglob("*") if q.is_file())
                     if "__pycache__" not in p.parts and ".git" not in p.parts)


def show(f, at=None):
    return (ROOT / f).read_text()


def scopes():
    return json.loads(show("dev/audit/config/scopes.json"))


@lru_cache(None)
def units(dim, f):
    try:
        return len(M.text_ledger.units_of(f, show(f), dim))
    except UnicodeDecodeError:
        return 0


def exists(*paths):
    missing = [p for p in paths if not (ROOT / p).exists()]
    assert not missing, f"named paths missing: {missing}"


def fn_ast(f):
    return ast.parse(inspect.getsource(f))


def cov_arms():
    """{arm name: source of the expression main()'s self-test records for it}."""
    out = {}
    for n in ast.walk(fn_ast(M.main)):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and ast.unparse(n.targets[0].value) == "cov":
            out[getattr(n.targets[0].slice, "value", ast.unparse(n.targets[0].slice))] = ast.unparse(n.value)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "cov.update" and n.args and isinstance(n.args[0], ast.Dict):
            out.update({getattr(k, "value", ast.unparse(k)): ast.unparse(v) for k, v in zip(n.args[0].keys, n.args[0].values)})
    return out


def pop(files, *axes):
    return M.population(list(axes), set(files), lambda f: files[f])


def literal(func, name):
    for n in ast.walk(fn_ast(func)):
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name:
            return ast.literal_eval(n.value)


@lru_cache(None)
def snapshot():
    """A temporary bare-index git repository holding every file of the tree in one commit."""
    from throwaway_git import throwaway_git_init
    holder = tempfile.TemporaryDirectory()
    d = holder.name
    env = throwaway_git_init(d, "-q")
    names = sorted(tree())
    git = lambda *a, inp=None: subprocess.run(["git", "-C", d, *a], env=env, input=inp, capture_output=True, text=True, check=True).stdout
    shas = git("hash-object", "-w", "--no-filters", "--stdin-paths", inp="".join(f"{ROOT / f}\n" for f in names)).split()
    git("update-index", "--add", "--index-info", inp="".join(f"100644 {s}\t{f}\n" for s, f in zip(shas, names)))
    git("commit", "-q", "-m", "snapshot")
    return holder, d


@lru_cache(None)
def started():
    """main() started whole, in parallel: live, blueprints dropped, --round 1, --round 11 with no ledger."""
    d = snapshot()[1]
    out = Path(d)
    sc = scopes()
    for dim, v in sc.items():
        if not dim.startswith("_"):
            v["universe"] = [g for g in v["universe"] if not g.startswith("blueprints/")]
    (out / "nobp.json").write_text(json.dumps(sc))
    base = [sys.executable, str(ROOT / F), "--repo", d, "--ref", "HEAD"]
    extra = {"live": [], "nobp": ["--scopes", str(out / "nobp.json")], "r1": ["--round", "1"],
             "r11": ["--round", "11", "--tokens", str(out / "absent.tsv")]}
    procs = {}
    for k, more in extra.items():
        with (out / f"{k}.out").open("w") as fo:
            procs[k] = subprocess.Popen(base + more, stdout=fo, stderr=subprocess.STDOUT)
    return out, procs


@lru_cache(None)
def runs():
    out, procs = started()
    res = {}
    for k, p in procs.items():
        res[k] = (p.wait(), (out / f"{k}.out").read_text())
    return res


@lru_cache(None)
def eval_run():
    """evaluation_self_test with every gap list and anc function it drives recorded."""
    seen, ancs = [], []
    orig = M.evaluation_gaps

    def wrap(rnd, tr, sh, merged, anc, changed, parallel=None):
        got = orig(rnd, tr, sh, merged, anc, changed, parallel)
        seen.extend(got)
        ancs.append(anc)
        return got
    M.evaluation_gaps = wrap
    try:
        arms = M.evaluation_self_test(set(tree()), show)
    finally:
        M.evaluation_gaps = orig
    return arms, seen, ancs


@unit("3b18835e26", truth="a name that is only read (no step presents it) stays a level; several --self-test arms (D1/D2, exclude a covered path) assert only the return code, not the path")
def c_module():
    started()  # the whole-main() runs later units read, begun now so they overlap the other checks
    exists("dev/audit/config/scopes.json", "tools/audit/enumerate.py", "tools/audit/text_ledger.py",
           "tools/audit/seat/token_ledger.py", "tools/audit/seat/roster_lib.py", "dev/audit/harnesses",
           ".claude/workflows/audit-find.js", "dev/governance/decisions/0018-objective-function.md",
           "dev/audit/yardstick", "dev/audit/config/objective.json")
    wf = show(".claude/workflows/audit-find.js")
    assert "--round ${round}" in wf and "scopes_rc !== 0) throw" in wf, "audit-find.js does not run and refuse as said"
    sc = scopes()
    assert M.audit_enumerate.KINDS == tuple(sc["D17"]["axis"]["kind"]) or set(M.audit_enumerate.KINDS) == set(sc["D17"]["axis"]["kind"])
    assert sc["D5"]["ledger"].keys() >= {"step", "max_units"} and "classify" in sc["D6"]
    assert M.coverage(sc, set(tree()), quiet=True) == (True, [])
    assert M.coverage(sc, set(tree()) | {"zz/nowhere"}, quiet=True) == (False, ["zz/nowhere"])
    assert not any(M.match({"dev/audit/yardstick/round9/x.json"}, d["universe"]) for k, d in sc.items() if not k.startswith("_"))
    bad = []
    lv = pop({"a.py": "x = data.get(CONF_H_ENTITY)\n"}, {"axis": "o", "kind": "name", "file": "a.py", "pattern": "CONF_[A-Z]_ENTITY"})
    if lv[1]:
        bad.append(f"a key no step presents (only read) is printed as a level: {lv[0][0]!r}")
    src = inspect.getsource(M.main)
    if "res = [check(bad, tree, loc) for bad in (twice, none)]" in src and cov_arms()["exclude a covered path"] == "not ok_tc":
        bad.append("--self-test's D1/D2 and excluded-covered-path arms test only the return value, not a named path")
    assert not bad, "; ".join(bad)
    return "usage, coverage, paths and caller hold"


@unit("3cb8db8ab1")
def c_axis_sources():
    assert {k: tuple(v()) for k, v in M.AXIS_SOURCES.items()} == {("D17", "kind"): tuple(M.audit_enumerate.KINDS)}
    return "one (dimension, axis) key giving the KINDS prefixes"


@unit("1da3fe5907")
def c_resolver():
    uni, files_of = M.resolver({"mode": "cells", "universe": ["a/*"], "seats": {"s": [{"files": ["a/x"], "steps": ["M"]}]}}, {"a/x", "a/y", "b"})
    got = (uni, files_of({"files": "rest", "steps": ["M"]}), files_of({"files": ["a/*"], "steps": ["M"]}))
    assert got == ({"a/x", "a/y"}, {"a/y"}, {"a/x", "a/y"}), got
    return "universe and rest resolved"


@unit("1c04124e84", truth="in mode 'files' rest excludes every explicitly named file, whatever the block's steps")
def c_rest():
    for mode in ("cells", "files"):
        d = {"mode": mode, "universe": ["a", "b"], "seats": {"s1": [{"files": ["a"], "steps": ["M1"]}], "s2": [{"files": "rest", "steps": ["M2"]}]}}
        got = M.resolver(d, {"a", "b"})[1](d["seats"]["s2"][0])
        assert got == {"a", "b"}, f"mode={mode}: no explicit block shares M2, yet rest is {sorted(got)}"
    return "rest honours shared steps"


@unit("af11adc30c")
def c_ledger_units():
    d = {"ledger": {"step": "M1"}, "seats": {"s1": [{"files": ["a"], "steps": ["M1"]}, {"files": ["a", "b"], "steps": ["M1"]}],
                                            "s2": [{"files": ["c"], "steps": ["M2"]}]}}
    got = M.ledger_units("D6", d, lambda b: set(b["files"]), lambda dim, f: {"a": 1, "b": 2, "c": 4}[f])
    assert got == {"s1": 3, "s2": 0}, got
    return f"{got}"


@unit("25b830c5cf")
def c_hermetic():
    exists("dev/audit/rca/instrument-selftest-main-red.md")
    sc = scopes()
    out = M.hermetic_caps(sc, set(tree()), units)
    for k, d in sc.items():
        if not k.startswith("_") and "ledger" in d:
            top = max(M.ledger_units(k, d, M.resolver(d, set(tree()))[1], units).values())
            assert out[k]["ledger"]["max_units"] == top + 1
    assert sc == scopes() and "committed, scopes = (scopes, hermetic_caps(scopes, tree, units))" in ast.unparse(fn_ast(M.main))
    return "caps = largest seat + 1 on a copy; --self-test uses the copy"


@unit("cd30c05e54")
def c_classify():
    base = {"classify": ["**.md"], "static": {"s/**": "r", "u.md": "", "no/**": "r"}}
    got = M.classify_errors(base, {"u.md", "s/a.md", "n.md"}, {"u.md"}, "D6")
    want = ["classified in neither universe nor static: n.md", "static and in the universe: u.md",
            "static entry matches no classified path: no/**", "static entry carries no reason: u.md"]
    assert got == want, got
    assert M.classify_errors({"ledger": {}}, set(), set(), "D6"), "a ledger dimension with no line passed"
    miss = M.classify_errors({"classify": ["**.md"]}, set(), set(), "D5")
    assert len(miss) == len(M.text_ledger.D5_SUFFIXES), miss
    return "all listed cases reported"


@unit("8faa984530")
def c_axis():
    k = list(M.audit_enumerate.KINDS)
    assert M.axis_errors("D17", {"axis": {"kind": k}}) == []
    assert M.axis_errors("D17", {"axis": {"kind": k + ["x"]}}) and M.axis_errors("D17", {"axis": {"kind": k[1:]}})
    return "extra and missing kind both refused"


@unit("ad6bddd5bb")
def c_coverage():
    sc = {"D1": {"universe": ["a", "b"]}, "_coverage_excluded": {"b": "r", "zz": "r"}}
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        got = M.coverage(sc, {"a", "b", "c"})
    t = o.getvalue()
    assert got == (False, ["c"]) and "excluded but in a universe: b" in t and "matches no tracked path: zz" in t, (got, t)
    return "(False, ['c']), both and dead printed"


@unit("20e151d12c")
def c_uncited():
    h = M.HARNESS_DIR + "h.py"
    assert M.uncited_harnesses({h: "\n" * 39 + "D3.md"}, {"D3": ""}) == [(h, M.BRIEF_DIR + "D3.md")]
    assert M.uncited_harnesses({h: "\n" * 40 + "D3.md"}, {"D3": ""}) == []
    assert M.uncited_harnesses({h: "D3.md"}, {"D3": f"see {h}"}) == []
    return "first 40 lines read; citing by path passes"


@unit("ebf204edbc")
def c_verdict():
    ok = {"D1": {"mode": "files", "universe": ["a"], "steps": ["M"], "seats": {"s": [{"files": ["a"], "steps": ["M"]}]}}}
    v = lambda sc, t, h: M.verdict(sc, t, {}, h, {"D1": ""}, quiet=True)
    bad = copy.deepcopy(ok)
    bad["D1"]["seats"]["t"] = bad["D1"]["seats"]["s"]
    got = (v(ok, {"a"}, {}), v(bad, {"a"}, {}), v(ok, {"a", "b"}, {}), v(ok, {"a"}, {"h": "D1.md"}))
    assert got == (True, False, False, False), got
    return f"{got}"


@unit("3957596cfa")
def c_records():
    got = M.records(8)
    assert got == ("dev/audit/yardstick/round7/OBJECTIVE.json", "dev/audit/yardstick/round8/EVALUATION.json"), got
    return f"{got}"


@unit("380ed95e6f")
def c_is_read():
    assert all(M.is_read(v) for v in (0, 1.5, {"a": 1}))
    assert not any(M.is_read(v) for v in (float("nan"), float("inf"), True, "1", {}, [1], {"a": {"b": 1}}, {"a": 1, "b": "x"}))
    return "finite numbers and flat non-empty dicts only"


@unit("7135dd3802", truth="digits between 'no' and 'read' are not allowed: is_no_read('no 1 read') is False although 1 is a non-letter")
def c_no_read():
    assert all(M.is_no_read(s) for s in ("NO-READ", "x: no_read", "nO\n - rEAD", "noread"))
    assert not any(M.is_no_read(s) for s in ("no reader", "piano read", "no reads", "no x read"))
    got = M.is_no_read("no 1 read")
    assert got, f"only non-letters stand between no and read in 'no 1 read', yet is_no_read gives {got}"
    return "ok"


@unit("9580b745b0")
def c_ledger_gaps():
    exists("tools/audit/seat/token_ledger.py")
    ev = {"evaluator": "E-1", "reviewer": "-"}
    g = lambda t, s: len(M.ledger_gaps("p", ev, [{"t": t, "seat": s}], 0, 86400))
    got = (g("1970-01-01T00:00:00Z", "e_1"), g("1970-01-02T00:00:00Z", "e1"), g("1970-01-01T00:00:01Z", "-"))
    assert got == (1, 0, 0), got
    return f"{got}"


@unit("2450784638", truth="the first token that is not a listed interpreter name, a flag or has '=' is judged, path-like or not: 'env python3 <tracked script>' is False")
def c_enumerates():
    t = {"tools/x.py", "d.md"}
    assert M.enumerates("A=1 python3 -I tools/x.py", t) and not M.enumerates("d.md tools/x.py", t)
    got = M.enumerates("env python3 tools/x.py", t)
    assert got, f"first path-like token is the tracked tools/x.py, yet enumerates gives {got}"
    return "ok"


@unit("1135c9aefe")
def c_builders():
    r = M.roster_lib.ROSTERS_DIR
    files = {f"{r}/wave-r2-groups.json": {"groups": [{"group": "old", "resume": {"stage": "not-started"}}]},
             f"{r}/wave-r10-groups.json": {"groups": [{"group": "A", "resume": {"stage": "not-started"}},
                                                      {"group": "B", "resume": {"stage": "done"}}]}}
    got = M.open_builders(set(files), lambda f: json.dumps(files[f]))
    assert got == {"A"} and M.open_builders({"a"}, show) == set(), got
    assert callable(M.roster_lib.carry_receivable)
    return f"newest roster only: {got}; none without a roster"


@unit("3b0db75964")
def c_gaps():
    prev, path = M.records(8)
    files = {M.OBJECTIVE: {"terms": ["t"], "objects": {"o": "obj"}},
             prev: {"terms": {}},
             path: {"round": 8, "reads": prev, "evaluator": "a", "reviewer": "b", "objects": {},
                    "cards": {"C": {"decision": "accepted", "ruling": "r", "gates_finders": False}}}}
    par = []
    got = M.evaluation_gaps(8, set(files) | {"obj"}, lambda f, at=None: json.dumps(files[f]),
                            lambda s: False, lambda a, b: False, lambda c: set(), par)
    text = "\n".join(got)
    assert "has no term t" in text and "verdict for obj" in text and "card C" not in text and par == ["C"], (got, par)
    assert 'f"{c}^1"' in inspect.getsource(M.main) or "f'{c}^1'" in inspect.getsource(M.main)
    arms = eval_run()[0]
    assert arms["a complete record passes"]
    return "terms and globs read from OBJECTIVE; non-gating unmerged card is parallel, no gap"


@unit("e33c4fb5f6")
def c_open_cards():
    prev, path = M.records(8)
    cards = {"A": {"decision": "accepted", "gates_finders": False}, "B": {"decision": "accepted"},
             "G": {"decision": "accepted", "gates_finders": True}}
    files = {M.OBJECTIVE: {"terms": [], "objects": {}}, prev: {"terms": {}}, path: {"cards": cards}}
    got = M.open_cards_report(8, set(files), lambda f, at=None: json.dumps(files[f]), lambda s: False, lambda a, b: False, lambda c: set())
    assert got[0]["open_cards"] == ["A"] and got[0]["unmarked_cards"] == ["B"] and got[1] == 1 and got[2][0].startswith("UNMARKED B"), got
    return f"{got[0]} rc={got[1]}"


@unit("37fd6f9def")
def c_groups():
    ro = {"groups": [{"group": "U", "resume": {"stage": "not-started"}}, {"group": "N", "gates_finders": False, "resume": {}},
                     {"group": "G", "gates_finders": True, "resume": {}}, {"group": "D", "resume": {"stage": "done"}}]}
    got = M.architect_groups_report(ro)
    assert got[0] == {"open_groups": ["U", "N"], "unmarked_groups": ["U"]} and got[1] == 1 and len(got[2]) == 1, got
    exists("tools/audit/seat/roster_edit.py")
    return f"{got[0]}"


@unit("5c85e9f8a3")
def c_p3():
    o = (M.open_cards_report, M.architect_groups_report)
    out = []
    try:
        for c, g in ((0, 0), (1, 0), (0, 1)):
            M.open_cards_report = lambda *a: ({"a": 1}, c, ["c"] * c)
            M.architect_groups_report = lambda r: ({"b": 2}, g, ["g"] * g)
            out.append(M.p3_input(1, 2, 3, 4, 5, 6, 7))
    finally:
        M.open_cards_report, M.architect_groups_report = o
    both = {"a": 1, "b": 2}
    assert out == [(both, 0, []), (both, 1, ["c"]), (both, 1, ["g"])], out
    return "fields merged, lines joined, rc 1 from either half"


@lru_cache(None)
def cli():
    return M.open_cards_cli()


@unit("fcb4abc8b6")
def c_cli():
    a, b = cli()
    ja, jb = json.loads(a.stdout), json.loads(b.stdout)
    got = (a.returncode, ja["open_cards"], ja["open_groups"], ja["unmarked_groups"], b.returncode, jb["open_cards"], jb["unmarked_cards"],
           jb["open_groups"], jb["unmarked_groups"], [l.split(":")[0] for l in b.stderr.splitlines() if l.startswith("UNMARKED")])
    assert got == (0, ["C1"], ["G1"], [], 1, ["C1"], ["C2", "C3"], ["G1"], [], ["UNMARKED C2", "UNMARKED C3"]), got
    assert "UNMARKED" not in a.stderr and 'unmarked["C3"]["gates_finders"] = "true"' in inspect.getsource(M.open_cards_cli)
    return f"rc {a.returncode}/{b.returncode}, unmarked {jb['unmarked_cards']}"


def tests_on_path():
    src = ast.unparse(fn_ast(M.main))
    assert "sys.path.insert(0, str(_repo / 'tests'))" in src
    exists("tests/throwaway_git.py")
    callers = [n.name for n in ast.parse(show(F)).body if isinstance(n, ast.FunctionDef) and n.name != "main"
               and "throwaway_git_init" in ast.unparse(n)]
    assert callers == ["open_cards_cli", "ledger_round_self_test"], callers
    return "main() inserts tests/; importers run under it"


@unit("5d48971c88")
def c_one_way():
    got = tests_on_path()
    assert "def throwaway_git_init" in show("tests/throwaway_git.py")
    assert '"init"' not in inspect.getsource(M.open_cards_cli)
    return got


unit("e81c524c01")(tests_on_path)


@unit("9b56e9be5f")
def c_population():
    files = {"a.py": "T = ('x', 'y')\n"}
    lines, ok = pop(files, {"axis": "a", "kind": "tuple", "file": "a.py", "symbol": "T"},
                    {"axis": "b", "kind": "glob", "glob": "none/*"}, {"axis": "c", "kind": "tuple", "file": "no.py", "symbol": "T"})
    assert not ok and lines[0] == "a\t2\tx,y" and lines[1].startswith("UNREADABLE b:") and lines[2].startswith("UNREADABLE c:"), lines
    assert lines[3:] == ["LEVELS: 2", "PAIRS: 0", "NO-READ AXES: 0"], lines
    return "levels then totals; unreadable axes fail"


@unit("9b00a7fa48", truth="'optional' calls to the same function are recognised only for bare-name calls: a method call without required=True does not mark the name optional")
def c_name():
    ax = {"axis": "o", "kind": "name", "file": "a.py", "pattern": "CONF_[A-Z]_ENTITY"}
    lv = lambda src: pop({"a.py": src}, ax)[0][0]
    assert lv("from c import CONF_I_ENTITY\nf(CONF_A_ENTITY)\nv.Required(CONF_B_ENTITY)\n_F(CONF_C_ENTITY, required=True)\n"
              "_F(CONF_D_ENTITY, required=True)\n_F(CONF_D_ENTITY)\nv.Required(CONF_E_ENTITY)\nv.Optional(CONF_E_ENTITY)\n") == "o\t3\tCONF_A_ENTITY,CONF_D_ENTITY,CONF_E_ENTITY"
    got = lv("s.row(CONF_A_ENTITY, required=True)\ns.row(CONF_A_ENTITY)\n")
    assert got == "o\t1\tCONF_A_ENTITY", f"same method called without required=True, yet: {got}"
    return got


def rng(flow, levels, rows=None, const=""):
    files = {"p/f.py": flow, "p/const.py": const}
    return pop(files, {"axis": "v", "kind": "flow_range", "file": "p/f.py", "levels": levels, "rows": rows or [{"key": "K"}]})


@unit("6087bafaf8")
def c_number():
    lv = {"min": 1, "max": 9}
    ok = rng("LO = 1\nW = {K: _number(LO, HI)}\nD = {K: 5}\n", lv, const="HI = 9\n")
    assert ok[1], ok[0]
    for src in ("W = {K: _number(1, ZZ)}\nD = {K: 5}\n", "W = {K: _number(True, 9)}\nD = {K: 5}\n", "W = {K: _number(1, 4+5)}\nD = {K: 5}\n"):
        assert not rng(src, lv)[1], src
    return "literal, local or const.py name; bool, unbound, expression refused"


@unit("11b4abeb29")
def c_flow_range():
    base = "R = (1, 9)\nW = {K: _number(*R)}\nF = (_F('t', K, 5, _number(1, 9)),)\nO = v.Optional(K, default=D)\n"
    lv = {"min": 1, "default": 5, "max": 9}
    r = lambda src=base, l=lv, rows=None: rng(src, l, rows, "D = 5\n")
    assert r()[1], r()[0]
    bad = {"level name": r(l={**lv, "typ": 1}), "min": r(l={**lv, "min": 2}), "max": r(l={**lv, "max": 8}), "default": r(l={**lv, "default": 6}),
           "no widget": r("D = {K: 5}\n"), "no default": r("W = {K: _number(1, 9)}\n"),
           "disagree": r(base + "Z = {K: _number(1, 8)}\n"), "non-number default": r(base + "Z = {K: _SUG}\n")}
    held = [k for k, v in bad.items() if v[1]]
    assert not held, f"accepted: {held}"
    assert r(base + "Z = {K: _SUG}\n", rows=[{"key": "K", "no_default": ["_SUG"]}])[1]
    return f"complete row passes; {len(bad)} defects UNREADABLE; no_default marker skipped"


@unit("fb0b210949")
def c_eval():
    arms, seen, _ = eval_run()
    held = [k for k, v in arms.items() if not v]
    assert arms and not held, held
    anon = [g for g in seen if "dev/audit/" not in g and "card" not in g]
    assert not anon, anon[:3]
    stripped = json.loads(show(M.OBJECTIVE))
    for k in ("thresholds", "owner_criteria", "population"):
        stripped.pop(k)
    again = M.evaluation_self_test(set(tree()), lambda f, at=None: json.dumps(stripped) if f == M.OBJECTIVE else show(f))
    assert all(again.values()), [k for k, v in again.items() if not v]
    return f"{len(arms)} arms held, also without the ref's owner keys"


@unit("3abde28368")
def c_commits():
    anc = eval_run()[2][0]
    got = (anc("old", "rev"), anc("abc", "rev"), anc("rev", "rev"))
    assert got == (True, False, True), got
    return f"{got}"


@unit("e70c8acb23", truth="main() prints p3_input's merged object (card and group halves, ref, roster_ref); open_cards_report is only its card half")
def c_report():
    calls = {n.func.id for n in ast.walk(fn_ast(M.main)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert "open_cards_report" in calls, f"main() does not print open_cards_report; it prints p3_input (keys {sorted(json.loads(cli()[0].stdout))})"
    return "main prints it"


@unit("ad85422ab3")
def c_beside():
    src = ast.unparse(fn_ast(M.evaluation_self_test))
    assert "out = []\n        return (run(ev, parallel=out, **kw), out)" in src
    arms = eval_run()[0]
    assert arms["a non-gating accepted card not merged passes and is listed beside"]
    return "beside() returns ([], ['C1']) for a non-gating unmerged card"


@unit("a5632628f3")
def c_spellings():
    env = {}
    for n in ast.walk(fn_ast(M.evaluation_self_test)):
        if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "spellings":
            env = eval(ast.unparse(n.value))
    bad = [s for s in env if not M.is_no_read(s)]
    assert len(env) == 140 and not bad and any("\n" in s for s in env) and any("nO" in s for s in env), bad[:3]
    assert eval_run()[0]["B7 a removal on a NO-READ is refused in every spelling"]
    return f"{len(env)} spellings, all read as NO-READ"


def one_card(**card):
    prev, path = M.records(8)
    files = {M.OBJECTIVE: {"terms": [], "objects": {}}, prev: {"terms": {}},
             path: {"round": 8, "reads": prev, "evaluator": "a", "reviewer": "b", "review": {"verdict": "approve", "sha": "r"},
                    "objects": {}, "cards": {"C": {"decision": "accepted", "ruling": "r", **card}}}}
    return (8, set(files), lambda f, at=None: json.dumps(files[f]), lambda s: s == "r", lambda a, b: False, lambda c: set())


@unit("c85f62b23b")
def c_gating():
    held, par = [], []
    held = M.evaluation_gaps(*one_card(gates_finders=True), par)
    assert len(held) == 1 and "not merged" in held[0] and par == [], (held, par)
    free = M.evaluation_gaps(*one_card(gates_finders=False), par)
    assert free == [] and par == ["C"], (free, par)
    return "gating unmerged is a gap; non-gating unmerged is beside, no gap"


@unit("3c966f833c")
def c_nonempty():
    obj, rc, lines = M.open_cards_report(*one_card())
    assert obj["unmarked_cards"] == ["C"] and rc == 1 and lines, (obj, rc, lines)
    return f"unmarked card listed in unmarked_cards, rc {rc}"


@unit("3d51787f2b")
def c_p3_note():
    a = eval_run()[0]
    assert a["an unmarked open group is listed, named and fails the listing"] and a["P3's group half lists the open non-gating groups, rc 0 when all are marked"]
    c_groups()
    return "unmarked group listed, flagged, rc 1"


@lru_cache(None)
def pop_arms():
    return M.population_self_test()


@unit("dcdb20382f")
def c_pop_arms():
    a = pop_arms()
    assert a and all(a.values()), a
    src = inspect.getsource(M.population_self_test)
    missing = [k for k in ("tuple", "regex", "glob", "compare", "name", "flow_range") if f'"kind": "{k}"' not in src]
    assert not missing and '"kind": None' in src, missing
    assert a["levels and pairs match the hand count"] and a["a missing symbol is UNREADABLE and fails"] and a["an empty glob is UNREADABLE"]
    return f"{len(a)} arms held over every kind"


@unit("cd71a8b81a")
def c_flow2():
    l = literal(M.population_self_test, "flow2").splitlines()
    assert l[2].startswith("QD = {CONF_A: D_A") and l[3].startswith("R = (_F(") and "_number(50, 1400, 10, 'L'), 'tank')" in l[3], l
    assert "_SUGGESTED" in l[3] and l[4] == "WZ = {CONF_L: D_L}" and l[7] == "K = (CONF_V, CONF_A, CONF_L)", l
    assert pop_arms()["a flow-range axis prints its declared levels once each matches its row"]
    return "lines 3, 4, 5, 8 are as described"


@unit("db81188e10")
def c_flow1():
    src = literal(M.population_self_test, "flow")
    got = pop({"p/flow.py": src}, {"axis": "o", "kind": "name", "file": "p/flow.py", "pattern": "CONF_[A-Z]_ENTITY"})[0][0]
    want = ",".join(f"CONF_{c}_ENTITY" for c in "BCEFGH")
    assert got == f"o\t6\t{want}", got
    assert "CONF_I_ENTITY,\n)" in src and "# CONF_Z_ENTITY" in src and "CONF_K_ENTITY_ID" in src
    return got


@unit("495b8e85ab")
def c_rows():
    a = pop_arms()
    assert a["a flow-range axis prints its declared levels once each matches its row"]
    assert a["a flow-range level that is not its row's bound is UNREADABLE by level and key"]
    assert a["a flow-range level that is not the row's default constant is UNREADABLE"]
    f2 = literal(M.population_self_test, "flow2")
    assert f2.startswith("RANGE_L = (") and "_number(*RANGE_L" in f2
    return "matching rows pass; a moved level is refused"


@unit("89369e1677")
def c_every_default():
    src = "W = {K: _number(1, 9)}\nA = {K: 5}\nO = v.Optional(K, default=5)\nF = (_F('t', K, 5),)\n"
    lv = {"min": 1, "default": 5, "max": 9}
    assert rng(src, lv)[1]
    for i, old in enumerate(("A = {K: 5}", "default=5", "K, 5),")):
        assert not rng(src.replace(old, old.replace("5", "6")), lv)[1], f"default {i} not read"
    return "each of dict, keyword and positional default is read"


@unit("b3694d7ccb")
def c_blob():
    d = snapshot()[1]
    calls, real = [], M.subprocess.run
    M.subprocess.run = lambda *a, **k: (calls.append(a[0]), real(*a, **k))[1]
    try:
        u = M.blob_units(d, "HEAD")
        got = (u("D5", F), u("D5", F), u("D6", F))
    finally:
        M.subprocess.run = real
    assert got[0] == got[1] == units("D5", F) and got[2] == units("D6", F) and len(calls) == 1, (got, len(calls))
    return f"{got[:2]} with {len(calls)} read"


@unit("ccdc5683e3")
def c_hermetic_note():
    src = ast.unparse(fn_ast(M.main))
    assert src.index("hermetic_caps(") < src.index("res = [check(")
    a = cov_arms()
    assert "a D5 seat exactly at its cap passes" in a and "a D5 cap one under its largest seat refuses that seat by name" in a
    sc = scopes()
    sc["D6"]["ledger"]["max_units"] = 0
    h = M.hermetic_caps(sc, set(tree()), units)
    with contextlib.redirect_stdout(io.StringIO()):
        assert M.check({"D6": h["D6"]}, set(tree()), {}, units)
    return "arms read hermetic caps; a spent committed cap does not redden"


@unit("d997035eb6")
def c_perturb():
    sc = scopes()
    s1, s2 = list(sc["D1"]["seats"])[:2]
    twice = copy.deepcopy(sc)
    twice["D1"]["seats"][s2].append(copy.deepcopy(twice["D1"]["seats"][s1][0]))
    none = copy.deepcopy(sc)
    none["D2"]["seats"][list(none["D2"]["seats"])[-1]] = [{"files": ["**"], "steps": []}]
    out = []
    for bad, dim in ((twice, "D1"), (none, "D2")):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            out.append((M.check({dim: bad[dim]}, set(tree()), {}, units), o.getvalue()))
    assert not out[0][0] and "owned twice" in out[0][1] and not out[1][0] and "unowned" in out[1][1], out
    src = ast.unparse(fn_ast(M.main))
    assert "list(twice['D1']['seats'])[:2]" in src and "list(none['D2']['seats'])[-1]" in src
    return "owned twice / unowned"


@unit("4efbe24c5f")
def c_d16():
    a = cov_arms()
    need = ["a D16 block owned by two seats is refused", "a D17 seat emptied leaves its cells unowned",
            "a D17 kind the enumerator does not print is refused", "a prefix the enumerator prints and no D17 seat owns is refused"]
    src = ast.unparse(fn_ast(M.main))
    assert all(f"'{n}': not r_" in src for n in need), a
    assert all(f"in o_{s}" in src for s in ("t16", "n17", "k17", "e17"))
    k = list(M.audit_enumerate.KINDS)
    assert M.axis_errors("D17", {"axis": {"kind": k + ["planted"]}})
    real = M.audit_enumerate.KINDS
    try:
        M.audit_enumerate.KINDS = real + ("planted",)
        assert M.axis_errors("D17", {"axis": {"kind": k}})
    finally:
        M.audit_enumerate.KINDS = real
    return "each arm also matches its printed refusal; either copy refused"


@unit("d92e572d88", truth="the 'exclude a covered path' arm is `not ok_tc`: it accepts any refusal, naming no path (the dead and unreasoned arms likewise)")
def c_cov_arms():
    holders = [k for k, d in scopes().items() if not k.startswith("_") and M.match({"custom_components/heatpump_optimizer/py.typed"}, d["universe"])]
    assert holders == ["D10"], holders
    got = cov_arms()["exclude a covered path"]
    assert "unc" in got, f"arm 'exclude a covered path' is `{got}`: refused by return value alone"
    return got


@unit("7c7ff1dd89")
def c_harness_arms():
    src = ast.unparse(fn_ast(M.main))
    assert "D15.md step 1 rule" in src
    h = {M.HARNESS_DIR + "planted.py": '"""Planted: D15.md step 1 rule."""\n'}
    assert M.uncited_harnesses(h, {"D15": "no citation"}) and not M.uncited_harnesses(h, {"D15": "run dev/audit/harnesses/planted.py"})
    return "citing brief passes, other refused"


@unit("6535a87f60")
def c_stems():
    stems = [Path(f).stem for f in tree() if f.startswith(M.BRIEF_DIR) and f.endswith(".md") and f.count("/") == M.BRIEF_DIR.count("/")]
    bad = [s for s in stems if M.BRIEF_NAMED.findall(f"x {s}.md y") != [s]]
    assert "DX0" in stems and not bad, bad
    return f"all {len(stems)} brief names read, DX0 included"


@unit("4212e119ac", truth="the 'static entry naming nothing' and 'static entry with no reason' arms assert only `not r_dead` / `not r_bare`, not the printed name")
def c_ledger_arms():
    a = cov_arms()
    got = {k: a[k] for k in ("a static entry naming nothing is refused", "a static entry with no reason is refused")}
    assert all("in o_" in v for v in got.values()), f"arms refused by return value alone: {got}"
    return "each arm names it"


def d56(sc, tr, un=units):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        r = M.check({k: sc[k] for k in ("D5", "D6")}, tr, {}, un)
    return r, o.getvalue()


@unit("5eef6958cb")
def c_d5_line():
    sc, t = scopes(), set(tree())
    pin, pout, pmd = ".claude/workflows/zz-planted.js", ".claude/zz-planted.js", "dev/zz-planted.md"
    un = lambda dim, f: (1 if dim == "D5" else 0) if f in (pin, pout) else (0 if f == pmd else units(dim, f))
    total = lambda tr: sum(M.ledger_units("D5", sc["D5"], M.resolver(sc["D5"], tr)[1], un).values())
    assert total(t | {pin}) == total(t) + 1
    ro, o = d56(M.hermetic_caps(sc, t | {pout}, un), t | {pout}, un)
    assert not ro and f"classified in neither universe nor static: {pout}" in o, o
    assert any(M.match({pout}, d["universe"]) for k, d in sc.items() if not k.startswith("_"))
    rm, om = d56(sc, t | {pmd}, un)
    assert not rm and f"ok D5" in om and f"classified in neither universe nor static: {pmd}" in om, om
    return "workflow plant is a D5 unit; .claude/ and dev/ plants refused by name"


@unit("70bbaffaca")
def c_verdict_arms():
    sc, t = scopes(), set(tree())
    hs = {f: show(f) for f in t if f.startswith(M.HARNESS_DIR) and f.endswith((".py", ".mjs", ".js", ".sh"))}
    bs = {Path(f).stem: show(f) for f in t if f.startswith(M.BRIEF_DIR) and f.endswith(".md")}
    no = copy.deepcopy(sc)
    no["D10"]["universe"] = []
    planted = {M.HARNESS_DIR + "planted.py": "D15.md"}
    v = lambda s, h, b: M.verdict(s, t, {}, h, b, quiet=True, units=units)
    got = (v(sc, hs, bs), v(no, hs, bs), v(sc, {**hs, **planted}, {**bs, "D15": "x"}))
    assert got == (True, False, False), got
    return f"{got}"


@unit("5c10c972e4")
def c_default_run():
    (rc, out), (rc2, out2) = runs()["live"], runs()["nobp"]
    assert rc == 0 and " harness citations: " in out, (rc, out[-500:])
    assert rc2 == 1 and " harness citations: " in out2 and "in no universe and not excluded: blueprints/" in out2, (rc2, out2[-500:])
    assert "sys.exit(0 if ok else 1)" in ast.unparse(fn_ast(M.main))
    return f"rc {rc} live, {rc2} without the blueprints globs"


@unit("5259f99247")
def c_round1():
    rc, out = runs()["r1"]
    assert rc == 1 and "round1/EVALUATION.json is not in the tree" in out and runs()["live"][0] == 0, (rc, out[-500:])
    assert M.records(1)[1] not in tree()
    sc = scopes()
    recs = set(M.records(11)) | {f for f in tree() if f.startswith(M.YARDSTICK)}
    assert M.coverage(sc, set(tree()) | recs, quiet=True) == (True, [])
    ex = sc["_coverage_excluded"]
    new = {}
    for g, r in ex.items():
        if g.startswith("_"):
            new[g] = r
            continue
        for q in M.expand_braces(g):
            if not q.startswith(M.YARDSTICK):
                new[q] = r
    sc["_coverage_excluded"] = new
    got = M.coverage(sc, set(tree()) | recs, quiet=True)
    assert got == (False, sorted(recs)), got
    return f"--round 1 rc=1; {len(recs)} records refused without the exclusion"


@unit("c230a76902")
def c_round_ledger_run():
    rc, out = runs()["r11"]
    assert M.records(11)[1] in tree() and "LEDGER unread: no token ledger (--tokens)" in out, (rc, out[-700:])
    return "absent ledger printed unread (snapshot has no tags)"


@unit("4f32c4352a")
def c_cli_note():
    a, b = cli()
    assert (a.returncode, b.returncode) == (0, 1) and "UNMARKED C2" in b.stderr and "UNMARKED C3" in b.stderr and "UNMARKED" not in a.stderr
    arms = ast.unparse(fn_ast(M.main))
    assert "open_cards_cli()" in arms and "open_cards_cli" not in inspect.getsource(M.evaluation_self_test)
    return "rc 0/1 and stderr lines measured whole"


@lru_cache(None)
def ledger_arms():
    return M.ledger_round_self_test()


@unit("22808676b3")
def c_ledger_window():
    a = ledger_arms()
    assert a and all(a.values()), a
    src = inspect.getsource(M.ledger_round_self_test)
    assert "(9, 1767225600), (10, 1767398400)" in src and 'f"v{n}.0.0"' in src
    import datetime
    day = lambda s: datetime.datetime.fromtimestamp(s, datetime.timezone.utc).strftime("%F %T")
    assert (day(1767225600), day(1767398400)) == ("2026-01-01 00:00:00", "2026-01-03 00:00:00")
    return f"{len(a)} arms held on that window"


@unit("9cfdb96762")
def c_tag_fail():
    real = M.subprocess.run

    def run(cmd, *a, **k):
        if cmd[:1] == ["git"] and "tag" in cmd[3:4] and len(cmd) == 5:
            return subprocess.CompletedProcess(cmd, 1)
        return real(cmd, *a, **k)
    M.subprocess.run = run
    try:
        arms = M.ledger_round_self_test()
    finally:
        M.subprocess.run = real
    red = [k for k, v in arms.items() if not v]
    assert red, "no arm fails when the tags are not made"
    return f"{len(red)} of {len(arms)} arms fail without tags"


def unread(t, cls="cloud"):
    rows = [{"t": "1970-01-01T00:00:10Z", "seat_class": "local", "seat": "x"}, {"t": t, "seat_class": cls, "seat": "y"}]
    return M.ledger_unread(rows, 10, 20, ("local", "cloud"))


@unit("36c1bf519a")
def c_before():
    got = unread("1970-01-01T00:00:09Z")
    assert got == "seat classes with no row in the window: cloud", got
    return got


@unit("6364efce0e")
def c_after():
    got = unread("1970-01-01T00:00:20Z")
    assert got == "seat classes with no row in the window: cloud", got
    assert ledger_arms()["--round: a seat class whose only row falls at the window's end prints unread"]
    return got


@unit("27ceabe61f")
def c_first():
    got = unread("1970-01-01T00:00:10Z")
    assert got == "", got
    return "row at the first second counted"


@unit("a77c673a58")
def c_round_gaps():
    exists("tools/audit/seat/round_metrics.py")
    prev, path = M.records(11)
    seen, real = [], M.ledger_gaps
    import os
    with tempfile.TemporaryDirectory() as d:
        led = Path(d) / "scorecard" / "tokens.tsv"
        led.parent.mkdir()
        led.write_text("t\tseat_class\tseat\n")
        old = os.environ.get("HPO_STATE_DIR")
        os.environ["HPO_STATE_DIR"] = d
        o = io.StringIO()
        try:
            with contextlib.redirect_stdout(o):
                got = M.round_ledger_gaps(argparse.Namespace(round=11, tokens=None, repo=snapshot()[1]), lambda p: "{}", {path})
        finally:
            os.environ.pop("HPO_STATE_DIR") if old is None else os.environ.__setitem__("HPO_STATE_DIR", old)
    assert got == [] and "no tag v9.0.0 opens round 10" in o.getvalue(), (got, o.getvalue())
    assert "rm.round_window(Path(a.repo), a.round - 1" in inspect.getsource(M.round_ledger_gaps)
    return "default ledger read; no window printed unread, no gap"


@unit("54344ce6e8")
def c_found():
    a = ledger_arms()
    assert a["--round: an unkeyed seat row prints unread, and a keyed seat found is still refused"]
    src = inspect.getsource(M.round_ledger_gaps)
    assert src.index("why = ledger_unread") < src.index("return ledger_gaps(")
    return "unread ledger still refuses a found seat"


@unit("9cc7dc0cf3")
def c_unread():
    at = "1970-01-01T00:00:10Z"
    f = lambda cls, seat: M.ledger_unread([{"t": at, "seat_class": cls, "seat": seat}], 10, 20, (cls,))
    got = (f("local", "-"), f("orchestrator", "-"), f("local", "s"), M.ledger_unread([], 10, 20, ("local",)))
    assert got == ("1 seat row(s) with no seat key", "", "", "seat classes with no row in the window: local"), got
    assert "SEAT_CLASSES" in show("tools/audit/seat/round_metrics.py")
    return f"{got}"
