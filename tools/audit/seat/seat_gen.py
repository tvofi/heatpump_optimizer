#!/usr/bin/env python3
"""One writer per standing seat, and one orchestrator session: the generation token and the session lock.

    python3 tools/audit/seat/seat_gen.py bump <seat>          # the orchestrator, starting a replacement
    python3 tools/audit/seat/seat_gen.py check <seat> <gen>   # exit 1 + SUPERSEDED when a higher one is held
    python3 tools/audit/seat/seat_gen.py check-env            # check "$HPO_SEAT_GEN" (<seat>=<gen>); unset passes
    python3 tools/audit/seat/seat_gen.py lock [--pid N]       # the resume step: take or refuse the session lock
    python3 tools/audit/seat/seat_gen.py --self-test

`bump` writes `$HPO_STATE_DIR/<seat>.gen` (`<n> <epoch>`, n monotonic) under a flock and prints n; the
seat's prompt carries n. A writer that applies a seat's queue lines (`roster_queue.run_queue`,
`bus.sh dispatch`, `merge_train.train_add`) calls `check-env` before its first write and stops on
SUPERSEDED, so a superseded seat's lingering job cannot write. An unset `HPO_SEAT_GEN` behaves as
before: the orchestrator's own calls carry none. Killing the old task is an agent tool, not scriptable here.

`lock` records the session binary's pid. That is `--pid N`, non-empty `HPO_SESSION_PID`, or the
first ancestor whose command `is_session` accepts (`claude`, `antigravity`, `language_server`);
never `$PPID`, which dies with the call. It records also the process start time (`ps -o lstart=`
under LC_ALL=C, as a local-time epoch; 0 if ps cannot say) in `$HPO_STATE_DIR/session.lock`. A
holder pid that is alive AND whose `ps -p <pid> -o command=` matches the session binary with
matching start time, and is not the caller's own session, refuses (exit 1, both pids printed). A
gone pid, one naming another command, or one with a mismatched start time (reused pid) is stale and
taken over. Dead/invalid caller PIDs fail closed (exit 2).
"""
from __future__ import annotations

import fcntl
import os
import re
import subprocess
import sys
import time
from pathlib import Path

_SESSION_NAME = re.compile(r"claude|[Aa]ntigravity|[Aa]ntigravity-(?:ide|cli|server|agent)"
                           r"|language_server|language_server_[A-Za-z0-9_.-]+")
_APP = "Antigravity.app/Contents/"


def _token(s: str) -> str:
    """`s` up to its first whitespace."""
    return s[:next((i for i, c in enumerate(s) if c.isspace()), len(s))]


def _dirs(s: str) -> bool:
    """`s` is empty or whole `<dir>/` segments, each non-empty and without whitespace."""
    return not s or (s.endswith("/") and all(d and _token(d) == d for d in s[:-1].split("/")))


def _app_binary(head: str, tail: str) -> bool:
    """`/<head>Antigravity.app/Contents/<tail>`: `head` is `<dir>/` segments and an optional `Google `;
    `tail` is a binary under `MacOS/`, under a `Frameworks/` helper's `MacOS/`, or a session name."""
    bare = head.rstrip()
    if not (_dirs(head) or (bare != head and bare.endswith("Google") and _dirs(bare[:-6]))):
        return False
    if tail.startswith("MacOS/") and _token(tail[6:]):
        return True
    if tail.startswith("Frameworks/"):
        line = tail[11:].split("\n", 1)[0]
        i = line.find("MacOS/")
        while i != -1:
            if (i == 0 or (i >= 2 and line[i - 1] == "/")) and _token(line[i + 6:]):
                return True
            i = line.find("MacOS/", i + 1)
    where, slash, name = _token(tail).rpartition("/")
    return name != "claude" and bool(_SESSION_NAME.fullmatch(name)) and (bool(where) or not slash)


def is_session(command: str) -> bool:
    """The session binary's command, as ps prints it: a session name as the first word's last path
    segment, or a binary inside an absolute `Antigravity.app` bundle (string parsing, no nested quantifier)."""
    if _SESSION_NAME.fullmatch(_token(command).rpartition("/")[2]):
        return True
    j = command.find(_APP, 1) if command.startswith("/") else -1
    while j != -1:
        if _app_binary(command[1:j], command[j + len(_APP):]):
            return True
        j = command.find(_APP, j + 1)
    return False


def state_dir() -> Path:
    d = os.environ.get("HPO_STATE_DIR")
    if not d:
        raise SystemExit("seat_gen: HPO_STATE_DIR is unset")
    return Path(d)


def read_gen(path: Path) -> "int | None":
    """The held generation, None when no file, ValueError when it is garbage."""
    try:
        text = path.read_text()
    except OSError:
        return None
    return int(text.split()[0])


def bump(sd: Path, seat: str, now: float) -> int:
    sd.mkdir(parents=True, exist_ok=True)
    path = sd / f"{seat}.gen"
    with open(sd / f".{seat}.gen.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        n = (read_gen(path) or 0) + 1
        tmp = path.with_name(f".{path.name}.{os.getpid()}")
        tmp.write_text(f"{n} {int(now)}\n")
        os.replace(tmp, path)
    return n


def check(sd: Path, seat: str, gen: int) -> "tuple[int, str]":
    """(0, '') when `gen` is current, (1, SUPERSEDED ...) when a higher one is held, (2, why) when unreadable."""
    try:
        held = read_gen(sd / f"{seat}.gen")
    except ValueError:
        return 2, f"seat_gen: UNREADABLE {seat}.gen"
    if held is not None and held > gen:
        return 1, f"SUPERSEDED {seat} gen={gen} held={held}"
    return 0, ""


def check_env(env=os.environ) -> "tuple[int, str]":
    spec = env.get("HPO_SEAT_GEN", "")
    if not spec:
        return 0, ""
    seat, _, gen = spec.partition("=")
    if not seat or not gen.isdigit() or not env.get("HPO_STATE_DIR"):
        return 2, f"seat_gen: UNREADABLE HPO_SEAT_GEN={spec!r}"
    return check(Path(env["HPO_STATE_DIR"]), seat, int(gen))


def ps_command(pid: int) -> str:
    r = subprocess.run(["ps", "-p", str(pid), "-o", "command="], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def ppid_of(pid: int) -> int:
    r = subprocess.run(["ps", "-p", str(pid), "-o", "ppid="], capture_output=True, text=True)
    return int(r.stdout.strip() or 0) if r.returncode == 0 else 0


def parse_lstart(text: str) -> int:
    """`ps -o lstart=` under LC_ALL=C (`Sat Nov  4 10:36:49 2026`, procps and BSD alike) as an epoch; 0 when unparsable.

    macOS pads the column with trailing blanks, stripped here; strptime's blank matches the padded day."""
    try:
        return int(time.mktime(time.strptime(text.strip(), "%a %b %d %H:%M:%S %Y")))
    except (ValueError, OverflowError):
        return 0


def ps_start(pid: int) -> int:
    """The process start time (epoch) from `ps -o lstart=`; 0 when ps cannot say.

    lstart is the kernel's absolute start, so two reads of one live pid agree; `etimes` is procps-only
    (macOS ps has no such keyword) and an elapsed time is subtracted from a clock read at another instant."""
    r = subprocess.run(["ps", "-p", str(pid), "-o", "lstart="], capture_output=True, text=True,
                       env={**os.environ, "LC_ALL": "C"})
    return parse_lstart(r.stdout) if r.returncode == 0 else 0


def session_pid(start: int, command=ps_command, parent=ppid_of) -> "int | None":
    """The first ancestor of `start` (itself included) whose command is the session binary."""
    pid, seen = start, set()
    while pid > 1 and pid not in seen:
        seen.add(pid)
        if is_session(command(pid)):
            return pid
        pid = parent(pid)
    return None


def lock(sd: Path, mine: int, command=ps_command, start=ps_start) -> "tuple[int, str]":
    my_start = start(mine)
    if mine <= 0 or not command(mine) or my_start <= 0:
        return 2, f"seat_gen: UNREADABLE session pid {mine} is not live"
    sd.mkdir(parents=True, exist_ok=True)
    path = sd / "session.lock"
    with open(sd / ".session.lock.flock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)  # read-decide-write is one step, as in bump
        try:
            parts = path.read_text().split()
            held = int(parts[0])
            held_start = int(parts[1])
        except (OSError, ValueError, IndexError):
            held = 0
        if held and held != mine and is_session(command(held)):
            cur_start = start(held)
            if cur_start > 0 and cur_start == held_start:
                return 1, f"seat_gen: REFUSED session lock held by pid {held} (this session is pid {mine}); stop and dispatch nothing"
        tmp = path.with_name(f".session.lock.{os.getpid()}")
        tmp.write_text(f"{mine} {my_start}\n")
        os.replace(tmp, path)
    return 0, f"seat_gen: session lock taken by pid {mine}" + (f" (stale holder {held})" if held and held != mine else "")


def resolve_session_pid(args: "list[str]", env=os.environ, self_pid: "int | None" = None,
                        command=ps_command, parent=ppid_of) -> "tuple[int, str]":
    """Resolve caller session pid from `--pid N`, `HPO_SESSION_PID`, or ancestor discovery."""
    if args:
        raw, src = args[1], "--pid"
    elif env.get("HPO_SESSION_PID", ""):
        raw, src = env["HPO_SESSION_PID"].strip(), "HPO_SESSION_PID"
    else:
        mine = session_pid(os.getpid() if self_pid is None else self_pid, command=command, parent=parent)
        return (mine, "") if mine else (0, "seat_gen: UNREADABLE no ancestor is the session binary")
    if not raw.isdigit() or int(raw) <= 0:
        return 0, f"seat_gen: UNREADABLE {src}={raw!r}"
    return int(raw), ""


def main(argv: "list[str]") -> int:
    if argv[:1] == ["--self-test"]:
        import seat_gen_selftest
        return seat_gen_selftest.run(Path(__file__).resolve(), mutants="--no-mutants" not in argv)
    cmd, args = (argv[0], argv[1:]) if argv else ("", [])
    if cmd == "bump" and len(args) == 1:
        print(bump(state_dir(), args[0], time.time()))
        return 0
    if cmd == "check" and len(args) == 2 and args[1].isdigit():
        rc, msg = check(state_dir(), args[0], int(args[1]))
    elif cmd == "check-env" and not args:
        rc, msg = check_env()
    elif cmd == "lock" and (not args or (args[0] == "--pid" and len(args) == 2)):
        mine, err = resolve_session_pid(args)
        if not mine:
            print(err, file=sys.stderr)
            return 2
        rc, msg = lock(state_dir(), mine)
    else:
        print(__doc__, file=sys.stderr)
        return 2
    if msg:
        print(msg, file=sys.stderr if rc == 2 else sys.stdout)
    return rc


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.exit(main(sys.argv[1:]))
