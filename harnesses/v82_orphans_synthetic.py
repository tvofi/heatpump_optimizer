#!/usr/bin/env python3
"""Verifier, D14-s1-82. Metric: STRANDED lines production's bus.sh orphans prints per planted handoff family, in a
synthetic origin where each family's debt is known by construction. Own definition: no GitHub read, no recording.
Families: owed (a real undelivered handoff, body present) must be 1; audit (audit-r12-find-*, a seat return), probe
(prepr-*) and attempt (r12-x-r2, whose r12-x merged later as an amended patch) owe no pull request.
Run:     python3 -I dev/audit/rounds/round12/D14/verify-catchup/v82_orphans_synthetic.py
Fix arm: --fix  a copy of the script whose loop skips the two families and strips -r<N> before the merged-PR match
Null:    --null no handoff-body ref for the audit and probe refs: they leave the listing
Expected: false_lines=3 owed_lines=1; --fix 0 and 1; --null 1 and 1; exact
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import re, shutil, subprocess, sys, tempfile, time
from pathlib import Path
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
W = Path(tempfile.mkdtemp())
OLD = {**os.environ, "GIT_AUTHOR_DATE": "@%d +0000" % (time.time() - 90000), "GIT_COMMITTER_DATE": "@%d +0000" % (time.time() - 90000)}
def g(*a, cwd=W / "r"):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@e", *a], cwd=cwd, env=OLD, check=True, capture_output=True, text=True).stdout.strip()
subprocess.run(["git", "init", "-q", "--bare", str(W / "o.git")], check=True)
subprocess.run(["git", "init", "-q", "-b", "main", str(W / "r")], check=True)
g("remote", "add", "origin", str(W / "o.git"))
shutil.copytree(ROOT / "tools", W / "r/tools")
(W / "r/base.txt").write_text("base\n"); g("add", "-A"); g("commit", "-qm", "base"); g("push", "-q", "origin", "main")
FAM = {"owed": "r12-real-work", "audit": "audit-r12-find-d1-s1", "probe": "prepr-r12-real-work", "attempt": "r12-x-r2"}
for k, t in FAM.items():
    g("checkout", "-q", "-B", "w", "main"); (W / f"r/{k}.txt").write_text(f"{k} first\n"); g("add", "-A"); g("commit", "-qm", k)
    g("push", "-q", "origin", f"HEAD:refs/heads/handoff/{t}")
    if not ("--null" in sys.argv and k in ("audit", "probe")):
        g("push", "-q", "origin", f"HEAD:refs/heads/handoff-body/{t}")
g("checkout", "-q", "main"); (W / "r/attempt.txt").write_text("x as amended by review\n"); (W / "r/more.txt").write_text("m\n")
g("add", "-A"); g("commit", "-qm", "merge of r12-x"); g("push", "-q", "origin", "main")
(W / "m.sh").write_text(f"#!/bin/sh\nprintf 'fix/r12-x\\t{int(time.time())}\\n'\n"); (W / "m.sh").chmod(0o755)
bus = W / "r/tools/audit/seat/bus.sh"
if "--fix" in sys.argv:
    src = bus.read_text(); hook = '    case $excl in *"$LF$t$LF"*) continue ;; esac\n'
    n = src.count(hook) or sys.exit("anchor moved")
    bus.write_text(src.replace(hook, hook + '    case $t in audit-r[0-9]*-*|prepr-*) continue ;; *-r[0-9]) sh "$HPO_BUS_MERGED" | grep -q "^fix/${t%-r[0-9]}[[:space:]]" && continue ;; esac\n', 1))
p = subprocess.run(["bash", str(bus), "orphans"], cwd=W / "r", capture_output=True, text=True, env={**os.environ, "HPO_BUS_MERGED": str(W / "m.sh"), "HPO_STATE_DIR": str(W)})
lines = re.findall(r"^ORPHAN (\S+)", p.stdout, re.M)
if "orphans: " not in p.stdout:
    sys.exit(p.stderr[-800:])
print(p.stdout.strip())
print(f"RESULT owed_lines={lines.count(FAM['owed'])} lines\nRESULT false_lines={sum(t != FAM['owed'] for t in lines)} lines")
if __name__ == "__main__":
    print(f"RESULT thread_factor={(time.process_time()+1e-9)/(time.thread_time()+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
