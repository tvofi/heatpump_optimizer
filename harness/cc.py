import collections, json, os, sys
T = os.getcwd()
sys.path[:0] = [T + "/tests/hastub", T + "/custom_components", T + "/tests", T + "/dev/audit/harnesses"]
import numpy as np
import r13_slow_houses as h
names = list(h.HOUSES)
held = h.budgets()["houses"]
if sys.argv[1] == "count":
    got = {n: h.calls_of(h.built(n)) for n in names}
    print(sys.version.split()[0], np.__version__, {n: (c, held[n]["calls"]) for n, c in got.items() if c != held[n]["calls"]} or "all as held")
else:
    c = collections.Counter(); house = h.built("bent emitters, two tanks, 35 l"); h.gradient_batch(house)
    def prof(f, e, a):
        if e == "call" and "heatpump_optimizer" in f.f_code.co_filename:
            c[f.f_code.co_filename.split("/")[-1] + ":" + f.f_code.co_name] += 1
    sys.setprofile(prof); h.gradient_batch(house); sys.setprofile(None)
    json.dump(c, sys.stdout, indent=0, sort_keys=True)
