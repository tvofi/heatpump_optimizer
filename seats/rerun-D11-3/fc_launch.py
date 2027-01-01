import os, subprocess
H = os.environ["HOME"]; D = H + "/rerun-D11-3"; T = H + "/audit-r13-D11-s7"
J = [l.rstrip("\n").split("\t") for l in open(D + "/J.tsv")]
un = [l[0] for l in J if l[1] == "unnoticed"]
print("jobs", len(J), "unnoticed", len(un)); print("\n".join(un))
cmd = ["bash", H + "/seat.sh", "bg", "fc", "python3", "dev/audit/rounds/round13/D11/s7/jobs_empty.py", "--uses",
       "--out", D + "/FC.tsv", "--group", "workflow", "--control", "node tools/policy/field_coverage.mjs"]
for k in un:
    cmd += ["--only", k]
subprocess.run(["git", "worktree", "prune"], cwd=T, check=True)
subprocess.run(cmd, cwd=T, check=True)
