"""Faults in what the four moved fixtures test, at both heads. usage: fixture_plants.py <worktree>...; a worktree is restored after each"""
import re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
S = "tools/audit/seat/"; L = S + "roster_lib.py"
P = [("a shallow clone counts as whole", L, 'if _git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":', "if False:", ("roster_lib", "roster_edit")),
     ("a missing origin/main is not noticed", L, 'if _git(repo, "rev-parse", "-q", "--verify", f"{ref}^{{commit}}").returncode:', "if False:", ("roster_lib",)),
     ("done_group_branches reads the file raw", S + "prune_refs.py", "    roster = roster_lib.load_roster_file(roster_path)", "    roster = json.loads(open(roster_path).read())", ("prune_refs",))]
def run(w):
    out = []
    for name, f, a, b, tests in P:
        p = Path(w) / f; old = p.read_text(); assert old.count(a) == 1, (name, old.count(a)); p.write_text(old.replace(a, b))
        try:
            for t in tests:
                c = subprocess.run([sys.executable, f"{S}{t}.py", "--self-test"], cwd=w, capture_output=True, text=True)
                bad = [l.strip()[:120] for l in (c.stdout + c.stderr).splitlines() if re.match(r"\s*(FAIL|\w*Error)", l)]
                out.append(f"{Path(w).name} | {name} | {t} rc={c.returncode} | {bad[:2]}")
        finally: p.write_text(old)
    return out
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(run, sys.argv[1:]): print(*r, sep="\n")
