"""The judgement in batch form: the share of a reading's lift over outdoors that comes and goes at once with the heat."""
import numpy as np


def instant_share(r, x, o, sun, minutes, step_h=1.0, x_is_heat=False, half_life_h=None):
    """For one reading: (share, t, rows). `x` is water (degC) or heat (kW)."""
    k = max(1, int(round(step_h * 60 / minutes))); h = k * minutes / 60
    if x_is_heat and k > 1:                                          # the step's mean power
        m = len(x) // k * k
        x = np.repeat(np.asarray(x, float)[:m].reshape(-1, k).mean(1), k)
        r, o, sun = (np.asarray(a, float)[:m] for a in (r, o, sun))
    r, x, o, sun = (np.asarray(a, float)[k - 1::k] for a in (r, x, o, sun))
    X = x if x_is_heat else x - r
    dr, dx = np.diff(r), np.diff(x)
    A = np.column_stack([dx, X[:-1] * h, (o - r)[:-1] * h, np.full(len(dr), h)])
    ok = np.isfinite(A).all(1) & np.isfinite(dr) & (sun[:-1] <= 10) & (sun[1:] <= 10)
    w = np.ones(len(dr)) if half_life_h is None else .5 ** ((len(dr) - 1 - np.arange(len(dr))) * h / half_life_h)
    A, dr, w, X0, L = A[ok], dr[ok], w[ok], X[:-1][ok], (r - o)[:-1][ok]
    if len(dr) < 12:
        return 0.0, 0.0, len(dr)
    G = (A * w[:, None]).T @ A + np.diag([1e-9] * 4); c = np.linalg.solve(G, (A * w[:, None]).T @ dr)
    e = dr - A @ c; n = w.sum() ** 2 / (w ** 2).sum()
    s2 = (w * e * e).sum() / w.sum() * n / max(1, n - 4)
    cov = np.linalg.inv(G) * s2
    lift = (w * L).sum() / w.sum(); mean_x = (w * X0).sum() / w.sum()
    return (float(c[0] * mean_x / lift) if lift > 0 else 0.0), float(c[0] / np.sqrt(max(cov[0, 0], 1e-18))), len(dr)
