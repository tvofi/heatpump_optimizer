import sys, pickle, collections
import numpy as np
S = sys.argv[1]
T = {t: pickle.load(open(f"{S}/{t}.pkl", "rb")) for t in ("base", "head")}
assert [r['label'] for r in T['base']] == [r['label'] for r in T['head']]
def water(x): return x['buf'] if x['wood'] is None else np.maximum(x['buf'], x['wood'])
def end(x, ref, kind, sl):
    if kind == 'room': return np.abs(x['air'][:, -1] - ref['air'][:, -1]).max()
    if kind == 'slab': return np.abs(x['slab'][sl, -1] - ref['slab'][sl, -1]).max() if sl.any() else 0.0
    return max(abs(x[k][-1] - ref[k][-1]) for k in ('buf', 'wood') if x[k] is not None)
def passing(x, sl):
    """nodes that were at or below the water and end a step above it; largest excess K"""
    w = water(x); nodes = np.concatenate([x['air'], x['slab'][sl]])
    top = np.maximum(w[:-1], w[1:])
    e = np.where(nodes[:, :-1] <= w[:-1], nodes[:, 1:] - top, 0.0)
    return float(e.max())
def zig(series):
    """longest run of consecutive step changes of alternating sign, each over 0.5 K"""
    best = 0
    for y in series:
        d = np.diff(y); run = 0
        for a, b in zip(d[:-1], d[1:]):
            run = run + 1 if abs(a) > .5 and abs(b) > .5 and a * b < 0 else 0
            best = max(best, run)
    return best
for key, dt in (("n025", "0.25 h"), ("n1", "1 h")):
    for t in T:
        v = np.array([r[key] for r in T[t]])
        c = collections.Counter(v.tolist())
        print(f"{t} substeps dt={dt}: mean {v.mean():.2f} median {np.median(v):g} max {v.max()} total {v.sum()} dist {dict(sorted(c.items()))}")
    d = [(h[key], b[key]) for b, h in zip(T['base'], T['head'])]
    print(f"  head>base {sum(a > b for a, b in d)}, equal {sum(a == b for a, b in d)}, head<base {sum(a < b for a, b in d)}, max head/base {max(a / b for a, b in d):.2f}")
dref = max(max(np.abs(b['ref'][k][..., -1] - h['ref'][k][..., -1]).max() for k in ('air', 'buf')) for b, h in zip(T['base'], T['head']))
print(f"max |base ref - head ref| end room/tank: {dref:.3g} K")
for name, dt in (("q", "0.25 h"), ("h", "1 h")):
    for t in T:
        for kind in ("room", "tank", "slab"):
            e = np.array([end(r[name], T[t][i]['ref'], kind, r['is_slab']) for i, r in enumerate(T[t])])
            i = int(e.argmax())
            print(f"{t} dt={dt} end {kind} error K: worst {e[i]:.4f} (seed {i}, {T[t][i]['label']}, n={T[t][i]['n025' if name=='q' else 'n1']}) mean {e.mean():.4f} >0.1K {int((e > .1).sum())} >0.5K {int((e > .5).sum())}")
for t in T:
    for name in ("q", "h", "ref"):
        pa = [passing(r[name], r['is_slab']) for r in T[t]]
        zz = [zig(list(r[name]['air']) + list(r[name]['slab'][r['is_slab']]) + [r[name]['buf']]) for r in T[t]]
        bad = [i for i, v in enumerate(pa) if v > .01]
        zbad = [i for i, v in enumerate(zz) if v >= 3]
        print(f"{t} {name}: passes water in {len(bad)} houses (max {max(pa):.4f} K) " + " ".join(f"[{i} {T[t][i]['label']} {pa[i]:.3f}]" for i in bad[:8])
              + f"; zigzag>=3 in {len(zbad)} houses " + " ".join(f"[{i} {T[t][i]['label']} {zz[i]}]" for i in zbad[:8]))
