import sys, runpy, numpy as np
sys.argv = ["v2_dhw.py", "open", "0/99999"]
sys.path.insert(0, __file__.rsplit("/", 1)[0])
g = runpy.run_path(__file__.rsplit("/", 1)[0] + "/v2_dhw.py"); v = g["v"]
n = [0]
def post(o, i, r, s, d, w):
    b, gain, sh = g["improve"](o, i, s, d, w)
    n[0] += 1
    if n[0] % 4 == 1: print(n[0], "gain %.3f" % gain, "first4", d[:4].round(2), b[:4].round(2), "moved", np.where(abs(b - d) > 1e-6)[0][:10], "req", getattr(o, "_dhw_requirement", None) is None, flush=True)
    return b
v.loop(lambda: v.house("winter_extreme", "winter_mild", False, True, "plain"), days=1, post=post)
