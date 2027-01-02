"""The setup test itself: an unproven valve is ordered shut and we fall silent for up to 2 h. If it does not open, or Home Assistant dies meanwhile: the room. Own plant, radiator 45/35."""
import numpy as np, cold as c
c.CLASS["flow"] = (.5, {"textbook": c.LIN})
cell = lambda room, out: [dict(cls="flow", curve="textbook", err=0., room=room, emit="radiator 45/35", shift=0., all=0, out=out)]
print("valve shut and nobody there to open it: room, C, after 2 h / 12 h / 24 h / 3 days / 14 days (heat capacity over loss 30 h)")
for out in (5., 0., -10., -25.):
    for room in ("as the others", "door shut, own walls"):
        print(f"{out:5.0f} C  {room:22s}" + " / ".join(f"{c.solve(cell(room, out), hours=h, least=0.)[0][0]:.1f}" for h in (2., 12., 24., 72., 336.)))
