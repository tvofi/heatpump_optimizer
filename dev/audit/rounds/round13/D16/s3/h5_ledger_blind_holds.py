"""D16-s3-05. Metric: hold events the operation read records at inputs.py's hold site (InputReader._age_gate) over one
run of cells.py, in which that site runs (site_calls counts the calls themselves in the same run's child).
Key: records in the launcher's `holds` list whose site is the one enumerate.py d16-writes prints.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h5_ledger_blind_holds.py [--perturb]
Expected: recorded=0, blind_cells=42, null_recorded_arbiter>0; exact zero. --perturb: recorded>0.
Hooks tools/audit/product_reads.py:launch (and pump_arbiter's site as the null control, which it does record).
Perturbation, in memory: launch also patches the modules `import harness` had already loaded when its hook went in."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import clocks, tail
sys.path.append(os.path.join(os.getcwd(), "tools", "audit"))
import product_reads as pr

SCRIPT = "dev/audit/rounds/round13/D16/s3/cells.py"
ANCHOR = "    sys.meta_path.insert(0, _Hook(patches))\n"
EXTRA = ("    for _n, _m in list(sys.modules.items()):\n        if 'heatpump_optimizer.' in _n and _n.rsplit('.', 1)[-1] in patches:\n"
         "            patches[_n.rsplit('.', 1)[-1]](_m)\n")
COUNT = ("    import heatpump_optimizer.inputs as _i\n    _g = _i.InputReader._age_gate\n    _c = [0]\n"
         "    def _counted(*a, **k):\n        _c[0] += 1\n        return _g(*a, **k)\n    _i.InputReader._age_gate = _counted\n"
         "    rec['site_calls'] = _c\n")


def child(perturb):
    src = open(pr.__file__).read()
    assert src.count(ANCHOR) == 1
    src = src.replace(ANCHOR, ANCHOR + (EXTRA if perturb else "") + COUNT)
    with tempfile.TemporaryDirectory() as d:
        out, spec = os.path.join(d, "rec.json"), os.path.join(d, "spec.json")
        json.dump({"repo": os.getcwd(), "script": SCRIPT, "defaults": pr.defaults_of(os.getcwd()), "out": out}, open(spec, "w"))
        code = os.path.join(d, "run.py")
        open(code, "w").write(f"import json, sys\nsys.path.append({os.path.dirname(pr.__file__)!r})\nsrc = {src!r}\n"
                              f"g = {{'__name__': 'pr_child', '__file__': {pr.__file__!r}}}\n"
                              f"exec(compile(src, {pr.__file__!r}, 'exec'), g)\ng['launch'](json.load(open({spec!r})))\n")
        done = subprocess.run([sys.executable, code], capture_output=True, text=True, timeout=120)
        if done.returncode:
            raise SystemExit(done.stderr[-2000:])
        return json.load(open(out))


if __name__ == "__main__":
    t = clocks()
    rec = child("--perturb" in sys.argv)
    items = pr.universe(os.getcwd(), "d16-writes", cells=True)
    early = [m for m in ("inputs", "log_latch") if m in pr.HOLD_MODULES]
    at = [e for e in rec["holds"] if "/inputs.py:" in e["site"]]
    print(f"RESULT recorded={len(at)} events")
    print(f"RESULT site_calls={rec['site_calls'][0]} calls")
    print(f"RESULT blind_cells={sum(any(f'/{m}.py:' in i for m in early) and i.startswith('hold ') for i in items)} cells")
    print(f"RESULT null_recorded_arbiter={sum('/pump_arbiter.py:' in e['site'] for e in rec['holds'])} events")
    print(f"RESULT script_error={rec['error']}")
    tail(t)
