#!/usr/bin/env python3
"""Metric: package-code reads, at run time, of the members unread.py lists: a sentinel for a dynamic read it cannot see.

Each owning class gets a ``__getattribute__`` that records a read of a listed member and the module that made it; the six
golden coordinator scenarios run construction, capture and one full update cycle, solve included. A control member per
class (one the package does read) must be seen, or that class was not driven and proves nothing.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1/read_sentinel.py
Instrumented: optimizer.py:OptimizationResult and the other owners' __getattribute__.
Perturbation: --perturb reads result.store_flux once from a frame compiled as a package module: reads rise from 0 to 1.
Baseline 9b111749; Linux x86_64. Expected: 0 reads, exact; the control counts vary with the solve.
"""
import asyncio
import collections
import datetime
import importlib
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import lib  # noqa: E402
sys.path[:0] = ["custom_components"]
import golden  # noqa: E402
from heatpump_optimizer import coordinator as CO  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

WATCH = {
    ("optimizer", "OptimizationResult"): ("manual_pins_active space_drivers store_flux upper_slab_temp_trajectory wood_temp_trajectory", "schedule"),
    ("dhw_planner", "DhwPlan"): ("windows_learned", None),
    ("quiet_windows", "QuietCompose"): ("silent_dropped", None),
    ("solve_gate", "SolveGate"): ("recovered", "reason"),
    ("sysid", "SysIdResult"): ("sensor_drift_c_per_h", None),
    ("sysid", "SystemIdentification"): ("_slab_fit_used", None),
    ("emitter_learning", "EmitterLearner"): ("_last_separable", None),
    ("thermal_model", "ThermalModel"): ("_last_store_below_refused _step_buffer_refused _step_store_below_refused _step_wood_refused "
                                        "_step_dhw_draw_kw _step_dhw_floor_injected _step_dhw_refused _step_house", "params"),
}
reads, control, touched = collections.Counter(), collections.Counter(), collections.Counter()


def watch(cls, names, key):
    plain = cls.__getattribute__

    def get(self, name):
        if not name.startswith("__"):
            fr = sys._getframe(1)
            if "heatpump_optimizer" in fr.f_code.co_filename and "/rounds/" not in fr.f_code.co_filename:
                (reads if name in names else control)[(key, name) if name in names else key] += 1
        return plain(self, name)
    cls.__getattribute__ = get


for (mod, name), (names, _c) in WATCH.items():
    watch(getattr(importlib.import_module(f"heatpump_optimizer.{mod}"), name), set(names.split()), name)
K, last = CO.HeatPumpOptimizerCoordinator, {}
init = K.__init__


def keep(self, *a, **k):
    last["co"] = self
    init(self, *a, **k)


K.__init__ = keep
ok, errors = 0, []
only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
for sc, cfg in golden.coordinator_scenarios().items():
    if only and sc != only:
        continue
    dt_util.DEFAULT_TIME_ZONE = datetime.timezone.utc
    dt_util.freeze(golden.START)
    try:
        golden._capture_coordinator(cfg)
        co = last["co"]

        async def priced():
            return None
        co._fetch_tibber_prices = priced
        asyncio.run(co._async_update_data())
        ok += co._optimization_result is not None
        if "--perturb" in sys.argv and co._optimization_result is not None:
            exec(compile("r.store_flux", "custom_components/heatpump_optimizer/x.py", "exec"), {"r": co._optimization_result})
    except Exception as e:  # noqa: BLE001 -- printed and counted
        errors.append((sc, repr(e)[:200]))
    finally:
        dt_util.freeze(None)
for e in errors:
    print("  RUN-ERROR", e)
print("  reads of the listed members:", dict(reads))
print("  other reads per owner (0 = not driven, proves nothing):", {n: control[n] for _m, n in WATCH})
lib.result("cycles_with_a_plan", ok)
lib.result("run_errors", len(errors))
lib.result("reads_of_unread_members", sum(reads.values()))
lib.result("owners_driven", sum(control[n] > 0 for _m, n in WATCH))
lib.result("owners", len(WATCH))
lib.tail()
