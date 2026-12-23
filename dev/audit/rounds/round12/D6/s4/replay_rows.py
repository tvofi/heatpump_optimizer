"""D6-s4: re-run every English row's command and compare its output with the recorded result.

Metric: rows whose recorded result is not the start of the command's whitespace-collapsed output. Reads rows/en*.out.
Command (export root): PYTHONPATH=tests/hastub $PY dev/audit/rounds/round12/D6/s4/replay_rows.py
Expected: replay_mismatch=0 of the claim rows, exact. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
"""
import os
import pathlib
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path("dev/audit/rounds/round12/D6/s4")
rows = [l.split("\t") for n in range(1, 7) for l in (HERE / f"rows/en{n}.out").read_text().splitlines()]
claims = [r for r in rows if r[1] == "claim"]
env = {**os.environ, "PY": sys.executable, "PYTHONPATH": "tests/hastub", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}
# The probes' own output is one run each, not one per row.
cache = {}


def squash(text):
    return " ".join(text.split())


def run(cmd):
    return subprocess.run(["bash", "-c", cmd], env=env, capture_output=True, text=True, timeout=200)


def one(row):
    p = run(row[2])
    got = squash(p.stdout + p.stderr)
    want = squash(row[3])
    return row[0], got.startswith(want) or squash(p.stdout).startswith(want), want, got


probe = re.compile(r"^(.*probes/en\d\.\w+) \| grep (?:-\w+ )?'([^']*)'")
heads = sorted({m[1] for r in claims if (m := probe.match(r[2]))})
with ThreadPoolExecutor(4) as pool:
    for head, p in zip(heads, pool.map(run, heads)):
        cache[head] = p.stdout
    todo, bad = [], []
    for r in claims:
        m = probe.match(r[2])
        if m:
            got = squash("\n".join(l for l in cache[m[1]].splitlines() if re.search(m[2], l)))
            if not got.startswith(squash(r[3])):
                bad.append((r[0], squash(r[3]), got))
        else:
            todo.append(r)
    bad += [(k, w, g) for k, ok, w, g in pool.map(one, todo) if not ok]
for k, w, g in bad:
    print(f"MISMATCH {k}\n   want {w[:150]}\n   got  {g[:150]}")
print(f"RESULT claim_rows={len(claims)} count")
print(f"RESULT replay_mismatch={len(bad)} count")
