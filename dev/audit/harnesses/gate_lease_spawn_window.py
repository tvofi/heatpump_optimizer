#!/usr/bin/env python3
"""How often the gate-lease hardening check fails, alone and beside CPU load.

    python3 -I dev/audit/harnesses/gate_lease_spawn_window.py [--tree DIR] [--runs N] [--load K] [--groups]

Runs `tests/entities.py`'s `_gl_lease_hardening` from the tree at DIR (default:
this checkout), N times (default 30), beside K busy-loop processes (default 32;
0 for none), the load the mutation drain's baseline puts beside it. The
function is compiled from that tree's own entities.py, so a tree from
`git archive <sha>` measures that SHA's check against that SHA's gate_lock.py.

  RUN <i> <ok> <detail>      the check's own detail line, per run
  RESULT fails=<k>/<N>       runs whose check read false

`--groups` measures run_group itself instead, with the SIGTERM sent from outside
once the grandchild's pid is written (the base check's timing): per run the
grandchild's ps state 5 s after the wrapper exits, and
  RESULT leaked=<k>/<N>      grandchildren still alive then: the group was never signalled

Measured on a 4-CPU container, --load 32: at 924c213a2d the check read
fails=4/30 (--runs 30), every failure grandchild_alive=True, and --groups read
leaked=5/25 (--runs 25); at the fixed head fails=0/30.

Perturbation: the check at the fix's head run against 924c213a2d's
tests/gate_lock.py (copy the head's tests/entities.py into a `git archive
924c213a2d` tree) reads fails=N/N with --load 0, every failure
spawn_window_grandchild_alive=True; with the fix's head tree it reads 0/N.
"""
from __future__ import annotations

import argparse
import ast
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SPIN = "while True: pass"


def _check(tree: Path):
    """The tree's own _gl_lease_hardening, bound to the globals entities.py gives it."""
    sys.path.insert(0, str(tree / "tests"))
    os.chdir(tree)
    import closure  # noqa: PLC0415
    import gate_lock  # noqa: PLC0415
    mod = ast.parse((tree / "tests/entities.py").read_text())
    fn = next(x for x in mod.body
              if isinstance(x, ast.FunctionDef) and x.name == "_gl_lease_hardening")
    scope = {"_os": os, "_time": time, "_subprocess": subprocess, "_tempfile": tempfile,
             "_closure": closure, "_gate_lock": gate_lock, "sys": sys, "Path": Path}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "entities.py", "exec"), scope)
    return scope["_gl_lease_hardening"]


def _groups(tree: Path, runs: int) -> int:
    env = {**os.environ, "PYTHONPATH": str(tree / "tests")}
    leaked = 0
    for i in range(runs):
        with tempfile.TemporaryDirectory() as td:
            pidf = Path(td) / "pid"
            wrapper = subprocess.Popen([sys.executable, "-c",
                "import signal, sys; import gate_lock as g\n"
                "signal.signal(signal.SIGTERM, lambda n, f: sys.exit(143))\n"
                "g.run_group(['bash', '-c', 'sleep 60 & echo $! > ' + sys.argv[1] + '; wait'])\n",
                str(pidf)], env=env, stderr=subprocess.DEVNULL)
            deadline = time.monotonic() + 60
            while not (pidf.exists() and pidf.read_text().strip()) and time.monotonic() < deadline:
                time.sleep(0.05)
            wrapper.send_signal(signal.SIGTERM)
            rc = wrapper.wait(timeout=90)
            time.sleep(5)
            pid = int(pidf.read_text())
            state = subprocess.run(["ps", "-o", "stat=", "-p", str(pid)], capture_output=True,
                                   text=True).stdout.strip()[:1]
            alive = state not in ("", "Z")
            leaked += alive
            print(f"GROUP {i} wrapper_rc={rc} grandchild_state_after_5s={state!r} leaked={alive}",
                  flush=True)
            if alive:
                os.kill(pid, signal.SIGKILL)
    return leaked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", type=Path, default=Path(__file__).resolve().parents[3])
    ap.add_argument("--runs", type=int, default=30)
    ap.add_argument("--load", type=int, default=32)
    ap.add_argument("--groups", action="store_true")
    args = ap.parse_args()
    tree = args.tree.resolve()
    spinners = [subprocess.Popen([sys.executable, "-c", SPIN]) for _ in range(args.load)]
    try:
        if args.groups:
            print(f"RESULT leaked={_groups(tree, args.runs)}/{args.runs}")
            return 0
        check, fails = _check(tree), 0
        for i in range(args.runs):
            ok, detail = check()
            fails += not ok
            print(f"RUN {i} {ok} {detail}", flush=True)
        print(f"RESULT fails={fails}/{args.runs}")
        return 0
    finally:
        for spinner in spinners:
            spinner.kill()
            spinner.wait()


if __name__ == "__main__":
    sys.exit(main())
