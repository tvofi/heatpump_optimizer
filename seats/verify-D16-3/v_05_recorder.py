"""V2 (independent) harness for D16-s3-05. Metric: HOLD_MODULES whose `log_held` is NOT the operation read's recorder
once the unmodified `product_reads.launch` runs a script, and the events the read keeps of one deliberate hold per module.
Run from the worktree's root: PYTHONPATH=tests/hastub python3 <this file>
Null: the modules the recorder does reach. Perturbation: launch's source with already-loaded modules patched as the hook goes in."""
import json, os, subprocess, sys, tempfile
PROBE = '''
import importlib, json, os, sys
sys.path.insert(0, "tests")
import product_reads_names as names
miss, seen = [], []
for m in names.MODULES:
    mod = importlib.import_module("heatpump_optimizer." + m)
    f = getattr(mod, "log_held", None)
    if f is None: miss.append(m + "(no log_held)"); continue
    (seen if f.__code__.co_filename.endswith("product_reads.py") else miss).append(m)
    exec(compile("log_held(Owner(), 'probe', True, 'probe')", mod.__file__, "exec"), dict(vars(mod), Owner=type("O", (), {})))
json.dump([miss, seen], open(names.OUT, "w"))
'''
def run(fix):
    sys.path.append("tools/audit"); import product_reads as pr
    src = open(pr.__file__).read(); a = "    sys.meta_path.insert(0, _Hook(patches))\n"; assert src.count(a) == 1
    if fix: src = src.replace(a, a + "    for _k, _p in patches.items():\n        _m = sys.modules.get('heatpump_optimizer.' + _k)\n        if _m is not None: _p(_m)\n")
    with tempfile.TemporaryDirectory() as d:
        q = lambda n: os.path.join(d, n)
        open(q("probe.py"), "w").write(PROBE); open(q("product_reads_names.py"), "w").write(f"MODULES={pr.HOLD_MODULES!r}\nOUT={q('o.json')!r}\n")
        json.dump({"repo": os.getcwd(), "script": q("probe.py"), "defaults": pr.defaults_of(os.getcwd()), "out": q("rec.json")}, open(q("spec.json"), "w"))
        open(q("child.py"), "w").write(f"import json,sys\nsys.path.append({os.path.dirname(os.path.abspath(pr.__file__))!r})\ng={{'__name__':'c','__file__':{os.path.abspath(pr.__file__)!r}}}\nexec(compile({src!r},{os.path.abspath(pr.__file__)!r},'exec'),g)\ng['launch'](json.load(open({q('spec.json')!r})))\n")
        r = subprocess.run([sys.executable, q("child.py")], capture_output=True, text=True, timeout=100)
        if r.returncode: raise SystemExit(r.stderr[-1500:])
        rec = json.load(open(q("rec.json")))
        if rec["error"]: raise SystemExit("probe: " + rec["error"])
        return *json.load(open(q("o.json"))), len(rec["holds"])
for fix in (False, True):
    miss, seen, n = run(fix); t = "perturbed" if fix else "tree"
    print(f"RESULT v05_{t}_modules_unrecorded={len(miss)}  # {miss}"); print(f"RESULT v05_{t}_modules_recorded={len(seen)}"); print(f"RESULT v05_{t}_probe_events={n}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
