"""One adverse thing at a time, then two together. One valve lowered by B1, the others open; 14 days without sun after the crash; radiator 45/35, house sized for its design day at -25 C.
Today = the same crash with every valve open."""
import numpy as np
import cold as c

CASES = (("nothing wrong", {}), ("door shut", dict(room="door shut, own walls")), ("weak emitter (0.6)", dict(room="weak emitter")), ("end of the pipe (0.35 of its flow)", dict(room="starved of water")),
         ("drop of 20 K (55/35)", dict(emit="radiator 55/35")), ("a tenth of dead travel", dict(curve="a tenth dead")), ("stands 10 points lower than it says", dict(err=.1)),
         ("the pump's curve left 10 K low", dict(shift=-10.)), ("the pump's curve left 20 K low", dict(shift=-20.)),
         ("door shut + weak emitter", dict(room="weak emitter, door shut")), ("door shut + end of the pipe", dict(room="starved, door shut")),
         ("door shut + a tenth dead", dict(room="door shut, own walls", curve="a tenth dead")), ("door shut + curve 10 K low", dict(room="door shut, own walls", shift=-10.)), ("door shut + 10 points lower", dict(room="door shut, own walls", err=.1)))
BASE = dict(curve="textbook", err=0., room="as the others", emit="radiator 45/35", shift=0., all=0)

def row(over, out, cls): return dict(BASE, cls=cls, out=out, **{k: v for k, v in over.items()}) if not set(over) & set(BASE) else {**BASE, "cls": cls, "out": out, **over}

print("room behind the lowered valve after 14 days, C: today | linear 25 % | ball 50 % | equal percentage 65 % | not known 70 %")
print(f"{'one thing wrong':38s}{'-10 C outdoors':>34s}{'-15 C':>34s}{'-25 C':>34s}")
for name, over in CASES:
    line = f"{name:38s}"
    for out in (-10., -15., -25.):
        cells = [row(over, out, cls) for cls in c.CLASS]; T = c.solve(cells)[0]; To = c.solve(cells[:1], open_=True)[0]
        line += f"{To[0]:9.1f} |" + "".join(f"{t:6.1f}" for t in T)
    print(line)
print("\nleast share of the valve's OWN FLOW that keeps the room at 5 C and at 10 C after 14 days at -25 C (1.00 = fully open; '-' = not even open)")
c.CLASS["flow"] = (.5, {"textbook": c.LIN})
for name, over in CASES:
    if "curve" in over or "err" in over: continue
    got = []
    for goal in (5., 10.):
        x = np.linspace(.01, 1, 100); cells = [row(over, -25., "flow")]; t = np.array([c.solve(cells, least=p)[0][0] for p in x]); ok = np.nonzero(t >= goal)[0]
        got.append(f"{x[ok[0]]:.2f}" if len(ok) else "-")
    print(f"{name:38s}{got[0]:>8s}{got[1]:>8s}")
print("\nsilence of two hours at the coldest: fall of the room in 2 h from 21.5 C, K: open | half the heat | shut; heat capacity over loss 15 h and 30 h")
for out in (-10., -25.):
    for cap in (15., 30.):
        cells = [row({}, out, "flow")]; f = lambda p: 21.5 - c.solve(cells, hours=2., cap=cap, start=21.5, least=p)[2][2.][0]
        d = [row(dict(room="door shut, own walls"), out, "flow")]; g = lambda p: 21.5 - c.solve(d, hours=2., cap=cap, start=21.5, least=p)[2][2.][0]
        print(f"{out:6.0f} C, {cap:.0f} h: {f(1.):5.1f} |{f(.25):5.1f} |{f(0.):5.1f}     door shut: {g(1.):5.1f} |{g(.25):5.1f} |{g(0.):5.1f}")
print("\nthe pump stands still (switched off by us or by itself), -25 C: hours to 5 C and to 0 C, valve open / lowered")
for cap in (15., 30., 60.):
    cells = [row({}, -25., "flow")]; hrs = np.arange(1, 120)
    o = np.array([c.solve(cells, hours=float(h), cap=cap, off=1, open_=True)[0][0] for h in hrs]); v = np.array([c.solve(cells, hours=float(h), cap=cap, off=1)[0][0] for h in hrs])
    print(f"{cap:.0f} h: " + "; ".join(f"{g:.0f} C after {hrs[np.argmax(o < g)]} / {hrs[np.argmax(v < g)]} h" for g in (5., 0.)))
