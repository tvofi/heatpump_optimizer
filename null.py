"""Ceilings far above the rooms against no ceilings, the same power: the design's metamorphic test, by split of the heat."""
from house import *
import json
K = int(sys.argv[1]); b = settle(build(K, "cool", "winter_cold")); s = House(b); x = s.today; far = np.full((4, K), 90.0); out = dict(K=K)
for split in ("share", "ua"):
    for u in ("name", "first"):
        s.conf.update(split=split, uas=b["ua_" + u]); out[f"{split}/{u}"] = dict(dJ=float(f"{s.J(x, far) - s.J(x):.2g}"), room_K=float(f"{np.abs(s.air(x, far) - s.air(x)).max():.2g}"))
s.conf.update(split="share", uas=b["ua_name"]); c = np.tile(s.lo + .5, (4, 1)); A = s.air(x, c); worst = -9.
for k in range(K):
    d = c.copy(); d[:, k] -= .5; worst = max(worst, float((s.air(x, d)[k] - A[k]).max()))
out["lower_ceiling_warms_K"] = float(f"{worst:.2g}"); print(json.dumps(out))
