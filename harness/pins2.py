"""The two new pins against the line each guards, and the first remedy's form; the step-speed pins alone, on a copy each."""
import pathlib, subprocess, sys, shutil, concurrent.futures as cf
H = pathlib.Path.home(); src = H/"wt/head"; rel = "custom_components/heatpump_optimizer/zone_physics.py"; base = (src/rel).read_text(); drv = H/"rv/pins.py"
S = "        self.stamp = _stamp(p)  # before the copy: a field assigned in between is then seen at the next step\n"
D = "        self.params, self.emitter_factor = copy.deepcopy(p), emitter_factor  # its own copy, so that an edit inside a field is seen\n"
A = '        params.__dict__["_stamp"] = object()\n'
M = {"null": [], "stamp after the copy": [(S + D, D + S)], "stamp popped, not renewed": [(A, '        params.__dict__.pop("_stamp")\n')], "stamp not renewed": [(A, "        pass\n")],
     "stamp written where none exists": [(' and "_stamp" in params.__dict__', "")]}
def one(k):
    s = base
    for a, b in M[k]: assert s.count(a) == 1, k; s = s.replace(a, b)
    d = H/("rv/p2" + k.replace(" ", "_").replace(",", "")); shutil.rmtree(d, ignore_errors=True); d.mkdir()
    for x in ("tests", "custom_components"): shutil.copytree(src/x, d/x, ignore=shutil.ignore_patterns("golden", "mutation_ledger", "closures_recorded", "__pycache__"))
    (d/rel).write_text(s); r = subprocess.run([sys.executable, str(drv), str(d)], capture_output=True, text=True, cwd=d); shutil.rmtree(d)
    return f"{k}: {(r.stdout.strip().splitlines() or [r.stderr.strip()[-200:]])[-1]}"
with cf.ThreadPoolExecutor(2) as ex: print(*ex.map(one, M), sep="\n")
