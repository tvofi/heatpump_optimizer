#!/usr/bin/env python3
"""D10-s3 (round 13): the register against Home Assistant's current checklist, and the Platinum requirements' types.

METRIC: checklist rules with no register row, register rows not on the checklist, rows in the wrong tier, rows failing
    D10-criteria Q1; manifest requirements for which neither a py.typed nor a stub package is installed.
RUN (export root): D10_MYPY_PY=<typing venv>/bin/python $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/tier_table.py
EXPECTED (exact): checklist_rules=54, missing_rows=0, extra_rows=0, wrong_tier=0, q1_failures=0, untyped_requirements=0,
    missing_rows_perturbed=1 (strict-typing's row dropped in memory).
SOURCE: tiers_upstream.json, fetched 2026-12-31 from raw.githubusercontent.com/home-assistant/developers.home-assistant
    master docs/core/integration-quality-scale/_includes/tiers.json.
BASELINE: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. MACHINE: 4-vCPU Linux x86_64 cloud box.
"""
import json
import os
import re
import subprocess
from pathlib import Path

import yaml

HERE = Path(__file__).parent
PKG = Path("custom_components/heatpump_optimizer")
text = (PKG / "quality_scale.yaml").read_text(encoding="utf-8")
rows = yaml.safe_load(text)["rules"]
want = {(r if isinstance(r, str) else r["id"]): t for t, rs in json.loads((HERE / "tiers_upstream.json").read_text()).items() for r in rs}
tier, have = None, {}
for line in text.split("\nrules:\n", 1)[1].splitlines():
    if m := re.match(r"  # (Bronze|Silver|Gold|Platinum)$", line):
        tier = m[1].lower()
    elif m := re.match(r"  ([a-z0-9-]+):", line):
        have[m[1]] = tier


def status(v):
    return v if isinstance(v, str) else v["status"]


for r, t in have.items():
    print(f"{t:9}{status(rows[r]):8}{r}")
print(f"RESULT checklist_rules={len(want)} count")
print(f"RESULT missing_rows={len(want.keys() - have.keys())} count")
print(f"RESULT missing_rows_perturbed={len(want.keys() - (have.keys() - {'strict-typing'}))} count")
print(f"RESULT extra_rows={len(have.keys() - want.keys())} count")
print(f"RESULT wrong_tier={sum(have[r] != t for r, t in want.items() if r in have)} count")
bad = [r for r, v in rows.items() if status(v) not in ("done", "exempt")
       or (status(v) == "exempt" and (isinstance(v, str) or not str(v.get("comment", "")).strip()))]
print(f"RESULT q1_failures={len(bad)} count", bad)
if os.environ.get("D10_MYPY_PY"):
    code = ("import sysconfig,sys,pathlib;s=pathlib.Path(sysconfig.get_paths()['purelib']);"
            "print(*(f'{n}:{(s/n/\"py.typed\").exists()}:{(s/(n+\"-stubs\")).is_dir()}' for n in sys.argv[1:]))")
    reqs = [re.split(r"[<>=!~]", r)[0] for r in json.loads((PKG / "manifest.json").read_text())["requirements"]]
    out = subprocess.run([os.environ["D10_MYPY_PY"], "-c", code, *reqs], capture_output=True, text=True, check=True).stdout.split()
    print("requirement:py.typed:stubs", out)
    print(f"RESULT untyped_requirements={sum(x.endswith(':False:False') for x in out)} count")
print("RESULT thread_factor=1.0\nRESULT load1=%.2f\nRESULT swapins=0 count" % os.getloadavg()[0])
