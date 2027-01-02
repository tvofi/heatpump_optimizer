"""Is the worse slab house chance? The cell 'one thick slab, flat price, frost' over six days, moved a little each way; with a null arm: the same plan and law with a valve that never leaves 100 %."""
import os, sys, time
import numpy as np
import spike as sp, bare
from bare import ALL, house, lib
from multiprocessing import Pool


def row(a):
    slab, d, sun, days, every = a; w = (d, sun, 0.); hn = sp.house(sun=(1.5, 0, 0, 0), slab=(slab, 0, 0, 0))
    h, mod, cop, z = bare.arms(hn, "direct", "water", w, "as modelled"); k = dict(days=days, every=every)
    p = house(h, "direct", "product", ALL, "water", mod, cop, z, **k); b = house(h, "direct", "rule", ALL, "water", mod, cop, z, news=2., **k)
    n = house(h, "direct", "rule", ALL, "water", mod, cop, z, news=2., least=1., believed=1., **k)
    return a, p["J"] / days, (b["J"] - p["J"]) / days, (n["J"] - p["J"]) / days, (b["bill"] - p["bill"]) / days, (b["comf"] - p["comf"]) / days, (b["end"] - p["end"]) / days, (b["mn"] - h["want"]).min(), (p["mn"] - h["want"]).min()


if __name__=="__main__":
    lib(); sp._lib()
    jobs = [(8., d, 1., 6, 2.) for d in (-3., -4., -5., -6., -7.)] + [(s, -5., 1., 6, 2.) for s in (4., 6., 10.)] + [(8., -5., s, 6, 2.) for s in (.6, .8, 1.2)] + [(8., -5., 1., d, 2.) for d in (2, 4, 10)] + [(8., -5., 1., 6, 1.), (8., -5., 1., 6, 6.)]
    print(f"{'slab':>5s}{'outdoors':>9s}{'sun':>5s}{'days':>5s}{'plan h':>7s}{'J today':>9s}{'J-today':>9s}{'null arm':>9s}{'bill':>8s}{'comfort':>8s}{'end heat':>9s}{'lowest':>8s}{'today':>7s}  a day", flush=True)
    with Pool(int(os.environ.get("PROCS", "2"))) as pool:
        for r in pool.imap_unordered(row, jobs):
            a = r[0]; print(f"{a[0]:5.0f}{a[1]:9.0f}{a[2]:5.1f}{a[3]:5d}{a[4]:7.1f}{r[1]:9.2f}" + "".join(f"{x:+9.2f}" for x in r[2:4]) + f"{r[4]:+8.2f}{r[5]:+8.2f}{r[6]:+9.2f}{r[7]:+8.2f}{r[8]:+7.2f}", flush=True)
