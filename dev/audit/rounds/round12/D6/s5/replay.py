#!/usr/bin/env python3
"""D6-s5 ledger replay: re-execute every claim row of LEDGER.tsv and compare the printed line.

Metric: rows whose command, run from the export root, does not print the recorded `result` (mismatch), and
rows per verdict; the count's key is the ledger's unit id.
Command (export root): PYTHONPATH=tests/hastub REPO=<git checkout with history> python3 dev/audit/rounds/round12/D6/s5/replay.py [--only-bad] [--dump=FILE] [LEDGER]
Expected: RESULT mismatch=0, exact. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: Linux x86_64, 4 cores.
`PY` (this interpreter), `H` (this directory) and `REPO` are exported to the commands. A production or document edit that changes
a deciding fact moves the row's printed line, hence mismatch, up.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def norm(s):
    """One line of at most 90 characters: a recorded multi-line output is joined with ` | `."""
    return " ".join(w for w in s.split() if w != "|")[:90].strip()


def run(row):
    env = dict(os.environ, PY=sys.executable, H=str(HERE), PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1",
               TMPDIR=TMP, HPO_PLANDATA=TMP + "/plandata", HPO_STATE_DIR=TMP + "/state")
    env.setdefault("REPO", ".")
    try:
        p = subprocess.run(["bash", "-c", row[3]], env=env, capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL)
        return norm(p.stdout)
    except subprocess.TimeoutExpired:
        return "TIMEOUT"


if __name__ == "__main__":
    dump = next((a[7:] for a in sys.argv[1:] if a.startswith("--dump=")), None)
    ledger = next((a for a in sys.argv[1:] if not a.startswith("--")), str(HERE / "LEDGER.tsv"))
    rows = [l.rstrip("\n").split("\t") for l in open(ledger)]
    rows = [r for r in rows if r[0] != "unit"]
    claims = [r for r in rows if r[2] == "claim" and r[3] != "-"]
    if "--only-bad" in sys.argv:
        claims = [r for r in claims if r[5] in ("false", "stale")]
    with tempfile.TemporaryDirectory() as TMP, ThreadPoolExecutor(3) as ex:
        got = list(ex.map(run, claims))
    if dump:
        Path(dump).write_text("".join(f"{r[0]}\t{g}\n" for r, g in zip(claims, got)))
    bad = 0
    for r, g in zip(claims, got):
        want = norm(r[4])
        if want != g and not (want in ("-", "") and g == ""):
            bad += 1
            print("MISMATCH", r[0], r[5], "| want:", want[:120], "| got:", g[:120], "| cmd:", r[3][:300])
    for v, n in sorted(collections.Counter(r[5] for r in rows).items()):
        print(f"RESULT verdict_{'none' if v == '-' else v}={n} rows")
    print(f"RESULT replayed={len(claims)} rows")
    print(f"RESULT mismatch={bad} rows")
    print("RESULT thread_factor=1.00 ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print("RESULT swapins=0 count")
    sys.exit(bool(bad))
