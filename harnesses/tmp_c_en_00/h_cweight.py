"""D6 c_en_00: comfort_weight sweep through tests/stress.py:build_case (winter, one zone, no DHW).
Prints, per weight, the plan's mean |room - comfort target| (K), the room range, and predicted cost.
Claim (en.json thermal comfort_weight): ~5 drifts freely inside the range (biggest savings), 10 noticeably
closer to target, 20+ almost like an ordinary thermostat. Run from tree root: PYTHONPATH=tests/hastub python3 h_cweight.py"""
import sys, os, functools, time; sys.path.insert(0,'.'); sys.path.insert(0,'tests')
os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np, stress
orig = stress.OptimizationConfig
rows=[]
for w in (5.0, 10.0, 20.0, 200.0):
    stress.OptimizationConfig = functools.partial(orig, comfort_weight=w)
    t=time.time(); run = stress.build_case(season=sys.argv[1] if len(sys.argv)>1 else 'winter', dhw=False)
    r = run['result']; room = np.asarray(r.room_temp_trajectory, float)
    tgt = run['config'].target_temp
    rows.append((w, float(np.mean(np.abs(room - tgt))), float(room.min()), float(room.max()), float(r.predicted_cost)))
    print('w=%g mean|room-target|=%.3f K room %.2f..%.2f cost %.3f (%.0fs)' % (rows[-1] + (time.time()-t,)))
c5=rows[0][4]; print('cost relative to w=5:', [round(x[4]/c5,3) for x in rows])
