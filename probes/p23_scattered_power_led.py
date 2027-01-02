"""P23: a pump that does not answer the learned scale, with an ordinary scatter of its draw: where does the scale stand after DAYS?
power: it draws GAIN x the power asked; own: it runs at KW of its own whatever is asked. Real coordinator and learner (real_house.py), 30 intervals a day.
One line a cell: how many of the seeds stand at a clamp, how many within 5 % of the configured scale, the mean |log scale| over the last half, and what the watch says.
args: power|own <values a,b,...> <scatters a,b,...> <days> <seeds> [first seed] [stored scale]"""
import math, sys
KIND, VALUES, SDS, DAYS, SEEDS = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], [float(v) for v in sys.argv[3].split(",")], int(sys.argv[4]), int(sys.argv[5])
FIRST = int(sys.argv[6]) if len(sys.argv) > 6 else 1
STORED = float(sys.argv[7]) if len(sys.argv) > 7 else None
sys.argv = ["m6.py", "maximum", "0.8", "0", "0", "0"]
from datetime import datetime, timedelta, timezone
import numpy as np
import m6
from real_house import RealHouse
import heatpump_optimizer as pkg

T0, name = datetime(2027, 1, 5, tzinfo=timezone.utc), pkg.__file__.split("/")[-4]
for value in VALUES:
    for sd in SDS:
        clamped = near = 0
        far, ends, watches, whys = [], [], [], {}
        for seed in range(FIRST, FIRST + SEEDS):
            h, rng = RealHouse(seed), np.random.default_rng(seed + 700)
            h.noise = sd
            if STORED is not None:
                h.updated(STORED)
            n = DAYS * 30
            for i in range(n):
                ask = float(rng.uniform(0.9, 2.2))
                h.cycle(T0 + timedelta(days=i // 30, minutes=30 * (i % 30)), ask, ask * value if KIND == "power" else value)
                if i >= n // 2:
                    far.append(abs(math.log(h.scale)))
            ends.append(round(h.scale, 2))
            clamped += h.scale <= 0.51 or h.scale >= 1.59
            near += abs(math.log(h.scale)) < 0.05
            e = getattr(h.cop, "echo", None)
            if e is not None:
                began = getattr(e, "began", getattr(e, "began_scale", None))
                watches.append("found" if e.echo is not None else f"began {None if began is None else round(began, 2)}{' reseeded' if e.reseeded else ''}")
            for k, v in h.why.items():
                whys[k] = whys.get(k, 0) + v
        print(name, f"{KIND} {value}, scatter {sd}, {DAYS} d{'' if STORED is None else f', stored {STORED}'}: at a clamp {clamped} of {SEEDS}, within 5 % of 1.0 {near} of {SEEDS}, mean |log scale| of the last half {float(np.mean(far)):.3f}; ends {ends}; watch {watches}; rows {whys}", flush=True)
