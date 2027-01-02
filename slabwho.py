"""Who makes the slab house worse: the approved plan with thermostats, or the bare valve's own law? One thick slab, flat price, frost, six days."""
import numpy as np, sys
import spike as sp, bare
from bare import ALL, TH, house, lib
lib(); sp._lib(); hn = sp.house(sun=(1.5, 0, 0, 0), slab=(8., 0, 0, 0)); h, mod, cop, z = bare.arms(hn, "direct", "water", (-5., 1., 0.), "as modelled"); k = dict(days=6)
p = house(h, "direct", "product", ALL, "water", mod, cop, z, **k); print(f"today {p['J'] / 6:.2f} a day, comfort {p['comf'] / 6:.2f}, lowest {(p['mn'] - h['want']).round(1)}", flush=True)
for name, kind, kw in (("thermostats, approved plan", TH, {}), ("bare valves, the note", ALL, dict(news=2.)), ("bare valves, B1 at 0.7 of the heat", ALL, dict(news=2., least=.7)), ("bare valves that may shut (proven)", ALL, dict(news=2., least=0.))):
    b = house(h, "direct", "rule", kind, "water", mod, cop, z, **k, **kw)
    print(f"{name:38s}{(b['J'] - p['J']) / 6:+8.2f} a day; comfort {(b['comf'] - p['comf']) / 6:+.2f}; lowest {(b['mn'] - h['want']).round(1)}; lowered % {(100 * b['shut']).round(0)}", flush=True)
