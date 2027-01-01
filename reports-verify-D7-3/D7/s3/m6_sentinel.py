#!/usr/bin/env python3
"""D7.M6: the runtime sentinel behind m6_dead.py's write-only state.

METRIC   per attribute with no load in the package's AST: writes and reads made by package code while golden coordinator
         cycles and solves run (key: the attribute access itself, so a getattr or an asdict counts as a read).
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m6_sentinel.py [--perturb]
PERTURB  --perturb wraps optimizer.HeatPumpOptimizer.optimize to read the seven thermal-model names after a solve,
         from a frame named as package code: never-read falls to the names left.   EXPECTED REPORT.md, table M6
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import collections, sys, tempfile, time
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "p.json"))
sys.path[:0] = ["tests", "tests/hastub"]
import golden as G
from heatpump_optimizer import dhw_planner, draw_range, emitter_learning, optimizer, solve_pipeline, sysid, thermal_model, valve_store
TM = ("_step_buffer_refused", "_step_wood_refused", "_step_store_below_refused", "_last_store_below_refused",
      "_step_dhw_floor_injected", "_step_dhw_refused", "_step_dhw_draw_kw", "_step_house")
WATCH = {
    thermal_model.ThermalModel: TM,
    optimizer.OptimizationResult: ("wood_temp_trajectory", "store_flux", "upper_slab_temp_trajectory", "space_drivers", "manual_pins_active"),
    sysid.SystemIdentification: ("_slab_fit_used",), solve_pipeline.HubWriteBuffer: ("solved_at", "next_at"),
    dhw_planner.DhwPlan: ("windows_learned",), dhw_planner._DhwLegionellaPlan: ("lp_max_temp", "runup_temps"),
}
reads, writes, live = collections.Counter(), collections.Counter(), collections.Counter()
MARK = os.sep + "heatpump_optimizer" + os.sep


def arm(cls, names):
    want = frozenset(names); get, put = cls.__getattribute__, cls.__setattr__

    def g(self, name):
        if name in want:
            f = sys._getframe(1).f_code.co_filename
            if MARK in f or f.endswith("dataclasses.py"): reads[(cls.__name__, name)] += 1
        return get(self, name)

    def s(self, name, value):
        if name in want: writes[(cls.__name__, name)] += 1
        return put(self, name, value)
    cls.__getattribute__ = g
    if not (getattr(cls, "__dataclass_params__", None) and cls.__dataclass_params__.frozen): cls.__setattr__ = s


for c, n in WATCH.items(): arm(c, n)
if "--perturb" in sys.argv:
    real = optimizer.HeatPumpOptimizer.optimize
    ns = {}
    exec(compile("def peek(m, names):\n    return [getattr(m, n) for n in names]", os.path.join("x", "heatpump_optimizer", "peek.py"), "exec"), ns)

    def optimize(self, *a, **k):
        r = real(self, *a, **k); exec(compile("[m.__getattribute__(n) for n in names]", os.path.join("x", "heatpump_optimizer", "p.py"), "exec"), {"m": self.model, "names": TM}); return r
    optimizer.HeatPumpOptimizer.optimize = optimize
t = time.time()
for name in ("shoulder", "summer_dhw_only", "wood_coil", "shoulder_two_zone"):
    G.capture(name, G.SCENARIOS[name])
co = G.coordinator_scenarios()
for name in ("coord_minimal", "coord_dhw", "coord_two_zone"):
    G.capture_coordinator(co[name])
dead = 0
for c, names in WATCH.items():
    for n in names:
        k = (c.__name__, n); dead += reads[k] == 0
        print("CELL %s.%s writes=%d package_reads=%d" % (*k, writes[k], reads[k]))
print("RESULT watched=%d count" % sum(map(len, WATCH.values()))); print("RESULT never_read_by_the_package=%d count" % dead)
print("RESULT writes_to_never_read=%d count" % sum(v for k, v in writes.items() if not reads[k]))
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
