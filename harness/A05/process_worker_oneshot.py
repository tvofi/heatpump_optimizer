#!/usr/bin/env python3
"""A05 D5 harness: process_worker.py's docstring says "One-shot interpreter"; count replies one worker gives.

Run from the tree root: python3 <this> --root .
Key: replies read back from ONE spawned process_worker.py process for N=3 picklable jobs written
before stdin closes. A one-shot interpreter answers 1; the module docstring's claim is contradicted
when replies > 1 while the docstring still opens with "One-shot".
Null control: a job that raises comes back with status "err" (the "rehydrate in the parent" comment).
"""
import argparse, operator, os, pickle, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
script = os.path.join(root, "custom_components/heatpump_optimizer/process_worker.py")
doc = open(script, encoding="utf-8").read().split('"""')[1]
jobs = [(operator.add, (1, 2)), (operator.mul, (3, 4)), (operator.truediv, (1, 0))]
p = subprocess.Popen([sys.executable, "-B", "-u", script], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     env={**os.environ, "OMP_NUM_THREADS": "1"})
for job in jobs:
    p.stdin.write(pickle.dumps(job))
p.stdin.close()
replies = []
while True:
    try:
        replies.append(pickle.load(p.stdout))
    except EOFError:
        break
p.wait(timeout=60)
one_shot = int(doc.lstrip().lower().startswith("one-shot"))
print(f"RESULT replies_per_worker={len(replies)}")
print(f"RESULT docstring_says_one_shot={one_shot}")
print(f"RESULT contradiction={int(one_shot and len(replies) > 1)}")
print(f"RESULT null_error_job_status_err={int(len(replies) == 3 and replies[2][0] == 'err')}")
