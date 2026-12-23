"""D5-s5 checks for the comment and docstring units of tools/audit/seat/mutant_run.py.

Each check drives the tool's functions (or the tool as a subprocess) on planted input in temporary directories.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *

import ast, contextlib, functools, io, json, os, re, shutil, signal, subprocess, tempfile, time

sys.dont_write_bytecode = True
import mutant_run as mr  # noqa: E402

TOOL = SEAT / "mutant_run.py"
SRC = TOOL.read_text(encoding="utf-8")
P = "tools/audit/seat/mutant_run.py#"
PY = sys.executable
GENV = dict(GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
            GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")


def R(uid, what, truth="", criterion="C1"):
    def deco(fn):
        row(P + uid, fn, what, truth=truth, criterion=criterion)
        return fn
    return deco


def tmp():
    return Path(tempfile.mkdtemp(prefix="d5d-"))


def sh(cwd, *a, **env):
    return subprocess.run(list(a), cwd=str(cwd), capture_output=True, text=True, env={**os.environ, **GENV, **env})


def put(d, files):
    for rel, body in files.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(body)


def repo(base, head=None, guard=False):
    d = tmp()
    sh(d, "git", "init", "-q", "-b", "main")
    if guard:
        put(d, {"custom_components/heatpump_optimizer/manifest.json": "{}\n",
                "dev/audit/harnesses/mutant_guard.py": text("dev/audit/harnesses/mutant_guard.py")})
    put(d, base)
    sh(d, "git", "add", "-A")
    sh(d, "git", "commit", "-q", "--allow-empty", "-m", "base")
    if head is not None:
        put(d, head)
        sh(d, "git", "add", "-A")
        sh(d, "git", "commit", "-q", "-m", "head")
    return d


def drawn(base, head, rng="HEAD~1...HEAD"):
    d = repo(base, head)
    return mr.diff_mutants(d, rng, d)


def quiet(fn, *a, **k):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = fn(*a, **k)
    return rc, out.getvalue(), err.getvalue()


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    try:
        return Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


@contextlib.contextmanager
def cap(n):
    old, mr.FORKCAP[0] = mr.FORKCAP[0], n
    try:
        yield
    finally:
        mr.FORKCAP[0] = old


@contextlib.contextmanager
def procfs(path):
    with mr._Procfs(path):
        yield


def chain_script(d):
    (d / "chain.sh").write_text('n=$1; [ "$n" -le 0 ] && exit 0; sleep 0.02; sh "$0" $((n - 1))\n')
    return d / "chain.sh"


def fn_node(name):
    return next(n for n in ast.walk(ast.parse(SRC)) if isinstance(n, ast.FunctionDef) and n.name == name)


# --- module docstring -------------------------------------------------------
@R("a3df702656", "runs spec mode on a red command, mutate_line on elif and a float, --diff listing on string-only, "
   "spacing-only and renamed-file edits",
   truth="a red NULL prints UNMEASURED NULL (KILLED NULL is never printed); `elif c:` becomes `elif False:`; a non-zero "
   "float is doubled (2.5 to 5.0); LINE_REVERT is drawn for a spacing-only change and not for a same-length string "
   "change; a renamed-and-edited file is not mutated (--diff-filter=AM with rename detection)")
def _module():
    d = repo({"a.py": "x = 1\n"})
    ws = mr.Workspace(d, ["a.py"], False)
    try:
        _rc, out, _ = quiet(mr.run_spec, [], [PY, "-c", "raise SystemExit(1)"], ws, mr.Bound([], d, 20))
    finally:
        ws.close()
    elif_new = [n for o, n in mr.mutate_line("    elif a:") if o == "GUARD_OFF"]
    flt = [n for o, n in mr.mutate_line("x = 2.5") if o == "CONST_SWAP"]
    rev = lambda a, b: sum(m[2] == "LINE_REVERT" for m in drawn({"a.py": a}, {"a.py": b}))
    spacing, string = rev("x=1\n", "x = 1\n"), rev('MODE = "auto"\n', 'MODE = "full"\n')
    body = "".join(f"v{i} = {i}\n" for i in range(30))
    d = repo({"old.py": body})
    sh(d, "git", "mv", "old.py", "new.py")
    put(d, {"new.py": body + "added = 1\n"})
    sh(d, "git", "add", "-A")
    sh(d, "git", "commit", "-q", "-m", "rename")
    renamed = len(mr.diff_mutants(d, "HEAD~1...HEAD", d))
    ok = ("KILLED NULL" in out and elif_new == ["    if False:"] and flt == ["x = 3.5"]
          and spacing == 0 and string == 1 and renamed > 0)
    return ok, (f"red null={out.split(chr(10))[0]!r}; elif->{elif_new}; 2.5->{flt}; spacing reverts={spacing}; "
                f"string-change reverts={string}; renamed-file mutants={renamed}")


# --- function docstrings ----------------------------------------------------
@R("eb45ced8f7", "calls _subreaper(1) and restores; orphans a grandchild and reads its ppid; fakes a libc without prctl")
def _subreap():
    prev = mr._subreaper(1)
    try:
        p = subprocess.run(["sh", "-c", "sleep 5 >/dev/null 2>&1 & echo $!"], capture_output=True, text=True)
        kid = int(p.stdout)
        ppid = int(Path(f"/proc/{kid}/stat").read_text().rsplit(")", 1)[1].split()[1])
        os.kill(kid, 9)
        os.waitpid(kid, 0)
        now = mr._subreaper(1)
    finally:
        mr._subreaper(max(prev, 0))
    old = mr.ctypes.CDLL
    mr.ctypes.CDLL = lambda *a, **k: object()
    try:
        none = mr._subreaper(1)
    finally:
        mr.ctypes.CDLL = old
    return prev >= 0 and now == 1 and ppid == os.getpid() and none == -1, f"prev={prev} now={now} orphan ppid is self={ppid == os.getpid()} no prctl={none}"


@R("9ba5423b2d", "_ptable() with /proc and with a missing procfs root (ps), comparing this process's row; getsid stubbed to refuse")
def _pt():
    mine = lambda: next(r for r in mr._ptable() if r[0] == os.getpid())
    a = mine()
    with procfs(tmp() / "none"):
        b = mine()
        old = os.getsid
        os.getsid = lambda pid: (_ for _ in ()).throw(PermissionError())
        try:
            c = mine()
        finally:
            os.getsid = old
    ok = len(a) == 5 and a[2:] == (os.getppid(), os.getpgrp(), os.getsid(0)) and b[2:] == a[2:] and c[4] is None
    return ok, f"procfs={a[2:]} ps={b[2:]} refused session={c[4]}"


@R("6167ae8c3b", "_carries on a marked child, an unmarked one, a missing pid and a missing procfs root")
def _car():
    p = subprocess.Popen(["sleep", "5"], env=dict(os.environ, D5D="1"))
    try:
        time.sleep(0.05)
        got = [mr._carries(p.pid, b"D5D=1"), mr._carries(p.pid, b"D5D=2"), mr._carries(2 ** 30, b"D5D=1")]
        with procfs(tmp() / "none"):
            got.append(mr._carries(p.pid, b"D5D=1"))
    finally:
        p.kill()
        p.wait()
    return got == [True, False, False, False], str(got)


@R("ce3f598732", "family() on a session member, a setsid+clean-env child found only by root, the same child in skip, and a zombie")
def _fam():
    prev = mr._subreaper(1)
    lead = subprocess.Popen(["sleep", "20"], start_new_session=True)
    esc = subprocess.Popen(["sleep", "20"], start_new_session=True, env={})
    dead = subprocess.Popen(["true"], start_new_session=True)
    try:
        mr._zombie(dead.pid)
        me = os.getpid()
        by_sid = mr.family(lead.pid, "tok")
        by_root = mr.family(lead.pid, "tok", root=me)
        skipped = mr.family(lead.pid, "tok", skip=frozenset({esc.pid}), root=me)
    finally:
        for p in (lead, esc, dead):
            p.kill()
            p.wait()
        mr._subreaper(max(prev, 0))
    ok = (lead.pid in by_sid and esc.pid not in by_sid and esc.pid in by_root and esc.pid not in skipped
          and dead.pid not in by_root)
    return ok, f"session finds lead only={esc.pid not in by_sid}; root finds escaped={esc.pid in by_root}; zombie counted={dead.pid in by_root}"


@R("bfc263d5f5", "_reap() with three dead children: one skipped, one as keep, one plain")
def _rp():
    ps = [subprocess.Popen(["true"]) for _ in range(3)]
    for p in ps:
        mr._zombie(p.pid)
    mr._reap(frozenset({ps[0].pid}), ps[1].pid)
    left = {r[0] for r in mr._ptable()}
    got = [p.pid in left for p in ps]
    for p in ps:
        p.wait()
    return got == [True, True, False], f"still zombie (skip, keep, other)={got}"


@R("ca079a4376", "_kill_family with family() stubbed to keep returning a member",
   truth="it makes at most 20 kill rounds (range(20), 0.05 s apart) and then returns with members still listed")
def _kf():
    calls = []
    olds = mr.family, os.kill
    mr.family = lambda *a: calls.append(1) or [2 ** 30]
    os.kill = lambda *a: None
    try:
        mr._kill_family(1, "t")
    finally:
        mr.family, os.kill = olds
    return len(calls) > 20, f"returned after {len(calls)} rounds with a member still alive"


@R("80b35338f2", "run_cmd on a hang, a fork chain past a cap of 5, and a command that dies of SIGINT",
   truth="a command killed by a signal returns the negative signal number, so one that dies of SIGINT returns -2 "
   "(FORKCAP_RC) though nothing forked, and SIGHUP returns -1 (TIMEOUT_RC)")
def _rc():
    d = tmp()
    with cap(256):
        hang = mr.run_cmd(["sleep", "20"], d, 0.2)
        sint = mr.run_cmd(["sh", "-c", "kill -INT $$"], d, 10)
    with cap(5):
        fork = mr.run_cmd(["sh", str(chain_script(d)), "40"], d, 20)
    return (hang, fork) == (-1, -2) and sint not in (-1, -2), f"hang={hang} chain={fork} died-of-SIGINT={sint}"


@R("ebc08f9052", "recorded_seconds on a recorded script, features_block.py, and a command naming none")
def _rs():
    d = tmp()
    put(d, {"tests/closures_recorded/tests/a.py.json": '{"seconds": 4}',
            "tests/closures_recorded/tests/features.py.json": '{"seconds": 9}'})
    got = [mr.recorded_seconds(["python3", "tests/a.py"], d),
           mr.recorded_seconds(["python3", "tools/audit/seat/features_block.py", "m"], d),
           mr.recorded_seconds(["python3", "x.py"], d)]
    return got == [("tests/a.py", 4.0), ("tests/features.py", 9.0), None], str(got)


@R("f58b20f91e", "Bound with --timeout, with the env var, and measured; searches the tree for any definition or setter of 'the overlay'",
   truth="the arithmetic holds, but 'the overlay' is defined nowhere a reader of the tool can resolve: no tracked script "
   "or workflow sets MUTANT_RUN_TIMEOUT_S", criterion="C5")
def _bd():
    d = tmp()
    old = os.environ.pop("MUTANT_RUN_TIMEOUT_S", None)
    try:
        given = mr.Bound([], d, 7).mutant
        os.environ["MUTANT_RUN_TIMEOUT_S"] = "9"
        env = mr.Bound([], d, None).mutant
        del os.environ["MUTANT_RUN_TIMEOUT_S"]
        b = mr.Bound([], d, None)
        b.measured(100)
        fl = mr.Bound([], d, None)
        fl.measured(1)
    finally:
        if old is not None:
            os.environ["MUTANT_RUN_TIMEOUT_S"] = old
    setters = [str(p.relative_to(ROOT)) for base in ("tools", "tests", ".github", ".claude")
               for p in (ROOT / base).rglob("*") if p.is_file() and p.suffix in (".py", ".sh", ".yml", ".mjs", ".json") and p != TOOL
               and "MUTANT_RUN_TIMEOUT_S" in p.read_text(errors="replace")]
    ok = (given, env, b.mutant, fl.mutant) == (7, 9.0, 300, 60) and bool(setters)
    return ok, f"given={given} env={env} host100={b.mutant} host1={fl.mutant} setters={setters}"


@R("32ef36f348", "run_baseline on a passing, a failing and a hanging command")
def _bl():
    d = tmp()
    out = [quiet(mr.run_baseline, c, d, mr.Bound([], d, t))[0] for c, t in ((["true"], 20), (["false"], 20), (["sleep", "20"], 0.2))]
    ok = out[0] is None and "UNMEASURED" in out[1] and "exited 1" in out[1] and "hung" in out[2]
    return ok, str(out)


@R("a9600e9863", "builds a copy Workspace and an --in-place one (subprocess, guard) and reads where each writes")
def _ws():
    d = repo({"a.py": "x = 1\n"}, guard=True)
    ws = mr.Workspace(d, ["a.py"], False)
    copy = ws.dir != d and (ws.dir / "a.py").is_file()
    ws.close()
    p = in_place(d, "ws=m.Workspace(r,['a.py'],True); print(ws.dir==r, 'mutant_guard' in sys.modules)")
    return copy and p.stdout.split() == ["True", "True"], f"copy elsewhere={copy} in-place={p.stdout.strip()}"


def in_place(d, body):
    code = ("import sys, os, signal, time\nsys.dont_write_bytecode=True\nsys.path.insert(0,%r)\nimport mutant_run as m\n"
            "from pathlib import Path\nr=Path(%r)\n%s\n" % (str(SEAT), str(d), body))
    return subprocess.run([PY, "-c", code], capture_output=True, text=True, timeout=30, env={**os.environ, **GENV})


@R("b4f32b4fd0", "Workspace.apply with a command that reads the file, then reads it again")
def _ap():
    d = repo({"a.py": "x = 1\n"})
    ws = mr.Workspace(d, ["a.py"], False)
    try:
        rc = ws.apply("a.py", "x = 2\n", ["grep", "-q", "x = 2", "a.py"], 20)
        after = ws.path("a.py").read_text()
    finally:
        ws.close()
    return rc == 0 and after == "x = 1\n", f"run saw new text rc={rc}; after={after!r}"


@R("f0401e8a1d", "python3 -I with PYTHONDONTWRITEBYTECODE, an equal-size edit at the same mtime, before and after _drop_bytecode")
def _pyc():
    d = tmp()
    mod = d / "m.py"
    run = lambda: sh(d, PY, "-I", "-c", f"import sys;sys.path.insert(0,{str(d)!r});import m;print(m.A)",
                     PYTHONDONTWRITEBYTECODE="1").stdout.strip()
    mod.write_text("A = 1\n")
    os.utime(mod, (1000, 1000))
    run()
    mod.write_text("A = 2\n")
    os.utime(mod, (1000, 1000))
    stale = run()
    mr._drop_bytecode(mod)
    fresh = run()
    return (stale, fresh) == ("1", "2"), f"stale={stale} after drop={fresh}"


@R("1f790d184c", "takes the first item _hunks yields over a one-line change",
   truth="each item is a 4-tuple (file, added line numbers, removed texts, hunk start line)")
def _hk():
    d = repo({"a.py": "x = 1\n"}, {"a.py": "x = 2\n"})
    h = next(mr._hunks(d, "HEAD~1...HEAD"))
    return len(h) == 3, f"yields {h!r}"


@R("b5a819b761", "changed_lines over a 2:2 hunk, a pure addition and a pure deletion")
def _cl():
    d = repo({"a.py": "a = 1\nb = 1\nk = 0\n", "b.py": "a = 1\n", "c.py": "a = 1\nb = 1\n"},
             {"a.py": "a = 2\nb = 2\nk = 0\n", "b.py": "a = 1\nb = 1\n", "c.py": "a = 1\n"})
    got = mr.changed_lines(d, "HEAD~1...HEAD")
    return got == {"a.py": {1: "a = 1", 2: "b = 1"}}, str(got)


@R("4e80a7be1b", "string_lines on a docstring, a multi-line f-string and single-line strings")
def _sl():
    got = mr.string_lines('def f():\n    """a\n    b"""\n    x = f"""{1}\n    y"""\n    z = "q"\n')
    return got == {2, 3, 4, 5} and mr.string_lines("x = 'a'\n") == set(), str(sorted(got))


@R("f51784d7fd", "mutate_line on a comparison line and on a comment")
def _ml():
    got = list(mr.mutate_line("    x = a < b"))
    return got == [("CMP_BOUND", "    x = a <= b")] and not list(mr.mutate_line("# a < b")), str(got)


@R("8a46cac3cd", "_module_names on top-level if/try blocks, a comprehension, and an unparsable file",
   truth="a def or import inside a top-level if/try is left out although assignments there are collected, and "
   "comprehension variables are reported as module names")
def _mn():
    d = tmp()
    (d / "m.py").write_text("if 1:\n    def g(): pass\ntry:\n    import os\nexcept ImportError:\n    os = None\n"
                            "if 1:\n    import re\ny = [i for i in ()]\n")
    (d / "bad.py").write_text("def (")
    got = mr._module_names(d / "m.py")
    ok = {"g", "re"} <= got and "i" not in got and mr._module_names(d / "bad.py") is None
    return ok, f"names={sorted(got)}"


@R("0004c85fb1", "gone_names over `from pkg import mod` and plain `import mod` of tree modules lacking the attribute",
   truth="for `import` statements only the `as` form is followed: after a plain `import m`, `m.gone` is not reported, so "
   "its revert is run (and killed by AttributeError) instead of being HAND-OWED")
def _gn():
    d = tmp()
    put(d, {"pkg/mod.py": "def kept(): pass\n", "m.py": "def kept(): pass\n"})
    plain = mr.gone_names("x.py", "return m.lifted()", "import m\n", d)
    head = "from pkg import mod\nimport os\n"
    got = mr.gone_names("x.py", "return mod.lifted(mod.kept, os.nothing)", head, d)
    doc = text("dev/audit/rca/R11-RCA-MUTATION-VACUOUS.md")
    sec = doc[doc.index("## 5."):doc.index("## 6.")]
    ok = got == ["mod.lifted"] and plain == ["m.lifted"] and "HAND-OWED" in sec
    return ok, f"from-import={got} plain import={plain} section 5 names HAND-OWED={'HAND-OWED' in sec}"


@R("dd6465af5d", "LINE_REVERT listing for a comment-only, a spacing-only, a same-length string and a gone-attribute change",
   truth="the no-change test masks string literals and only strips line ends: a same-length string change draws no "
   "revert, and an inner spacing-only change draws one")
def _rv():
    rev = lambda a, b: [m for m in drawn({"a.py": a}, {"a.py": b}) if m[2] == "LINE_REVERT"]
    comment = len(rev("x = 1  # a\n", "x = 1  # b\n"))
    spacing = len(rev("x=1\n", "x = 1\n"))
    string = len(rev('MODE = "auto"\n', 'MODE = "full"\n'))
    owed = drawn({"m.py": "def a(): pass\n", "u.py": "import m as k\nk.a()\n"},
                 {"m.py": "def b(): pass\n", "u.py": "import m as k\nk.b()\n"})
    owed = [m[3] for m in owed if m[2] == "LINE_REVERT" and m[0] == "u.py"]
    return ((comment, spacing, string) == (0, 0, 1) and owed == [None],
            f"reverts: comment={comment} spacing={spacing} string={string}; gone-attr text={owed}")


@R("cd43903501", "diff_mutants order over one changed line, one added line, with a cap of 1")
def _dm():
    got = drawn({"a.py": "k = 0\nx = 1\n"}, {"a.py": "y = 5\nk = 0\nx = 2\n"})
    order = [(m[2], m[1]) for m in got]
    ok = (all(len(m) == 5 for m in got) and order[0] == ("LINE_REVERT", 3)
          and [n for _o, n in order] == sorted([n for _o, n in order], reverse=True))
    return ok, str(order)


@R("ebf1f337e4", "STMT_DEL over shared lines, a docstring, print, _LOGGER, a single-line call and return, and a two-line statement")
def _sd():
    src = 'def f():\n    """d"""\n    a = 1; b = 2\n    if a: c = 1\n    print(a)\n    _LOGGER.info(a)\n    g(a)\n    d = (a +\n         1)\n    return d\n'
    lines = src.splitlines(keepends=True)
    have = {m for m in drawn({"a.py": ""}, {"a.py": src}) for m in [m[3]] if m}
    got = [m for m in drawn({"a.py": ""}, {"a.py": src}) if m[2] == "STMT_DEL"]
    sites = [m[1] for m in got]
    return sites == [8] and len(have) == len([m for m in drawn({"a.py": ""}, {"a.py": src})]), f"STMT_DEL lines={sites} of {len(lines)}"


@R("a6b7a3fa04", "cmd_scripts in a repository on a tracked file, an untracked file and features_block.py",
   truth="it returns every existing file the command names, tracked or not (is_file() is the only test)")
def _cs():
    d = repo({"t.py": "", "features_block.py": ""})
    put(d, {"untracked.py": ""})
    got = mr.cmd_scripts(["python3", "t.py", "untracked.py", "features_block.py"], d)
    return got == ["t.py", "tests/features.py"], str(got)


@R("9a7fc6f480", "probe_mutants on a spec whose old text ends in a newline and changes only its first line",
   truth="the line set is every line the spec's `old` text spans (plus one after a trailing newline), unchanged lines "
   "included, not the lines the mutant edits; a multi-line STMT_DEL gives only its first line")
def _pm():
    d = repo({"a.py": "def f():\n    return 1\nz = 0\n"})
    spec = [{"name": "n", "file": "a.py", "old": "def f():\n    return 1\n", "new": "def g():\n    return 1\n"}]
    got = mr.probe_mutants("HEAD...HEAD", d, d, spec, [])[0][3]
    return got == {1}, f"claimed edited lines={sorted(got)}, edited line=1"


@R("ce9066cd7a", "run_probe: a changed killing test, an unchanged one, a red baseline, an inert-edit-sensitive test, an unchanged mutated line")
def _pr():
    d = repo({"a.py": "x = 1\ny = 1\n", "old.py": "import a, sys\nsys.exit(a.x != 2)\n"},
             {"a.py": "x = 2\ny = 1\n", "new.py": "import a, sys\nsys.exit((a.x, a.y) != (2, 1))\n",
              "hash.py": "import sys\nsys.exit(open('a.py').read() != 'x = 2\\ny = 1\\n')\n"})
    m = lambda old, new: [{"name": "m", "file": "a.py", "old": old, "new": new}]
    go = lambda cmd, spec: quiet(mr.run_probe, "HEAD~1...HEAD", [PY, "-B", cmd], d, spec, [], False, mr.Bound([], d, 20))[:2]
    got = [go("new.py", m("x = 2", "x = 3")), go("old.py", m("x = 2", "x = 3")), go("hash.py", m("x = 2", "x = 3")),
           go("new.py", m("y = 1", "y = 2"))]
    ok = (got[0][0] == 0 and got[0][1].startswith("PROOF") and got[1][0] == 1 and "rule A" in got[1][1]
          and got[2][0] == 1 and "rule B" in got[2][1] and got[3][0] == 0 and "rule C" in got[3][1])
    return ok, "; ".join(f"rc={r} {o.split(':')[0]}" for r, o in got)


@R("11e7a823a1", "pin_only over a bot pin commit, then a later commit touching another file")
def _po():
    d = repo({"a.py": "x = 1\n"})
    base = sh(d, "git", "rev-parse", "HEAD").stdout.strip()
    put(d, {"tests/mutation_budgets.json": "{}"})
    sh(d, "git", "add", "-A")
    sh(d, "git", "commit", "-q", "-m", mr.PIN_SUBJECT, GIT_AUTHOR_NAME=mr.PIN_AUTHOR)
    one = mr.pin_only(d, base, "HEAD")
    put(d, {"a.py": "x = 2\n"})
    sh(d, "git", "add", "-A")
    sh(d, "git", "commit", "-q", "-m", mr.PIN_SUBJECT, GIT_AUTHOR_NAME=mr.PIN_AUTHOR)
    two = mr.pin_only(d, base, "HEAD")
    return one is None and two and "a.py" in two, f"pin={one} other={two}"


@R("fe86f6ad19", "_can_subreap() and reads the subreaper flag before and after")
def _cr():
    a = mr._subreaper(0)
    ok = mr._can_subreap()
    b = mr._subreaper(a)
    return ok is True and b == 0, f"can={ok} flag after={b} (set to 0 before)"


@R("153ad35001", "_no_session on a live session, then after it is reaped, timing the wait")
def _ns():
    p = subprocess.Popen(["sleep", "30"], start_new_session=True)
    t = time.monotonic()
    live = mr._no_session(p.pid)
    dt = time.monotonic() - t
    p.kill()
    p.wait()
    return (not live) and mr._no_session(p.pid) and 4.9 < dt < 10, f"live={live} after {dt:.1f}s; gone=True"


@R("b5e646b529", "_zombie on an exited unreaped child and on the same pid once reaped")
def _zb():
    p = subprocess.Popen(["true"])
    a = mr._zombie(p.pid)
    p.wait()
    t = time.monotonic()
    b = mr._zombie(p.pid)
    return a and not b and time.monotonic() - t > 4.9, f"unreaped={a} reaped={b}"


@R("431300eabb", "_gone on a live pid and on a reaped one")
def _gn2():
    p = subprocess.Popen(["sleep", "30"])
    t = time.monotonic()
    a = mr._gone(str(p.pid))
    dt = time.monotonic() - t
    p.kill()
    p.wait()
    return (not a) and mr._gone(str(p.pid)) and dt > 4.9, f"live={a} after {dt:.1f}s"


@R("17fd00bdd3", "_Procfs block, including an exception inside it")
def _pf():
    old = mr.PROCFS[0]
    with contextlib.suppress(KeyError):
        with mr._Procfs(Path("/nonexistent")):
            inside = mr.PROCFS[0]
            raise KeyError
    return inside == Path("/nonexistent") and mr.PROCFS[0] == old, f"inside={inside} after={mr.PROCFS[0]}"


@R("e0837b1405", "_fake_procfs for this process with an environ, read back through _ptable and the stat text")
def _fp():
    d = tmp() / "p"
    me = os.getpid()
    mr._fake_procfs(d, {me: b"A=1\0"})
    stat = (d / str(me) / "stat").read_text()
    with procfs(d):
        r = next(x for x in mr._ptable() if x[0] == me)
    ok = ") " in stat.split("(", 1)[1].rsplit(")", 1)[0] and r[2] == os.getppid() and (d / str(me) / "environ").read_bytes() == b"A=1\0"
    return ok, f"stat={stat.strip()!r} ppid read={r[2]}"


@R("d95d6036fb", "_procless_checks with a recording check and skip and a host procfs that does not exist")
def _pc():
    seen, skipped = [], []
    mr._procless_checks(lambda n, ok: seen.append((n, ok)), lambda n, w: skipped.append(n), tmp(), host=tmp() / "none")
    bad = [n for n, ok in seen if not ok]
    both = all(any(k in n for n, _ in seen) for k in ("with no procfs", "faked procfs root"))
    return not bad and len(skipped) == 1 and both, f"checks={len(seen)} failed={len(bad)} skipped={len(skipped)}"


@R("4c348636ad", "reads the check names _revert_probe_checks registers (ast) for each named area")
def _rpc():
    names = [ast.unparse(n.args[0]) for n in ast.walk(fn_node("_revert_probe_checks"))
             if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "check"]
    areas = ("LINE_REVERT", "order:", "probe:", "bound:", "pin-only:")
    got = {a: sum(a in n for n in names) for a in areas}
    return all(got.values()), str(got)


# --- comments ---------------------------------------------------------------
@R("4fadd216c8", "imports the two constants; run_cmd on a hang, and a 12-link chain with the cap at 0")
def _c1():
    d = tmp()
    with cap(0):
        rc = mr.run_cmd(["sh", str(chain_script(d)), "12"], d, 20)
    return (mr.TIMEOUT_RC, mr.FORKCAP_RC, rc) == (-1, -2, 0), f"TIMEOUT_RC={mr.TIMEOUT_RC} FORKCAP_RC={mr.FORKCAP_RC} cap 0 chain rc={rc}"


@R("0d76d9e521", "imports the tool with MUTANT_RUN_PROCFS naming a missing path and lists processes")
def _c2():
    p = sh(SEAT, PY, "-B", "-c", "import sys,os;sys.path.insert(0,'.');import mutant_run as m;"
           "print(m.PROCFS[0], any(r[0]==os.getpid() for r in m._ptable()))", MUTANT_RUN_PROCFS="/nonexistent-d5")
    return p.stdout.split() == ["/nonexistent-d5", "True"], p.stdout.strip()


@R("62099e99c8", "Bound.measured at 0.1 s and 100 s, baseline() with and without a recording; mutation_table.py's scale")
def _c3():
    d = tmp()
    put(d, {"tests/closures_recorded/a.py.json": '{"seconds": 500}'})
    old = os.environ.pop("MUTANT_RUN_TIMEOUT_S", None)
    try:
        lo, hi = mr.Bound([], d, None), mr.Bound([], d, None)
        lo.measured(0.1)
        hi.measured(100)
        got = (lo.mutant, hi.mutant, mr.Bound([], d, None).baseline(), mr.Bound(["a.py"], d, None).baseline())
    finally:
        if old is not None:
            os.environ["MUTANT_RUN_TIMEOUT_S"] = old
    scale = re.search(r"^TIMEOUT_SCALE = (\d+)", text("tests/mutation_table.py"), re.M).group(1)
    return got == (60, 300, 600, 1500) and int(scale) == mr.TIMEOUT_SCALE, f"{got} mutation_table scale={scale}"


@R("f5e75b5a79", "reads _child from inside a run (stubbed family) and checks the signal handler iterates it")
def _c4():
    seen, old = [], mr.family
    mr.family = lambda *a, **k: (seen.append(len(mr._child)), old(*a, **k))[1]
    try:
        mr.run_cmd(["true"], tmp(), 10)
    finally:
        mr.family = old
    used = "_child" in ast.unparse(fn_node("on_signal"))
    return max(seen) == 1 and not mr._child and used, f"during={max(seen)} after={len(mr._child)} handler reads it={used}"


@R("95ce0ee59b", "compares the two constants with /usr/include/linux/prctl.h")
def _c5():
    h = Path("/usr/include/linux/prctl.h")
    if not h.is_file():
        return None, "no kernel header on this host"
    get = lambda n: int(re.search(rf"#define {n}\s+(\d+)", h.read_text()).group(1))
    got = (get("PR_SET_CHILD_SUBREAPER"), get("PR_GET_CHILD_SUBREAPER"))
    return got == (mr.PR_SET_CHILD_SUBREAPER, mr.PR_GET_CHILD_SUBREAPER), str(got)


@R("4e9282ef5e", "_ptable through ps, capturing the ps pid")
def _c6():
    pids, old = [], mr.subprocess.Popen

    class Spy(old):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            pids.append(self.pid)
    mr.subprocess.Popen = Spy
    try:
        with procfs(tmp() / "none"):
            rows = mr._ptable()
    finally:
        mr.subprocess.Popen = old
    return bool(rows) and pids[0] not in {r[0] for r in rows}, f"ps pid listed={pids[0] in {r[0] for r in rows}}"


@R("e2301504ac", "os.getsid on a reaped pid, and _ptable through ps with getsid refusing")
def _c7():
    p = subprocess.Popen(["true"])
    p.wait()
    try:
        os.getsid(p.pid)
        err = None
    except OSError as e:
        err = type(e).__name__
    old = os.getsid
    os.getsid = lambda pid: (_ for _ in ()).throw(PermissionError())
    try:
        with procfs(tmp() / "none"):
            rows = mr._ptable()
    finally:
        os.getsid = old
    return err == "ProcessLookupError" and rows and all(r[4] is None for r in rows), f"exited={err}, refused rows kept={len(rows)}"


@R("8e8aa9a7b2", "_ptable on a procfs root with a listed pid directory that has no stat file")
def _c8():
    d = tmp()
    put(d, {"7/x": "", "8/stat": "8 (a) S 1 8 8 0\n"})
    with procfs(d):
        got = mr._ptable()
    return got == [(8, "S", 1, 8, 8)], str(got)


@R("17bc354e0b", "run_cmd while this process already holds a child: the child must survive and not be counted")
def _c9():
    p = subprocess.Popen(["sleep", "20"])
    try:
        with cap(1):
            rc = mr.run_cmd(["sleep", "0.2"], tmp(), 10)
        live = p.poll() is None
    finally:
        p.kill()
        p.wait()
    return rc == 0 and live, f"rc={rc} earlier child alive={live}"


def daemon_run(d, argv, t=15):
    with cap(256):
        return mr.run_cmd(argv, d, t)


@R("f00024359e", "run_cmd of a command that leaves a setsid daemon behind, then checks the daemon")
def _c10():
    d = tmp()
    rc = daemon_run(d, ["sh", "-c", "setsid sleep 30 >/dev/null 2>&1 & echo $! > pid; sleep 0.3"])
    pid = int((d / "pid").read_text())
    return rc == 0 and not alive(pid), f"rc={rc} daemon alive={alive(pid)}"


@R("7d17d047dd", "compares RECORDED_DIR with tests/closure.py, and reads a recording from a lone copy of the tool")
def _c11():
    d = tmp()
    put(d, {"tests/closures_recorded/a.py.json": '{"seconds": 3}', "tools/audit/seat/mutant_run.py": SRC})
    p = sh(d / "tools/audit/seat", PY, "-B", "-c", "import sys;sys.path.insert(0,'.');import mutant_run as m;"
           f"from pathlib import Path;print(m.recorded_seconds(['a.py'],Path({str(d)!r})))")
    rec = re.search(r'^RECORDED_REL = "([^"]+)"', text("tests/closure.py"), re.M).group(1)
    copies = "cp tools/audit/seat/mutant_run.py" in text("tools/pr/prepr.sh")
    ok = p.stdout.strip() == "('a.py', 3.0)" and rec == mr.RECORDED_DIR + "/" and copies
    return ok, f"lone copy read {p.stdout.strip()}; RECORDED_REL={rec}; prepr copies it={copies}"


@R("211702f083", "arms an --in-place Workspace in a throwaway tree and looks for a __pycache__ beside the guard")
def _c12():
    d = repo({"a.py": "x = 1\n"}, guard=True)
    code = ("import sys\nsys.path.insert(0,%r)\nsys.dont_write_bytecode=True\nimport mutant_run as m\n"
            "sys.dont_write_bytecode=False\nfrom pathlib import Path\nm.Workspace(Path(%r),['a.py'],True)\n" % (str(SEAT), str(d)))
    p = sh(d, PY, "-c", code, PYTHONDONTWRITEBYTECODE="", PYTHONPYCACHEPREFIX="")
    has = (d / "dev/audit/harnesses/__pycache__").exists()
    return p.returncode == 0 and not has, f"rc={p.returncode} __pycache__={has}"


@R("f06d65b444", "arms the guard from two places (the tool and another harness) and SIGTERMs a mutated file")
def _c13():
    users = [p.name for p in (ROOT / "dev/audit/harnesses").glob("*.py")
             if p.name != "mutant_guard.py" and "import mutant_guard" in p.read_text(errors="replace")]
    rc, body = sigterm_guard()
    return bool(users) and body == "x = 1\n", f"other users={len(users)} after SIGTERM={body!r}"


@functools.lru_cache(None)
def sigterm_guard():
    d = repo({"a.py": "x = 1\n"}, guard=True)
    p = in_place(d, "ws=m.Workspace(r,['a.py'],True)\n(r/'a.py').write_text('x = 9\\n')\nos.kill(os.getpid(), signal.SIGTERM)\ntime.sleep(5)")
    return p.returncode, (d / "a.py").read_text()


@R("af7eee69f3", "SIGTERMs an --in-place Workspace holding a mutated file; reads exit status and file")
def _c14():
    rc, body = sigterm_guard()
    return rc == 143 and body == "x = 1\n", f"rc={rc} file={body!r}"


@R("f36eb564fc", "orders the calls in the signal handler: kill the command, drop bytecode, then the guard's handler")
def _c15():
    s = ast.unparse(fn_node("on_signal"))
    pos = [s.index(k) for k in ("_kill_family", "_drop_bytecode", "h(signum, frame)")]
    return pos == sorted(pos), f"offsets={pos}"


@R("199b1abeb3", "_drop_bytecode with no cache directory, and the order of run_cmd and the drop in apply")
def _c16():
    d = tmp()
    mr._drop_bytecode(d / "a.py")
    final = ast.unparse(next(n for n in ast.walk(fn_node("apply")) if isinstance(n, ast.Try)).finalbody[-1])
    waits = "_kill_family" in ast.unparse(next(n for n in ast.walk(fn_node("run_cmd")) if isinstance(n, ast.Try) and n.finalbody).finalbody[0])
    return "_drop_bytecode" in final and waits, f"drop follows a finished run={waits}"


@R("ddb370d86e", "diff_mutants over two added lines in one rank and reads the line order",
   truth="within a rank and file, every STMT_DEL follows all the line-operator mutants (it is appended per file), so "
   "line numbers go back")
def _c17():
    got = [(m[1], m[2]) for m in drawn({"a.py": ""}, {"a.py": "a = 1\nb = 2\n"})]
    return [n for n, _ in got] == sorted(n for n, _ in got), str(got)


@R("643acad826", "run_diff over a revert naming a removed function, with a command that leaves a trace per run")
def _c18():
    d = repo({"m.py": "def a(): pass\n", "u.py": "import m as k\nk.a()\n"}, {"m.py": "def b(): pass\n", "u.py": "import m as k\nk.b()\n"})
    rc, out, _ = quiet(mr.run_diff, "HEAD~1...HEAD", ["true"], d, False, mr.Bound([], d, 20), 0, False, False, ("u.py",))
    owed = [l for l in out.splitlines() if l.startswith("HAND-OWED")]
    return len(owed) == 1 and rc == 1, f"rc={rc} {owed}"


@R("6f8af6a10c", "applies survivor_list.py's line patterns to a FORKCAP line and a SURVIVED line")
def _c19():
    import survivor_list as s
    pats = [v for v in vars(s).values() if isinstance(v, list) and v and all(isinstance(x, re.Pattern) for x in v)]
    pats = pats[0] if pats else [x for v in vars(s).values() if isinstance(v, (tuple, list)) for x in v if isinstance(x, re.Pattern)]
    hit = lambda t: any(p.search(t) for p in pats)
    a, b = hit("SURVIVED a.py:1 GUARD_OFF  if False:"), hit("FORKCAP a.py:1 GUARD_OFF  if False:")
    return a and not b, f"SURVIVED matched={a} FORKCAP matched={b}"


@R("b4a4cb10fa", "compares PIN_AUTHOR/PIN_SUBJECT with tests.yml's mutation-autofix job")
def _c20():
    y = text(".github/workflows/tests.yml")
    job = y[y.index("\n  mutation-autofix:"):]
    end = re.search(r"\n  [\w-]+:\n", job[5:])
    job = job[:end.start() + 5] if end else job
    ok = f'git commit -m "{mr.PIN_SUBJECT}"' in job and f'git config user.name "{mr.PIN_AUTHOR}"' in job
    return ok, f"job commits that subject as that author={ok}"


@R("f52bf9ec07", "family() by token on a child carrying the token plus one character")
def _c21():
    p = subprocess.Popen(["sleep", "20"], env=dict(os.environ, MUTANT_RUN_TOKEN="d5tok0"))
    try:
        time.sleep(0.05)
        a, b = p.pid in mr.family(2 ** 30, "d5tok"), p.pid in mr.family(2 ** 30, "d5tok0")
    finally:
        p.kill()
        p.wait()
    return (not a) and b, f"near token matches={a} exact={b}"


R("61430e9bc9", "a statement about another platform's os module",
  truth="whether macOS provides os.waitid/WNOWAIT cannot be executed on this host")(
    lambda: (None, "needs a macOS interpreter"))


@R("7e9ba13c61", "reads the staged ps script's rows in _procless_checks: refused session, a non-row, a Zs zombie")
def _c22():
    s = ast.unparse(fn_node("_procless_checks"))
    got = [k in s for k in ("stale.pid", "no table row", "Zs 1")]
    return all(got), str(got)


@R("cce612b926", "spawns, reaps, then calls os.getsid on the pid")
def _c23():
    p = subprocess.Popen(["true"])
    p.wait()
    try:
        os.getsid(p.pid)
        return False, "getsid answered"
    except OSError as e:
        return True, type(e).__name__


@R("bc379bb202", "family(root=self) through ps with a zombie child present; checks neither it nor ps is listed")
def _c24():
    z = subprocess.Popen(["true"])
    mr._zombie(z.pid)
    k = subprocess.Popen(["sleep", "20"])
    pids, old = [], mr.subprocess.Popen

    class Spy(old):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            pids.append(self.pid)
    mr.subprocess.Popen = Spy
    try:
        with procfs(tmp() / "none"):
            got = mr.family(2 ** 30, "x", root=os.getpid())
    finally:
        mr.subprocess.Popen = old
        k.kill()
        k.wait()
        z.wait()
    return k.pid in got and z.pid not in got and pids[0] not in got, f"zombie in={z.pid in got} ps in={pids[0] in got}"


@R("e7b36e0b97", "compares RECORDED_DIR with tests/closure.py's RECORDED_REL")
def _c25():
    rec = re.search(r'^RECORDED_REL = "([^"]+)"', text("tests/closure.py"), re.M).group(1)
    return rec == mr.RECORDED_DIR + "/", rec


@R("a12e92f99c", "run_spec with a killing mutant then an equivalent one: the second survives only on a restored file")
def _c26():
    d = repo({"a.py": "x = 1\ny = 1\n"})
    ws = mr.Workspace(d, ["a.py"], False)
    spec = [{"name": "k", "file": "a.py", "old": "x = 1", "new": "x = 2"},
            {"name": "e", "file": "a.py", "old": "y = 1", "new": "y = 1  # same"}]
    try:
        _rc, out, _ = quiet(mr.run_spec, spec, [PY, "-B", "-c", "import a;assert a.x==1"], ws, mr.Bound([], d, 20))
    finally:
        ws.close()
    return out.split("\n")[:3] == ["SURVIVED NULL", "KILLED k", "SURVIVED e"], out.replace("\n", "; ")


@R("b2c6f31894", "run_spec under python3 -I over two equal-size mutants of one module with a fixed mtime")
def _c27():
    d = repo({"twin.py": "A = 1\nB = 1\n", "lib.py": "y = 1\n", "check_twin.py": mr.TWIN_PINNED})
    ws = mr.Workspace(d, ["twin.py", "lib.py"], False)
    m = lambda n, f, a, b: {"name": n, "file": f, "old": a, "new": b}
    spec = [m("a_off", "twin.py", "A = 1", "A = 2"), m("eq", "lib.py", "y = 1", "y = 1  #"), m("b_off", "twin.py", "B = 1", "B = 2")]
    try:
        _rc, out, _ = quiet(mr.run_spec, spec, [PY, "-I", "check_twin.py"], ws, mr.Bound([], d, 20))
    finally:
        ws.close()
    return out.split("\n")[:4] == ["SURVIVED NULL", "KILLED a_off", "SURVIVED eq", "SURVIVED b_off"], out.replace("\n", "; ")


@R("22f836807a", "evaluates the self-test's SIGTERM command shape on unedited and mutated text: sleeps only when mutated")
def _c28():
    s = ast.unparse(fn_node("_self_test"))
    guard = "if 'return hi" in s and "time.sleep(60)" in s
    first = ast.unparse(fn_node("run_spec")).index("run_baseline") < ast.unparse(fn_node("run_spec")).index("for m in spec")
    absent = "return hi\n    if x > hi" not in mr.LIB
    present = "return hi\n    if x > hi" in mr.LIB.replace("return lo", "return hi", 1)
    return guard and first and absent and present, f"null runs first={first}; guard false on LIB={absent}, true on mutant={present}"


@functools.lru_cache(None)
def killed_in_place():
    d = repo({"twin.py": "A = 1\n"}, guard=True)
    flag, out = d.parent / (d.name + ".flag"), tmp()
    put(out, {"hang.py": "import os, sys, time, pathlib\nsys.path.insert(0, os.getcwd()); import twin\n"
              f"if twin.A == 2: pathlib.Path({str(flag)!r}).write_text(str(int(bool(list(pathlib.Path('__pycache__').glob('twin.*.pyc'))))));  time.sleep(30)\n",
              "s.json": json.dumps([{"name": "a", "file": "twin.py", "old": "A = 1", "new": "A = 2"}])})
    p = subprocess.Popen([PY, "-B", str(TOOL), "--root", str(d), "--spec", str(out / "s.json"), "--in-place",
                          "--cmd", f"{PY} -I {out / 'hang.py'}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         env={**os.environ, **GENV})
    for _ in range(100):
        if flag.exists() and flag.read_text():
            break
        time.sleep(0.1)
    cached = flag.read_text()
    p.send_signal(signal.SIGTERM)
    rc = p.wait(timeout=20)
    return rc, cached, len(list((d / "__pycache__").glob("twin.*.pyc"))), (d / "twin.py").read_text()


@R("f408bb20ba", "SIGTERMs the tool mid-mutant with --in-place and counts cached files of the target")
def _c29():
    rc, _cached, left, body = killed_in_place()
    return rc == 143 and left == 0 and body == "A = 1\n", f"rc={rc} pyc left={left} file={body!r}"


@R("c2da5d9c73", "the flag the hanging command writes after importing the mutant: was the mutant cached at that moment")
def _c30():
    _rc, cached, _left, _body = killed_in_place()
    return cached == "1", f"cached pyc present when flag written={cached}"


@R("f53266d6af", "run_cmd of a command whose child hangs: status and whether the child survives")
def _c31():
    d = tmp()
    rc = daemon_run(d, ["sh", "-c", "sleep 30 & echo $! > pid; wait"], 1)
    pid = int((d / "pid").read_text())
    return rc == -1 and not alive(pid), f"rc={rc} child alive={alive(pid)}"


@R("4bd5e4be5e", "run_cmd of a 120-link chain under a cap of 8, then lists the chain's processes")
def _c32():
    d = tmp()
    c = chain_script(d)
    with cap(8):
        rc = mr.run_cmd(["sh", str(c), "120"], d, 20)
    left = subprocess.run(["pgrep", "-f", str(c)], capture_output=True, text=True).stdout.split()
    return rc == -2 and not left, f"rc={rc} left={len(left)}"


@R("cdc03218f7", "forking past the cap on the unedited tree (run_spec) and in a diff-mode mutant (run_diff)")
def _c33():
    d = repo({"k": ""}, {"a.py": "x = 1\n"})
    c = chain_script(tmp())
    with cap(8):
        ws = mr.Workspace(d, ["a.py"], False)
        try:
            _r, out, _ = quiet(mr.run_spec, [], ["sh", str(c), "60"], ws, mr.Bound([], d, 20))
        finally:
            ws.close()
        rc, dout, _ = quiet(mr.run_diff, "HEAD~1...HEAD", ["sh", "-c", f"grep -qx 'x = 1' a.py || sh {c} 60"], d, False,
                            mr.Bound([], d, 20), 1, False, False)
    return out.startswith("FORKCAP NULL") and dout.startswith("FORKCAP a.py:1") and rc == 1, f"{out.strip()}; {dout.strip()} rc={rc}"


ESC = ("import os, sys, time\nmode, n = sys.argv[1], int(sys.argv[2])\nif n <= 0:\n    time.sleep(30)\n    sys.exit(0)\n"
       "pid = os.fork()\nif pid == 0:\n    os.setpgid(0, 0) if mode == 'pgrp' else os.setsid()\n"
       "    os.execve(sys.executable, [sys.executable, '-S', sys.argv[0], mode, str(n - 1)], {} if mode == 'clean' else os.environ)\n"
       "os.waitpid(pid, 0)\n")


@R("6abd33f4e2", "chains leaving the process group and the session at every link, under a cap of 6")
def _c34():
    d = tmp()
    put(d, {"esc.py": ESC})
    got = []
    with cap(6):
        for mode in ("pgrp", "session"):
            got.append(mr.run_cmd([PY, "-S", str(d / "esc.py"), mode, "20"], d, 20))
    left = subprocess.run(["pgrep", "-f", str(d / "esc.py")], capture_output=True, text=True).stdout.split()
    return got == [-2, -2] and not left, f"rc={got} left={len(left)}"


@R("4f72fa1fff", "a setsid child with an empty environment: family() with and without the ppid leg; the self-test's skip arm")
def _c35():
    prev = mr._subreaper(1)
    p = subprocess.Popen(["sleep", "20"], start_new_session=True, env={})
    try:
        a, b = p.pid in mr.family(2 ** 30, "t"), p.pid in mr.family(2 ** 30, "t", root=os.getpid())
    finally:
        p.kill()
        p.wait()
        mr._subreaper(max(prev, 0))
    skips = ast.unparse(fn_node("_self_test")).count("skip(")
    return (not a) and b and skips >= 2, f"without ppid leg={a} with={b} skip calls={skips}"


@R("de177428c5", "STMT_DEL sites over the self-test's shared-line fixture")
def _c36():
    got = sorted(m[1] for m in drawn({"a.py": ""}, {"a.py": mr.SHR}) if m[2] == "STMT_DEL")
    return got == [4], str(got)


for _u, _why in (("60a43f4759", "section banner"), ("44adff4fc9", "section banner"), ("fad29e6ff3", "section banner"),
                 ("532f08db54", "section banner"), ("35ae7947a8", "section banner"), ("33fcd8607b", "test-section label"),
                 ("73b2b7a3c6", "test-section label"), ("e3a7818c76", "test-section label"), ("d23e6647e6", "lint directive"),
                 ("d23e6647e6.1", "lint directive"), ("d23e6647e6.2", "lint directive"), ("d23e6647e6.3", "lint directive"),
                 ("70aeb29a51", "lint directive")):
    noclaim(P + _u, _why)
