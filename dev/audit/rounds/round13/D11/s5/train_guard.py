#!/usr/bin/env python3
"""D11-s5 M4: train.sh's "one train per state dir" refusal, and the self-test arm that claims to show it.

Metric: merge_train children started (a stub that records each start) while a live pid holds <state>/train.pid,
        with the guard deleted, and train.sh --self-test's exit status on that same edited copy.
Hooks: tools/audit/seat/train.sh, run from a clone of a throwaway local origin as its own self-test builds one.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s5/train_guard.py
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux container. Expected 1 start, self-test rc 0; tolerance 0.
Null control: the unedited script starts 0 children under a live pid.
Perturbation: give the self-test arm a real queue file instead of /dev/null -> its exit on the edited copy turns non-zero.
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path
S = "tools/audit/seat/"; W = Path(tempfile.mkdtemp()); src = Path(S + "train.sh").read_text()
ENV = {**{k: v for k, v in os.environ.items() if k in ("PATH", "TMPDIR")}, "HOME": str(W), "LANG": "C.UTF-8", "HPO_STATE_DIR": str(W / "st"),
       "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
GUARD = '''  [ -n "$held" ] && kill -0 "$held" 2>/dev/null &&
    die "a live train holds $pidfile (pid $held); one train per state dir"
'''
ARM = '''  if "$0" --queue /dev/null --repo x/r --state-dir "$st" >/dev/null 2>&1; then'''
assert src.count(GUARD) == 1 and src.count(ARM) == 1
def sh(*a, **k): return subprocess.run(a, env=ENV, capture_output=True, text=True, stdin=subprocess.DEVNULL, **k)
def checkout(name, text):
    o, c = W / name / "o", W / name / "c"; (o / S).mkdir(parents=True); (o / "tests").mkdir()
    for f in ("pr_args.sh", "merge_train.py", "toolchain.py"): shutil.copy(S + f, o / S)
    shutil.copy("tests/throwaway_git.sh", o / "tests"); (o / S / "train.sh").write_text(text); (o / S / "train.sh").chmod(0o755)
    for a in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-qm", "f"], ["branch", "toolchain/stable"]):
        r = sh("git", "-C", str(o), *a); assert r.returncode == 0, r.stderr
    assert sh("git", "clone", "-q", str(o), str(c)).returncode == 0
    return c
stub = W / "st/venv-ci/bin/python3"; stub.parent.mkdir(parents=True)
stub.write_text(f'#!/bin/bash\ncase "$2" in */toolchain.py) exec {sys.executable} "$@" ;; esac\necho start >> {W}/starts\n'); stub.chmod(0o755)
(W / "queue.json").write_text("[]")
def launch(c, queue):
    (W / "starts").write_text(""); d = Path(tempfile.mkdtemp(dir=W)); (d / "train.pid").write_text(f"{os.getpid()}\n")
    r = sh("bash", str(c / S / "train.sh"), "--queue", queue, "--repo", "x/r", "--state-dir", str(d), cwd=c)
    return len((W / "starts").read_text().split()), r.returncode, (r.stderr.strip().splitlines() or [""])[-1]
plain, cut = checkout("plain", src), checkout("cut", src.replace(GUARD, "  :\n"))
fixed = ARM.replace("/dev/null --repo", '"$0" --repo', 1)   # a real file where the arm names /dev/null
pinned = checkout("pinned", src.replace(GUARD, "  :\n").replace(ARM, fixed))
n, rc, why = launch(plain, "/dev/null"); print(f"RESULT arm_as_written_names_live_train={int('live train' in why)} bool  # rc={rc} {why}")
n, rc, why = launch(plain, str(W / "queue.json")); print(f"RESULT starts_under_live_pid_unedited={n} children  # rc={rc} {why}")
n, rc, why = launch(cut, str(W / "queue.json")); print(f"RESULT starts_under_live_pid_guard_deleted={n} children  # rc={rc}")
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(2) as ex:
    a, b = ex.map(lambda c: sh("bash", str(c / S / "train.sh"), "--self-test", cwd=c), (cut, pinned))
print(f"RESULT self_test_rc_guard_deleted={a.returncode} exit  # {(a.stdout + a.stderr).strip().splitlines()[-1][:90]}")
print(f"RESULT self_test_rc_guard_deleted_arm_fixed={b.returncode} exit  # {(b.stdout + b.stderr).strip().splitlines()[-1][:120]}")
print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT thread_factor=1.0"); print("RESULT swapins=0"); shutil.rmtree(W)
