#!/usr/bin/env python3
"""Refuse a self-test or control that no CI step runs, or an unindexed instrument.

    python3 -I tools/audit/seat/selftest_wiring.py --check
    python3 -I tools/audit/seat/selftest_wiring.py --self-test

WHY THIS EXISTS. Most of `tools/` is INERT in tests/closure.py (`tools/audit/`,
`tools/pr/`, `tools/policy/` and others), and the scoped gate selects only
`tests/` scripts. So a tool's self-test runs in CI only if a workflow step names
it. When R10-TICK-SELFTEST-CI was cut, 24 of the 32 self-testing files under
`tools/audit/seat/` were named in no workflow. The orchestrator tick was one of
them: #2406 removed a symbol it read, and the crash was first seen in review on
#2422. #2444 then found seven self-tests outside that directory in the same
position, so the rule covers all of `tools/` (#2444's forward-carry).

THE RULE. A file under tools/ (not *.md or *.json) is SELF-TESTING when its
text matches `--self-test` or `self-test)` (a case arm). It is WIRED when some
step of a .github/workflows/*.yml file has a `run:` line, with comments
removed, naming `tools/<path>` and then `self-test` later on that same line.
Comments are removed the way the shell reads them: from a `#` that starts the
line or follows whitespace, to the line's end. The `self-test` must follow the
path within the same command (before the next tools path, `;`, `&` or `|`). So
a comment, a step name, an `env:` value, or a run line that names the file
without its self-test (a `--check` call) does not wire it. Stripping a `#`
inside a quoted string can only make a file read unwired, never wired.

Blind spots, stated: a self-test whose entry point is spelled neither way;
a step that never runs (`if: false`, a job no event triggers); a step whose
exit is ignored (`continue-on-error`, `|| true`).

TWO MORE UNIVERSES (#4630, #4638). (1) A script under dev/ that code under
tools/ names by its path, and that takes `--self-test`, is wired by the same rule:
`UNWIRED dev/...`. Comments and Python docstrings are not code. (2) A file
under tools/ whose name marks it as a control (`self_test`, `selftest`,
`_mutants.`, `_drive.`) and whose text has no self-test spelling must be
started. That is by a run line that hands it to python3, bash, sh or node, or by other
code under tools/ that loads it. Else `UNSTARTED tools/...`. "Loads" is an
import of it, or its name in a call that runs or loads a file (LOADERS),
directly or through a variable; its name in a list or in any other string is
not. Blind spots: a dev/ path put together from parts, and a control whose
name carries none of the marks.

TWO MORE (#5336, #5441, #5442). (3) A program under tests/ that takes
`--self-test` or `--self-check` must be started with that word, by a workflow
run line, by tests/run.sh, or by the program STARTED_BY names, whose code must
still hold the call named there: `UNWIRED tests/...`. (4) A program under
tools/audit/seat/ with no self-test must be a control itself, be loaded by a
tool that has one, or stand in DRIVEN_BY beside the tool whose self-test drives
it: `UNCONTROLLED tools/...`. A tool nothing controls and nothing calls is
deleted, not listed. Blind spot: a tool that loads the file and never drives it
in its own self-test.

THE INDEX RULE (R10-FLY-INSTRUMENTS-SPLIT). The instruments guide is an index,
`tools/audit/seat/INSTRUMENTS.md`, whose lines `- [label](instruments/<f>.md) — `
each link one entry file under `tools/audit/seat/instruments/`. `--check` also
refuses an index line whose file is missing, a file linked twice, an entry
file no index line links, and a line whose label's first backticked name is
not the name the file's entry opens with. It reads the files, not the
scripts: an instrument with no entry at all is outside it.
"""
from __future__ import annotations

import ast
import contextlib
import io
import re
import sys
import tempfile
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOLS = "tools"
SEAT = "tools/audit/seat"
SELF_TEST_RE = re.compile(r"--self-test|self-test\)")
RUN_RE = re.compile(r"^(?P<indent>\s*)(?:-\s+)?run:\s*(?P<rest>.*)$")
COMMENT_RE = re.compile(r"(?:^|(?<=\s))#.*$")
INDEX = f"{SEAT}/INSTRUMENTS.md"
CODE = (".py", ".sh", ".mjs")
LOADERS = {"run", "Popen", "call", "check_call", "check_output", "system", "execv", "execvp",
           "spec_from_file_location", "SourceFileLoader", "import_module", "__import__", "run_path", "run_module"}
CONTROL_RE = re.compile(r"self_?test|_mutants\.|_drive\.")
DEV_RE = re.compile(r"\bdev/[\w./-]+\.(?:py|sh|mjs)\b")
ENTRIES = f"{SEAT}/instruments"
INDEX_RE = re.compile(
    r"^- \[`(?P<name>[^`]+)`[^\]]*\]\((?P<target>instruments/[^)]+\.md)\) — ",
    re.M)
ENTRY_RE = re.compile(r"^- `(?P<name>[^`]+)`", re.M)
# A tests/ program whose control needs no run line of its own: who starts it, and the call that does.
STARTED_BY = {
    "tests/case_select.py": ("tests/entities.py", "case_select.py"),
    "tests/comment_ratchet.py": ("tests/doc_claims.py", "comment_ratchet.gate("),
    "tests/layout.py": ("tests/layout.py", "self_test(ROOT)"),
    "tests/md_tables.mjs": ("tests/md_tables.mjs", "selfTestRc = selfTest()"),
}
# A control that is red today, and whose: printed at every run, started by the group that repairs it, then taken off here.
OWED = {
    "tests/cycle_lane.py": "its payload2x arm is not seen (D11-s1-01, R13-MEASURES-HONEST); about 16 min, so nightly",
}
# A seat tool with no self-test that another tool's self-test runs by path.
DRIVEN_BY = {
    f"{SEAT}/hooks/git_identity.py": f"{SEAT}/hooks_setup.py",
    f"{SEAT}/hooks/seat_interpreter.py": f"{SEAT}/hooks_setup.py",
    f"{SEAT}/wt_sync.sh": f"{SEAT}/ref_privacy.py",
}
INTERPRETER_RE = re.compile(r"\b(?:python3|bash|sh|node)\Z")


def self_testing(root: Path) -> list[str]:
    """Every self-testing file under tools/, relative to it."""
    out: list[str] = []
    for p in sorted((root / TOOLS).rglob("*")):
        if (not p.is_file() or "__pycache__" in p.parts
                or p.suffix in (".md", ".json")):
            continue
        if SELF_TEST_RE.search(p.read_text(errors="replace")):
            out.append(p.relative_to(root / TOOLS).as_posix())
    return out


def parsed(text: str) -> ast.Module | None:
    """The file's ast, None where it does not parse; a warning about its string escapes is not this check's."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        try:
            return ast.parse(text)
        except SyntaxError:
            return None


def code_text(p: Path) -> str:
    """A file's text without comments; a Python file's string constants and names without docstrings."""
    text = p.read_text(errors="replace")
    if p.suffix != ".py":
        mark = r"(?:^|(?<=\s))//.*$" if p.suffix == ".mjs" else r"(?:^|(?<=\s))#.*$"
        return re.sub(mark, "", text, flags=re.M)
    tree = parsed(text)
    if tree is None:
        return text
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(n) is not None:
            n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(tree)


def holds(node: ast.AST, name: str, held: set[str]) -> bool:
    """Whether an expression carries the file <name>, as a string or through a variable in <held>."""
    return any((isinstance(n, ast.Constant) and isinstance(n.value, str)
                and re.search(rf"(?<![\w.-]){re.escape(name)}(?![\w.-])", n.value))
               or (isinstance(n, ast.Name) and n.id in held) for n in ast.walk(node))


def loads(path: str, text: str, name: str) -> bool:
    """Whether the code <text> of <path> imports, runs or loads the file <name>."""
    stem = Path(name).stem
    if stem not in text:  # an import, a run line and a load all spell it: most files end here, unparsed
        return False
    if not path.endswith(".py"):
        return bool(re.search(rf"(?:\b(?:python3|bash|sh|node|source|import|from|spawn\w*|exec\w*)\b|(?:^|\s)\.\s)"
                              rf"[^\n;&|]*(?<![\w.-]){re.escape(name)}(?![\w.-])", text, re.M))
    tree = parsed(text)
    if tree is None:
        return False
    nodes = list(ast.walk(tree))
    for n in nodes:
        if isinstance(n, ast.Import) and any(a.name.split(".")[-1] == stem for a in n.names):
            return True
        if isinstance(n, ast.ImportFrom) and ((n.module or "").split(".")[-1] == stem
                                              or any(a.name == stem for a in n.names)):
            return True
    # A variable holds the file when it is assigned a path expression; a list,
    # tuple, set or dict of names is a register, not a path.
    held: set[str] = set()
    for n in nodes:
        if (isinstance(n, ast.Assign) and not isinstance(n.value, (ast.List, ast.Tuple, ast.Set, ast.Dict))
                and holds(n.value, name, set())):
            held |= {t.id for t in n.targets if isinstance(t, ast.Name)}
    return any(isinstance(n, ast.Call)
               and (n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")) in LOADERS
               and any(holds(x, name, held) for x in [*n.args, *(k.value for k in n.keywords)]) for n in nodes)


def takes_self_test(p: Path, words: tuple[str, ...] = ("--self-test",)) -> bool:
    """Whether a script takes the mode, not only names it: Python compares the word or declares the option, shell
    tests for it or has its case arm. (A script that ignores the word runs nothing under it and exits 0.)"""
    text = code_text(p)
    if p.suffix != ".py":
        word = f"(?:{'|'.join(map(re.escape, words))})"
        return bool(re.search(rf"(?:=|===)\s*['\"]?{word}\b|{word}['\"]?\)|includes\(['\"]{word}", text))
    tree = parsed(text)
    if tree is None:
        return True
    return any((isinstance(n, ast.Compare) or isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "add_argument")
               and any(isinstance(c, ast.Constant) and c.value in words for c in ast.walk(n)) for n in ast.walk(tree))


def controls(root: Path) -> tuple[list[str], list[str]]:
    """(dev/ scripts with a self-test that code under tools/ names, control files under tools/ that no code loads)."""
    code = {p.relative_to(root).as_posix(): code_text(p) for p in sorted((root / TOOLS).rglob("*"))
            if p.is_file() and p.suffix in CODE and "__pycache__" not in p.parts}
    dev = sorted({m for t in code.values() for m in DEV_RE.findall(t)
                  if (root / m).is_file() and takes_self_test(root / m)})
    bare = [f for f in code if CONTROL_RE.search(Path(f).name)
            and not SELF_TEST_RE.search((root / f).read_text(errors="replace"))
            and not any(g != f and loads(g, t, Path(f).name) for g, t in code.items())]
    return dev, bare


def run_lines(workflow: str) -> list[str]:
    """Every line of every `run:` value, comments removed."""
    out: list[str] = []
    lines = workflow.splitlines()
    i = 0
    while i < len(lines):
        m = RUN_RE.match(lines[i])
        i += 1
        if not m:
            continue
        rest = m.group("rest")
        if not re.fullmatch(r"[|>][-+0-9]*\s*(?:#.*)?", rest):
            out.append(rest)
            continue
        key_col = lines[i - 1].index("run:")
        while i < len(lines) and (not lines[i].strip()
                                  or len(lines[i]) - len(lines[i].lstrip()) > key_col):
            out.append(lines[i])
            i += 1
    return [COMMENT_RE.sub("", x) for x in out]


def hands_over(before: str) -> bool:
    """Whether the path that follows `before` on a run line is what an interpreter is handed: the
    words before it, read back over any option, end at one. Word by word, so no line is slow."""
    if not before[-1:].isspace():
        return False
    for word in reversed(before.split()):
        if INTERPRETER_RE.search(word):
            return True
        if len(word) < 2 or word[0] != "-":
            return False
    return False


def wired(root: Path) -> tuple[set[str], set[str]]:
    """(files a run line invokes with `self-test` in the same command: after
    the path, before the next path or a `;`, `&` or `|`; files a run line
    hands to an interpreter)."""
    tested: set[str] = set()
    started: set[str] = set()
    path = re.compile(rf"(?:{TOOLS}|\bdev)/[\w./-]+")
    for wf in sorted((root / ".github" / "workflows").glob("*.yml")):
        for line in run_lines(wf.read_text()):
            hits = list(path.finditer(line))
            for k, m in enumerate(hits):
                end = hits[k + 1].start() if k + 1 < len(hits) else len(line)
                if re.match(r"[^;&|]*?\bself-test\b", line[m.end():end]):
                    tested.add(m.group(0))
                if hands_over(line[:m.start()]):
                    started.add(m.group(0))
    return tested, started


def index_gaps(root: Path) -> list[str]:
    """Every way the guide's index and its entry files disagree."""
    index = root / INDEX
    if not index.is_file():
        return [f"MISSING {INDEX}: the index is gone"]
    gaps: list[str] = []
    linked: set[str] = set()
    for m in INDEX_RE.finditer(index.read_text()):
        target = m.group("target")
        if target in linked:
            gaps.append(f"DUPLICATE {target}: linked by more than one index line")
        linked.add(target)
        entry = root / SEAT / target
        if not entry.is_file():
            gaps.append(f"MISSING {SEAT}/{target}: indexed, no such file")
            continue
        opens = ENTRY_RE.search(entry.read_text())
        if not opens or m.group("name") != opens.group("name"):
            gaps.append(f"MISMATCH {SEAT}/{target}: the index line's name is not "
                        "the one its entry opens with")
    entries = root / ENTRIES
    for p in sorted(entries.glob("*.md")) if entries.is_dir() else []:
        if f"instruments/{p.name}" not in linked:
            gaps.append(f"UNINDEXED {ENTRIES}/{p.name}: no index line links it")
    return gaps


def check(root: Path) -> tuple[list[str], list[str]]:
    tests = self_testing(root)
    tested, _ = wired(root)
    return tests, [t for t in tests if f"{TOOLS}/{t}" not in tested]


def check_controls(root: Path) -> tuple[int, list[str], list[str]]:
    """(controls read, dev/ self-tests no run line starts, tools/ controls nothing starts)."""
    dev, bare = controls(root)
    tested, started = wired(root)
    return len(dev) + len(bare), [d for d in dev if d not in tested], [f for f in bare if f not in started]


def test_controls(root: Path) -> tuple[int, list[str]]:
    """(tests/ programs that take a self-test word, those nothing starts with it)."""
    words = ("--self-test", "--self-check")
    takes = [p.relative_to(root).as_posix() for p in sorted((root / "tests").glob("*"))
             if p.suffix in CODE and p.name != "run.sh" and any(w in p.read_text(errors="replace") for w in words)
             and takes_self_test(p, words)]
    runner = root / "tests" / "run.sh"
    lines = [x for wf in sorted((root / ".github" / "workflows").glob("*.yml")) for x in run_lines(wf.read_text())]
    lines += [COMMENT_RE.sub("", x) for x in runner.read_text().splitlines()] if runner.is_file() else []
    def started(f: str) -> bool:
        if any(re.search(rf"(?<![\w./-]){re.escape(f)}(?![\w./-])[^;&|]*?--self-(?:test|check)\b", x) for x in lines):
            return True
        by, call = STARTED_BY.get(f, ("", ""))
        return bool(by) and (root / by).is_file() and call in code_text(root / by)
    return len(takes), [f for f in takes if not started(f)]


def uncontrolled(root: Path) -> list[str]:
    """Seat programs with no self-test that are no control, that no self-testing tool loads, and that DRIVEN_BY does not place."""
    tested = {f"{TOOLS}/{t}" for t in self_testing(root)}
    text = {f: (root / f).read_text(errors="replace") for f in sorted(tested) if Path(f).suffix in CODE}
    out = []
    for p in sorted((root / SEAT).rglob("*")):
        f = p.relative_to(root).as_posix()
        if p.suffix not in CODE or "__pycache__" in p.parts or f in tested or CONTROL_RE.search(p.name):
            continue
        by = DRIVEN_BY.get(f)
        if by in tested and p.name in code_text(root / by):
            continue
        if not any(p.stem in t and loads(g, code_text(root / g), p.name) for g, t in text.items()):
            out.append(f)
    return out


def report(root: Path) -> int:
    tests, unwired = check(root)
    for name in unwired:
        print(f"  UNWIRED {TOOLS}/{name}: no workflow run line names its self-test")
    print(f"selftest_wiring: {len(tests)} self-testing, "
          f"{len(tests) - len(unwired)} wired, {len(unwired)} unwired")
    read, dev, bare = check_controls(root)
    for name in dev:
        print(f"  UNWIRED {name}: code under {TOOLS}/ names it and no workflow run line names its self-test")
    for name in bare:
        print(f"  UNSTARTED {name}: a control that no workflow run line and no code starts")
    print(f"selftest_wiring: {read} control(s) that need a run line, {len(dev) + len(bare)} without one")
    takes, hand = test_controls(root)
    for name in [h for h in hand if h in OWED]:
        print(f"  OWED {name}: {OWED[name]}")
    hand = [h for h in hand if h not in OWED]
    for name in hand:
        print(f"  UNWIRED {name}: no workflow or tests/run.sh line, and no STARTED_BY program, starts its self-test")
    print(f"selftest_wiring: {takes} tests/ program(s) with a control, {len(hand)} started by hand only")
    free = uncontrolled(root)
    for name in free:
        print(f"  UNCONTROLLED {name}: no self-test, and no tool with one drives it; give it one or delete it")
    print(f"selftest_wiring: {len(free)} seat program(s) with no control")
    gaps = index_gaps(root)
    for gap in gaps:
        print(f"  {gap}")
    print(f"selftest_wiring: {len(gaps)} index gap(s)")
    return 1 if unwired or dev or bare or hand or free or gaps else 0


def self_test() -> int:
    passed = failed = 0

    def ck(name: str, ok: bool) -> None:
        nonlocal passed, failed
        passed, failed = passed + ok, failed + (not ok)
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    def tree(workflow: str, files: dict[str, str]) -> Path:
        root = Path(tempfile.mkdtemp())
        (root / ".github" / "workflows").mkdir(parents=True)
        (root / ".github" / "workflows" / "ci.yml").write_text(workflow)
        for name, body in files.items():
            p = root / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body)
        return root

    seat = "tools/audit/seat"
    st = {f"{seat}/a.py": "if argv == ['--self-test']: pass\n"}
    # A consistent guide: two index lines, each linking the file whose entry
    # opens with its name, beside prose lines the index rule does not read.
    guide = {
        f"{seat}/INSTRUMENTS.md": "# Instruments\n\nProse, `a.py`.\n\n"
        "- [`a.py`](instruments/a.py.md) — does a\n"
        "- [`b.sh` (tools/pr/)](instruments/b.sh.md) — does b\n",
        f"{seat}/instruments/a.py.md": "# `a.py`\n\n- `a.py` — does a. When: x.\n",
        f"{seat}/instruments/b.sh.md": "# `b.sh`\n\n- `b.sh` (tools/pr/) — does b.\n",
    }
    head = "jobs:\n  j:\n    steps:\n"
    cases = [
        ("an inline run line wires it (null control)", True,
         head + f"      - run: python3 -I {seat}/a.py --self-test\n"),
        ("a block run line wires it (null control)", True,
         head + "      - name: x\n        run: |\n          set -o pipefail\n"
         f"          python3 {seat}/a.py --self-test | tee t\n"),
        ("a comment line naming it does not", False,
         head + f"      # python3 {seat}/a.py --self-test\n      - run: true\n"),
        ("a shell comment inside the run block does not", False,
         head + "      - run: |\n"
         f"          # {seat}/a.py --self-test\n          true\n"),
        ("a trailing comment on a run line does not", False,
         head + f"      - run: true  # {seat}/a.py --self-test\n"),
        ("a run line naming it without its self-test does not", False,
         head + f"      - run: python3 {seat}/a.py --check\n"),
        ("a step name naming it does not", False,
         head + f"      - name: {seat}/a.py --self-test\n        run: true\n"),
        ("a basename alone does not (the rule wants the path)", False,
         head + f"      - run: cd {seat} && python3 a.py --self-test\n"),
        ("a sibling's self-test on the line does not wire it", False,
         head + f"      - run: python3 {seat}/ab.py --self-test\n"),
        ("a self-test that belongs to the next command on the line does not", False,
         head + f"      - run: python3 {seat}/a.py --check; {seat}/b.sh --self-test\n"),
        ("nor one after a pipe", False,
         head + f"      - run: python3 {seat}/a.py | grep self-test\n"),
        ("the block ends at its indentation: a later step's text is not run", False,
         head + "      - run: |\n          true\n      - name: n\n"
         f"        env:\n          X: {seat}/a.py --self-test\n"),
    ]
    for name, want, wf in cases:
        _, unwired = check(tree(wf, st))
        ck(name, (unwired == []) == want)
    # The widened scope: a file outside the seat directory, and a nested one
    # under it, are wired by the same rule, and an unmentioned one is not.
    for name, want, rel, wf in (
        ("a file outside tools/audit/seat/ is wired by its run line", True,
         "tools/pr/head_note.py",
         head + "      - run: python3 -I tools/pr/head_note.py --self-test\n"),
        ("a nested file is wired by its run line", True,
         "tools/policy/record-predicate/x.py",
         head + "      - run: python3 -I tools/policy/record-predicate/x.py --self-test\n"),
        ("a file under another tools/ directory with no run line is unwired", False,
         "tools/coverage/partition.py", head + "      - run: true\n"),
    ):
        _, unwired = check(tree(wf, {rel: "if argv == ['--self-test']: pass\n"}))
        ck(name, (unwired == []) == want)
    tests, unwired = check(tree(head + "      - run: true\n", {
        **st,
        f"{seat}/b.sh": "case $1 in --self-test) ;; esac\n",
        f"{seat}/c.sh": "self-test) exit 0 ;;\n",
        f"{seat}/d.py": "print('no entry point')\n",
        f"{seat}/e.md": "--self-test\n",
        "tools/pr/f.py": "if argv == ['--self-test']: pass\n",
        "tools/policy/g.json": "--self-test\n",
        "tools/coverage/__pycache__/h.py": "--self-test\n",
    }))
    ck("the enumeration takes --self-test and a case arm at any tools/ path, "
       "not a file without one, a .md or .json, or a __pycache__ file",
       tests == ["audit/seat/a.py", "audit/seat/b.sh", "audit/seat/c.sh", "pr/f.py"]
       and unwired == tests)
    # The two control universes, each graded on report()'s exit and its line.
    d, c = "dev/audit/rca/d.py", f"{seat}/x_mutants.py"
    ds = "dev/audit/rca/d.sh"
    has = "if argv == ['--self-test']: pass\n"
    names_d = {d: has, "tools/pr/u.py": f"P = '{d}'\n"}
    ctl = {c: "print('kill')\n"}
    for name, want, wf, files in (
        ("a dev/ self-test that a tool names, on no run line, is refused", f"UNWIRED {d}", "", names_d),
        ("a dev/ script on a run line without its self-test is refused", f"UNWIRED {d}", f"python3 -I {d} --check", names_d),
        ("a dev/ self-test on a run line is wired (null)", None, f"python3 -I {d} --self-test", names_d),
        ("a dev/ self-test named only in a docstring or a comment is no subject (null)", None, "",
         {d: has, "tools/pr/u.py": f'"""See {d}."""\n# {d}\n', "tools/pr/u.sh": f"case $1 in a) : ;; esac  # {d}\n"}),
        ("a dev/ self-test that code under a docstring names is a subject", f"UNWIRED {d}", "",
         {d: has, "tools/pr/u.py": f'"""Doc."""\nP = "{d}"\n'}),
        ("a dev/ self-test that an unparsable file names is a subject", f"UNWIRED {d}", "",
         {d: has, "tools/pr/u.py": f"P = '{d}' (\n"}),
        ("a named dev/ script with no self-test is no subject (null)", None, "", {**names_d, d: "pass\n"}),
        ("a named dev/ script that only passes the word on is no subject (null)", None, "",
         {**names_d, d: "run(['a.py', '--self-test'])\nif '--self-test' + x: pass\n"}),
        ("a named dev/ script that does not parse is refused, not passed over", f"UNWIRED {d}", "", {**names_d, d: "--self-test (\n"}),
        ("a named dev/ script that declares the option is refused", f"UNWIRED {d}", "", {**names_d, d: "p.add_argument('--self-test')\n"}),
        ("a named dev/ shell script that tests for the word is refused", f"UNWIRED {ds}", "",
         {ds: '[ "$1" = --self-test ] && exit 0\n', "tools/pr/u.py": f"P = '{ds}'\n"}),
        ("a named dev/ shell script that hands the word to another is no subject (null)", None, "",
         {ds: "python3 a.py --self-test\n", "tools/pr/u.py": f"P = '{ds}'\n"}),
        ("a tests/ self-test on no run line is refused", "UNWIRED tests/g.py", "", {"tests/g.py": has}),
        ("a tests/ --self-check on no run line is refused", "UNWIRED tests/g.py", "",
         {"tests/g.py": "p.add_argument('--self-check')\n"}),
        ("a tests/ program run without its word is refused", "UNWIRED tests/g.py", "python3 tests/g.py", {"tests/g.py": has}),
        ("a longer path that ends in its name does not start it", "UNWIRED tests/g.py", "python3 x/tests/g.py --self-test", {"tests/g.py": has}),
        ("a tests/ self-test on a run line is wired (null)", None, "python3 tests/g.py --self-test", {"tests/g.py": has}),
        ("a tests/ self-test that tests/run.sh starts is wired (null)", None, "",
         {"tests/g.py": has, "tests/run.sh": "run_always python3 tests/g.py --self-test\n"}),
        ("a tests/run.sh comment does not start one", "UNWIRED tests/g.py", "",
         {"tests/g.py": has, "tests/run.sh": "# python3 tests/g.py --self-test\n"}),
        ("a tests/ program that only names the word is no subject (null)", None, "", {"tests/g.py": "print('--self-test')\n"}),
        ("a STARTED_BY program whose starter lost the call is refused", "UNWIRED tests/layout.py", "", {"tests/layout.py": has}),
        ("a STARTED_BY program whose starter holds the call is wired (null)", None, "",
         {"tests/layout.py": has + "self_test(ROOT)\n"}),
        ("an OWED control is printed and refuses nothing (null)", None, "", {"tests/cycle_lane.py": has}),
        ("a seat program with no self-test is refused", f"UNCONTROLLED {seat}/n.sh", "", {f"{seat}/n.sh": "echo x\n"}),
        ("one that another program without a self-test loads is refused", [f"UNCONTROLLED {seat}/m.py", f"UNCONTROLLED {seat}/n.py"], "",
         {f"{seat}/n.py": "x = 1\n", f"{seat}/m.py": "import n\n"}),
        ("one that a self-testing tool only names is refused", f"UNCONTROLLED {seat}/n.py",
         f"python3 {seat}/m.py --self-test", {f"{seat}/n.py": "x = 1\n", f"{seat}/m.py": has + f"L = ['{seat}/n.py']\n"}),
        ("one that a self-testing tool loads is controlled (null)", None, f"python3 {seat}/m.py --self-test",
         {f"{seat}/n.py": "x = 1\n", f"{seat}/m.py": has + "import n\n"}),
        ("one that DRIVEN_BY places is controlled while its driver names it (null)", None, f"python3 {seat}/ref_privacy.py --self-test",
         {f"{seat}/wt_sync.sh": "echo x\n", f"{seat}/ref_privacy.py": has + "P = 'wt_sync.sh'\n"}),
        ("one that DRIVEN_BY places is refused when its driver drops it", f"UNCONTROLLED {seat}/wt_sync.sh",
         f"python3 {seat}/ref_privacy.py --self-test", {f"{seat}/wt_sync.sh": "echo x\n", f"{seat}/ref_privacy.py": has}),
        ("a seat program outside code is no subject (null)", None, "", {f"{seat}/n.json": "{}\n"}),
        ("a control that nothing starts is refused", f"UNSTARTED {c}", "", ctl),
        ("a control named only in a list is refused", f"UNSTARTED {c}", "", {**ctl, "tools/pr/u.py": f"L = ['{c}']\nfor x in L: print(x)\n"}),
        ("a control whose list goes to a call is refused: the list is a register", f"UNSTARTED {c}", "",
         {**ctl, "tools/pr/u.py": f"import subprocess\nL = ['{c}']\nsubprocess.run(['git', 'add', *L])\n"}),
        ("a control named only in a message is refused", f"UNSTARTED {c}", "", {**ctl, "tools/pr/u.py": f"print('see {c}')\n"}),
        ("a control a run line reads but does not start is refused", f"UNSTARTED {c}", f"grep x {c}", ctl),
        ("a control after an interpreter's own argument is refused", f"UNSTARTED {c}", f"bash x {c}", ctl),
        ("a control on a run line without --self-test is started (null)", None, f"python3 -I {c}", ctl),
        ("a control that code imports is started (null)", None, "", {**ctl, "tools/pr/u.py": "import x_mutants\n"}),
        ("a control that code imports from is started (null)", None, "", {**ctl, "tools/pr/u.py": "from x_mutants import y\n"}),
        ("a control that an unparsable file names is refused", f"UNSTARTED {c}", "", {**ctl, "tools/pr/u.py": "import x_mutants (\n"}),
        ("a control that code runs by path is started (null)", None, "",
         {**ctl, "tools/pr/u.py": f"import subprocess\nP = R / '{c}'\nsubprocess.run(['python3', P])\n"}),
        ("a control that a shell script runs is started (null)", None, "", {**ctl, "tools/pr/u.sh": f"python3 {c}\n"}),
        ("a control that a shell comment names is refused", f"UNSTARTED {c}", "", {**ctl, "tools/pr/u.sh": f"# python3 {c}\n"}),
    ):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = report(tree(head + f"      - run: {wf or 'true'}\n", {**files, **guide}))
        said = [x.split(":")[0].strip() for x in out.getvalue().splitlines() if re.match(r"  UN(WIRED|STARTED|CONTROLLED) ", x)]
        ck(f"{name} (rc={rc})", (rc, said) == ((1, [want] if isinstance(want, str) else want) if want else (0, [])))
    # The index rule: the consistent guide is clean (null control), and each
    # perturbation is named by its own gap -- deleting one index line is the
    # owner's mutant for this rule.
    idx = f"{seat}/INSTRUMENTS.md"
    a_line = "- [`a.py`](instruments/a.py.md) — does a\n"
    for name, edit, want in (
        ("a consistent index and entry set has no gap (null control)", {}, []),
        ("deleting one index line leaves its file unindexed",
         {idx: guide[idx].replace(a_line, "")},
         [f"UNINDEXED {seat}/instruments/a.py.md"]),
        ("an index line whose file is gone is refused",
         {f"{seat}/instruments/a.py.md": None},
         [f"MISSING {seat}/instruments/a.py.md"]),
        ("a file linked twice is refused",
         {idx: guide[idx] + a_line}, ["DUPLICATE instruments/a.py.md"]),
        ("a line naming another instrument than its file's entry is refused",
         {idx: guide[idx].replace("[`a.py`]", "[`z.py`]")},
         [f"MISMATCH {seat}/instruments/a.py.md"]),
        ("an entry file no line links is refused",
         {f"{seat}/instruments/c.py.md": "# `c.py`\n\n- `c.py` — c.\n"},
         [f"UNINDEXED {seat}/instruments/c.py.md"]),
        ("a missing index is refused", {idx: None}, [f"MISSING {idx}"]),
    ):
        files = {**guide, **edit}
        root = tree("", {k: v for k, v in files.items() if v is not None})
        gaps = index_gaps(root)
        ck(name, [g.split(":")[0] for g in gaps] == want)
    # The refusal is report()'s exit code, which `--check` returns: grade it,
    # not only check()'s list (a `return 0` there passed every check above).
    for name, want, wf in ((
            "--check exits 1 on an unwired file", 1, head + "      - run: true\n"), (
            "--check exits 0 when every file is wired (null control)", 0,
            head + f"      - run: python3 -I {seat}/a.py --self-test\n")):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = report(tree(wf, {**st, **guide}))
        ck(f"{name} (rc={rc})", rc == want
           and f", {want} unwired" in out.getvalue())
    wf = head + f"      - run: python3 -I {seat}/a.py --self-test\n"
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = report(tree(wf, {**st, **guide, idx: guide[idx].replace(a_line, "")}))
    ck(f"--check exits 1 on an index gap when every file is wired (rc={rc})",
       rc == 1 and "1 index gap(s)" in out.getvalue())
    print(f"selftest_wiring self-test: {passed + failed} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return self_test()
    if argv == ["--check"]:
        return report(ROOT)
    print(__doc__.split("\n\n")[0], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
