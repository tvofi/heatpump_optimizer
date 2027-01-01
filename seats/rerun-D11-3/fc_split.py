import os, subprocess
H = os.environ["HOME"]; D = H + "/rerun-D11-3"; T = H + "/audit-r13-D11-s7"
for l in open(D + "/FC.tsv").read().splitlines():
    p = l.split("\t"); print(p[0], p[1], p[2][:300] if len(p) > 2 else "")
J = [l.split("\t") for l in open(D + "/J.tsv").read().splitlines()]
jobs = [l[0] for l in J if l[1] == "unnoticed" and l[0].startswith("tests.yml:")]
cmd = ["bash", H + "/seat.sh", "bg", "fc2", "python3", "dev/audit/rounds/round13/D11/s7/jobs_empty.py", "--uses",
       "--out", D + "/FC2.tsv", "--control", "node tools/policy/field_coverage.mjs"]
for k in jobs:
    cmd += ["--only", k]
subprocess.run(["git", "worktree", "prune"], cwd=T, check=True)
subprocess.run(cmd, cwd=T, check=True)
print("split", jobs)
