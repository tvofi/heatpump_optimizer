"""Reviewer-built. Every candidate mutant on the prior block's sites and the lines the repair changed, each in its own
copy of the head, run against the driver its killed_by row names. Usage: mut_delta.py <checkout>"""
import sys, os, subprocess, shutil, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R = Path(sys.argv[1]).resolve(); os.chdir(R); sys.path.insert(0, str(R / "tests"))
import mutation_table as mt
P = "custom_components/heatpump_optimizer/"
W = {"dhw_learning.py": {124, 125, 168}, "draw_range.py": {521, 964, 985}, "heat_energy.py": {381, 629},
     "pump_signals.py": set(range(643, 685))}
D = {"dhw_learning.py": "features_model", "draw_range.py": "features_dhw", "heat_energy.py": "features_inputs", "pump_signals.py": "features_inputs"}
jobs = [("null", None)]
for f, ls in W.items():
    src = (R / P / f).read_text(); c = [m for m in mt.candidates(R / P / f) if m["line"] in ls]
    jobs += [(f, m) for m in c]
def run(j):
    f, m = j; d = Path(tempfile.mkdtemp()); t0 = time.time()
    try:
        subprocess.run(f"git -C {R} archive HEAD | tar -x -C {d}", shell=True, check=True)
        if m is None: f = "pump_signals.py"; (d/P/f).write_text((d/P/f).read_text() + "# null\n")
        else:
            L = (d/P/f).read_text().split("\n"); i = m["line"] - 1
            assert L[i].strip() == m["old"].strip(), (L[i], m["old"])
            L[i] = m["new"]; (d/P/f).write_text("\n".join(L))
        env = {**os.environ, "PYTHONPATH": "tests/hastub"}
        r = subprocess.run([sys.executable, f"tests/{D[f]}.py"], cwd=d, env=env, capture_output=True, text=True, timeout=600)
        fails = [l.strip()[:110] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
        tag = ("NULL-GREEN" if r.returncode == 0 else "NULL-RED") if m is None else ("KILLED" if r.returncode else "SURVIVED")
        err = "" if fails or not r.returncode else " crash:" + (r.stderr.strip().splitlines() or ["?"])[-1][:110]
        return f"{tag} {f}:{m and m['line']} {m and m['kind']} | {(m or {'new':''})['new'].strip()[:120]} | {D[f]} rc={r.returncode} fails={len(fails)} {fails[:1]}{err} {time.time()-t0:.0f}s"
    finally: shutil.rmtree(d)
print("head", subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(), "jobs", len(jobs), flush=True)
with ThreadPoolExecutor(4) as ex:
    for l in ex.map(run, jobs): print(l, flush=True)
print("DONE")
