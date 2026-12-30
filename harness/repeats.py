"""repeats.py <label>...: which one-row walks of a solve walk a plan already walked, in order."""
import sys; labels = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
from heatpump_optimizer import thermal_model as tm
real = tm.ThermalModel.simulate_trajectory_batch; log = []
def go(self, st, P, w, **k):
    names, fr = [], sys._getframe(1)
    while fr and len(names) < 4:
        n = fr.f_code.co_name
        if n not in ("counting_batch", "simulate_trajectory", "wrapped", "<lambda>"): names.append(n)
        fr = fr.f_back
    log.append((np.array(P), k.get("held", True), k.get("full_tracks", True), id(self), names)); return real(self, st, P, w, **k)
tm.ThermalModel.simulate_trajectory_batch = lambda self, initial_state=None, power_matrix=None, weather=None, **k: go(self, initial_state, power_matrix, weather, **k)
import stress
for l in labels:
    c = dict(next(c for c in stress.sweep_combinations() if c["label"] == l)); c.pop("label"); log.clear(); stress.build_case(**c); print("==", l)
    seen = {}
    for j, (P, held, full, mid, names) in enumerate(log):
        for row in P[:1]:
            key = row.tobytes(), held, mid
            if len(P) == 1 or key in seen: print(f"{j:3d} rows={len(P):3d} full={full} model={mid % 9973} first seen at {seen.get(key, '-')}  {' < '.join(names)}")
        for row in P: seen.setdefault((row.tobytes(), held, mid), j)
