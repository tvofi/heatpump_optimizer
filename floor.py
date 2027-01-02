"""Which position gives half the heat on each emitter, and what a room then keeps: B1's rule ('half the heat by the curve alone') on a 20 K drop."""
import numpy as np
import cold as c
p = np.linspace(0, 1, 1001); print("lowest position (%) with at least half the heat, textbook curve; the note's B1 in brackets")
print(f"{'named':18s}" + "".join(f"{e:>18s}" for e in c.EMIT)); best = {}
for cls, (p0, cs) in c.CLASS.items():
    line = f"{cls + f' ({100 * p0:.0f})':24s}"
    for e, em in c.EMIT.items():
        q = c.heat(em[0], c.WANT, em, 1., np.asarray(cs["textbook"](p), float)) / c.heat(em[0], c.WANT, em, 1., 1.); best[cls, e] = p[np.argmax(q >= .5)]; line += f"{100 * best[cls, e]:12.0f}      "
    print(line)
print("\n14 days, textbook curve, own curve of the pump: coldest of the four named curves, C, at B1 -> at the position with half the heat on 55/35")
for out in (-15., -25.):
    for e in c.EMIT:
        for room in ("as the others", "door shut, own walls", "starved, door shut"):
            r = []
            for a in (0, 1):
                for new in (False, True):
                    t = [c.solve([dict(cls=k, curve="textbook", err=0., room=room, emit=e, shift=0., all=a, out=out)], least=best[k, "radiator 55/35"] if new else None)[0][0] for k in c.CLASS]; r.append(min(t))
            print(f"{out:5.0f}  {e:16s}{room:24s} one room {r[0]:6.1f} -> {r[1]:5.1f}   all rooms {r[2]:6.1f} -> {r[3]:5.1f}")
