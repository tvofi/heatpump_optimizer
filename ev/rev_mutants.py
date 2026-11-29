"""Reviewer's own mutants of tests/case_select.py at the PR head; each run against --self-test, file restored."""
import subprocess, sys
from pathlib import Path
F = Path(sys.argv[1]) / "tests/case_select.py"
M = [
 ("FULL path swallows the exit status", 'return run(script, None, note=p["reason"])', 'run(script, None, note=p["reason"]); return 0'),
 ("scoped path swallows the exit status", 'return run(script, set(p["rules"]), note=note)', 'run(script, set(p["rules"]), note=note); return 0'),
 ("scoped path runs every span", 'return run(script, set(p["rules"]), note=note)', 'return run(script, None, note=note)'),
 ("scoped path drops one span", 'return run(script, set(p["rules"]), note=note)', 'return run(script, set(sorted(p["rules"])[1:]), note=note)'),
 ("CLI ignores HPO_CASE_SEED", 'seed = opt("--seed", os.environ.get(SEED_ENV))', 'seed = opt("--seed", None)'),
 ("CLI --sample runs whole", 'return sampled(argv[1], seed, base, files)', 'return run(argv[1], None)'),
 ("sampled ignores fraction", "p = plan(script, files if files is not None else closure.changed_files(base), seed, fraction,", "p = plan(script, files if files is not None else closure.changed_files(base), seed, FRACTION,"),
]
orig = F.read_text()
for name, a, b in M:
    n = orig.count(a)
    if n != 1:
        print(f"REFUSED {name}: site found {n} times"); continue
    F.write_text(orig.replace(a, b))
    try:
        r = subprocess.run([sys.executable, str(F), "--self-test"], capture_output=True, text=True, cwd=F.parent.parent, timeout=200)
        fails = [l.strip() for l in r.stdout.splitlines() if "FAIL" in l][:3]
        print(("KILLED  " if r.returncode else "SURVIVED"), name, f"rc={r.returncode}", fails)
    finally:
        F.write_text(orig)
