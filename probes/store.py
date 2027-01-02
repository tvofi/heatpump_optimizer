"""One home's stored documents carried between releases, in the real coordinator: store.py run|load IN OUT. Hot water at a power of its own, heating true 0.9:
25 winter days, a summer until the watch has found the echo, and the store taken there. `load` starts on IN, writes what it holds, lives 20 winter days, writes the end."""
import json, sys
from datetime import timedelta
MODE, IN, OUT = sys.argv[1:4]
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import m6  # noqa: E402
from real_house import RealHouse  # noqa: E402
def days(h, first, n, heats, hots):
    for d in range(first, first + n):
        for i in range(heats + hots):
            hot = i >= heats; ask = float(h.rng.uniform(1.0, 2.5))
            h.cycle(m6.T0 + timedelta(days=d, minutes=30 * i), ask, 2.4 if hot else ask * h.scale / 0.9, hot)
h = RealHouse(5, 3.0); res = {}
if MODE == "run":
    days(h, 0, 25, 16, 2); res["winter"] = round(h.scale, 4); days(h, 25, 30, 0, 8); res["summer"] = round(h.scale, 4)
    json.dump(h.documents(), open(OUT, "w"))
else:
    h._build(*json.load(open(IN))); a = h.documents()
    res.update(loaded=round(h.scale, 4), samples=h.folds, measured_cop=sorted(a[0]["measured_cop"])); days(h, 60, 20, 16, 2)
    res.update(after_20_winter_days=round(h.scale, 4), folds=h.folds); json.dump(h.documents(), open(OUT, "w"))
print(json.dumps(res))
