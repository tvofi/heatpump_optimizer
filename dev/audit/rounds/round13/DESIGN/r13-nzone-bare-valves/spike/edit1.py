import re
def sub(p, pairs):
    s = open(p).read()
    for a, b in pairs:
        assert s.count(a) == 1, (p, s.count(a), a)
        s = s.replace(a, b)
    open(p, "w").write(s)
sub("bare.py", [
    ("res news travel coast_h coast_c tick standing head reserve every pulse cold", "res news travel tick standing head reserve every pulse"),
    ("travel=3., coast_h=0., coast_c=0., tick=1, standing=1, reserve=0, every=0., pulse=0., cold=-99.)", "travel=3., tick=1, standing=1, reserve=0, every=0., pulse=0.)"),
    ("warm=False, events=None, **rules):", "warm=False, events=None, coast=None, **rules):"),
    ("""    events: {(room,""", """    coast: (hours, C): a bare valve may be shut only if its room, left shut for so long from the lowest temperature at which we
    shut it, would stay above C by the learned loss and the forecast. Asked at each plan, so the plan knows it: else the room is open.
    events: {(room,"""),
    ("""        s = sp.Case(h, lay, floor=need if rule else 0., st=st, i0=i0, cop=cop, stand=stand, loss=z, found=f, ctl=(kind > 0).astype(int))
""", """        can = kind > 0
        if coast:
            o = sp.OUT[(i0 + np.arange(int(coast[0] * 2))) % N].mean()
            can = can & ((kind == 1) | (o + (h["want"] + 1 - o) * np.exp(-coast[0] * h["ua"] * z / h["cap"]) >= coast[1]))
        s = sp.Case(h, lay, floor=need if rule else 0., st=st, i0=i0, cop=cop, stand=stand, loss=z, found=f, ctl=can.astype(int))
"""),
])
sub("fail.py", [
    (open("fail.py").read().split("GUARDS = (")[1].split("\n\n\ndef guard_row")[0],
     '''("none", {}), ("a day, 5 C", dict(coast=(24., 5.))), ("a day, 10 C", dict(coast=(24., 10.))), ("a day, 15 C", dict(coast=(24., 15.))),
          ("3 days, 5 C", dict(coast=(72., 5.))), ("open 15 min in 2 h", dict(every=2., pulse=15.)), ("open 15 min in 6 h", dict(every=6., pulse=15.)))'''),
    ("; r = dict(dict(GUARDS)[g])\n    if r.get(\"coast_c\", 0) < 0: r[\"coast_c\"] += float(h[\"want\"].min())\n", "; r = dict(GUARDS)[g]\n"),
])
