"""One gradient batch (97 schedules) and one batch of ceilings (4K+1 rows): ms today, with the law, with C9's lift; Pi ms."""
from house import *
import json
K = int(sys.argv[1]); b = settle(build(K, "mixed", "shoulder")); s = House(b)
x = s.today; rows = np.vstack([x, x + 1e-4 * np.eye(s.n)]); c = np.tile(s.lo + 0.5, (4, 1)); o = s.ref.objective_batch
def t(c=None, f=o, **k):
    v = []
    for _ in range(9):
        s.on(c, **k); a = time.process_time(); f(rows); v.append(time.process_time() - a)
    s.on(); return round(1e3 * s.clk.pi(statistics.median(v)), 1)
out = dict(K=K, today=t(), law=t(c), law_1sub=t(c, n_sub=1), law_no_cop=t(c, cop=False), law_floor=t(c, floor=0.5), law_first=t(c, uas=b["ua_first"]), law_no_share=None)
par = zp.parted; rt_rows = np.tile(c, (4 * K + 1, 1, 1)).reshape(-1, 4 * K)
order = np.concatenate([np.arange(q * K, (q + 1) * K) for q in (3, 2, 1, 0)]); rt_rows[np.arange(1, 4 * K + 1), order] += 1e-3
cc = rt_rows.reshape(-1, 4, K); X = np.tile(x, (4 * K + 1, 1)); v = []
for _ in range(7):
    s.on(cc); a = time.process_time(); o(X); v.append(time.process_time() - a)
s.on(); out["ceil_batch"] = round(1e3 * s.clk.pi(statistics.median(v)), 1); print(json.dumps(out))
