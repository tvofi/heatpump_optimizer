"""Is the coordinator signal coupling, or only 'the busy file'? Same fit as predict.py, narrowed step by step.
A all functions; B without constructors; C only files OTHER than coordinator.py, each file with its own level (a function handed the
coordinator against its neighbours that are not); D only functions of the coordinator class: does multi-assigned still add; E as A, only
fixes whose link is not `group`; F each round alone. Interval: 200 resamples of pull requests."""
from common import *
import predict as pr
def rr(rows, a, files=False, extra=None, shape=lambda v: np.log2(1 + v)):
    ks = [r for r in ROUNDS if any(x[0] == r for x in rows)]; cols = [np.ones(len(rows))] + [[x[0] == r for x in rows] for r in ks[1:]]
    if files:
        n = collections.Counter(x[1].split("::")[0] for x in rows if x[5]); cols += [[x[1].startswith(f + "::") for x in rows] for f in n]
    cols += [np.log1p([x[2][1] for x in rows]), np.log1p([x[2][2] for x in rows]), np.log1p([x[4] for x in rows])]
    if extra: cols.append(np.log2([1 + x[3].get(extra, 0) for x in rows]))
    X = np.column_stack(cols + [shape(np.array([x[3].get(a, 0) for x in rows], float))]).astype(float)
    prs = sorted({(x[0], p) for x in rows for p in x[5]}); rng = np.random.default_rng(SEED); b = []
    for i in range(201):
        c = collections.Counter(prs[j] for j in rng.integers(0, len(prs), len(prs))) if i else None
        y = np.array([len(x[5]) if c is None else sum(c[(x[0], p)] for p in x[5]) for x in rows], float); b.append(poisson(X, y, ridge=0.05, it=25)[-1])
    return f"{math.exp(b[0]):5.2f} [{math.exp(np.percentile(b[1:], 2.5)):4.2f}, {math.exp(np.percentile(b[1:], 97.5)):5.2f}]  carriers {int((X[:, -1] > 0).sum()):5}  fixes {len(prs):3} PRs"
A = pr.frame(25, None); noinit = [x for x in A if not x[1].endswith(("__init__", "_init_state"))]
oth = [x for x in noinit if not x[1].startswith("coordinator.py::")]; cls = [x for x in noinit if x[1].startswith("coordinator.py::") and x[3].get("coord_footprint")]
cf, ma = "coord_footprint", "coordinator_multiassigned_attrs"; anyv = lambda v: (v > 0) * 1.0
print("rate ratio per doubling unless said otherwise")
print("A all                     footprint ", rr(A, cf)); print("A all                     multi     ", rr(A, ma))
print("B no constructors         footprint ", rr(noinit, cf)); print("B no constructors         multi     ", rr(noinit, ma))
print("C other files, own level  footprint ", rr(oth, cf, True)); print("C other files, handed it: yes/no    ", rr(oth, cf, True, None, anyv))
print("D coordinator only        multi     ", rr(cls, ma)); print("D no constr., given footprint, multi", rr(noinit, ma, False, cf))
E = pr.frame(25, ("body", "escape", "body-only", "issue")); print("E no group links          footprint ", rr(E, cf))
for r in ROUNDS: print(f"F round {r:>2}                footprint ", rr([x for x in noinit if x[0] == r], cf)); print(f"F round {r:>2}                multi     ", rr([x for x in noinit if x[0] == r], ma))
