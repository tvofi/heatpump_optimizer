"""What the hot watch's store and its `last` line are worth: heating delivers at true 0.9 or 0.75, hot water at 2.4 kW, 3 a day beside 14 heatings, after a summer; a restart every N days (0 never). Error of the scale over the last 30 winter days."""
import json, math, sys
from datetime import timedelta
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
import m6  # noqa: E402
from real_house import RealHouse  # noqa: E402
out = {}
for true in (0.9, 0.75):
    for every in (0, 1, 3, 7):
        h, err = RealHouse(3, 3.0), []
        for d in range(100):
            if every and d and d % every == 0: h.restart()
            heats, hots = (0, 8) if d < 40 else (14, 3)
            for i in range(heats + hots):
                hot = i >= heats; ask = 2.1 if hot else float(h.rng.uniform(1.0, 2.6))
                h.cycle(m6.T0 + timedelta(days=d, minutes=30 * i), ask, 2.4 if hot else ask * h.scale / true, hot)
                if d >= 70: err.append(abs(math.log(h.scale / true)))
        out[f"{true}/{every}"] = [round(sum(err) / len(err), 3), round(h.scale, 3)]
print(json.dumps(out))
