"""The form of dS. (1) What one instance, a tenth and all of each arm earn at the PIN and earned at round 10's opening, today's weights.
(2) Dose: with size, change and round held, which shape of the arm in a function (none, any, log2, square root, linear) predicts the fixes of
a round LEFT OUT best: Poisson deviance summed over the four rounds, less is better; null = the same with the arm shuffled in size deciles
(median of 40). (3) Parts of the package: fixes per 1000 statement-rounds, and whether the coordinator arms hold inside each part."""
from common import *
import predict as pr
score, _ = scorer(); W = score.weights(); M = load("merges.jsonl")
pin = json.load(open("out/vector_pin.json")); v10 = M[0]["vector_before"]
print("## 1. what today's score pays\n" + f"{'arm':32}{'weight':>7}{'r10':>6}{'PIN':>6}{'first instance':>16}{'last instance':>15}{'a tenth':>9}{'all, r10':>10}{'all, PIN':>10}")
tot = [0, 0]
for a, w in sorted(W.items(), key=lambda k: -k[1] * math.log2(1 + pin[k[0]])):
    t = lambda b, c: w * math.log2((b + 1) / (c + 1)); n, o = pin[a], v10[a]; tot[0] += t(o, 0); tot[1] += t(n, 0)
    print(f"{a:32}{w:7.2f}{o:6}{n:6}" + (f"{t(n, n - 1):16.4f}{t(1, 0):15.2f}{t(n, n - n / 10):9.3f}" if n else f"{'-':>16}{'-':>15}{'-':>9}") + f"{t(o, 0):10.2f}{t(n, 0):10.2f}")
print(f"{'sum':83}{tot[0]:20.2f}{tot[1]:10.2f}")
rows = pr.frame(25, None); r = np.array([ROUNDS.index(x[0]) for x in rows]); st = np.log1p([x[2][1] for x in rows]); y = np.array([len(x[5]) for x in rows], float)
C = np.column_stack([np.ones(len(rows)), st, np.log1p([x[2][2] for x in rows]), np.log1p([x[4] for x in rows])])
SH = {"any": lambda v: (v > 0) * 1.0, "log2": lambda v: np.log2(1 + v), "sqrt": np.sqrt, "linear": lambda v: v * 1.0}
q = np.minimum(9, (np.argsort(np.argsort(st)) * 10 // len(st))); rng = np.random.default_rng(SEED)
def lo(f):
    d = 0
    for k in range(4):
        tr, te = r != k, r == k; X = C if f is None else np.column_stack([C, f / (f.std() or 1)])
        b = poisson(X[tr], y[tr], ridge=0.05); b[0] += math.log(y[te].sum() / np.exp(np.clip(X[te] @ b, -20, 8)).sum())   # each round's own level
        d += deviance(X[te], y[te], b)
    return d
def shuffled(v):
    v = v.copy()
    for k in set(zip(r, q)): i = np.where((r == k[0]) & (q == k[1]))[0]; v[i] = v[rng.permutation(i)]
    return v
base = lo(None); print(f"\n## 2. change in left-out deviance against size and change alone ({base:.1f}); below 0 is better\n{'arm':32}" + "".join(f"{s:>9}" for s in SH) + f"{'shuffled log2':>16}")
for a in ("coord_footprint", "coordinator_multiassigned_attrs", "duplication_copies", "literal_clone_copies", "shape_copies", "hub_solve_writes", "shared_inplace_writes", "reflective_writes", "computed_attr_access", "params_over_10"):
    v = np.array([x[3].get(a, 0) for x in rows], float)
    print(f"{a:32}" + "".join(f"{lo(g(v)) - base:9.1f}" for g in SH.values()) + f"{np.median([lo(np.log2(1 + shuffled(v))) - base for _ in range(40)]):16.1f}")
print("\n## 3. parts\n" + f"{'part':10}{'statements':>11}{'fixes':>7}{'per 1000 st-rounds':>20}   coord_footprint RR per doubling  multi-assigned RR")
P = panels(); solver = {f.split('::')[0] for f in P['pin'] if f.split('::')[0] in ("optimizer.py", "thermal_model.py", "tariff.py", "dhw_planner.py", "fd_gradient.py", "comfort_floor.py", "battery.py", "price_model.py")}
import common; common.SOLVER |= solver
pt = np.array([part(x[1]) for x in rows]); B = np.column_stack([np.ones(len(rows)), r == 1, r == 2, r == 3, st, C[:, 2], C[:, 3]]).astype(float)
for k in ("core", "solver", "config"):
    i = pt == k; s = sum(x[2][1] for x, j in zip(rows, i) if j); out = []
    for a in ("coord_footprint", "coordinator_multiassigned_attrs"):
        v = np.log2([1 + x[3].get(a, 0) for x in rows]); out.append(math.exp(poisson(np.column_stack([B, v])[i], y[i], ridge=0.05)[-1]) if (v[i] > 0).sum() >= 10 else float("nan"))
    print(f"{k:10}{s:11}{y[i].sum():7.0f}{1000 * y[i].sum() / s:20.2f}   {out[0]:20.2f}{out[1]:25.2f}")
