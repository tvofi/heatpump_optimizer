#!/usr/bin/env python3
"""D6-s6 harness: the German write-entity help says the optimizer writes "seinen empfohlenen Zielwert"; is it the recommended one?

Metric: the value written to the valve entity minus the target the "Ventil-Zielwert-Empfehlung" sensor publishes, K,
  for smart_write with a room target of 20 degC entered and a 23 degC comfort maximum; control: no target entered.
Key: number.set_value call of _command_valve_target; valve_target_recommendation.target of _mixing_valve_view.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s6/h_valve_recommendation.py
Expected (exact): written_minus_recommended=-3.0, control_written_minus_recommended=0.0.
Perturbation: --perturb makes the recommendation the entered target; written_minus_recommended 0.0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, dataclasses, sys, time
sys.path[:0] = [os.getcwd(), "tests/hastub", "tests"]
_c0, _t0 = time.process_time(), time.thread_time()
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import mixing_valve
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


def gap(name, **extra):
    config = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
              "max_temperature": 23.0, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", **extra}
    hass = FakeHass({"sensor.indoor": FakeState("21"), "number.valve": FakeState("21")})
    entry = FakeEntry(data=config); entry.entry_id = name
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    asyncio.run(coord._command_valve_target())
    written = [c[2]["value"] for c in hass.services.calls if c[1] == "set_value"][-1]
    shown = coord._mixing_valve_view()["valve_target_recommendation"]["target"]
    print("INFO", name, "written", written, "recommended", shown)
    return float(written) - float(shown)


if "--perturb" in sys.argv:
    _real = mixing_valve.recommend_target
    mixing_valve.recommend_target = lambda **k: dataclasses.replace(_real(**k), target=20.0)
print(f"RESULT written_minus_recommended={gap('entered', mixing_valve_target=20.0):.1f} K")
print(f"RESULT control_written_minus_recommended={gap('unset'):.1f} K")
cpu, thr = time.process_time() - _c0, max(time.thread_time() - _t0, 1e-9)
print(f"RESULT thread_factor={cpu / thr:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
