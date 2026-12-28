#!/usr/bin/env python3
"""Shared guard for a mutant harness that rewrites a tracked file in place.

A harness that mutates a tracked file and restores it in `finally` leaves the
mutant behind when it is killed (a tool timeout is SIGTERM), so the next run
measures the mutant or refuses on a dirty tree. `guarded(paths)` closes that:

  start   every path must equal `git show HEAD:<path>` byte for byte, else the
          harness exits 2 naming the file, before any mutant is applied;
  signal  SIGTERM and SIGINT restore every path from HEAD's blob, then exit
          128+signal;
  exit    the normal exit restores too; each file's sha256 is then compared with
          HEAD's blob and a mismatch exits 1, naming the file.

`scratch=` lists untracked files the harness writes beside the source (a
`_mutant_*.py` copy, a probe); they are removed on restore and need not exist.
The mutants stay in the working tree: a `git archive` copy fails the #363
recorded_at check on every mutant.

    from mutant_guard import arm, guarded
    arm(["tools/x.py"])            # at the top of main(); the exit hook restores
    with guarded(["tools/x.py"]):  # or around a block
        ...mutate, run, restore as before...

`select(mutants, wanted)` is the drivers' one selector: a wanted name that
matches no mutant exits 2, and no names selects all.

`--check` reads every tracked `.py` under `CORPUS` and names two defects:

  guard      a `finally` writes a file, directly or through a function of the
             same module (a `def` or a `name = lambda`) one call deep, and the module does not import this one
             and call `arm` or `guarded`. A write is `write_text`,
             `write_bytes`, `open` in a mode with `w`, `x` or `r+`,
             `shutil.copy*`, `shutil.move`, `os.replace`, or a git `checkout`
             or `restore` (as argument words or in a command string, f-strings
             included). Append mode does not count: it restores nothing.
  selection  the module uses the guard and slices `sys.argv` without calling
             `select`.

Arming and exemptions are judged per file, not per `finally` or per restore: one
`arm` call anywhere in a module covers all of it, and one exemption covers
every `finally` in its file.

It exits 1 on a defect not in `EXEMPT`, on a file it cannot parse, on an empty
corpus and on an exemption that no longer matches a defect. The audit rounds are
outside the corpus: they are a round's evidence, not drivers run again.

    python3 dev/audit/harnesses/mutant_guard.py --check
    python3 dev/audit/harnesses/mutant_guard.py --self-test
"""
from __future__ import annotations

import ast
import atexit
import contextlib
import hashlib
import io
import operator
import os
import signal
import subprocess
import sys
from pathlib import Path



def _repo_root() -> Path:
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    here = Path(__file__).resolve().parent
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise SystemExit("mutant_guard: no repo root above " + str(here))


ROOT = _repo_root()
REFUSE_RC = 2
MISMATCH_RC = 1
CORPUS = ("dev/audit/harnesses", "tools/audit/seat")
_H = "dev/audit/harnesses/"
_COPY = "its finally writes only in a temporary copy of the tree"
#: (path, defect, reason)
EXEMPT = (
    (_H + "owner_only_mutants.py", "guard", _COPY + " (a detached worktree)"),
    (_H + "r10_anchor_vacuous.py", "guard", _COPY + " (clone_tree); --strike records a ledger and is meant to stay"),
    (_H + "r10_mutant_skip/null_drive.py", "guard", _COPY + " (clone_tree)"),
    (_H + "r10_replay_real_day_mutants.py", "guard", _COPY + " (copytree)"),
    (_H + "r11_owner_cooling_autoreturn_mutants.py", "guard", _COPY + " (git archive)"),
    (_H + "r11_owner_fault_hold_mutants.py", "guard", _COPY + " (git archive)"),
    ("tools/audit/seat/mutant_run.py", "selection", "argparse reads the slice, and probe_mutants refuses an undrawn --mutant name rc 2"),
)


def _die(msg: str, rc: int) -> None:
    print(msg, file=sys.stderr, flush=True)
    os._exit(rc)


def _head_blob(rel: str, root: Path) -> bytes:
    r = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True)
    if r.returncode:
        _die(f"mutant_guard: {rel} is not tracked at HEAD", REFUSE_RC)
    return r.stdout


def _rel(p: str | Path, root: Path) -> str:
    p = Path(p)
    return str(p.relative_to(root) if p.is_absolute() else p)


def restore(rels: list[str], scratch: list[Path], root: Path = ROOT) -> list[str]:
    """Write HEAD's blob back to each path; return those whose sha256 still differs."""
    bad = []
    for rel in rels:
        blob = _head_blob(rel, root)
        target = root / rel
        if not target.exists() or target.read_bytes() != blob:
            target.write_bytes(blob)
        if hashlib.sha256(target.read_bytes()).hexdigest() != hashlib.sha256(blob).hexdigest():
            bad.append(rel)
    for s in scratch:
        Path(s).unlink(missing_ok=True)
    return bad


def arm(paths, scratch=(), root: Path = ROOT):
    """Check, install the handlers and the exit hook; return the `finish` that restores and verifies.

    A harness whose `main` has many returns calls `arm(...)` first and relies
    on the exit hook; `guarded` is the same around a block."""
    root = Path(root)
    rels = [_rel(p, root) for p in paths]
    scr = [Path(s) for s in scratch]
    dirty = [r for r in rels if not (root / r).exists() or (root / r).read_bytes() != _head_blob(r, root)]
    if dirty:
        _die("mutant_guard: refusing, differs from HEAD (a killed run left a mutant?): "
             + ", ".join(dirty), REFUSE_RC)
    old = {}

    def finish():
        if not old:
            return
        bad = restore(rels, scr, root)
        for sg, h in old.items():
            signal.signal(sg, h)
        old.clear()
        if bad:
            _die("mutant_guard: sha256 differs from HEAD after restore: " + ", ".join(bad), MISMATCH_RC)

    def on_signal(signum, _frame):
        bad = restore(rels, scr, root)
        _die("mutant_guard: signal %d, restored %s%s" % (signum, ", ".join(rels),
             "; MISMATCH: " + ", ".join(bad) if bad else ""), MISMATCH_RC if bad else 128 + signum)

    old.update({sg: signal.signal(sg, on_signal) for sg in (signal.SIGTERM, signal.SIGINT)})
    atexit.register(finish)
    return finish


@contextlib.contextmanager
def guarded(paths, scratch=(), root: Path = ROOT):
    finish = arm(paths, scratch, root)
    try:
        yield
    finally:
        finish()


def select(mutants, wanted, name=lambda m: m, match=operator.eq) -> list:
    """The mutants `wanted` names, in their own order; all of them when it names none.

    `name` gives a mutant's name and `match(name, wanted)` is the driver's own
    rule (exact by default). A wanted name that matches nothing exits 2."""
    mutants, wanted = list(mutants), list(wanted)
    unknown = [w for w in wanted if not any(match(name(m), w) for m in mutants)]
    if unknown:
        print("mutant_guard: no mutant matches: " + ", ".join(unknown), file=sys.stderr, flush=True)
        sys.exit(REFUSE_RC)
    return [m for m in mutants if not wanted or any(match(name(m), w) for w in wanted)]


def _called(call: ast.Call) -> tuple[str, str]:
    """(receiver, name) of a call: ("shutil", "copy") or ("", "open")."""
    f = call.func
    if isinstance(f, ast.Attribute):
        return (f.value.id if isinstance(f.value, ast.Name) else "?"), f.attr
    return "", f.id if isinstance(f, ast.Name) else ""


_CMD_SEPS = (";", "&", "|", "(")


def _has_git_restore(line: str) -> bool:
    """True when `line` starts a `git [-C dir] [-c k=v] checkout|restore` command.

    Linear-time O(n) token scan replacing the backtracking regex (CodeQL py/redos).
    """
    segments = [line]
    for sep in _CMD_SEPS:
        segments = [part for seg in segments for part in seg.split(sep)]
    for seg in segments:
        words = seg.split()
        if not words or words[0] != "git":
            continue
        idx = 1
        while idx + 1 < len(words) and words[idx] in ("-C", "-c"):
            idx += 2
        if idx < len(words) and words[idx] in ("checkout", "restore"):
            # Require a following token or trailing whitespace in the segment,
            # matching the original `(?:checkout|restore)\s` boundary.
            if idx + 1 < len(words) or (seg and seg[-1].isspace()):
                return True
    return False


def _writes(call: ast.Call) -> bool:
    on, fn = _called(call)
    if fn in ("write_text", "write_bytes") or (on, fn) in (("os", "replace"), ("shutil", "move")):
        return True
    if on == "shutil" and fn.startswith("copy"):
        return True
    if fn == "open" and on != "os":
        # open(path, mode) and io.open take the mode second; path.open takes it first.
        at = 1 if on in ("", "io") else 0
        modes = [k.value for k in call.keywords if k.arg == "mode"] + call.args[at:at + 1]
        return any(isinstance(m, ast.Constant) and isinstance(m.value, str)
                   and ("w" in m.value or "x" in m.value or "r+" in m.value or "rb+" in m.value) for m in modes)
    nodes = [c for a in call.args for c in ast.walk(a)]
    words = [c.value for c in nodes if isinstance(c, ast.Constant) and isinstance(c.value, str)]
    # An f-string is one command: each `{...}` in it reads as a single word.
    lines = words + ["".join(str(v.value) if isinstance(v, ast.Constant) else "X" for v in c.values)
                     for c in nodes if isinstance(c, ast.JoinedStr)]
    return (("git" in words or "git" in fn) and bool({"checkout", "restore"} & set(words))) \
        or any(_has_git_restore(line) for line in lines)


def _calls(nodes) -> list[ast.Call]:
    return [c for n in nodes for c in ast.walk(n) if isinstance(c, ast.Call)]


def defects(tree: ast.Module) -> list[str]:
    """Which of `guard` and `selection` one module has."""
    modules, names = set(), {}
    funcs: dict[str, list] = {}  # name -> the bodies a bare `x()` may run
    methods: dict[str, list] = {}  # the same for `self.x()`
    of_class = {id(f) for c in ast.walk(tree) if isinstance(c, ast.ClassDef) for f in c.body}
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            modules |= {a.asname or a.name for a in n.names if a.name == "mutant_guard"}
        elif isinstance(n, ast.ImportFrom) and n.module == "mutant_guard":
            names.update({a.asname or a.name: a.name for a in n.names})
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            (methods if id(n) in of_class else funcs).setdefault(n.name, []).extend(n.body)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(n.value, ast.Lambda):
            for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                if isinstance(t, ast.Name):
                    funcs.setdefault(t.id, []).append(n.value.body)
    used = {names.get(fn) if not on else fn if on in modules else None for on, fn in map(_called, _calls([tree]))}
    armed = bool(used & {"arm", "guarded"})

    def writes(call: ast.Call) -> bool:
        on, fn = _called(call)
        helpers = funcs.get(fn, []) if not on else methods.get(fn, []) if on == "self" else []
        return _writes(call) or any(_writes(c) for c in _calls(helpers))

    out = []
    if not armed and any(writes(c) for t in ast.walk(tree) if isinstance(t, (ast.Try, ast.TryStar))
                         for c in _calls(t.finalbody)):
        out.append("guard")
    sliced = any(isinstance(n, ast.Subscript) and isinstance(n.slice, ast.Slice)
                 and ast.unparse(n.value) == "sys.argv" for n in ast.walk(tree))
    if armed and sliced and "select" not in used:
        out.append("selection")
    return out


def check(root: Path = ROOT, exempt=EXEMPT) -> int:
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *CORPUS], capture_output=True, check=True)
    files = [f for f in r.stdout.decode().split("\0") if f.endswith(".py")]
    found, unread = set(), []
    for rel in files:
        try:
            tree = ast.parse((Path(root) / rel).read_bytes(), rel)
        except (OSError, SyntaxError, ValueError) as err:
            unread.append(f"{rel}: cannot parse ({type(err).__name__})")
            continue
        found |= {(rel, d) for d in defects(tree)}
    listed = {(p, d) for p, d, _reason in exempt}
    bad = [f"{p}: {d}" for p, d in sorted(found - listed)]
    stale = [f"{p}: stale exemption, no `{d}` defect" for p, d in sorted(listed - found)]
    empty = [] if files else ["no tracked .py under " + " or ".join(CORPUS)]
    for line in empty + unread + bad + stale:
        print(line)
    print(f"mutant_guard --check: {len(files)} files, {len(bad)} defect(s), {len(unread)} unreadable, "
          f"{len(stale)} stale exemption(s), {len(found & listed)} exempt")
    return 1 if empty or unread or bad or stale else 0


def _self_test() -> int:
    import shutil
    import tempfile
    import time
    fails = 0

    def check(name: str, ok: bool) -> None:
        nonlocal fails
        fails += not ok
        print(("  ok   " if ok else "  FAIL ") + name)

    tmp = Path(tempfile.mkdtemp(prefix="mutguard-"))
    try:
        sys.path.insert(0, str(ROOT / "tests"))
        from throwaway_git import throwaway_git_init
        env = throwaway_git_init(tmp, "-q")
        git = lambda *a: subprocess.run(["git", "-C", str(tmp), *a], check=True, capture_output=True, env=env)  # noqa: E731
        (tmp / "f.txt").write_text("clean\n")
        git("add", "f.txt")
        git("commit", "-q", "-m", "x")
        head = hashlib.sha256(b"clean\n").hexdigest()
        here = str(Path(__file__).resolve().parent)

        def drive(body: str, sig=None, start_dirty=False):
            if start_dirty:
                (tmp / "f.txt").write_text("MUTANT\n")
            code = ("import sys, time\nsys.path.insert(0, %r)\nfrom mutant_guard import guarded\n"
                    "from pathlib import Path\nroot = Path(%r)\nwith guarded(['f.txt'], root=root):\n%s\n"
                    % (here, str(tmp), body))
            p = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            if sig:
                for _ in range(100):
                    if (tmp / "f.txt").read_text() == "MUTANT\n":
                        break
                    time.sleep(0.1)
                p.send_signal(sig)
            _out, err = p.communicate(timeout=60)
            return p.returncode, err

        sha = lambda: hashlib.sha256((tmp / "f.txt").read_bytes()).hexdigest()  # noqa: E731
        rc, _ = drive("    (root/'f.txt').write_text('MUTANT\\n')\n    (root/'f.txt').write_text('clean\\n')")
        check("null: a clean tree runs and ends at HEAD's digest", rc == 0 and sha() == head)
        rc, _ = drive("    (root/'f.txt').write_text('MUTANT\\n')")
        check("a body that never restores is restored on exit", rc == 0 and sha() == head)
        rc, _ = drive("    (root/'f.txt').write_text('MUTANT\\n'); time.sleep(60)", sig=signal.SIGTERM)
        check("SIGTERM mid-mutant leaves the file at HEAD's digest, rc 143", rc == 143 and sha() == head)
        rc, _ = drive("    (root/'f.txt').write_text('MUTANT\\n'); time.sleep(60)", sig=signal.SIGINT)
        check("SIGINT mid-mutant leaves the file at HEAD's digest, rc 130", rc == 130 and sha() == head)
        rc, err = drive("    print('RAN')", start_dirty=True)
        check("a planted leftover mutant refuses rc 2 naming the file", rc == 2 and "f.txt" in err)
        check("the refusal leaves the planted file as found", (tmp / "f.txt").read_text() == "MUTANT\n")
        _selector_checks(check)
        _git_restore_checks(check)
        _rule_checks(check, tmp / "planted", throwaway_git_init)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("MUTANT GUARD SELF-TEST " + ("FAILED" if fails else "PASSED"))
    return 1 if fails else 0


def _git_restore_checks(check) -> None:
    import time
    positives = (
        "git checkout -- f.py",
        "git restore f.py",
        "git -C /repo checkout -- f.py",
        "git -c core.autocrlf=false -C /repo restore f.py",
        "git\t-C\tdir\tcheckout\tf.py",
        "echo ok; git checkout -- f.py",
        "echo ok && git restore f.py",
        "echo ok | (git -C d checkout f.py)",
        "git checkout ",
    )
    negatives = (
        "git status -- f.py",
        "git -C /repo status -- f.py",
        "git checkout",
        "git restore",
        "echo git checkout -- f.py",
        "mygit checkout -- f.py",
        "git -C /repo diff checkout -- f.py",
        "git -C dir; echo checkout f.py",
    )
    check("_has_git_restore matches positive forms", all(_has_git_restore(s) for s in positives))
    check("null: _has_git_restore rejects non-restore forms", not any(_has_git_restore(s) for s in negatives))
    adv = "git" + "\t-C\t" * 5000 + "status"
    adv_args = "git" + "\t-C\tdir" * 5000 + "\tstatus"
    adv_hit = "git" + "\t-C\tdir" * 5000 + "\tcheckout\tf.py"
    t0 = time.perf_counter()
    got = (_has_git_restore(adv), _has_git_restore(adv_args), _has_git_restore(adv_hit))
    dt_ms = (time.perf_counter() - t0) * 1000.0
    check(f"_has_git_restore handles adversarial git\\t-C\\t repetition in linear time ({dt_ms:.2f} ms)",
          got == (False, False, True) and dt_ms < 50.0)


def _selector_checks(check) -> None:
    def rc_of(*args, **kw):
        try:
            return select(*args, **kw)
        except SystemExit as err:
            return err.code

    with contextlib.redirect_stderr(io.StringIO()) as said:
        unknown = rc_of(["a", "b"], ["a", "nope"])
    check("an unknown name exits 2 naming it", unknown == 2 and "nope" in said.getvalue())
    check("null: a known name selects one", rc_of(["a", "b"], ["b"]) == ["b"])
    check("null: no names selects all", rc_of(["a", "b"], []) == ["a", "b"])
    pairs = [("alpha one", 1), ("beta two", 2)]
    check("a driver's own name and match rule selects",
          rc_of(pairs, ["two"], name=lambda m: m[0], match=lambda n, w: w in n) == pairs[1:])


def _rule_checks(check, repo: Path, init) -> None:
    """`check` over a planted repository: one plant per defect, root and refusal."""
    h, s, rounds = "dev/audit/harnesses/", "tools/audit/seat/", "dev/audit/rounds/round9/"  # spelled out: a dropped root must go red
    writer = "try:\n    pass\nfinally:\n    open_path.write_text(original)\n"
    helper = "def put():\n    path.write_text(original)\ntry:\n    pass\nfinally:\n    put()\n"
    guarded_w = "import mutant_guard\nmutant_guard.arm(['x'])\n" + writer
    unselected = "import sys\nfrom mutant_guard import arm\narm(['x'])\nnames = sys.argv[1:]\n"
    selected = "import sys\nimport mutant_guard\nmutant_guard.arm(['x'])\nmutant_guard.select([], sys.argv[1:])\n"
    repo.mkdir()
    env = init(repo, "-q")

    def run(files: dict, exempt=()):
        subprocess.run(["git", "-C", str(repo), "rm", "-rqf", "--ignore-unmatch", "."], check=True, env=env)
        for rel, text in files.items():
            (repo / rel).parent.mkdir(parents=True, exist_ok=True)
            (repo / rel).write_text(text)
        subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rc = main(["--check"], repo, exempt)
        return rc, out.getvalue()

    def refused(label: str, files: dict, line: str, exempt=()) -> None:
        rc, out = run(files, exempt)
        check(f"--check refuses {label}", rc == 1 and line in out)

    def passes(label: str, files: dict, exempt=()) -> None:
        rc, out = run(files, exempt)
        check(f"null: --check passes {label}", rc == 0 and ", 0 defect(s)" in out)

    refused("an unguarded writer under the harnesses", {h + "w.py": writer}, h + "w.py: guard")
    refused("an unguarded writer under the seat tools", {s + "w.py": writer}, s + "w.py: guard")
    refused("a writer with no numeric or timing word", {h + "w.py": "try:\n    a\nfinally:\n    b.write_bytes(c)\n"},
            h + "w.py: guard")
    for label, body in (("open in a write mode", "open(a, 'w')"), ("shutil.copy", "shutil.copy(a, b)"),
                        ("shutil.move", "shutil.move(a, b)"), ("os.replace", "os.replace(a, b)"),
                        ("git checkout", "subprocess.run(['git', 'checkout', '--', a])")):
        refused(label, {h + "w.py": f"try:\n    pass\nfinally:\n    {body}\n"}, h + "w.py: guard")
    passes("a finally that appends or reads", {h + "w.py": "try:\n    pass\nfinally:\n    open(a, 'a')\n    open(b)\n"})
    refused("a restore through a helper", {h + "w.py": helper}, h + "w.py: guard")
    lam = "put = lambda: p.write_text(orig)\ntry:\n    pass\nfinally:\n    put()\n"
    refused("a restore through a module lambda", {h + "w.py": lam}, h + "w.py: guard")
    local = "def go():\n    put = lambda: p.write_text(orig)\n    try:\n        pass\n    finally:\n        put()\n"
    refused("a restore through a local lambda", {h + "w.py": local}, h + "w.py: guard")
    passes("a lambda that only reads", {h + "w.py": lam.replace("p.write_text(orig)", "p.read_text()")})
    shell = 'try:\n    pass\nfinally:\n    subprocess.run(f"git -C {ROOT} checkout -- {p}", shell=True)\n'
    refused("an f-string git checkout", {h + "w.py": shell}, h + "w.py: guard")
    passes("an f-string git command that restores nothing", {h + "w.py": shell.replace("checkout --", "status --")})
    method = "class C:\n    def put(self):\n        path.write_text(original)\n    def go(self):\n        try:\n            pass\n" \
             "        finally:\n            self.put()\n"
    refused("a restore through a method", {h + "w.py": method}, h + "w.py: guard")
    passes("a method call that only shares a local function's name",
           {h + "w.py": "def other():\n    def put():\n        p.write_text(t)\ntry:\n    pass\nfinally:\n    self.put()\n"})
    refused("a guard named only in a comment", {h + "w.py": "# mutant_guard.arm\n" + writer}, h + "w.py: guard")
    refused("a guard imported and never called", {h + "w.py": "import mutant_guard\n" + writer}, h + "w.py: guard")
    refused("an unselected driver", {h + "w.py": unselected}, h + "w.py: selection")
    refused("an unparsable file", {h + "w.py": "def (:\n"}, h + "w.py: cannot parse")
    ex = ((h + "w.py", "guard", "temporary copy"),)
    refused("a stale exemption", {h + "w.py": guarded_w}, "stale exemption", ex)
    refused("a corpus with no file", {rounds + "w.py": writer}, "no tracked .py")
    passes("the same writer under a round", {h + "ok.py": "x = 1\n", rounds + "w.py": writer})
    passes("a guarded writer and a selecting driver", {h + "w.py": guarded_w, s + "d.py": selected})
    passes("an exempted temporary-copy writer", {h + "w.py": writer}, ex)
    with contextlib.redirect_stderr(io.StringIO()) as said:
        rc = main(["--chek"], repo, ())
    check("an unknown argument exits 2 with the usage", rc == 2 and "usage:" in said.getvalue())


def main(argv: list[str], root: Path = ROOT, exempt=EXEMPT) -> int:
    """`root` and `exempt` are the self-test's: a planted repository holds none of the exempted files."""
    if argv == ["--self-test"]:
        return _self_test()
    if argv == ["--check"]:
        return check(root, exempt)
    if argv:
        print("usage: mutant_guard.py [--check | --self-test]", file=sys.stderr)
        return REFUSE_RC
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
