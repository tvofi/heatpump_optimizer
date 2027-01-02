"""Hourly weather of a public archive, on the spike's half-hour grid. SUN is 1 at 800 W/m2 on a south wall.

One file a city, `<city>.json`, as the Open-Meteo archive answers: hourly temperature_2m and global_tilted_irradiance, tilt 90,
azimuth 0, 2025-10-15 to 2026-04-15; stockholm, copenhagen, amsterdam, munich. spike.py and kernel.c of `design/r13-per-room-r5`
lie beside the scripts that import `spike`.
"""
import json
import numpy as np


def load(folder, city):
    d = json.load(open(f"{folder}/{city}.json"))["hourly"]
    t, g = (np.array([0.0 if v is None else v for v in d[k]], float) for k in ("temperature_2m", "global_tilted_irradiance"))
    x, xi = np.arange(len(t)), np.arange(0, len(t) - 0.5, 0.5)
    return np.interp(xi, x, t), np.interp(xi, x, g) / 800.0, d["time"]


def see(S, tout, sun, k):
    """The spike's day as a plan made at half hour `k` sees it: 24 h from there, at their places of the clock."""
    i0 = k % S.N
    idx = np.arange(S.N)
    at = np.where(idx >= i0, k - i0 + idx, k - i0 + S.N + idx)
    S.OUT, S.SUN = tout[at].copy(), sun[at].copy()
    return i0
