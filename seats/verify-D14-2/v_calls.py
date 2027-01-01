"""verify-D14-2 / D14-s3-06 (own harness): work per replayed cycle, by sys.monitoring (not cProfile), and where it grew.
Metric: PY_START events in package code inside _async_update_data only (setup excluded), per cycle; and calls of simulate_step-level physics.
Run: cd <audit tree>; PYTHONPATH=tests/hastub python3 $HOME/verify-D14-2/v_calls.py <old sha> <new sha> [<new sha> again = null control]
V_CPU=1 reports process CPU ms per cycle instead (no tracer; one commit at a time; provisional).
Each commit's own tree, the newest commit's fixture; counts exact, one process per commit."""
import sys, os, subprocess, tempfile, pathlib, json, statistics as st
CH = r'''
import sys, json, pathlib, io, contextlib, collections, os, time
CPU = os.environ.get('V_CPU')
sys.path[:0] = ["tests", "custom_components", "."]
with contextlib.redirect_stdout(io.StringIO()): import stress, replay
import tracemalloc; tracemalloc.start = lambda *a: None; tracemalloc.stop = lambda: None; tracemalloc.get_traced_memory = lambda: (0, 0); sys.setprofile = lambda f: None
stress.reference_solve = lambda *a, **k: (1.0, 1.0); replay.reference_loop = lambda *a, **k: 1.0
from heatpump_optimizer import coordinator as cm
n = collections.Counter(); per = []; m = sys.monitoring; m.use_tool_id(4, "v")
def start(code, off):
    if "heatpump_optimizer" not in code.co_filename: return m.DISABLE
    n[code.co_name] += 1
m.register_callback(4, m.events.PY_START, start); real = cm.HeatPumpOptimizerCoordinator._async_update_data
async def upd(self):
    if CPU:
        t = time.process_time()
        try: return await real(self)
        finally: per.append(1000 * (time.process_time() - t))
    b = sum(n.values()); m.set_events(4, m.events.PY_START)
    try: return await real(self)
    finally: m.set_events(4, 0); per.append(sum(n.values()) - b)
cm.HeatPumpOptimizerCoordinator._async_update_data = upd
with contextlib.redirect_stdout(io.StringIO()): replay.run_fixture(pathlib.Path(sys.argv[1]), None)
json.dump([per, n], open("o.json", "w"))'''
e = dict(os.environ, HASTUB_TZ="Europe/Stockholm", PYTHONPATH="tests/hastub", PYTHONHASHSEED="0", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"); P = []
FX, HRS = os.environ.get("V_FX", "synthetic-dhw-only"), float(os.environ.get("V_HOURS", "0"))  # V_FX=install-away V_HOURS=1.5: the recorded install
fix = subprocess.run(["git", "show", sys.argv[2] + f":tests/replay/{FX}.json"], capture_output=True, check=True).stdout
if HRS:
    from datetime import datetime, timedelta
    j = json.loads(fix); j["window"]["end"] = (datetime.fromisoformat(j["window"]["start"]) + timedelta(hours=HRS)).isoformat(); fix = json.dumps(j).encode()
for c in sys.argv[1:]:
    d = pathlib.Path(tempfile.mkdtemp()); subprocess.run(f"git archive {c} custom_components tests tools | tar -x -C {d}", shell=True, check=True); (d / f"tests/replay/{FX}.json").write_bytes(fix)
    P.append((c, d, subprocess.Popen([sys.executable, "-c", CH, f"tests/replay/{FX}.json"], cwd=d, env=e, stderr=subprocess.PIPE, text=True)))
    if os.environ.get('V_CPU'): P[-1][2].wait()
O = []
for c, d, p in P:
    err = p.communicate()[1]
    if p.returncode: print("FAILED", c[:10], err[-800:]); continue
    per, n = json.loads((d / "o.json").read_text()); O.append((c, per, n)); print(f"RESULT {c[:10]} cycles={len(per)} total={sum(per)} median={st.median(per):.0f} max={max(per)}")
if len(O) > 1:
    a, b = O[0][1], O[1][1]; r = [y / x for x, y in zip(a, b)]; print(f"RESULT growth total={sum(b) / sum(a):.4f} median_of_cycles={st.median(r):.4f} leave-one-cycle-out={min((sum(b) - y) / (sum(a) - x) for x, y in zip(a, b)):.4f}-{max((sum(b) - y) / (sum(a) - x) for x, y in zip(a, b)):.4f}")
    o, w = O[0][2], O[1][2]
    for k in ("step_nodes", "simulate_step", "store_step", "zone_loss", "nzone_active", "_build_data_dict", "_lbfgsb", "objective"): print(f"  {k}: {o.get(k, 0)} -> {w.get(k, 0)}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0 (counts only)")
