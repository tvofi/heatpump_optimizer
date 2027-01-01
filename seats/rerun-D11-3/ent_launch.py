import os, subprocess
H = os.environ["HOME"]; D = H + "/rerun-D11-3"; T = H + "/audit-r13-D11-s7"
J = [l.split("\t") for l in open(D + "/J.tsv").read().splitlines()]
un = [l[0] for l in J if l[1] == "unnoticed" and l[0] != "tests.yml:coverage-ratchet"]
ctl = 'PYTHONPATH=tests/hastub python3 tests/entities.py > "$HOME/rerun-D11-3/ent_$$.out" 2>&1; true'
cmd = ["bash", H + "/seat.sh", "bg", "ent", "python3", "dev/audit/rounds/round13/D11/s7/jobs_empty.py", "--uses",
       "--out", D + "/ENT.tsv", "--group", "all", "--control", ctl]
for k in un:
    cmd += ["--only", k]
subprocess.run(["git", "worktree", "prune"], cwd=T, check=True)
subprocess.run(cmd, cwd=T, check=True)
print(len(un), "jobs emptied together")
for l in open(D + "/FC2.tsv").read().splitlines():
    p = l.split("\t"); print(p[0], p[1])
