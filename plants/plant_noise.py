"""plant_loop.py's pump, one-minute meter with noise, and slow meters, over seeds: the plan adopts the level (head) against a plan that stays (base)."""
import random, sys, os, io, contextlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_loop as P
from heatpump_optimizer import power_loop as pl
o = pl.step
import dataclasses


def noisy(sd, rng):
    def s(st, p):
        if p.draw_kw and p.meter_age is not None and p.meter_age.seconds == 0:
            s.err = rng.gauss(0, sd)
        return o(st, dataclasses.replace(p, draw_kw=max(0.0, round(p.draw_kw + s.err, 2)) if p.draw_kw else 0.0))
    s.err = 0.0
    return s


for meter in (1, 2, 5, 10):
    for sd in (0.0, 0.03, 0.1):
        rows = {}
        for adopt in (True, False):
            tot, top, climb = 0.0, 0.0, 0
            for seed in range(6):
                pl.step = noisy(sd, random.Random(seed))
                b = io.StringIO()
                with contextlib.redirect_stdout(b):
                    got = P.run("x", adopt=adopt, meter=meter, hours=12, ki=0.05)
                tot += got["kwh"] / 6
                top = max(top, float(b.getvalue().split("max ")[1].split()[0]))
            rows[adopt] = (round(tot, 1), top)
        print(f"meter each {meter:2d} min, noise {sd:.2f} kW: kWh in 12 h, highest level: head {rows[True]}, base {rows[False]}", flush=True)
