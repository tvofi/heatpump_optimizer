"""P24: a heating season, then a summer of hot water alone, then heating again. The heating is delivered as planned (the pump's own scale TRUE);
the hot water runs at KW of its own, or draws GAIN x the power asked (`gain`). Where does the learned scale stand in the summer and after it?
Real coordinator and learner (real_house.py), 30 half hours of heating a day, 8 of hot water. One line a house: the scale each 5 days and the watch's state.
args: own|gain <values a,b,...> <true> <scatter> <seeds> [days of summer] [hot water also in winter, a day]"""
import sys
KIND, VALUES, TRUE, SD, SEEDS = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
SUMMER = int(sys.argv[6]) if len(sys.argv) > 6 else 60
BOTH = int(sys.argv[7]) if len(sys.argv) > 7 else 0
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
from datetime import datetime, timedelta, timezone
import numpy as np
import m6
from real_house import RealHouse
import heatpump_optimizer as pkg

T0, name = datetime(2027, 1, 5, tzinfo=timezone.utc), pkg.__file__.split("/")[-4]


def watch(h):
    e = getattr(h.cop, "echo", None)
    if e is None:
        return ""
    began = getattr(e, "began", getattr(e, "began_scale", None))
    return f" {'FOUND' if e.echo is not None else '-' if began is None else format(e.scale - began, '+.2f')}{'r' if e.reseeded else ''}"


for value in VALUES:
    for seed in range(1, SEEDS + 1):
        h, rng, path = RealHouse(seed), np.random.default_rng(seed + 300), []
        h.noise = SD
        day = 0
        for season, days in (("winter", 40), ("summer", SUMMER), ("winter", 30)):
            path.append(f"| {season}:")
            for d in range(days):
                for i in range((30 if season == "winter" else 0) + (8 if season == "summer" else BOTH)):
                    hot = season == "summer" or i >= 30
                    ask = float(rng.uniform(0.9, 2.4))
                    drew = (value if KIND == "own" else value * ask) if hot else ask * h.scale / TRUE
                    h.cycle(T0 + timedelta(days=day, minutes=30 * i), ask, drew, hot)
                day += 1
                if (d + 1) % 5 == 0:
                    path.append(f"{h.scale:.2f}{watch(h)}")
        print(name, f"heating true {TRUE}, hot water {KIND} {value}, scatter {SD}, seed {seed}: each 5 days {' '.join(path)}; folds {h.folds}, rows {h.why}", flush=True)
