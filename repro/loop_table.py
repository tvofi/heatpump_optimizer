"""Per cell, over the minutes the feedback loop writes: is a write above 45 C the plan's own storage, or the loop on its own?"""
import glob, os, sys, numpy as np
print(f"{'cell':58s} loop  w>45 | store over 45: asked  not-asked | store over plan's step K: p50 p95 max | supply-store K p50 p95 | w max  store max plan max")
for f in sorted(glob.glob(sys.argv[1])):
    R = np.load(f); lp = R[:, 2] == 1; n = os.path.basename(f)[:-4]
    if not lp.any(): print(f"{n:58s} the loop never runs; store max {R[:,7].max():.1f}, w max {R[:,6].max()}"); continue
    w, sup, low, nxt, peak = R[:, 6], R[:, 5], R[:, 7], R[:, 9], R[:, 10]
    hot = lp & (w > 45); over = lp & (low > 45.0)
    asked = np.maximum(nxt, peak) >= low - 0.5
    e = (low - np.nanmax(np.c_[nxt, np.r_[nxt[:1], nxt[:-1]]], axis=1))[lp]; l = (sup - low)[lp]
    print(f"{n:58s} {lp.sum():4d} {hot.sum():5d} | {(over&asked).sum():5d} {(over&~asked).sum():5d} | {np.nanmedian(e):5.1f} {np.nanpercentile(e,95):5.1f} {np.nanmax(e):5.1f} | {np.median(l):4.1f} {np.percentile(l,95):4.1f} | {w[lp].max():4.1f} {low.max():5.1f} {np.nanmax(peak):5.1f}")
