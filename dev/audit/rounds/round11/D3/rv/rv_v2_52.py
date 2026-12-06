#!/usr/bin/env python3
# RV-D3 verifier's own V2 harness for D3-s1-52 (round 11 schema re-intake).
# Metric (one line): states tests/card_drift.mjs (ref HEAD^1, whose card, rig and claim file equal main's) reports moved (or problems), in a private worktree of main, under
#   payloads written by tests/plan_view.py from two DIFFERENT production trees (main and the finders' baseline:
#   every cell file differs), plus the count of production files in card_drift.mjs's closures.json entry that are
#   there only through plan_view.py's closure (closure.py _widen PRODUCERS union) and are not card/payload-writer files.
# Command: PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2_52.py   (cwd: a clean main worktree root)
# Expected: payload_main moved=0, payload_base moved=0 (payload sha differs), card arm moved>0; exact counts.
# SHA: main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22; baseline tree 92d38ecb640bd462f2e19c0814d0f0b7df1ee692 at $HOME/rv-base.
# Machine: cloud seat, Linux x86_64, nproc 4. Writes only under a mkdtemp root (private HPO_PLANDATA, own worktree).
# Perturbation: card arm = one CSS token of the bundled card (ha-card padding fallback 12px -> 13px, main's tokenised line) in the private worktree.
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import hashlib, json, re, subprocess, sys, tempfile, time
from pathlib import Path

_P0, _T0 = time.process_time(), time.thread_time()
MAIN = Path.cwd()
BASE = Path(os.environ.get("RV_BASE", str(Path.home() / "rv-base")))
tmp = Path(tempfile.mkdtemp(prefix="rv52_"))
wt = tmp / "wt"
subprocess.run(["git", "worktree", "add", "--detach", "--quiet", str(wt), "HEAD"], cwd=MAIN, check=True)


def payload(tree, name):
    out = tmp / f"plan-{name}.json"
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "HPO_PLANDATA": str(out)}
    subprocess.run([sys.executable, "tests/plan_view.py"], cwd=tree, env=env, check=True, capture_output=True, timeout=1200)
    return out


def drift(plan, name):
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "HPO_PLANDATA": str(plan)}
    with open(tmp / f"cd-{name}.txt", "w") as fo:
        rc = subprocess.run(["node", "tests/card_drift.mjs", "HEAD^1"], cwd=wt, env=env, stdout=fo,
                            stderr=subprocess.STDOUT, timeout=1200).returncode
    txt = (tmp / f"cd-{name}.txt").read_text()
    m = re.search(r"(\d+) state\(s\) moved", txt) or re.search(r"card_drift: (\d+) problem", txt)
    moved = int(m.group(1)) if m else (0 if re.search(r"identical in all", txt) else -1)
    return rc, moved, txt.strip().splitlines()[-1] if txt.strip() else ""


try:
    pm, pb = payload(wt, "main"), payload(BASE, "base")
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12]
    for name, p in (("payload_main", pm), ("payload_base", pb)):
        rc, moved, last = drift(p, name)
        print(f"RESULT {name}_moved={moved} rc={rc} sha={sha(p)}  # {last}")
    card = wt / "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
    src = card.read_text()
    old = "ha-card { padding: var(--hpo-space-3, 12px) var("
    assert src.count(old) == 1
    card.write_text(src.replace(old, old.replace("12px) var(", "13px) var(")))
    rc, moved, last = drift(pm, "card")
    print(f"RESULT card_arm_moved={moved} rc={rc}  # {last}")
    card.write_text(src)
    cl = json.load(open(MAIN / "tests/closures.json"))["closures"]
    cd, pv = set(cl["tests/card_drift.mjs"]), set(cl["tests/plan_view.py"])
    prod = sorted(f for f in cd & pv if f.startswith("custom_components/") and "/www/" not in f)
    print(f"RESULT card_drift_closure_size={len(cd)} prod_files_shared_with_plan_view={len(prod)}")
finally:
    subprocess.run(["git", "worktree", "remove", "--force", str(wt)], cwd=MAIN, capture_output=True)
pc, tc = time.process_time() - _P0, time.thread_time() - _T0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
