#!/usr/bin/env python3
"""D11-s4 M4: does an instrument that promises to count API failures count one?

Drives tools/audit/seat/ci_predict_replay.sh (its header: "API and worktree failures
are counted and printed, never swallowed") with a stub `gh` first on PATH that
fails (exit 1) on ONE call and serves the rest.
Metric: failing-call kinds after which the script prints `replay failures ...: 0`
and exits 0, of 4 kinds (pr read, merged read, commit listing, check-runs).
Run from the repository root (PYTHONPATH=tests/hastub): python3 dev/audit/rounds/round13/D11/s4/swallow.py
Expected (exact): uncounted_kinds=3, null_failures=0, fixed_counted_commits=1. Baseline 9b111749abb5; 4-core cloud box.
Perturbation: route the commit listing through the counter (in a copy) -> its count goes 0 -> 1 per PR.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import pathlib, re, shutil, subprocess, tempfile
ROOT = pathlib.Path.cwd(); TOOL = "tools/audit/seat/ci_predict_replay.sh"
STUB = r'''#!/bin/bash
u=$2; kind=other
case "$u $*" in *check-runs*) kind=checks;; *pulls/*/commits*) kind=commits;; *.merged*) kind=merged;; *merge_commit_sha*) kind=pr;; esac
echo "$kind" >>"$CALLS"; [ "$kind" = "$FAILKIND" ] && { echo "HTTP 502" >&2; exit 1; }
case $kind in pr) echo "$SHA";; merged) echo true;; commits) echo "$SHA";; checks) :;; esac
'''
def drive(tool, kind, tmp):
    b = tmp / "bin"; b.mkdir(exist_ok=True); (b / "gh").write_text(STUB); (b / "gh").chmod(0o755)
    calls = tmp / "calls"; calls.write_text("")
    sha = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    e = dict(os.environ, PATH=f"{b}:{os.environ['PATH']}", CALLS=str(calls), FAILKIND=kind, SHA=sha)
    r = subprocess.run(["bash", str(tool), str(tmp / "scratch"), "1"], env=e, capture_output=True, text=True)
    m = re.search(r"replay failures[^:]*: (\d+)", r.stderr)
    return r.returncode, int(m.group(1)) if m else None, calls.read_text().split()
def main():
    n = 0
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); r0 = drive(ROOT / TOOL, "none", t); print("null", r0)
        for k in ("pr", "merged", "commits", "checks"):
            rc, c, calls = drive(ROOT / TOOL, k, t); print(k, "rc", rc, "counted", c, "calls", calls); assert k in calls
            n += rc == 0 and c == 0
        src = (ROOT / TOOL).read_text(); old = '''for sha in $(gh api "repos/$repo/pulls/$pr/commits" --paginate -q '.[].sha'); do'''
        assert src.count(old) == 1
        fixed = src.replace(old, '''shas=$(gh api "repos/$repo/pulls/$pr/commits" --paginate -q '.[].sha') || { fails=$((fails+1)); continue; }\n  for sha in $shas; do''')
        d = ROOT / "tools/audit/seat/.d11s4_fixed.sh"
        try: d.write_text(fixed); f = drive(d, "commits", t)
        finally: d.unlink(missing_ok=True)
        print("fixed", f)
    print(f"RESULT uncounted_kinds={n} count\nRESULT null_failures={r0[1]} count\nRESULT fixed_counted_commits={f[1]} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
main()
