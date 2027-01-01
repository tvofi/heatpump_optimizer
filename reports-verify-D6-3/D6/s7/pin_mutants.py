#!/usr/bin/env python3
"""Is each of the 21 config_flow.py statements #543 covered pinned by its own test? (seat D6-s7, part 2)

Metric: of 21 lines newly covered at e072b2d, those where one mutation reddens tests/config_flow_steps.py.
Command: REPO=<git clone> PY=<python with the suite's packages> python3 dev/audit/rounds/round13/D6/s7/pin_mutants.py [--null]
Expected: killed=21 of 21, exact; --null (no mutation applied) killed=0.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 (measures e072b2d)   Machine: linux x86_64 container, 4 CPUs
Hooks: config_flow.py at e072b2d, the 21 lines by number (coverage of e072b2d^ less that of e072b2d).
Perturbation: --null writes the file back unchanged: killed 21 -> 0.
"""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
MUT = {374: 'return "ok"', 556: "except KeyError:", 557: "raise", 573: "return number", 578: "except KeyError:", 1000: "except KeyError:", 1001: "raise", 2885: "if False:"}
LINES = [374, 556, 557, 573, 578, 579, 584, 621, 909, 1000, 1001, 1002, 1008, 1927, 2213, 2314, 2885, 2886, 3043, 3108, 3156]
F = "custom_components/heatpump_optimizer/config_flow.py"
with tempfile.TemporaryDirectory() as tmp:
    base = tmp + "/base"
    subprocess.run(["git", "clone", "-q", "--no-checkout", "--shared", os.environ["REPO"], base], check=True)
    subprocess.run(["git", "-C", base, "checkout", "-q", "--detach", "e072b2d"], check=True)
    import ast
    src = open(f"{base}/{F}").read(); L = src.split("\n")
    ends = {n.lineno: n.end_lineno for n in ast.walk(ast.parse(src)) if isinstance(n, ast.stmt) and not hasattr(n, "body")}
    def one(l):
        t = f"{tmp}/m{l}"; shutil.copytree(base, t, ignore=shutil.ignore_patterns(".git", "tools"))
        if "--null" not in sys.argv:
            M = list(L); ind = L[l - 1][:len(L[l - 1]) - len(L[l - 1].lstrip())]
            e = ends.get(l, l); M[l - 1:e] = [ind + MUT.get(l, "pass")] + [""] * (e - l)
            open(f"{t}/{F}", "w").write("\n".join(M))
        rc = subprocess.run([os.environ["PY"], "tests/config_flow_steps.py"], cwd=t, capture_output=True,
                            env=dict(os.environ, PYTHONPATH=t + "/tests/hastub", OMP_NUM_THREADS="1")).returncode
        shutil.rmtree(t); return l, rc
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, LINES))
for l, rc in res:
    print(f"{'killed' if rc else 'SURVIVES'}\tL{l}\t{L[l - 1].strip()[:70]}")
print(f"RESULT killed={sum(rc != 0 for _, rc in res)} statements\nRESULT statements={len(res)} statements\nRESULT thread_factor=1.00")
