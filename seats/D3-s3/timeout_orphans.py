#!/usr/bin/env python3
"""tests/mutation_table.py:run_script leaves a timed-out driver's own children running.
Metric: child processes of the timed-out driver still alive 1 s after run_script returned timed_out=True (count, of 3 children spawned).
Key: the delivered value, pids alive in /proc, never an argument of the call.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/timeout_orphans.py [--perturb]
Expected: RESULT orphans=3 (exact); --perturb (the same call with subprocess.run's child killed by process group on timeout) 0.
Null control: the same driver finishing inside its timeout leaves 0. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import signal, subprocess, sys, tempfile, time
from pathlib import Path
from unittest import mock
sys.path.insert(0, "tests")
import mutation_table as mt
tmp = Path(tempfile.mkdtemp(prefix="orphans-"))
def swapins(): return int(next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")))
SWAP0 = swapins()
def alive(p):
    try: return open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError: return False
def drive(hang):
    note = tmp / f"pids{hang}"
    (tmp / "driver.py").write_text("import subprocess,sys,time\n"
        "ps=[subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) for _ in range(3)]\n"
        f"open({str(note)!r},'w').write(' '.join(str(p.pid) for p in ps))\n"
        + ("time.sleep(60)\n" if hang else "[(p.kill(),p.wait()) for p in ps]\n"))
    r = mt.run_script("driver.py", tmp, 3)
    time.sleep(1); pids = [int(x) for x in note.read_text().split()]; n = sum(map(alive, pids))
    for p in pids:
        if alive(p): os.kill(p, signal.SIGKILL)
    return r.timed_out, n
def grouped(cmd, timeout=None, capture_output=False, **k):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True, **k)
    try: o, e = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.communicate(); raise
    return subprocess.CompletedProcess(cmd, p.returncode, o, e)
t, n = drive(False); print(f"RESULT null_orphans={n} processes (timed_out={t})")
if "--perturb" in sys.argv:
    with mock.patch.object(mt.subprocess, "run", grouped): t, n = drive(True)
else: t, n = drive(True)
print(f"RESULT orphans={n} processes (timed_out={t})\nRESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins() - SWAP0}")
