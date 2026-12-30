"""trace_hold.py ID: why hold_to_the_hour leaves a missed step: per refused step the trial, its misses and the reason. cwd = tree."""
import sys, os, runpy
sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']
import numpy as np
from heatpump_optimizer import dhw_charges as dc
real = dc.hold_to_the_hour; hh = dc._hold_hour; out = []
def hold(plan, walk, need, ceiling, lowest_kw, least_kw, may, clamp, hi):
    box = []
    def spy(p, w, hour, *a): r = hh(p, w, hour, *a); box.append((hour, r.copy())); return r
    dc._hold_hour = spy; r = real(plan, walk, need, ceiling, lowest_kw, least_kw, may, clamp, hi); dc._hold_hour = hh
    miss = lambda p: np.maximum(need - np.asarray(walk(p))[1:], 0)
    out.append(f"hold: lowest {lowest_kw} least {least_kw} missed {miss(plan).sum():.2f} > {miss(r).sum():.2f}")
    for h, t in box:
        x = t.copy(); room = clamp(x)[h+1:]; x[h+1:] = np.where((room < x[h+1:]) & (room < least_kw - 1e-9), 0., room); s, l = miss(plan), miss(x); plain = plan.copy(); plain[h] = lowest_kw; pl = miss(plain); T = np.asarray(walk(plain))
        out.append(f"  step {h}: short {s[h]:.2f}; trial leaves {l.sum():.2f} (more at { {int(i): round(float(l[i]-s[i]), 2) for i in np.flatnonzero(l > s + 1e-3)} }), its own step {x[h]:.2f} kW, may {may(x, np.asarray(walk(x)), h)}; a plain block there leaves {pl.sum():.2f}, tank after it {T[h+1]:.1f} of {ceiling[h]:.1f}, over the ceiling anywhere {bool(np.any(T[1:] > ceiling + 1e-6))}")
    return r
dc.hold_to_the_hour = hold
os.environ.update(MODE="hot", ONLY=sys.argv[1]); sys.argv = ["s", "0", "1"]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "solves.py"), run_name="__main__"); print("\n".join(out))
