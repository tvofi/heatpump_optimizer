"""Does C9 hold the minimum flow with thermostats that do not follow its law?

C9 reckons a room's opening from the setpoint reported and the temperature measured: (setpoint - air) / 1 K + 0.5. An
electronic radiator thermostat regulates: it moves its valve until the air is at the setpoint (here proportional and integral,
0.6 a kelvin and 90 min, a textbook figure). 20 rooms, minute by minute, real weather, 12 of them with sun; ceilings half a
degree over the wanted 21 in the sunny rooms and one degree in the others; C9's common lift at once, falling at a block.
`curve`: water that holds 21 with the valves about three quarters open; `warm`: 5 K more, as a pump on today's curve gives
it when many rooms are throttled. Metric over 7 days: the real sum of shares times openings (share of the time under 1, lowest),
the mean lift, K, and the rooms' mean air. Control: thermostats that do follow the law.
Usage: python3 -I flow.py <folder with the weather files>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import wx  # noqa: E402

N, KP, TI = 20, 0.6, 90.0


def run(law, start, total, extra, reads=False, days=7, step=.5, seed=1):
    g = np.random.default_rng(seed)
    tout, sun, _ = wx.load(sys.argv[1], "munich")
    at = start * 48 + np.arange(days * 1440) / 30
    out_m, sun_m = (np.interp(at, np.arange(len(a)), a) for a in (tout, sun))
    share, face = total / N, np.where(np.arange(N) < 12, g.uniform(.3, 1., N), 0.0)
    T, I, lift = 21.0 + g.uniform(-.2, .3, N), np.full(N, .7), 0.0
    ceil = np.where(face > 0, 21.5, 22.0)
    o, real, lifts, air, sent = np.full(N, .7), [], [], [], 0
    for m in range(days * 1440):
        seen = np.round(T / .1) * .1

        def total_at(up):
            if reads:  # the valve's own position, and what a rise of the setpoint adds to it at once
                return (share * np.clip(o + KP * (up - lift), 0, 1)).sum()
            return (share * np.clip(ceil + up - seen + .5, 0, 1)).sum()
        need = 0.0
        while total_at(need) < 1 - 1e-9 and need < 6:
            need += step
        new = need if m % 360 == 0 else max(lift, need)
        sent += new != lift
        lift = new
        e = ceil + lift - T
        if law == "follows it":
            o = np.clip(e + .5, 0, 1)
        else:
            I = np.clip(I + KP / TI * e, 0, 1)
            o = np.clip(KP * e + I, 0, 1)
        hot = 21 + .624 * (21 - out_m[m]) + 2 + extra
        T = T + (o * .1 * np.maximum(hot - T, 0) - .06 * (T - out_m[m]) + 1.5 * face * sun_m[m]) / 1.5 / 60
        real.append(share * o.sum())
        lifts.append(lift)
        air.append(T.mean())
    real = np.array(real)
    return 100 * (real < 1 - 1e-6).mean(), real.min(), np.mean(lifts), np.mean(air), sent / days


if __name__ == "__main__":
    print("thermostat   water  shares' sum | 12 to 18 January: % of time under 1, lowest sum, mean lift K, mean air, lifts a day | 20 to 26 February")
    for total in (1.25, 1.5, 2.0):
        for name, extra in (("curve", 0.0), ("warm", 5.0)):
            for law, reads in (("follows it", False), ("regulates", False), ("regulates", True)):
                print(f"{law + (', read' if reads else ''):17s}{name:6s}{total:5.2f}" + "".join("  | %5.1f %5.2f %5.2f %6.2f %5.1f" % run(law, a, total, extra, reads) for a in (89, 128)), flush=True)
