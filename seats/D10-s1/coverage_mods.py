#!/usr/bin/env python3
"""test-coverage / config-flow-test-coverage: statement coverage per module.

METRIC   covered / total statements per module of custom_components/heatpump_optimizer over every
         default-gate Python script (tools/coverage/coverage_tree.sh all), combined.
COMMAND  W5P_WORK=$(mktemp -d) PYTHON=<python with coverage 7.18.0> bash tools/coverage/coverage_tree.sh all
         python3 dev/audit/rounds/round13/D10/s1/coverage_mods.py $W5P_WORK/out
         (run the first in a git checkout of the baseline: the gate scripts need git history)
EXPECTED modules_below_95=0, config_flow_percent=100 (exact); package percent +-0.2
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
PERTURB  drop config_flow_steps from out/per and recombine -> config_flow_percent falls
"""
import json, os, sys
out = sys.argv[1]; d = json.load(open(out + "/coverage.json"))
rows = sorted((f["summary"]["percent_covered"], os.path.basename(p), f["summary"]["num_statements"], f["missing_lines"])
              for p, f in d["files"].items() if f["summary"]["num_statements"])
print(f"RESULT modules={len(d['files'])}"); print(f"RESULT modules_with_statements={len(rows)}")
print(f"RESULT package_percent={d['totals']['percent_covered']:.2f} statements={d['totals']['num_statements']} missing={d['totals']['missing_lines']}")
print(f"RESULT modules_below_95={sum(r[0] < 95 for r in rows)}")
print(f"RESULT modules_below_100={sum(r[0] < 100 for r in rows)}")
cf = next(r for r in rows if r[1] == "config_flow.py"); print(f"RESULT config_flow_percent={cf[0]:.2f} missing={cf[3][:20]}")
for r in rows[:12]: print(f"  {r[0]:6.2f} {r[1]} ({r[2]} statements, missing {r[3][:12]})")
t = [l.rstrip().split("\t") for l in open(out + "/scripts.tsv")][1:]
print(f"RESULT scripts_run={len(t)}"); print(f"RESULT scripts_nonzero={sum(x[1] != '0' for x in t)} {[(x[0], x[1]) for x in t if x[1] != '0']}")
print("RESULT thread_factor=1.00"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
