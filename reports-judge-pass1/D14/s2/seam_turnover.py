#!/usr/bin/env python3
"""D14.M3/M5: does the count ratchet admit a new seam when an old one closes?
Metric: seams (class, file, text without line numbers and digits) the baseline's enumerators name at
the baseline and not at an earlier main commit, for classes whose count did not rise between the two.
Hooks: tests/class_ratchet.py:judge_count (verdict on each class) and tools/audit/classes/ratchet.py:count.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/seam_turnover.py OLDSHA [CLASS...]
Null control: OLDSHA = the baseline itself reads 0. Perturbation: judge the seam SET (new names refuse)
instead of the integer: admitted_new_seams falls to 0.
Baseline 9b111749abb5; 4-core Linux cloud box. Counts, contention-immune.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import collections, json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path.cwd(); sys.path[:0] = [str(R/"tests"), str(R/"tools/audit/classes")]
import class_ratchet as CR
old, only = sys.argv[1], sys.argv[2:]
rat = json.load(open("dev/audit/config/class_ratchet.json"))["classes"]
ids = [c for c in sorted(rat) if (not only or c in only)]
def tree(sha, dst):
    subprocess.run(f"git archive {sha} | tar x -C {dst}", shell=True, check=True)
    shutil.rmtree(dst/"tools/audit/classes", ignore_errors=True); shutil.copytree(R/"tools/audit/classes", dst/"tools/audit/classes")
    shutil.copy(R/"tools/audit/enumerate.py", dst/"tools/audit/enumerate.py")
def run(root, c):
    e = rat[c]; env = {**os.environ, "PYTHONPATH": f"{root}/tests/hastub:{root}/custom_components"}
    p = subprocess.run([sys.executable, str(root/e["enumerator"]), *e["args"]], cwd=root, env=env, capture_output=True, text=True)
    t = p.stdout + p.stderr
    k = CR.ratchet.read_key(t, e["key"]) if p.returncode == 0 else None
    return k, [m.group(1).strip() for m in re.finditer(e["seam"], t, re.M)]
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"\d+", "#", s))
with tempfile.TemporaryDirectory(prefix="d14s2-turn-") as tmp:
    dst = Path(tmp)/"old"; dst.mkdir(); tree(old, dst)
    with ThreadPoolExecutor(2) as ex:
        o = dict(zip(ids, ex.map(lambda c: run(dst, c), ids))); n = dict(zip(ids, ex.map(lambda c: run(R, c), ids)))
adm = slack = 0
for c in ids:
    ko, so = o[c]; kn, sn = n[c]
    new = list((collections.Counter(map(norm, sn)) - collections.Counter(map(norm, so))).elements())
    gone = list((collections.Counter(map(norm, so)) - collections.Counter(map(norm, sn))).elements())
    ok, line = CR.judge_count(c, {**rat[c], "count": ko if ko is not None else rat[c]["count"]}, kn)
    if kn is not None: slack += max(0, rat[c]["count"] - kn)
    print(f"CLASS {c} old={ko} new={kn} recorded={rat[c]['count']} new_names={len(new)} gone_names={len(gone)} judged_against_old={'pass' if ok else 'refuse'}", flush=True)
    if ok and ko is not None and new:
        adm += len(new)
        for s in new: print("  ADMITTED", c, s[:230])
        for s in gone: print("  CLOSED  ", c, s[:160])
print(f"RESULT admitted_new_seams={adm} count"); print(f"RESULT recorded_slack={slack} count"); print("RESULT load1=%.2f" % os.getloadavg()[0])
