#!/usr/bin/env python3
"""Every refusal of a tool is one its own self-test notices the loss of, or stands on a list that only falls.

    python3 -I tools/ci/refusal_sites.py check --base REF [--budget-s N]   # the pull request's lane
    python3 -I tools/ci/refusal_sites.py measure [PATH ...] [--jobs N]     # drive whole tools, update the list
    python3 -I tools/ci/refusal_sites.py list [PATH ...]                   # the sites, and which are listed
    python3 -I tools/ci/refusal_sites.py --self-test

WHY. A self-test drives a tool's decisions and leaves the refusals around them:
an unreadable input, a refused call, the exit that reports a red. Five audits
counted them by emptying one at a time, and a third to a half changed no
self-test (#5353, #5354, #5355, #5356, #5363). Those are not repaired here, they
are listed in tools/ci/untested_refusals.json.

A SITE is a statement of a file under tools/ that stops or fails it, outside its
self-test: Python's `raise X`, `sys.exit(<not 0>)`, `return <1..>` and
`return 1 if bad else 0`; shell's `exit N`, `return N` and `die`; JavaScript's
`process.exit(<not 0>)`, `return <1..>` and `throw`. NEUTERED, it lets the input
through: the raise becomes `pass`, the status becomes 0. Its key is its function
and its line's text, so a moved line keeps its entry.

`check` refuses four things. (1) A site on a line the diff wrote whose
neutering leaves the tool's self-test green: each is driven, old or new, because
the line is in the author's hands now. (2) An entry the base's list does not
have: the list may only fall. (3) A touched site it did not drive, because the
tool's self-test is red unedited, hangs, or the budget ran out: unmeasured is
not passed. (4) A tool with refusals and no control that the base does not list: a
new one, or one whose self-test lost its workflow line. Untouched old sites are not driven: that is `measure`, by hand.

LEFT OUT BY NAME. A function or a file whose name reads as a test (TEST_NAME: `self_test`, `assert_x`, `_fixture`,
`_mutant`) is taken for a self-test's own half, and its sites are not driven. A name can be wrong: `check` prints each
touched one as `BY NAME` and counts them, and refuses none.

WHAT IT DOES NOT SEE. A tool no workflow line starts with a self-test word: it
has no control to ask, so the touched sites of a listed one are printed `no control`, counted,
and not refused (a test under tests/ may hold them). A self-test a diff weakens while the refusal's
line stays. The `if __name__` block, which carries the self-test's own status: a
self-test that printed FAIL and exited 0 is the tally's matter
(tools/ci/selftest_step.sh), a verdict's exit tools/ci/entry_exits.py's.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import io
import json
import os
import queue
import re
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIST = "tools/ci/untested_refusals.json"
COMMENT = ("Refusals of tools/ whose neutering leaves the tool's own self-test green, or was never driven, by file, each as its function "
           "and a digest of its line (`refusal_sites.py list` prints the lines). "
           "tools/ci/refusal_sites.py check refuses an entry the base does not have; an entry whose line is gone counts for "
           "nothing and `measure` drops it. `no_control` names the tools that hold refusals and have no self-test a workflow starts; it may "
           "only fall too.")
TEST_NAME = re.compile(r"self_?test|_test$|^test_|^_?assert|_control$|_fixture|_mutant", re.I)
# The tools whose control is another file, or the plain run.
CONTROLS = {"tools/policy/policy_lint.mjs": ["node", "tools/policy/policy_lint_mutants.mjs"],
            "tools/policy/brief_lint.mjs": ["node", "tools/policy/brief_lint.mjs"],
            "tools/policy/check-wave-script.mjs": ["node", "tools/policy/check-wave-script.mjs"]}
NO_CONTROL = "no control: no workflow line starts a self-test of this file"
LIMIT_S = 900


class Site(NamedTuple):
    line: int
    start: int       # character offsets in the file
    end: int
    empty: str       # what stands there once neutered
    where: str       # the function


def _status(n: ast.AST | None) -> bool:
    """Whether a returned expression is a failing status: an integer from 1, or a choice between one and 0."""
    def num(x: ast.AST) -> bool:
        return isinstance(x, ast.Constant) and type(x.value) is int
    if isinstance(n, ast.IfExp):
        return num(n.body) and num(n.orelse) and 0 in (n.body.value, n.orelse.value) and n.body.value != n.orelse.value
    return num(n) and n.value > 0


def python_sites(src: str, named: bool = False) -> list[Site]:
    starts = [0]
    for ln in src.splitlines(keepends=True):
        starts.append(starts[-1] + len(ln))
    lines = src.splitlines(keepends=True)

    def at(line: int, col: int) -> int:      # ast counts utf-8 bytes
        return starts[line - 1] + len(lines[line - 1].encode()[:col].decode())
    out: list[Site] = []

    def walk(node: ast.AST, where: str) -> None:
        for n in ast.iter_child_nodes(node):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if named or not TEST_NAME.search(n.name):
                    walk(n, n.name)
                continue
            if isinstance(n, ast.If) and "__name__" in ast.unparse(n.test):
                continue
            empty = None
            if isinstance(n, ast.Raise) and n.exc is not None:
                empty = "pass"
            elif isinstance(n, ast.Return) and _status(n.value):
                empty = "return 0"
            elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and ast.unparse(n.value.func) in ("sys.exit", "exit", "os._exit") \
                    and n.value.args and not (isinstance(n.value.args[0], ast.Constant) and n.value.args[0].value in (0, None)):
                empty = "pass"
            if empty:
                out.append(Site(n.lineno, at(n.lineno, n.col_offset), at(n.end_lineno, n.end_col_offset), empty, where))
            walk(n, where)
    walk(ast.parse(src), "<module>")
    return out


SHELL = re.compile(r"(?<![\w.$\"'-])(exit|return) ([1-9]\d*)\b")
DIE = re.compile(r"(?:\|\||&&|;|\)|\{|\bthen|\belse|^)\s*(die)\s+(?=[\"'$])")
JS = re.compile(r"\bprocess\.exit\((?!\s*0?\s*\))(?:[^()]|\([^()]*\))*\)|(?<![\w.$])return [1-9]\d*\b|(?<![\w.$])throw (?=[\w(])")


def text_sites(src: str, js: bool, named: bool = False) -> list[Site]:
    """Shell and JavaScript, line by line: comments and here-documents dropped, a self-test's function and the
    top-level `--self-test` branch skipped."""
    out: list[Site] = []
    pos, where, test, here = 0, "<top>", False, None
    for i, raw in enumerate(src.splitlines(keepends=True), 1):
        line, begin = raw.rstrip("\n"), pos
        pos += len(raw)
        if here:
            here = None if line.strip() == here else here
            continue
        m = re.match(r"(?:export )?(?:async )?function\*? (\w+)|(?:export )?const (\w+) = (?:async )?(?:function|\(|\w+ =>)" if js
                     else r"(?:function )?([A-Za-z_]\w*)\s*\(\)\s*[{(]()", line)
        if m:
            where, test = m[1] or m[2], not named and bool(TEST_NAME.search(m[1] or m[2]))
        elif re.match(r"if .*--self-test.*; then" if not js else r"if \(.*--self-test.*\{$", line):
            where, test = "<self-test>", True
        code = re.sub(r"(^|\s)//.*$" if js else r"(^|\s)#.*$", lambda c: " " * len(c[0]), line)
        if not test and not (js and re.match(r"\s*\*|\s*/\*", line)):
            for s in JS.finditer(code) if js else ():
                word = s[0].split(" ")[0]
                out.append(Site(i, begin + s.start(), begin + s.end(), {"throw": "if (0) throw ", "return": "return 0"}.get(word, "process.exit(0)"), where))
            for s in () if js else SHELL.finditer(code):
                out.append(Site(i, begin + s.start(), begin + s.end(), f"{s[1]} 0", where))
            for s in () if js else DIE.finditer(code):
                out.append(Site(i, begin + s.start(1), begin + s.end(1), ":", where))
        if re.match(r"(fi|done|[})])" if not js else r"[})]", line) or (m and not js and re.search(r"[})]\s*$", code)):
            where, test = "<top>", False
        h = None if js else re.search(r"(?<!<)<<-?\s*[\"']?([A-Za-z_]\w*)[\"']?", code)
        here = h[1] if h else None
    return out


def sites(path: str, src: str, named: bool = False) -> dict[str, Site]:
    """The file's sites by key: `function: line`, ` #n` from the second of one text in one function; `named` adds
    those of the functions TEST_NAME leaves out."""
    found = python_sites(src, named) if path.endswith(".py") else text_sites(src, path.endswith(".mjs"), named)
    lines, seen, out = src.splitlines(), Counter(), {}
    for s in sorted(found, key=lambda s: s.start):
        key = f"{s.where}: {lines[s.line - 1].strip()[:160]}"
        seen[key] += 1
        out[key if seen[key] == 1 else f"{key} #{seen[key]}"] = s
    return out


def entry(key: str) -> str:
    """A site as the list names it: its function and a digest of its line. The line itself would be a second
    copy of a tool's text, which the scans of tracked text (a retired path, a host) then read as the list's own."""
    where, _, line = key.partition(": ")
    return f"{where}: {hashlib.sha256(line.encode()).hexdigest()[:10]}"


def neutered(src: str, s: Site) -> str:
    return src[:s.start] + s.empty + src[s.end:]


def tools(root: Path, named: bool = False) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in (root / "tools").rglob("*")
                  if p.suffix in (".py", ".sh", ".mjs") and "__pycache__" not in p.parts
                  and (named or not TEST_NAME.search(p.stem.replace("-", "_"))))


def controls(root: Path) -> dict[str, list[str]]:
    """Each tool's self-test, as the workflow line that starts it spells it."""
    sys.path.insert(0, str(root / "tools/audit/seat"))
    try:
        from selftest_wiring import run_lines
    finally:
        sys.path.pop(0)
    out = {k: v for k, v in CONTROLS.items() if (root / k).is_file()}
    rule = re.compile(r"\b(python3|bash|node)((?: -\w+)*) (tools/[\w./-]+) (--self-test|self-test)((?: --?[\w-]+(?: [\w./-]+)?)*)")
    for wf in sorted((root / ".github/workflows").glob("*.yml")):
        for line in run_lines(wf.read_text()):
            for m in rule.finditer(line):
                out.setdefault(m[3], [m[1], *m[2].split(), m[3], m[4], *m[5].split()])
    return out


def run(cmd: list[str], tree: Path, limit: float) -> str:
    """`green`, `red` or `hung`. No token and no credential reaches a program whose guards are out."""
    env = {k: v for k, v in os.environ.items() if not re.search(r"TOKEN|_PEM|SECRET|GITHUB_(OUTPUT|ENV|STEP_SUMMARY)", k)}
    env.update(PYTHONDONTWRITEBYTECODE="1", GIT_TERMINAL_PROMPT="0")
    p = subprocess.Popen(cmd, cwd=tree, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        return "green" if p.wait(timeout=max(limit, 1)) == 0 else "red"
    except subprocess.TimeoutExpired:
        return "hung"
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def drive(root: Path, work: list[tuple[str, str, Site]], ctl: dict[str, list[str]], jobs: int, budget_s: float,
          clone: Callable[[Path, Path], object], said: Callable[[str], None] = print) -> dict[tuple[str, str], str]:
    """{(path, key): killed | SURVIVED | NOT DRIVEN: why}. One clone per worker; a tool's unedited self-test first."""
    end, out = time.monotonic() + budget_s, {}
    with tempfile.TemporaryDirectory() as d:
        trees: queue.Queue[Path] = queue.Queue()
        jobs = max(1, min(jobs, len(work)))
        for i in range(jobs):
            clone(root, Path(d) / f"w{i}")
            trees.put(Path(d) / f"w{i}")

        def one(path: str, s: Site | None) -> str:
            tree = trees.get()
            try:
                left = end - time.monotonic()
                if left <= 0:
                    return "budget"
                file = tree / path
                src = file.read_text()
                try:
                    if s:
                        file.write_text(neutered(src, s))
                    return run(ctl[path], tree, min(left, LIMIT_S))
                finally:
                    file.write_text(src)
            finally:
                trees.put(tree)
        with ThreadPoolExecutor(jobs) as pool:
            asked = sorted({p for p, _, _ in work if p in ctl})
            null = dict(zip(asked, pool.map(lambda p: one(p, None), asked)))

            def judge(item: tuple[str, str, Site]) -> str:
                path, key, s = item
                if path not in ctl:
                    got = NO_CONTROL
                elif null[path] != "green":
                    got = f"NOT DRIVEN: its self-test is {null[path]} unedited"
                else:
                    r = one(path, s)
                    got = {"green": "SURVIVED", "red": "killed"}.get(r, f"NOT DRIVEN: {r}")
                said(f"  {got.split(':')[0]:<10} {path}:{s.line} {key[:110]}" + (f" ({got.split(': ', 1)[1]})" if ": " in got else ""))
                return got
            out = dict(zip([(p, k) for p, k, _ in work], pool.map(judge, work)))
    return out


def unheld(root: Path) -> list[str]:
    """The tools that hold a refusal and have no control to ask."""
    ctl = controls(root)
    return [p for p in tools(root) if p not in ctl and sites(p, (root / p).read_text())]


def read_bare(text: str | None) -> set[str]:
    return set((json.loads(text) if text else {}).get("no_control", []))


def read_list(text: str | None) -> dict[str, list[str]]:
    return json.loads(text)["untested"] if text else {}


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)


def touched(root: Path, base: str) -> dict[str, set[int]] | None:
    """{file under tools/: lines the diff from the merge base to the working tree wrote}; None when git cannot say."""
    mb = git(root, "merge-base", base, "HEAD")
    diff = git(root, "diff", "-U0", "--no-ext-diff", "--no-color", "-M", mb.stdout.strip(), "--", "tools") if mb.returncode == 0 else mb
    if diff.returncode:
        return None
    sys.path.insert(0, str(HERE.parent / "audit/seat"))
    from shell_hazard import added_lines
    return added_lines(diff.stdout)


def check(root: Path, base: str, budget_s: float, jobs: int, clone: Callable[[Path, Path], object]) -> int:
    lines = touched(root, base)
    if lines is None:
        print(f"refusal_sites: REFUSED: git cannot diff against {base}; nothing was judged", file=sys.stderr)
        return 1
    text = (root / LIST).read_text() if (root / LIST).is_file() else None
    own, bare = read_list(text), read_bare(text)
    mb = git(root, "merge-base", base, "HEAD").stdout.strip()
    was = git(root, "show", f"{mb}:{LIST}")
    old, old_bare = (read_list(was.stdout), read_bare(was.stdout)) if was.returncode == 0 else (own, bare)    # the adopting pull request
    names = {n: o for st, o, n in (x.split("\t") for x in git(root, "diff", "--name-status", "-M", mb, "--", "tools").stdout.splitlines() if x.startswith("R"))}
    rise = [(p, k) for p, ks in own.items() for k in ks if k not in old.get(names.get(p, p), ())]
    for p, k in rise:
        print(f"  RISE       {p} {k}: the list may only fall; give this refusal a self-test arm")
    loose = sorted({p for p in bare if names.get(p, p) not in old_bare} | set(unheld(root)) - bare)
    for p in loose:
        print(f"  NO CONTROL {p}: it holds refusals, no workflow line starts its self-test, and the base does not list it")
    subjects = set(tools(root))
    work = [(p, k, s) for p in sorted(set(lines) & subjects) for k, s in sites(p, (root / p).read_text()).items() if s.line in lines[p]]
    driven = {(p, s.start) for p, _, s in work}
    named = [(p, k, s) for p in sorted(set(lines) & set(tools(root, True))) for k, s in sites(p, (root / p).read_text(), True).items()
             if s.line in lines[p] and (p, s.start) not in driven]
    for p, k, s in named:
        print(f"  BY NAME    {p}:{s.line} {k[:110]} (not driven: the name of its function or file reads as a test's)")
    got = drive(root, work, controls(root), jobs, budget_s, clone) if work else {}
    here = {p: set(map(entry, sites(p, (root / p).read_text()))) for p in own if (root / p).is_file()}
    left = sum(k in here.get(p, ()) for p, ks in own.items() for k in ks)
    free = sum(v == NO_CONTROL for v in got.values())
    bad = [v for v in got.values() if v not in ("killed", NO_CONTROL)]
    print(f"refusal_sites: {len(work)} touched refusal(s), {len(work) - len(bad) - free} held by the tool's self-test, {len(bad)} not, "
          f"{free} in a tool with no control; {len(named)} left out by name; "
          f"{left} old untested, {len(rise)} added to the list; {len(bare)} tools with no control, {len(loose)} new")
    return 1 if bad or rise or loose else 0


def measure(root: Path, only: list[str], jobs: int, clone: Callable[[Path, Path], object]) -> int:
    ctl, subjects = controls(root), tools(root)
    wanted = [p for p in subjects if p in ctl and (not only or p in only)]
    work = [(p, k, s) for p in wanted for k, s in sites(p, (root / p).read_text()).items()]
    got = drive(root, work, ctl, jobs, float("inf"), clone)
    own = read_list((root / LIST).read_text() if (root / LIST).is_file() else None)
    own = {p: [k for k in ks if k in map(entry, sites(p, (root / p).read_text()))] for p, ks in own.items() if p in subjects}
    for p in wanted:
        own[p] = [entry(k) for (q, k), v in got.items() if q == p and v != "killed"]
    write_list(root, own)
    print(f"refusal_sites: {len(work)} site(s) of {len(wanted)} tool(s) driven, {sum(map(len, own.values()))} on the list")
    return 0


def write_list(root: Path, own: dict[str, list[str]]) -> None:
    (root / LIST).write_text(json.dumps({"_comment": COMMENT, "untested": {p: sorted(ks) for p, ks in sorted(own.items()) if ks},
                                         "no_control": unheld(root)},
                                        indent=1, ensure_ascii=False) + "\n")


def scratch(root: Path, dst: Path) -> object:
    sys.path.insert(0, str(HERE))
    from selftest_scope import scratch_clone
    return scratch_clone(root, dst)


def self_test() -> int:
    n = bad = 0

    def ck(name: str, ok: bool, got: object = "") -> None:
        nonlocal n, bad
        n, bad = n + 1, bad + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}{'' if ok else f': {got}'}")

    def texts(path: str, src: str) -> list[str]:
        return [neutered(src, s).splitlines()[s.line - 1].strip() for s in sites(path, src).values()]
    py = ('def f(x):\n    if x:\n        raise ValueError("é")\n    if y: return 2\n    sys.exit("no")\n    return 1 if x else 0\n'
          "def g():\n    return 0\n    return True\n    return n\n    raise\n    sys.exit(0)\n    return 1 if x else 2\n"
          'def self_test():\n    raise X\n\nif __name__ == "__main__":\n    sys.exit(main())\n')
    ck("python: a raise, a status, an exit and a choice between 1 and 0 are emptied; a zero, a value, a bare raise, a self-test and "
       "the entry block are no sites", texts("a.py", py) == ["pass", "if y: return 0", "pass", "return 0"], texts("a.py", py))
    sh = ('die() { echo "$1"; exit 1; }\nf() {\n  [ -n "$1" ] || die "no"  # exit 3\n  cat <<E\nexit 4\nE\n  return 2\n}\n'
          "self_test() {\n  return 5\n}\nx || exit 6; echo \"exit 7\"\nif [ \"$1\" = --self-test ]; then\n  exit 8\nfi\nexit 0\n")
    want = ['die() { echo "$1"; exit 0; }', '[ -n "$1" ] || : "no"  # exit 3', "return 0", 'x || exit 0; echo "exit 7"']
    ck("shell: exit, return and die are emptied; a comment, a here-document, a string and the self-test are no sites",
       texts("a.sh", sh) == want, texts("a.sh", sh))
    js = ("function f () {\n  if (x) throw new Error(1)\n  if (y) return 2\n  return 0 // return 3\n}\nfunction selfTest () {\n  return 4\n}\n"
          "process.exit(bad ? 1 : 0)\nprocess.exit(0)\nprocess.exit(f(1))\n")
    want = ["if (x) if (0) throw new Error(1)", "if (y) return 0", "process.exit(0)", "process.exit(0)"]
    ck("javascript: throw, a status and an exit are emptied; a zero, a comment and the self-test are no sites",
       texts("a.mjs", js) == want, texts("a.mjs", js))
    twice = "def f():\n    raise X\n    raise X\ndef g():\n    raise X\n"
    ck("a key is the function and the line, numbered from the second", list(sites("a.py", twice)) == ["f: raise X", "f: raise X #2", "g: raise X"])
    ck("a line that moved keeps its key", set(sites("a.py", "x = 1\n\n" + twice)) == set(sites("a.py", twice)))
    live = controls(ROOT)
    ck("the workflows' self-test lines are read", live.get("tools/ci/gate.py") == ["python3", "-I", "tools/ci/gate.py", "--self-test"]
       and len(live) > 100, (live.get("tools/ci/gate.py"), len(live)))

    # the lane over a throwaway repository: a tool whose self-test holds one refusal and not the other
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_clone, throwaway_git_init
    tool = ("import sys\ndef main(a):\n    if a == ['bad']:\n        return 1\n    if a == ['odd']:\n        return 2\n    return 0\n"
            "if __name__ == '__main__':\n    if sys.argv[1:] == ['--self-test']:\n        sys.exit(0 if main(['bad']) == 1 else 1)\n"
            "    sys.exit(main(sys.argv[1:]))\n")
    two = entry("main: return 2")
    wf = "jobs:\n  j:\n    steps:\n      - run: python3 -I tools/t.py --self-test\n"
    wiring = (ROOT / "tools/audit/seat/selftest_wiring.py").read_text()
    bare = "def f(x):\n    if x:\n        raise ValueError(x)\n"

    def kept(held: list[str], *more: str) -> str:
        return json.dumps({"untested": {"tools/t.py": held}, "no_control": ["tools/audit/seat/selftest_wiring.py", "tools/u.py", *more]})
    with tempfile.TemporaryDirectory() as d:
        root = Path(d) / "r"
        root.mkdir()
        env = throwaway_git_init(root, "-q", "-b", "main")

        def put(**files: str) -> None:
            for rel, body in {"tools/t.py": tool, ".github/workflows/w.yml": wf, "tools/audit/seat/selftest_wiring.py": wiring,
                              "tools/u.py": bare, "tools/x_fixture.py": bare, LIST: kept([two]), **files}.items():
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                (root / rel).write_text(body)

        def lane(budget: float = 60, **files: str) -> tuple[int, str]:
            put(**files)
            def clone(src: Path, dst: Path) -> None:
                throwaway_git_clone(src, dst, "-q", cwd=src)
                for rel in ("tools/t.py", "tools/u.py", ".github/workflows/w.yml"):
                    (dst / rel).write_text((src / rel).read_text())
            with contextlib.redirect_stdout(io.StringIO()) as buf, contextlib.redirect_stderr(buf):
                rc = check(root, "main", budget, 2, clone)
            out = buf.getvalue()
            put()
            return rc, out
        put()
        for a in (["add", "-A"], ["commit", "-qm", "base"], ["checkout", "-qb", "pr"]):
            subprocess.run(["git", *a], cwd=root, env=env, check=True)
        new = "    if a == ['new']:\n        return 1  # new\n    return 0\nif __name__"
        cases = (
            ("a diff that touches no refusal drives nothing (null control)", {"tools/t.py": tool.replace("import sys", "import sys  # x")}, 60,
             0, "0 touched refusal(s)"),
            ("a new refusal in a function named as a test is printed and counted",
             {"tools/t.py": tool.replace("def main", "def assert_owner(x):\n    raise ValueError(x)\ndef main")}, 60, 0,
             ("BY NAME    tools/t.py:3 assert_owner: raise ValueError(x)", "0 touched refusal(s)", "1 left out by name")),
            ("and so is one in a file named as a test", {"tools/x_fixture.py": bare.replace("(x)\n", "(x)  # x\n")}, 60, 0, ("BY NAME    tools/x_fixture.py:3", "1 left out by name")),
            ("a diff with no such refusal counts none (null control)", {"tools/t.py": tool.replace("import sys", "import sys  # x")}, 60,
             0, "0 left out by name"),
            ("an edited refusal the self-test holds passes (null control)", {"tools/t.py": tool.replace("return 1\n", "return 1  # x\n")}, 60,
             0, "1 touched refusal(s), 1 held"),
            ("a new refusal no arm holds is refused", {"tools/t.py": tool.replace("    return 0\nif __name__", new)}, 60, 1, "SURVIVED"),
            ("an old untested refusal is refused once its line is edited", {"tools/t.py": tool.replace("return 2\n", "return 2  # x\n")}, 60, 1, "SURVIVED"),
            ("a new entry on the list is refused", {LIST: kept([entry("main: return 1"), two])}, 60, 1, "RISE"),
            ("an entry taken off the list passes (null control)", {LIST: kept([])}, 60, 0, "0 old untested, 0 added"),
            ("a self-test that is red unedited leaves the site not driven, and refused",
             {"tools/t.py": tool.replace("return 1\n", "return 3\n")}, 60, 1, "NOT DRIVEN"),
            ("a site past the budget is not driven, and refused", {"tools/t.py": tool.replace("return 1\n", "return 1  # x\n")}, 0, 1, "NOT DRIVEN"),
            ("a touched site of a listed tool with no control is counted, not refused (null control)",
             {"tools/u.py": bare.replace("(x)\n", "(x)  # x\n")}, 60, 0, "1 in a tool with no control"),
            ("a tool whose self-test lost its workflow line is refused", {".github/workflows/w.yml": "jobs: {}\n"}, 60, 1, "NO CONTROL tools/t.py"),
            ("and putting it on the list does not help", {".github/workflows/w.yml": "jobs: {}\n", LIST: kept([two], "tools/t.py")}, 60, 1, "NO CONTROL tools/t.py"),
            ("a new tool with a refusal and no self-test is refused", {"tools/v.py": bare}, 60, 1, "NO CONTROL tools/v.py"),
        )
        for name, files, budget, rc, say in cases:
            got = lane(budget, **files)
            ck(name, got[0] == rc and all(x in got[1] for x in ([say] if isinstance(say, str) else say)), got)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            gone = check(root, "no-such-ref", 1, 1, lambda *_: None)
            (root / LIST).unlink()
            measure(root, [], 2, lambda s, t: throwaway_git_clone(s, t, "-q", cwd=s))
        ck("a base git cannot read is refused", gone == 1)
        ck("measure lists what no arm holds, and nothing else", read_list((root / LIST).read_text()) == {"tools/t.py": [two]},
           (root / LIST).read_text())
    ck("the committed list names tools that stand, sorted", (own := read_list((ROOT / LIST).read_text())) and all((ROOT / p).is_file() for p in own)
       and all(ks == sorted(set(ks)) for ks in own.values()))
    print(f"refusal_sites self-test: {n} checks, {bad} failed")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return self_test()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--base", required=True)
    c.add_argument("--budget-s", type=float, default=1500)
    m = sub.add_parser("measure")
    ls = sub.add_parser("list")
    for s in (m, ls):
        s.add_argument("paths", nargs="*")
    for s in (c, m):
        s.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return check(ROOT, a.base, a.budget_s, a.jobs, scratch)
    if a.cmd == "measure":
        return measure(ROOT, a.paths, a.jobs, scratch)
    own, ctl = read_list((ROOT / LIST).read_text()), controls(ROOT)
    for p in a.paths or tools(ROOT):
        for k, s in sites(p, (ROOT / p).read_text()).items():
            print(f"{'no control' if p not in ctl else 'untested  ' if entry(k) in own.get(p, ()) else 'held      '} {p}:{s.line} {k}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
