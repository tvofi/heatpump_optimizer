import sys, math, itertools, importlib.util, numpy as np
sys.path[:0] = [".", "tests/hastub"]

try:
    import custom_components.heatpump_optimizer.cop_law as m
except Exception as e:
    import custom_components.heatpump_optimizer.cop_law as m
def old_scalar(rating, out, flow, ref):
    t = min(max(out, rating - (1.0-0.3)/0.025), rating) + 273.15
    cf = (flow+273.15)/max(flow+273.15-t, 1.0); cr = (ref+273.15)/max(ref+273.15-t, 1.0)
    if cr <= 1e-9: return 1.0
    return max(0.25, cf/cr)
def old_batch(rating, out, T, ref):
    t = min(max(out, rating - (1.0-0.3)/0.025), rating) + 273.15
    cf = (T+273.15)/np.maximum(T+273.15-t, 1.0); cr = (ref+273.15)/max(ref+273.15-t, 1.0)
    return np.where(T > ref, np.maximum(0.25, cf/cr), 1.0)
def old_map(lo, s, top):
    t = lo + 273.15
    cf = (s+273.15)/np.maximum(s+273.15-t, 1.0); cr = (top+273.15)/max(top+273.15-t, 1.0)
    if cr <= 1e-9: return 1.0
    return np.maximum(0.25, cf/cr)
outs = [-40,-30,-25.0001,-25,-24.9,-20,-7,0,2,6.999,7,7.0001,10,15,20,35,45,float('nan')]
flows = [20,25,30,34.9,35,35.1,40,45,50,55,60,65,70,80]
n=bad=0
for rating in (2.0, 7.0, 10.0):
  for ref in (30.0, 35.0, 40.0):
    T = np.array(flows, dtype=float)
    for out in outs:
      for f in flows:
        if not f > ref: continue
        a = old_scalar(rating, out, float(f), ref); b = m.carnot_ratio(rating, out, float(f), ref, max); n+=1
        if not (a == b or (math.isnan(a) and math.isnan(b))) or type(a) is not type(b): bad+=1; print("scalar", rating, ref, out, f, a, b, type(a), type(b))
      a = old_batch(rating, out, T, ref); b = np.where(T > ref, m.carnot_ratio(rating, out, T, ref), 1.0); n+=1
      if not np.array_equal(a, b, equal_nan=True): bad+=1; print("batch", rating, ref, out)
      a = old_map(out, T, ref); b = m.carnot_ratio(out, out, T, ref); n+=1
      if not np.array_equal(a, b, equal_nan=True): bad+=1; print("map", ref, out)
print(f"PARITY cases={n} mismatches={bad}")
