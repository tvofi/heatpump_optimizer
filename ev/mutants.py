"""Reviewer's hand-made mutants of round_metrics.py, each run against every self-test case in its own worktree.
Usage: mutants.py <checkout at the head> <scratch dir>"""
import subprocess, sys
from pathlib import Path
wt, tmp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
f = "tools/audit/seat/round_metrics.py"
t = (wt / f).read_text()
M = {
 "inert": ("# ------------------------------------------------------------------ coverage", "# ---- coverage"),
 "report line reverted": (" + (coverage_lines(rnd) if k == 0 else [])", ""),
 "any for all": ("bool(named) and all(", "bool(named) and any("),
 "closure at the sweep": ('show_json(repo, base, "tests/closures.json")', 'show_json(repo, sweep, "tests/closures.json")'),
 "last row for fullest": ("rows[step][seat] = max(old, (ex + more, un, more), key=lambda v: v[0] / v[1] if v[1] else 0)", "rows[step][seat] = (ex + more, un, more)"),
 "candidate fix": ('named = [paths[t] for t in re.findall(r"[\\w./@+-]+", item) if t in paths]',
                   'named = [paths[t] for w in re.findall(r"[\\w./@+-]+", item) if (t := w.removeprefix("./").rstrip(".")) in paths]'),
}
drv = '''
import sys; sys.path[:0] = ["tools/audit/seat", "tests", "tools/ci"]
from pathlib import Path
import round_metrics as m, round_metrics_selftest as s
r = s.cases(m, Path("tests").resolve()); print(len(r), "cases, failed:", [k for k, v in r.items() if not v])
'''
for i, (k, (a, b)) in enumerate(M.items()):
    assert t.count(a) == 1, k
    d = str(tmp / f"mutant-{i}")
    subprocess.run(["git", "-C", str(wt), "worktree", "add", "-q", "--detach", d, "HEAD"], check=True)
    (Path(d) / f).write_text(t.replace(a, b))
    p = subprocess.run([sys.executable, "-c", drv], cwd=d, capture_output=True, text=True)
    subprocess.run(["git", "-C", str(wt), "worktree", "remove", "--force", d], check=True)
    print(k, "=>", p.stdout.strip() or p.stderr[-300:], flush=True)
