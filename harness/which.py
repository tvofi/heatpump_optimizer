"""The package call that comes and goes with one last bit of the tank's start."""
import collections, os, sys
T = os.getcwd()
sys.path[:0] = [T + "/tests/hastub", T + "/custom_components", T + "/tests", T + "/dev/audit/harnesses"]
import numpy as np
import r13_slow_houses as h


def names(n, k):
    house = h.built(n)
    t = float(house["state"].buffer_tank_temperature)
    for _ in range(abs(k)):
        t = float(np.nextafter(t, np.inf if k > 0 else -np.inf))
    h.gradient_batch(house, buffer_tank_temperature=t)
    c = collections.Counter()

    def prof(f, e, a):
        if e == "call" and "heatpump_optimizer/" in f.f_code.co_filename:
            b = f.f_back
            c[f"{os.path.basename(f.f_code.co_filename)}:{f.f_code.co_name} from {b.f_code.co_name}:{b.f_lineno}"] += 1
    sys.setprofile(prof)
    h.gradient_batch(house, buffer_tank_temperature=t)
    sys.setprofile(None)
    return c


for n, a, b in (("joined tanks, 750 l", -3, -2), ("two tanks, 750 l", 2, 1)):
    x, y = names(n, a), names(n, b)
    print(n, {f: (x[f], y[f]) for f in sorted(set(x) | set(y)) if x[f] != y[f]})
