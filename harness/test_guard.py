"""A fault in the comparison costs the saving's interval, never the energy's; and the diagnosis of the interval is given no rain.
Run from a prototype's tree as month.py: one day of the whole update cycle (cycle_loop.py), the settling made to raise; then the same with it whole."""
import contextlib, io, runpy, sys
from pathlib import Path
import heatpump_optimizer.coordinator as cm
from heatpump_optimizer import ledger as L, saving_house as SH
booked, planned, add, capture, settled = {}, set(), L.MonthlyLedger.add, cm.HeatPumpOptimizerCoordinator._capture_diagnosis_inputs, SH.settled
def counted(self, when, name, **k): booked[name] = booked.get(name, 0.0) + k.get("kwh", 0.0); return add(self, when, name, **k)
def seen(self):
    got = capture(self); planned.update((got or {}).get("planned", {})); return got
def broken(*a, **k): raise ValueError("made to fail")
L.MonthlyLedger.add, cm.HeatPumpOptimizerCoordinator._capture_diagnosis_inputs = counted, seen
res = {}
for name, fn in (("whole", settled), ("broken", broken)):
    booked.clear(); SH.settled = fn; sys.argv = ["cycle_loop.py", "mild", "exact", "room", "1", "0"]
    with contextlib.redirect_stdout(io.StringIO()):
        try: runpy.run_path(str(Path(__file__).with_name("cycle_loop.py")), run_name="__main__")
        except Exception as err: print(err, file=sys.stderr)  # the script's own report needs a saving
    res[name] = dict(booked)
energy = lambda r: round(sum(v for k, v in r.items() if not k.startswith("savings")), 3)
ok = energy(res["broken"]) == energy(res["whole"]) > 0 and "savings_baseline" in res["whole"] and "savings_baseline" not in res["broken"]
print("ok  " if ok else "FAIL", "energy booked, whole and broken:", energy(res["whole"]), energy(res["broken"]), "; savings lines when broken:", sorted(k for k in res["broken"] if k.startswith("savings")))
dry = "precipitation" not in planned
print("ok  " if dry else "FAIL", "the diagnosis is given", sorted(planned))
sys.exit(not (ok and dry))
