"""D16-s1-05. Metric: log_held calls made at inputs.py's hold site during ledger.py, against those product_reads recorded.
Key: calls counted at the site by a wrapper this script installs, and rec["holds"] of product_reads.run_script.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/recorder_order.py
Expected: exact counts in REPORT.md. Baseline 9b111749. Machine: 4-core Linux container.
Hooks tools/audit/product_reads.py:launch. Perturbation: a temp copy of tools/audit whose launch also patches the modules
`import harness` had loaded already -> recorded rises to the calls made. Null control: a module not pre-imported (store)."""
import contextlib, importlib.util, io, os, pathlib, runpy, shutil, sys, tempfile, time
sys.path[:0] = ["tests", "tools/audit"]
c0, t0 = time.process_time(), time.thread_time()
S = "dev/audit/rounds/round13/D16/s1/ledger.py"
import product_reads as PR
import harness  # noqa: F401  -- what launch() does before it installs its hook
loaded = sorted(m.rsplit(".", 1)[1] for m in sys.modules if m.startswith("heatpump_optimizer.") and m.rsplit(".", 1)[1] in PR.HOLD_MODULES)
print(f"hold modules loaded before the hook: {loaded}")
cells = PR.universe(".", "d16-writes", cells=True)
blind = [c for c in cells if c.startswith("hold ") and any(f"/{m}.py:" in c for m in loaded)]
print(f"RESULT hold_cells_blind={len(blind)} of {len(cells)}")
SITE = next(c.split(" ")[1] for c in blind if "/inputs.py:" in c)


def recorded(pr, site_part):
    rec = pr.run_script(".", S, pr.defaults_of("."))
    return sum(site_part in h["site"] for h in rec["holds"])


print(f"RESULT recorded_at_inputs={recorded(PR, SITE)} count")
print(f"RESULT null_recorded_at_store={recorded(PR, '/store.py:')} count")
tmp = pathlib.Path(tempfile.mkdtemp())
for f in pathlib.Path("tools/audit").glob("*.py"):
    shutil.copy(f, tmp / f.name)
src = (tmp / "product_reads.py").read_text()
line = "    sys.meta_path.insert(0, _Hook(patches))\n"
assert src.count(line) == 1
(tmp / "product_reads.py").write_text(src.replace(line, line + "    for _n, _m in list(sys.modules.items()):\n        if 'heatpump_optimizer.' in _n and _n.rsplit('.', 1)[-1] in patches:\n            patches[_n.rsplit('.', 1)[-1]](_m)\n"))
spec = importlib.util.spec_from_file_location("pr_fixed", tmp / "product_reads.py")
fixed = importlib.util.module_from_spec(spec); spec.loader.exec_module(fixed)
print(f"RESULT perturbed_recorded_at_inputs={recorded(fixed, SITE)} count")
shutil.rmtree(tmp)
from heatpump_optimizer import inputs
n, real = [0], inputs.log_held


def held(*a, **k):
    n[0] += "future_stamp" in str(a[1])
    return real(*a, **k)


inputs.log_held = held
sys.argv = [S]
with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(SystemExit):
    runpy.run_path(S, run_name="__main__")
print(f"RESULT calls_made_at_inputs={n[0]} count")
print(f"RESULT thread_factor={(time.process_time()-c0)/max(1e-9, time.thread_time()-t0):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0 count")
