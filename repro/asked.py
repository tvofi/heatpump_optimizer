"""Minutes the loop writes over 45 C, split by what the plan in force asked of the store: a future peak over the store it was solved from."""
import glob, os, sys, numpy as np
ST = int(os.environ.get("SOLVE_MIN", 60))
print(f"{'cell':52s} loop w>45 | plan raises the store: min, wmax, storemax | plan does not: min, wmax, storemax, store rise K over solve start (p50,max)")
for f in sorted(glob.glob(sys.argv[1])):
    R = np.load(f); n = os.path.basename(f)[:-4]; lp = R[:, 2] == 1; w, low, peak = R[:, 6], R[:, 7], R[:, 10]
    s0 = (np.arange(len(R)) // ST) * ST; at0 = low[s0]; pk0 = peak[s0]
    ask = pk0 > at0 + 0.3; h = lp & (w > 45); a, b = h & ask, h & ~ask
    g = lambda m, x: f"{x[m].max():5.1f}" if m.any() else "    -"
    r = (low - at0)
    print(f"{n:52s} {lp.sum():4d} {h.sum():4d} | {a.sum():4d} {g(a,w)} {g(a,low)} | {b.sum():4d} {g(b,w)} {g(b,low)} {np.median(r[b]) if b.any() else 0:5.1f} {r[b].max() if b.any() else 0:5.1f}")
