#!/usr/bin/env python3
"""Idle pairs: tests/closures.json schedules the script for the production file, and the script's whole run executes
no line inside any function of that file (it only imports it, or never touches it).
Metric: idle = such (file, script) pairs over SCRIPTS, recorded live; idle_share = idle / scheduled. Key: executed lines.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/m5_idle_pairs.py [--perturb] [script ...]
Default SCRIPTS are the eight that run under 30 s; name others to widen (this seat's 24 recorded scripts: idle=456 of 2627).
--perturb: every production file is added to open_meteo.py's closure in memory, and idle must rise.
Hooks production functions through forkmut.py's sys.monitoring LINE record. Null control: a script that reads the
package as text is refused (READS). Expected: idle=306 of 1035, exact; --perturb 461. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64, Python 3.14.
An idle pair is not proof the run is useless: a module-level constant of the file may still reach the script."""
import glob, json, os, subprocess, sys, tempfile, time, types
from concurrent.futures import ThreadPoolExecutor
PK = "custom_components/heatpump_optimizer/"; READS = {"structure", "class_ratchet", "arch_score", "arch_score_head", "doc_claims", "deployment_shape", "layout", "ha_contract", "golden", "validate", "cycle_lane"}
names = [a for a in sys.argv[1:] if not a.startswith("-")] or "boost_duration wood_advisor solar_alignment debug_collect features_cycle block_duty assistant open_meteo".split()
assert not READS & set(names), "a source-reading script has no idle pair by this measure"
cl = json.load(open("tests/closures.json"))["closures"]; files = sorted(glob.glob(PK + "*.py")); tmp = tempfile.mkdtemp(prefix="idle-")
if "--perturb" in sys.argv: cl["tests/open_meteo.py"] = sorted(set(cl["tests/open_meteo.py"]) | set(files))
rec = os.path.join(os.path.dirname(os.path.abspath(__file__)), "forkmut.py")
with ThreadPoolExecutor(3) as ex:
    list(ex.map(lambda n: subprocess.run([sys.executable, rec, "record", f"tests/{n}.py", f"{tmp}/{n}.json"], capture_output=True), names))
def body(co):
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            if c.co_flags & 1: yield from (str(x[2]) for x in c.co_lines() if x[2] and x[2] != c.co_firstlineno)
            yield from body(c)
F = {f: set(body(compile(open(f).read(), f, "exec"))) for f in files}; sched = idle = 0
for n in names:
    c = json.load(open(f"{tmp}/{n}.json")); assert c["rc"] in (0, None), (n, c["rc"])
    a = [f for f in files if f in cl[f"tests/{n}.py"] and F[f]]; i = [f for f in a if not F[f] & set(c["cover"].get(f[len(PK):], {}))]
    sched += len(a); idle += len(i); print(n, f"scheduled={len(a)} idle={len(i)}")
print(f"RESULT scheduled={sched} pairs\nRESULT idle={idle} pairs\nRESULT idle_share={idle / max(sched, 1):.3f} ratio\nRESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
