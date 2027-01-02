"""Is a slab house worse off, or is it two days' chance? Longer runs, by what the law and the plan may change. Not production code."""
import os
import numpy as np
import spike as sp
import bare
from bare import ALL, TH, arms, calm, house, lib
from multiprocessing import Pool
WAYS = (("thermostats", dict(kind=TH)), ("as designed", {}), ("every 30 min", dict(tick=30)), ("reckon 50 %", dict(believed=.5)), ("planned each 30 min", dict(every=.5)),
        ("sensor step 0.5", dict(res=.5)))


def row(a):
    w, days = a; h, mod, cop, z = arms("two slabs, sun", "direct", "water", w, "as modelled")
    out = f"{w:11s}{days:5d}"
    for _, k in WAYS:
        k = dict(k); kind = k.pop("kind", ALL); e = k.get("every")
        p = house(h, "direct", "product", ALL, "water", mod, cop, z, days=days, every=e)
        b = house(h, "direct", "rule", kind, "water", mod, cop, z, days=days, news=2., **k)
        out += f"{(b['J'] - p['J']) / days:+13.2f}{(b['under'] - p['under']) / days:+7.2f}"
    return out + f"{p['J'] / days:9.1f}"


if __name__ == "__main__":
    lib(); sp._lib()
    print(f"{'weather':11s}{'days':>5s}" + "".join(f"{n:>20s}" for n, _ in WAYS) + f"{'J today':>9s}\n(a day: J minus today's, Kh under the wish minus today's)", flush=True)
    with Pool(int(os.environ.get("PROCS", "2"))) as pool:
        for r in pool.imap(calm, [(row, (w, d)) for d in (2, 6, 12) for w in ("flat price", "as spike")]): print(r, flush=True)
