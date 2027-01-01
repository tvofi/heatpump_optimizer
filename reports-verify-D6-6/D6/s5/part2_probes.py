#!/usr/bin/env python3
"""metric: four host-tool facts dev/programme/HANDOVER.md states, each tried (1 = it behaves as stated)
command: python3 dev/audit/rounds/round13/D6/s5/part2_probes.py [--case git_shared|pgrep_self]
expected: stash_shared=1 config_shared=1 refs_shared=1 pgrep_self=1, exact
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
machine: cloud container, 4 cores, linux x86_64
Throwaway repositories under a temp root; no measured repository is touched."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, subprocess, tempfile, time
from pathlib import Path


def sh(*a, cwd=None, **k):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True, **k)


def git_shared(tmp):
    e = dict(os.environ, GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null", GIT_AUTHOR_NAME="a", GIT_AUTHOR_EMAIL="a@x", GIT_COMMITTER_NAME="a", GIT_COMMITTER_EMAIL="a@x")
    a, b = tmp / "a", tmp / "b"
    g = lambda d, *x: sh("git", *x, cwd=d, env=e).stdout.strip()
    sh("git", "init", "-q", str(a), env=e); (a / "f").write_text("1"); g(a, "add", "f"); g(a, "commit", "-qm", "1")
    g(a, "worktree", "add", "-q", str(b), "-b", "other"); (a / "f").write_text("work of a"); g(a, "stash")
    g(b, "stash", "pop"); print(f"RESULT stash_shared={int((b / 'f').read_text() == 'work of a' and not g(a, 'stash', 'list'))} bool")
    g(b, "config", "probe.key", "v"); g(b, "branch", "made-in-b")
    print(f"RESULT config_shared={int(g(a, 'config', 'probe.key') == 'v')} bool")
    print(f"RESULT refs_shared={int('made-in-b' in g(a, 'branch', '--list', 'made-in-b'))} bool")


def pgrep_self(tmp):
    r = sh("bash", "-c", f"pgrep -f zzq{os.getpid()}; true")
    print(f"RESULT pgrep_self={int(bool(r.stdout.strip()))} bool")


ap = argparse.ArgumentParser(); ap.add_argument("--case"); a = ap.parse_args()
for f in (git_shared, pgrep_self):
    if a.case in (None, f.__name__):
        with tempfile.TemporaryDirectory() as t: f(Path(t))
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")), "0"))
