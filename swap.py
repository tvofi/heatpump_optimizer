"""The note's law B2 on a house where sensor and valve do not belong together: two valves swapped at the manifold, or a room steered by another room's sensor.
Own plant (no import from the spike): five rooms, emitters with exponent, curve of the pump for the day's outdoor temperature, direct water, sun in the first room.
HA runs the whole time and every device answers: no fault is ever reported. Rules tried: the note's B1/B2 (and its "room under its own minimum: open, counted 0"), and the same with one rule more:
a room under its minimum while its valve reads open holds EVERY valve of the house open."""
import sys
import numpy as np

UA = np.array([.06, .06, .05, .07, .05]); CAP = np.array([1.5, 1.5, 1.2, 1.8, 1.2]); WANT = 21.; BAND = 1.; MIN = 19.; LINK = .02; DT = 1 / 12


def run(out, sun, days, pairs=None, sensor=None, least=.5, house_rule=False, sigma=1.3, design=-25., over=1.0):
    """pairs[r] = the room whose water the entity 'valve r' really steers; sensor[r] = the room whose thermometer stands in slot r."""
    n = len(UA); pairs = list(range(n)) if pairs is None else pairs; sensor = list(range(n)) if sensor is None else sensor
    em = UA * (WANT - design) / (45 - WANT)**sigma                                       # sized for 45 C mean water at the design day
    T = np.full(n, WANT); low = np.zeros(n, bool); hist = []
    for k in range(int(days * 24 / DT)):
        h = k * DT % 24; o = out + 3 * np.cos((h - 15) / 24 * 2 * np.pi); S = np.zeros(n)
        S[0] = sun * max(0., np.sin((h - 8) / 8 * np.pi)) if 8 < h < 16 else 0.
        need = UA.sum() * (WANT - o); W = WANT + (need / em.sum())**(1 / sigma) * over     # the pump's own curve: every room just held
        seen = T[sensor]
        for r in range(n):
            if seen[r] >= WANT + .5 + BAND / 2: low[r] = True                              # B2: ceiling (wanted + half the band) + half the band
            elif seen[r] <= WANT + .5 - BAND / 2: low[r] = False
            if seen[r] < MIN: low[r] = False
        cmd = low.copy()
        if house_rule and (seen < MIN).any() and not low[np.argmin(seen)]: cmd[:] = False
        y = np.ones(n)
        for r in range(n): y[pairs[r]] = least if cmd[r] else 1.
        Q = em * y * np.maximum(W - T, 0)**sigma
        T = T + DT * (Q + S - UA * (T - o) + LINK * (T.sum() - n * T)) / CAP
        hist.append(T.copy())
    return np.array(hist)


if __name__=="__main__":
    print("five rooms, sun in room 1, 14 days; HA runs, every device answers. Coldest of each room over the last 7 days, C")
    print(f"{'outdoors':>9s}{'sun kW':>8s}  {'installation':44s}{'coldest room':>13s}{'mean of it':>11s}{'rooms under 19 C':>18s}")
    for out, sun in ((-5., 1.), (-10., 1.), (-20., .8), (-25., .6)):
        for name, kw in (("today: every valve open", dict(least=1.)), ("the note, wired right", {}), ("the note, valves 1 and 2 swapped", dict(pairs=[1, 0, 2, 3, 4])), ("the note, room 2's slot has room 1's sensor", dict(sensor=[0, 0, 2, 3, 4])),
                         ("the note proven (0), valves 1 and 2 swapped", dict(pairs=[1, 0, 2, 3, 4], least=0.)), ("the note proven (0), room 1's sensor in slot 2", dict(sensor=[0, 0, 2, 3, 4], least=0.)),
                         ("swapped, + the house rule", dict(pairs=[1, 0, 2, 3, 4], house_rule=True)), ("swapped, proven, + the house rule", dict(pairs=[1, 0, 2, 3, 4], least=0., house_rule=True))):
            T = run(out, sun, 14, **kw)[-int(7 * 24 / DT):]; r = T.min(0).argmin()
            print(f"{out:9.0f}{sun:8.1f}  {name:44s}{T[:, r].min():13.1f}{T[:, r].mean():11.1f}{int((T.mean(0) < 19).sum()):18d}")
