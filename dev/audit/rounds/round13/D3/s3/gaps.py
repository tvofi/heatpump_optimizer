#!/usr/bin/env python3
"""Which real gate scripts go red when one production line is mutated on disk.
Metric: red_scripts = scripts whose run is red and names more failed checks than the same script on the unmutated tree
(tests/mutation_table.py:killed, the ledger's own rule); key: the scripts' delivered verdicts.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/gaps.py <file.py:line[:KIND]> <script,...> [more sites]
Each site is driven alone, in a private worktree of HEAD. Hooks: the production line named; that edit IS the perturbation.
Positive control: name a site the scripts do kill and red_scripts is >=1; null control: each script's unmutated run.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, Python 3.14. Counts only; exact."""
import os, sys, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "tests")
import mutation_table as mt
PK = "custom_components/heatpump_optimizer/"; scripts = sys.argv[2].split(","); want = [sys.argv[1], *sys.argv[3:]]
inv = mt.inventory([Path(PK + f).resolve() for f in sorted({w.split(":")[0] for w in want})]); sites = []
for w in want:
    f, ln, *k = w.split(":"); sites.append((w, next(m for m in inv if m["file"].endswith("/" + f) and m["line"] == int(ln) and (not k or m["kind"] == k[0]))))
tmp = tempfile.mkdtemp(prefix="gaps-"); git = lambda *a: subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout  # noqa: E731
def tree(name, m=None):
    d = Path(tmp) / name; git("worktree", "add", "--detach", "--quiet", str(d), "HEAD")
    for f in git("ls-files", "-z", "--deleted").split("\0"):
        if f: (d / f).unlink(missing_ok=True)
    if m:
        L = (d / m["file"]).read_text().splitlines(); assert L[m["line"] - 1] == m["old"]; L[m["line"] - 1] = m["new"]
        (d / m["file"]).write_text("\n".join(L) + "\n")
    return d
def drive(d): return {s: mt.run_script(s, d, 5400) for s in scripts}
dirs = [tree("null")] + [tree(f"m{i}", m) for i, (_, m) in enumerate(sites)]
with ThreadPoolExecutor(2) as ex: runs = list(ex.map(drive, dirs))
for d in dirs: git("worktree", "remove", "--force", str(d))
base = runs[0]; print("null", {s: (r.rc, r.failed) for s, r in base.items()})
for (w, m), rs in zip(sites, runs[1:]):
    red = [s for s in scripts if mt.killed(s, rs[s], base[s])]
    print(w, m["old"].strip(), "=>", m["new"].strip(), "| red:", red); print(f"RESULT red_scripts[{w}]={len(red)} scripts")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
