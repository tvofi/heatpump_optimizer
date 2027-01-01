#!/usr/bin/env python3
"""D6-s3: en.json's meter-dependent sentences on every combination of the install levels that decide them.

Metric: per sentence, the installs (of the full grid) where thermal_model:probe_install delivers otherwise.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s3/capability_grid.py
Expected (exact): violations 0 for every sentence but heat_meter_sees_dhw_off, see REPORT.md.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: cloud box B3, 4 cores, Linux.
Perturbation: InstallCapability.cop_measured reading heat_sees_dhw for a COP sensor too takes that count to 0 (--perturb).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import itertools, sys, time
from unittest import mock
sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa: E402,F401
from custom_components.heatpump_optimizer import const as c, thermal_model as T  # noqa: E402

POWER = {"none": {}, "meter": {c.CONF_POWER_ENTITY: "sensor.p"}, "estimate": {c.CONF_POWER_ENTITY: "sensor.p", c.CONF_POWER_SOURCE: "estimate"},
         "auto_id": {c.CONF_POWER_ENTITY: "sensor.estimated_power"}}
HEAT = {"none": {}, "thermal": {c.CONF_THERMAL_POWER_ENTITY: "sensor.h"}, "thermal_estimate": {c.CONF_THERMAL_POWER_ENTITY: "sensor.h", c.CONF_THERMAL_POWER_SOURCE: "estimate"},
        "flow": {k: f"sensor.f{i}" for i, k in enumerate(T.FLOW_HEAT_KEYS)}, "counter": {c.CONF_HEAT_ENERGY_ENTITY: "sensor.q"},
        "counters": {c.CONF_HEAT_ENERGY_ENTITY: "sensor.q", c.CONF_ENERGY_ENTITY: "sensor.e"}}
COP = {"none": {}, "meter": {c.CONF_COP_ENTITY: "sensor.c"}, "estimate": {c.CONF_COP_ENTITY: "sensor.c", c.CONF_COP_SOURCE: "estimate"}}
SEES = {"off": {}, "on": {c.CONF_HEAT_METER_SEES_DHW: True}}
CSEES = {"unset": {}, "off": {c.CONF_COP_SEES_DHW: False}, "on": {c.CONF_COP_SEES_DHW: True}}
if "--perturb" in sys.argv:
    real = T.InstallCapability.cop_measured
    mock.patch.object(T.InstallCapability, "cop_measured", lambda s, dhw: real(s, dhw) and (s.heat_sees_dhw or not dhw)).start()
t0, h0 = time.process_time(), time.thread_time()
bad, first, n = {}, {}, 0
for (p, pc), (h, hc), (k, kc), (s, sc), (q, qc) in itertools.product(POWER.items(), HEAT.items(), COP.items(), SEES.items(), CSEES.items()):
    i = T.probe_install({**pc, **hc, **kc, **sc, **qc}); n += 1
    space, dhw = i.cop_measured(False), i.cop_measured(True)
    real_ratio = {"counters": True, "thermal": p == "meter", "flow": p == "meter"}.get(h, False)
    for name, ok in {
        "metered_heat_over_metered_power_only (no COP sensor)": k != "none" or space == real_ratio,
        "thermal_estimate_never_measured (no COP sensor)": not (k == "none" and h == "thermal_estimate") or not space,
        "auto_reads_estimat_id_as_estimate": not (k == "none" and p == "auto_id" and h in ("thermal", "flow")) or not space,
        "cop_estimate_not_graded": k != "estimate" or not (space or dhw),
        "cop_sees_dhw_unset_follows_heat_flag": not (k == "meter" and q == "unset") or dhw == (s == "on"),
        "thermal_outranks_flow": h != "thermal" or not i.flow_heat,
        "heat_meter_sees_dhw_off": s == "on" or not dhw,
    }.items():
        bad.setdefault(name, 0)
        if not ok:
            bad[name] += 1; first.setdefault(name, (p, h, k, s, q))
print(f"RESULT installs={n} installs")
for name, m in bad.items():
    print(f"RESULT violations[{name}]={m} installs" + (f"  first (power, heat, cop, heat_sees_dhw, cop_sees_dhw)={first[name]}" if m else ""))
print(f"RESULT thread_factor={(time.process_time() - t0) / max(time.thread_time() - h0, 1e-9):.3f} ratio\nRESULT load1={os.getloadavg()[0]:.2f} load")
print(f"RESULT swapins={next(int(l.split()[1]) for l in open('/proc/vmstat') if l.startswith('pswpin'))} pages")
