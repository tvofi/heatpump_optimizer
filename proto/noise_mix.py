"""D2-s3-81 and -82 together: shaped hourly gains read through a noisy room sensor. Run on main and on the spike tree.
Needs the finder's m5_joint_gains.py (handoff/audit-r12-catchup-d2-m5 79c95552) laid over the tree. From the repository root:
  PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import sys
sys.path[:0] = ["dev/audit/rounds/round12/D2/s3-catchup"]
import numpy as np, m5_joint_gains as mj
g = [.8 if h in mj.EVE else .2 for h in range(24)]
for name, kw in (("w0.1", dict(sigma=.1)), ("w0.05", dict(sigma=.05)), ("q0.1", dict(quantum=.1))):
    rows = []
    for sy, sd in ((3., 11), (5., 13), (7., 15)):
        _, p, s, _ = mj.run(g, 1.0, 42, synoptic=sy, seed=sd, **kw)
        rows.append((mj.shape(p) / mj.shape(g), s - 1, np.mean([abs(p[h] - g[h]) for h in mj.DARK])))
    print("RESULT", name, "shape %.3f scale_err %+.4f abs_gain_err %.3f" % tuple(np.mean(rows, 0)), flush=True)
