import json, os, subprocess
H = os.environ["HOME"]; D = H + "/rerun-D11-3"; T = H + "/audit-r13-D11-s7"
F = [f for f in json.load(open(D + "/INPUT.json")) if f["id"] == "D11-s7-03"]
F[0]["judge_batch"]["run"] = "bash " + D + "/w03b.sh"
json.dump(F, open(D + "/IN-s7c.json", "w"))
subprocess.run(["git", "worktree", "prune"], cwd=T, check=True)
subprocess.run(["bash", H + "/seat.sh", "bg", "s7c", "python3", "tools/audit/judge_batch.py", "--input", D + "/IN-s7c.json",
                "--label", "rerun-D11-3", "--timeout", "28800", "--out-json", D + "/rows-s7c.json",
                "--out-md", D + "/rows-s7c.md"], cwd=T, check=True)
