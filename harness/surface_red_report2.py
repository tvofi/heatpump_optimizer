import sys, pickle
import numpy as np
S = sys.argv[1]
T = {t: pickle.load(open(f"{S}/x_{t}.pkl", "rb")) for t in ("base", "head")}
q = T['head']['rates'] / T['base']['rates']
print(f"worst rate head/base over 200: raised in {(q > 1 + 1e-12).sum()} houses, lowered {(q < 1 - 1e-12).sum()}, max ratio {q.max():.3f}")
for t in T:
    for per, z in T[t]['zig'].items():
        print(f"{t} constant power, dt=1/{per} h: zigzag>=3 in {sum(v >= 3 for v in z)} houses, longest run {max(z)}")
ref = T['head']['stiff'][60]
for t in T:
    for per, r in T[t]['stiff'].items():
        print(f"{t} stiff house dt=1/{per} h: substeps {r['n']}; end air {r['air'].min():.3f}..{r['air'].max():.3f} slab {r['slab'].min():.3f}..{r['slab'].max():.3f} tank {r['tank']:.3f}; "
              f"error vs head 1-min ref: room {np.abs(r['air'] - ref['air']).max():.4f} slab {np.abs(r['slab'] - ref['slab']).max():.4f} tank {abs(r['tank'] - ref['tank']):.4f} K; "
              f"max node above water {r['over']:.3f} K, node range {r['lo']:.2f}..{r['hi']:.2f}, zigzag run {r['zig']}")
