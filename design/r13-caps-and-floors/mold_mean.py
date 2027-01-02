"""The mold floor from one humidity reading, a slow mean of it, or a mean of the moisture added indoors, on a moisture balance.

Air of 300 m3 at 0.35 air changes an hour, outdoor air at 85 % RH, showers and cooking as half-hour peaks, walls that take up
part of each swing. Need: the floor at the mean vapour pressure and outdoor temperature of the 72 h around the hour.
Prints, per house and rule, K h a day above the need and under it, inside the band 19..21 C, and the largest step between two hours.
Run: python3 mold_mean.py
"""
import math
import numpy as np

DT = 0.5
N = int(40 * 24 / DT)
t = np.arange(N) * DT


def psat(x):
    return 6.112 * np.exp(17.62 * x / (243.12 + x))


def dew(e):
    ln = np.log(np.maximum(e, 1e-9) / 6.112)
    return 243.12 * ln / (17.62 - ln)


def floor(e, out, f=0.75):
    return out + (dew(e / 0.8) - out) / f


def ema(x, tau):
    out, y = np.empty_like(x), x[0]
    a = -math.expm1(-DT / tau)
    for i, v in enumerate(x):
        y += a * (v - y)
        out[i] = y
    return out


def centred(x, hours=72):
    w = int(hours / DT)
    k = np.ones(w) / w
    return np.convolve(np.pad(x, w, mode="edge"), k, "same")[w:-w]


rng = np.random.default_rng(3)
weather = {
    "mild": 5 + 3 * np.sin(2 * np.pi * (t - 9) / 24),
    "swings": 2 + 6 * np.sin(2 * np.pi * t / (6 * 24)) + 3 * np.sin(2 * np.pi * (t - 9) / 24),
    "cold snap": np.where((t > 20 * 24) & (t < 26 * 24), -10.0, 6.0) + 2 * np.sin(2 * np.pi * (t - 9) / 24),
}
homes = {"dry": 5.0, "normal": 8.0, "damp": 11.0}
for wn, out in weather.items():
    for hn, kg in homes.items():
        room = 20.7 + 0.5 * np.sin(2 * np.pi * (t - 15) / 24)
        eo = 0.85 * psat(out)
        hour = t % 24
        g = np.full(N, 0.55 * kg / 24.0)
        for at, share in ((7.0, 0.15), (18.0, 0.15), (21.0, 0.15)):
            g = g + np.where((hour >= at) & (hour < at + DT), share * kg / DT, 0.0)
        e, wall, es = eo[0] + 4.0, eo[0] + 4.0, np.empty(N)
        for i in range(N):
            for _ in range(30):
                h = DT / 30
                src = g[i] / 300.0 * 1000.0 * 461.5 * 293.0 / 1e5  # hPa an hour
                e += h * (src - 0.35 * (e - eo[i]) - 1.5 * (e - wall))
                wall += h * 0.05 * (e - wall)
            es[i] = e
        need = np.clip(floor(centred(es), centred(out)) + (1 - 1 / 0.75) * (out - centred(out)), 19, 21)
        rules = {"reading": es, **{f"mean {k}h": ema(es, k) for k in (12, 24, 48, 72)},
                 "added 48h": eo + ema(es - eo, 48), "min(reading, 48h)": np.minimum(es, ema(es, 48))}
        skip = int(8 * 24 / DT)
        for rn, v in rules.items():
            f = np.clip(floor(v, out), 19, 21)[skip:]
            d = f - need[skip:]
            days = len(d) * DT / 24
            print(f"{wn:9s} {hn:6s} RH {100*np.mean(es/psat(room)):.0f}%  {rn:18s} above {np.sum(np.maximum(d,0))*DT/days:5.1f}  under {np.sum(np.maximum(-d,0))*DT/days:5.1f}  step {np.max(np.abs(np.diff(f))):.2f}")
