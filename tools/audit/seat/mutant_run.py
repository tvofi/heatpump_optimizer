#!/usr/bin/env python3
"""The tracked mutant driver: apply one textual edit, run a command, restore.

    python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd '<argv>' [--copy-tree | --in-place] [--fork-cap N]
    python3 tools/audit/seat/mutant_run.py --diff <base>...HEAD --cmd '<argv>' [--max-mutants N] [--report-only] [--list]
    python3 tools/audit/seat/mutant_run.py --probe --diff <base>...HEAD --cmd '<the killing check>' (--spec mutants.json | --mutant 'file:line OPERATOR')...
    python3 tools/audit/seat/mutant_run.py --pin-only <reviewed> <head>
    python3 -I tools/audit/seat/mutant_run.py --self-test

SPEC MODE. `mutants.json` is a list of {name, file, old, new}. An automatic
NULL mutant with no edit runs first and must be reported SURVIVED. A command
that fails or hangs on the unedited tree would kill every mutant for the wrong
reason. So it is `UNMEASURED NULL` (this host's baseline is red), rc 3, before
any mutant is applied, and never read as a kill. One
`KILLED name` or `SURVIVED name` line per mutant (a non-zero command exit
kills). Refusals, rc 2, before anything runs: a spec entry that is malformed,
a name used twice or named NULL, an `old` that does not occur exactly once in
its file, and a target file that differs from HEAD.

WHERE IT RUNS. By default in a `git archive` copy of the tree, so a kill cannot
leave production mutated; `--copy-tree` names that default. The #363
`recorded_at` check fails in a copy on every mutant, baseline included, so a
command that reaches it needs `--in-place`. The mutant is then written into the
working tree under `dev/audit/harnesses/mutant_guard.py`, which refuses a
target that differs from HEAD and restores it under SIGTERM, SIGINT and exit.
Under either mode a signal kills the running command's process group first.
Each write, restore and signal deletes the target's cached `.pyc`: `python3 -I`
ignores PYTHONDONTWRITEBYTECODE, and an equal-size edit inside the second a
`.pyc` is validated on runs the previous run's code (R11-CARRY-FIXER-CONTRACT).

FORK CAP (R10-MUTANT-RUN-FORKCAP). The command runs in its own session; its family (session, process group, every process
carrying the run's MUTANT_RUN_TOKEN, and every descendant of the driver, which is a child
subreaper (PR_SET_CHILD_SUBREAPER) while the command runs, so a descendant that setsid'd,
setpgid'd, cleared its environment or was orphaned still counts) is polled every 0.5 s and killed whole, also at exit; a family holding more than `--fork-cap` processes (default 256, 0
turns the cap off) is SIGKILLed whole and reported `FORKCAP <name>` (diff mode:
`FORKCAP file:line OPERATOR  <mutated line>`), never KILLED: a mutant that makes
a self-test re-enter itself (a chain 700 deep once exhausted a host's `ulimit -u`)
was stopped by the cap, not by a test pinning it, so it is unresolved. A diff
run with a FORKCAP line exits 1 (rc 0 under `--report-only`); `survivor_list.py`
reads only SURVIVED lines. A FORKCAP on the NULL run is rc 3, as UNMEASURED NULL is.

DIFF MODE (R10-MUTANT-RUN-DRIVER, card 4). `--diff base...HEAD` reads the
ADDED lines of the Python files the three-dot diff touches (not under tests/ or
dev/, not inside a multi-line string, and not in a renamed file) and mutates each with seven operators:

  GUARD_OFF   `if cond:` becomes `if False:`, `elif cond:` becomes `elif False:`
  RETURN_DEL  `return ...` becomes `pass`
  CMP_BOUND   the first of < <= > >= moves one step (< to <=, >= to >)
  CALL_DEL    a bare `f(...)` statement becomes `pass` (print and _LOGGER calls
              are left alone: they pin no behaviour)
  CONST_SWAP  the first number moves (integer n to n+1, 0.0 to 1.0, any other
              float doubles) or, with none, the first True/False flips
  STMT_DEL    from the head file's ast, each simple statement (assignment,
              expression, delete, raise, assert, return) an added line falls in
              is replaced whole, however many lines it spans, by `pass` at its
              indent; the report line is `SURVIVED <file>:<first line> STMT_DEL  pass`.
              Left alone: a statement sharing its lines with other code, a
              docstring or bare constant, print and _LOGGER calls, imports and
              compound headers, and any statement CALL_DEL or RETURN_DEL already
              deletes to the same text.
  LINE_REVERT each 1:1-modified line (a hunk replacing n base lines by n) is
              restored to its base text, so the fix itself is a candidate
              mutant; none for a comment-, whitespace- or docstring-only change.
              A base line naming `module.attr` the head module no longer defines
              would die of a missing name, a kill any test makes: it is printed
              `HAND-OWED file:line LINE_REVERT`, never run, and exits 1 as a
              survivor does (R11-RCA-MUTATION-VACUOUS)

The diff's changed lines come first: every LINE_REVERT, then the other operators
on 1:1-modified lines, then those on pure additions; `--max-mutants` caps after
that order, so a cap never drops the fix's own revert.

A mutant that does not compile is skipped. The command runs once unedited (rc 3
`BASELINE FAILS: UNMEASURED on this host` if it fails or hangs: nothing is then
readable) and once per mutant;
one `SURVIVED file:line OPERATOR  <mutated line>` line is printed per survivor
and nothing for a kill. rc 0 when nothing survived (an empty diff included),
1 on survivors unless `--report-only`. A survivor is answered in the PR body;
an equivalent one under custom_components/ still needs a survivor_triage
record, and one elsewhere is answered under `## Unpinned sites` (fixer.md step
2), since tests/mutation_table.py's _TRIAGE_KEY admits no other prefix. `--list` prints the
mutants without running. The command is the group's named self-test or
`python3 tools/audit/seat/features_block.py "<marker>"`.

TIMEOUT. Without `--timeout` (or MUTANT_RUN_TIMEOUT_S) each mutant's bound is
3 x the slower of the killing script's seconds in tests/closures_recorded/
(`features_block.py` reads tests/features.py's) and this host's unedited run,
never under 60 s. The unedited run's own bound is 600 s or 3 x the recorded
seconds. stderr names the bound and both inputs. A mutant past it is KILLED (a
hang), so a slow host reads a hang only past three of its own baselines.

PROBE (`--probe`). Whether each named mutant's kill proves the diff's edit, run
by the fixer before the handoff and by the reviewer at the head. One line each:
`PROOF`, `SURVIVED`, `FORKCAP`, or `VACUOUS <name> rule A|B: <why>`, rc 1 on any
but PROOF. Rule A: the files the killing command names include none the diff
added or changed. Rule B: the command fails on the unmutated head, or on an
inert edit (a comment line appended) of the mutant's file, so it kills any
change. Rule C, advisory and never rc: `ADVISORY <name> rule C`, the mutant
edits no line the diff added, so its kill pins a neighbour. `--mutant` names a
drawn diff mutant as `--list` prints it (`fix.py:6 LINE_REVERT` is the fix
reverted); a HAND-OWED or undrawn one is refused, rc 2.

PIN-ONLY (`--pin-only REVIEWED HEAD`). rc 0 `PIN-ONLY` when every commit in
REVIEWED..HEAD is github-actions[bot]'s single-parent `ci: pin killed mutants`
commit touching only tests/mutation_budgets.json and tests/mutation_ledger/
(mutation-autofix's pin). So the reviewed diff did not move. Else rc 1
`MOVED: <the first commit and why>`.

NO PROCFS. Where /proc is absent (macOS, the BSDs) the process table comes from
`ps -axo pid=,stat=,ppid=,pgid=` with the session from os.getsid; the token leg
reads nothing, and with no subreaper there either, a descendant that left the
session is not followed.

The procfs root is `MUTANT_RUN_PROCFS` (default /proc): a path that does not
exist makes the host one without procfs, in this process and every driver it
starts, so a Linux host runs the macOS path.

`--self-test` builds throwaway repositories and runs every arm above. It reads
the process table three ways on every host: with no procfs root, through a faked
root it writes from the live table, and through the host's own /proc. A case the
host cannot run (its own /proc where there is none, a child subreaper where
prctl is absent) prints one `skip` line naming why and is counted on the
`skipped` line above the summary.
"""
from __future__ import annotations

import argparse
import ast
import ctypes
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REFUSE_RC, SURVIVE_RC, BROKEN_RC = 2, 1, 3
TIMEOUT_RC, FORKCAP_RC = -1, -2  # run_cmd's two non-exit outcomes: a kill, and a stop that proves nothing
FORKCAP = [256]  # processes one command's session may hold (--fork-cap); 0 turns the cap off
FORKCAP_POLL_S = 0.5
PROCFS = [Path(os.environ.get("MUTANT_RUN_PROCFS", "/proc"))]  # the procfs root; one that does not exist is a host without procfs
OPERATORS = ("GUARD_OFF", "RETURN_DEL", "CMP_BOUND", "CALL_DEL", "CONST_SWAP", "STMT_DEL", "LINE_REVERT")
_SIMPLE = (ast.Assign, ast.AugAssign, ast.AnnAssign, ast.Expr, ast.Delete, ast.Raise, ast.Assert, ast.Return)
SKIP_PREFIXES = ("tests/", "dev/")
_STR = re.compile(r"""("(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)*')""")
_CMP = re.compile(r"(?<![<>=!\-])(<=|>=|<|>)(?![<>=])")
_NUM = re.compile(r"(?<![\w.])(\d+\.\d+|\d+)(?![\w.])")
_BOOL = re.compile(r"\b(True|False)\b")
_CALL = re.compile(r"^(?:await\s+)?[A-Za-z_][\w.]*\(.*\)$")
_BOUND = {"<": "<=", "<=": "<", ">": ">=", ">=": ">"}
TIMEOUT_SCALE = 3  # a mutant's bound over the slower of the recorded and this host's baseline seconds (mutation_table.py's)
TIMEOUT_FLOOR_S = 60.0  # never below a minute: a sub-second baseline is noise, not a bound
BASELINE_FLOOR_S = 600.0  # the unedited run's own bound: the former constant default, or more where recorded

_child: list = []  # the running command, for the signal handler


class Refusal(Exception):
    pass


def git(root: Path, *args: str, text: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=text)


# --- running one command ----------------------------------------------------
PR_SET_CHILD_SUBREAPER, PR_GET_CHILD_SUBREAPER = 36, 37  # linux/prctl.h


def _subreaper(on: int) -> int:
    """Set this process's child-subreaper flag (PR_SET_CHILD_SUBREAPER: an orphaned descendant is
    reparented to this process, not to init, so it stays in the ppid-closure whatever it does to
    its session or environment); return the previous flag, -1 where prctl is unavailable."""
    try:
        libc, prev = ctypes.CDLL(None, use_errno=True), ctypes.c_int(0)
        if libc.prctl(PR_GET_CHILD_SUBREAPER, ctypes.byref(prev), 0, 0, 0) or libc.prctl(PR_SET_CHILD_SUBREAPER, on, 0, 0, 0):
            return -1
        return prev.value
    except (OSError, AttributeError):
        return -1


def _ptable() -> list[tuple[int, str, int, int, int | None]]:
    """(pid, state, ppid, pgrp, session) of every process. From the procfs root where it exists; on
    a host without procfs (macOS, the BSDs) from `ps`, the session from os.getsid (None where refused)."""
    rows = []
    try:
        names = os.listdir(PROCFS[0])
    except FileNotFoundError:
        ps = subprocess.Popen(["ps", "-axo", "pid=,stat=,ppid=,pgid="], stdout=subprocess.PIPE, text=True)
        listing = ps.communicate()[0]
        if ps.returncode:
            raise OSError(f"ps exited {ps.returncode}: no process table, so no fork cap")
        for line in listing.splitlines():
            try:
                pid, state, ppid, pgrp = line.split()
                if int(pid) == ps.pid:
                    continue  # the listing's own process, a child of this driver: never the command's
                try:
                    session = os.getsid(int(pid))
                except OSError:
                    session = None  # exited since the listing, or another session's to hide
                rows.append((int(pid), state[:1], int(ppid), int(pgrp), session))
            except ValueError:
                continue
        return rows
    for d in filter(str.isdigit, names):
        try:
            stat = (PROCFS[0] / d / "stat").read_text()
            state, ppid, pgrp, session = stat[stat.rindex(")") + 2:].split()[:4]
            rows.append((int(d), state, int(ppid), int(pgrp), int(session)))
        except (OSError, ValueError):
            continue  # exited between the listing and the read
    return rows


def _carries(pid: int, mark: bytes) -> bool:
    """Whether `pid`'s environment holds `mark`; False where it cannot be read (not ours, exited,
    or no procfs: on such a host only the session, group and ppid legs find a member)."""
    try:
        env = (PROCFS[0] / str(pid) / "environ").read_bytes()
    except OSError:
        env = b""
    return mark in env.split(b"\0")


def family(sid: int, token: str, skip: frozenset = frozenset(), root: int = 0) -> list[int]:
    """Live processes of the command `sid` started: its session, its process group and any that
    still carries the run's token in its environment. Given `root` (this driver, a subreaper while
    the command runs), also every descendant of `root` but those of its children in `skip`
    (children it had before the command). The ppid leg is the one a descendant cannot leave:
    setsid, setpgid, a cleared environment and an exited parent all keep it under `root`. Zombies
    are not counted."""
    me, mark, kids, out = os.getpid(), ("MUTANT_RUN_TOKEN=" + token).encode(), {}, set()
    for pid, state, ppid, pgrp, session in _ptable():
        if pid == me or state == "Z":
            continue
        kids.setdefault(ppid, []).append(pid)
        if sid in (pgrp, session) or _carries(pid, mark):
            out.add(pid)
    todo, seen = ([c for c in kids.get(root, []) if c not in skip] if root else []), set()
    while todo:
        pid = todo.pop()
        if pid not in seen:
            seen.add(pid)
            todo.extend(kids.get(pid, []))
    return sorted(out | seen)


def _reap(skip: frozenset, keep: int) -> None:
    """Collect the exit status of every orphan reparented to this subreaper (children not in
    `skip` and not the command `keep`, which Popen waits for), so dead ones leave no zombie."""
    me = os.getpid()
    for pid, _state, ppid, _pgrp, _session in _ptable():
        if ppid == me and pid != keep and pid not in skip:
            try:
                os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                continue


def _kill_family(sid: int, token: str, skip: frozenset = frozenset(), root: int = 0) -> None:
    """SIGKILL the members, listing again (a member may fork meanwhile) until none is left or after 20 rounds."""
    for _ in range(20):
        pids = family(sid, token, skip, root)
        if root:
            _reap(skip, sid)
        if not pids:
            return
        for pid in pids:
            try:
                os.kill(pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
        time.sleep(0.05)


def run_cmd(argv: list[str], cwd: Path, timeout: float) -> int:
    """Exit status of the command; TIMEOUT_RC (-1) is a kill (the mutant hangs); FORKCAP_RC (-2)
    is the session holding more than FORKCAP[0] processes (a re-entering self-test), which proves
    nothing about the test pinning the mutant and is never a kill. A command that dies of a signal
    returns minus its number, so SIGHUP reads as TIMEOUT_RC and SIGINT as FORKCAP_RC."""
    token = f"{os.getpid()}-{time.monotonic_ns()}"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MUTANT_RUN_TOKEN=token)
    prev = _subreaper(1)
    root = os.getpid() if prev >= 0 else 0
    skip = frozenset(family(0, token, root=root)) if root else frozenset()  # children (and theirs) from before
    p = subprocess.Popen(argv, cwd=str(cwd), env=env, start_new_session=True,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    _child.append((p, token, skip, root))
    fam = lambda: family(p.pid, token, skip, root)  # noqa: E731
    deadline = time.monotonic() + timeout
    try:
        while True:
            try:
                rc = p.wait(timeout=max(0.0, min(FORKCAP_POLL_S, deadline - time.monotonic())))
                if FORKCAP[0] and len(fam()) > FORKCAP[0]:
                    rc = FORKCAP_RC
                return rc
            except subprocess.TimeoutExpired:
                pass
            if root:
                _reap(skip, p.pid)
            if time.monotonic() >= deadline:
                _kill_family(p.pid, token, skip, root)
                p.wait()
                return TIMEOUT_RC
            if FORKCAP[0] and len(fam()) > FORKCAP[0]:
                _kill_family(p.pid, token, skip, root)
                p.wait()
                return FORKCAP_RC
    finally:
        _kill_family(p.pid, token, skip, root)  # a daemon outliving its command is the command's, not the next mutant's
        _child.clear()
        if prev >= 0:
            _subreaper(prev)


#: tests/closure.py's RECORDED_REL, one `<script>.json` per recorded script. Read here one file per
#: command word, so a copy of this tool with no tests/closure.py beside it (prepr's self-test) still reads it.
RECORDED_DIR = "tests/closures_recorded"


def recorded_seconds(argv: list[str], root: Path, cwd: Path | None = None) -> tuple[str, float] | None:
    """(script, seconds) for the first command word that is a script `root`'s tests/closures_recorded/
    records (`features_block.py` drives `tests/features.py`), None where the command names none."""
    for word in argv:
        rel = os.path.relpath(os.path.join(str(cwd or root), word), str(root)) if not os.path.isabs(word) \
            else os.path.relpath(word, str(root))
        rel = "tests/features.py" if rel.endswith("features_block.py") else rel
        try:
            row = json.loads((root / RECORDED_DIR / (rel + ".json")).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(row, dict) and isinstance(row.get("seconds"), (int, float)):
            return rel, float(row["seconds"])
    return None


class Bound:
    """The per-mutant timeout. An explicit `--timeout` (or MUTANT_RUN_TIMEOUT_S) is used
    as given. Otherwise it is TIMEOUT_SCALE x the slower of the killing script's seconds in
    tests/closures_recorded/ and this host's own unedited run, never under TIMEOUT_FLOOR_S, so a slow host
    reads a hang, not a kill, only past three of its own baselines."""

    def __init__(self, argv: list[str], root: Path, given: float | None):
        env = os.environ.get("MUTANT_RUN_TIMEOUT_S")
        self.given = given if given is not None else (float(env) if env else None)
        self.rec = recorded_seconds(argv, root)
        self.mutant = self.given

    def baseline(self) -> float:
        return self.given if self.given is not None else max(BASELINE_FLOOR_S, TIMEOUT_SCALE * (self.rec[1] if self.rec else 0))

    def measured(self, host_s: float) -> str:
        if self.given is not None:
            return f"per-mutant timeout {self.given:.0f}s (given)"
        rec = self.rec[1] if self.rec else 0.0
        self.mutant = max(TIMEOUT_FLOOR_S, TIMEOUT_SCALE * max(rec, host_s))
        src = f"{self.rec[0]} recorded {rec:.0f}s" if self.rec else "no recorded script"
        return f"per-mutant timeout {self.mutant:.0f}s = max({TIMEOUT_FLOOR_S:.0f}, {TIMEOUT_SCALE} x max({src}, this host's baseline {host_s:.1f}s))"


def run_baseline(argv: list[str], cwd: Path, bound: Bound) -> str | None:
    """Run the unedited tree; None when it passed (and the bound is now measured), else why the
    baseline is UNMEASURED on this host: a red or hung baseline makes every kill the baseline's."""
    t0 = time.monotonic()
    rc = run_cmd(argv, cwd, bound.baseline())
    if rc == 0:
        print("mutant_run: " + bound.measured(time.monotonic() - t0), file=sys.stderr)
        return None
    why = {TIMEOUT_RC: f"hung past {bound.baseline():.0f}s", FORKCAP_RC: "forked past --fork-cap"}.get(rc, f"exited {rc}")
    return f"UNMEASURED on this host ({sys.platform}): the command {why} on the unedited tree"


class Workspace:
    """Where mutants are written: an archive copy of a tree, or the working tree under the guard."""

    def __init__(self, root: Path, files: list[str], in_place: bool, rev: str = "HEAD"):
        self.root, self.in_place = root, in_place
        self.copy: Path | None = None
        self.rels = sorted(set(files))
        if in_place:
            sys.dont_write_bytecode = True  # no __pycache__ beside the tracked guard
            sys.path.insert(0, str(root / "dev" / "audit" / "harnesses"))
            import mutant_guard  # noqa: PLC0415 -- the shared restore-on-kill guard
            self.finish = mutant_guard.arm(self.rels, root=root)
            self.dir = root
        else:
            dirty = [r for r in self.rels if git(root, "diff", "--quiet", "HEAD", "--", r).returncode]
            if dirty and rev == "HEAD":
                raise Refusal("target differs from HEAD (a copy would test HEAD, not the edit): " + ", ".join(dirty))
            self.copy = Path(tempfile.mkdtemp(prefix="mutant_run-"))
            arc = subprocess.Popen(["git", "-C", str(root), "archive", rev], stdout=subprocess.PIPE)
            tar = subprocess.run(["tar", "-x", "-C", str(self.copy)], stdin=arc.stdout, capture_output=True)
            arc.stdout.close()
            if arc.wait() or tar.returncode:
                self.close()
                raise Refusal("git archive of " + rev + " failed")
            self.dir = self.copy
        prev = {sg: signal.getsignal(sg) for sg in (signal.SIGTERM, signal.SIGINT)}

        def on_signal(signum, frame):
            for p, token, skip, root in _child:
                _kill_family(p.pid, token, skip, root)
            for rel in self.rels:  # before the guard restores: no command is left to cache the mutant again
                _drop_bytecode(self.path(rel))
            self.close()
            h = prev[signum]
            if callable(h):
                h(signum, frame)  # the guard restores in place and exits 128+signal
            os._exit(128 + signum)

        for sg in prev:
            signal.signal(sg, on_signal)

    def path(self, rel: str) -> Path:
        return self.dir / rel

    def close(self) -> None:
        if self.copy is not None:
            shutil.rmtree(self.copy, ignore_errors=True)
            self.copy = None

    def apply(self, rel: str, text: str, run: list[str], timeout: float) -> int:
        """Write `text` over `rel`, run, put the original bytes back."""
        target = self.path(rel)
        orig = target.read_bytes()
        try:
            target.write_text(text, encoding="utf-8")
            _drop_bytecode(target)
            return run_cmd(run, self.dir, timeout)
        finally:
            target.write_bytes(orig)
            _drop_bytecode(target)


def _drop_bytecode(target: Path) -> None:
    """Delete every cached `.pyc` of `target`. A command run as `python3 -I` ignores PYTHONDONTWRITEBYTECODE
    and caches each import. A `.pyc` is validated on its source's size and mtime in whole seconds,
    so an equal-size edit written within the second of the last run would execute the last run's
    code."""
    for pyc in (target.parent / "__pycache__").glob(target.stem + ".*.pyc"):
        pyc.unlink()  # the glob lists only files that exist, and no command is running


# --- spec mode -------------------------------------------------------------
def load_spec(path: str, root: Path) -> list[dict]:
    try:
        spec = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise Refusal(f"spec unreadable: {e}")
    if not isinstance(spec, list):
        raise Refusal("spec is not a list")
    seen = {"NULL"}
    for i, m in enumerate(spec):
        if not isinstance(m, dict) or set(m) != {"name", "file", "old", "new"} \
                or not all(isinstance(v, str) for v in m.values()):
            raise Refusal(f"spec entry {i} is not {{name, file, old, new}} strings")
        if m["name"] in seen:
            raise Refusal(f"mutant name {m['name']!r} is used twice or is NULL")
        seen.add(m["name"])
        if not m["old"] or m["old"] == m["new"]:
            raise Refusal(f"mutant {m['name']}: old is empty or equals new")
        f = root / m["file"]
        if not f.is_file():
            raise Refusal(f"mutant {m['name']}: {m['file']} is not a file")
        n = f.read_text(encoding="utf-8").count(m["old"])
        if n != 1:
            raise Refusal(f"mutant {m['name']}: old text occurs {n} times in {m['file']}, not exactly once")
    return spec


def run_spec(spec: list[dict], argv: list[str], ws: Workspace, bound: Bound) -> int:
    why = run_baseline(argv, ws.dir, bound)
    if why:
        print("FORKCAP NULL" if "fork-cap" in why else "UNMEASURED NULL", flush=True)
        print("mutant_run: " + why + "; nothing is readable, and no mutant is reported killed", file=sys.stderr)
        return BROKEN_RC
    print("SURVIVED NULL", flush=True)
    for m in spec:
        text = ws.path(m["file"]).read_text(encoding="utf-8")
        rc = ws.apply(m["file"], text.replace(m["old"], m["new"], 1), argv, bound.mutant)
        if rc == FORKCAP_RC:
            print("FORKCAP " + m["name"], flush=True)
            continue
        print(("SURVIVED " if rc == 0 else "KILLED ") + m["name"], flush=True)
    return 0


# --- diff mode -------------------------------------------------------------
def _hunks(root: Path, rng: str):
    """Yield (file, head line numbers added, base texts removed, head start line) per -U0 hunk of the .py diff."""
    r = git(root, "diff", "-U0", "--no-color", "--diff-filter=AM", rng, "--", "*.py")
    if r.returncode:
        raise Refusal("git diff " + rng + " failed: " + r.stderr.strip())
    cur, hunk = None, None
    for line in r.stdout.splitlines() + ["@@ end"]:
        if line.startswith(("@@", "diff --git")) and hunk is not None:
            yield hunk
            hunk = None
        if line.startswith("+++ b/"):
            cur = line[6:]
        elif line.startswith("@@") and cur:
            m = re.search(r"\+(\d+)", line)
            hunk = (cur, [], [], int(m.group(1))) if m else None
        elif hunk is not None and line.startswith("+") and not line.startswith("+++"):
            hunk[1].append(hunk[3] + len(hunk[1]))
        elif hunk is not None and line.startswith("-") and not line.startswith("---"):
            hunk[2].append(line[1:])


def _keep(f: str, only: tuple) -> bool:
    return not f.startswith(SKIP_PREFIXES) and (not only or f.startswith(only))


def added_lines(root: Path, rng: str, only: tuple = ()) -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    for f, added, _removed, _start in _hunks(root, rng):
        out.setdefault(f, []).extend(added)
    return {f: v for f, v in out.items() if v and _keep(f, only)}


def changed_lines(root: Path, rng: str, only: tuple = ()) -> dict[str, dict[int, str]]:
    """{file: {head line: base text}} for each 1:1-modified line: a hunk replacing n base lines
    by n head lines pairs them in order. A pure addition or deletion pairs nothing."""
    out: dict[str, dict[int, str]] = {}
    for f, added, removed, _start in _hunks(root, rng):
        if added and len(added) == len(removed) and _keep(f, only):
            out.setdefault(f, {}).update(zip(added, removed))
    return out


def string_lines(src: str) -> set[int]:
    """Lines inside a multi-line string literal (docstrings, f-string bodies)."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return set()
    lines: set[int] = set()
    for n in ast.walk(tree):
        if isinstance(n, (ast.Constant, ast.JoinedStr)) and getattr(n, "end_lineno", None) \
                and (isinstance(n, ast.JoinedStr) or isinstance(n.value, str)) and n.end_lineno > n.lineno:
            lines.update(range(n.lineno, n.end_lineno + 1))
    return lines


def _mask(s: str) -> str:
    return _STR.sub(lambda m: "x" * len(m.group(0)), s)


def mutate_line(line: str):
    """Yield (OPERATOR, mutated line) for one source line."""
    body = line.lstrip()
    if not body or body.startswith(("#", "import ", "from ", "def ", "class ", "@")):
        return
    ind = line[: len(line) - len(body)]
    masked = _mask(line)
    code = masked.split("#", 1)[0].rstrip()
    mc = code.lstrip()
    if re.match(r"(if|elif)\s", mc) and code.endswith(":"):
        yield "GUARD_OFF", f"{ind}{mc.split(None, 1)[0]} False:"
    if re.match(r"return\b", mc) and mc.count("(") == mc.count(")"):
        yield "RETURN_DEL", f"{ind}pass"
    m = _CMP.search(code)
    if m:
        yield "CMP_BOUND", line[: m.start()] + _BOUND[m.group(1)] + line[m.end():]
    if _CALL.match(mc) and not mc.startswith(("print(", "_LOGGER.")) and mc.count("(") == mc.count(")"):
        yield "CALL_DEL", f"{ind}pass"
    m = _NUM.search(code)
    if m:
        tok = m.group(1)
        new = (str(int(tok) + 1) if "." not in tok else ("1.0" if float(tok) == 0 else str(float(tok) * 2)))
        yield "CONST_SWAP", line[: m.start()] + new + line[m.end():]
    else:
        m = _BOOL.search(code)
        if m:
            yield "CONST_SWAP", line[: m.start()] + ("False" if m.group(1) == "True" else "True") + line[m.end():]


def _code(line: str) -> str:
    return _mask(line).split("#", 1)[0].strip()


def _module_names(path: Path) -> set[str] | None:
    """The names a module's top level imports, defines or stores, None where it is not a parsable file.
    A def or import nested in a top-level if or try is missed; comprehension variables are counted."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError):
        return None
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            names.update((a.asname or a.name).split(".")[0] for a in node.names)
        else:
            names.update(n.id for n in ast.walk(node) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store))
    return names


def gone_names(rel: str, base_line: str, head_src: str, rev_root: Path) -> list[str]:
    """`module.attr` names in a base line that the head no longer defines. The module is one the head
    file binds by `from ... import` or `import ... as` (a plain `import m` is not followed) to a file
    in the tree, and the head module does not define the attr. Reverting to that line dies of
    AttributeError or NameError, a kill any test makes (R11-RCA-MUTATION-VACUOUS section 5, HAND-OWED)."""
    try:
        tree = ast.parse(head_src)
    except SyntaxError:
        return []
    pkg, mods = Path(rel).parent, {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            base = pkg.joinpath(*[".."] * (node.level - 1)) if node.level else Path()
            base = base.joinpath(*(node.module or "").split(".")) if node.module else base
            for a in node.names:
                mods[a.asname or a.name] = base / a.name
        elif isinstance(node, ast.Import):
            for a in node.names:
                if a.asname:
                    mods[a.asname] = Path(*a.name.split("."))
    out = []
    for alias, attr in re.findall(r"(?<![\w.])([A-Za-z_]\w*)\.([A-Za-z_]\w*)", _code(base_line)):
        if alias in mods:
            names = _module_names(rev_root / os.path.normpath(str(mods[alias]) + ".py"))
            if names is not None and attr not in names:
                out.append(f"{alias}.{attr}")
    return out


def _shape(text: str) -> str | None:
    """The file's code: its ast without docstrings, positions or comments. None where it does not parse."""
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError):
        return None
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(n) is not None:
            n.body = n.body[1:] or [ast.Pass()]
    return ast.dump(tree)


def _revert_mutants(rel: str, src: str, lines: list[str], pairs: dict[int, str], skip: set[int], rev_root: Path) -> list[tuple]:
    """LINE_REVERT: each 1:1-modified line restored to its base text, so the fix itself is a candidate
    mutant. A comment-, whitespace- or docstring-only change draws none; a revert whose base text names
    a module attribute the head no longer defines is HAND-OWED (text None), never run."""
    out = []
    head = _shape(src)
    for n, old in sorted(pairs.items()):
        if n in skip or n > len(lines):
            continue
        raw = lines[n - 1]
        text = "".join(lines[: n - 1]) + old + raw[len(raw.rstrip("\r\n")):] + "".join(lines[n:])
        shape = _shape(text)
        if shape is not None and shape == head:
            continue
        gone = gone_names(rel, old, src, rev_root)
        if gone:
            out.append((rel, n, "LINE_REVERT", None, old.strip() + "  [HAND-OWED: names " + ", ".join(gone) + ", gone at the head]"))
            continue
        try:
            compile(text, rel, "exec")
        except (SyntaxError, ValueError):
            continue
        out.append((rel, n, "LINE_REVERT", text, old.strip()))
    return out


def diff_mutants(root: Path, rng: str, rev_root: Path, only: tuple = ()) -> list[tuple[str, int, str, str | None, str]]:
    """(file, line, operator, mutated file text, mutated line) for every compiling mutant, the diff's
    changed lines first: each LINE_REVERT, then the other operators on 1:1-modified lines, then those on
    pure additions. So a --max-mutants cap applied after this order always keeps the fix's own
    revert."""
    found = []
    changed = changed_lines(root, rng, only)
    for rel, nums in sorted(added_lines(root, rng, only).items()):
        src = (rev_root / rel).read_text(encoding="utf-8")
        lines = src.splitlines(keepends=True)
        skip = string_lines(src)
        found.extend(_revert_mutants(rel, src, lines, changed.get(rel, {}), skip, rev_root))
        for n in nums:
            if n in skip or n > len(lines):
                continue
            raw = lines[n - 1]
            eol = raw[len(raw.rstrip("\r\n")):]
            for op, new in mutate_line(raw.rstrip("\r\n")):
                text = "".join(lines[: n - 1]) + new + eol + "".join(lines[n:])
                if text == src:
                    continue
                try:
                    compile(text, rel, "exec")
                except (SyntaxError, ValueError):
                    continue
                found.append((rel, n, op, text, new.strip()))
        found.extend(_stmt_del(rel, src, lines, nums, {m[3] for m in found if m[0] == rel}))
    rank = lambda m: 0 if m[2] == "LINE_REVERT" else 1 if m[1] in changed.get(m[0], {}) else 2  # noqa: E731
    return sorted(found, key=rank)  # stable: files in order within each rank, each file's line operators before its STMT_DEL


def _stmt_del(rel: str, src: str, lines: list[str], nums: list[int], have: set[str]) -> list[tuple]:
    """STMT_DEL: each simple statement an added line falls in, whole, becomes `pass` at its indent.

    Skipped: a statement sharing its lines with other code (`a = 1; b = 2`, `if x: y = 1`).
    Also a docstring or bare constant, a print or _LOGGER call, and any text another operator
    already produced (a single-line CALL_DEL or RETURN_DEL). So a statement is one mutant, not two.
    """
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return []
    out = []
    for node in sorted((x for x in ast.walk(tree) if isinstance(x, _SIMPLE)), key=lambda x: x.lineno):
        lo, hi = node.lineno, node.end_lineno
        if not any(lo <= n <= hi for n in nums):
            continue
        if isinstance(node, ast.Expr):
            v = node.value
            if isinstance(v, ast.Constant):
                continue
            if isinstance(v, ast.Call) and ast.unparse(v.func).split(".")[0] in ("print", "_LOGGER"):
                continue
        first, last = lines[lo - 1].rstrip("\r\n"), lines[hi - 1].rstrip("\r\n")
        head = first.encode()[: node.col_offset].decode()
        tail = last.encode()[node.end_col_offset:].decode().strip()
        if head.strip() or (tail and not tail.startswith("#")):
            continue
        eol = lines[lo - 1][len(first):]
        text = "".join(lines[: lo - 1]) + head + "pass" + eol + "".join(lines[hi:])
        if text == src or text in have:
            continue
        try:
            compile(text, rel, "exec")
        except (SyntaxError, ValueError):
            continue
        have.add(text)
        out.append((rel, lo, "STMT_DEL", text, "pass"))
    return out


def run_diff(rng: str, argv: list[str], root: Path, in_place: bool, bound: Bound,
             limit: int, report_only: bool, list_only: bool, only: tuple = ()) -> int:
    right = rng.split("...")[-1] if "..." in rng else "HEAD"
    rev = right or "HEAD"
    if "..." not in rng:
        raise Refusal("--diff wants base...HEAD (three-dot), got " + rng)
    if in_place and rev != "HEAD":
        raise Refusal("--in-place mutates the working tree, whose diff end must be HEAD")
    files = sorted(added_lines(root, rng, only))
    if not files:
        return 0
    if in_place:
        ws = Workspace(root, files, True)
        rev_root = root
    else:
        ws = Workspace(root, files, False, rev=rev)
        rev_root = ws.dir
    try:
        mutants = diff_mutants(root, rng, rev_root, only)
        if limit:
            mutants = mutants[:limit]
        if list_only:
            for rel, n, op, text, new in mutants:
                print(f"{'MUTANT' if text is not None else 'HAND-OWED'} {rel}:{n} {op}  {new}")
            return 0
        if not mutants:
            return 0
        why = run_baseline(argv, ws.dir, bound)
        if why:
            print(f"BASELINE FAILS: {why}; no mutant was run")
            return BROKEN_RC
        survivors = 0
        for rel, n, op, text, new in mutants:
            if text is None:  # a revert that would die of a name the head removed: owed by hand
                survivors += 1
                print(f"HAND-OWED {rel}:{n} {op}  {new}", flush=True)
                continue
            rc = ws.apply(rel, text, argv, bound.mutant)
            if rc == FORKCAP_RC:  # unresolved, not killed: listed apart from SURVIVED so survivor_list.py skips it
                survivors += 1
                print(f"FORKCAP {rel}:{n} {op}  {new}", flush=True)
            elif rc == 0:
                survivors += 1
                print(f"SURVIVED {rel}:{n} {op}  {new}", flush=True)
        return 0 if (report_only or not survivors) else SURVIVE_RC
    finally:
        ws.close() if not in_place else ws.finish()


# --- vacuity probe -----------------------------------------------------------
INERT = "\n# mutant_run vacuity probe: an inert edit\n"
PIN_AUTHOR, PIN_SUBJECT = "github-actions[bot]", "ci: pin killed mutants"  # tests.yml's mutation-autofix commit
PIN_PATHS = ("tests/mutation_budgets.json", "tests/mutation_ledger/")


def diff_files(root: Path, rng: str) -> set[str]:
    r = git(root, "diff", "--no-renames", "--name-only", "--no-color", "--diff-filter=AM", rng)
    if r.returncode:
        raise Refusal("git diff " + rng + " failed: " + r.stderr.strip())
    return set(r.stdout.split())


def cmd_scripts(argv: list[str], root: Path) -> list[str]:
    """The existing files the killing command names, tracked or not, relative to root (`features_block.py` drives
    tests/features.py, whose block is the test)."""
    out = []
    for word in argv:
        rel = os.path.relpath(os.path.join(str(root), word), str(root))
        if not rel.startswith("..") and (root / rel).is_file():
            out.append("tests/features.py" if rel.endswith("features_block.py") else rel)
    return out


def probe_mutants(rng: str, root: Path, rev_root: Path, spec: list[dict], names: list[str]) -> list[tuple]:
    """(name, file, mutated text, head lines) for each named mutant: a spec entry, or a diff-mode
    `file:line OPERATOR` the diff draws (a LINE_REVERT is the fix itself, reverted). The lines are
    every line a spec's `old` spans, and a drawn mutant's first line only."""
    out = []
    for m in spec:
        src = (rev_root / m["file"]).read_text(encoding="utf-8")
        lo = src[: src.index(m["old"])].count("\n") + 1
        out.append((m["name"], m["file"], src.replace(m["old"], m["new"], 1), set(range(lo, lo + m["old"].count("\n") + 1))))
    drawn = {f"{rel}:{n} {op}": (rel, n, text) for rel, n, op, text, _new in diff_mutants(root, rng, rev_root)} if names else {}
    for name in names:
        key = " ".join(name.split())
        if key not in drawn:
            raise Refusal(f"--mutant {name!r} is not a mutant this diff draws (see --list)")
        rel, n, text = drawn[key]
        if text is None:
            raise Refusal(f"--mutant {name!r} is HAND-OWED: its revert names a module attribute the head removed")
        out.append((key, rel, text, {n}))
    return out


def run_probe(rng: str, argv: list[str], root: Path, spec: list[dict], names: list[str], in_place: bool, bound: Bound) -> int:
    """Whether each named mutant's kill is a proof of the diff's edit. Refusals (VACUOUS, rc 1):
    rule A, the killing check is no file the diff added or changed. Rule B, it fails on the
    unmutated head or on an inert edit (a comment line appended) of the mutant's file, so it kills
    any change. Rule C is advisory and never moves rc: the mutant edits no line the diff added, a
    neighbour's kill."""
    if "..." not in rng or (rng.split("...")[-1] or "HEAD") != "HEAD":
        raise Refusal("--probe wants --diff base...HEAD, measured at the head")
    if not spec and not names:
        raise Refusal("--probe names its mutants: --spec mutants.json or --mutant 'file:line OPERATOR'")
    files = sorted({m["file"] for m in spec} | {n.split(":")[0] for n in names})
    ws = Workspace(root, files, in_place)
    try:
        mutants = probe_mutants(rng, root, ws.dir, spec, names)
        scripts, changed, added = cmd_scripts(argv, root), diff_files(root, rng), added_lines(root, rng)
        ours = [s for s in scripts if s in changed]
        why = run_baseline(argv, ws.dir, bound)
        if why:
            for name, *_ in mutants:
                print(f"VACUOUS {name} rule B: the killing check fails on the unmutated head ({why})", flush=True)
            return SURVIVE_RC
        inert = {}
        for rel in sorted({m[1] for m in mutants}):
            text = ws.path(rel).read_text(encoding="utf-8")
            inert[rel] = ws.apply(rel, text + ("" if text.endswith("\n") else "\n") + INERT, argv, bound.mutant) != 0
        bad = 0
        for name, rel, text, lines in mutants:
            rc = ws.apply(rel, text, argv, bound.mutant)
            if rc == FORKCAP_RC or rc == 0:
                bad += 1
                print(f"{'FORKCAP' if rc else 'SURVIVED'} {name}: not killed, so no proof", flush=True)
                continue
            if not ours:
                bad += 1
                print(f"VACUOUS {name} rule A: killed by {', '.join(scripts) or 'no tracked file'}, "
                      "none of which the diff added or changed", flush=True)
            elif inert[rel]:
                bad += 1
                print(f"VACUOUS {name} rule B: the killing check also fails on an inert edit of {rel}, so it kills any change", flush=True)
            else:
                print(f"PROOF {name}: killed by {', '.join(ours)}, which the diff changed; green on the head and on an inert edit", flush=True)
            if not lines & set(added.get(rel, [])):
                print(f"ADVISORY {name} rule C: the mutant edits no line the diff added, so its kill pins a neighbour", flush=True)
        return SURVIVE_RC if bad else 0
    finally:
        ws.close() if not in_place else ws.finish()


def pin_only(root: Path, reviewed: str, head: str) -> str | None:
    """None when every commit in reviewed..head is mutation-autofix's pin commit touching only the
    pin ledger, so the reviewed diff did not move; else the first reason it did."""
    r = git(root, "log", "--format=%H%x00%an%x00%s%x00%P", f"{reviewed}..{head}")
    if r.returncode:
        return "git log failed: " + r.stderr.strip()
    for row in filter(None, r.stdout.split("\n")):
        sha, author, subject, parents = row.split("\0")
        if len(parents.split()) != 1 or author != PIN_AUTHOR or subject != PIN_SUBJECT:
            return f"{sha[:10]} is not {PIN_AUTHOR}'s single-parent `{PIN_SUBJECT}` commit"
        paths = git(root, "diff-tree", "--no-commit-id", "--name-only", "-r", sha).stdout.split()
        off = [x for x in paths if not x.startswith(PIN_PATHS)]
        if off:
            return f"{sha[:10]} touches {', '.join(off)}, outside the pin ledger"
    return None


# --- entry point -----------------------------------------------------------
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--spec")
    ap.add_argument("--diff")
    ap.add_argument("--cmd")
    ap.add_argument("--copy-tree", action="store_true", help="the default: run in a git-archive copy")
    ap.add_argument("--in-place", action="store_true", help="mutate the working tree under mutant_guard")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--timeout", type=float, default=None,
                    help="per-mutant seconds; default measured: 3 x the killing script's recorded or this host's baseline seconds")
    ap.add_argument("--fork-cap", type=int, default=FORKCAP[0],
                    help="kill the command's session past this many processes and report FORKCAP (0: no cap)")
    ap.add_argument("--max-mutants", type=int, default=0)
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--path", action="append", default=[], help="diff mode: only files under this prefix (repeatable)")
    ap.add_argument("--probe", action="store_true",
                    help="with --diff and --spec or --mutant: is each named mutant's kill a proof (rules A, B; C advisory)")
    ap.add_argument("--mutant", action="append", default=[], help="--probe: a drawn diff mutant, 'file:line OPERATOR'")
    ap.add_argument("--pin-only", nargs=2, metavar=("REVIEWED", "HEAD"),
                    help="rc 0 PIN-ONLY when REVIEWED..HEAD holds only mutation-autofix pin commits; else MOVED, rc 1")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    FORKCAP[0] = a.fork_cap
    try:
        if a.copy_tree and a.in_place:
            raise Refusal("--copy-tree and --in-place exclude each other")
        if a.pin_only:
            moved = pin_only(root, *a.pin_only)
            print("PIN-ONLY: the reviewed diff did not move" if moved is None else "MOVED: " + moved)
            return 0 if moved is None else SURVIVE_RC
        if a.probe:
            if not a.diff or not a.cmd:
                raise Refusal("--probe wants --diff base...HEAD and --cmd '<the killing check>'")
            spec = load_spec(a.spec, root) if a.spec else []
            cmd = shlex.split(a.cmd)
            return run_probe(a.diff, cmd, root, spec, a.mutant, a.in_place, Bound(cmd, root, a.timeout))
        if bool(a.spec) == bool(a.diff):
            raise Refusal("give exactly one of --spec and --diff")
        if not a.cmd and not a.list:
            raise Refusal("--cmd '<argv>' is required")
        cmd = shlex.split(a.cmd or "true")
        if a.spec:
            spec = load_spec(a.spec, root)
            ws = Workspace(root, [m["file"] for m in spec], a.in_place)
            try:
                return run_spec(spec, cmd, ws, Bound(cmd, root, a.timeout))
            finally:
                ws.close() if not a.in_place else ws.finish()
        return run_diff(a.diff, cmd, root, a.in_place, Bound(cmd, root, a.timeout), a.max_mutants, a.report_only, a.list, tuple(a.path))
    except Refusal as e:
        print("mutant_run: refusing: " + str(e), file=sys.stderr)
        return REFUSE_RC


# --- self-test ---------------------------------------------------------------
LIB = '''def clamp(x, lo, hi):
    if x < lo:
        return lo
    if x > hi:
        return hi
    return x
'''
LIB2 = LIB + '''

def norm(x):
    if x < 0:
        return 0
    scale = 2
    note(x)
    return x * scale


def note(x):
    pass


def label():
    """Say it.

    if x < 1:
        return 7
    """
    msg = "a < b"  # c > d
    on = True
    return msg, on
'''
PINNED = ("from lib import clamp\n"
          "assert clamp(-1, 0, 5) == 0 and clamp(9, 0, 5) == 5 and clamp(3, 0, 5) == 3\n"
          "assert clamp(0, 0, 5) == 0 and clamp(5, 0, 5) == 5\n")
NORM_PINNED = ("from lib import norm\nimport lib\nseen = []\nlib.note = seen.append\n"
               "assert norm(-1) == 0 and norm(0) == 0 and norm(2) == 4 and seen == [0, 2]\n"
               "assert lib.label() == ('a < b', True)\n")
STM = '''import os


def f(x):
    """Doc."""
    total = x + 1
    kept = x * 2
    wide = (x +
            1 +
            2)
    print(os.sep)
    return kept
'''
TWIN = "A = 1\nB = 1\n"
TWIN_PINNED = ("import os, sys\n"
               "here = os.path.dirname(os.path.abspath(__file__))\n"
               "os.utime(os.path.join(here, 'twin.py'), (0, 0))  # every run inside one mtime second, as on a fast host\n"
               "sys.path.insert(0, here)\n"
               "import twin\n"
               "sys.exit(twin.A != 1)\n")
SHR = 'def g(x):\n    a = 1; b = 2\n    if x: y = 1\n    c = 3  # note\n    return a\n'
STM_PINNED = "from stm import f\nassert f(3) == 6\n"
LOOSE = "from lib import clamp\nassert clamp(3, 0, 5) == 3\n"


def _can_subreap() -> bool:
    """Whether this host has a child subreaper (Linux prctl); the flag is restored as found."""
    prev = _subreaper(1)
    return prev >= 0 and _subreaper(prev) >= 0


def _no_session(sid: int) -> bool:
    """True once no process has session id `sid` (polled for up to 5 s)."""
    for _ in range(50):
        if not family(sid, ""):
            return True
        time.sleep(0.1)
    return False


def _zombie(pid: int) -> bool:
    """True once `pid` is a zombie, i.e. exited and not yet reaped (polled for up to 5 s)."""
    for _ in range(50):
        if any(row[0] == pid and row[1] == "Z" for row in _ptable()):
            return True
        time.sleep(0.1)
    return False


def _gone(pid: str) -> bool:
    """True once the process `pid` no longer exists (polled for up to 5 s)."""
    for _ in range(50):
        try:
            os.kill(int(pid), 0)
        except (ProcessLookupError, ValueError):
            return True
        time.sleep(0.1)
    return False


class _Procfs:
    """The procfs root is `root` for the life of the block: the platform, injected."""

    def __init__(self, root: Path):
        self.root = root

    def __enter__(self):
        self.saved, PROCFS[0] = PROCFS[0], self.root

    def __exit__(self, *exc):
        PROCFS[0] = self.saved


def _fake_procfs(root: Path, environ: dict[int, bytes]) -> None:
    """Write the live process table under `root` as procfs lays it out (`<pid>/stat`, and
    `<pid>/environ` for the pids in `environ`), so the procfs readers run on a host without one.
    Every comm holds `) `, which a stat line is split after the LAST of."""
    for pid, state, ppid, pgrp, session in _ptable():
        (root / str(pid)).mkdir(parents=True)
        (root / str(pid) / "stat").write_text(f"{pid} (a) b) {state} {ppid} {pgrp} {session or 0} 0 -1\n")
        if pid in environ:
            (root / str(pid) / "environ").write_bytes(environ[pid])


def _procless_checks(check, skip, tmp: Path, host: Path = Path("/proc")) -> None:
    """family() and _reap() read the process table alike with no procfs, through a faked procfs
    root, and through the host's own (`host`), a leg skipped, counted, where the host has none."""
    (tmp / "ps").write_text("#!/bin/sh\nexit 7\n")
    (tmp / "ps").chmod(0o755)
    tok = f"st-{os.getpid()}"
    check("procfs: a Linux host has one, so its leg below is not skipped there",
          (Path("/proc", "self", "stat").is_file()) == sys.platform.startswith("linux"))
    for label, root in (("with no procfs", None), ("through a faked procfs root", tmp / "fake-proc"),
                        ("through the host's procfs (null control)", host)):
        procfs = root is not None
        if root == host and not (host / "self" / "stat").is_file():
            skip(f"no-procfs: {label}, every arm", f"this host has no {host}; the faked root above drives the same readers")
            continue
        lone = subprocess.Popen(["sleep", "30"], start_new_session=True)
        kid = subprocess.Popen(["sleep", "30"], env=dict(os.environ, MUTANT_RUN_TOKEN=tok + "0"))  # a near miss
        marked = subprocess.Popen(["sleep", "30"], env=dict(os.environ, MUTANT_RUN_TOKEN=tok))
        dead = subprocess.Popen(["true"])
        try:
            check(f"no-procfs: {label}, the premise: the exited child is still a zombie when the table is read",
                  _zombie(dead.pid))  # polled: os.waitid's WNOWAIT is not on macOS
            if root == tmp / "fake-proc":
                mark = f"MUTANT_RUN_TOKEN={tok}".encode()
                _fake_procfs(root, {marked.pid: b"A=1\0" + mark + b"\0", kid.pid: mark + b"0\0A=" + mark + b"\0"})
            with _Procfs(root or tmp / "no-proc"):
                by_session, by_root = family(lone.pid, ""), family(lone.pid, "", skip=frozenset({marked.pid}), root=os.getpid())
                by_token = family(lone.pid, tok)
                _reap(frozenset({kid.pid, marked.pid}), lone.pid)
                path, os.environ["PATH"] = os.environ["PATH"], f"{tmp}{os.pathsep}{os.environ['PATH']}"
                try:
                    broken = repr(family(lone.pid, ""))
                except OSError as e:
                    broken = str(e)
                finally:
                    os.environ["PATH"] = path
                if not procfs:  # a staged `ps`: the rows no live table yields on demand
                    stale = subprocess.Popen(["true"])
                    stale.wait()  # reaped, so os.getsid refuses its pid
                    (tmp / "staged").mkdir()
                    (tmp / "staged" / "ps").write_text(
                        f"#!/bin/sh\necho '{lone.pid} Ss {os.getpid()} {lone.pid}'\necho '{stale.pid} S 1 1'\n"
                        f"echo 'no table row'\necho '{kid.pid} Zs 1 {lone.pid}'\n")
                    (tmp / "staged" / "ps").chmod(0o755)
                    os.environ["PATH"] = f"{tmp / 'staged'}{os.pathsep}{path}"
                    try:
                        staged = family(lone.pid, "")
                    finally:
                        os.environ["PATH"] = path
                    check(f"no-procfs: {label}, a row whose session os.getsid refuses takes no other row's, a line that is "
                          "no row is passed over, and a `Zs` zombie in the command's group is not counted", staged == [lone.pid])
            check(f"no-procfs: {label}, family() finds a command by its session",
                  lone.pid in by_session and kid.pid not in by_session)
            check(f"no-procfs: {label}, family() finds the driver's descendants by ppid, zombies excluded",
                  set(by_root) == {kid.pid, lone.pid})  # never `dead`, nor the `ps` that listed the table
            check(f"no-procfs: {label}, a process outside the command's session is found by its token "
                  + ("(the environ leg), and one carrying a longer token is not" if procfs else "only with procfs (no environ leg without it)"),
                  (marked.pid in by_token) == procfs and kid.pid not in by_token)
            check(f"no-procfs: {label}, _reap() collects a dead child it does not skip",
                  dead.pid not in {row[0] for row in _ptable()})
            check(f"no-procfs: {label}, a failing `ps` " + ("is never read: the table is procfs" if procfs
                  else "refuses (OSError), never an empty table that turns the cap off"),
                  broken.startswith("ps exited 7") != procfs)
        finally:
            for p in (lone, kid, marked):
                p.kill()
                p.wait()


FIX_BASE = "def cap(x):\n    return min(x, 10)\n\n\nLIMIT = 10  # old note\n"
FIX_HEAD = "def twice(x):\n    return x * 2\n\n\ndef cap(x):\n    return min(x, 9)\n\n\nLIMIT = 10  # new note\n"
MOD_HEAD = "from os import sep\n\nCONST = 3\n\n\ndef kept():\n    return 2\n"
MOD_BASE = MOD_HEAD + "\n\ndef lifted():\n    return 1\n"
USE_BASE = ("from pkg import mod\nfrom . import mod as m2\nimport pkg.mod as m3\n\n\n"
            "def f():\n    return mod.lifted()\n\n\ndef g():\n    return (mod.kept(), mod.CONST, mod.sep)\n\n\n"
            "def h2():\n    return m2.lifted()\n\n\ndef h3():\n    return m3.lifted()\n")
USE_HEAD = USE_BASE.replace(".lifted()", ".kept()").replace("mod.sep)", "mod.sep, 1)")
HH_BASE = "def hh(a):\n    if a:\n        return 1\n    pass\n    return 2\n"
HH_HEAD = "def hh(a):\n    if a:\n        return 1\n    else:\n        return 2\n"


def _revert_probe_checks(check, repo: Path, g, drive, env, left) -> None:
    """LINE_REVERT, the changed-first order, the vacuity probe's rules, the measured bound and pin-only."""
    rev = lambda: subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, env=env).stdout.strip()  # noqa: E731
    w = lambda rel, body: (repo / rel).parent.mkdir(parents=True, exist_ok=True) or (repo / rel).write_text(body)  # noqa: E731
    for rel, body in (("fix.py", FIX_BASE), ("check_ne.py", "from fix import cap\nassert cap(12) != 10\n"),
                      ("check_weak.py", "from fix import cap\nassert cap(3) == 3\n"),
                      ("pkg/__init__.py", ""), ("pkg/mod.py", MOD_BASE), ("pkg/use.py", USE_BASE), ("hh.py", HH_BASE)):
        w(rel, body)
    g("add", "-A")
    g("commit", "-q", "-m", "revert base")
    base = rev()
    w("fix.py", FIX_HEAD)
    w("check_fix.py", "from fix import cap\nassert cap(12) == 9 and cap(3) == 3\n")
    head_sha1 = __import__("hashlib").sha1(FIX_HEAD.encode()).hexdigest()
    w("check_hash.py", f"import hashlib, pathlib\nassert hashlib.sha1(pathlib.Path('fix.py').read_bytes()).hexdigest() == '{head_sha1}'\n")
    w("pkg/mod.py", MOD_HEAD)
    w("pkg/use.py", USE_HEAD)
    w("hh.py", HH_HEAD)
    g("add", "-A")
    g("commit", "-q", "-m", "the fix")
    rng = f"{base}...HEAD"
    rc, out, _ = drive("--diff", rng, "--list")
    lines = out.splitlines()
    check("LINE_REVERT: the 1:1-modified line is drawn as its base text, and it is listed first",
          lines[:1] == ["MUTANT fix.py:6 LINE_REVERT  return min(x, 10)"])
    ln = lambda text: USE_HEAD.splitlines().index(text) + 1  # noqa: E731
    fl, gl, h2, h3 = ln("    return mod.kept()"), ln("    return (mod.kept(), mod.CONST, mod.sep, 1)"), ln("    return m2.kept()"), ln("    return m3.kept()")
    owed = sorted(l for l in lines if l.startswith("HAND-OWED "))
    check("LINE_REVERT: a revert naming a module attribute the head removed is HAND-OWED, never run, whichever import "
          "form binds the module (`from pkg import mod`, `from . import mod as m2`, `import pkg.mod as m3`)",
          owed == sorted([f"HAND-OWED pkg/use.py:{fl} LINE_REVERT  return mod.lifted()  [HAND-OWED: names mod.lifted, gone at the head]",
                          f"HAND-OWED pkg/use.py:{h2} LINE_REVERT  return m2.lifted()  [HAND-OWED: names m2.lifted, gone at the head]",
                          f"HAND-OWED pkg/use.py:{h3} LINE_REVERT  return m3.lifted()  [HAND-OWED: names m3.lifted, gone at the head]"]))
    check("LINE_REVERT: a revert naming a function, an assignment and an import the head module still defines is drawn, not HAND-OWED",
          f"MUTANT pkg/use.py:{gl} LINE_REVERT  return (mod.kept(), mod.CONST, mod.sep)" in lines)
    first_other = next(i for i, l in enumerate(lines) if " LINE_REVERT " not in l)
    check("order: every LINE_REVERT, across files, precedes every other operator's mutant",
          all(" LINE_REVERT " not in l for l in lines[first_other:]))
    check("diff: each mutant is listed once (a hunk at a file boundary is read once)", len(lines) == len(set(lines)))
    check("LINE_REVERT: `from .. import mod as m4` in pkg/sub resolves two levels up to pkg/mod.py",
          gone_names("pkg/sub/x.py", "    return m4.lifted()", "from .. import mod as m4\n", repo) == ["m4.lifted"])
    check("unparsable input: _module_names is None and gone_names names nothing",
          _module_names(repo / "no-such.py") is None and gone_names("x.py", "    return a.b", "def (", repo) == [])
    check("LINE_REVERT: the operator set names it, and every drawn operator is in the set",
          "LINE_REVERT" in OPERATORS and {l.split()[2] for l in lines} <= set(OPERATORS))
    check("LINE_REVERT: exactly one per 1:1-modified line, none for pure additions (the twice() lines)",
          sorted(l.split()[1] for l in lines if " LINE_REVERT " in l) == sorted(["fix.py:6"] + [f"pkg/use.py:{n}" for n in (fl, gl, h2, h3)]))
    check("LINE_REVERT: a comment-only change (LIMIT's note) and a revert that does not compile (hh.py's else) draw none",
          not any(l.split()[1] in ("fix.py:9",) or l.split()[1].startswith("hh.py") for l in lines if " LINE_REVERT " in l))
    for label, old, new, want in (
            ("one string for another of the same length draws one", 'x = "ab"\n', 'x = "cd"\n', 1),
            ("an inner-spacing-only change draws none", "x = [1,2]\n", "x = [1, 2]\n", 0),
            ("a docstring-only change draws none", 'def f():\n    """Old."""\n', 'def f():\n    """New."""\n', 0)):
        n = len(new.splitlines())
        drawn = _revert_mutants("s.py", new, new.splitlines(keepends=True), {n: old.splitlines()[-1]}, set(), repo)
        check("LINE_REVERT: " + label, [m[1:3] for m in drawn] == [(n, "LINE_REVERT")] * want)
    code = 'def f():\n    """Doc."""\n    return "%s"'  # no newline at the end: the revert keeps that
    drawn = [_revert_mutants("s.py", code % "cd", (code % "cd").splitlines(keepends=True), {3: '    return "ab"'}, skip, repo)
             for skip in (set(), {3})]
    check("LINE_REVERT: code under a docstring is reverted to the base's exact text, and a skipped line draws none",
          [m[1:4] for m in drawn[0]] == [(3, "LINE_REVERT", code % "ab")] and drawn[1] == [])
    rc, out, _ = drive("--diff", rng, "--list", "--max-mutants", "1")
    check("order: --max-mutants 1 keeps the fix's revert, not the earlier added line's mutant (cap after the order)",
          out.splitlines() == ["MUTANT fix.py:6 LINE_REVERT  return min(x, 10)"])
    rc, out, _ = drive("--diff", rng, "--path", "fix.py", "--cmd", "python3 check_fix.py", "--report-only")
    check("LINE_REVERT: a test pinning the fix kills its revert", rc == 0 and "LINE_REVERT" not in out)
    rc, out, _ = drive("--diff", rng, "--path", "fix.py", "--cmd", "python3 check_weak.py", "--report-only")
    check("LINE_REVERT: a test that does not tell 10 from 9 leaves the revert SURVIVED (mutation proof of the operator)",
          "SURVIVED fix.py:6 LINE_REVERT  return min(x, 10)" in out.splitlines())
    pkg_ok = ("python3 -c \"import os; from pkg import use; assert use.f() == 2 and use.g() == (2, 3, os.sep, 1) "
              "and use.h2() == 2 and use.h3() == 2\"")
    rc, out, _ = drive("--diff", rng, "--path", "pkg/", "--cmd", pkg_ok)
    check("LINE_REVERT: a run that kills every other pkg/ mutant still exits 1 on the three HAND-OWED lines alone",
          rc == 1 and sorted(out.splitlines()) == owed)

    probe = ("--probe", "--diff", rng)
    rc, out, _ = drive(*probe, "--mutant", "fix.py:6 LINE_REVERT", "--cmd", "python3 check_fix.py")
    check("probe: the fix reverted, killed by the test the diff added, is a PROOF, rc 0 (null control)",
          rc == 0 and out.splitlines() == ["PROOF fix.py:6 LINE_REVERT: killed by check_fix.py, which the diff changed; "
                                           "green on the head and on an inert edit"])
    spec = repo.parent / "probe-spec.json"
    spec.write_text(json.dumps([{"name": "nine", "file": "fix.py", "old": "min(x, 9)", "new": "min(x, 8)"},
                                {"name": "nb", "file": "fix.py", "old": "def cap(x):", "new": "def cap(y):"}]))
    rc, out, _ = drive(*probe, "--spec", str(spec), "--cmd", "python3 check_fix.py")
    got = out.splitlines()
    check("probe: the fix perturbed (9 to 8), killed by the changed test, is a PROOF with no advisory (null control)",
          rc == 0 and got[0].startswith("PROOF nine: ") and not any(l.startswith("ADVISORY nine") for l in got))
    check("probe: rule C is advisory: a mutant on an unchanged line is a PROOF and an ADVISORY, rc 0",
          "ADVISORY nb rule C: the mutant edits no line the diff added, so its kill pins a neighbour" in got)
    rc, out, _ = drive(*probe, "--mutant", "fix.py:6 LINE_REVERT", "--cmd", "python3 check_ne.py check_fix.py")
    check("probe: the killing check is the files the command names, so naming the changed test too is a PROOF",
          rc == 0 and out.startswith("PROOF "))
    spec.write_text(json.dumps([{"name": "ten", "file": "fix.py", "old": "min(x, 9)", "new": "min(x, 10)"}]))
    rc, out, _ = drive(*probe, "--spec", str(spec), "--cmd", "python3 check_ne.py")
    check("probe: rule A: a kill by a test the diff neither added nor changed is VACUOUS, rc 1",
          rc == 1 and out.splitlines() == ["VACUOUS ten rule A: killed by check_ne.py, none of which the diff added or changed"])
    rc, out, _ = drive(*probe, "--spec", str(spec), "--cmd", "python3 check_hash.py")
    check("probe: rule B: a changed test that fails on an inert edit kills any change, VACUOUS, rc 1",
          rc == 1 and out.splitlines() == ["VACUOUS ten rule B: the killing check also fails on an inert edit of fix.py, so it kills any change"])
    rc, out, _ = drive(*probe, "--mutant", "fix.py:2 RETURN_DEL", "--cmd", "python3 check_fix.py")
    check("probe: a mutant the changed test does not kill is SURVIVED, no proof, rc 1",
          rc == 1 and out.splitlines() == ["SURVIVED fix.py:2 RETURN_DEL: not killed, so no proof"])
    for label, args in (("a mutant the diff does not draw", [*probe, "--mutant", "fix.py:1 GUARD_OFF"]),
                        ("a HAND-OWED mutant", [*probe, "--mutant", f"pkg/use.py:{fl} LINE_REVERT"]), ("no mutant", [*probe]),
                        ("a diff end spelled other than HEAD, even HEAD's own sha", ["--probe", "--diff", f"{base}...{rev()}", "--mutant", "fix.py:6 LINE_REVERT"]),
                        ("an unresolvable base", ["--probe", "--diff", "nobase...HEAD", "--spec", str(spec)])):
        rc, out, err = drive(*args, "--cmd", "python3 check_fix.py")
        check(f"probe: {label} is refused, rc 2, nothing run", rc == 2 and out == "")
    rc, out, _ = drive(*probe, "--mutant", "fix.py:6 LINE_REVERT")
    check("probe: no --cmd is refused, rc 2", rc == 2 and out == "")
    rc, out, _ = drive(*probe, "--mutant", "fix.py:6 LINE_REVERT", "--cmd", "python3 check_fix.py", "--in-place")
    clean = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True, env=env).stdout == ""
    check("probe: --in-place guards the named mutant's file, proves the same kill and leaves the tree clean",
          rc == 0 and out.startswith("PROOF fix.py:6 LINE_REVERT: ") and clean)
    check("probe: no archive copy is left behind", not left())
    w("fix.py", FIX_BASE)
    g("commit", "-q", "-am", "fix reverted, tests kept")
    spec.write_text(json.dumps([{"name": "eleven", "file": "fix.py", "old": "min(x, 10)", "new": "min(x, 11)"}]))
    rc, out, err = drive(*probe, "--spec", str(spec), "--cmd", "python3 check_fix.py")
    check("probe: rule B: with the fix reverted the changed test is red on the head, so every kill is VACUOUS and nothing more runs (null control)",
          rc == 1 and len(out.splitlines()) == 1 and "Traceback" not in err
          and out.startswith("VACUOUS eleven rule B: the killing check fails on the unmutated head (UNMEASURED on this host"))
    g("revert", "--no-edit", "HEAD")

    spec.write_text(json.dumps([{"name": "nine", "file": "fix.py", "old": "min(x, 9)", "new": "min(x, 8)"}]))
    rc, out, err = drive("--spec", str(spec), "--cmd", "python3 check_fix.py")
    check("bound: with nothing recorded the per-mutant timeout is the 60 s floor over this host's baseline",
          "per-mutant timeout 60s = max(60, 3 x max(no recorded script, this host's baseline " in err)
    w("tests/closures_recorded/check_fix.py.json", json.dumps({"seconds": 40.0, "rc": 0}))
    g("add", "-A")
    g("commit", "-q", "-m", "record")
    rc, out, err = drive("--spec", str(spec), "--cmd", "python3 check_fix.py")
    check("bound: a script tests/closures_recorded/ records 40 s for gets 3 x 40 = 120 s per mutant",
          "per-mutant timeout 120s = max(60, 3 x max(check_fix.py recorded 40s, " in err)
    w("tests/closures_recorded/check_fix.py.json", json.dumps({"seconds": 400.0}))
    w("tests/closures_recorded/tests/features.py.json", json.dumps({"seconds": 9.0}))
    check("bound: the unedited run's own bound is 600 s, or 3 x the recorded seconds where that is longer",
          Bound(["python3", "check_ne.py"], repo, None).baseline() == BASELINE_FLOOR_S == 600.0
          and Bound(["python3", "check_fix.py"], repo, None).baseline() == 1200.0)
    check("bound: features_block.py reads tests/features.py's recorded seconds",
          recorded_seconds(["python3", "tools/audit/seat/features_block.py", "M"], repo) == ("tests/features.py", 9.0))
    alone = Path(tempfile.mkdtemp()) / "tools" / "audit" / "seat"
    alone.mkdir(parents=True)
    shutil.copy2(Path(__file__), alone / "mutant_run.py")
    probe = subprocess.run([sys.executable, "-I", "-c",
                            "import importlib.util, sys; from pathlib import Path\n"
                            "s = importlib.util.spec_from_file_location('mr', sys.argv[1]); m = importlib.util.module_from_spec(s)\n"
                            "s.loader.exec_module(m); print(m.recorded_seconds(['python3', 'check_fix.py'], Path(sys.argv[2])))",
                            str(alone / "mutant_run.py"), str(repo)], capture_output=True, text=True)
    shutil.rmtree(alone.parents[2], ignore_errors=True)
    check("bound: a copy of this tool with no tests/closure.py beside it reads the recording, as prepr's scratch tree runs it",
          probe.returncode == 0 and probe.stdout.strip() == "('check_fix.py', 400.0)")
    import closure  # noqa: PLC0415  (the literal this tool carries is tests/closure.py's directory)
    check("bound: the recordings directory read here is tests/closure.py's RECORDED_REL",
          RECORDED_DIR + "/" == closure.RECORDED_REL)
    g("checkout", "--", "tests/closures_recorded")
    g("clean", "-fdq", "--", "tests/closures_recorded")
    rc, out, err = drive("--spec", str(spec), "--cmd", "python3 check_fix.py", "--timeout", "7")
    check("bound: an explicit --timeout is used as given", "per-mutant timeout 7s (given)" in err)

    reviewed = rev()
    w("tests/mutation_budgets.json", "{}\n")
    g("add", "-A")
    bot = "--author=github-actions[bot] <41898282+github-actions[bot]@users.noreply.github.com>"
    g("commit", "-q", bot, "-m", PIN_SUBJECT)
    rc, out, _ = drive("--pin-only", reviewed, "HEAD")
    check("pin-only: the bot's pin commit over the ledger alone leaves the reviewed diff where it was, rc 0",
          rc == 0 and out.strip() == "PIN-ONLY: the reviewed diff did not move")
    rc, out, _ = drive("--diff", f"{reviewed}...HEAD", "--list")
    check("LINE_REVERT: a diff with no production line yields no revert mutant (null control)", rc == 0 and out == "")
    w("fix.py", FIX_HEAD + "# x\n")
    g("commit", "-q", "-a", bot, "-m", PIN_SUBJECT)
    rc, out, _ = drive("--pin-only", reviewed, "HEAD")
    check("pin-only: a pin-subject commit touching production MOVES the diff, rc 1",
          rc == 1 and out.startswith("MOVED: ") and "touches fix.py, outside the pin ledger" in out)
    g("reset", "-q", "--hard", "HEAD~1")
    w("tests/mutation_budgets.json", "{\"a\": 1}\n")
    g("commit", "-q", "-am", PIN_SUBJECT)
    rc, out, _ = drive("--pin-only", reviewed, "HEAD")
    check("pin-only: the same ledger commit by anyone but the bot MOVES the diff, rc 1",
          rc == 1 and "is not github-actions[bot]'s single-parent" in out)
    rc, out, _ = drive("--pin-only", "no-such-ref", "HEAD")
    check("pin-only: an unreadable range is MOVED (git log failed), never PIN-ONLY", rc == 1 and out.startswith("MOVED: git log failed"))


def _self_test() -> int:
    sys.path.insert(0, str(ROOT / "tests"))
    from throwaway_git import throwaway_git_init
    fails = checks = skips = 0

    def check(name: str, ok: bool) -> None:
        nonlocal fails, checks
        checks += 1
        fails += not ok
        print(("  ok   " if ok else "  FAIL ") + name)

    def skip(name: str, why: str) -> None:
        nonlocal skips
        skips += 1
        print(f"  skip {name} -- {why}")

    tmp = Path(tempfile.mkdtemp(prefix="mutrun-st-"))
    _procless_checks(check, skip, tmp)
    scratch = tmp / "tmpdir"
    scratch.mkdir()
    try:
        repo = tmp / "repo"
        repo.mkdir()
        env = throwaway_git_init(repo, "-q", "-b", "main")
        g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, env=env)  # noqa: E731
        for name, body in (("lib.py", LIB), ("check_pinned.py", PINNED), ("check_loose.py", LOOSE),
                           ("check_norm.py", NORM_PINNED), ("twin.py", TWIN), ("check_twin.py", TWIN_PINNED)):
            (repo / name).write_text(body)
        (repo / "dev" / "audit" / "harnesses").mkdir(parents=True)
        shutil.copy(ROOT / "dev" / "audit" / "harnesses" / "mutant_guard.py", repo / "dev/audit/harnesses/mutant_guard.py")
        (repo / "custom_components" / "heatpump_optimizer").mkdir(parents=True)
        (repo / "custom_components/heatpump_optimizer/manifest.json").write_text("{}\n")
        g("add", "-A")
        g("commit", "-q", "-m", "base")
        base = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, env=env).stdout.strip()
        senv = dict(env, TMPDIR=str(scratch), PYTHONPATH="")

        def drive(*args, sig=None, watch=None, procfs=None):
            p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--root", str(repo), *args],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=str(repo),
                                 env=dict(senv, MUTANT_RUN_PROCFS=str(procfs)) if procfs else senv)
            if sig:
                for _ in range(150):
                    if watch():
                        break
                    time.sleep(0.1)
                p.send_signal(sig)
            out, err = p.communicate(timeout=120)
            return p.returncode, out, err

        spec = tmp / "spec.json"

        def write_spec(entries):
            spec.write_text(json.dumps(entries))

        bad = {"name": "ret_hi", "file": "lib.py", "old": "return lo", "new": "return hi"}
        write_spec([bad])
        pin = "python3 check_pinned.py"
        rc, out, _ = drive("--spec", str(spec), "--cmd", pin)
        check("spec: the NULL mutant reports SURVIVED and a pinned mutant KILLED",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "KILLED ret_hi"])
        rc, out, _ = drive("--spec", str(spec), "--cmd", "python3 check_loose.py", "--copy-tree")
        check("spec: a command that does not pin the line reports the mutant SURVIVED",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "SURVIVED ret_hi"])
        rc, out, err = drive("--spec", str(spec), "--cmd", 'python3 -c "raise SystemExit(1)"')
        check("spec: a red NULL is UNMEASURED on this host, never a kill: rc 3, and no mutant ran",
              rc == 3 and out.splitlines() == ["UNMEASURED NULL"] and "UNMEASURED on this host" in err)
        write_spec([{**bad, "old": "return"}])
        rc, out, err = drive("--spec", str(spec), "--cmd", pin)
        check("spec: an old text occurring twice is refused, rc 2, nothing run", rc == 2 and out == "" and "3 times" in err)
        write_spec([bad, {**bad, "file": "lib.py"}])
        rc, out, err = drive("--spec", str(spec), "--cmd", pin)
        check("spec: a name used twice is refused, rc 2", rc == 2 and out == "")
        write_spec([bad])
        (repo / "lib.py").write_text(LIB + "# dirty\n")
        rc, out, err = drive("--spec", str(spec), "--cmd", pin)
        check("spec: a target that differs from HEAD is refused, rc 2", rc == 2 and out == "" and "lib.py" in err)
        rc, out, err = drive("--spec", str(spec), "--cmd", pin, "--in-place")
        check("spec: --in-place refuses the same dirty target, rc 2", rc == 2 and out == "")
        g("checkout", "--", "lib.py")

        # two mutants: the second is only readable if the first was put back
        write_spec([bad, {"name": "no_edit_equiv", "file": "lib.py", "old": "    return x\n", "new": "    return x  # same\n"}])
        rc, out, _ = drive("--spec", str(spec), "--cmd", pin)
        check("spec: the file is restored between mutants (the second, an equivalent edit, SURVIVES)",
              out.splitlines() == ["SURVIVED NULL", "KILLED ret_hi", "SURVIVED no_edit_equiv"])

        # `python3 -I` writes bytecode whatever the environment says; equal-size mutants inside one mtime second
        # (the lib.py mutant runs twin.py restored, so it reads the restored file's bytecode, not a_off's)
        write_spec([{"name": "a_off", "file": "twin.py", "old": "A = 1", "new": "A = 2"},
                    {"name": "lib_equiv", "file": "lib.py", "old": "    return x\n", "new": "    return x  # same\n"},
                    {"name": "b_off", "file": "twin.py", "old": "B = 1", "new": "B = 2"}])
        rc, out, _ = drive("--spec", str(spec), "--cmd", "python3 -I check_twin.py")
        check("spec: under `python3 -I` each equal-size mutant, and each file it restores, runs its own code, "
              "not the last run's cached bytecode",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "KILLED a_off", "SURVIVED lib_equiv", "SURVIVED b_off"])

        # a kill mid-run
        write_spec([bad])
        flag = tmp / "running.flag"
        slow = f"python3 -c \"import pathlib, time; pathlib.Path('{flag}').write_text('x'); time.sleep(60)\""
        listing = lambda: {p.name for p in scratch.iterdir()}  # noqa: E731
        for mode in ("--copy-tree", "--in-place"):
            flag.unlink(missing_ok=True)
            # NULL runs first and would sleep: make the command fast on the unedited tree
            cmd = ("python3 -c \"import pathlib, sys, time\n"
                   "src = pathlib.Path('lib.py').read_text()\n"
                   "if 'return hi\\n    if x > hi' in src:\n"
                   f"    pathlib.Path('{flag}').write_text(str(__import__('os').getpid())); time.sleep(60)\"")
            rc, out, err = drive("--spec", str(spec), "--cmd", cmd, mode, sig=signal.SIGTERM, watch=flag.exists)
            clean = subprocess.run(["git", "-C", str(repo), "status", "--porcelain", "--", "lib.py"],
                                   capture_output=True, text=True, env=env).stdout == ""
            check(f"SIGTERM mid-mutant ({mode}): rc 143, tree byte-identical, no copy left behind",
                  rc == 143 and clean and (repo / "lib.py").read_text() == LIB and not listing())
            check(f"SIGTERM mid-mutant ({mode}): the running command was killed with the driver", _gone(flag.read_text()))
            flag.unlink(missing_ok=True)

        # a kill mid-mutant in place leaves no cached bytecode of the mutant beside the restored file
        hang_twin = tmp / "hang_twin.py"
        hang_twin.write_text("import os, pathlib, sys, time\n"
                             "os.utime('twin.py', (0, 0)); sys.path.insert(0, os.getcwd()); import twin\n"
                             f"if twin.A == 2: pathlib.Path({str(flag)!r}).write_text(str(os.getpid())); time.sleep(60)\n")
        write_spec([{"name": "a_off", "file": "twin.py", "old": "A = 1", "new": "A = 2"}])
        rc, out, err = drive("--spec", str(spec), "--cmd", f"python3 -I {hang_twin}", "--in-place",
                             sig=signal.SIGTERM, watch=flag.exists)
        after = subprocess.run(["python3", "-I", "check_twin.py"], cwd=str(repo), capture_output=True).returncode
        check("SIGTERM mid-mutant (--in-place): the restored file runs as itself, not as the mutant's cached bytecode",
              rc == 143 and flag.exists() and after == 0)  # the flag: the mutant was imported, so cached
        shutil.rmtree(repo / "__pycache__", ignore_errors=True)
        flag.unlink(missing_ok=True)
        write_spec([bad])

        # a hung mutant is a kill, and its process group goes with it
        pidf = tmp / "hung.pid"
        hang = ("python3 -c \"import pathlib, time\n"
                "if 'return hi\\n    if x > hi' in pathlib.Path('lib.py').read_text():\n"
                f"    pathlib.Path('{pidf}').write_text(str(__import__('os').getpid())); time.sleep(60)\"")
        t0 = time.monotonic()
        rc, out, _ = drive("--spec", str(spec), "--cmd", hang, "--timeout", "2")
        check("spec: a mutant that hangs past --timeout is KILLED, and its command is killed rather than waited out",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "KILLED ret_hi"] and time.monotonic() - t0 < 30
              and _gone(pidf.read_text()))
        for label, body in (("not a list", "{}"), ("not JSON", "[oops"), ("missing keys", '[{"name": "a"}]'),
                            ("empty old", json.dumps([{**bad, "old": ""}])), ("old equals new", json.dumps([{**bad, "new": "return lo"}])),
                            ("absent file", json.dumps([{**bad, "file": "nope.py"}])),
                            ("old absent", json.dumps([{**bad, "old": "zzz"}])), ("NULL name", json.dumps([{**bad, "name": "NULL"}]))):
            spec.write_text(body)
            rc, out, _ = drive("--spec", str(spec), "--cmd", pin)
            check(f"spec: {label} is refused, rc 2, nothing run", rc == 2 and out == "")
        write_spec([bad])
        for label, args in (("both --spec and --diff", ["--spec", str(spec), "--diff", "a...b", "--cmd", pin]),
                            ("neither", ["--cmd", pin]), ("no --cmd", ["--spec", str(spec)]),
                            ("--copy-tree with --in-place", ["--spec", str(spec), "--cmd", pin, "--copy-tree", "--in-place"]),
                            ("--in-place with a diff end that is not HEAD", ["--diff", f"{base}...{base}", "--cmd", pin, "--in-place"]),
                            ("a two-dot --diff", ["--diff", "HEAD", "--cmd", pin]),
                            ("an unresolvable --diff base", ["--diff", "nobase...HEAD", "--cmd", pin])):
            rc, out, _ = drive(*args)
            check(f"main: {label} is refused, rc 2", rc == 2 and out == "")

        # diff mode
        (repo / "lib.py").write_text(LIB2)
        g("commit", "-q", "-am", "add norm")
        rng = f"{base}...HEAD"
        rc, out, _ = drive("--diff", rng, "--list")
        ops = {l.split()[2] for l in out.splitlines() if l.startswith("MUTANT ")}
        check("diff: pure additions yield the six line operators, and no LINE_REVERT (null control: no base line to restore)",
              ops == set(OPERATORS) - {"LINE_REVERT"})
        rc, out, _ = drive("--diff", rng, "--list")
        listed = [l for l in out.splitlines() if l.startswith("MUTANT ")]
        src2 = LIB2.splitlines()
        doc = {i + 1 for i, l in enumerate(src2) if l.strip() in ("if x < 1:", "return 7", "Say it.") or l.strip().startswith('"""')}
        msg = next(i + 1 for i, l in enumerate(src2) if l.strip().startswith("msg ="))
        check("diff: no mutant inside a multi-line string, and none from a < or # inside a string literal",
              doc and not any(int(l.split()[1].split(":")[1]) in doc | {msg} for l in listed if l.split()[2] != "STMT_DEL"))
        check("diff: a True constant is flipped", any(l.endswith("on = False") for l in listed))
        rc, out, _ = drive("--diff", rng, "--cmd", "python3 check_norm.py")
        check("diff: a self-test that pins the guard, return, bound, call and constant leaves no survivor, rc 0",
              rc == 0 and "SURVIVED" not in out)
        rc, out, _ = drive("--diff", rng, "--cmd", "python3 check_loose.py")
        survivors = [l for l in out.splitlines() if l.startswith("SURVIVED ")]
        check("diff: a self-test that does not pin them leaves survivors, rc 1, one line each",
              rc == 1 and len(survivors) >= 5 and {l.split()[2] for l in survivors} == set(OPERATORS) - {"LINE_REVERT"})
        rc, out, _ = drive("--diff", rng, "--cmd", "python3 check_norm.py", "--in-place")
        clean = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True, env=env).stdout == ""
        check("diff: --in-place over a pinning command leaves no survivor and the tree clean", rc == 0 and out == "" and clean)
        rc, out, _ = drive("--diff", rng, "--cmd", "python3 check_loose.py", "--in-place", "--max-mutants", "4")
        check("diff: --max-mutants caps the pass (4 mutants, at most 4 lines)", rc == 1 and 0 < len(out.splitlines()) <= 4)
        rc, out, _ = drive("--diff", rng, "--cmd", "python3 check_loose.py", "--report-only")
        check("diff: --report-only prints the survivors and exits 0", rc == 0 and "SURVIVED" in out)
        rc, out, _ = drive("--diff", rng, "--cmd", 'python3 -c "raise SystemExit(1)"')
        check("diff: a command failing on the unedited tree is BASELINE FAILS, rc 3", rc == 3 and "BASELINE FAILS" in out)
        rc, out, _ = drive("--diff", f"HEAD...HEAD", "--cmd", "python3 check_loose.py")
        check("diff: an empty diff prints no survivor and exits 0 (null control)", rc == 0 and out == "")
        status = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, text=True, env=env).stdout
        check("diff: the working tree is clean after every run", status == "" and not listing())

        # fork cap: a command that forks a chain without end is stopped and left no process behind
        chain, gate, pidf = tmp / "chain.sh", tmp / "gate.sh", tmp / "gate.pid"
        chain.write_text('n=$1; [ "$n" -le 0 ] && exit 0; sleep 0.02; sh "$0" $((n - 1))\n')
        gate.write_text(f'echo $$ > {pidf}; grep -q "return lo" lib.py && exit 0; sh {chain} "$1"\n')
        write_spec([bad])
        t0 = time.monotonic()
        rc, out, _ = drive("--spec", str(spec), "--cmd", f"sh {gate} 120", "--fork-cap", "32", "--timeout", "60")
        check("forkcap: an endless-style chain past a cap of 32 is FORKCAP, within seconds, never KILLED",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "FORKCAP ret_hi"] and time.monotonic() - t0 < 20)
        check("forkcap: no process of the capped session is left", _no_session(int(pidf.read_text())))
        capped = ("--spec", str(spec), "--cmd", f"sh {gate} 120", "--fork-cap", "32", "--timeout", "60")
        (tmp / "empty-proc").mkdir()
        rc, out, _ = drive(*capped, procfs=tmp / "empty-proc")
        check("forkcap: a driver whose MUTANT_RUN_PROCFS names an empty root sees no process, so the chain runs out (the root named is the one read)",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "SURVIVED ret_hi"])
        rc, out, _ = drive(*capped, procfs=tmp / "no-proc")
        check("forkcap: a driver whose MUTANT_RUN_PROCFS names no directory caps the same chain from `ps` (the macOS path, on any host)",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "FORKCAP ret_hi"])
        rc, out, _ = drive("--spec", str(spec), "--cmd", f"sh {gate} 120", "--fork-cap", "0", "--timeout", "60")
        check("forkcap: with the cap off the same chain runs out unbounded-by-the-driver and SURVIVES (mutation proof)",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "SURVIVED ret_hi"])
        rc, out, _ = drive("--spec", str(spec), "--cmd", f"sh {gate} 10", "--fork-cap", "32")
        check("forkcap: a bounded 10-process command under the same cap is unaffected (null control)",
              rc == 0 and out.splitlines() == ["SURVIVED NULL", "SURVIVED ret_hi"])

        # fork cap in the other two modes: a null run that re-enters, and a diff-mode mutant that does
        write_spec([bad])
        rc, out, err = drive("--spec", str(spec), "--cmd", f"sh {chain} 120", "--fork-cap", "32", "--timeout", "60")
        check("forkcap: a command that forks past the cap on the unedited tree is FORKCAP NULL, rc 3, no mutant run",
              rc == 3 and out.splitlines() == ["FORKCAP NULL"] and "forked past --fork-cap" in err)
        orig = tmp / "lib_orig.py"
        orig.write_text(LIB2)
        t0 = time.monotonic()
        rc, out, _ = drive("--diff", rng, "--path", "lib.py", "--max-mutants", "2", "--fork-cap", "32", "--timeout", "60",
                           "--cmd", f"sh -c 'cmp -s lib.py {orig} && exit 0; sh {chain} 120'")
        fl = out.splitlines()
        check("forkcap: a diff-mode mutant that forks past the cap is FORKCAP file:line OPERATOR, rc 1, never SURVIVED or KILLED",
              rc == 1 and len(fl) == 2 and all(re.match(r"FORKCAP lib\.py:\d+ [A-Z_]+  ", l) for l in fl)
              and time.monotonic() - t0 < 40)
        rc, out, _ = drive("--diff", rng, "--path", "lib.py", "--max-mutants", "2", "--fork-cap", "32", "--report-only",
                           "--cmd", f"sh -c 'cmp -s lib.py {orig} && exit 0; sh {chain} 120'")
        check("forkcap: under --report-only the same diff-mode FORKCAP lines print and rc is 0",
              rc == 0 and len(out.splitlines()) == 2 and all(l.startswith("FORKCAP ") for l in out.splitlines()))

        # fork cap: descendants that leave the process group or the session are still the command's
        esc = tmp / "esc.py"
        esc.write_text("import os, sys, time\n"
                       "mode, n = sys.argv[1], int(sys.argv[2])\n"
                       "if n <= 0:\n    time.sleep(120)\n    sys.exit(0)\n"
                       "pid = os.fork()\n"
                       "if pid == 0:\n"
                       "    {'pgrp': lambda: os.setpgid(0, 0), 'session': os.setsid, 'cleanenv': os.setsid, 'plain': lambda: None}[mode]()\n"
                       "    env = {} if mode == 'cleanenv' else os.environ\n"
                       "    os.execve(sys.executable, [sys.executable, sys.argv[0], mode, str(n - 1)], env)\n"
                       "time.sleep(0.02)\n"
                       "os.waitpid(pid, 0)\n")
        # a descendant that left the session is followed by the ppid leg alone once its environment is gone:
        # a host with no child subreaper (macOS, the BSDs) cannot run these cases, and says so per case
        check("subreaper: a Linux host has one, so no case below is skipped there", _can_subreap() == sys.platform.startswith("linux"))
        why = None if _can_subreap() else "no child subreaper (PR_SET_CHILD_SUBREAPER) on this host, so nothing follows a descendant out of its session"
        for mode in ("pgrp", "session", "cleanenv"):
            if why and mode != "pgrp":
                skip(f"forkcap: a chain that leaves its {mode} at every link", why)
                continue
            write_spec([bad])
            t0 = time.monotonic()
            rc, out, _ = drive("--spec", str(spec), "--cmd", f"sh -c 'grep -q \"return lo\" lib.py && exit 0; python3 {esc} {mode} 120'",
                               "--fork-cap", "32", "--timeout", "60")
            check(f"forkcap: a chain that leaves its {mode} at every link is FORKCAP, not waited out",
                  rc == 0 and out.splitlines() == ["SURVIVED NULL", "FORKCAP ret_hi"] and time.monotonic() - t0 < 30)
            left = subprocess.run(["pgrep", "-f", f"{esc} {mode}"], capture_output=True, text=True).stdout.split()
            check(f"forkcap: no {mode}-leaving descendant outlives the run", not left)
            for pid in left:
                os.kill(int(pid), signal.SIGKILL)
        for case, launch in (("left the session", "python3"), ("left the session, cleared its environment", f"env -i {sys.executable}")):
            name = f"forkcap: a daemon that {case} and outlived its command is killed at the command's exit"
            if why:
                skip(name, why)
                continue
            write_spec([bad])
            rc, out, _ = drive("--spec", str(spec), "--cmd",
                               f"sh -c 'setsid {launch} {esc} plain 0 </dev/null >/dev/null 2>&1 & exit 0'", "--timeout", "60")
            left = subprocess.run(["pgrep", "-f", f"{esc} plain 0"], capture_output=True, text=True).stdout.split()
            check(name, rc == 0 and not left)
            for pid in left:
                os.kill(int(pid), signal.SIGKILL)

        # STMT_DEL
        g("commit", "-q", "--allow-empty", "-m", "marker")
        before = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True, env=env).stdout.strip()
        (repo / "stm.py").write_text(STM)
        (repo / "check_stm.py").write_text(STM_PINNED)
        g("add", "-A")
        g("commit", "-q", "-m", "add stm")
        rc, out, _ = drive("--diff", f"{before}...HEAD", "--list", "--path", "stm.py")
        sd = [l for l in out.splitlines() if " STMT_DEL " in l]
        sites = sorted(int(l.split()[1].split(":")[1]) for l in sd)
        check("STMT_DEL: one mutant per simple statement, a three-line continuation exactly once at its first line, "
              "none for an import, a docstring, a print or a compound header", sites == [6, 7, 8])
        rc, out, _ = drive("--diff", f"{before}...HEAD", "--cmd", "python3 check_stm.py", "--report-only", "--path", "stm.py")
        got = sorted(l.split()[:3] for l in out.splitlines() if " STMT_DEL " in l)
        check("STMT_DEL: the unpinned assignments SURVIVE and the pinned one is KILLED",
              got == [["SURVIVED", "stm.py:6", "STMT_DEL"], ["SURVIVED", "stm.py:8", "STMT_DEL"]])
        (repo / "stm.py").write_text(STM.replace('"""Doc."""', '"""Doc, reworded."""') + "# a comment\n")
        g("commit", "-q", "-am", "doc only")
        rc, out, _ = drive("--diff", "HEAD~1...HEAD", "--list")
        check("STMT_DEL: a comment- and docstring-only diff lists none (null control)", " STMT_DEL " not in out)
        # STMT_DEL on a shared line: `a = 1; b = 2` and `if x: y = 1` are skipped, a trailing comment is not
        (repo / "shr.py").write_text(SHR)
        g("add", "-A")
        g("commit", "-q", "-m", "add shr")
        rc, out, _ = drive("--diff", "HEAD~1...HEAD", "--list", "--path", "shr.py")
        sites = sorted(int(l.split()[1].split(":")[1]) for l in out.splitlines() if " STMT_DEL " in l)
        check("STMT_DEL: a statement sharing its line (`a = 1; b = 2`, `if x: y = 1`) is skipped; a statement with a "
              "trailing comment is not (the return is RETURN_DEL's)", sites == [4])
        check("operators: no mutant for a comment, an import or a def, and no CALL_DEL for a log call",
              not any(list(mutate_line(s)) for s in ("# if x < 1:", "import a1", "def f(x=1):"))
              and "CALL_DEL" not in {o for o, _ in mutate_line("    _LOGGER.info(x)")})
        _revert_probe_checks(check, repo, g, drive, env, listing)
        check("skip: each case this host cannot run is counted, once: four without a child subreaper, one without /proc",
              skips == (0 if _can_subreap() else 4) + (0 if Path("/proc", "self", "stat").is_file() else 1))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"mutant_run self-test: {skips} skipped (each printed above as a `skip` line with its reason)")
    print(f"mutant_run self-test: {checks} checks, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        sys.exit(_self_test())
    sys.exit(main(sys.argv[1:]))
