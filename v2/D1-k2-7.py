"""V2 for D1-k2-7: call defrost.DefrostDerate.from_dict directly on hand-made records whose
frost-band bucket was learned at 0.70 (counts 20). Arms: healthy v1; v1 with the factors grid
missing one row / one row a dict / one row one cell short; and the same three on a v2 record
(duty grids present and healthy). Metric per arm: loaded factor of that bucket, max |loaded-1.0|
over the grid, WARNING count, INFO 'are kept' count, migrated flag."""
import copy, logging
from heatpump_optimizer import defrost as d
recs = []
class H(logging.Handler):
    def emit(self, r): recs.append(r)
lg = logging.getLogger(d.__name__); lg.addHandler(H()); lg.setLevel(logging.DEBUG)
nt, nh = len(d.TEMP_EDGES) - 1, len(d.HUMIDITY_EDGES) - 1
T, Hh = nt // 2, nh - 1
fac = [[1.0] * nh for _ in range(nt)]; fac[T][Hh] = 0.70
cnt = [[0] * nh for _ in range(nt)]; cnt[T][Hh] = 20
v1 = {"version": 1, "factors": fac, "counts": cnt}
v2 = dict(v1, version=2, **{k: v for k, v in d.DefrostDerate().as_dict().items() if k.startswith("duty")})
def muts(base):
    a = copy.deepcopy(base); a["factors"] = a["factors"][:-1] if T != nt - 1 else a["factors"][1:]
    b = copy.deepcopy(base); b["factors"][0] = {"x": 1}
    c = copy.deepcopy(base); c["factors"][0] = c["factors"][0][:-1]
    return {"drop_row": a, "row_dict": b, "row_short": c}
arms = {"v1_healthy": v1, **{"v1_" + k: v for k, v in muts(v1).items()},
        "v2_healthy": v2, **{"v2_" + k: v for k, v in muts(v2).items()}}
for name, rec in arms.items():
    recs.clear()
    inst = d.DefrostDerate.from_dict(copy.deepcopy(rec))
    w = sum(r.levelno >= logging.WARNING for r in recs)
    kept = sum(r.levelno == logging.INFO and "are kept" in r.getMessage() for r in recs)
    dev = max(abs(f - 1.0) for row in inst.factors for f in row)
    print(f"V2 {name}: frost_factor={inst.factors[T][Hh]:.2f} max_dev={dev:.2f} warnings={w} info_kept={kept} migrated={int(bool(inst.migrated))}")
