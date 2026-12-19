#!/usr/bin/env python3
"""E_coverage_modules: per-module statement coverage of custom_components/heatpump_optimizer.

Run (from WT root, after tools/coverage/coverage_tree.sh has filled $W5P_WORK/out/per):
    PYTHONPATH=tests/hastub python3 <this> --per $W5P_WORK/out/per [--drop name,name] [--threshold 95]

Instrumented: the production package executed under tools/coverage/coverage_tree.sh (every
default-gate test script, one coverage data file per script in per/). This harness unions the
per-script data files (minus --drop) with coverage's own API and reports, per production module,
statements, missing and percent (coverage's own Analysis numbers).
Count key: a module is "under" when coverage's statement percent < threshold (HA test-coverage
rule: above 95 % for every module); config_flow.py is reported on its own (Bronze: full).
Perturbation: --drop <script> removes one script's data from the union; modules that only that
script reaches must fall.
Thread pin: no solver runs here; OMP_NUM_THREADS=1 set anyway.
"""
import argparse
import glob
import json
import os
import shutil
import sys
import tempfile

os.environ.setdefault("OMP_NUM_THREADS", "1")
import coverage  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--per", required=True)
ap.add_argument("--drop", default="")
ap.add_argument("--threshold", type=float, default=95.0)
ap.add_argument("--json", default="")
a = ap.parse_args()
drop = {d for d in a.drop.split(",") if d}
root = os.getcwd()
pkg = os.path.join(root, "custom_components", "heatpump_optimizer")

tmp = tempfile.mkdtemp(prefix="E_cov_")
try:
    files = []
    for f in sorted(glob.glob(os.path.join(a.per, ".coverage.*"))):
        name = os.path.basename(f)[len(".coverage."):]
        if name in drop:
            continue
        dst = os.path.join(tmp, os.path.basename(f))
        shutil.copy(f, dst)
        files.append(name)
    rc = os.path.join(tmp, "rc")
    with open(rc, "w") as fh:
        fh.write(f"[run]\nrelative_files = True\nsource = {pkg}\ndata_file = {tmp}/.coverage\n")
    cov = coverage.Coverage(config_file=rc, data_file=os.path.join(tmp, ".coverage"))
    cov.combine([tmp], keep=True)
    cov.save()
    cov.load()
    jpath = os.path.join(tmp, "cov.json")
    cov.json_report(outfile=jpath)
    payload = json.load(open(jpath))["files"]
    rows = {}
    for path in sorted(glob.glob(os.path.join(pkg, "**", "*.py"), recursive=True)):
        rel = os.path.relpath(path, pkg)
        key = os.path.relpath(path, root)
        summ = payload.get(key, {}).get("summary")
        if summ is None:  # never imported by any script: every statement missed
            n = len(cov.analysis2(path)[1])
            summ = {"num_statements": n, "missing_lines": n}
        n, m = summ["num_statements"], summ["missing_lines"]
        pct = 100.0 * (n - m) / n if n else 100.0
        rows[rel] = {"stmts": n, "miss": m, "pct": round(pct, 2)}
finally:
    shutil.rmtree(tmp, ignore_errors=True)

tot = sum(r["stmts"] for r in rows.values())
miss = sum(r["miss"] for r in rows.values())
under = {k: v for k, v in rows.items() if v["stmts"] and v["pct"] < a.threshold}
low = min(rows.items(), key=lambda kv: kv[1]["pct"])
print(f"scripts_combined={len(files)} dropped={sorted(drop)}")
for k, v in sorted(under.items(), key=lambda kv: kv[1]["pct"]):
    print(f"UNDER {k} {v['pct']}% ({v['miss']}/{v['stmts']} missed)")
print(f"RESULT modules={len(rows)}")
print(f"RESULT modules_under_{a.threshold:g}={len(under)}")
print(f"RESULT lowest_module_pct={low[1]['pct']} ({low[0]})")
print(f"RESULT config_flow_pct={rows['config_flow.py']['pct']}")
print(f"RESULT package_pct={round(100.0*(tot-miss)/tot, 2)}")
if a.json:
    json.dump(rows, open(a.json, "w"), indent=1)
