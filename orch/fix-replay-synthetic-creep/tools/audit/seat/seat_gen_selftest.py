"""seat_gen.py's self-test: the generation comparison, the wired writers' refusal, the session lock."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import seat_gen as sg

HERE = Path(__file__).resolve().parent


def run(target: Path = HERE / "seat_gen.py", mutants: bool = True) -> int:
    n = bad = 0

    def check(name, ok):
        nonlocal n, bad
        n += 1
        if not ok:
            bad += 1
            print(f"FAIL {name}")

    cases(check)
    if mutants:
        src = target.read_text()
        for name, (old, new, case) in MUTANTS.items():
            n += 1
            if src.count(old) != 1:
                print(f"FAIL mutant {name}: its site appears {src.count(old)} times")
                bad += 1
                continue
            with tempfile.TemporaryDirectory() as d:
                shutil_copy = Path(d)
                for f in HERE.glob("seat_gen*.py"):
                    (shutil_copy / f.name).write_text(f.read_text())
                (shutil_copy / "seat_gen.py").write_text(src.replace(old, new))
                r = subprocess.run([sys.executable, "-I", str(shutil_copy / "seat_gen.py"), "--self" "-test", "--no-mutants"],
                                   capture_output=True, text=True)
            killed = case in r.stdout
            print(f"{'ok  ' if killed else 'FAIL'} mutant {name} killed by: {case}")
            bad += not killed
    print(f"seat_gen self-test: {n} checks, {bad} failed")
    return 1 if bad else 0


def cases(check) -> None:
    with tempfile.TemporaryDirectory() as d:
        sd = Path(d)
        check("bump: the first generation is 1, the next 2", [sg.bump(sd, "merge", 1000.0), sg.bump(sd, "merge", 1001.0)] == [1, 2])
        check("bump: the file holds the number and the epoch", (sd / "merge.gen").read_text() == "2 1001\n")
        check("check null: the current generation passes", sg.check(sd, "merge", 2) == (0, ""))
        check("check null: a generation ahead of the file passes", sg.check(sd, "merge", 3) == (0, ""))
        check("check: a lower generation is SUPERSEDED, exit 1", sg.check(sd, "merge", 1) == (1, "SUPERSEDED merge gen=1 held=2"))
        check("check null: a seat with no file passes", sg.check(sd, "dispatch", 1) == (0, ""))
        (sd / "bad.gen").write_text("x\n")
        check("check: a garbage file is UNREADABLE, never a pass", sg.check(sd, "bad", 1)[0] == 2)
        env = {"HPO_STATE_DIR": str(sd), "HPO_SEAT_GEN": "merge=1"}
        check("check-env: a superseded seat is refused", sg.check_env(env)[0] == 1)
        check("check-env null: unset passes", sg.check_env({"HPO_STATE_DIR": str(sd)}) == (0, ""))
        check("check-env: a malformed spec is UNREADABLE", sg.check_env({**env, "HPO_SEAT_GEN": "merge"})[0] == 2)
        r = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "check", "merge", "1"],
                           env={"HPO_STATE_DIR": str(sd)}, capture_output=True, text=True)
        check("the CLI exits 1 and prints SUPERSEDED for a lower generation",
              r.returncode == 1 and r.stdout.startswith("SUPERSEDED"))

    cmds = {1: "antigravity", 100: "/usr/bin/claude --resume", 200: "claude", 300: "vim notes.txt",
            400: "/opt/antigravity/bin/antigravity --headless",
            500: "/opt/antigravity/bin/language_server_linux_x64 --port=1"}
    ps = lambda pid: cmds.get(pid, "")
    starts = {1: 1, 100: 7, 200: 8, 300: 1, 400: 11, 500: 12}.get
    st_fn = lambda pid: starts(pid, 0)
    with tempfile.TemporaryDirectory() as d:
        sd = Path(d)
        start_calls = []
        rc0, msg0 = sg.lock(sd, 100, ps, lambda pid: (start_calls.append(pid) or 7))
        check("lock: a free lock is taken",
              rc0 == 0 and "stale holder" not in msg0 and start_calls == [100] and (sd / "session.lock").read_text() == "100 7\n")
        check("lock null: the session's own pid is not a duplicate", sg.lock(sd, 100, ps, lambda pid: 7)[0] == 0)
        rc, msg = sg.lock(sd, 200, ps, st_fn)
        check("lock: a live other holder whose command is the session binary refuses, naming both pids",
              rc == 1 and "100" in msg and "200" in msg and (sd / "session.lock").read_text() == "100 7\n")
        (sd / "session.lock").write_text("999 1\n")
        check("lock null: a dead holder pid is taken over", sg.lock(sd, 200, ps, st_fn)[0] == 0)
        (sd / "session.lock").write_text("300 1\n")
        check("lock null: a reused pid naming another command is taken over", sg.lock(sd, 200, ps, st_fn)[0] == 0)
        (sd / "session.lock").unlink()
        check("lock: antigravity session binary acquires a free lock",
              sg.lock(sd, 400, ps, st_fn)[0] == 0 and (sd / "session.lock").read_text() == "400 11\n")
        rc, msg = sg.lock(sd, 500, ps, st_fn)
        check("lock: live antigravity holder refuses language_server caller, naming both pids",
              rc == 1 and "400" in msg and "500" in msg and (sd / "session.lock").read_text() == "400 11\n")
        (sd / "session.lock").write_text("400 3\n")
        rc, msg = sg.lock(sd, 500, ps, st_fn)
        check("lock null: reused holder pid with different start time is taken over even for session binary",
              rc == 0 and "stale holder 400" in msg and (sd / "session.lock").read_text() == "500 12\n")
        (sd / "session.lock").write_text("1 1\n")
        check("lock: cur_start == 1 matching holder refuses", sg.lock(sd, 400, ps, st_fn)[0] == 1)
        (sd / "session.lock").write_text("400 0\n")
        check("lock null: holder with cur_start == 0 (gone between ps calls) is taken over",
              sg.lock(sd, 1, {1: "antigravity", 400: "antigravity"}.get, lambda p: 1 if p == 1 else 0)[0] == 0)
        rc, msg = sg.lock(sd, 999, ps, st_fn)
        check("lock: dead caller pid fails closed with UNREADABLE",
              rc == 2 and "UNREADABLE" in msg and (sd / "session.lock").read_text() == "1 1\n")
        check("lock: non-positive caller pid 0 fails closed rc 2",
              sg.lock(sd, 0, lambda p: "antigravity", lambda p: 5)[0] == 2)
    tz = os.environ.get("TZ")
    os.environ["TZ"] = "UTC"
    time.tzset()
    try:  # recorded lines, read as UTC: procps (Linux) prints the bare column, BSD ps (macOS) pads it
        check("parse_lstart: a procps line is its epoch", sg.parse_lstart("Sat Nov 14 10:36:49 2026\n") == 1794652609)
        check("parse_lstart: a padded macOS line is its epoch", sg.parse_lstart("Sat Nov 14 10:36:49 2026    \n") == 1794652609)
        check("parse_lstart: a space-padded single-digit day is its epoch", sg.parse_lstart("Wed Nov  4 09:05:01 2026\n") == 1793783101)
        check("parse_lstart null: an etimes figure, a localised line and nothing are 0",
              [sg.parse_lstart(t) for t in ("1234\n", "sam. nov. 14 10:36:49 2026\n", "")] == [0, 0, 0])
    finally:
        os.environ.pop("TZ") if tz is None else os.environ.__setitem__("TZ", tz)
        time.tzset()
    t0 = time.time()
    st, st2 = sg.ps_start(os.getpid()), sg.ps_start(os.getpid())
    check("ps_start: this process's start time is at most 600 s before now, never 0", int(t0) - 600 < st <= int(t0))
    check("ps_start: two reads of one live pid give the same start", st == st2)
    check("ps_start null: a pid ps cannot find is 0", sg.ps_start(2 ** 22 + 1) == 0)
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock", "--pid", str(os.getpid())],
                           env={"HPO_STATE_DIR": d, "PATH": os.environ.get("PATH", "")}, capture_output=True, text=True)
        held = (Path(d) / "session.lock").read_text().split() if (Path(d) / "session.lock").exists() else []
        check("the CLI lock --pid takes a free lock and records this pid's live start, never 0",
              r.returncode == 0 and held == [str(os.getpid()), str(st)] and st > 0)
        dead = str(2 ** 22 + 1)
        r_dead = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock", "--pid", dead],
                                env={"HPO_STATE_DIR": d, "PATH": os.environ.get("PATH", "")}, capture_output=True, text=True)
        check("the CLI lock --pid dead fails closed rc 2 without replacing lock",
              r_dead.returncode == 2 and "UNREADABLE" in r_dead.stderr and (Path(d) / "session.lock").read_text().split() == held)
    with tempfile.TemporaryDirectory() as d:
        r_env = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock"],
                               env={"HPO_STATE_DIR": d, "HPO_SESSION_PID": str(os.getpid()), "PATH": os.environ.get("PATH", "")},
                               capture_output=True, text=True)
        held_env = (Path(d) / "session.lock").read_text().split() if (Path(d) / "session.lock").exists() else []
        check("the CLI lock honors live HPO_SESSION_PID env override",
              r_env.returncode == 0 and held_env == [str(os.getpid()), str(st)])
        r_bad_env = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock"],
                                   env={"HPO_STATE_DIR": d, "HPO_SESSION_PID": "not-a-pid", "PATH": os.environ.get("PATH", "")},
                                   capture_output=True, text=True)
        check("the CLI lock rejects non-numeric HPO_SESSION_PID rc 2 without overwriting lock",
              r_bad_env.returncode == 2 and "UNREADABLE HPO_SESSION_PID" in r_bad_env.stderr
              and ((Path(d) / "session.lock").read_text().split() if (Path(d) / "session.lock").exists() else []) == held_env)
        r_zero_env = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock"],
                                    env={"HPO_STATE_DIR": d, "HPO_SESSION_PID": "0", "PATH": os.environ.get("PATH", "")},
                                    capture_output=True, text=True)
        check("the CLI lock rejects HPO_SESSION_PID=0 rc 2 without overwriting lock",
              r_zero_env.returncode == 2 and "UNREADABLE" in r_zero_env.stderr
              and ((Path(d) / "session.lock").read_text().split() if (Path(d) / "session.lock").exists() else []) == held_env)
        r_dead_env = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock"],
                                    env={"HPO_STATE_DIR": d, "HPO_SESSION_PID": str(2 ** 22 + 1), "PATH": os.environ.get("PATH", "")},
                                    capture_output=True, text=True)
        check("the CLI lock rejects dead HPO_SESSION_PID rc 2 without ancestor fallback",
              r_dead_env.returncode == 2 and "UNREADABLE" in r_dead_env.stderr
              and ((Path(d) / "session.lock").read_text().split() if (Path(d) / "session.lock").exists() else []) == held_env)
    check("resolve_session_pid: rejects pid <= 0 with UNREADABLE",
          sg.resolve_session_pid(["--pid", "0"])[0] == 0 and "UNREADABLE" in sg.resolve_session_pid(["--pid", "0"])[1])
    check("resolve_session_pid: accepts --pid 1 cleanly",
          sg.resolve_session_pid(["--pid", "1"]) == (1, ""))
    check("resolve_session_pid: fails closed with UNREADABLE when no ancestor matches",
          sg.resolve_session_pid([], env={}, self_pid=5, command=lambda p: "bash", parent=lambda p: 0)
          == (0, "seat_gen: UNREADABLE no ancestor is the session binary"))
    check("resolve_session_pid: finds ancestor when env is empty and defaults self_pid to os.getpid()",
          sg.resolve_session_pid([], env={}, self_pid=5,
                                 command=lambda p: {2: "antigravity"}.get(p, "x"),
                                 parent=lambda p: {5: 2}.get(p, 0)) == (2, "")
          and sg.resolve_session_pid([], env={}, command=lambda p: "antigravity" if p == os.getpid() else "x",
                                     parent=lambda p: 0) == (os.getpid(), ""))
    with tempfile.TemporaryDirectory() as d_cli:
        r_bad_cli = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock", "--pid", "abc"],
                                   env={"HPO_STATE_DIR": d_cli, "PATH": os.environ.get("PATH", "")},
                                   capture_output=True, text=True)
        check("the CLI lock --pid abc fails closed rc 2 with UNREADABLE on stderr",
              r_bad_cli.returncode == 2 and "UNREADABLE --pid" in r_bad_cli.stderr
              and not (Path(d_cli) / "session.lock").exists())
        r_extra_cli = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock", "--pid", "1", "extra"],
                                     env={"HPO_STATE_DIR": d_cli, "PATH": os.environ.get("PATH", "")},
                                     capture_output=True, text=True)
        check("the CLI lock rejects extra args after --pid with rc 2",
              r_extra_cli.returncode == 2 and not (Path(d_cli) / "session.lock").exists())
        r_flag_cli = subprocess.run([sys.executable, "-I", str(HERE / "seat_gen.py"), "lock", "--bad", "1"],
                                    env={"HPO_STATE_DIR": d_cli, "PATH": os.environ.get("PATH", "")},
                                    capture_output=True, text=True)
        check("the CLI lock rejects unknown flag --bad with rc 2",
              r_flag_cli.returncode == 2 and not (Path(d_cli) / "session.lock").exists())
    par = {5: 4, 4: 3, 3: 2}.get
    check("session_pid: the first ancestor running the session binary, never the shell",
          sg.session_pid(5, lambda p: {2: "claude", 4: "bash"}.get(p, "x"), lambda p: par(p, 0)) == 2)
    check("session_pid: finds antigravity host binary",
          sg.session_pid(5, lambda p: {2: "/opt/antigravity/bin/antigravity --headless", 4: "bash"}.get(p, "x"), lambda p: par(p, 0)) == 2)
    check("session_pid: finds language_server host binary",
          sg.session_pid(5, lambda p: {3: "/opt/antigravity/language_server_linux_x64 --port=1", 4: "sh"}.get(p, "x"), lambda p: par(p, 0)) == 3)
    check("session_pid: finds macOS Antigravity.app host binary",
          sg.session_pid(5, lambda p: {2: "/Applications/Google Antigravity.app/Contents/MacOS/Antigravity --flag", 4: "zsh"}.get(p, "x"), lambda p: par(p, 0)) == 2)
    check("session_pid: finds macOS Antigravity.app helper binary outside Contents/MacOS/",
          sg.session_pid(5, lambda p: {2: "/Applications/Google Antigravity.app/Contents/Resources/app/extensions/antigravity/bin/language_server_macos_arm64 --foo", 4: "zsh"}.get(p, "x"), lambda p: par(p, 0)) == 2
          and sg.session_pid(5, lambda p: {2: "/Applications/Google Antigravity.app/Contents/Frameworks/Google Antigravity Helper.app/Contents/MacOS/Google Antigravity Helper --type=renderer", 4: "zsh"}.get(p, "x"), lambda p: par(p, 0)) == 2)
    check("session_pid null: no ancestor is the session binary", sg.session_pid(5, lambda p: "bash", lambda p: par(p, 0)) is None)
    check("session_pid null: command naming binary only in arguments is ignored",
          sg.session_pid(5, lambda p: {2: "vim /usr/bin/antigravity", 3: "bash -c language_server",
                                       4: "vim /Applications/Google Antigravity.app/Contents/Resources/app/extensions/antigravity/bin/language_server_macos_arm64"}.get(p, "x"), lambda p: par(p, 0)) is None)


#: one site, one mutant, the case that must fail (the comparison, the command match, the lstart parse)
MUTANTS = {
    "gen_ge": ("    if held is not None and held > gen:", "    if held is not None and held >= gen:",
               "check null: the current generation passes"),
    "gen_le": ("    if held is not None and held > gen:", "    if held is not None and held < gen:",
               "check: a lower generation is SUPERSEDED, exit 1"),
    "lock_no_command_match": ("        if held and held != mine and SESSION_RE.search(command(held)):", "        if held and held != mine:",
                              "lock null: a reused pid naming another command is taken over"),
    "lock_own_pid": ("        if held and held != mine and SESSION_RE.search(command(held)):", "        if held and SESSION_RE.search(command(held)):",
                     "lock null: the session's own pid is not a duplicate"),
    "lock_reused_start": ("            if cur_start > 0 and cur_start == held_start:", "            if True:",
                          "lock null: reused holder pid with different start time is taken over even for session binary"),
    "lock_dead_caller": ("    if mine <= 0 or not command(mine) or my_start <= 0:", "    if False:",
                         "lock: dead caller pid fails closed with UNREADABLE"),
    "session_re_antigravity": (
        '    r"(?:^(?:\\S*/)?(?:claude|[Aa]ntigravity(?:-(?:ide|cli|server|agent))?|language_server(?:_[A-Za-z0-9_.-]+)?)(?:\\s|$)"\n'
        '    r"|^/(?:[^\\s/]+/)*(?:Google\\s+)?Antigravity\\.app/Contents/(?:MacOS/\\S+|Frameworks/(?:[^\\n]+/)*MacOS/\\S+|(?:\\S+/)*(?:[Aa]ntigravity(?:-(?:ide|cli|server|agent))?|language_server(?:_[A-Za-z0-9_.-]+)?))(?:\\s|$))"',
        '    r"(?:^|/)claude(?:\\s|$)"',
        "session_pid: finds antigravity host binary"),
    "session_re_macos_helper": (
        '    r"|^/(?:[^\\s/]+/)*(?:Google\\s+)?Antigravity\\.app/Contents/(?:MacOS/\\S+|Frameworks/(?:[^\\n]+/)*MacOS/\\S+|(?:\\S+/)*(?:[Aa]ntigravity(?:-(?:ide|cli|server|agent))?|language_server(?:_[A-Za-z0-9_.-]+)?))(?:\\s|$))"',
        '    r"|^/(?:[^\\s/]+/)*(?:Google\\s+)?Antigravity\\.app/Contents/MacOS/\\S+(?:\\s|$))"',
        "session_pid: finds macOS Antigravity.app helper binary outside Contents/MacOS/"),
    "env_session_pid": ('    elif env.get("HPO_SESSION_PID", ""):', '    elif False:',
                        "the CLI lock honors live HPO_SESSION_PID env override"),
    "lstart_strip": ('    return int(time.mktime(time.strptime(text.strip(), "%a %b %d %H:%M:%S %Y")))',
                     '    return int(time.mktime(time.strptime(text, "%a %b %d %H:%M:%S %Y")))',
                     "parse_lstart: a padded macOS line is its epoch"),
    "lstart_utc": ('    return int(time.mktime(time.strptime(text.strip(), "%a %b %d %H:%M:%S %Y")))',
                   '    return int(time.mktime(time.strptime(text.strip(), "%a %b %d %H:%M:%S %Y"))) + 3600',
                   "parse_lstart: a procps line is its epoch"),
    "session_ppid": ("        if SESSION_RE.search(command(pid)):\n            return pid\n", "        if True:\n            return pid\n",
                     "session_pid: the first ancestor running the session binary, never the shell"),
}
