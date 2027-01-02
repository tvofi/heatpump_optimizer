"""The person names the wrong curve; and a device that rounds its position. Own plant; radiator 45/35 and floor 35/30; one valve lowered, 14 days without sun."""
import numpy as np
import cold as c
T = lambda over, out, least, emit="radiator 45/35", hours=336., start=21., cap=30.: (lambda cells: (c.solve(cells, hours=hours, least=least, start=start, cap=cap)[0][0], c.solve(cells, hours=hours, open_=True, start=start, cap=cap)[0][0]))([dict(cls=over[0], curve=over[1], err=0., room=over[2], emit=emit, shift=0., all=0, out=out)])
print("the valve is an equal percentage or a ball valve, the person said 'linear' (25 %), or 'ball' (50 %): heat left and the room after 14 days, C (today's house there)")
print(f"{'real valve':34s}{'said':>10s}{'flow %':>8s}{'heat %':>8s}{'room, -10 C':>16s}{'-15 C':>16s}{'-25 C':>16s}{'door shut, -15 C':>20s}{'-25 C':>16s}")
for cls, cu in (("equal percentage", "textbook"), ("equal percentage", "range 100"), ("ball", "textbook")):
    for said, pos in (("linear", .25), ("ball", .5)):
        if said==cls: continue
        fl = float(c.CLASS[cls][1][cu](np.array(pos))); em = c.EMIT["radiator 45/35"]; h = 100 * float(c.heat(em[0], 21., em, 1., fl)) / float(c.heat(em[0], 21., em, 1., 1.))
        line = f"{cls + ', ' + cu:34s}{said:>10s}{100 * fl:8.1f}{h:8.0f}"
        for room, outs, w in (("as the others", (-10., -15., -25.), 16), ("door shut, own walls", (-15., -25.), 20)):
            for o in outs:
                a, b = T((cls, cu, room), o, pos); line += f"{f'{a:.1f} ({b:.1f})':>{w}s}"; w = 16
        print(line)
print("\na valve ordered to 50 % on a device with 99 steps: sends", round(50 * 99 / 100), "reads", round(round(50 * 99 / 100) / 99 * 100), "%")
print("positions of 1..100 that come back changed after a 0-99 scale:", sum(round(round(p * 99 / 100) / 99 * 100) != p for p in range(1, 101)), "of 100; after a 0-255 scale:", sum(round(round(p * 255 / 100) / 255 * 100) != p for p in range(1, 101)), "; after a 0-50 scale (steps of 2 %):", sum(round(round(p * 50 / 100) / 50 * 100) != p for p in range(1, 101)))
print("\nleft standing as 'a person's move' until the next day or night boundary: a room at half its heat falls from 21.5 C to")
for o in (-10., -25.):
    print(f"{o:6.0f} C outdoors: " + ", ".join(f"{h} h: {T(('not known', 'textbook', 'door shut, own walls'), o, .65, hours=float(h), start=21.5)[0]:.1f}" for h in (2, 8, 16)))
