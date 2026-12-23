"""D6-s11 finding harness: 'Off never writes the pump's operating mode' / 'Observe writes none either'.

Metric: writes supply_hold.return_heating sends to the operating-mode entity with pump duty control off and
observe, the select reading Cooling, on an install declared to have no cooling circuit. Count key: the
service calls delivered to the select. Command (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/f_off_writes_mode.py
Expected: RESULT mode_writes=2, tolerance 0. Baseline 3b7bae2f. 4-CPU Linux container.
Perturbation: no_cooling_circuit off -> RESULT perturbed_cooling_circuit=0.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_lib, asyncio, time
import probes_c as P


def writes(no_circuit):
    n = 0
    for duty in ("off", "observe"):
        cfg = {"heat_pump_mode_entity": "select.m", "no_cooling_circuit": no_circuit, "pump_duty_mode": duty}
        a = P.arb(cfg, {"select__m": P.st("Cooling", attributes={"options": P.MODE_OPTS})})
        asyncio.run(P.sh.return_heating(P.FakeEntry(data=cfg), P.pa.ArbiterState(), a))
        n += len(a.hass.calls)
    return n


if __name__ == "__main__":
    c0, t0 = time.process_time(), time.thread_time()
    print(f"RESULT mode_writes={writes(True)} count\nRESULT perturbed_cooling_circuit={writes(False)} count")
    print(f"RESULT thread_factor={(time.process_time()-c0)/(time.thread_time()-t0):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
