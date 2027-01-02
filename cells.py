"""The 84 cells again, with what they left out: a model that is wrong (loss and mass, emitters), planning each 30 minutes, other weathers, other slabs.
The designer's plant and plan, unchanged (all knobs off). J minus today's code; two days. Reviewer's file."""
import os, sys, time
import numpy as np
import spike as sp, bare
from bare import ALL, house, lib
from multiprocessing import Pool
bare.WEATHER.update({"grey, 5 C": (7., .3, 1.), "frost, sun": (-5., 1.5, 1.), "flat, frost": (-5., 1., 0.), "flat, spring": (6., 1.3, 0.)})
sp.HOUSES.update({"all slabs, sun": sp.house(sun=(1.5, 0, 0, 0), slab=(4.,) * 4), "one thick slab": sp.house(sun=(1.5, 0, 0, 0), slab=(8., 0, 0, 0)), "two sunny rooms": sp.house(sun=(1., 1., 0, 0))})


def row(a):
    hn, lay, cmd, w, m, days = a; t0 = time.time()
    h, mod, cop, z = bare.arms(hn, lay, cmd, w, m)
    p = house(h, lay, "product", ALL, cmd, mod, cop, z, days=days); b = house(h, lay, "rule", ALL, cmd, mod, cop, z, days=days, news=2.)
    return (hn, lay, cmd, w, m, days, p["J"] / days, (b["J"] - p["J"]) / days, (b["under"] - p["under"]) / days, (b["mn"] - h["want"]).min(), b["moves"].max(), time.time() - t0)


if __name__=="__main__":
    lib(); sp._lib(); what = sys.argv[1]; WAYS = (("direct", "heat"), ("direct", "water"), ("valve", "heat"))
    first = ["sun in one room", "one room wanted at 17", "one small emitter", "one leaky room", "two slabs, sun", "sun, evening fire"]
    jobs = dict(
        time=[("two slabs, sun", "direct", "water", "flat price", "as modelled", 2)],
        wrong=[(n, *y, w, m, 2) for m in ("leaky light", "tight heavy", "emitters -15%") for w in ("as spike", "spring", "flat price") for n in first for y in WAYS[:2]],
        slabs=[(n, "direct", c, w, m, d) for d in (2, 6) for n in ("two slabs, sun", "all slabs, sun", "one thick slab") for c in ("heat", "water") for w in ("flat price", "flat, spring", "flat, frost", "grey, 5 C") for m in ("as modelled",)],
        half=[(n, "direct", "water", w, m, 2) for n in ("two slabs, sun", "one thick slab", "sun in one room", "one small emitter") for w in ("flat price", "as spike") for m in ("as modelled", "emitters -15%")],
    )[what]
    print(f"{'house':23s}{'layout':7s}{'pump':6s}{'weather':13s}{'model':14s}{'days':>5s}{'J today':>9s}{'J-today':>9s}{'Kh':>7s}{'lowest':>8s}{'moves':>6s}   (a day)", flush=True); got = []
    with Pool(int(os.environ.get("PROCS", "3"))) as pool:
        for r in pool.imap_unordered(row, jobs):
            got.append(r); print(f"{r[0]:23s}{r[1]:7s}{r[2]:6s}{r[3]:13s}{r[4]:14s}{r[5]:5d}{r[6]:9.2f}{r[7]:+9.2f}{r[8]:+7.2f}{r[9]:+8.2f}{r[10]:6.1f}   {r[11]:.0f} s", flush=True)
    d = np.array([r[7] for r in got]); print(f"{len(d)} cells: {int((d > .005).sum())} worse than today, {int((d > .5).sum())} by more than 0.5 a day, worst {d.max():+.2f} a day; median {np.median(d):+.2f}")
