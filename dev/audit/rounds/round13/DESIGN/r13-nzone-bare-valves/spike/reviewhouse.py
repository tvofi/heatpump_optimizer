"""The reviewer's own model of the one failure: Home Assistant stops, the pump keeps its last order, a valve stands where it stood.
Nothing imported from the designer's spike. Four rooms. Each has air + furniture (fast) and walls (slow), an emitter with exponent n whose water cools
on its way (log-mean, solved for the outlet), a valve with a real position and curve, a loss to outdoors through the walls and by air leakage, and a
way for heat from the other rooms: an open door, or a shut one with an inner wall.
Sizing: every emitter holds its room at 21 C at the design temperature with the valve open. Pump: its curve for 21 C, moved by the last order.
Run: python3 ownhouse.py <table|limit|share|after>"""
import itertools, sys
import numpy as np
EMIT = {"45/35": (45., 35., 1.3), "55/45": (55., 45., 1.3), "55/35": (55., 35., 1.3), "floor 35/30": (35., 30., 1.1)}
eq = lambda p: np.where(p > 0, 50. ** (p - 1.), 0.)
VALVE = {"open": 1., "shut": 0., "equal percentage at 25 %": float(eq(np.array(.25))), "linear at 25 %": .25}
#: kW/K from the other rooms into one room, over its own loss: an open door carries a few times the loss, a shut one leaves the inner wall; 0: a room with no warm neighbour
DOOR = {"door open": 1.5, "door half open": .5, "door shut, inner wall": .2, "no warm neighbour": 0.}
SIZE = (1., .7)                 # the emitter against the need
DES = -20.
WANT = 21.


def emitter(W, T, em, size, f):
    """Heat over the design heat: supply W, room T, flow f of the design flow. Outlet by the closed form of dth/dx = -a th^n."""
    s, r, n = em; a, b = s - WANT, r - WANT; ntu = b ** (1 - n) - a ** (1 - n); th = np.maximum(W - T, 1e-6)
    o = (th ** (1 - n) + ntu * size / np.maximum(f, 1e-9)) ** (1 / (1 - n))
    return np.where((f > 1e-6) & (W > T), f * (th - o) / (a - b), 0.)


def crash(em, f, door, size, out, shift, rooms=1, hours=336, dt=.25, air=8., wall=40., des=DES, path=False):
    """f: flow share of the lowered rooms (the first `rooms`). out: constant, or a value per step. air, wall: hours of the room's own loss.
    shift: the last order, K. Lowest of room 0 after 1, 3, 14 days."""
    n = int(hours / dt); out = np.broadcast_to(np.asarray(out, float), (n,)); K = 4; fl = np.ones(K); fl[:rooms] = f; sz = np.ones(K); sz[0] = size
    T = np.full(K, WANT); M = T.copy(); d = min(des, out.min()) if des is None else des; res = []
    M = T - .35 * (T - out[0])
    for i in range(n):
        W = WANT + (em[0] - WANT) * max((WANT - out[i]) / (WANT - d), 0) ** (1 / em[2]) + shift
        q = emitter(W, T, em, sz, fl) * (WANT - d); mean = (T.sum() - T) / (K - 1)
        # loss 1 per K in all: a third by air leakage, the rest air -> wall -> outdoors in series (2/3 in all; the wall's node sits nearer the room)
        gi, go = 2 / 3 / .35, 2 / 3 / .65
        T = T + dt / air * (q - (T - out[i]) / 3 - gi * (T - M) + door * (mean - T)) ; M = M + dt / wall * (gi * (T - M) - go * (M - out[i]))
        res.append(T[0])
    r = np.array(res)
    return r if path else (r[int(24 / dt) - 1], r[int(72 / dt) - 1], r.min())


def worst(valve, door, out, shift, rooms=1, sizes=SIZE, emits=EMIT, **k):
    return min((crash(emits[e], VALVE[valve], DOOR[door], s, out, shift, rooms, **k) for e in emits for s in sizes), key=lambda r: r[2])


def steady_T(valve, door, out, shift, rooms, e, s): return crash(EMIT[e], VALVE[valve], DOOR[door], s, out, shift, rooms, hours=720)[2]


def table():
    print("coldest lowered room after 1 / 3 / 14 days, C, no sun, no people; worst of four emitters and two sizes (full, 70 %); the pump's last order 6 K low\n")
    for rooms in (1, 2, 4):
        print(f"{rooms} of 4 rooms lowered\n{'valve':26s}{'door':24s}" + "".join(f"{f'{o} C out':>22s}" for o in (-25, -15, -5, 0, 5)))
        for v in VALVE:
            for d in DOOR:
                print(f"{v:26s}{d:24s}" + "".join(f"{' / '.join(f'{x:.1f}' for x in worst(v, d, o, -6., rooms)):>22s}" for o in (-25, -15, -5, 0, 5)))
        print()


def limit_row(a):
    v, d = a; line = f"{v:26s}{d:24s}"
    for s in (0., -6.):
        for r in (1, 2, 4):
            lo, hi = -30., 10.
            for _ in range(7):
                m = (lo + hi) / 2; lo, hi = (m, hi) if worst(v, d, m, s, r, dt=.5)[2] < 5 else (lo, m)
            line += f"{hi:16.1f}" if hi > -29.5 else f"{'under -30':>16s}"
    return line


def limit():
    from multiprocessing import Pool
    print("the outdoor temperature, held for 14 days, under which the lowered room passes 5 C; worst of emitters and sizes\n" + f"{'valve':26s}{'door':24s}" + "".join(f"{f'{r} of 4, {s:+.0f} K':>16s}" for s in (0, -6) for r in (1, 2, 4)))
    with Pool(4) as p:
        for l in p.imap(limit_row, [(v, d) for v in VALVE for d in DOOR], 1): print(l, flush=True)


if __name__ == "__main__": dict(table=table, limit=limit)[sys.argv[1]]()
