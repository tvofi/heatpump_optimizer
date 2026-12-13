#!/usr/bin/env python3
"""The roster seat's queue runner: one roster_edit.py op per queue line.

    python3 -I tools/audit/seat/roster_queue.py run FIRST LAST --queue Q --report R \
        --edit-checkout DIR --worktree WT --lint-clone LC [--alive FILE] [--branch B]
    python3 -I tools/audit/seat/roster_queue.py readback SHA GROUP TEXTFILE
    python3 -I tools/audit/seat/roster_queue.py run all --mark ... [--batch]
    python3 -I tools/audit/seat/roster_queue.py loop [--every 300] ...
    python3 -I tools/audit/seat/roster_queue.py release-held --queue Q --edit-checkout DIR
    python3 -I tools/audit/seat/roster_queue.py unwired --edit-checkout DIR --open-issues FILE [--ref REF]
    python3 -I tools/audit/seat/roster_queue.py show --edit-checkout DIR [--ref REF] [--stage S] [GROUP]
    python3 -I tools/audit/seat/roster_queue.py diff --edit-checkout DIR REF_A REF_B
    python3 -I tools/audit/seat/roster_queue.py enqueue LINE --by SEAT --edit-checkout DIR [--key K] [--state S]
    python3 -I tools/audit/seat/roster_queue.py pass --edit-checkout DIR --worktree WT --lint-clone LC [--state S]
    python3 -I tools/audit/seat/roster_queue.py status KEY [--state S]
    python3 -I tools/audit/seat/roster_queue.py rebaseline [--state S]
    python3 -I tools/audit/seat/roster_queue.py pending-stage GROUP [--state S]
    python3 -I tools/audit/seat/roster_queue.py stats [--state S]
    python3 -I tools/audit/seat/roster_queue.py --self-test

THE DRAIN (one writer of the round roster; S is $HPO_STATE_DIR). `enqueue`
appends one line `<op>  # key=K class=gating|bookkeeping by=SEAT at=UTC` to
S/roster-drain.queue only after `parse_line`, `replay_unsafe` and the editor's
own refusal at the roster tip (roster_edit.check_op: no lint, no push) pass;
a refusal is rc 2 with the editor's reason and nothing appended, a key already
queued appends nothing. `pass` (beat_jobs.py's roster-drain row) runs every
pending key through ONE `run --batch`, gating ops first (roster_edit.op_class),
under roster_lib's writer lease, and writes one JSONL record per resolved key
(S/roster-applied.jsonl, S/roster-refused.jsonl with the reason, which `status`
prints). A pruned queue loses only resolved keys; while an occurrence-keyed
legacy line is pending a shrink waits for `rebaseline`. `pending-stage` lists
a group's queued stage ops (cloud_dispatch.py's PENDING-STAGE refusal).

`show` and `diff` are read-only (`git show` of the roster at a ref, nothing
written, nothing fetched): one line per group or every field of one group, and
what changed between two refs (added, removed and changed groups and fields,
carry entries by text; rc 1 when the refs differ, as diff's). They replace the
scratch copies a seat rebuilds to read the roster.

`run` applies queue lines FIRST..LAST (1-based; blank and `#` lines skipped, a
leading line number dropped). Each line is `<op> <group> [arg] [--flag value ...]`, passed to
`roster_edit.py` with `--push`. WHY IT EXISTS: the lint gate refuses a push
whose `--lint-cwd` is not exactly `origin/main`, and main moves faster than a
checkout another seat owns can be kept level (2026-10-24: four refusals). So
the runner lints from `--lint-clone`, a checkout it owns, fetched and detached
at `origin/main` before every attempt, and retries up to four times when the
refusal is that main moved or the push lost a race with a clean lint
(the roster worktree is removed between attempts). It never moves
`--edit-checkout` (the orchestrator's), which only supplies the roster and the
shims; the editor is `--editor` or the roster_edit.py beside this script, the
same file for `run` and `run --batch` (`resolve_editor`). A refusal is reported, never forced.

LINE GRAMMAR (one parser for `run`, `--batch` and `loop`): an unquoted word that
begins with `#` ends the line (a `#` inside a word, or a quoted `'a # b'`,
stays); the first token after the group is the value unless it is a flag, and
`--flag value` pairs reach roster_edit as flags. `--mark` rewrites each applied
line in place as `#done <line>` (pushed, read-back not FAILED) or `#refused
<line>`, re-reading the queue at write time and replacing it atomically, so a
line appended meanwhile survives; `all` (with --mark) is every unmarked op line;
`#` lines (`#done`, `#refused`, `#held`, `#note`) are never applied. `--batch`
parses every line with roster_edit.parse_op, applies them in ONE worktree and
pushes once (a refused op is rolled back and skipped; any batch-level failure
falls back to the single-op path). `loop` re-provisions a missing --lint-clone,
then runs `all --mark` every --every seconds. `release-held` frees `#held
append-carry` lines whose batch file is on origin/main; `unwired` lists open
issues no roster group lists (carry_audit's ISSUE-UNLISTED).

Every `append-carry <group> @file` is read back from the pushed commit: the
roster JSON at that SHA must hold the file's text exactly as one carry entry.
`readback` prints the figures; the report line says FAILED when none match.
One report line per op: `roster: <op> <group> pushed <sha9> [| readback: ...]`
or `roster: <op> <group> refused rc=N <last three lines>`. `--alive` is
touched after each report line. Blind spot, stated: only append-carry with an
@file is read back here; other ops are read from the roster JSON by the caller.
"""
from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

MOVED = "not origin/main"
SEAT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SEAT_DIR))
import roster_lib  # noqa: E402 -- the one owner of which roster a ref carries


def roster_rel(ref, cwd=None):
    """The roster path in `ref`'s tree: `roster_lib.roster_path`'s newest
    `wave-r<N>-groups.json`, never a named round (owner ruling 2026-11-22).
    Raises RuntimeError when `ref` carries none."""
    try:
        return roster_lib.roster_path(str(cwd or "."), ref)
    except roster_lib.RosterNotFound as e:
        raise RuntimeError(str(e)) from e


def resolve_editor(a):
    """THE editor, resolved once for `run` and `run --batch` alike: the
    `--editor` the caller passed, else the roster_edit.py beside this script.
    Never a file under --edit-checkout, which supplies the roster and the shims
    only, so a single-op run and a batch can never execute two versions, and
    the self-test's throwaway clone (no roster_edit.py) needs none."""
    return str(a.editor or SEAT_DIR / "roster_edit.py")


def load_editor(path):
    """The editor at `path` as a module, for the batch path (the single-op path
    runs the same file as a subprocess). Raises when it is not a roster_edit."""
    if "def batch_edit" not in Path(path).read_text():
        raise RuntimeError(f"{path} is not a roster_edit.py (no batch_edit)")  # run nothing
    spec = importlib.util.spec_from_file_location("roster_edit_batch", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for need in ("parse_op", "make_edit", "batch_edit", "write_roster"):
        if not hasattr(mod, need):
            raise RuntimeError(f"{path} has no {need}: not a roster_edit.py")
    return mod


def _git(*a, cwd=None, env=None):
    return subprocess.run(["git", *a], cwd=cwd, env=env, capture_output=True, text=True)


def _walk(o, grp):
    if isinstance(o, dict):
        if grp in (o.get("group"), o.get("id"), o.get("name")) and "carry" in o:
            yield o
        for v in o.values():
            yield from _walk(v, grp)
    elif isinstance(o, list):
        for v in o:
            yield from _walk(v, grp)


def readback(sha, grp, fn, cwd=None, rel=None):
    """One line: the carry count, the indices equal to the file's text, the
    last entry's lengths. Raises when the SHA, roster or group is absent."""
    rel = rel or roster_rel(sha, cwd)
    s = _git("show", f"{sha}:{rel}", cwd=cwd)
    if s.returncode:
        raise RuntimeError(f"no {rel} at {sha}: {s.stderr.strip()[-120:]}")
    g = next(_walk(json.loads(s.stdout), grp), None)
    if g is None:
        raise RuntimeError(f"group {grp} not in the roster at {sha}")
    want = Path(fn).read_text().strip()
    c = g["carry"]
    hit = [i for i, x in enumerate(c) if x.strip() == want]
    last = c[-1] if c else ""
    return (f"{grp} {sha[:9]} n_carry={len(c)} exact-match-index={hit} "
            f"last120={last[:120]!r} len={len(last)}/{len(want)}"), bool(hit)


def readback_text(sha, grp, text, cwd=None, rel=None):
    """True when the first 60 characters of an inline carry are inside a carry
    entry of `grp` in the roster at `sha` (the LANDED test of the old loops)."""
    rel = rel or roster_rel(sha, cwd)
    s = _git("show", f"{sha}:{rel}", cwd=cwd)
    if s.returncode:
        raise RuntimeError(f"no {rel} at {sha}: {s.stderr.strip()[-120:]}")
    g = next(_walk(json.loads(s.stdout), grp), None)
    if g is None:
        raise RuntimeError(f"group {grp} not in the roster at {sha}")
    want = text.strip()[:60]
    return any(want in x for x in g["carry"])


def _split(ln):
    """Shell words of `ln`, ending at an unquoted word that begins with `#`
    (shell semantics: `@/p/b#1.txt` and `s6-batch8.md#P70` keep their `#`, a
    quoted `'a # b'` is one word). Not shlex's comments=True, which cuts a `#`
    in the middle of a word (P300). Words are split by the one lexer, then
    each dequoted; a line it cannot dequote falls back to plain shlex.split."""
    try:
        lex = shlex.shlex(ln, posix=False)
        lex.whitespace_split, lex.commenters = True, ""
        out = []
        for tok in lex:
            if tok.startswith("#"):
                break
            out.append("".join(shlex.split(tok)))
        return out
    except ValueError:
        return shlex.split(ln)


def parse_line(ln):
    """`(op, group, value, flags)` of one queue line, or None for a blank or
    `#` line. THE ONE FLAG GRAMMAR, shared by `run`, `--batch` and `loop`: the
    first token after the group is the value unless it is a flag, and every
    `--flag value` after it reaches roster_edit as a flag, never folded into
    the value (`set-stage G done --at-sha S` once wrote stage "done --at-sha
    S", 2026-10-27)."""
    if not ln.strip() or ln.lstrip().startswith("#"):
        return None
    t = _split(ln)
    if t and t[0][0].isdigit():
        t = t[1:]
    if len(t) < 2:
        return None
    # A flag (`--match TEXT` on drop-carry) is never the op's positional value:
    # everything from the first `--` token on is passed through to roster_edit.
    rest = t[2:]
    if rest and rest[0].startswith("--"):
        return t[0], t[1], "", rest
    return t[0], t[1], (rest[0] if rest else ""), rest[1:]


def replay_unsafe(op, extra):
    """Why a queue may not run `op`, or None. A queue line can run twice: a
    pass killed after its push and before its record replays it
    (R10-RCA-ROSTER-DRAIN-REPLAY: 18 carries dropped, 2026-11-10). A carry op
    keyed by INDEX resolves again on the list its first run shifted, so a
    replayed `drop-carry G 6` deletes a second entry; `--match TEXT` refuses
    on replay instead. An index stays legitimate by hand, run once."""
    if op in ("drop-carry", "mark-carry") and "--match" not in extra:
        return (f"{op} by index is refused in a queue: a replay re-resolves the "
                "index on the shifted carry list; key it --match TEXT")
    return None


def resolve(a, ln, tag, why=""):
    """One applied (`done`) or refused line: marked under --mark, and handed to
    the caller's `on_resolve(line, tag, why)` (the pass's durable record) at
    once, so a pass killed later keeps what it resolved."""
    if getattr(a, "mark", False):
        mark_line(a.queue, ln, tag)
    cb = getattr(a, "on_resolve", None)
    if cb:
        cb(ln, tag, why)


def op_class(p):
    """The class of one parsed line by roster_edit's table (`op_class`)."""
    import roster_edit
    return roster_edit.op_class(p[0], p[2])


def gating_first(lines):
    """`lines` reordered gating ops first, queue order kept within each class
    (a stable sort); blank and `#` lines keep no position. The batch and its
    single-op fallback both run in this order."""
    def rank(ln):
        p = parse_line(ln)
        return 0 if p and op_class(p) == "gating" else 1
    return sorted((ln for ln in lines if parse_line(ln)), key=rank)


def mark_line(queue, ln, tag):
    """Rewrite the first unmarked line equal to `ln` as `#<tag> <ln>`. The
    queue is re-read at write time, so a line another writer appended since
    the run began is kept, and replaced through a temp file in the same
    directory by os.replace, so a reader never sees a half-written queue."""
    return replace_line(queue, ln, f"#{tag} {ln}")


def replace_line(queue, old, new):
    """Replace the first line equal to `old` by `new` (the queue re-read now)."""
    q = Path(queue)
    lines = q.read_text().split("\n")
    for i, x in enumerate(lines):
        if x == old:
            lines[i] = new
            break
    else:
        return False
    fd, tmp = tempfile.mkstemp(dir=q.parent, prefix=q.name + ".")
    with os.fdopen(fd, "w") as f:
        f.write("\n".join(lines))
    os.replace(tmp, q)
    return True


def run_queue(a, python=None):
    if os.environ.get("HPO_SEAT_GEN"):  # a superseded seat's lingering job writes nothing
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import seat_gen
        rc, msg = seat_gen.check_env()
        if rc:
            print(msg, file=sys.stderr)
            return 2
    env = dict(os.environ)
    env["HPO_ROSTER_LANE"] = "queue-runner"  # roster_edit.LANE_ENV: structural ops need it
    shims = Path(a.edit_checkout, "tools/audit/seat/shims")
    if shims.is_dir():
        env["PATH"] = f"{shims}:{env['PATH']}"
    editor = resolve_editor(a)
    py = python or "seat-python3"

    def sh(*c):
        return subprocess.run(c, capture_output=True, text=True, env=env, cwd=a.edit_checkout)

    def rep(s):
        with open(a.report, "a") as f:
            f.write(s + "\n")
        if a.alive:
            Path(a.alive).touch()

    for flag, d in (("--lint-clone", a.lint_clone), ("--edit-checkout", a.edit_checkout)):
        if not Path(d).is_dir():
            # The clone is the caller's to provision; nothing is re-cloned. Refused
            # by name before any op, with a report line so a reader of the report's
            # last line cannot take the previous run's line as this run's result.
            msg = f"roster: {flag} {d} is not a directory; no op attempted, provision it"
            print(msg, file=sys.stderr)
            rep(msg)
            return 2
    try:  # fetch only, main and the roster branch: the edit checkout is never moved
        import roster_edit
        roster_edit.fetch_target(a.edit_checkout, None, a.branch, None)
    except Exception:  # noqa: BLE001 - unchecked, as the fetch always was: each op refetches
        pass
    mark = getattr(a, "mark", False)
    allq = str(a.first) == "all"
    if allq and not mark:
        print("roster: `all` needs --mark (a cursor-less run must mark what it applied)",
              file=sys.stderr)
        return 2
    qlines = Path(a.queue).read_text().split("\n")
    lines = gating_first(qlines if allq else qlines[int(a.first) - 1:int(a.last)])
    if getattr(a, "batch", False):
        return _run_batch(a, sh, rep, py, editor, lines, mark)
    import time
    deadline = getattr(a, "deadline", None)
    for ln in lines:
        p = parse_line(ln)
        if not p:
            continue
        if deadline is not None and time.monotonic() >= deadline:
            break  # the pass's budget: this op and the rest run next pass
        op, g, arg, extra = p
        why = replay_unsafe(op, extra)
        if why:
            rep(f"roster: {op} {g} refused rc=2 {why}")
            resolve(a, ln, "refused", why)
            continue
        seen = []
        try:
            ok = _run_op(a, sh, lambda x: (seen.append(x), rep(x)), py, editor, op, g, arg, extra)
        except Exception as e:  # noqa: BLE001 - every op attempted writes one line
            rep(f"roster: {op} {g} FAILED {type(e).__name__}: {e}"[:400].replace("\n", " "))
            return 1
        resolve(a, ln, "done" if ok else "refused", (seen or [""])[-1])
    return 0


def _run_batch(a, sh, rep, py, editor, lines, mark):
    """`run --batch`: every applicable line through roster_edit's own parser and
    checks, ONE lint and ONE push (0.36 s a line against 1-3 min). A refused
    op is rolled back and skipped. Any batch-level failure (a lint refusal, a
    gate refusal of the joint text, a lost race) falls back to the single-op
    path for every line, so a bad line never strands the others."""
    items = []
    for ln in lines:
        p = parse_line(ln)
        why = p and replay_unsafe(p[0], p[3])
        if why:
            rep(f"roster: {p[0]} {p[1]} refused rc=2 {why}")
            resolve(a, ln, "refused", why)
        elif p:
            items.append((ln, p))
    if not items:
        return 0
    common = ["--checkout", a.edit_checkout, "--worktree", a.worktree,
              "--lint-cwd", a.lint_clone]
    if a.branch:
        common += ["--branch", a.branch]
    try:
        re_ = load_editor(editor)
        edits, good = [], []
        for ln, (op, g, arg, extra) in items:
            err = io.StringIO()
            try:
                with contextlib.redirect_stderr(err):  # argparse's usage noise
                    args, value, rest = re_.parse_op(
                        [op, g] + ([arg] if arg else []) + extra + common)
                edits.append(re_.make_edit(args, value, rest))
                good.append((ln, (op, g, arg, extra)))
            except (SystemExit, re_.Refuse) as e:
                # one line the parser refuses: name it, batch the rest (P417)
                why = (err.getvalue().strip().splitlines() or [str(e)])[-1]
                rep(f"roster: {op} {g} refused rc=2 {why[:300]}")
                resolve(a, ln, "refused", why[:300])
        items = good
        if not items:
            return 0
        edit, results = re_.batch_edit(edits)
        _git("fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main", cwd=a.lint_clone)
        _git("checkout", "-q", "--detach", "origin/main", cwd=a.lint_clone)
        ref, branch = re_.fetch_target(a.edit_checkout, None, a.branch, None)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = re_.write_roster(a.edit_checkout, ref, branch, a.worktree, None,
                                  f"roster_edit batch of {len(items)} ({re_.SELF})",
                                  True, a.lint_clone, "batch", edit)
        m = re.search(r"pushed \S+ at ([0-9a-f]+)", buf.getvalue())
        # overlay (board-follow-20261209): a batch whose every op is a byte-identical no-op pushes nothing, rc 0: success
        if rc != 0 or not (m or "no change" in buf.getvalue() or not any(r is None for r in results)):
            raise RuntimeError(f"batch rc={rc}")
    except (SystemExit, Exception) as e:  # noqa: BLE001 - say what, then fall back
        rep(f"roster: batch failed {type(e).__name__}: {str(e)[:300]}".replace("\n", " "))
        rc, m, results = 1, None, None
    if results is None:
        rep("roster: batch fell back to the single-op path")
        b = argparse.Namespace(**{**vars(a), "batch": False})
        return run_queue(b, python=py)
    for (ln, (op, g, arg, extra)), why in zip(items, results):
        if why is None:
            rep(f"roster: {op} {g} pushed {(m.group(1)[:9] if m else 'no-change')}")
        else:
            rep(f"roster: {op} {g} refused rc=2 {why[:300]}")
        resolve(a, ln, "done" if why is None else "refused", why[:300] if why else "")
    return 0


def refresh_lint(a):
    """Detach --lint-clone at the SHA roster_edit's lint gate will compare it with: the edit checkout's
    origin/main after a fetch. Returns "" or why not. The checks of the old pair (fetch, detach, both
    unchecked) failed silently for four attempts in a row and the gate then refused as the stale-worktree trap."""
    f = _git("fetch", "-q", "origin", "main", cwd=a.edit_checkout)
    sha = _git("rev-parse", "origin/main", cwd=a.edit_checkout).stdout.strip()
    if not sha:
        return f"edit checkout has no origin/main ({f.stderr.strip()[-120:]})"
    if not Path(a.lint_clone).is_dir():
        return f"{a.lint_clone} is not a directory, wanted {sha[:12]}"
    c = _git("checkout", "-q", "--detach", sha, cwd=a.lint_clone)
    if c.returncode != 0:  # the object is not in the clone's store yet: fetch it, then retry once
        _git("fetch", "-q", "origin", "main", cwd=a.lint_clone)
        c = _git("checkout", "-q", "--detach", sha, cwd=a.lint_clone)
    head = _git("rev-parse", "HEAD", cwd=a.lint_clone).stdout.strip()
    if c.returncode != 0 or head != sha:
        return f"{a.lint_clone} at {head[:12]}, wanted {sha[:12]}: {c.stderr.strip()[-120:]}"
    return ""


def refusal_tail(out):
    """What a refused op reports: the last three lines, or, for a lint-gate
    refusal, the ERROR lines under its banner -- the TOTAL line alone never
    named the citation (P435)."""
    lines = out.strip().split("\n")
    for i, ln in enumerate(lines):
        if "LINT GATE REFUSED" in ln:
            return " | ".join(lines[i + 1:i + 6])[:700]
    return " | ".join(lines[-3:])[:400]


def _run_op(a, sh, rep, py, editor, op, g, arg, extra):
    """One op: exactly one report line, or an exception for the caller to report."""
    cmd = [py, editor, op, g] + ([arg] if arg else []) + extra + [
        "--checkout", a.edit_checkout, "--worktree", a.worktree,
        "--lint-cwd", a.lint_clone, "--push"]
    if a.branch:
        cmd += ["--branch", a.branch]
    for attempt in (1, 2, 3, 4):
        err = refresh_lint(a)
        if err:
            rep(f"roster: {op} {g} refused rc=2 lint clone not refreshed: {err}"[:400])
            return False
        r = sh(*cmd)
        out = r.stdout + r.stderr
        m = re.search(r"pushed handoff\S* at ([0-9a-f]+)", out)
        if r.returncode == 0 and m:
            rb = ""
            if op == "append-carry" and arg.startswith("@"):
                try:
                    rb = " | readback: " + readback(m.group(1), g, arg[1:], cwd=a.worktree)[0]
                except Exception as e:  # noqa: BLE001 - reported, not hidden
                    rb = f" | readback: FAILED {str(e)[-200:]}"
            if op == "append-carry" and arg and not arg.startswith("@"):
                try:
                    hit = readback_text(m.group(1), g, arg, cwd=a.worktree)
                    rb = " | readback: " + ("LANDED" if hit else "FAILED not-landed")
                except Exception as e:  # noqa: BLE001
                    rb = f" | readback: FAILED {str(e)[-200:]}"
            rep(f"roster: {op} {g} pushed {m.group(1)[:9]}{rb}")
            return "FAILED" not in rb
        if attempt < 4 and (MOVED in out or ("failed to push" in out and "lint gate: TOTAL: 0" in out)):
            sh("git", "worktree", "remove", "--force", a.worktree)
            continue
        rep(f"roster: {op} {g} refused rc={r.returncode} " + refusal_tail(out))
        # A refusal leaves the edit as a local commit in the worktree; the next op would meet it as
        # "HEAD is on no origin ref" and be refused for this op's fault (172 such lines in one drain log).
        sh("git", "-C", a.edit_checkout, "worktree", "remove", "--force", a.worktree)
        return False


HELD = "#held "
BATCH_FILE_RE = re.compile(r"dev/programme/[A-Za-z0-9_./-]+\.md")


def heal_clone(a):
    """Provision a missing --lint-clone as a detached worktree of the edit
    checkout at origin/main: the `loop` self-heal. `run` still refuses a missing
    clone by name (#3020). The edit checkout's branches and files are untouched."""
    if Path(a.lint_clone).is_dir():
        return False
    r = _git("worktree", "add", "-q", "--detach", a.lint_clone, "origin/main",
             cwd=a.edit_checkout)
    if r.returncode:
        raise RuntimeError(f"lint clone self-heal failed: {r.stderr.strip()[-200:]}")
    return True


def loop_queue(a, once=False, sleep=None, python=None):
    """`loop --every N`: heal the lint clone, apply every unmarked line with
    marking, wait N seconds, repeat. The same runner and line grammar as `run`."""
    import time
    sleep = sleep or time.sleep
    while True:
        heal_clone(a)
        run_queue(argparse.Namespace(**{**vars(a), "first": "all", "last": None,
                                        "mark": True}), python=python)
        if once:
            return 0
        sleep(a.every)


def release_held(queue, checkout):
    """`#held append-carry` lines whose batch file (a dev/programme/... .md path
    in the line) exists on origin/main lose the `#held ` prefix and run next
    pass. Returns (released, still_held) line lists."""
    _git("fetch", "-q", "origin", "main", cwd=checkout)
    released, held = [], []
    for ln in Path(queue).read_text().split("\n"):
        if not ln.startswith(HELD + "append-carry"):
            continue
        files = BATCH_FILE_RE.findall(ln)
        if files and all(_git("cat-file", "-e", f"origin/main:{f}", cwd=checkout).returncode == 0
                         for f in files):
            if replace_line(queue, ln, ln[len(HELD):]):
                released.append(ln)
        else:
            held.append(ln)
    return released, held


def unwired(roster, open_issues):
    """Open issue numbers no roster group lists (carry_audit's ISSUE-UNLISTED)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    import carry_audit
    return [x for x in carry_audit.roster_report(roster, {}, set(open_issues))
            if x.startswith("ISSUE-UNLISTED")]


def roster_at(ref, cwd, rel=None):
    """The roster JSON at `ref`, read with `git show` only (read-only; carry 8)."""
    rel = rel or roster_rel(ref, cwd)
    s = _git("show", f"{ref}:{rel}", cwd=cwd)
    if s.returncode:
        raise RuntimeError(f"no {rel} at {ref}: {s.stderr.strip()[-120:]}")
    return json.loads(s.stdout)


def _groups(roster):
    return {g["group"]: g for g in roster.get("groups", [])
            if isinstance(g, dict) and "group" in g}


def _short(v, n=70):
    t = json.dumps(v, sort_keys=True) if not isinstance(v, str) else v
    return t if len(t) <= n else t[:n - 1] + "~"


def show_roster(roster, group=None, stage=None):
    """Lines for `show`: one line per group (`GROUP stage pr=N after=K carries=N`,
    optionally only one `resume.stage`), or every field of one group, its carry
    entries numbered and the brief cut to 100 characters. None when `group`
    names no group."""
    gs = _groups(roster)
    if group is not None:
        g = gs.get(group)
        if g is None:
            return None
        out = [f"{group}"]
        for k, v in g.items():
            if k == "resume" and isinstance(v, dict):
                out += [f"  resume.{rk}: {_short(rv, 100)}" for rk, rv in v.items()]
            elif k == "carry":
                out.append(f"  carry: {len(v)} entries")
                out += [f"    [{i}] {_short(c, 100)}" for i, c in enumerate(v)]
            elif k == "brief":
                out.append(f"  brief: {len(v)} chars: {_short(v, 100)}")
            else:
                out.append(f"  {k}: {_short(v, 100)}")
        return out
    out = []
    for name, g in gs.items():
        r = g.get("resume") or {}
        if stage and r.get("stage") != stage:
            continue
        out.append(f"{name} {r.get('stage')} pr={r.get('pr')} after={len(g.get('after') or [])} "
                   f"carries={len(g.get('carry') or [])}")
    return out


def diff_rosters(a, b):
    """Lines describing what changed from roster `a` to `b`: `+ G` an added
    group, `- G` a removed one, `~ G field: old -> new` a changed field
    (`resume.<key>` for the resume dict), `~ G carry +<text>` / `-<text>` per
    carry entry added or removed, `~ G brief` with the two lengths. Empty when
    the rosters hold the same groups, field for field."""
    ga, gb = _groups(a), _groups(b)
    out = [f"- {g}" for g in ga if g not in gb] + [f"+ {g}" for g in gb if g not in ga]
    for g in ga:
        if g not in gb:
            continue
        x, y = ga[g], gb[g]
        flat = lambda d: {**{k: v for k, v in d.items() if k != "resume"},  # noqa: E731
                          **{f"resume.{k}": v for k, v in (d.get("resume") or {}).items()}}
        fx, fy = flat(x), flat(y)
        for k in dict.fromkeys([*fx, *fy]):
            if fx.get(k) == fy.get(k):
                continue
            if k == "carry":
                ca, cb = fx.get(k) or [], fy.get(k) or []
                out += [f"~ {g} carry -{_short(c, 90)}" for c in ca if c not in cb]
                out += [f"~ {g} carry +{_short(c, 90)}" for c in cb if c not in ca]
            elif k == "brief":
                out.append(f"~ {g} brief {len(fx.get(k) or '')} -> {len(fy.get(k) or '')} chars")
            else:
                out.append(f"~ {g} {k}: {_short(fx.get(k))} -> {_short(fy.get(k))}")
    return out


# ------------------------------------------------- the keyed drain (one writer)
# The drain's state lives in its state directory (the beat's HPO_STATE_DIR):
# the append-only queue, one JSONL record per resolved key, the holds, and the
# baseline a deliberate prune records. beat_jobs.py's row calls `pass` once.
QUEUE = "roster-drain.queue"
APPLIED, REFUSED = "roster-applied.jsonl", "roster-refused.jsonl"
HOLDS, BASELINE, FIRST_SEEN = "roster-hold.json", "roster-baseline.json", "roster-first-seen.json"
#: The drain's pre-key memories (beat_jobs.py before this module owned the
#: drain): their occurrence keys still count as resolved, so a queue drained
#: under them is not re-run. Read only, never written.
LEGACY_DONE, LEGACY_REFUSED = "digest/state/roster-done.json", "digest/state/roster-refused.json"
KEY_RE = re.compile(r"(?:^|\s)#\s*key=(\S+)")
AT_RE = re.compile(r"\sat=(\S+)")
BY_RE = re.compile(r"\sby=(\S+)")
PM_RE = re.compile(r"(?:^|\s)#\s*postmerge\s+([0-9a-f]{7,40})\b")
HOLD_STALE_S = 24 * 3600
NO_ORIGIN = "is on no origin ref"


def op_text(text):
    """A queue line less its `# key=` or `# postmerge <sha>` comment."""
    cut = [m.start() for m in (KEY_RE.search(text), PM_RE.search(text)) if m]
    return text[:min(cut)].rstrip() if cut else text


def postmerge_key(sha, op):
    """The key of a postmerge op: its merge sha and its op text, so the legacy
    `  # postmerge <sha>` comment and a `# key=` line for that op are one key."""
    import hashlib
    return f"pm-{sha[:12]}-{hashlib.sha1(' '.join(_split(op)).encode()).hexdigest()[:10]}"


def line_key(text, occurrence):
    """A line's key: its `# key=` comment, else its `# postmerge <sha>`, else
    the legacy occurrence key `<n>\t<text>` (the n-th equal line)."""
    m = KEY_RE.search(text)
    if m:
        return m.group(1)
    m = PM_RE.search(text)
    if m:
        return postmerge_key(m.group(1), text[:m.start()])
    return f"{occurrence}\t{text}"


def utc(t=None):
    import time
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if t is None else t))


def _load(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def _save(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(f"{path}.{os.getpid()}")
    tmp.write_text(json.dumps(value, sort_keys=True))
    os.replace(tmp, path)


def records(state):
    """{key: record} of every resolved key; a refused record has `reason`.
    Legacy occurrence keys from the pre-key memories are resolved too."""
    out = {}
    for name, tag in ((LEGACY_DONE, "applied"), (LEGACY_REFUSED, "refused")):
        for k in _load(Path(state) / name, []):
            out[k] = {"key": k, "tag": tag, "legacy": True}
    for name in (APPLIED, REFUSED):
        try:
            text = (Path(state) / name).read_text()
        except OSError:
            continue
        for ln in text.splitlines():
            try:
                r = json.loads(ln)
            except ValueError:
                continue  # a record cut by a kill: its key stays pending
            out[r["key"]] = r
    return out


def entries(state):
    """[(key, text, op, parsed, is_legacy)] for every terminated op line of
    the queue, in queue order. A last segment with no newline is mid-append
    and waits for it."""
    whole = (Path(state) / QUEUE).read_text().split("\n")[:-1]
    count, out = {}, []
    for raw in whole:
        text = raw.strip()
        if not text or text.startswith("#"):
            continue
        count[text] = count.get(text, 0) + 1
        key = line_key(text, count[text])
        op = text.split(None, 2)[2] if text.startswith("hold ") and len(text.split(None, 2)) == 3 else text
        out.append((key, text, op, parse_line(op), "\t" in key))
    return out, len(whole)


def pending_stage_ops(state, group):
    """The queued, unresolved gating stage ops of `group` (set-stage, and
    set-resume --field stage): the lines a dispatch must not run ahead of.
    Raises OSError when the queue cannot be read."""
    done = records(state)
    out = []
    for key, text, op, p, _ in entries(state)[0]:
        if key in done or not p or p[1] != group:
            continue
        if p[0] == "set-stage" or (p[0] == "set-resume" and "--field" in p[3]
                                   and p[3][p[3].index("--field") + 1:][:1] == ["stage"]):
            out.append(op_text(op))
    return out


def enqueue(state, line, by, check, key=None, now=None):
    """Append one validated op line; (rc, message). rc 2 and nothing appended
    when the line is malformed, replay-unsafe, or `check(argv)` (the editor's
    refusal at the roster tip, roster_edit.check_op) names a reason; rc 0 and
    nothing appended when its key is already queued (idempotent)."""
    text = line.strip()
    held = text.startswith("hold ")
    op = text.split(None, 2)[2] if held and len(text.split(None, 2)) == 3 else ("" if held else text)
    p = parse_line(op)
    if not p or "\n" in line.rstrip("\n"):
        return 2, f"REFUSED malformed line: {text[:200]!r}"
    if KEY_RE.search(text):
        return 2, "REFUSED the line carries its own key= comment; pass --key"
    why = replay_unsafe(p[0], p[3]) or check([p[0], p[1]] + ([p[2]] if p[2] else []) + p[3])
    if why:
        return 2, f"REFUSED {why}"
    if not key and PM_RE.search(text):
        key = line_key(text, 0)
    if not key:
        import hashlib
        key = "q-" + hashlib.sha1(f"{text}\0{by}\0{now or utc()}\0{os.getpid()}".encode()).hexdigest()[:12]
    if not re.fullmatch(r"[\w.:-]+", key):
        return 2, f"REFUSED key {key!r} is not [A-Za-z0-9_.:-]+"
    try:  # a marked line (`#done`, `#refused`, `#held`, the pre-key drain's) keeps its key too
        known = {k for k, *_ in entries(state)[0]} | set(records(state))
        for raw in (Path(state) / QUEUE).read_text().splitlines():
            for pre in ("#done ", "#refused ", "#held "):
                if raw.startswith(pre) and (KEY_RE.search(raw) or PM_RE.search(raw)):
                    known.add(line_key(raw[len(pre):], 0))
    except OSError:
        known = set()
    if key in known:
        return 0, f"already queued: key={key}"
    out = f"{op_text(text)}  # key={key} class={op_class(p)} by={by} at={now or utc()}\n"
    fd = os.open(Path(state) / QUEUE, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(fd, out.encode())  # one write of one terminated line: atomic for O_APPEND
    finally:
        os.close(fd)
    return 0, f"QUEUED key={key} {out.strip()}"


def cancel(state, key, reason, now=None):
    """OVERLAY DRAIN-LINT-CLONE (P-R11-DRAIN-LINT-CLONE): resolve a pending
    key as `refused` with `reason` through the drain's own record shape, so
    no later `pass` applies it (a superseded line). Returns (rc, message):
    rc 2 for an unknown or already-resolved key, an empty reason, or a key
    in the batch a pass holding the writer lease is running now."""
    state = Path(state)
    if not reason.strip():
        return 2, f"cancel {key}: refused, an empty reason"
    done = records(state)
    if key in done:
        return 2, f"cancel {key}: refused, already {done[key].get('tag')}"
    hit = [e for e in entries(state)[0] if e[0] == key]
    if not hit:
        return 2, f"cancel {key}: refused, unknown key"
    _, text, op, p, _ = hit[0]
    lease = roster_lib.writer_lease(state, 0)
    if lease is None:  # a pass runs: refuse only a key in its batch, which it would still apply
        try:
            batch = (state / "roster-pass.queue").read_text().splitlines()
        except OSError:
            batch = []
        if any(ln == op or ln.endswith(f"key={key}") or f"key={key} " in ln for ln in batch):
            return 2, f"cancel {key}: refused, it is in the running pass's batch"
    try:
        r = {"key": key, "line": op_text(text), "tag": "refused",
             "class": op_class(p) if p else "bookkeeping", "by": (BY_RE.findall(text) or ["-"])[0],
             "queued_at": (AT_RE.findall(text) or [utc(now)])[0], "resolved_at": utc(now),
             "reason": f"cancelled: {reason.strip()}"}
        with open(state / REFUSED, "a") as f:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    finally:
        if lease is not None:
            os.close(lease)
    return 0, f"CANCELLED key={key} reason: {r['reason']}"


def status(state, key):
    """The line for one key: its record (`applied` / `refused` with reason),
    `pending`, or `unknown`."""
    r = records(state).get(key)
    if r:
        tail = f" reason: {r['reason']}" if r.get("reason") else ""
        return f"{r.get('tag')} key={key} at {r.get('resolved_at', '?')}: {r.get('line', '')}{tail}"
    if any(k == key for k, *_ in entries(state)[0]):
        return f"pending key={key}"
    return f"unknown key={key}"


def stats(state):
    """The drain's two figures from its own state: the share of resolved keys
    refused (the pre-key memories count, under their occurrence keys), and
    the wait from queueing to application of each gating key that carries
    both stamps (median and max, seconds). One line."""
    import statistics
    import calendar
    import time as _t
    recs = list(records(state).values())
    ref = sum(r.get("tag") == "refused" for r in recs)

    def ts(x):
        return calendar.timegm(_t.strptime(x, "%Y-%m-%dT%H:%M:%SZ"))
    waits = [ts(r["resolved_at"]) - ts(r["queued_at"]) for r in recs
             if r.get("class") == "gating" and r.get("tag") == "applied"
             and r.get("queued_at") and r.get("resolved_at")]
    share = f"{ref}/{len(recs)} = {100 * ref / len(recs):.1f}%" if recs else "0/0"
    wait = (f"median {statistics.median(waits):.0f} s max {max(waits):.0f} s over {len(waits)}"
            if waits else "none stamped")
    return f"refused {share} of resolved keys; gating wait {wait}"


def rebaseline(state):
    """Record a deliberate prune: the queue's terminated line count now."""
    n = entries(state)[1]
    _save(Path(state) / BASELINE, {"lines": n, "at": utc()})
    return n


def on_main(checkout, path):
    return _git("cat-file", "-e", f"origin/main:{path}", cwd=checkout).returncode == 0


def drain_pass(a, now=None, runner=None):
    """One drain pass (`pass`): every pending key, gating ops first, through
    ONE `run --batch` (one lint, one push; its fallback keeps the order),
    under the writer lease taken once. Each resolution is one JSONL record at
    once, a refusal with its reason and an `EVENT ROSTER-REFUSED` line the
    beat appends to events.txt. Returns the report lines."""
    import time
    state = Path(a.state)
    now = time.time() if now is None else now
    if not (state / QUEUE).exists():
        return []
    done = records(state)
    ents, nlines = entries(state)
    holds, seen = _load(state / HOLDS, {}), _load(state / FIRST_SEEN, {})
    base = _load(state / BASELINE, {}).get("lines", 0)
    lines, run_lines, ref = [], [], {}
    pend = [e for e in ents if e[0] not in done]
    shrank = nlines < base and any(e[4] for e in pend)
    if shrank:
        lines.append(f"roster: QUEUE-SHRANK {nlines} terminated line(s) now, {base} before; the "
                     "occurrence-keyed lines wait (a prune would re-key them); keyed lines run. "
                     "`roster_queue.py rebaseline` records a deliberate prune")
    else:
        _save(state / BASELINE, {"lines": nlines, "at": utc(now)})

    def record(key, text, tag, why=""):
        p = parse_line(text) if not text.startswith("hold ") else None
        r = {"key": key, "line": op_text(text), "tag": "applied" if tag == "done" else "refused",
             "class": op_class(p) if p else "bookkeeping", "by": (BY_RE.findall(text) or ["-"])[0],
             "queued_at": (AT_RE.findall(text) or [seen.get(key, utc(now))])[0],
             "resolved_at": utc()}
        if tag != "done":
            r["reason"] = why or "refused (no reason reported)"
        with open(state / (APPLIED if tag == "done" else REFUSED), "a") as f:
            f.write(json.dumps(r, sort_keys=True) + "\n")
        done[key] = r
        holds.pop(key, None)
        seen.pop(key, None)
        if tag != "done":
            print(f"EVENT ROSTER-REFUSED {key.replace(chr(9), ' #', 1) if chr(9) in key else key} "
                  f"{r['line'][:160]} -- {r['reason'][:240]}")

    for key, text, op, p, legacy in pend:
        seen.setdefault(key, utc(now))
        if legacy and shrank:
            continue
        if text.startswith("hold "):
            parts = text.split(None, 2)
            if len(parts) < 3 or not p:
                lines.append(f"roster: refused malformed hold line: {text}")
                record(key, text, "refused", "malformed hold line")
                continue
            first = holds.setdefault(key, now)
            if not on_main(a.edit_checkout, parts[1]):
                if now - first > HOLD_STALE_S:
                    lines.append(f"roster: HOLD-STALE {parts[2]} waits on {parts[1]}")
                continue
        run_lines.append(op)
        ref.setdefault(op, []).append((key, text))
    _save(state / HOLDS, holds)
    _save(state / FIRST_SEEN, seen)
    if not run_lines:
        return lines
    lease = roster_lib.writer_lease(state, 0)
    if lease is None:
        return lines  # an out-of-queue writer (carry_fold) holds the roster: every op runs next pass
    cascade = []
    # OVERLAY DRAIN-LINT-CLONE (P-R11-DRAIN-LINT-CLONE): under the writer lease this pass is the one
    # writer, so an unpushed HEAD in its own worktree is a killed earlier attempt (beatd's timeout lands
    # mid-lint, after roster_edit's commit and before its push). Its keys never got a record and stay
    # pending, so discarding it loses nothing; leaving it refuses the whole batch on NO_ORIGIN.
    try:
        import roster_edit as _re
        wt = Path(a.worktree)
        if wt.exists():
            head = _git("rev-parse", "HEAD", cwd=str(wt)).stdout.strip()
            if head and not _re._on_origin(a.edit_checkout, str(wt), head, a.branch or _re.roster_target(
                    a.edit_checkout, None, None, None)[1]):
                _git("worktree", "remove", "--force", str(wt), cwd=a.edit_checkout)
                lines.append(f"roster: ORPHAN-DISCARDED {head[:12]} in {wt}: a killed pass's unpushed "
                             "attempt; its keys stay pending and run in this batch")
    except Exception as e:  # noqa: BLE001 - reported; the batch's own guard still refuses
        lines.append(f"roster: orphan check failed {type(e).__name__}: {str(e)[:200]}")

    def on_resolve(ln, tag, why):
        keys = ref.get(ln)
        if not keys:
            return
        key, text = keys.pop(0)
        if tag != "done" and NO_ORIGIN in why:
            cascade.append(key)  # the worktree an earlier refusal left detached refused it: stays pending
            return
        record(key, text, tag, why)
    work = state / "roster-pass.queue"
    work.write_text("".join(ln + "\n" for ln in gating_first(run_lines)))
    report = state / "roster-report.txt"
    report.unlink(missing_ok=True)
    b = argparse.Namespace(first="all", last=None, mark=True, batch=True, queue=str(work),
                           report=str(report), edit_checkout=a.edit_checkout, worktree=a.worktree,
                           lint_clone=a.lint_clone, alive=None, branch=a.branch, editor=a.editor,
                           on_resolve=on_resolve, deadline=time.monotonic() + a.budget)
    try:
        (runner or run_queue)(b)
    finally:
        os.close(lease)
    lines += [ln for ln in (report.read_text() if report.exists() else "").splitlines()
              if ln.startswith("roster: ")]
    if cascade:
        lines.append(f"roster: CASCADE {len(cascade)} op(s) stay pending: the worktree {a.worktree} "
                     "is on no origin ref after an earlier refusal; remove it to release them")
    return lines


def editor_check(a):
    """The editor's refusal at the roster's origin tip, for `enqueue`: one
    fetch of main and the roster branch, then roster_edit.check_op per line."""
    ed = load_editor(resolve_editor(a))
    ref, branch = ed.fetch_target(a.edit_checkout, None, a.branch, None)
    return lambda argv: ed.check_op(a.edit_checkout, argv, ref, branch)


def state_verb(a):
    """The CLI of the keyed drain's verbs; rc 2 is a refusal."""
    if a.cmd == "pass":
        for ln in drain_pass(a):
            print(ln)
        return 0
    if a.cmd == "status":
        line = status(a.state, a.key)
        print(line)
        return 0 if not line.startswith("unknown") else 1
    if a.cmd == "cancel":
        rc, msg = cancel(a.state, a.key, a.reason)
        print(msg, file=sys.stderr if rc else sys.stdout)
        return rc
    if a.cmd == "stats":
        print(stats(a.state))
        return 0
    if a.cmd == "rebaseline":
        print(f"rebaseline: {rebaseline(a.state)} terminated line(s) recorded")
        return 0
    if a.cmd == "pending-stage":
        print("\n".join(pending_stage_ops(a.state, a.group)))
        return 0
    try:
        check = editor_check(a)
    except Exception as e:  # noqa: BLE001 - a roster tip that cannot be read refuses the line
        print(f"enqueue: REFUSED the roster tip is unreadable: {e}", file=sys.stderr)
        return 2
    rc, msg = enqueue(a.state, a.line, a.by, check, a.key)
    print(msg, file=sys.stderr if rc else sys.stdout)
    return rc


def _raises(f):
    try:
        f()
    except Exception:  # noqa: BLE001
        return True
    return False


def _self_test():
    ROSTER_REL = f"{roster_lib.ROSTERS_DIR}/wave-r10-groups.json"  # a fixture round
    fails = []
    n = [0]

    def ck(name, ok, got=""):
        n[0] += 1
        if not ok:
            fails.append(name)
            print("FAIL", name, f"(got: {got})" if got != "" else "")

    ck("parse: numbered", parse_line("7 set-stage G done") == ("set-stage", "G", "done", []))
    ck("parse: blank/comment", parse_line("") is None and parse_line("# x") is None)
    ck("parse: quoted arg", parse_line("append-carry G 'a b'") == ("append-carry", "G", "a b", []))
    ck("parse: drop-carry --match keeps the flag and its text",
       parse_line("drop-carry G --match 'x.py:1-2'") == ("drop-carry", "G", "", ["--match", "x.py:1-2"]))
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        repo = t / "repo"
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
        from throwaway_git import throwaway_git_init
        env = throwaway_git_init(repo, "-q")
        (repo / ROSTER_REL).parent.mkdir(parents=True)
        (repo / ROSTER_REL).write_text(json.dumps({"groups": [{"group": "G", "carry": ["one", "two\nlines"]}]}))
        _git("add", "-A", cwd=repo, env=env)
        _git("commit", "-qm", "r", cwd=repo, env=env)
        sha = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
        (t / "c.txt").write_text("two\nlines\n")
        (t / "d.txt").write_text("three")
        line, ok = readback(sha, "G", t / "c.txt", cwd=repo)
        ck("readback: exact match found at index 1", ok and "exact-match-index=[1]" in line and "n_carry=2" in line)
        line, ok = readback(sha, "G", t / "d.txt", cwd=repo)
        ck("readback: absent text is no match (null control)", not ok and "exact-match-index=[]" in line)
        try:
            readback(sha, "NOPE", t / "c.txt", cwd=repo)
            ck("readback: unknown group raises", False)
        except RuntimeError:
            ck("readback: unknown group raises", True)

        # run_queue against a stub editor and a stub origin
        _git("update-ref", "refs/remotes/origin/main", sha, cwd=repo, env=env)  # refresh_lint compares with it
        _git("-c", "user.name=x", "-c", "user.email=x@x", "commit", "-q", "--allow-empty", "-m", "ahead",
             cwd=repo, env=env)
        ahead = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
        _git("update-ref", "refs/remotes/origin/main", ahead, cwd=repo, env=env)
        ck("refresh_lint: detaches the lint clone at the edit checkout's origin/main, with no network",
           refresh_lint(argparse.Namespace(edit_checkout=str(repo), lint_clone=str(repo))) == ""
           and _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip() == ahead)
        ck("refresh_lint: names the clone that did not move (null control: a missing clone is refused)",
           "wanted" in refresh_lint(argparse.Namespace(edit_checkout=str(repo), lint_clone=str(t / "nowhere"))))
        stub = t / "stub.py"
        (t / "calls").write_text("")
        (t / "mode").write_text("moved1")
        stub.write_text(
            "import sys,pathlib\n"
            f"c=pathlib.Path({str(t / 'calls')!r}); m=pathlib.Path({str(t / 'mode')!r})\n"
            "c.write_text(c.read_text()+' '.join(sys.argv[2:5])+'\\n')\n"
            f"pathlib.Path({str(t / 'argv')!r}).open('a').write(' '.join(sys.argv[1:])+'\\n')\n"
            f"import os; pathlib.Path({str(t / 'lane')!r}).write_text(os.environ.get('HPO_ROSTER_LANE', 'absent'))\n"
            "if 'BAD' in sys.argv: print('REFUSED: unknown group'); sys.exit(2)\n"
            "if m.read_text()=='moved1':\n"
            "    m.write_text('ok'); print('--lint-cwd x is not origin/main'); sys.exit(3)\n"
            f"print('pushed handoff/x at {sha}')\n")
        q = t / "q.txt"
        q.write_text(f"1 append-carry G @{t / 'c.txt'}\n# skip\n\n2 set-stage BAD done\n3 set-stage G done\n4 drop-carry G --match 'x.py:1-2'\n")
        a = argparse.Namespace(first=1, last=6, queue=str(q), report=str(t / "rep"),
                               edit_checkout=str(repo), worktree=str(repo), lint_clone=str(repo),
                               alive=str(t / "alive"), branch=None, editor=str(stub))
        run_queue(a, python=sys.executable)
        rep = (t / "rep").read_text().strip().split("\n")
        calls = (t / "calls").read_text().strip().split("\n")
        # gating ops first (the two set-stage lines), queue order within each class
        ck("run: one report line per op", len(rep) == 4)
        ck("run: moved main retried (the first op reaching the push called twice)", calls[1] == calls[2], calls)
        ck("run: pushed + readback on append-carry", rep[2].startswith("roster: append-carry G pushed " + sha[:9])
           and "exact-match-index=[1]" in rep[2], rep)
        ck("run: refusal reported, not retried", "refused rc=2" in rep[0] and sum("BAD" in c for c in calls) == 1)
        ck("run: later op still runs", rep[1] == f"roster: set-stage G pushed {sha[:9]}")
        dl = [x for x in (t / "argv").read_text().split("\n") if x.startswith("drop-carry")]
        ck("run: drop-carry --match reaches the editor as a flag, not a value",
           len(dl) == 1 and dl[0].startswith("drop-carry G --match x.py:1-2 --checkout ")
           and rep[3] == f"roster: drop-carry G pushed {sha[:9]}")
        ck("run: the child editor carries the roster lane marker (roster_edit.LANE_ENV)",
           (t / "lane").read_text() == "queue-runner")
        ck("run: alive touched", (t / "alive").exists())
        # A clone that exists but cannot reach the SHA (empty store, no origin): the HEAD check refuses
        # it, and _run_op reports that refusal without running the editor.
        lc0 = t / "lc_empty"
        throwaway_git_init(lc0, "-q")
        why = refresh_lint(argparse.Namespace(edit_checkout=str(repo), lint_clone=str(lc0)))
        ck("refresh_lint: a clone whose checkout fails is refused, not passed", f"wanted {ahead[:12]}" in why, why)
        before, r0 = (t / "calls").read_text(), []
        _run_op(argparse.Namespace(**{**vars(a), "lint_clone": str(lc0)}),
                lambda *c, **k: subprocess.run(c, capture_output=True, text=True),
                r0.append, sys.executable, str(stub), "set-stage", "G", "", [])
        ck("run: an unrefreshed lint clone is reported by name and the editor never runs",
           len(r0) == 1 and "refused rc=2 lint clone not refreshed" in r0[0]
           and (t / "calls").read_text() == before, r0)
        # P315 / #3020: a failing op writes its own FAILED line and stops the run;
        # a missing lint clone is refused by name, rc 2, before any op.
        (t / "rep2").write_text("")
        q2 = t / "q2.txt"
        q2.write_text("1 set-stage G done\n2 set-stage H done\n3 set-stage I done\n")
        a2 = argparse.Namespace(**{**vars(a), "queue": str(q2), "report": str(t / "rep2"),
                                   "first": 1, "last": 3, "worktree": str(t / "boom")})
        (t / "mode").write_text("ok")
        ck("run: clean op writes its normal line (null control)",
           run_queue(a2, python=sys.executable) == 0
           and (t / "rep2").read_text().strip().split("\n")
           == [f"roster: set-stage {g_} pushed {sha[:9]}" for g_ in "GHI"])
        (t / "rep2").write_text("")
        (t / "state").mkdir()
        (t / "state" / "roster.gen").write_text("2 1\n")
        sg_env = {"HPO_STATE_DIR": str(t / "state")}
        os.environ.update(sg_env, HPO_SEAT_GEN="roster=1")
        try:
            rcg = run_queue(a2, python=sys.executable)
            wrote = (t / "rep2").read_text()
            os.environ["HPO_SEAT_GEN"] = "roster=2"
            (t / "mode").write_text("ok")
            rcn = run_queue(a2, python=sys.executable)
        finally:
            del os.environ["HPO_SEAT_GEN"], os.environ["HPO_STATE_DIR"]
        ck("run: a superseded generation refuses rc 2 and writes no report line",
           rcg == 2 and wrote == "")
        ck("run null: the current generation writes as before",
           rcn == 0 and (t / "rep2").read_text().count("pushed") == 3)
        (t / "rep2").write_text("")
        real_sh = subprocess.run

        def boom(c, *x, **k):
            if "H" in c:
                raise FileNotFoundError("clone vanished")
            return real_sh(c, *x, **k)
        subprocess.run = boom
        try:
            rc2 = run_queue(a2, python=sys.executable)
        finally:
            subprocess.run = real_sh
        r2 = (t / "rep2").read_text().strip().split("\n")
        ck("run: an exception writes a FAILED line for that op and stops, rc 1",
           rc2 == 1 and r2[0] == f"roster: set-stage G pushed {sha[:9]}"
           and r2[1] == "roster: set-stage H FAILED FileNotFoundError: clone vanished"
           and len(r2) == 2)
        # carry 13(2): a pass cut short (the drain's timeout) keeps every mark already written
        q2.write_text("1 set-stage G done\n2 set-stage H done\n3 set-stage I done\n")
        (t / "rep2").write_text("")
        subprocess.run = boom
        try:
            run_queue(argparse.Namespace(**{**vars(a2), "mark": True}), python=sys.executable)
        finally:
            subprocess.run = real_sh
        ck("run --mark: a pass that dies mid-queue keeps the marks already written, later lines stay unmarked",
           q2.read_text().split("\n")[:3] == ["#done 1 set-stage G done", "2 set-stage H done",
                                              "3 set-stage I done"], q2.read_text())
        (t / "rep3").write_text("roster: set-stage G byte-identical\n")
        a3 = argparse.Namespace(**{**vars(a2), "report": str(t / "rep3"),
                                   "lint_clone": str(t / "no-such-clone")})
        rc3 = run_queue(a3, python=sys.executable)
        r3 = (t / "rep3").read_text().strip().split("\n")
        ck("run: a missing --lint-clone is refused by name, rc 2, before any op",
           rc3 == 2 and "--lint-clone" in r3[-1] and "no-such-clone" in r3[-1]
           and len(r3) == 2 and not (t / "no-such-clone").exists())

    # --- R10-ROSTER-WRITE-SWEEP: comment grammar, flags, marking, batch, loop
    ck("parse: a trailing ` # comment` is dropped (carry 11)",
       parse_line("set-stage G done # #2955 merged aced2589") == ("set-stage", "G", "done", []))
    ck("parse: a # inside a word is kept (null)",
       parse_line("append-carry G @/p/b#1.txt") == ("append-carry", "G", "@/p/b#1.txt", []))
    ck("parse: an unquoted drop-carry --match keeps its #P (null)",
       parse_line("drop-carry G --match s6-batch8.md#P70")
       == ("drop-carry", "G", "", ["--match", "s6-batch8.md#P70"]))
    ck("parse: a quoted 'a # b' stays one argument (null)",
       parse_line("append-carry G 'a # b' # note") == ("append-carry", "G", "a # b", []))
    ck("parse: set-stage keeps --at-sha a flag, not part of the value (carry 14)",
       parse_line("set-stage G done --at-sha abc1234")
       == ("set-stage", "G", "done", ["--at-sha", "abc1234"]))
    with tempfile.TemporaryDirectory() as t2:
        t = Path(t2)
        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
        from throwaway_git import throwaway_git_init, throwaway_git_clone
        repo = t / "repo"
        env = throwaway_git_init(repo, "-q", "-b", "main")
        (repo / "dev/programme/triage").mkdir(parents=True)
        (repo / "dev/programme/triage/b.md").write_text("batch\n")
        (repo / ROSTER_REL).parent.mkdir(parents=True, exist_ok=True)
        (repo / ROSTER_REL).write_text(json.dumps({"groups": [{"group": "G", "carry": ["hello carry"], "issues": [5]}]}))
        _git("add", "-A", cwd=repo, env=env)
        _git("commit", "-qm", "r", cwd=repo, env=env)
        sha = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
        clone = t / "clone"
        throwaway_git_clone(repo, clone, "-q")
        stub = t / "stub2.py"
        stub.write_text(
            "import sys,pathlib\n"
            f"q=pathlib.Path({str(t / 'q.txt')!r}); app=pathlib.Path({str(t / 'append')!r})\n"
            "if app.exists():\n"
            "    app.unlink(); q.write_text(q.read_text()+'\\n9 set-stage LATE done')\n"
            "if 'BAD' in sys.argv: print('REFUSED: no group'); sys.exit(2)\n"
            f"print('pushed handoff/x at {sha}')\n")
        base = argparse.Namespace(first=1, last=4, queue=str(t / "q.txt"), report=str(t / "rep"),
                                  edit_checkout=str(clone), worktree=str(clone),
                                  lint_clone=str(clone), alive=None, branch=None,
                                  editor=str(stub))
        body = "1 set-stage G done # why\n2 set-stage BAD done\n# a note\n3 set-stage H done"

        def fresh(text=body):
            (t / "q.txt").write_text(text)
            (t / "rep").write_text("")
        fresh()
        before = (t / "q.txt").read_bytes()
        run_queue(base, python=sys.executable)
        ck("run: without --mark the queue is byte-identical (null)",
           (t / "q.txt").read_bytes() == before)
        fresh()
        (t / "append").write_text("")
        run_queue(argparse.Namespace(**{**vars(base), "mark": True}), python=sys.executable)
        got = (t / "q.txt").read_text().split("\n")
        ck("run --mark: a pushed op is `#done`, a refused op `#refused`",
           got[0] == "#done 1 set-stage G done # why" and got[1] == "#refused 2 set-stage BAD done"
           and got[3] == "#done 3 set-stage H done", got)
        ck("run --mark: a line appended after the run's first read survives",
           got[-1] == "9 set-stage LATE done" and got[2] == "# a note", got)
        fresh()
        rc = run_queue(argparse.Namespace(**{**vars(base), "first": "all", "last": None}),
                       python=sys.executable)
        ck("run all without --mark is refused, nothing applied (rc 2)",
           rc == 2 and (t / "q.txt").read_bytes() == body.encode())
        fresh()
        run_queue(argparse.Namespace(**{**vars(base), "first": "all", "last": None, "mark": True}),
                  python=sys.executable)
        ck("run all --mark applies every unmarked op line, no cursor",
           (t / "q.txt").read_text().split("\n")[3].startswith("#done 3 set-stage H"))
        run_queue(argparse.Namespace(**{**vars(base), "first": "all", "last": None, "mark": True}),
                  python=sys.executable)
        ck("a marked line is never applied again", (t / "rep").read_text().count("\n") == 3)
        # write_roster's real refusal shape: banner, the new ERROR lines, then
        # the lint's own last three lines (an ERROR, its CARRY line, a blank),
        # TOTAL, and the commit-is-local line -- the old three-line tail held
        # only the blank, TOTAL and that last line, never an ERROR.
        gate = ("lint gate: running\nroster_edit: LINT GATE REFUSED the push\n"
                "  ERROR   [G-1] cite: a.py:9 moved\n"
                "  CARRY: G-1 re-pin a.py:9\n\n"
                "TOTAL: 1 error(s) across 1 file(s)\n"
                "the commit is local at 0123456789ab in /w (detached); nothing pushed\n")
        ck("refusal_tail: the fixture's old three-line tail names no ERROR (precondition)",
           "ERROR" not in " | ".join(gate.strip().split("\n")[-3:]))
        ck("refusal_tail: a lint-gate refusal reports the ERROR line, not only TOTAL",
           "[G-1] cite: a.py:9" in refusal_tail(gate) and "TOTAL: 1" in refusal_tail(gate),
           refusal_tail(gate))
        stub3 = t / "stub3.py"
        stub3.write_text("import sys\nsys.stderr.write(" + repr(gate) + ")\nsys.exit(3)\n")
        fresh("1 set-stage G done\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 1,
                                        "editor": str(stub3)}), python=sys.executable)
        rr = (t / "rep").read_text().strip()
        ck("run: a lint-gate refusal's report line names the refused citation",
           rr.startswith("roster: set-stage G refused rc=3 ") and "[G-1] cite: a.py:9" in rr, rr)
        ck("refusal_tail: other output is its last three lines (null)",
           refusal_tail("a\nb\nc\nd") == "b | c | d")
        # inline append-carry readback (LANDED test, first 60 chars)
        ck("readback_text: the carry's first 60 chars are found",
           readback_text(sha, "G", "hello carry", cwd=clone))
        ck("readback_text: an absent carry is not landed (null)",
           not readback_text(sha, "G", "never written", cwd=clone))
        # --batch: a line the batch cannot parse falls back to the single path
        fresh("1 bogus-op G done\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 1, "batch": True}),
                  python=sys.executable)
        rr = (t / "rep").read_text().split("\n")
        ck("run --batch: a batch-level failure falls back to the single-op path",
           rr[0].startswith("roster: batch failed RuntimeError") and "no batch_edit" in rr[0]
           and rr[1] == "roster: batch fell back to the single-op path"
           and rr[2] == f"roster: bogus-op G pushed {sha[:9]}", rr)
        # ONE editor for both paths (resolve_editor), named by what each path ran
        seen = []
        real_load = load_editor

        def spy(path):
            seen.append(path)
            return real_load(path)
        globals()["load_editor"] = spy
        fresh("1 set-stage G done\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 1, "batch": True}),
                  python=sys.executable)
        globals()["load_editor"] = real_load
        ck("run --batch loads the passed --editor, and its fallback runs that same file",
           seen == [str(stub)] and f"roster: set-stage G pushed {sha[:9]}"
           in (t / "rep").read_text().split("\n"), seen)
        ck("resolve_editor: no --editor is the roster_edit.py beside this script, never the edit checkout",
           resolve_editor(argparse.Namespace(editor=None, edit_checkout=str(clone)))
           == str(Path(__file__).resolve().parent / "roster_edit.py")
           and not (clone / "tools/audit/seat/roster_edit.py").exists())
        marker = t / "ran"
        ghost = t / "ghost.py"
        ghost.write_text(f"open({str(marker)!r}, 'w').write('x')\n")
        ck("load_editor: a file that is no roster_edit is refused unexecuted",
           _raises(lambda: load_editor(str(ghost))) and not marker.exists())
        fresh("1 set-stage G done\n")
        real_ed = str(Path(__file__).resolve().parent / "roster_edit.py")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 1, "batch": True,
                                        "editor": real_ed}), python=sys.executable)
        ck("run --batch: a batch whose every op is refused reports each refused, no fallback",
           (t / "rep").read_text().startswith("roster: set-stage G refused rc=2"))
        # P417: one malformed line is named and refused; the rest still batch
        fresh("1 bogus-op G done\n2 set-stage G done\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 2, "batch": True,
                                        "editor": real_ed}), python=sys.executable)
        rr = (t / "rep").read_text().split("\n")
        ck("run --batch: a malformed line is named and refused, the rest still batch (no fallback)",
           rr[0].startswith("roster: bogus-op G refused rc=2")
           and rr[1].startswith("roster: set-stage G refused rc=2")
           and "fell back" not in "\n".join(rr), rr)
        # ... and under --mark the malformed line is marked, so no later pass re-runs it
        fresh("1 bogus-op G done\n2 set-stage G done\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 2, "batch": True,
                                        "mark": True, "editor": real_ed}), python=sys.executable)
        got = (t / "q.txt").read_text().split("\n")
        ck("run --batch --mark: a malformed line is marked `#refused`",
           got[0] == "#refused 1 bogus-op G done", got)
        # R10-RCA-ROSTER-DRAIN-REPLAY: a carry op keyed by index is refused unrun on both paths
        fresh("1 drop-carry G 1\n2 mark-carry G 0 dismissed x\n3 drop-carry G --match one\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 3, "mark": True}),
                  python=sys.executable)
        rr, got = (t / "rep").read_text().split("\n"), (t / "q.txt").read_text().split("\n")
        ck("run: drop-carry and mark-carry by index are refused and marked, never pushed",
           rr[0].startswith("roster: drop-carry G refused rc=2 drop-carry by index")
           and rr[1].startswith("roster: mark-carry G refused rc=2 mark-carry by index")
           and got[:2] == ["#refused 1 drop-carry G 1", "#refused 2 mark-carry G 0 dismissed x"], rr)
        ck("run: drop-carry --match still reaches the editor (null control)",
           rr[2] == f"roster: drop-carry G pushed {sha[:9]}", rr)
        fresh("1 drop-carry G 0\n")
        run_queue(argparse.Namespace(**{**vars(base), "first": 1, "last": 1, "batch": True,
                                        "mark": True, "editor": real_ed}), python=sys.executable)
        rr = (t / "rep").read_text().split("\n")
        ck("run --batch: drop-carry by index is refused before the batch, and marked",
           rr[0].startswith("roster: drop-carry G refused rc=2 drop-carry by index")
           and (t / "q.txt").read_text().startswith("#refused 1 drop-carry G 0"), rr)
        # release-held: a held carry waits for its batch file on origin/main
        (t / "q.txt").write_text(
            "#held append-carry G 'x dev/programme/triage/b.md#P1'\n"
            "#held append-carry G 'y dev/programme/triage/absent.md#P2'\n")
        rel, held = release_held(str(t / "q.txt"), str(clone))
        q2 = (t / "q.txt").read_text().split("\n")
        ck("release-held: a held line whose batch file exists is released",
           len(rel) == 1 and q2[0].startswith("append-carry G"), q2)
        ck("release-held: a held line whose batch file is absent stays held (null)",
           len(held) == 1 and q2[1].startswith("#held "), q2)
        # unwired sweep
        ros = {"groups": [{"group": "G", "issues": [5], "resume": {"stage": "not-started"}}]}
        ck("unwired: an open issue no group lists is reported",
           unwired(ros, [5, 9]) == ["ISSUE-UNLISTED #9"])
        ck("unwired: every open issue listed reports nothing (null)", unwired(ros, [5]) == [])
        # show / diff (carry 8): read-only, over `git show` of two refs
        base_r = json.loads(_git("show", f"{sha}:{ROSTER_REL}", cwd=repo).stdout)
        new_r = json.loads(json.dumps(base_r))
        new_r["groups"][0]["carry"].append("second carry")
        new_r["groups"][0]["resume"] = {"stage": "done", "pr": 7}
        new_r["groups"].append({"group": "H", "carry": [], "resume": {"stage": "not-started"}})
        (repo / ROSTER_REL).write_text(json.dumps(new_r))
        _git("commit", "-qam", "r2", cwd=repo, env=env)
        sha2 = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
        before = (repo / ROSTER_REL).read_bytes()
        d = diff_rosters(roster_at(sha, repo), roster_at(sha2, repo))
        ck("diff: an added group, a changed resume field and an added carry are each one line",
           d[0] == "+ H" and "~ G carry +second carry" in d
           and "~ G resume.stage: null -> done" in d, d)
        ck("diff: a removed group is `- G`",
           diff_rosters(roster_at(sha2, repo), roster_at(sha, repo))[0] == "- H"
           and "~ G carry -second carry" in diff_rosters(roster_at(sha2, repo), roster_at(sha, repo)))
        ck("diff: the same ref twice is empty (null)",
           diff_rosters(roster_at(sha2, repo), roster_at(sha2, repo)) == [])
        ck("diff: a carry entry replaced by another is one - and one +, not unchanged (count alone is blind)",
           sorted(x[:11] for x in diff_rosters({"groups": [{"group": "G", "carry": ["a"]}]},
                                               {"groups": [{"group": "G", "carry": ["b"]}]}))
           == ["~ G carry +", "~ G carry -"])
        ck("show: one line per group, the stage and pr in it",
           show_roster(roster_at(sha2, repo))
           == ["G done pr=7 after=0 carries=2", "H not-started pr=None after=0 carries=0"])
        ck("show --stage keeps only that stage (null: no filter lists both)",
           show_roster(roster_at(sha2, repo), stage="done") == ["G done pr=7 after=0 carries=2"])
        one = show_roster(roster_at(sha2, repo), "G")
        ck("show G: every field, carries numbered, the brief absent here",
           one[0] == "G" and "  resume.pr: 7" in one and "    [1] second carry" in one
           and "  issues: [5]" in one, one)
        ck("show: an unknown group is None, which the CLI makes rc 2",
           show_roster(roster_at(sha2, repo), "NOPE") is None
           and main(["show", "--edit-checkout", str(repo), "--ref", sha2, "NOPE"]) == 2)
        ck("diff CLI: rc 1 when the refs differ, 0 when not, 2 for a missing ref",
           main(["diff", "--edit-checkout", str(repo), sha, sha2]) == 1
           and main(["diff", "--edit-checkout", str(repo), sha2, sha2]) == 0
           and main(["diff", "--edit-checkout", str(repo), sha, "nosuchref"]) == 2)
        ck("show and diff write nothing: the working tree and the index are as they were",
           (repo / ROSTER_REL).read_bytes() == before
           and _git("status", "--porcelain", cwd=repo, env=env).stdout == "")
        # The roster a ref carries is its newest round's (roster_lib.roster_path),
        # never a named one (owner ruling 2026-11-22): a later round's roster
        # beside this round's is the one read, back, shown and diffed. Null
        # control: the commit before it still reads the older round's.
        newer = f"{roster_lib.ROSTERS_DIR}/wave-r{roster_lib.roster_round(ROSTER_REL) + 1}-groups.json"
        (repo / newer).write_text(json.dumps({"groups": [{"group": "N", "carry": ["next round"]}]}))
        _git("add", "-A", cwd=repo, env=env)
        _git("commit", "-qm", "r3", cwd=repo, env=env)
        sha3 = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
        (t / "nr.txt").write_text("next round\n")
        ck("a later round's roster is the one a ref carries: read, read back and shown",
           roster_rel(sha3, repo) == newer
           and roster_lib.groups_of(roster_at(sha3, repo)) == {"N": {"group": "N", "carry": ["next round"]}}
           and readback(sha3, "N", t / "nr.txt", cwd=repo)[1]
           and readback_text(sha3, "N", "next round", cwd=repo), roster_rel(sha3, repo))
        ck("... null control: the commit before it reads its own round's roster",
           roster_rel(sha2, repo) == ROSTER_REL and roster_at(sha2, repo) == new_r,
           roster_rel(sha2, repo))
        # loop: heals a missing lint clone, then applies and marks
        fresh("1 set-stage G done\n")
        lc = t / "healed"
        run_a = argparse.Namespace(**{**vars(base), "lint_clone": str(lc), "every": 1})
        loop_queue(run_a, once=True, python=sys.executable)
        ck("loop: a missing lint clone is re-provisioned from origin, then the pass runs",
           (lc / ".git").exists() and (t / "q.txt").read_text().startswith("#done 1 set-stage G done"))
    _drain_tests(ck)
    print(f"roster_queue self-test: {n[0]} checks, {len(fails)} failed")
    return 1 if fails else 0


STUB_EDITOR = """
import argparse, pathlib, sys
LOG = pathlib.Path(%r)
FAIL = pathlib.Path(%r)
SELF = "stub"
class Refuse(Exception):
    pass
def parse_op(argv):
    a = argparse.Namespace(op=argv[0], group=argv[1])
    return a, (argv[2] if len(argv) > 2 and not argv[2].startswith("--") else None), []
def make_edit(a, value, rest):
    def edit(roster, rel):
        LOG.open("a").write(a.op + " " + a.group + chr(10))
    return edit
def batch_edit(edits):
    results = [None] * len(edits)
    def edit(roster, rel):
        for e in edits:
            e(roster, rel)
        return True
    return edit, results
def fetch_target(checkout, ref, branch, path):
    return "main", "handoff/x"
def roster_target(checkout, ref, branch, path):
    return "main", "handoff/x"
def write_roster(checkout, ref, branch, wt, path, msg, push, lint, label, edit):
    LOG.open("a").write("WRITE" + chr(10))
    if FAIL.exists():
        return 3
    edit({}, "r")
    print("pushed handoff/x at %s")
    return 0
if __name__ == "__main__":
    LOG.open("a").write(sys.argv[1] + " " + sys.argv[2] + chr(10))
    print("pushed handoff/x at %s")
"""


def _drain_tests(ck):
    """The keyed drain: class order on both paths, enqueue validation,
    durable refusals, keys, prune, holds, lease, kill (R11-INSTR-roster-queue)."""
    import roster_edit
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
    from throwaway_git import throwaway_git_init
    rel = f"{roster_lib.ROSTERS_DIR}/wave-r12-groups.json"  # no carry cut-over: no legacy read
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        repo = t / "repo"
        env = throwaway_git_init(repo, "-q", "-b", "main")
        (repo / rel).parent.mkdir(parents=True)
        (repo / rel).write_text(json.dumps({"groups": [
            {"group": "G", "issues": [5], "carry": ["alpha one", "beta two"],
             "resume": {"stage": "in-progress"}},
            {"group": "H", "issues": [], "resume": {"stage": "not-started"}}]}, indent=1))
        (repo / roster_lib.DURATIONS).parent.mkdir(parents=True)
        (repo / roster_lib.DURATIONS).write_text(json.dumps({"sizes_hours": {"S": 1}}))
        ruling = "dev/programme/triage/r12-batch1.md"  # (b) the enqueue path's triage gate reads it
        (repo / ruling).parent.mkdir(parents=True)
        (repo / ruling).write_text("# r12 batch 1\n\n## P1: an accepted carry\nVerdict: ACCEPT -> G (carry)\n\n"
                                   "## P2: a rejected watcher\nVerdict: REJECT\n")
        _git("add", "-A", cwd=repo, env=env)
        _git("commit", "-qm", "r", cwd=repo, env=env)
        sha = _git("rev-parse", "HEAD", cwd=repo, env=env).stdout.strip()
        _git("update-ref", "refs/remotes/origin/main", sha, cwd=repo, env=env)
        log, fail = t / "log", t / "fail"
        stub = t / "stub_editor.py"
        stub.write_text(STUB_EDITOR % (str(log), str(fail), sha, sha))
        book = [f"append-carry G note{i}" for i in range(5)]
        mixed = book[:3] + ["set-resume G --field next_step go"] + book[3:]

        def run_on(lines, batch):
            q = t / "q"
            q.write_text("".join(x + "\n" for x in lines))
            log.write_text("")
            run_queue(argparse.Namespace(first="all", last=None, mark=True, batch=batch, queue=str(q),
                                         report=str(t / "rep"), edit_checkout=str(repo),
                                         worktree=str(t / "wt"), lint_clone=str(repo), alive=None,
                                         branch=None, editor=str(stub)), python=sys.executable)
            return [x for x in log.read_text().splitlines() if x != "WRITE"]
        want = ["set-resume G"] + [f"append-carry G"] * 5
        ck("(a) batch: a set-resume queued behind bookkeeping ops is applied first",
           run_on(mixed, True) == want, log.read_text())
        ck("(e) a pass of six ops is one write, so one lint gate (the write path lints once)",
           log.read_text().count("WRITE") == 1)
        fail.write_text("")
        ck("(a) fallback: the single-op path after a batch failure keeps the gating-first order",
           run_on(mixed, True) == want and "fell back" in (t / "rep").read_text(), log.read_text())
        fail.unlink()
        ck("(a) null control: bookkeeping alone applies in queue order on both paths",
           run_on(book, True) == ["append-carry G"] * 5 and run_on(book, False) == ["append-carry G"] * 5
           and [ln.split()[-1] for ln in (t / "q").read_text().splitlines()] == [f"note{i}" for i in range(5)])
        ck("(a) the order is gating_first's: queue order within a class, comments dropped",
           gating_first(["a G x", "# c", "set-stage H done", "b G y", "set-after H G"])
           == ["set-stage H done", "set-after H G", "a G x", "b G y"])

        # (b) enqueue validates at the roster tip with the editor's own refusals
        st = t / "state"
        st.mkdir()
        (st / QUEUE).write_text("")
        check = lambda argv: roster_edit.check_op(str(repo), argv, "main", "handoff/audit-r12-roster")  # noqa: E731
        grp = t / "newgrp.json"
        newg = {"group": "N", "lane": "l", "source": roster_lib.SOURCES[0], "size": "S", "brief": "b", "files": []}
        grp.write_text(json.dumps({**newg, "after": ["NOPE"]}))
        okg = t / "okgrp.json"
        okg.write_text(json.dumps({**newg, "after": ["G"]}))
        ck("(b) the editor's own reason: an unknown after-group, and the same group after G passes (null)",
           "after names no group: ['NOPE']" in (check(["append-group", "N", f"@{grp}"]) or "")
           and check(["append-group", "N", f"@{okg}"]) is None, check(["append-group", "N", f"@{grp}"]))
        # (b) check_op runs the write path's triage and privacy gates, not only the op:
        # each refusal reaches enqueue, and its null (an ACCEPT citation, a scrubbed
        # path) passes the same gate, so deleting either gate turns its refusal None.
        rejected = f"proposal P2: a watcher. triage: {ruling}#P2"
        accepted = f"proposal P1: a carry. triage: {ruling}#P1"
        hostpath = "evidence in /" + "Users/someone/sweep/run.log"  # built, not spelled
        ck("(b) check_op: a carry citing a REJECT ruling is refused by the triage gate",
           "is not an ACCEPT ruling (REJECT)" in (check(["append-carry", "G", rejected]) or ""),
           check(["append-carry", "G", rejected]))
        ck("(b) check_op null: the same carry citing its ACCEPT ruling passes",
           check(["append-carry", "G", accepted]) is None, check(["append-carry", "G", accepted]))
        ck("(b) check_op: a carry naming a host path is refused by the privacy gate",
           "scrub the path" in (check(["append-carry", "G", hostpath]) or ""),
           check(["append-carry", "G", hostpath]))
        ck("(b) check_op: a resume value naming a host path is refused by the privacy gate",
           "scrub the path" in (check(["set-resume", "G", hostpath, "--field", "note"]) or ""),
           check(["set-resume", "G", hostpath, "--field", "note"]))
        ck("(b) check_op null: the same carry scrubbed passes",
           check(["append-carry", "G", "evidence in the sweep's run.log"]) is None)
        before = (st / QUEUE).read_bytes()
        bad = [("a carry citing a REJECT triage ruling", f"append-carry G {shlex.quote(rejected)}"),
               ("a carry naming a host path", f"append-carry G {shlex.quote(hostpath)}"),
               ("a malformed line", "set-stage"), ("a mark-carry by index", "mark-carry G 0 dismissed x"),
               ("an append-group with an unknown after-group", f"append-group N @{grp}"),
               ("a wire to an unknown group", "wire-issue NOPE 7"),
               ("a move-finding the source does not hold", "move-finding G H 99")]
        for name, line in bad:
            rc, msg = enqueue(st, line, "self-test", check)
            ck(f"(b) enqueue refuses {name}: rc 2, a reason, the queue byte-identical",
               rc == 2 and msg.startswith("REFUSED ") and len(msg) > 9
               and (st / QUEUE).read_bytes() == before, msg)
        rc, msg = enqueue(st, "wire-issue G 7", "self-test", check, key="k1", now="2026-12-02T10:00:00Z")
        q = (st / QUEUE).read_text()
        ck("(b) a valid line appends exactly one terminated, keyed line (null control)",
           rc == 0 and q == "wire-issue G 7  # key=k1 class=bookkeeping by=self-test at=2026-12-02T10:00:00Z\n", q)
        rc, msg = enqueue(st, "wire-issue G 7", "self-test", check, key="k1")
        ck("(b) the same key queued twice appends nothing", rc == 0 and (st / QUEUE).read_text() == q, msg)

        # (g) a postmerge line and its keyed form are one key
        pm = f"set-stage G done --at-sha {sha}"
        ck("(g) `# postmerge <sha>` and `# key=` lines for one merge op parse to one key",
           line_key(f"{pm}  # postmerge {sha}", 1) == line_key(f"{pm}  # key={postmerge_key(sha, pm)}", 1)
           == postmerge_key(sha, pm) != postmerge_key(sha, "set-stage G carries-open"))
        ck("(g) null: an unkeyed line keeps its occurrence key", line_key("set-stage G done", 2) == "2\tset-stage G done")

        # pass: an injected runner resolves each line as told
        verdict = {}

        def runner(b):
            with open(b.report, "a") as f:
                for ln in [x for x in Path(b.queue).read_text().splitlines() if x]:
                    v = verdict.get(parse_line(ln)[1], "done")
                    if v == "kill":
                        raise KeyboardInterrupt
                    why = "" if v == "done" else v
                    f.write(f"roster: {ln} {'pushed abc' if v == 'done' else 'refused rc=2 ' + why}\n")
                    b.on_resolve(ln, "done" if v == "done" else "refused", why)
        pa = argparse.Namespace(state=str(st), edit_checkout=str(repo), worktree=str(t / "wt"),
                                lint_clone=str(repo), branch=None, editor=None, budget=450.0)
        (st / QUEUE).write_text("append-carry G x  # key=b1\nset-stage Z done  # key=z1\nset-stage G done  # key=g1\n")
        verdict.update(Z="REFUSED: no group Z")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            lines = drain_pass(pa, runner=runner)
        ck("(d) a refusal prints one EVENT line carrying its reason; an applied op prints none (null)",
           out.getvalue().splitlines() == ["EVENT ROSTER-REFUSED z1 set-stage Z done -- REFUSED: no group Z"],
           out.getvalue())
        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage H done  # key=h1\n")
        drain_pass(pa, runner=runner)
        ck("(d) a refused key's status still prints its reason after a later applied pass",
           status(st, "z1").startswith("refused key=z1") and "no group Z" in status(st, "z1")
           and status(st, "h1").startswith("applied key=h1") and status(st, "nope") == "unknown key=nope")
        ck("stats: the refused share and the gating wait read from the records",
           stats(st).startswith("refused 1/4 = 25.0% of resolved keys; gating wait median ")
           and stats(t / "nostate") == "refused 0/0 of resolved keys; gating wait none stamped", stats(st))
        ck("a resolved key is never re-run, a refusal never retried",
           drain_pass(pa, runner=runner) == [] and len(records(st)) == 4)
        recs = [json.loads(x) for x in (st / APPLIED).read_text().splitlines()]
        ck("records: applied keys carry class and queued/resolved stamps; refused ones live apart",
           [r["key"] for r in recs] == ["g1", "b1", "h1"] and recs[0]["class"] == "gating"
           and all(r.get("queued_at") and r.get("resolved_at") for r in recs)
           and [json.loads(x)["key"] for x in (st / REFUSED).read_text().splitlines()] == ["z1"])
        # (c) prune: keyed lines drain with no shrink line; a pending legacy line waits for a rebaseline
        (st / QUEUE).write_text("set-stage H in-progress  # key=h2\n")
        ck("(c) a pruned queue of keyed lines drains with no shrink line",
           not any("SHRANK" in x for x in drain_pass(pa, runner=runner)) and "h2" in records(st))
        (st / QUEUE).write_text("".join(f"append-carry G n{i}  # key=p{i}\n" for i in range(4)))
        drain_pass(pa, runner=runner)
        (st / QUEUE).write_text("append-carry G legacy\n")
        got = drain_pass(pa, runner=runner)
        ck("(c) a prune with an occurrence-keyed line pending: one QUEUE-SHRANK line, that line waits",
           len(got) == 1 and got[0].startswith("roster: QUEUE-SHRANK 1") and "1\tappend-carry G legacy" not in records(st), got)
        ck("(c) ... and a rebaseline releases it (not sticky)",
           rebaseline(st) == 1 and not any("SHRANK" in x for x in drain_pass(pa, runner=runner))
           and "1\tappend-carry G legacy" in records(st))
        # legacy memories still count as resolved
        (st / "digest/state").mkdir(parents=True)
        (st / LEGACY_DONE).write_text(json.dumps(["1\tset-stage G old"]))
        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G old\n")
        verdict["G"] = "kill"
        ck("a key the pre-key memory resolved is not re-run", drain_pass(pa, runner=runner) == [])
        # kill mid-pass: what resolved before the kill is recorded
        verdict.clear()
        verdict["H"] = "kill"
        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G x  # key=k2\nappend-carry H y  # key=k3\n")
        try:
            drain_pass(pa, runner=runner)
        except KeyboardInterrupt:
            pass
        ck("a pass killed mid-batch keeps the records written before the kill; the rest stay pending",
           "k2" in records(st) and "k3" not in records(st))
        verdict.clear()
        drain_pass(pa, runner=runner)
        ck("... and the next pass applies the rest once", "k3" in records(st)
           and sum(1 for x in (st / APPLIED).read_text().splitlines() if '"k2"' in x) == 1)
        # CASCADE: a refusal by a worktree on no origin ref stays pending, then runs; an op the
        # runner never resolved (no report, no mark) stays pending too (the old UNRUN)
        verdict["G"] = f"refused rc=1 x | /w HEAD 0123456789ab {NO_ORIGIN}; an unpushed edit"
        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G cas  # key=c1\n")
        got = drain_pass(pa, runner=runner)
        cas = "c1" not in records(st) and got[-1].startswith("roster: CASCADE 1 op(s) stay pending")
        drain_pass(pa, runner=lambda b: None)
        unrun = "c1" not in records(st)
        verdict.clear()
        drain_pass(pa, runner=runner)
        ck("a refusal by a worktree on no origin ref is CASCADE and stays pending; an unresolved op too; then it runs",
           cas and unrun and records(st)["c1"]["tag"] == "applied")
        verdict["G"] = "lint gate: TOTAL: 1"
        (st / QUEUE).write_text((st / QUEUE).read_text() + "set-stage G lint  # key=c2\n")
        got = drain_pass(pa, runner=runner)
        verdict.clear()
        ck("null: a lint refusal is recorded refused, no CASCADE line",
           records(st)["c2"]["tag"] == "refused" and not any("CASCADE" in x for x in got))
        # an unterminated last line waits for its newline
        (st / QUEUE).write_text((st / QUEUE).read_text() + "append-carry G half")
        drain_pass(pa, runner=runner)
        ck("an unterminated last line waits for its newline", not any("half" in k for k in records(st)))
        # the lease: an out-of-queue writer holds it, nothing runs, the next pass does
        (st / QUEUE).write_text((st / QUEUE).read_text() + "\n")
        fd = roster_lib.writer_lease(st, 0)
        drain_pass(pa, runner=runner)
        held = not any("half" in k for k in records(st))
        os.close(fd)
        drain_pass(pa, runner=runner)
        ck("no op starts while another writer holds the lease; the next pass runs it",
           held and any("half" in k for k in records(st)))
        # holds: wait for main, HOLD-STALE past a day, malformed refused
        (st / QUEUE).write_text((st / QUEUE).read_text() + "hold dev/x.md set-stage G y\nhold only-a-path\n")
        got = drain_pass(pa, runner=runner, now=1000.0)
        hk = "1\thold dev/x.md set-stage G y"
        ck("a hold waits for its path on main; a malformed hold is refused once",
           hk not in records(st) and "roster: refused malformed hold line: hold only-a-path" in got
           and records(st)["1\thold only-a-path"]["tag"] == "refused")
        ck("a hold past a day is HOLD-STALE",
           "roster: HOLD-STALE set-stage G y waits on dev/x.md" in drain_pass(pa, runner=runner, now=1000.0 + HOLD_STALE_S + 1))
        (repo / "dev/x.md").write_text("x")
        _git("add", "-A", cwd=repo, env=env)
        _git("commit", "-qm", "x", cwd=repo, env=env)
        _git("update-ref", "refs/remotes/origin/main", "HEAD", cwd=repo, env=env)
        drain_pass(pa, runner=runner, now=2000.0)
        ck("a hold whose path landed runs its op", records(st)[hk]["line"] == "hold dev/x.md set-stage G y")
        # pending-stage reader (cloud_dispatch's PENDING-STAGE)
        (st / QUEUE).write_text((st / QUEUE).read_text()
                                + "set-stage G done  # key=s1\nset-resume H --field stage done  # key=s2\n"
                                + "set-resume H --field note x  # key=s3\n")
        ck("pending_stage_ops: a queued set-stage, and set-resume --field stage, are pending stage ops",
           pending_stage_ops(st, "G") == ["set-stage G done"]
           and pending_stage_ops(st, "H") == ["set-resume H --field stage done"])
        drain_pass(pa, runner=runner)
        ck("pending_stage_ops null: none once applied", pending_stage_ops(st, "G") == [])

        # (f) gating first: postmerge's set-stage done applies before its marks and ends at done
        r = json.loads((repo / rel).read_text())
        order = gating_first([f"mark-carry G --match 'alpha one' implemented {sha}",
                              f"mark-carry G --match 'beta two' implemented {sha}",
                              f"set-stage G done --at-sha {sha}"])
        with contextlib.redirect_stdout(io.StringIO()):
            for ln in order:
                op, g, v, fl = parse_line(ln)
                a, value, rest = roster_edit.parse_op([op, g] + ([v] if v else []) + fl + ["--worktree", "-"])
                roster_edit.apply_op(r, a.op, a.group, value, a.field, a.at_sha, a.match, rel, (), {}, rest)
                if op == "mark-carry":
                    roster_edit.close_discharged(r, g, {})
        ck("(f) set-stage done and two marks in one pass: set-stage first, then the last mark closes it to done",
           order[0].startswith("set-stage") and roster_lib.groups_of(r)["G"]["resume"]["stage"] == "done",
           roster_lib.groups_of(r)["G"]["resume"])

        # the refspec spy: no fetch on the drain's path names refs/heads/*
        seen, real = [], subprocess.run

        def spy(c, *x, **k):
            if isinstance(c, (list, tuple)) and "fetch" in c:
                seen.append([w for w in c if w.startswith("+") or w == "main"])
            return real(c, *x, **k)
        subprocess.run = spy
        try:
            run_on(mixed, False)
            run_on(mixed, True)
            for call in (lambda: roster_edit.fetch_target(str(repo), None, None, None),
                         lambda: roster_edit.fetch_origin(str(repo), ["handoff/audit-r12-roster"])):
                try:  # the throwaway repository has no origin: the spy reads the argv, not the result
                    call()
                except roster_edit.Refuse:
                    pass
        finally:
            subprocess.run = real
        names = {w.split(":")[0].replace("+refs/heads/", "") if w != "main" else "main"
                 for ws in seen for w in ws}
        ck("refspec spy: every fetch on run_queue, the batch and fetch_target names main or the roster branch",
           bool(seen) and all(ws for ws in seen) and names <= {"main", "handoff/audit-r12-roster"}
           and not any("*" in w for ws in seen for w in ws), seen)
        ck("refspecs refuses a glob (null control for the spy)", _raises(lambda: roster_edit.refspecs(["*"])))


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--self-test"]:
        return _self_test()
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("first", help="1-based first line, or `all` (needs --mark)")
    r.add_argument("last", nargs="?", type=int)
    r.add_argument("--mark", action="store_true",
                   help="rewrite each applied line as `#done <line>` (pushed) "
                        "or `#refused <line>`")
    r.add_argument("--batch", action="store_true",
                   help="all lines in one worktree: one lint, one push")
    lp = sub.add_parser("loop")
    for sp in (r, lp):
        for k in ("queue", "report", "edit-checkout", "worktree", "lint-clone"):
            sp.add_argument("--" + k, required=True)
        sp.add_argument("--alive")
        sp.add_argument("--branch")
        sp.add_argument("--editor")
    lp.add_argument("--every", type=int, default=300)
    lp.add_argument("--batch", action="store_true")
    rh = sub.add_parser("release-held")
    rh.add_argument("--queue", required=True)
    rh.add_argument("--edit-checkout", required=True)
    uw = sub.add_parser("unwired")
    uw.add_argument("--edit-checkout", required=True)
    uw.add_argument("--ref", default="origin/main")
    uw.add_argument("--open-issues", required=True,
                    help="JSON list of open issue numbers (or gh issue objects)")
    sh_ = sub.add_parser("show")
    sh_.add_argument("--edit-checkout", required=True)
    sh_.add_argument("--ref", default="origin/main")
    sh_.add_argument("--stage", help="only groups whose resume.stage is this")
    sh_.add_argument("group", nargs="?")
    df = sub.add_parser("diff")
    df.add_argument("--edit-checkout", required=True)
    df.add_argument("ref_a")
    df.add_argument("ref_b")
    for name in ("enqueue", "pass", "status", "rebaseline", "pending-stage", "stats", "cancel"):
        sp = sub.add_parser(name)
        sp.add_argument("--state", default=os.environ.get("HPO_STATE_DIR"),
                        help="the drain's state directory (default $HPO_STATE_DIR)")
        if name == "enqueue":
            sp.add_argument("line", help="one queue line: `<op> <group> ...` or `hold <path> <op ...>`")
            sp.add_argument("--by", required=True, help="the queuing seat")
            sp.add_argument("--key", help="the idempotence key (default: derived)")
        if name in ("enqueue", "pass"):
            sp.add_argument("--edit-checkout", required=True)
            sp.add_argument("--branch")
            sp.add_argument("--editor")
        if name == "pass":
            sp.add_argument("--worktree", required=True)
            sp.add_argument("--lint-clone", required=True)
            sp.add_argument("--budget", type=float, default=450.0,
                            help="seconds into the pass past which no single op starts")
        if name in ("status", "cancel"):
            sp.add_argument("key")
        if name == "cancel":
            sp.add_argument("--reason", required=True)
        if name == "pending-stage":
            sp.add_argument("group")
    b = sub.add_parser("readback")
    b.add_argument("sha")
    b.add_argument("group")
    b.add_argument("file")
    a = p.parse_args(argv)
    if a.cmd in ("enqueue", "pass", "status", "rebaseline", "pending-stage", "stats", "cancel"):
        if not a.state:
            print(f"roster_queue {a.cmd}: no --state and no HPO_STATE_DIR", file=sys.stderr)
            return 2
        return state_verb(a)
    if a.cmd == "run":
        if a.first != "all" and (a.last is None or not a.first.isdigit()):
            p.error("run needs FIRST LAST, or `all` with --mark")
        return run_queue(a)
    if a.cmd == "loop":
        return loop_queue(a)
    if a.cmd == "release-held":
        released, held = release_held(a.queue, a.edit_checkout)
        for ln in released:
            print("RELEASED", ln[len(HELD):][:100])
        for ln in held:
            print("held    ", ln[len(HELD):][:100])
        return 0
    if a.cmd == "unwired":
        try:
            roster = roster_at(a.ref, a.edit_checkout)
        except RuntimeError as e:
            print(e, file=sys.stderr)
            return 2
        nums = [x if isinstance(x, int) else x.get("number")
                for x in json.loads(Path(a.open_issues).read_text())]
        out = unwired(roster, [n for n in nums if isinstance(n, int)])
        print("\n".join(out) or "no unwired open issue")
        return 1 if out else 0
    if a.cmd in ("show", "diff"):
        try:
            if a.cmd == "show":
                lines = show_roster(roster_at(a.ref, a.edit_checkout), a.group, a.stage)
                if lines is None:
                    print(f"no group {a.group} in the roster at {a.ref}", file=sys.stderr)
                    return 2
            else:
                lines = diff_rosters(roster_at(a.ref_a, a.edit_checkout),
                                     roster_at(a.ref_b, a.edit_checkout))
        except RuntimeError as e:
            print(e, file=sys.stderr)
            return 2
        print("\n".join(lines) or ("no difference" if a.cmd == "diff" else "no group"))
        return 1 if (a.cmd == "diff" and lines) else 0
    line, ok = readback(a.sha, a.group, a.file)
    print(line)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
