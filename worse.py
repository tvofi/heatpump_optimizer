"""The note's named worse houses, with the stepped law of steps.py beside his. Run: worse.py"""
import limits as L, bare, spike as sp
from limits import *
from steps import A
def one(a):
    what, i = a
    if what == "slab6": h, mod, cop, z = arms(sp.house(sun=(1.5, 0, 0, 0), slab=(8., 0, 0, 0)), "direct", "water", (-5., 1., 0.), "as modelled"); k, d = {}, 6
    elif what == "flat": h, mod, cop, z = arms("one small emitter", "direct", "water", "flat price", "as modelled"); k, d = {}, 2
    else:
        h, mod, cop, z = arms("two slabs, sun", "direct", "water", "as spike", "as modelled"); s = h["em"] / h["em"].sum(); k, d = dict(need=.6, able=[s.sum() - x >= .6 - 1e-9 for x in s]), 2
    p = house(h, "direct", "product", ALL, "water", mod, cop, z, days=d)["J"]; r = {} if i < 0 else dict(A[i][1], news=2.)
    b = p if i < 0 else house(h, "direct", "rule", ALL, "water", mod, cop, z, days=d, **r, **k)["J"]
    u = d if what == "slab6" else 1; return p / u if i < 0 else (b - p) / u
if __name__ == "__main__":
    lib(); sp._lib(); W = ("slab6", "flat", "flow60"); J = [(w, i) for w in W for i in (-1, 0, 1, 2, 4, 5)]
    with Pool(4) as pool: r = pool.map(one, J, 1)
    print(f"{'house':10s}{'J today':>9s}" + "".join(f"{A[i][0]:>16s}" for i in (0, 1, 2, 4, 5)) + "   (equal 75 = linear 25; slab6: a day)")
    for n, w in enumerate(W): print(f"{w:10s}{r[6 * n]:9.1f}" + "".join(f"{x:+16.2f}" for x in r[6 * n + 1:6 * n + 6]))
