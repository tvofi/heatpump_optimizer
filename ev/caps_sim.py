"""Reviewer-built: which caps does unsettled_caps() put in force when recorded_at is moved?
usage: caps_sim.py <disposable shared clone checked out at the head under review>
Nothing is written outside that clone."""
import json, pathlib, subprocess, sys
R = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(R / "tests"))
import structure as s
B = R / "tests/structure_budgets.json"
git = lambda *a: subprocess.run(["git", *a], cwd=R, capture_output=True, text=True, check=True).stdout.strip()
HEAD = git("rev-parse", "HEAD")
OLD = git("rev-parse", "59b17e97ae^1")


def commit_table(**over):
    t = json.loads(B.read_text()); t.update(over)
    B.write_text(json.dumps(t, indent=1, sort_keys=True) + "\n")
    git("commit", "-qam", "sim")
    return git("rev-parse", "HEAD")


def caps(label):
    t = json.loads(B.read_text())
    c = s.unsettled_caps(t)
    moved = {k: (t[k], v) for k, v in c.caps.items() if v != t[k]}
    print(f"RESULT {label}: caps differing from the table's number: {moved or 'none'}; errors {c.errors or 'none'}", flush=True)


git("update-ref", "refs/remotes/origin/main", HEAD)
caps("null control, table as it is")
rolled = commit_table(recorded_at=OLD)
caps("one PR moves recorded_at back to before the landing of module_excess_loc")
git("update-ref", "refs/remotes/origin/main", rolled)
(R / "x_sim.txt").write_text("x\n"); git("add", "x_sim.txt"); git("commit", "-qm", "next PR")
caps("the next PR, after that edit has landed on main")
