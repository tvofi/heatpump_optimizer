"""Executed checks: tools/audit/carry_audit.py, units below line 748."""
import ast
import contextlib
import inspect
import io
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import carry_audit as M
import roster_lib as R

ROOT = Path.cwd()
F = "tools/audit/carry_audit.py"
SRC = (ROOT / F).read_text()
CHECKS = {}


def reg(h, truth="", flags=(), why=""):
    def deco(fn):
        CHECKS[F + "#" + h] = {"check": fn, "flags": set(flags), "why": why}
        if truth:
            CHECKS[F + "#" + h]["truth"] = truth
        return fn
    return deco


def noclaim(h, reason):
    CHECKS[F + "#" + h] = {"noclaim": reason, "flags": set(), "why": ""}


for _h in ("f6f66ceda3", "ec5dd017ff", "fcc99b02e0", "1d762dbeb9", "660701d96e"):
    noclaim(_h, "section banner")
noclaim("d23e6647e6", "noqa pragma")
noclaim("25d30ad796", "noqa pragma")
noclaim("69ee6d9dd1", "mutation anchor tag")
noclaim("1a31ae531f", "label of the block under it")


def gr(name, stage="not-started", **kw):
    return dict({"group": name, "resume": {"stage": stage}}, **kw)


ROSTER = {"groups": [gr("R10-LIVE", issues=[100], files=["a"]), gr("R10-OVER", "done", issues=[200]),
                     gr("R10-PR", "in-progress"), gr("R10-CONS", after=["R10-PR"])]}
D = M.Dests(ROSTER, {300})
HEAD = "## Head\n\nabc\n\n"


def rows(body, comments=(), d=D):
    return M.audit(body, list(comments), d)["rows"]


def verdict(rest, word="merge"):
    return [{"id": 1, "body": f"Fix review: {word} {'d' * 40}\n\n{rest}"}]


def flagged(text, v=True, word="merge"):
    text = f"Fix review: {word} {'d' * 40}\n\n{text}" if v else text
    return [(x["why"]) for x in M.items(text, v) if x["flagged"]]


def cli(argv, **patch):
    real = {k: getattr(M, k) for k in patch}
    for k, v in patch.items():
        setattr(M, k, v)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            rc = M.main(argv)
    finally:
        for k, v in real.items():
            setattr(M, k, v)
    return rc, buf.getvalue()


def tmpfile(td, name, text):
    p = Path(td, name)
    p.write_text(text)
    return str(p)


def self_test_ast():
    return next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "_self_test")


def nested(name, env):
    fn = next(n for n in ast.walk(self_test_ast()) if isinstance(n, ast.FunctionDef) and n.name == name)
    exec(compile(ast.Module([fn], []), F, "exec"), env)
    return env[name]


def assigned(name):
    return next(n.value for n in ast.walk(self_test_ast()) if isinstance(n, ast.Assign)
                and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)


def self_test_checks(start, end=None):
    lines = SRC.split("\n")
    a = next(i for i, l in enumerate(lines, 1) if start in l)
    b = next((i for i, l in enumerate(lines, 1) if i > a and end in l), 10 ** 6) if end else 10 ** 6
    out = [n for n in ast.walk(self_test_ast()) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "check"
           and a < n.lineno < b]
    return sorted(out, key=lambda n: n.lineno)


# ---------------------------------------------------------------- folds
UNCLOSED = "Closes #7\n\n```\nFold (a): built\n"


@reg("6a68c8b887", truth="an answer inside an unclosed code fence still counts (only paired fences are stripped)")
def c_folddoc():
    text = lambda n: "Fold (a): x\n" if n == 7 else None
    p, n = M.fold_problems("Closes #7\n", text)
    assert len(p) == 1 and "(a)" in p[0] and n == []
    assert M.fold_problems("Closes #7\n\nsee Fold (a): built\n", text)[0], "inline answer counted"
    assert M.fold_problems("Closes #7\n\n```\nFold (a): built\n```\n", text)[0]
    nf, nn = M.fold_problems("Closes #8\n", text)
    assert nf == [] and len(nn) == 1
    assert M.fold_problems("Closes #7\n\nFold (a): Carry: R10-OVER\n", text, D)[0]
    got = M.fold_problems(UNCLOSED, text)[0]
    assert got, "doc: answered on a line outside fences; an unclosed-fence answer is accepted: problems == []"
    return str(got)


@reg("f117f0d6fa", truth="an unclosed ``` fence (or unclosed <!--) is not stripped, so the answer in it counts")
def c_fence():
    text = lambda n: "Fold (a): x\n"
    for body in ("```\nFold (a): built\n```", "~~~\nFold (a): built\n~~~", "<!--\nFold (a): built\n-->"):
        assert M.fold_problems("Closes #7\n\n" + body + "\n", text)[0], body
    assert M.fold_problems(UNCLOSED, text)[0], "an unclosed fence renders as code, yet its answer counts"
    return "stripped"


@reg("ac9c1730ae")
def c_issue_text():
    real = M.gh_json
    M.gh_json = lambda p, paginate=False: ([{"author_association": "OWNER", "body": "own"},
                                            {"author_association": "MEMBER", "body": "other"}]
                                           if p.endswith("/comments") else {"body": "BODY"})
    try:
        got = M.gh_issue_text("o/r")(9)
        def boom(*a, **k):
            raise SystemExit("gh")
        M.gh_json = boom
        none = M.gh_issue_text("o/r")(9)
    finally:
        M.gh_json = real
    assert got == "BODY\nown" and none is None, (got, none)
    return repr(got)


@reg("3d319063d6")
def c_folds_rc():
    def run(body, data):
        with tempfile.TemporaryDirectory() as td:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = M.folds_rc(body, "o/r", tmpfile(td, "f.json", json.dumps(data)))
        return rc, buf.getvalue()
    rc, out = run("Closes #7\n", {"7": "Fold (a): x"})
    assert rc == 1 and "FOLD-UNANSWERED" in out
    assert run("Closes #7\n\nFold (a): built\n", {"7": "Fold (a): x"}) == (0, "")
    real = M.gh_issue_text
    M.gh_issue_text = lambda repo: (lambda n: "Fold (b): y")
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            assert M.folds_rc("Closes #7\n", "o/r", None) == 1
    finally:
        M.gh_issue_text = real
    return "rc 1 unanswered, 0 answered, gh without file"


@reg("7efc93e1ca")
def c_issue_reader():
    with tempfile.TemporaryDirectory() as td:
        r = M.issue_reader("o/r", tmpfile(td, "s.json", '{"1": "open", "2": "closed"}'))
        assert (r(1), r(2), r(3)) == ("open", "closed", None)
        for bad in (tmpfile(td, "b.json", "{"), tmpfile(td, "l.json", "[]"), td + "/none"):
            try:
                M.issue_reader("o/r", bad)
                raise AssertionError("no ValueError for " + bad)
            except ValueError:
                pass
    calls, real = [], M.gh_json
    M.gh_json = lambda p, paginate=False: calls.append(p) or {"state": "open"}
    try:
        r = M.issue_reader("o/r")
        assert (r(5), r(5)) == ("open", "open") and calls == ["repos/o/r/issues/5"], calls
    finally:
        M.gh_json = real
    return "file states; ValueError; one cached gh read"


# ---------------------------------------------------------------- reads
def git_repo(td, refs):
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_init
    env = throwaway_git_init(td, "-q")

    def git(*a):
        return subprocess.run(["git", "-C", str(td), "-c", "commit.gpgsign=false", *a], env=env,
                              capture_output=True, text=True, check=True).stdout
    rp = Path(td, R.ROSTERS_DIR, "wave-r10-groups.json")
    rp.parent.mkdir(parents=True, exist_ok=True)
    for name, data in refs:
        rp.write_text(json.dumps(data))
        git("add", "-A")
        git("commit", "-qm", name, "--allow-empty")
        git("update-ref", name, "HEAD")
    return git, rp


@reg("e6dffe932c", truth="with the round branch absent in the clone, roster_lib.reader_ref answers origin/main, "
     "main's copy (roster_lib.default_roster_ref)")
def c_sweep_ref():
    assert M.sweep_ref(ROOT, "x/y") == "x/y"
    with tempfile.TemporaryDirectory() as td:
        git_repo(td, [("refs/remotes/origin/main", ROSTER)])
        with contextlib.redirect_stderr(io.StringIO()) as err:
            got = M.sweep_ref(Path(td), None)
    assert got != R.MAIN_REF, f"doc: never main's copy; sweep_ref gives {got} when the round ref is absent"
    return got


@reg("fe54ae8ab3", truth="a group (or brief key) absent from the later ref reports no lost brief: "
     "the brief test needs other.get('brief') is not None")
def c_drift():
    a = {"groups": [{"group": "G1-A", "brief": "BRIEF", "carry": ["c1"]}]}
    def drift(b):
        real = R.show_roster
        R.show_roster = lambda repo, ref, path=None: a if ref == "a" else b
        try:
            return M.roster_drift(ROOT, ["a", "b"])
        finally:
            R.show_roster = real
    assert len(drift({"groups": [{"group": "G1-A", "brief": "other", "carry": []}]})) == 2
    got = drift({"groups": []})
    assert any("brief" in x for x in got), f"doc: a brief the first holds and a later lacks; group dropped gives {got}"
    return str(got)


@reg("521c09acda")
def c_ledger_key():
    assert M.ledger_unrouted("REVIEWERS OWED: #7.\nQUEUED: x\nOWED: y\n") == []
    assert len(M.ledger_unrouted("LESSON: x\nFINDING: y\n")) == 2
    return "OWED/QUEUED not read"


@reg("06ca93c69d")
def c_ledger():
    got = M.ledger_unrouted("FINDING: a\nLESSON: b. Carry: R10-LIVE\nx LESSON: c\n")
    assert [g.split(":")[0] for g in got] == ["LEDGER-UNROUTED l1", "LEDGER-UNROUTED l3"], got
    return str(len(got))


@reg("855918eb49", truth="prepr.sh's carry_line fixture copies carry_audit.py with roster_lib.py and "
     "topic_grammar.py (tools/pr/prepr.sh:4262)")
def c_log():
    sys.path.insert(0, str(ROOT / "tools/policy"))
    import budget_raise_gate as G
    assert M.log_issues() == frozenset(G.RECORD_ISSUES) and 201 in G.RECORD_ISSUES and len(G.RECORD_ISSUES) > 1
    top = [n for n in ast.parse(SRC).body if isinstance(n, ast.ImportFrom) and n.module == "budget_raise_gate"]
    assert not top
    users = {f.name for f in ast.parse(SRC).body if isinstance(f, ast.FunctionDef) for n in ast.walk(f)
             if isinstance(n, ast.Name) and n.id == "log_issues"}
    assert users == {"roster_report", "_self_test"}, users
    assert "'tools/policy/*.py'" in (ROOT / ".github/workflows/pr-contract.yml").read_text()
    cp = next(l for l in (ROOT / "tools/pr/prepr.sh").read_text().split("\n")
              if "cp " in l and "tools/audit/carry_audit.py" in l and "TOP" in l)
    got = sorted(set(re.findall(r"tools/audit/seat/(\w+\.py)", cp)))
    assert got == ["roster_lib.py"], f"doc: with roster_lib.py alone; the fixture copies {got}"
    return str(got)


@reg("1cda22dd38")
def c_open():
    got = M.open_issue_numbers('[1, {"number": 2}, {"number": 3, "pull_request": {}}]')
    assert got == {1, 2}, got
    return str(got)


@reg("d010a2fd8d")
def c_report():
    ro = {"groups": [gr("R1-D", "done", issues=[5], carry=["owed", "p [implemented: 0123abcd]"]),
                     gr("R1-L", issues=[6], carry=["live"])]}
    got = M.roster_report(ro, {}, {5, 6, 7, *M.log_issues()})
    assert [x.split(" ")[0] + " " + x.split(" ")[1] for x in got] == [
        "STRANDED R1-D", "ISSUE-STRANDED #5", "ISSUE-UNLISTED #7"], got
    assert [x for x in M.roster_report(ro, {}, None) if x.startswith("ISSUE")] == []
    assert len(M.roster_report(ro, {"R1-D": frozenset({"owed"})}, None)) == 0
    return str(len(got))


@reg("2565f8c976", truth="no own.py exists anywhere in the tree")
def c_corpus():
    ro = {"groups": [{"group": "R1-A", "brief": "b", "carry": ["c"], "architect_note": "n", "resume": {},
                      "findings": ["f"], "files": ["x"]}]}
    real = R.load_roster_file
    R.load_roster_file = lambda p: ro
    try:
        with tempfile.TemporaryDirectory() as td:
            tmpfile(td, "O1-a.md", "o")
            led = tmpfile(td, "ledger", "l")
            names = [n for n, _ in M.owner_corpus(ROOT, None, td, led)]
    finally:
        R.load_roster_file = real
    want = {f"roster:R1-A.{k}" for k in ("brief", "carry", "architect_note", "resume", "findings", "files")}
    want |= {"brief:O1-a.md", "ledger"}
    want |= {"carryfile:" + p.name for p in (ROOT / M.CARRIES_DIR).glob("carry-*.json")}
    assert want <= set(names), want - set(names)
    assert list(ROOT.rglob("own.py")), "doc names `own.py`; no such file in the tree"
    return str(len(names))


# ---------------------------------------------------------------- the CLI
def check_main(body, folds=None, extra=()):
    calls = []
    with tempfile.TemporaryDirectory() as td:
        args = ["check", "--body", tmpfile(td, "b.md", body), *extra]
        if folds is not None:
            args += ["--issue-folds-file", tmpfile(td, "f.json", json.dumps(folds))]
        def load(*a, **k):
            calls.append(k)
            return M.Dests(ROSTER, set(), pr_group=None)
        rc, out = cli(args, load_dests=load)
    return rc, out, calls


@reg("93a04ad75b")
def c_cli_fold():
    rc, out, calls = check_main("Closes #7\n\nFold (a): Carry: R10-NOPE\n", {"7": "Fold (a): x"})
    assert rc == 1 and "R10-NOPE is not a group" in out and len(calls) == 1, (rc, out)
    return "rc 1"


@reg("5331b65da9")
def c_noroute():
    rc, out, calls = check_main("just text\n")
    assert rc == 0 and calls == [] and "0 finding item(s)" in out, (rc, calls)
    return "roster not read"


@reg("f48d724dbc")
def c_rc():
    with tempfile.TemporaryDirectory() as td:
        ok = tmpfile(td, "ok.md", "text\n")
        miss = tmpfile(td, "m.md", "## Forward-carry\n\n- x. Carry: R10-LIVE\n")
        a = cli(["landed", "--body", ok], load_dests=lambda *a, **k: D)
        b = cli(["landed", "--body", miss], load_dests=lambda *a, **k: D)
        def boom(*a, **k):
            raise R.RosterNotFound("none")
        c = cli(["landed", "--body", ok], load_dests=boom)
    assert (a[0], b[0], c[0]) == (0, 1, 3) and "CARRY-MISSING" in b[1], (a, b, c)
    return "0/1/3"


# ---------------------------------------------------------------- self-test comments
@reg("e502cbf43c")
def c_badrow():
    fn = nested("bad_msg", {})
    assert fn({"rows": [], "b": 1}) == ""
    assert fn({"rows": [{"status": "routed", "bad": []}, {"status": "bad", "bad": ["m"]}], "b": 1}) == "m"
    src = ast.unparse(self_test_ast())
    assert not re.search(r"\['rows'\]\[0\]\['(bad|status)'\]", src)
    return "status-selected"


@reg("5857f953ac")
def c_firstid():
    got = nested("first_id", {})({"rows": []})
    assert got == "-", got
    return got


@reg("b6a9803e9d", truth="wave-r11-groups.json holds 38 group ids with a lower-case letter, not 44+")
def c_lower():
    assert M.GROUP_TOK.match("R10-SEAM-low-case")
    names = [g["group"] for g in json.loads((ROOT / R.ROSTERS_DIR / "wave-r11-groups.json").read_text())["groups"]]
    n = sum(bool(re.search("[a-z]", x)) for x in names)
    assert n >= 44, f"doc: 44+ lower-case group ids of round 11; the tree's roster holds {n}"
    return str(n)


@reg("f958c39644")
def c_grammar():
    p = M.fold_problems("Closes #7\n", lambda n: "Fold (q): ask\n")[0]
    assert len(p) == 1 and "(q)" in p[0]
    assert M.fold_problems("Closes #7\n\nFold (q): built\n", lambda n: "Fold (q): ask\n")[0] == []
    return p[0]


@reg("cd91510206")
def c_spell():
    sps = ("**Fold (a)**: x", "Fold (A): x", "**Fold (a):** x", "- Fold (a): x", "* Fold (a): x", "+ Fold (a): x",
           "**Fold (a), added 2026-10-04 (owner)**: x", "Fold (a): x")
    for sp in sps:
        p = M.fold_problems("Closes #7\n", lambda n: sp + "\n")[0]
        assert len(p) == 1 and "(a)" in p[0], (sp, p)
    return str(len(sps))


@reg("ae7e519d18")
def c_fold_dest():
    t = lambda n: "Fold (a): x\n"
    b = "Closes #7\n\nFold (a): Carry: R10-OVER\n"
    assert M.fold_problems(b, t)[0] == [] and len(M.fold_problems(b, t, D)[0]) == 1
    return "refused with roster only"


@reg("125b4bf883")
def c_owner_only():
    c_issue_text()
    return "body + OWNER comments"


@reg("069653c118")
def c_closing():
    jq = next(l for l in (ROOT / "tools/pr/prepr.sh").read_text().split("\n") if l.startswith("INTENDED_JQ="))
    pat = re.search(r'match\("(.*?)"; "gi"\)', jq).group(1).replace("\\\\", "\\").replace("([0-9]+)", r"(\d+)")
    assert pat == M.CLOSES.pattern, (pat, M.CLOSES.pattern)
    kw = [w + " #7" for w in "close closes closed fix fixes fixed resolve resolves resolved".split()]
    shapes = ["closes: #7", "Fixes https://github.com/o/r/issues/7", "Fixes o/r#7", "Fixes GH-7"]
    assert all(M.CLOSES.findall(x) == ["7"] for x in kw + shapes)
    forms = next(ast.literal_eval(n.iter) for n in ast.walk(self_test_ast()) if isinstance(n, ast.For)
                 and isinstance(n.target, ast.Name) and n.target.id == "form")
    assert {f.split()[0].lower().rstrip(":") for f in forms} == {k.split()[0] for k in kw}
    assert any("issues/7" in f for f in forms) and any("o/r#7" in f for f in forms) and any("GH-7" in f for f in forms)
    return "same regex; 9 keywords, 4 shapes"


@reg("8f15b8993e")
def c_closed():
    d = M.Dests({"groups": [gr("R1-PR"), gr("R1-GONE", "done"), gr("R1-ABS", "absorbed"),
                            gr("R1-C", after=["R1-PR"]), gr("R1-N")]}, set(), pr_group="R1-PR")
    for g in ("R1-GONE", "R1-ABS"):
        ok, why = d.check(g)
        assert not ok and why.endswith("valid targets: R1-C (live, after R1-PR)"), why
    return why


@reg("dd83d5fa28")
def c_sink():
    d = M.Dests({"groups": [gr("R1-CO", "carries-open"), gr("R1-RF", "refused"), gr("R1-RT", "refuted"),
                            gr("R1-SK", files=[], brief="b"), gr("R1-W", files=["a"]),
                            gr("R1-SK2", files=[], issues=[4])]}, set())
    for g in ("R1-CO", "R1-RF", "R1-RT", "R1-SK"):
        ok, why = d.check(g)
        assert not ok and "live group owning the seam" in why and "keeps the fix" in why, (g, why)
    assert d.check("R1-W")[0] and d.check("R1-SK2")[0]
    return "4 refused"


@reg("d330dc78ab")
def c_issue_sink():
    ro = {"groups": [gr("R1-CO", "carries-open", issues=[900, 905, 906, 903]), gr("R1-RT", "refuted", issues=[901]),
                     gr("R1-W", issues=[903])]}
    with tempfile.TemporaryDirectory() as td:
        tmpfile(td, "O1-x-906.md", "b")
        d = M.Dests(ro, {905}, td)
        got = [d.check(f"#{n}")[0] for n in (900, 901, 903, 905, 906)]
    assert got == [False, False, True, True, True] and d.owns(900) and d.owns(901), got
    return str(got)


@reg("ddc51b4782")
def c_wiring():
    y = (ROOT / ".github/workflows/pr-contract.yml").read_text()
    assert 'python3 -I tools/audit/carry_audit.py check --body /tmp/pr-body.md --branch "$HEAD_REF"' in y
    return "pr-contract runs check --body"


@reg("db6b114e61")
def c_branch():
    d = M.Dests(ROSTER, set())
    with tempfile.TemporaryDirectory() as td:
        b = tmpfile(td, "b.md", "## Friction\n\n- a: x: y. Carry: R10-OVER\n")
        cli(["check", "--body", b, "--branch", "fix/r10-pr"], load_dests=lambda *a, **k: d)
        assert d.pr_group == "R10-PR", d.pr_group
        out = cli(["check", "--body", b, "--branch", "fix/r10-live"], load_dests=lambda *a, **k: d)[1]
    assert d.pr_group == "R10-PR" and "after R10-PR" in out, "a second call keeps the first group"
    return "set from --branch; sticks on a reused object"


@reg("8085c6c7ab")
def c_feed():
    body = "Closes #7\n\nFold (a): Carry: R10-NOPE\n"
    rc, out, calls = check_main(body, {"7": "Fold (a): x"})
    assert rc == 1 and "FOLD-UNANSWERED" in out and len(calls) == 1
    assert check_main("Closes #7\n", {"7": "x"})[2] == [], "guard: no fold line, no read"
    return "dests reach folds_rc"


@reg("e1041ab54b")
def c_pr():
    rc, out = cli(["pr", "7"], read_pr=lambda n, r, d: ("Closes #7\n\nFold (a): Carry: R10-NOPE\n", []),
                  load_dests=lambda *a, **k: D, gh_issue_state=lambda r: (lambda n: "open"),
                  gh_issue_text=lambda r: (lambda n: "Fold (a): x\n"))
    assert rc == 1 and "R10-NOPE is not a group" in out, out
    return "rc 1"


@reg("a1e07dbea7")
def c_orphan():
    g = {"group": "R1-A", "issues": [1, 2]}
    after = M.Dests({"groups": [dict(g, resume={"stage": "done"}), gr("R1-B", issues=[2])]}, set(),
                    issue_state=lambda n: "open")
    assert M.orphaned(after, g) == [1] and not after.owns(1)
    for f in ("roster_sync.py", "roster_edit.py"):
        assert "orphaned(" in (ROOT / "tools/audit/seat" / f).read_text(), f
    return "[1]"


@reg("7455681309")
def c_roundref():
    rnd = {"groups": ROSTER["groups"] + [gr("R10-BRANCH")]}
    with tempfile.TemporaryDirectory() as td:
        git_repo(td, [("refs/remotes/origin/handoff/audit-r10-roster", rnd), ("refs/remotes/origin/main", ROSTER)])
        with contextlib.redirect_stdout(io.StringIO()):
            d = M.load_dests(Path(td))
    ok, note = d.check("R10-BRANCH")
    assert ok and "audit-r10-roster" in note and "R10-BRANCH" not in d.groups, note
    return note


@reg("b45a7f5340")
def c_oneway():
    sys.path.insert(0, str(ROOT / "tests"))
    import throwaway_git as T
    lines = []
    for top in ("tools", "tests", ".claude", "dev/audit/harnesses"):
        for p in (ROOT / top).rglob("*"):
            rel = str(p.relative_to(ROOT))
            if p.is_file() and T.scope(rel):
                lines += [(rel, i, t) for i, t in enumerate(p.read_text(errors="replace").split("\n"), 1)
                          if re.search("init|clone", t, re.I)]
    bad = T.classify(lines)[0]
    assert not bad, bad[:3]
    return "0 raw init/clone sites"


def pr_repo(td):
    git, rp = git_repo(td, [("refs/remotes/origin/main", ROSTER)])
    main = git("symbolic-ref", "--short", "HEAD").strip()
    return git, rp, main


@reg("6ff2d2c9df")
def c_p43():
    with tempfile.TemporaryDirectory() as td:
        git, rp, main = pr_repo(td)
        git("checkout", "-q", "-b", "prc")
        Path(td, M.CARRIES_DIR).mkdir(parents=True)
        Path(td, M.CARRIES_DIR, "carry-777.json").write_text('{"issue": 777}')
        git("add", "-A")
        git("commit", "-qm", "c")
        git("checkout", "-q", main)
        a = M.load_dests(Path(td), "origin/main").check("#777")[0]
        b = M.load_dests(Path(td), "origin/main", extra_ref="prc").check("#777")[0]
    assert (a, b) == (False, True)
    q = (ROOT / "tools/audit/seat/queue_pre_flight.py").read_text()
    assert "extra_ref=head" in q
    return "routes with extra_ref"


@reg("3022555f9f")
def c_two_sites():
    main = next(n for n in ast.parse(SRC).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    check = next(n for n in ast.walk(main) if isinstance(n, ast.If) and ast.unparse(n.test) == "a.cmd == 'check'")
    calls = [n for s in check.body for n in ast.walk(s) if isinstance(n, ast.Call)
             and getattr(n.func, "id", "") == "load_dests"]
    kw = [{k.arg: ast.unparse(k.value) for k in c.keywords}.get("extra_ref") for c in calls]
    assert kw == ["a.extra_ref", "a.extra_ref"], kw
    return "2 of 2"


@reg("5006261b37")
def c_p319():
    rnd = {"groups": ROSTER["groups"] + [gr("R10-BRANCH")]}
    with tempfile.TemporaryDirectory() as td:
        git_repo(td, [("refs/remotes/origin/handoff/audit-r10-roster", rnd), ("refs/remotes/origin/main", ROSTER)])
        ok = M.load_dests(Path(td), "origin/main").check("R10-BRANCH")[0]
    assert ok
    assert '"origin/main", issue_state' in (ROOT / "tools/audit/seat/queue_pre_flight.py").read_text()
    return "routes"


@reg("a409521748")
def c_bodypatch():
    s = (ROOT / "tools/audit/seat/body_patch.sh").read_text()
    assert 'RR=(--roster-ref "origin/$b")' in s
    with tempfile.TemporaryDirectory() as td:
        git, rp, _ = pr_repo(td)
        rp.write_text(json.dumps({"groups": ROSTER["groups"] + [gr("R10-WT")]}))
        a = M.load_dests(Path(td), "origin/main").check("R10-WT")[0]
        with contextlib.redirect_stdout(io.StringIO()):
            b = M.load_dests(Path(td)).check("R10-WT")[0]
    assert (a, b) == (False, True), (a, b)
    return "ref read, not tree"


def stale_repo(td):
    git, rp, main = pr_repo(td)
    rp.write_text(json.dumps({"groups": ROSTER["groups"] + [gr("R10-MAINONLY")]}))
    git("commit", "-qam", "m")
    git("update-ref", "refs/remotes/origin/main", "HEAD")
    git("reset", "-q", "--hard", "HEAD~1")
    return git, rp, main


@reg("48234b2b46")
def c_p98():
    with tempfile.TemporaryDirectory() as td:
        stale_repo(td)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            d = M.load_dests(Path(td))
    assert d.check("R10-MAINONLY")[0] and "stale tree" in out.getvalue()
    return "main's roster"


@reg("c9967539d2", truth="a refusal returns None, and run(..., d=None) then raises AttributeError in audit(): "
     "the self-test crashes")
def c_refusal_none():
    real = M.load_dests

    def load(*a, **k):
        if inspect.stack()[1].function == "dests_out":
            raise R.RosterNotFound("planted")
        return real(*a, **k)
    M.load_dests = load
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            M._self_test()
    except Exception as e:
        raise AssertionError(f"doc: never a crash; a planted refusal crashes the self-test: {type(e).__name__}: {e}")
    finally:
        M.load_dests = real
    return "no crash"


@reg("a49c6df512")
def c_shallow():
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_clone
    with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as out:
        git, rp, main = pr_repo(td)
        rp.write_text(json.dumps({"groups": ROSTER["groups"] + [gr("R10-PRONLY")]}))
        git("commit", "-qam", "pr")
        git("branch", "mainline", "refs/remotes/origin/main")
        shal = Path(out, "s")
        env = throwaway_git_clone(Path(td).as_uri(), shal, "-q", "--depth", "1", "--single-branch", "--branch", main)
        g = lambda *a: subprocess.run(["git", "-C", str(shal), *a], env=env, capture_output=True)
        g("fetch", "-q", "--depth", "1", "origin", "+refs/heads/mainline:refs/remotes/origin/main")
        rc = g("merge-base", "--is-ancestor", "origin/main", "HEAD").returncode
        with contextlib.redirect_stdout(io.StringIO()) as o:
            d = M.load_dests(shal)
    assert rc == 1 and d.check("R10-PRONLY")[0] and "stale" not in o.getvalue(), rc
    return f"rc {rc}, keeps tree"


@reg("030b522529")
def c_nomain():
    with tempfile.TemporaryDirectory() as td:
        git, rp, _ = pr_repo(td)
        git("update-ref", "-d", "refs/remotes/origin/main")
        rc = R.git_in(td)(["merge-base", "--is-ancestor", R.MAIN_REF, "HEAD"])[0]
        with contextlib.redirect_stdout(io.StringIO()) as o:
            d = M.load_dests(Path(td))
    assert rc == 128 and o.getvalue() == "" and d.check("R10-LIVE")[0], (rc, o.getvalue())
    return "rc 128, silent"


# ---------------------------------------------------------------- the item grammar
@reg("1dd77c0c5d")
def c_owed():
    p = "**Roster carry.** Carry 1: **not done in this pull request.** Folded.\n"
    got = rows(HEAD + p)
    assert [x["why"] for x in got] == ["owed carry"] and got[0]["status"] == "unrouted", got
    assert rows(HEAD + p.rstrip() + " Carry: R10-LIVE\n")[0]["status"] == "routed"
    return "owed carry"


@reg("cda85bc369", truth="the harness lists mutants as (name, old, new); it names no grammar row and no "
     "row-to-mutant mapping")
def c_rows():
    h = (ROOT / "dev/audit/harnesses/r10_carry_parser_mutants.py").read_text()
    names = [e.elts[0].value for e in assigned("grammar").elts]
    hit = [n for n in names if n in h]
    assert hit, f"doc: the harness names the mutant each row kills; none of {len(names)} row names appears in it"
    return str(len(hit))


@reg("3427b7a39d")
def c_pairs():
    loop = next(n for n in ast.walk(self_test_ast()) if isinstance(n, ast.For)
                and getattr(n.iter, "id", "") == "item_grammar")
    s = ast.unparse(loop)
    assert "sorted(((x['why'], x['status'])" in s and "got == sorted(want)" in s, s
    return "sorted (why, status)"


@reg("444cfbe347")
def c_words():
    h = (ROOT / "dev/audit/harnesses/r10_carry_parser_mutants.py").read_text()
    assert "One mutant per alternative" in (ast.get_docstring(next(
        n for n in ast.parse(h).body if isinstance(n, ast.FunctionDef) and n.name == "alternatives")) or "")
    src = SRC[SRC.index("item_grammar = ["):].lower()
    for w in ("residual", "distinct finding", "not fixed here", "known-open", "follow-up", "non-blocking",
              "not blocking", "caveat", "observation", "deferred", "advisory", "minor", "out of scope",
              "not a block", "neither blocks", "does not block", "not owed here", "owed to the record",
              "secondary note", "owed", "instrument findings", "co-authored-by", "bus:", "evidence:", "result"):
        assert w in src, w
    return "each word has a row"


@reg("fe4f190d38", truth="under `## Evidence` a defect handed on with no lead and no Carry: is no finding "
     "(only structure is read)")
def c_evidence():
    assert flagged("## Evidence\n\n- composed-proof is queued and does not block.\n") == []
    got = flagged("## Evidence\n\n- A defect in x is left for a later part, not blocking.\n")
    assert got, "doc: a defect handed on still is a finding; items() flags none"
    return str(got)


@reg("5c5368333d")
def c_p308():
    s = "- A defect in y is handed on, not blocking.\n"
    assert flagged("## Findings\n\n" + s) == ["non-blocking"] and flagged("## Evidence\n\n" + s) == []
    assert flagged("## Evidence\n\n- Follow-up: y.\n") == ["lead"]
    return "Findings/lead read, Evidence structure"


@reg("2818f5cf00", truth="there is no not-required-check carve-out: under ## Findings the check's own clause "
     "is flagged non-blocking too")
def c_carve():
    for v in ("composed-proof is not a required check and a minor defect stays, not blocking.",):
        assert flagged("## Findings\n\n- " + v + "\n") == ["non-blocking"]
    got = flagged("## Findings\n\n- nightly-status is not a required check, and it is not blocking.\n")
    assert got == [], f"doc: the carve-out frees the check's own clause; under ## Findings items() gives {got}"
    return str(got)


@reg("dbc1f8cdbb")
def c_field():
    fx = json.loads((ROOT / "dev/audit/harnesses/r10_carry_field_verdicts.json").read_text())["items"]
    for i, x in fx.items():
        got = flagged(f"## {x['section']}\n\n{x['text']}\n", word=x["verdict"])
        assert got == [], (i, got)
    prs = [x["pr"] for x in fx.values()]
    assert 3005 in prs and 3013 in prs and sum(x["pr"] == 2683 for x in fx.values()) == 4
    assert any(x["pr"] == 2955 and x["text"].startswith("None.") for x in fx.values())
    return f"{len(fx)} items, none flagged"


@reg("009dbe4335")
def c_p314():
    s = "- the diff does not block the lane.\n"
    for h in ("Summary", "Verified", "Open residuals"):
        assert flagged(f"## {h}\n\n{s}") == [], h
    assert flagged("## Findings\n\n" + s) == ["non-blocking"]
    return "structural outside findings"


@reg("454a2630e1")
def c_p329():
    a = "- x needs tvofi's approving review at merge. It does not block on it."
    assert flagged("## Findings\n\n" + a + "\n") == []
    assert flagged("## Findings\n\n" + a + " It does not block.\n") == ["non-blocking"]
    return "freed"


@reg("3c62927dd2")
def c_lead_end():
    t = "## Notes\n\nNeither blocks, but:\n\n- s1.\n\n## Checklist\n\n- the brief.\n"
    got = flagged(t, word="blocked")
    assert got == ["under lead"], got
    return str(got)


@reg("80cc581b7c")
def c_supersede():
    vc = verdict("## Findings\n\n- a minor nit. Carry: R10-OVER\n\n- a minor other. Carry: R10-OVER\n")
    iid = [x["id"] for x in M.items(vc[0]["body"], True) if x["flagged"]][0]
    got = rows(f"## Forward-carry\n\n- Carry: R10-LIVE (item {iid}, supersedes R10-OVER)\n", vc)
    st = [r["status"] for r in got if r["where"].startswith("review")]
    assert st == ["routed", "bad"], st
    return str(st)


@reg("660e81bde8")
def c_suprows():
    fn = next(n for n in ast.walk(self_test_ast()) if isinstance(n, ast.FunctionDef) and n.name == "sup_rows")
    d = fn.body[-1].value.args[1]
    keys = {k.value for k in d.keys}
    used = set(re.findall(r'\br\["(\w+)"\]', SRC[SRC.index('r = sup_rows("R10-OVER"'):SRC.index("# CARRY 0 / P310")]))
    assert used <= keys, (used, keys)
    return str(sorted(keys))


@reg("6b8e2d90b7", truth="landed() accepts the item id in the group's brief as well as in its carries")
def c_landed():
    body = "## Forward-carry\n\n- a seam. Carry: R1-A\n"
    iid = rows(body)[0]["id"]
    d = M.Dests({"groups": [gr("R1-A", brief=f"(items {iid})", carry=[])]}, set())
    got = M.landed(body, d)
    assert len(got) == 1, f"doc: the GROUP carry holds id or source; id in the brief alone gives {len(got)} missing"
    return str(got)


@reg("e7b5db0e5c")
def c_lid():
    expr = ast.Expression(assigned("lid"))
    got = eval(compile(expr, F, "eval"), {"items": lambda *a: [], "lb": "x"})
    assert got == "", got
    return repr(got)


@reg("1aa9790317")
def c_own():
    d = M.Dests({"groups": [gr("R1-A", carry=["c0"])]}, set())
    sts = []
    got = M.landed("## Forward-carry\n\n- Carry 0: built. Carry: R1-A\n", d, "#9 r1-a", sts)
    assert got == [] and len(sts) == 1, (got, sts)
    assert len(M.landed("## Forward-carry\n\n- Carry 1: built. Carry: R1-A\n", d, "#9 r1-a")) == 1
    return "status line"


@reg("8cb0da1e3e")
def c_arm():
    ro = {"groups": [gr("R1-D", "done", carry=["owed"], issues=[5])]}
    got = M.roster_report(ro, {}, {5, 201, 8})
    assert [x.split()[0] for x in got] == ["STRANDED", "ISSUE-STRANDED", "ISSUE-UNLISTED"], got
    assert not any("#201" in x for x in got)
    main = inspect.getsource(M.main)
    arm = main[main.index('if a.cmd == "roster":'):main.index('if a.cmd == "owners":')]
    for n in ("load_roster_file", "read_legacy", "open_issue_numbers", "roster_report"):
        assert n in arm, n
    assert "gh_" not in arm
    return "3 lines, no #201"


@reg("83821a9f5e")
def c_p5():
    names = [ast.unparse(c.args[0]) for c in self_test_checks("# R10-CARRY-AUDIT-P5 (carries")]
    for k in (r"carry 0\b", r"carry 1\b", r"carry 2\b", r"carry 3\b"):
        assert any(re.search(k, n) and "null control" in n for n in names), k
    return "carries 0-3 arms have null controls"


@reg("7e32402058", truth="the round-3 pins carry no labelled null control (e.g. deferred under ## Residuals "
     "and under ## Open residuals have none beside them)")
def c_round3():
    names = [ast.unparse(c.args[0]) for c in self_test_checks("# R10-CARRY-AUDIT-P5 round 3", "# the spelling corpus")]
    n = sum("null control" in x for x in names)
    assert n, f"doc: one pin per condition, each beside its null control; 0 of {len(names)} checks is one"
    return str(n)


@reg("a39799bd3a")
def c_bulletline():
    got = M.items("## Friction\n\nseam.\n\n - store too. Carry: R10-LIVE\n", False)
    assert [x["kind"] for x in got] == ["para", "bullet"], got
    return "bullet starts own item"


@reg("d7110f616a")
def c_corpus_spell():
    dsp, ctx = ast.literal_eval(assigned("dsp")), ast.literal_eval(assigned("ctx"))
    for d in dsp:
        for c in ctx:
            got = rows(HEAD, verdict("## Evidence\n\n- " + c.format(m=f"Carry: {d}") + "\n"))
            assert len(got) == 1, (d, c, len(got))
    assert any("a=" in c for c in ctx) and any("](https" in d for d in dsp)
    return f"{len(dsp) * len(ctx)} flagged"


@reg("d0b62af8e0")
def c_wide():
    wide = eval(compile(ast.Expression(assigned("wide")), F, "eval"))
    short = M.CODE_SPAN.sub(" ", wide)
    at = M.CARRY.search(wide).start()
    assert any(a <= at < b for a, b in (m.span() for m in M.QUOTED_PHRASE.finditer(short))), "shifted span misses"
    assert M.carry_dests(wide) == ["R10-LIVE"]
    return "a shifted span covers it; blanking keeps length"


@reg("e2c83f5eb1")
def c_entries():
    sec = "- a.md: cost: x\n  b.sh: stale: y\n  - c: unclear: z\n\td/e#f: cost: w\n  `g`: cost: v\n"
    js = ("import {frictionEntries} from './tools/policy/policy_lint.mjs';"
          f"console.log(frictionEntries({json.dumps(sec)}).length)")
    r = subprocess.run(["node", "--input-type=module", "-e", js], capture_output=True, text=True, cwd=ROOT)
    n = int(r.stdout.strip().split()[-1])
    got = [x for x in M.items("## Friction\n\n" + sec, False) if x["flagged"]]
    assert n == 5 and len(got) == n, (n, len(got))
    return f"{n} entries, {len(got)} items"


@reg("c602ef2883")
def c_four():
    n = len(self_test_checks("read these four survive", 'print(f"carry_audit self-test'))
    assert n == 4 and (ROOT / "dev/audit/harnesses/r10_carry_parser_mutants.py").is_file(), n
    return "4 checks"
