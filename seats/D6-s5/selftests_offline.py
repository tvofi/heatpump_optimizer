#!/usr/bin/env python3
"""metric: documented instruments with a --self-test for which offline_spy.py counts a network or remote_git attempt
command: python3 dev/audit/rounds/round13/D6/s5/selftests_offline.py --out <results.tsv> [--jobs 3]
expected (--tree a checkout of the baseline commit): as committed in SELFTESTS.tsv, exact on the two counts; a file already in --out is skipped, so a lost run resumes
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, linux x86_64
Drives tools/audit/seat/offline_spy.py (the gate's own instrument) on each script an instruments/*.md page documents."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import argparse, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ROOT = Path(__file__).resolve().parents[6]
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--jobs", type=int, default=3); ap.add_argument("--tree", default=str(ROOT), help="a git checkout of the baseline: several self-tests need one"); a = ap.parse_args(); ROOT = Path(a.tree).resolve()
names = {p.name[:-3] for p in (ROOT / "tools/audit/seat/instruments").glob("*.md")}
files = sorted(p.relative_to(ROOT).as_posix() for d in ("tools", ".claude/workflows", "tests") for p in (ROOT / d).rglob("*")
               if p.is_file() and p.name in names and p.suffix in (".py", ".sh") and "--self-test" in p.read_text(errors="ignore"))
out = Path(a.out); done = {l.split("\t")[0] for l in out.read_text().splitlines()} if out.exists() else set(); lock = threading.Lock()
print(f"RESULT candidates={len(files)} files", flush=True)
def one(f):
    t = time.time(); p = subprocess.run([sys.executable, "-I", "tools/audit/seat/offline_spy.py", f], cwd=ROOT, capture_output=True, text=True)
    both = p.stdout + p.stderr; m = re.findall(r"offline_spy: \S+ rc=.*", both)
    txt = " ".join((m[0] if m else "NO COUNT LINE: " + both[-300:]).split())
    with lock:
        with out.open("a") as fp: fp.write(f"{f}\t{p.returncode}\t{time.time()-t:.1f}\t{txt}\n")
        print(f, p.returncode, f"{time.time()-t:.1f}s", txt[:160], flush=True)
with ThreadPoolExecutor(a.jobs) as ex: list(ex.map(one, [f for f in files if f not in done]))
rows = [l.split("\t") for l in out.read_text().splitlines()]
print(f"RESULT run={len(rows)} files"); print(f"RESULT refused={sum(r[1] != '0' for r in rows)} files")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
