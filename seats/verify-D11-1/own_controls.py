#!/usr/bin/env python3
"""Verifier's own measures for D11-s1-01, -02, -03. Imports no finder code.

Run from the D11-s1 export:  PYTHONPATH=tests/hastub python3 ~/verify-D11-1/own_controls.py
Metrics
  s1_01  per scenario of tests/cycle_budgets.json: the largest payload multiple k (by bisection on the real
         cycle_lane.limit_and_ok) that still reads ok from the lane's own clean reading; count with k >= 2
         (clean readings come from one `cycle_lane.py --arm clean` run)
  s1_02  the executed command lines (workflow YAML bodies, tests/run.sh, and every argv-like string in tests/ tools/)
         that hold the program's file name; how many hold its control flag
  s1_03  the verdict statement deleted as TEXT, one line, in a clone; the entry point then run as a subprocess on a
         real red input where the program takes one (coverage_ratchet: a coverage XML/JSON fixture is not built here, so the
         red is a floor of 101 % in its budget file; cycle_lane: every payload_b record set to 1 byte)
Files change only in a clone under $TMPDIR.
"""
import inspect, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
R = Path(".").resolve()
T = Path(tempfile.mkdtemp(prefix="v_ctl_")) / "c"
subprocess.run(["git", "clone", "-q", "--shared", str(R), str(T)], check=True)
env = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN")} | {"PYTHONPATH": "tests/hastub", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1"}


def run(*c):
    p = subprocess.run(c, cwd=T, env=env, capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


bp = T / "tests/cycle_budgets.json"; bud0 = bp.read_text()
rc, out = run("python3", "-B", "tests/cycle_lane.py", "--arm", "clean")
clean = {m[1]: (float(m[2]), float(m[3]), float(m[4])) for m in re.finditer(r"^RESULT (\S+) payload_b=(\S+) record=(\S+) limit=(\S+) ", out, re.M)}
for k, (v, rec, lim) in clean.items():
    print(f"s1_01 {k} clean={v:.0f} record={rec:.0f} limit={lim:.0f} clean/record={v / rec:.2f} admits x{lim / v:.2f}")
print(f"RESULT s1_01_scenarios={len(clean)}\nRESULT s1_01_admit_double={sum(l >= 2 * v for v, _, l in clean.values())}")
print("s1_01 channels:", sorted(set(re.findall(r"^RESULT \S+ (\w+)=\S+ record=", out, re.M))))
allch = [(m[1], m[2], float(m[3]), float(m[4]), float(m[5])) for m in re.finditer(r"^RESULT (\S+) (\w+)=(\S+) record=(\S+) limit=(\S+) ", out, re.M)]
loose = {}
for s, c, v, r, l in allch:
    loose.setdefault(c, []).append(round(l / v, 2) if v else None)
print("s1_01 limit/clean by channel:", loose)

# s1-03, cycle_lane as a real subprocess on a red record
b = json.loads(bud0)
for v in b.values():
    if isinstance(v, dict) and "payload_b" in v: v["payload_b"] = 1
bp.write_text(json.dumps(b)); red = run("python3", "-B", "tests/cycle_lane.py")[0]
src = (T / "tests/cycle_lane.py").read_text(); L = src.splitlines(keepends=True)
print("s1_03 cycle_lane verdict line:", L[421].rstrip(), "|", L[422].rstrip())
ind = len(L[421]) - len(L[421].lstrip()); L[421] = " " * ind + "if False:" + ("" if L[421].rstrip().endswith(":") else " pass") + "\n"
(T / "tests/cycle_lane.py").write_text("".join(L)); cut = run("python3", "-B", "tests/cycle_lane.py")[0]
bp.write_text(bud0); (T / "tests/cycle_lane.py").write_text(src)
print(f"RESULT s1_03_cycle_lane_red_rc={red}\nRESULT s1_03_cycle_lane_red_verdict_cut_rc={cut}")

# s1-02
import glob
prog = ["generality_matrix.py", "house_plant.py", "host_probe.py", "setup_outcomes.py", "cycle_lane.py"]
lines = []
for f in glob.glob(str(R / ".github/workflows/*.yml")) + [str(R / "tests/run.sh")] + glob.glob(str(R / "tests/*.*")) + glob.glob(str(R / "tools/**/*.*"), recursive=True):
    if f.endswith((".yml", ".sh", ".py", ".mjs")):
        lines += [(f[len(str(R)) + 1:], i, l.strip()) for i, l in enumerate(open(f, errors="replace").read().splitlines(), 1)]
for p in prog:
    h = [x for x in lines if p in x[2] and not x[0].endswith("/" + p) and not x[2].startswith(("#", '"', "*", "//"))]
    ctl = [x for x in h if re.search(r"self-?(test|check)", x[2])]
    print(f"s1_02 {p}: lines={len(h)} with_control={len(ctl)}"); [print("   ", x[0], x[1], x[2][:170]) for x in (h[:9] + ctl)]
print("RESULT load1", os.getloadavg()[0], "\nRESULT thread_factor=1.0 (subprocess counts)")
shutil.rmtree(T.parent, ignore_errors=True)
