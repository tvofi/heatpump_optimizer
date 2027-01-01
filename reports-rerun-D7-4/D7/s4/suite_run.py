#!/usr/bin/env python3
"""Run the tree's own test scripts (tests/run.sh's list) on one tree, in parallel, one JSON line per script.

Metric: per script, exit code and stdout+stderr log; compare two OUT dirs with `--compare BASE HEAD`.
Run: python3 suite_run.py TREE OUT [WORKERS] ; a script already in OUT/results.jsonl is skipped. Baseline 9b111749.
No instrumented number of a finding rests on this file; it carries the 'tests unchanged' arm of a prototype.
Expected: no line differs but clock reads. Seconds are provisional. stress.py runs alone, last.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PY = ("features features_plan features_surface features_inputs features_model features_actuation features_cycle "
      "features_dhw guard_pins golden validate boost_drift_replay backtest optimality edge entities setup_check "
      "block_duty boost_duration doc_claims wood_advisor config_flow_steps assistant cycle_lane structure "
      "typing_ruler ha_contract manual_plan open_meteo solar_alignment debug_collect finite_boundary class_ratchet "
      "layout deployment_shape frontend").split()
SPECIAL = {"card": [["{py}", "tests/plan_view.py"], ["node", "tests/card.mjs"], ["node", "tests/setup_qa_render.mjs"]],
           "md_tables": [["node", "tests/md_tables.mjs"]],
           "closure": [["{py}", "tests/closure.py", "selftest"]]}


def run(tree, out, name, lock):
    cmds = SPECIAL.get(name) or [["{py}", f"tests/{name}.py"]]
    env = {**os.environ, "PYTHONPATH": f"{tree}/tests:{tree}/tests/hastub", "GOLDEN_MODE": "strict",
           "GOLDEN_REF": "master", "PYTHON": sys.executable, "HPO_PLANDATA": str(Path(tempfile.gettempdir()) / f"d7s4_plan_{out.name}.json"),
           **{v: "1" for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")}}
    t0, rc = time.time(), []
    with (out / f"{name}.log").open("w") as f:
        for c in cmds:
            rc.append(subprocess.run([sys.executable if x == "{py}" else x for x in c], cwd=tree, env=env,
                                     stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode)
    with lock, (out / "results.jsonl").open("a") as f:
        f.write(json.dumps({"script": name, "rc": rc, "s": round(time.time() - t0, 1)}) + "\n")
    print(name, rc, round(time.time() - t0, 1), flush=True)


NUM = re.compile(r"0x[0-9a-f]+|/[\w./-]*(?:tmp|work)[\w./-]*")


def compare(a, b):
    ra, rb = ({json.loads(x)["script"]: json.loads(x)["rc"] for x in (p / "results.jsonl").open()} for p in (a, b))
    worse = 0
    for n in sorted(ra.keys() | rb.keys()):
        if n not in ra or n not in rb:
            print("ONLY-ONE-SIDE", n)
            worse += 1
            continue
        if not all((p / f"{n}.log").exists() for p in (a, b)):
            print("NO-LOG", n)
            continue
        la, lb = ([NUM.sub("#", x) for x in (p / f"{n}.log").read_text(errors="replace").splitlines()] for p in (a, b))
        fa, fb = (sorted(x for x in s if "FAIL" in x) for s in (la, lb))
        gone, new = [x for x in fa if x not in fb], [x for x in fb if x not in fa]
        diff = len(set(la) ^ set(lb))
        worse += bool(new) or ra[n] != rb[n]
        print(f"{n}: rc {ra[n]}->{rb[n]} lines {len(la)}->{len(lb)} FAIL {len(fa)}->{len(fb)} differing {diff}")
        for tag, xs in (("NEW-FAIL", new), ("GONE-FAIL", gone)):
            for x in xs[:12]:
                print("   ", tag, x[:260])
    print(f"RESULT scripts_with_new_fail_or_rc={worse} count")


if __name__ == "__main__":
    if sys.argv[1] == "--compare":
        compare(Path(sys.argv[2]), Path(sys.argv[3]))
        sys.exit()
    tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rf = out / "results.jsonl"
    done = {json.loads(x)["script"] for x in rf.open()} if rf.exists() else set()
    lock = threading.Lock()
    with ThreadPoolExecutor(int(sys.argv[3]) if len(sys.argv) > 3 else 3) as ex:
        list(ex.map(lambda n: run(tree, out, n, lock), [n for n in [*PY, *SPECIAL] if n not in done]))
    if "stress" not in done:
        run(tree, out, "stress", lock)
