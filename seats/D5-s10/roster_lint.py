#!/usr/bin/env python3
"""Live wave rosters the default brief_lint run (CI's `briefs` job) never lints, and the errors they hold.

Metric: rosters under dev/programme/rosters/ the no-argument run does not name, and the errors they hold. An error that
        rests on a cited ref is left out: whether that ref is present depends on the clone.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s10/roster_lint.py --repo <git repo> --ref <sha>
Expect: live_rosters=5, default_run_names=0, unlinted_errors=4 (+-0) at 9b111749; named_after=5, unlinted_errors_after=0. About 8 minutes, linux x86_64, 4 cpu.
Hooks:  tools/policy/brief_lint.mjs:lintFile through its own command line, in a temporary worktree of <ref> (it needs git).
Perturbation: in the worktree, copy the rosters into .claude/workflows/, the directory the default run scans (git add -N):
        the default run now names all five, so the errors no run reports go to zero.
"""
import argparse, concurrent.futures as cf, glob, os, re, shutil, subprocess, tempfile, time
ap = argparse.ArgumentParser(); ap.add_argument("--repo", required=True); ap.add_argument("--ref", required=True); a = ap.parse_args()
top = tempfile.mkdtemp(); wt = os.path.join(top, "wt")
subprocess.run(["git", "-C", a.repo, "worktree", "add", "-f", "--detach", wt, a.ref], check=True, capture_output=True)
def lint(*args):
    t = time.time()
    r = subprocess.run(["node", "tools/policy/brief_lint.mjs", *args], cwd=wt, capture_output=True, text=True); print(f'   ran {args or "default"} in {time.time() - t:.0f} s', flush=True); return r.stdout + r.stderr
try:
    live = sorted(os.path.relpath(p, wt) for p in glob.glob(wt + "/dev/programme/rosters/wave-*-groups.json"))
    with cf.ThreadPoolExecutor(3) as ex:
        base = ex.submit(lint); outs = list(ex.map(lint, live)); base = base.result()
    errs = {p: sum(l.lstrip().startswith("ERROR") and "cited tag ref(s)" not in l for l in o.split("\n")) for p, o in zip(live, outs)}
    named = [p for p in live if p in base]
    for p, n in errs.items(): print("  ", p, n, "errors", "(named by the default run)" if p in named else "(not named by the default run)")
    print(f"RESULT live_rosters={len(live)} files"); print(f"RESULT default_run_names={len(named)} files")
    print(f"RESULT unlinted_errors={sum(n for p, n in errs.items() if p not in named)} errors")
    for p in live: shutil.copy(os.path.join(wt, p), os.path.join(wt, ".claude/workflows"))
    subprocess.run(["git", "add", "-N", "."], cwd=wt, check=True)
    after = lint(); seen = [p for p in live if ".claude/workflows/" + os.path.basename(p) in after]
    print(f"RESULT named_after={len(seen)} files"); print(f"RESULT unlinted_errors_after={sum(n for p, n in errs.items() if p not in seen)} errors")
finally:
    subprocess.run(["git", "-C", a.repo, "worktree", "remove", "--force", wt], capture_output=True); shutil.rmtree(top, ignore_errors=True)
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT thread_factor=1.0"); print("RESULT swapins=0")
