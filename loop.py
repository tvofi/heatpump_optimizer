"""Event-loop cost per timed cycle of a replayed day (cwd = a tree root).

  loop.py time <fixture> <memo dir>            one plain run: mean loop ms, ruler ms, per cycle
  loop.py prof <fixture> <memo dir> <out.pst>  the same cycles under cProfile, loop thread only

The solver's answers are kept on disk by the bytes of the job, so a second run repeats the
loop's work without the solves. A job seen for the first time is solved. The solver runs in
an executor job, which the lane takes off the loop's clock, so the memo changes nothing that is read here.
"""
import sys, os, json, time, hashlib, pathlib, io, cProfile, pstats, tracemalloc
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
mode, fixture, memo = sys.argv[1:4]; memo = pathlib.Path(memo); memo.mkdir(parents=True, exist_ok=True)
import replay, harness
from heatpump_optimizer import coordinator as CM
S = {"hit": 0, "miss": 0}
serve = replay.InProcessWorker.serve
def _serve(self, job):
    p = memo / hashlib.sha256(job).hexdigest()
    if p.exists():
        S["hit"] += 1; self.stdout.seek(0); self.stdout.truncate(); self.stdout.write(p.read_bytes()); self.stdout.seek(0); return
    S["miss"] += 1; serve(self, job); p.write_bytes(self.stdout.getvalue())
replay.InProcessWorker.serve = _serve
LOOP = []; TOT = [None]
figs = replay.cost_figures
def _figs(cycle_cpu, ref_cpu, peaks, loop_cpu, loop_ref):
    LOOP.append((list(loop_cpu), sorted(loop_ref)[len(loop_ref) // 2])); return figs(cycle_cpu, ref_cpu, peaks, loop_cpu, loop_ref)
replay.cost_figures = _figs
if mode == "prof":
    K = CM.HeatPumpOptimizerCoordinator; upd = K._async_update_data; cur = [None]
    ex = harness.FakeHass.async_add_executor_job; n = [0]
    async def _upd(self):
        if sys.getprofile() is not None or tracemalloc.is_tracing(): cur[0] = None; return await upd(self)
        cur[0] = cProfile.Profile(); cur[0].enable()
        try: return await upd(self)
        finally: cur[0].disable()
    async def _ex(self, f, *a):
        p = cur[0]
        if p: p.disable()
        try: return await ex(self, f, *a)
        finally:
            if p: p.enable()
    sw = replay.sweep
    def _sw(*a):
        p = cur[0]
        if p is None: return sw(*a)
        p.enable()
        try: return sw(*a)
        finally:
            p.disable(); n[0] += 1; cur[0] = None
            if TOT[0] is None: TOT[0] = pstats.Stats(p)
            else: TOT[0].add(p)
    K._async_update_data = _upd; harness.FakeHass.async_add_executor_job = _ex; replay.sweep = _sw
out = replay.run_fixture(pathlib.Path(f"tests/replay/{fixture}.json").resolve(), None)
if mode == "prof": TOT[0].dump_stats(sys.argv[4])
l, r = LOOP[0]
print(json.dumps({"tree": os.path.basename(os.getcwd()), "fixture": fixture, "loop_ms": round(sum(l) / len(l), 3), "ruler_ms": round(r, 2), "ratio": round(sum(l) / len(l) / r, 4), "cycles": [round(x, 1) for x in l], **S, "profiled": n[0] if mode == "prof" else 0}))
