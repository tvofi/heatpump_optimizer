"""A valve that reads open (or its least opening) and really stands shut, or nearly: the designer's 'valve lies' row was measured at half the heat in mild weather. Own plant, radiator 45/35, Home Assistant running, so the message goes out after 2 h; nobody comes."""
import cold as c
c.CLASS["flow"] = (.5, {"textbook": c.LIN}); cell = lambda room, out: [dict(cls="flow", curve="textbook", err=0., room=room, emit="radiator 45/35", shift=0., all=0, out=out)]
print("the room after 1 day / 3 days / 14 days, C: the valve passes")
print(f"{'outdoors':>9s}  {'room':22s}{'nothing':>24s}{'a tenth of the flow':>24s}{'half the heat':>24s}")
for out in (-2., -10., -25.):
    for room in ("as the others", "door shut, own walls"):
        print(f"{out:9.0f}  {room:22s}" + "".join(f"{' / '.join(f'{c.solve(cell(room, out), hours=h, least=p)[0][0]:.1f}' for h in (24., 72., 336.)):>24s}" for p in (0., .1, .25)))
