"""One executed check per comment and docstring unit of tools/merge/ledger_merge.py."""
import ast
import contextlib
import io
import inspect
import json
import os
import subprocess
import tempfile
from pathlib import Path

import ledger_merge as M

F = "tools/merge/ledger_merge.py"
ROOT = Path(M.ROOT)
CHECKS = {}
LM = M.LEDGERS
P = "custom_components/heatpump_optimizer/"


def unit(h, flags=(), why="", truth=""):
    def deco(fn):
        CHECKS[F + "#" + h] = {"check": fn, "flags": set(flags), "why": why}
        if truth:
            CHECKS[F + "#" + h]["truth"] = truth
        return fn
    return deco


def read(rel):
    return (ROOT / rel).read_text()


def load(rel):
    return M._load_arm(rel)


def d(v, i=1, **kw):
    kw.setdefault("sort_keys", False)
    return json.dumps(v, indent=i, **kw) + "\n"


def mt(b, o, t, numbers="sum", i=2, **kw):
    return json.loads(M.merge_text(d(b, i), d(o, i), d(t, i), numbers, **kw))


def m3(b, o, t, numbers="sum", **kw):
    return M.merge3(b, o, t, numbers=numbers, **kw)


def refused(fn):
    try:
        fn()
    except M.Refuse as e:
        return str(e)
    return None


def quiet(fn, *a, **kw):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = fn(*a, **kw)
    return rc, out.getvalue(), err.getvalue()


def drive(b, o, t, pathname):
    with tempfile.TemporaryDirectory() as td:
        ps = []
        for n, text in zip("OAB", (b, o, t)):
            p = os.path.join(td, n)
            Path(p).write_text(text)
            ps.append(p)
        rc, _, err = quiet(M.run_driver, *ps, "7", pathname)
        return rc, Path(ps[1]).read_text(), err


def git(repo, *a, check=True):
    env = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME="a", GIT_AUTHOR_EMAIL="a@b", GIT_COMMITTER_NAME="a",
               GIT_COMMITTER_EMAIL="a@b")
    return subprocess.run(["git", *a], cwd=repo, env=env, check=check,
                          capture_output=True, text=True)


def register_merge():
    """Two different `_rca` entries appended to the committed register."""
    base = read("dev/audit/config/bugclasses.json")
    sides = []
    for name in ("R-ours", "R-theirs"):
        v = json.loads(base)
        v["_rca"][name] = {"date": "2026-01-01", "status": "done"}
        sides.append(json.dumps(v, indent=2, ensure_ascii=False) + ("\n" if base.endswith("\n") else ""))
    return base, sides


def legacy_closures():
    b = {"closures": {"b": ["y"], "a": ["x"]}, "inert_reads": {}}
    o = {"closures": {"b": ["y"], "a": ["x", "c"]}, "inert_reads": {}}
    return b, o


@unit("a27df1efa0", truth=(
    "The committed bug-class register has no trailing newline (its writer, fold_ledger.py, adds none), so "
    "merge_text refuses it and two appended _rca entries do not merge; survivor_triage/killed_by/recorded are "
    "no longer in the ledgers named (dispositions are one file each under tests/mutation_ledger/, unrouted); "
    "a clean text merge of legacy "
    "closures.json is rewritten in sorted layout; --replay counts no tests/closures_recorded/ file."))
def _():
    bad = []
    for flag, fn in (("--install", "install"), ("--self-test", "self_test"),
                     ("--resolve", "resolve"), ("--replay", "replay")):
        assert flag in inspect.getsource(M.main) and callable(getattr(M, fn))
    assert mt({"a": 1}, {"a": 2}, {"a": 1}) == {"a": 2}
    assert mt({"a": "x"}, {"a": "y"}, {"a": "y"}) == {"a": "y"}
    rec = {"recorded": {"s": {"why": "a"}}}
    assert refused(lambda: mt(rec, {"recorded": {"s": {"why": "b"}}}, {"recorded": {"s": {"why": "c"}}}))
    at = lambda s: {"last_measured": {"full": {"at": s, "n": int(s)}}}
    assert mt(at("1"), at("3"), at("2")) == at("3")
    assert mt({"l": ["a", "b"]}, {"l": ["a", "c"]}, {"l": ["a", "b", "d"]})["l"] == ["a", "c", "d"]
    assert mt({"n": 10}, {"n": 12}, {"n": 15}) == {"n": 17}
    assert mt({"n": .3}, {"n": .35}, {"n": .4}) == {"n": .35}
    assert mt({"reason": "a."}, {"reason": "a. b."}, {"reason": "c."}) == {"reason": "c. b."}
    assert m3({"unpinned_sites": 3}, {"unpinned_sites": 2}, {}) == {}
    clean = drive(d({"k": 1}, 4), d({"k": 2}, 4), d({"k": 1}, 4), "tests/closures.json")
    assert clean[0] == 0
    assert (ROOT / "dev/governance/rules/claim-files.md").is_file()
    assert (ROOT / "dev/audit/rca/R9-RCA-bugclasses.md").is_file()
    # the register
    base, (o, t) = register_merge()
    rc, _text, err = drive(base, o, t, "dev/audit/config/bugclasses.json")
    if rc != 0:
        bad.append("real bugclasses.json: two _rca appends not merged")
    ledger = json.loads(read("tests/mutation_budgets.json"))
    for name in ("survivor_triage", "killed_by"):
        if name not in ledger:
            bad.append(f"{name} not in mutation_budgets.json")
    # "same bytes where the text merge resolved cleanly"
    lb, lo = legacy_closures()
    text = M.merge_text(d(lb), d(lo), d(lb), "max", layout=M.LAYOUT["tests/closures.json"])
    if text != d(lo):
        bad.append("clean one-sided legacy closures.json merge is re-sorted (bytes differ)")
    rec_file = "tests/closures_recorded/x.json"

    def fake(*a):
        if a[0] == "log":
            return subprocess.CompletedProcess(a, 0, "h p1 p2 Merge main\n", "")
        return subprocess.CompletedProcess(a, 1, f"t\n{rec_file}\n", "")
    _rc, out, _ = quiet(M.replay, "x", git=fake)
    if "closures_recorded" not in out:
        bad.append("--replay omits closures_recorded conflicts")
    assert not bad, "; ".join(bad)
    return "all clauses hold"


@unit("ce5102981d")
def _():
    tree = ast.parse(read("tools/release/stamp.py"))
    assert any(isinstance(n, ast.Assign) and n.targets[0].id == "REGISTER_DIR"
               and ast.unparse(n.value) == "ROOT / 'dev' / 'audit' / 'rounds' / 'round4' / 'D6'"
               for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name))
    import roster_lib
    for k in (("tools/release/stamp.py", "REGISTER_DIR"), (F, "D6_REGISTER")):
        assert k in roster_lib.ROUND_RECORDS
    assert (ROOT / M.D6_REGISTER).is_dir()
    return M.D6_REGISTER


@unit("0ac08a3d38", truth=(
    "For a 'refuse' path merge3 has no refusing branch for a bare number: it falls into the sum rule "
    "(1, 2, 3 -> 4). The value refuses only rewritten non-table records."))
def _():
    assert m3({"n": 1}, {"n": 2}, {"n": 3}, LM["tests/mutation_budgets.json"]) == {"n": 4}
    assert m3({"n": 1}, {"n": 2}, {"n": 3}, LM["tests/closures.json"]) == {"n": 3}
    assert LM["tests/case_closures.json"] == "table"
    rule = LM["dev/audit/config/bugclasses.json"]
    try:
        got = m3({"n": 1}, {"n": 2}, {"n": 3}, rule)
    except M.Refuse:
        return "number refused"
    assert False, f"{rule!r}: a number both sides changed merged to {got['n']}"


@unit("1ed9c811cf")
def _():
    t = json.loads(read("tests/case_closures.json"))
    e = next(iter(t["scripts"].values()))
    assert isinstance(t["files"], list)
    assert all(isinstance(i, int) for s in e["spans"].values() for i in s["files"])
    assert M._TABLE_ARMS["tests/case_closures.json"] == ("tests/case_select.py", "merge_tables")

    def side(files):
        return json.dumps({"version": 1, "recorded_at": "a", "files": files, "scripts": {"s": {
            "blob": "b", "header_hash": "h", "at": "", "header": [],
            "spans": {"x": {"hash": "1", "files": [0], "needs": [], "seconds": 1}}}}})
    out = json.loads(M._table_arm("tests/case_closures.json", side(["p"]), side(["q", "p"]), side(["p"])))
    used = [out["files"][i] for i in out["scripts"]["s"]["spans"]["x"]["files"]]
    assert used == ["q"], used
    return f"arm resolves indices to paths: {used}"


@unit("f6c69b4422")
def _():
    rows = json.loads(read(M.D6_REGISTER + "/claims.json"))
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    assert "claims.json" in read(M.D6_REGISTER + "/claims.py")
    for n in ("claims.json", "claims.md"):
        assert M._TABLE_ARMS[f"{M.D6_REGISTER}/{n}"][0] == "tools/merge/d6_register.py"
    counted = sum(any(c.isdigit() for c in r.get("result", "")) for r in rows)
    assert counted > 10
    return f"{len(rows)} rows, {counted} with numbers in result"


@unit("5d77ae7fd9")
def _():
    tree = ast.parse(read("tests/closure.py"))
    vals = {n.targets[0].id: n.value for n in tree.body
            if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)}
    rec = ast.literal_eval(vals["RECORDED_REL"])
    assert "RECORDED_REL" in ast.unparse(vals["UNIT_DIRS"])
    assert list(M.LEDGER_DIRS) == [rec]
    assert M.LEDGER_DIRS[rec] == LM["tests/closures.json"]
    f = next((ROOT / rec).rglob("*.json"))
    assert set(json.loads(f.read_text())) == {"seconds", "rc"}
    return f"{rec} -> {M.LEDGER_DIRS[rec]}"


@unit("2e9fc896a9")
def _():
    for dname in M.LEDGER_DIRS:
        pat = M._DIR_PATTERN.format(dname)
        assert f"{pat} merge={M.DRIVER_NAME}" in read(".gitattributes").splitlines()
    return pat


@unit("8a98b6b549")
def _():
    assert M.numbers_rule("tests/closures.json") == "max"
    assert M.numbers_rule("tests/closures_recorded/a/b.json") == "max"
    assert M.numbers_rule("dev/audit/config/bugclasses.json") == "refuse"
    assert M.numbers_rule("x.json") == "sum"
    return "LEDGERS, then LEDGER_DIRS, then sum"


@unit("70a714e606")
def _():
    old = M.merge3, M._table_arm
    seen = []
    try:
        M.merge3 = lambda *a, **k: (_ for _ in ()).throw(AssertionError("merge3 used"))
        M._table_arm = lambda p, *a: seen.append(p) or "x"
        for p in M._TABLE_ARMS:
            assert drive("1", "2", "3", p)[0] == 0
    finally:
        M.merge3, M._table_arm = old
    for rel, fn in M._TABLE_ARMS.values():
        assert callable(getattr(load(rel), fn))
    assert seen == list(M._TABLE_ARMS)
    return f"{len(seen)} paths routed to their arm"


@unit("001f082c8a")
def _():
    cl = load("tests/closure.py")
    v = {"closures": {"b": ["z", "y"], "a": ["x"]}, "inert_reads": {"a": ["n", "m"]}}
    w = json.loads(json.dumps(v))
    w["closures"]["a"] = ["x", "c"]
    lay = M.LAYOUT["tests/closures.json"]
    want = cl.canonical_text(w)
    legacy, sortd = d(v), cl.canonical_text(w)
    for o, t in ((d(w), legacy), (sortd, legacy), (legacy, sortd)):
        got = M.merge_text(legacy, o, t, "max", layout=lay)
        assert got == want, got
    return "legacy and sorted sides both written in the layout"


@unit("b10f2d9b6a")
def _():
    cl = load("tests/closure.py")
    assert cl.SECONDS_BAND == M.SECONDS_BAND
    assert cl.stable_seconds(100.0, 150.0) == 100.0 and cl.stable_seconds(100.0, 250.0) == 250.0
    assert m3({"seconds": 100.0}, {"seconds": 150.0}, {"seconds": 60.0}, "max") == {"seconds": 100.0}
    return f"SECONDS_BAND={M.SECONDS_BAND}"


@unit("91867643c5")
def _():
    src = read("tools/audit/fold_ledger.py")
    assert 'LEDGER = "dev/audit/config/bugclasses.json"' in src
    assert "json.dumps(led, indent=2, ensure_ascii=False)" in src
    assert M.RAW == {"dev/audit/config/bugclasses.json"}
    return "register writer uses ensure_ascii=False"


@unit("87934a6792")
def _():
    assert "unpinned_sites" not in json.loads(read("tests/mutation_budgets.json"))
    assert M.RETIRED == {"unpinned_sites"}
    assert m3({"unpinned_sites": 5}, {"unpinned_sites": 4}, {}) == {}
    assert m3({"unpinned_sites": 5}, {}, {"unpinned_sites": 4}) == {}
    return "deletion wins over a re-record, either side"


@unit("f42dd0321b")
def _():
    assert M.FORMATS == ({"indent": 1, "sort_keys": True}, {"indent": 1}, {"indent": 2})
    assert M._format(read("tests/mutation_budgets.json")) == {"indent": 2}
    assert M._format(read("tests/structure_budgets.json")) == {"indent": 1, "sort_keys": True}
    assert M._format(read("tests/closures.json"))["indent"] == 1
    four = d({"a": 1}, 4)
    assert M._format(four) is None
    assert refused(lambda: M.merge_text(four, four, four, "sum"))
    return "three shapes; indent 4 refused"


@unit("2e8054c6c5")
def _():
    msg = refused(lambda: m3({"a": True}, {"a": False}, {"a": None}))
    assert msg and msg.startswith("a:"), msg
    return msg


@unit("15ad33ec1c")
def _():
    assert M._LINE_KEY.match("a/b.py:10 GUARD_OFF")
    assert not M._LINE_KEY.match("a/b.py:f GUARD_OFF 1234abcd")
    assert "FILE:LINE KIND`: refused" in read("tests/mutation_table.py")
    return "line keys match, anchors do not"


@unit("e4a4bbcd1b", why="name, parameters and --is-ancestor b a state it")
def _():
    with tempfile.TemporaryDirectory() as td:
        git(td, "init", "-q")
        shas = []
        for m in ("1", "2"):
            git(td, "commit", "-q", "--allow-empty", "-m", m)
            shas.append(git(td, "rev-parse", "HEAD").stdout.strip())
        old, new = shas
        assert M._descends(new, old, td) and not M._descends(old, new, td)
    return "True only when b is an ancestor of a"


@unit("d5035d9721")
def _():
    k = M._key_order
    assert k({"z": 1, "a": 1, "m": 1}, {"z": 1, "n": 1, "a": 1}) == ["z", "n", "a", "m"]
    assert k({"a": 1, "c": 1}, {"b": 1, "d": 1}) == ["a", "b", "c", "d"]
    assert k({"z": 1, "a": 1}, {"n": 1, "z": 1}) == ["n", "z", "a"]
    return "predecessor placement; sorted when both sorted"


@unit("4f4277faea")
def _():
    v = {"old": "o"}
    for key in ("p/f.py:10 GUARD_OFF", "p/f.py:C.g GUARD_OFF 1234abcd#2"):
        assert M._site(key, v) == ("p/f.py", "GUARD_OFF", "o")
    assert M._site("p/f.py:10 GUARD_OFF", {}) is None and M._site("plain", v) is None
    rows = list((ROOT / "tests/mutation_ledger").rglob("*"))
    r = next(json.loads(p.read_text()) for p in rows if p.is_file() and p.read_text().startswith("{"))
    assert M._site(r["anchor"], r) == (r["anchor"].split(":")[0], r["anchor"].split(" ")[1], r["old"])
    return "both key shapes give (file, operator, old)"


def R(old="if x:", who="t"):
    return {"killed_by": who, "old": old}


A10, A12, A11 = "a.py:10 G", "a.py:12 G", "a.py:11 G"
FA, GA, HA = "a.py:f G 1111aaaa", "a.py:g G 1111aaaa", "a.py:h G 1111aaaa"


def rk(b, o, t):
    return M._rekey(b, o, t, [], "w")


def rows(b, o, t):
    return mt({"killed_by": b}, {"killed_by": o}, {"killed_by": t})["killed_by"]


@unit("42eb1506e0")
def _():
    assert [set(s) for s in rk({A10: R()}, {A12: R()}, {FA: R()})] == [{FA}] * 3
    assert [set(s) for s in rk({A10: R()}, {A12: R()}, {A11: R()})] == [{A11}] * 3
    assert [set(s) for s in rk({A10: R()}, {A12: R()}, {A10: R()})] == [{A12}] * 3
    for case in (({}, {FA: R()}, {GA: R()}), ({}, {A10: R()}, {A12: R()}),
                 ({FA: R()}, {GA: R()}, {HA: R()})):
        assert rk(*case) == case
    case = ({A10: R()}, {FA: R(), "b.py:1 G": {}}, {A10: R()})
    assert rk(*case) == case
    rep = ({A10: R(), A12: R()}, {A10: R(), A12: R()}, {FA: R(), GA: R()})
    assert rk(*rep) == rep
    y = R("if y:")
    col = ({A10: R(), A12: y}, {"a.py:k G 22": R(), A12: y}, {A10: R(), "a.py:k G 22": y})
    assert rk(*col) == col
    got = rows({A10: R()}, {A12: R(who="u"), "a.py:30 C": R("n")}, {FA: R()})
    assert got == {FA: R(who="u"), "a.py:30 C": R("n")}, got
    return "all stated cases hold"


@unit("47a1b3c559")
def _():
    rep = ({A10: R(), A12: R()}, {A10: R(), A12: R()}, {FA: R(), GA: R()})
    assert rk(*rep) == rep
    return "repeated identity keeps its keys"


@unit("81177ab0c1")
def _():
    assert [set(s) for s in rk({A10: R()}, {FA: R()}, {A12: R()})] == [{FA}] * 3
    return "anchor chosen over line keys"


@unit("877b1e92c7")
def _():
    assert set(rk({A10: R()}, {A12: R()}, {A11: R()})[0]) == {A11}
    assert set(rk({A10: R()}, {A12: R()}, {A10: R()})[0]) == {A12}
    return "theirs when moved, else ours"


@unit("c089e78c5b")
def _():
    assert m3([1], [1], [2]) == [2] and refused(lambda: m3([1], [2], [3]))
    return "three-way; raises Refuse"


@unit("67b2bed0b3")
def _():
    reg = json.loads(read("dev/audit/config/bugclasses.json"))
    c = reg["P1"]
    assert c["total"] == len(c["instances"]), (c["total"], len(c["instances"]))
    two = lambda *i: {"P1": {"total": len(i), "instances": list(i)}}
    assert refused(lambda: m3(two("a", "b"), two("a", "b", "c"), two("a", "b", "d"), "refuse"))
    tab = lambda **k: {"_rca": {n: {"s": s} for n, s in k.items()}}
    got = m3(tab(z="1"), tab(z="1", a="2"), tab(z="1", b="3"), "refuse")
    assert set(got["_rca"]) == {"z", "a", "b"}
    return "class record refused, table of records merged"


@unit("265549d31e", truth=(
    "tools/policy/budget_raise_gate.py compares max_survivor_fraction (MAX) between the merge base and the head "
    "of every *_budgets.json, so a gate does compare this cap with its base."))
def _():
    assert m3({"c": .2}, {"c": .3}, {"c": .4}) == {"c": .3}
    g = load("tools/policy/budget_raise_gate.py")
    old = {"max_survivor_fraction": {"full": 0.3}}
    new = {"max_survivor_fraction": {"full": 0.4}}
    fn = next(f for f in vars(g).values() if inspect.isfunction(f)
              and (f.__doc__ or "").startswith("Every raise in one budget file"))
    extra = len(inspect.signature(fn).parameters) - 3
    got = fn("tests/mutation_budgets.json", d(old), d(new), *[lambda *a: True] * extra)
    assert not got, f"a gate compares the cap with its base: {got}"
    return "no gate flags the raise"


@unit("5cb02e9753")
def _():
    assert m3({"reason": "a."}, {"reason": "a. o."}, {"reason": "T."}) == {"reason": "T. o."}
    assert m3({"reason": "a."}, {"reason": "T."}, {"reason": "a. t."}) == {"reason": "T. t."}
    return "other side's text plus the addition"


@unit("9592bcf666", flags={"C3"}, why="name _format and its loop over FORMATS state it")
def _():
    assert M._format(d({"a": 1}, 2)) == {"indent": 2}
    assert M._format("x") is None and M._format('{"a":1}') is None
    return "entry or None"


@unit("a3741c876f", truth=(
    "Only a file that is entirely raw or entirely escaped round-trips. A writer's file already holding an escaped "
    "non-ASCII character, plus one pasted raw, matches neither dump and is refused."))
def _():
    lf = lambda v: d(v, 2)
    base = {"a": "é", "b": 1}
    pure = json.dumps({"a": "é", "b": 2}, indent=2, ensure_ascii=False) + "\n"
    got = M.merge_text(lf(base), pure, lf(base), "sum")
    assert got == lf({"a": "é", "b": 2}), got
    mixed = lf({"a": "é", "c": "X", "b": 1}).replace('"X"', '"é"')
    why = refused(lambda: M.merge_text(lf(base), mixed, lf(base), "sum"))
    assert not why, f"one pasted raw character beside an escaped one is refused: {why}"
    return "written back escaped"


@unit("dd578b229b")
def _():
    lay = ("closures",)
    b, o = legacy_closures()
    got = M.merge_text(d(b), d(o), d(b, sort_keys=True), "max", layout=lay)
    assert got == json.dumps({"closures": {"a": ["c", "x"], "b": ["y"]}, "inert_reads": {}},
                             indent=1, sort_keys=True) + "\n", got
    assert refused(lambda: M.merge_text(d(b), d(o, 4), d(b), "max", layout=lay))
    return "merged text in layout, Refuse otherwise"


@unit("85871af220", flags={"C3"}, why="_load_arm(rel) with spec_from_file_location under ROOT states it")
def _():
    m = M._load_arm("tools/merge/d6_register.py")
    assert Path(m.__file__) == ROOT / "tools/merge/d6_register.py"
    return "loaded by path"


@unit("95d00fc6db")
def _():
    for p in M._TABLE_ARMS:
        assert refused(lambda: M._table_arm(p, "{", "{", "{")), p
    return "every arm failure raised as Refuse"


@unit("aabe98b653")
def _():
    b = d({f"k{i}": i for i in range(12)}, 4)
    rc, text, err = drive(b, b.replace('"k0": 0', '"k0": 9'), b, "tests/case_closures.json")
    assert rc == 0 and "text merge" in err and '"k0": 9' in text, err
    return "failed arm falls back to the text merge"


@unit("7990658f4e")
def _():
    rc, text, _ = drive(d({"a": 1}, 2), d({"a": 2}, 2), d({"a": 1}, 2), "tests/mutation_budgets.json")
    assert rc == 0 and json.loads(text) == {"a": 2}
    x = lambda v: d({"a": v}, 2)
    rc, text, _ = drive(x("1"), x("2"), x("3"), "tests/mutation_budgets.json")
    assert rc == 1 and "<<<<<<<" in text and ">>>>>>>" in text
    return "resolved into ours, or markers and rc 1"


@unit("dc366f0a42")
def _():
    w = {f"k{i}": i for i in range(12)}
    rc, text, _ = drive(d(w, 4), d(dict(w, k0=9), 4), d(dict(w, k11=9), 4), "tests/closures.json")
    assert rc == 0 and json.loads(text) == dict(w, k0=9, k11=9)
    return "refused, then clean text merge kept"


@unit("197203c8cc")
def _():
    base = {"closures": {"a": ["x"]}, "inert_reads": {}}
    with tempfile.TemporaryDirectory() as td:
        git(td, "init", "-q", "-b", "main")
        p = Path(td, "tests/closures.json")
        p.parent.mkdir()

        def commit(v):
            p.write_text(json.dumps(v, indent=1, sort_keys=True) + "\n")
            git(td, "add", "-A")
            git(td, "commit", "-qm", "c")
        commit(base)
        git(td, "checkout", "-qb", "fix")
        commit({"closures": {"a": ["x", "o"]}, "inert_reads": {}})
        git(td, "checkout", "-q", "main")
        commit({"closures": {"a": ["x", "t"]}, "inert_reads": {}})
        git(td, "checkout", "-q", "fix")
        assert git(td, "merge", "main", check=False).returncode != 0
        assert quiet(M.resolve, "tests/closures.json", repo=td)[0] == 0
        assert json.loads(p.read_text())["closures"]["a"] == ["o", "t", "x"]
        assert git(td, "diff", "--name-only", "--diff-filter=U").stdout == ""
        assert git(td, "diff", "--cached", "--name-only").stdout.strip() == "tests/closures.json"
        rc, _, err = quiet(M.resolve, "tests/closures.json", repo=td)
        assert rc == 1 and "no conflict" in err
    return "conflict finished and staged; no-conflict path refused"


@unit("9504c4cfe2", flags={"C3"}, why="name gitattributes_error and its return strings state it")
def _():
    assert M.gitattributes_error() is None
    assert "tests/closures.json" in M.gitattributes_error(text="")
    return "None or the reason"


@unit("712b53e67b", flags={"C3"}, why="install(repo) sets git config keys and reads them back")
def _():
    with tempfile.TemporaryDirectory() as td:
        git(td, "init", "-q")
        assert M.install(td) == "installed" and M.install(td) == "already-installed"
        assert "--merge %O %A %B" in git(td, "config", "merge.ledgermerge.driver").stdout
    return "installed, then already-installed"


@unit("b56f03850b")
def _():
    r = lambda s: {"seconds": s, "rc": 0}
    b = {"recorded": {"a": r(1.0)}, "closures": {"a": ["x"], "b": ["y"]}}
    o = {"recorded": {"a": r(21.1)}, "closures": {"a": ["w", "x"], "b": ["y"]}}
    t = {"recorded": {"a": r(27.2)}, "closures": {"a": ["x"], "b": ["y", "z"]}}
    got = mt(b, o, t, "max", i=1)
    assert got == {"recorded": {"a": r(27.2)}, "closures": {"a": ["w", "x"], "b": ["y", "z"]}}, got
    return "that shape merges"


@unit("e397b597ae")
def _():
    f = lambda s: {"seconds": s}
    assert m3(f(200.0), f(180.0), f(230.0), "max") == f(200.0)
    assert m3(f(200.0), f(180.0), f(450.0), "max") == f(450.0)
    b, o = legacy_closures()
    got = M.merge_text(d(b), d(o), d(b), "max", layout=("closures",))
    assert got == d(json.loads(got), sort_keys=True) and list(json.loads(got)["closures"]) == ["a", "b"]
    return "2x band and sorted layout"


@unit("6157b8fd9c")
def _():
    p = "tests/closures_recorded/tests/a.py.json"
    assert p not in LM and M.numbers_rule(p) == "max" == LM["tests/closures.json"]
    assert list((ROOT / "tests/closures_recorded").rglob("*.json"))
    return "max by directory"


@unit("2b74628f21")
def _():
    v = {"closures": {"b": ["y"], "a": ["x"]}}
    why = refused(lambda: M.merge_text(d(v), d(v), d(v, sort_keys=True), "max"))
    assert why and "format" in why, why
    got = M.merge_text(d(v), d(v), d(v, sort_keys=True), "max", layout=("closures",))
    assert list(json.loads(got)["closures"]) == ["a", "b"]
    return "without layout refuses; with it merges"


@unit("bd0b2a4c23", truth=(
    "Only the counts a side moved differ: in the fixture below dead_methods is 0 on all three sides. "
    "Counts both sides moved do take base plus both deltas."))
def _():
    assert m3({"n": 9150}, {"n": 9170}, {"n": 9050}) == {"n": 9070}
    fn = next(n for n in ast.walk(ast.parse(read(F))) if isinstance(n, ast.FunctionDef) and n.name == "self_test")
    env = {}
    for n in fn.body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("sb", "so", "st"):
            if n.targets[0].id not in env:
                env[n.targets[0].id] = eval(ast.unparse(n.value), {}, dict(env))
    same = [k for k in env["sb"] if env["so"][k] == env["st"][k]]
    assert not same, f"'every count and recorded_at differ' but {same} is equal on both sides"
    return "every key differs"


@unit("fe20e3ee04")
def _():
    lm = lambda at: {"full": {"at": at}}
    b = {"survivor_triage": {"k1": {}}, "last_measured": lm("1")}
    o = {"survivor_triage": {"k1": {}, "k0": {}}, "last_measured": lm("3")}
    t = {"survivor_triage": {"k1": {}, "k2": {}}, "last_measured": lm("2")}
    got = mt(b, o, t)
    assert set(got["survivor_triage"]) == {"k0", "k1", "k2"} and got["last_measured"] == lm("3")
    return "disjoint rows land; later measurement wins"


@unit("868210b2e0")
def _():
    s = lambda v: d(v)
    b, o, t = {"z": 1, "a": 1}, {"z": 1, "a": 1, "m": 1}, {"z": 1, "n": 1, "a": 1}
    got = list(json.loads(M.merge_text(s(b), s(o), s(t), "sum")))
    assert got == ["z", "n", "a", "m"], got
    return str(got)


@unit("a4ae1638e7")
def _():
    got = m3({"f": .3}, {"f": .35}, {"f": .4})["f"]
    assert got == .35, got
    return "0.35"


@unit("67e4bbbfdf")
def _():
    b = {A10: R(), "a.py:20 C": R("n = 1")}
    o = {A12: R(), "a.py:22 C": R("n = 1", "u"), "a.py:30 D": R("return y")}
    t = {FA: R(), "a.py:g C 2222bbbb": R("n = 1")}
    got = rows(b, o, t)
    assert got == {FA: R(), "a.py:g C 2222bbbb": R("n = 1", "u"), "a.py:30 D": R("return y")}, got
    return "3 rows, edit on main's key"


@unit("1b2b6a6706")
def _():
    got = rows({A10: R()}, {A12: R()}, {A10: R()})
    assert set(got) == {A12}, got
    return "branch key kept"


@unit("a892b56d3e")
def _():
    got = mt({"unpinned_sites": 3725, "reason": "base."},
             {"unpinned_sites": 3724, "reason": "base. more"}, {"reason": "anchored."})
    assert got == {"reason": "anchored. more"}, got
    return "count dropped, addition appended"


@unit("de567ac487")
def _():
    for o, t in ((FA, A11), (A11, FA)):
        got = rows({A10: R()}, {o: R()}, {t: R()})
        assert set(got) == {FA}, got
    return "anchor wins from either side"


@unit("8ab5bea752", truth=(
    "A line-shift change is also a re-key: a base row whose line key moved (line form to line form) is aligned "
    "onto the moved key."))
def _():
    assert len(rows({}, {FA: R()}, {GA: R()})) == 2
    out = rk({A10: R()}, {A12: R()}, {A10: R()})
    assert set(out[0]) == {A10}, f"same key form, yet base key {A10} renamed to {set(out[0])}"
    return "only form changes rename"


@unit("ab98043dd0")
def _():
    x, y = R("if x:"), R("if y:")
    got = rows({A10: x, A12: y}, {A12: x, A10: y}, {A10: x, A12: y, "a.py:30 C": R("n")})
    assert got == {A12: x, A10: y, "a.py:30 C": R("n")}, got
    return "swap kept, addition landed"


@unit("613bf5bc24")
def _():
    u = "unpinned_sites"
    assert mt({u: 10}, {u: 8}, {u: 11}) == {u: 9}
    assert m3({u: 10}, {}, {u: 11}) == {}
    return "dropped on deletion, else counted"


@unit("c0cc88a50c")
def _():
    rn = R("return None")
    got = rows({"a.py:1 G": rn, "a.py:2 G": rn, A10: R()}, {"a.py:1 G": rn, "a.py:2 G": rn, A10: R(who="u")},
               {FA: rn, GA: rn, "a.py:k G 22": R()})
    assert got == {FA: rn, GA: rn, "a.py:k G 22": R(who="u")}, got
    return "other rows aligned"


@unit("302ca14307")
def _():
    got = rows({A10: R()}, {A12: R(who="u")}, {A11: R()})
    assert got == {A11: R(who="u")}, got
    return "one row under theirs' key"


@unit("0deca7eb06")
def _():
    y, k = R("if y:"), "a.py:k G 22"
    case = ({A10: R(), A12: y}, {k: R(), A12: y}, {A10: R(), k: y})
    assert rk(*case) == case
    assert refused(lambda: rows(*case))
    return "pass abandoned; merge refuses"


@unit("92ca12c4f4")
def _():
    row = lambda **k: {"survivor_triage": {"k1": k}} if k else {"survivor_triage": {}}
    b, o, t = row(v="e"), row(v="e", r="1"), row(v="k")
    for case in ((b, o, t), (b, row(), o), (b, o, row())):
        assert refused(lambda: mt(*case))
    assert refused(lambda: M.merge_text(d(b), d(o, 4), d(b), "sum"))
    assert refused(lambda: M.merge_text(d(b), "<<<<<<< o\n", d(b), "sum"))
    return "listed refusals raise"


@unit("18c2990e7e")
def _():
    rc, text, _ = drive(d({"a": 1}, 2), d({"a": 2}, 2), d({"a": 1, "b": 1}, 2), "tests/mutation_budgets.json")
    assert rc == 0 and json.loads(text) == {"a": 2, "b": 1}
    return "files in, %A written"


@unit("976a7755e7")
def _():
    w = {f"k{i}": i for i in range(12)}
    rc, text, err = drive(d(w, 4), d(dict(w, k0=9), 4), d(dict(w, k11=9), 4), "tests/closures.json")
    assert rc == 0 and "text merge" in err and json.loads(text) == dict(w, k0=9, k11=9), err
    return "clean text merge stands"


@unit("c93b1770b0")
def _():
    rw = lambda n: json.dumps([{"id": "C32", "result": f"n={n}"}, {"id": "C33", "result": "x"}], indent=1)
    with tempfile.TemporaryDirectory() as td:
        for n, v in (("O", 98), ("A", 99), ("B", 101)):
            Path(td, n).write_text(rw(v))
        assert git(td, "merge-file", "A", "O", "B", check=False).returncode > 0
    rc, text, _ = drive(rw(98), rw(99), rw(101), f"{M.D6_REGISTER}/claims.json")
    assert rc == 0 and text == rw(101)
    return "line merge conflicts; arm takes incoming row"


@unit("0516270cb3", truth=(
    "On the committed register the driver refuses: the file has no trailing newline (fold_ledger.py writes none), "
    "_format requires one, so two appended _rca entries fall to the text merge and conflict. Only the "
    "newline-terminated fixture merges."))
def _():
    base, (o, t) = register_merge()
    rc, text, err = drive(base, o, t, "dev/audit/config/bugclasses.json")
    assert rc == 0, "committed register: " + err.strip().splitlines()[0]
    assert {"R-ours", "R-theirs"} <= set(json.loads(text)["_rca"])
    return "both land"


@unit("c3e5c8f6e1")
def _():
    assert "__main__" not in read("tools/merge/d6_register.py")
    assert 'load_arm("tools/merge/d6_register.py").self_test()' in read(F)
    assert "tools/merge/ledger_merge.py --self-test" in read(".github/workflows/governance.yml")
    assert "_lm.self_test()" in read("tests/entities.py")
    assert quiet(load("tools/merge/d6_register.py").self_test)[0] == 0
    return "run through ledger_merge self_test"


def replay_calls(rcode=0, subjects="h p1 p2 Merge main\nq a b Merge pull request #1\n"):
    calls = []

    def fake(*a):
        if a[0] == "log":
            return subprocess.CompletedProcess(a, 0, subjects, "")
        calls.append(a)
        return subprocess.CompletedProcess(a, rcode, "t\ntests/closures_recorded/x.json\ntests/closures.json\n", "")
    rc, out, _ = quiet(M.replay, "x", git=fake)
    return rc, out, calls


@unit("9c634c81ba", truth=(
    "Counts only the files listed in LEDGERS: a conflict in a routed tests/closures_recorded/ file is not counted."))
def _():
    rc, out, calls = replay_calls()
    assert rc == 0 and "1 branch-side merges" in out
    assert [c[0] for c in calls] == ["--attr-source=p1", "--attr-source=HEAD"]
    for code in (2, 128, 129):
        r = replay_calls(code)
        assert r[0] == 2 and "conflicts" not in r[1]
    assert "closures_recorded" in out, "a tests/closures_recorded/ ledger conflict is not counted"
    return "all ledger conflicts counted"


@unit("821e933eb7", truth=(
    "The first parent of any merge made since the routing landed carries the same ledgermerge lines as this tree, "
    "so the 'without' column also runs the driver for it."))
def _():
    calls = replay_calls()[2]
    assert [c[0] for c in calls] == ["--attr-source=p1", "--attr-source=HEAD"]
    routed = M.gitattributes_error(text=read(".gitattributes")) is None
    assert not routed, "a first parent holding this tree's .gitattributes routes every ledger here"
    return "first parent routes none"
