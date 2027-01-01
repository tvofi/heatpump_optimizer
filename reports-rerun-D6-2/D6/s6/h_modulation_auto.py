#!/usr/bin/env python3
"""D6-s6 harness: German compressor_modulation help, "Automatisch": on/off only for a switch PLUS a set-point without a frequency entity, "alles andere als modulierend".

Metric: wirings (power switch, space set-point, frequency entity: 2^3) where production's automatic answer is not the sentence's.
Key: thermal_model.duty_cycle_realizable(config) (True: planned as a modulating pump) with compressor_modulation auto.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_modulation_auto.py
Expected (exact): auto_disagreements=1 of wirings=8, the switch alone; switch_only_modulates=0.
Perturbation: --perturb lets a switch without a set-point duty-cycle; auto_disagreements 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import itertools, sys, time
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
import harness  # noqa: F401  (installs the package path)
from heatpump_optimizer import const, thermal_model
if "--perturb" in sys.argv:
    _real = thermal_model.InstallCapability.can_duty_cycle
    thermal_model.InstallCapability.can_duty_cycle = lambda self: _real(self) or (not self.on_off and set(self.writes) == {"switch"})
SLOTS = {"switch": {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"},
         "setpoint": {const.CONF_SPACE_SETPOINT_ENTITY: "number.flow", const.CONF_PUMP_DUTY_MODE: "control"},
         "frequency": {const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", const.CONF_FREQ_CONTROL_MODE: "control"}}
wrong, switch_only = [], None
for on in itertools.product((False, True), repeat=3):
    wired = [s for s, x in zip(SLOTS, on) if x]
    config = {const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_AUTO}
    for s in wired: config.update(SLOTS[s])
    said = not ("switch" in wired and "setpoint" in wired and "frequency" not in wired)
    does = thermal_model.duty_cycle_realizable(config)
    print("INFO", wired or "nothing wired", "writes", thermal_model.probe_install(config).writes, "sentence modulates", said, "code", does)
    if said != does: wrong.append(wired)
    if wired == ["switch"]: switch_only = does
print(f"RESULT auto_disagreements={len(wrong)} count")
print("RESULT wirings=8 count")
print(f"RESULT switch_only_modulates={int(switch_only)} count")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
