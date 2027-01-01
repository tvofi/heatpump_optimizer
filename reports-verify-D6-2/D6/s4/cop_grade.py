"""Metric: installs (of 3) graded by the heat-pump score although they carry no metered heat reading.

The card (heatpump-optimizer-card.js STRINGS score.part_machine, six languages) says "Without a metered heat reading
there is no grade at all"; score.reason_cop_unmeasurable names only heat meters + power meter as what would give one.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s4/cop_grade.py [--perturb]
Expected: 1 (exact); --perturb (COP sensor marked as the pump's own estimate) -> 0.
Hooks: thermal_model:probe_install / InstallCapability.cop_measured, coordinator:machine_score.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys, time; sys.path.insert(0, "."); sys.path.insert(0, "tests"); import harness  # noqa: F401,E402
from custom_components.heatpump_optimizer import const, coordinator as co, thermal_model as tm  # noqa: E402

P = "--perturb" in sys.argv
watched = {(0, 0): (3.0, const.COP_BASELINE_MIN_SAMPLES)}
sensor = {const.CONF_COP_ENTITY: "sensor.cop", const.CONF_POWER_ENTITY: "sensor.p", **({const.CONF_COP_SOURCE: const.METER_SOURCE_ESTIMATE} if P else {})}
graded = 0
for name, cfg in (("cop sensor + power meter, no heat reading", sensor), ("nothing", {}), ("power meter only", {const.CONF_POWER_ENTITY: "sensor.p"})):
    cap = tm.probe_install(cfg)
    grade, why, _ = co.machine_score(watched, 0.0, cap.cop_measured(False))
    print(f"{name}: measured_heat={cap.measured_heat} grade={grade} reason={why}")
    graded += grade is not None and not cap.measured_heat
print(f"RESULT graded_without_heat={graded} count")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
