"""D6-s4: run every probe and count the card texts the executed code contradicts.

Metric: distinct (language, key) card texts with an arm=false probe line at misleads=1. Key of the count: the text the card
  renders or L() returns in that state, against the value the production function returns there, never the ledger's own verdict.
Command (export root): PYTHONPATH=tests/hastub $PY dev/audit/rounds/round12/D6/s4/run_probes.py [--perturb]
  PY is the pinned interpreter (tests/requirements-ci.txt); needs node. About 15 s.
Expected: contradicted=107 (73 English, 34 translated), control_misleads=0, code_text_false=0, unmatched_ledger_keys=0, exact.
  --perturb copies the tree to a temp dir and makes two one-line card edits (a null guard on the what-if's lowest tank
  temperature, the Swedish second-source price named as the options page names it): contradicted falls to 105.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path("dev/audit/rounds/round12/D6/s4")
CARD = pathlib.Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js")
EDITS = [
    ("const dhw = Number(result.min_dhw_temperature);", "const dhw = Number(result.min_dhw_temperature ?? NaN);"),
    ('"series.heat_source": "Värmepris, extern källa"', '"series.heat_source": "Värmepris, extra värmekälla"'),
]


def run(root, name):
    exe = [sys.executable] if name.endswith(".py") else ["node"]
    env = {**os.environ, "PYTHONPATH": "tests/hastub", "PY": sys.executable, "HPO_PLANDATA": tempfile.mkdtemp()}
    p = subprocess.run([*exe, str(HERE / "probes" / name)], cwd=root, env=env, capture_output=True, text=True, timeout=200)
    if p.returncode:
        raise SystemExit(f"{name} exited {p.returncode}\n{p.stderr[-2000:]}")
    return p.stdout


def main():
    root = pathlib.Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        if "--perturb" in sys.argv:
            copy = pathlib.Path(tmp) / "tree"
            for d in ("custom_components", "tests", str(HERE / "probes")):
                shutil.copytree(root / d, copy / d, ignore=shutil.ignore_patterns("__pycache__"))
            text = (copy / CARD).read_text()
            for old, new in EDITS:
                assert text.count(old) == 1, old
                text = text.replace(old, new)
            (copy / CARD).write_text(text)
            root = copy
        names = [f"en{n}.py" for n in range(1, 7)] + ["en4.mjs", "translations.mjs", "code_texts.mjs"]
        with ThreadPoolExecutor(3) as pool:
            outs = list(pool.map(lambda n: run(root, n), names))
    false, control, code = set(), 0, 0
    for name, text in zip(names, outs):
        for key, arm, hit in re.findall(r"^PROBE (\S+) arm=(\w+) misleads=(\d)", text, re.M):
            if name == "code_texts.mjs":
                code += int(hit)
            elif hit == "1":
                false |= {key if ":" in key else f"en:{key}"} if arm == "false" else set()
                control += arm == "control"
    ledger = set()
    for n in range(1, 7):
        for line in (HERE / f"rows/en{n}.out").read_text().splitlines():
            f = line.split("\t")
            if f[4] in ("false", "stale"):
                ledger.add(f"en:{f[0]}")
    english = {k for k in false if k.startswith("en:")}
    for k in sorted(false):
        print("CONTRADICTED", k)
    for k in sorted(ledger ^ english):
        print("UNMATCHED", k)
    print(f"RESULT contradicted={len(false)} count")
    print(f"RESULT contradicted_english={len(english)} count")
    print(f"RESULT contradicted_translations={len(false) - len(english)} count")
    print(f"RESULT control_misleads={control} count")
    print(f"RESULT code_text_false={code} count")
    print(f"RESULT unmatched_ledger_keys={len(ledger ^ english)} count")
    cpu, thread = time.process_time(), time.thread_time()
    print(f"RESULT thread_factor={cpu / thread if thread else 1:.2f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    swaps = pathlib.Path("/proc/vmstat").read_text()
    print(f"RESULT swapins={re.search(r'^pswpin (\d+)', swaps, re.M)[1]} count")


main()
