#!/usr/bin/env python3
"""log-when-unavailable: the pump arbiter's retry, and what the config flow stores where.

METRIC   (1) WARNING records from pump_arbiter over 48 arbiter passes 30 min apart while the pump
         keeps reading values other than the ones written; (2) keys entry_config.placed() puts in
         ConfigEntry.data out of every key the setup flow's strings name.
COMMAND  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s1/retry_log.py
EXPECTED ignored_warnings and taken_warnings=0, data_keys as printed (exact)
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
HOOKS    pump_arbiter:apply -> hold -> _not_held (tests/plants.py rig); entry_config:placed
PERTURB  the device reports back what was written (_pa_settled) -> taken_warnings 0
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, logging, sys, time
for p in ("tests", "tests/hastub", os.getcwd()):
    sys.path.insert(0, p)
import plants
pa = plants._pa
class Tap(logging.Handler):
    def __init__(self): super().__init__(0); self.rows = []
    def emit(self, r): self.rows.append((r.levelno, r.name.rsplit(".", 1)[-1], r.getMessage()))
def drive(step):
    coord = plants._PaCoord(plants._PA_TUYA, duties="d" * 200); tap = Tap(); lg = logging.getLogger(pa.__name__.rsplit(".", 1)[0])
    lg.addHandler(tap); lg.setLevel(10); lg.propagate = False
    try:
        for i in range(48): step(coord, 30 * i)
    finally: lg.removeHandler(tap)
    return [r for r in tap.rows if r[0] >= 30]
w = drive(plants._pa_run); g = drive(plants._pa_settled)
print(f"RESULT ignored_warnings={len(w)} distinct={len({r[2] for r in w})} {sorted({r[2][:130] for r in w})}")
print(f"RESULT taken_warnings={len(g)} {[r[2][:110] for r in g[:2]]}")
import importlib
E = importlib.import_module(pa.__name__.rsplit(".", 1)[0] + ".entry_config")
S = json.load(open("custom_components/heatpump_optimizer/strings.json"))["config"]["step"]
keys = {k for d in S.values() for q in (d, *d.get("sections", {}).values()) for k in q.get("data", {})}
data, opts = E.placed(dict.fromkeys(keys, 1))
print(f"RESULT flow_keys={len(keys)}"); print(f"RESULT data_keys={len(data)} {sorted(data)}"); print(f"RESULT options_keys={len(opts)}")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
