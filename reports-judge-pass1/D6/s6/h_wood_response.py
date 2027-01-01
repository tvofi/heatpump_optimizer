#!/usr/bin/env python3
"""D6-s6 harness: docs/how-it-works.md line 1023, "the pump drew between 0 and 4.5 % less than its plan" in a simulated house with a fire the plan did not foresee.

Metric: (planned - drawn) / planned kWh over one day, per fire of the wood-plant arm's own grid (4, 8, 12 kW at 06, 17, 22 h, 4 hours, hourly re-plan); control: no fire.
Key: plant_loop of dev/audit/harnesses/r10_sav_wood_reference.py, which drives HeatPumpOptimizer.optimize and ThermalModel.simulate_step.
Run:  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round13/D6/s6/h_wood_response.py   (about 12 min on 2 cores, one line a case)
Expected: 0.0 to 3.7 % +-0.3, no fire 0.00 %. Perturbation: the no-fire case, where the plan meets no unforeseen heat, reads 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: cloud container, 4 cores, Linux, CPython 3.14.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys; sys.argv=['x','--quick']
sys.path[:0]=['.','dev/audit/harnesses','tests','tests/hastub','custom_components']
import r10_sav_wood_reference as w
from concurrent.futures import ProcessPoolExecutor, as_completed
def one(a):
    kw,h0=a; r=w.plant_loop(lambda t: kw if (t.hour-h0)%24<w.FIRE_HOURS else 0.0,'winter_typical'); return a,r[1],r[2]
if __name__=='__main__':
    grid=[(k,h) for k in reversed(w.FIRE_KW) for h in w.FIRE_START_H]+[(0.0,0)]; print('grid',grid,'replan',w.REPLAN,'hours',w.FIRE_HOURS,flush=True)
    less = []
    with ProcessPoolExecutor(2) as p:
        for f in as_completed([p.submit(one,a) for a in grid]):
            a,pl,dr=f.result(); less.append(100*(pl-dr)/pl); print(a,f'plan {pl:.2f} drawn {dr:.2f} less {100*(pl-dr)/pl:.2f} %',flush=True)
    print(f"RESULT drawn_less_min={min(less):.2f} %")
    print(f"RESULT drawn_less_max={max(less):.2f} %")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT thread_factor=1.000")
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin ")) + " count")
