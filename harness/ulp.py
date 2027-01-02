"""Does a count move with the last bit of a float? Every house's counts with its tank started one last bit higher or lower."""
import collections, os, sys
T = os.getcwd()
sys.path[:0] = [T + "/tests/hastub", T + "/custom_components", T + "/tests", T + "/dev/audit/harnesses"]
import numpy as np
import r13_slow_houses as h
from replay import PackageCalls
from pathlib import Path
held = h.budgets()["houses"]
state_key = "buffer_tank_temperature"


def names(house, **st):
    c = collections.Counter()
    h.gradient_batch(house, **st)

    def prof(f, e, a):
        if e == "call" and "heatpump_optimizer/" in f.f_code.co_filename:
            c[f.f_code.co_filename.split("/")[-1] + ":" + f.f_code.co_name] += 1
    sys.setprofile(prof)
    h.gradient_batch(house, **st)
    sys.setprofile(None)
    return c


moved = {}
for n in h.HOUSES:
    got = []
    for k in (-3, -2, -1, 0, 1, 2, 3):
        house = h.built(n)
        t = float(getattr(house["state"], state_key))
        for _ in range(abs(k)):
            t = float(np.nextafter(t, np.inf if k > 0 else -np.inf))
        st = {state_key: t}
        with h.counted() as seen:
            h.gradient_batch(house, **st)
        h.gradient_batch(house, **st)
        with PackageCalls(Path(h.zone_physics.__file__).parent) as pc:
            h.gradient_batch(house, **st)
        got.append((seen.sub_steps, seen.sub_step_rows, pc.calls))
    want = (held[n]["sub_steps"], held[n]["sub_step_rows"], held[n]["calls"])
    if set(got) != {want}:
        moved[n] = (want, got)
print("houses whose counts are not the record at every one of 7 last-bit starts:", len(moved), "of", len(h.HOUSES))
for n, (w, g) in moved.items():
    print(" ", n, "record", w, "read", g)
n = "bent emitters, two tanks, 35 l"
house = h.built(n)
t = float(getattr(house["state"], state_key))
base = names(house)
for k in range(1, 40):
    t = float(np.nextafter(t, np.inf))
    other = names(h.built(n), **{state_key: t})
    if sum(other.values()) != sum(base.values()):
        print("the call that differs:", {f: (base[f], other[f]) for f in base | other if base[f] != other[f]})
        break
