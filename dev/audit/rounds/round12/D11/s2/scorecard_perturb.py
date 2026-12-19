#!/usr/bin/env python3
"""Both arms of each scorecard_checks.py perturbation, on private temp copies.

Purpose: run a named perturbation of scorecard_checks.py's inputs (a copy of the
  saved API JSON, or a copy of .github/workflows/) under a private temp root and
  print the baseline and perturbed RESULT score lines. Never edits the tree.
Command (from the worktree root, baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D11/s2/scorecard_perturb.py <name>
  names: token-permissions | code-review | signed-releases | branch-protection | null-token
Count key: RESULT <arm>_<check>_score, read off scorecard_checks.py's own RESULT.
Expected: token-permissions 0 -> 10; code-review 0 -> 10; signed-releases 0 -> 8;
  branch-protection 4 -> 8; null-token (a comment added to ci.yml) 0 -> 0.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = os.path.join(HERE, "scorecard_checks.py")


def run(check, data=None, root="."):
    cmd = [sys.executable, CHECKS, "--check", check, "--root", root]
    if data:
        cmd += ["--data", data]
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    line = [l for l in out.splitlines() if re.match(r"RESULT [a-z_]+_score=", l) and "doc_text" not in l][-1]
    return int(re.search(r"=(-?\d+)", line).group(1))


def main():
    name = sys.argv[1]
    tmp = tempfile.mkdtemp(prefix="sc_perturb_")
    data = os.path.join(tmp, "data")
    shutil.copytree(os.path.join(HERE, "data"), data)
    root = "."
    if name in ("token-permissions", "null-token"):
        check = "Token-Permissions"
        root = os.path.join(tmp, "root")
        shutil.copytree(".github/workflows", os.path.join(root, ".github/workflows"))
        if name == "token-permissions":
            p = os.path.join(root, ".github/workflows/release.yml")
            t = open(p).read()
            t = t.replace("permissions:\n  contents: write\n\n# Build provenance",
                          "permissions:\n  contents: read\n\n# Build provenance", 1)
            open(p, "w").write(t)
            p = os.path.join(root, ".github/workflows/codeql.yml")
            t = open(p).read()
            t = t.replace("permissions:\n  contents: read\n  security-events: write\n", "permissions:\n  contents: read\n", 1)
            t = re.sub(r"(\n  analyze:\n)", r"\1    permissions:\n      contents: read\n      security-events: write\n", t, count=1)
            open(p, "w").write(t)
        else:
            with open(os.path.join(root, ".github/workflows/ci.yml"), "a") as f:
                f.write("# null control\n")
        base = run(check)
        pert = run(check, root=root)
    else:
        if name == "code-review":
            check = "Code-Review"
            cp = json.load(open(os.path.join(data, "commit_prs.json")))
            prs = json.load(open(os.path.join(data, "prs.json")))
            n = 90000
            for sha, c in cp.items():
                if not c["prs"]:
                    n += 1
                    c["prs"] = [{"number": n, "merged_at": "2026-12-19T00:00:00Z", "user": "tvofi",
                                 "user_type": "User", "head_sha": sha, "base": "main"}]
                    prs[str(n)] = {"user": "tvofi", "user_type": "User", "merged_by": "tvofi", "merged_at": "x",
                                   "head_sha": sha, "reviews": [{"user": "reviewer2", "user_type": "User",
                                                                 "state": "APPROVED", "commit_id": sha}],
                                   "check_runs": [], "statuses": []}
            json.dump(cp, open(os.path.join(data, "commit_prs.json"), "w"))
            json.dump(prs, open(os.path.join(data, "prs.json"), "w"))
        elif name == "signed-releases":
            check = "Signed-Releases"
            rs = json.load(open(os.path.join(data, "releases.json")))
            for r in rs[:5]:
                r["assets"].append("heatpump_optimizer.zip.sigstore.json")
            json.dump(rs, open(os.path.join(data, "releases.json"), "w"))
        elif name == "branch-protection":
            check = "Branch-Protection"
            p = os.path.join(data, "ruleset_23698884.json")
            r = json.load(open(p))
            for x in r["rules"]:
                if x["type"] == "pull_request":
                    x["parameters"]["require_last_push_approval"] = True
                if x["type"] == "required_status_checks":
                    x["parameters"]["strict_required_status_checks_policy"] = True
            json.dump(r, open(p, "w"))
        else:
            sys.exit(f"unknown perturbation {name}")
        base = run(check)
        pert = run(check, data=data)
    key = check.lower().replace("-", "_")
    print(f"RESULT baseline_{key}_score={base} score")
    print(f"RESULT perturbed_{key}_score={pert} score")
    shutil.rmtree(tmp, ignore_errors=True)
    print("RESULT thread_factor=1.000  # no timing claim; counts only")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
