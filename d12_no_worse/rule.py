"""rule.py: one yardstick for the first day and the day after, for both trees.

HARD POINTS, never bought with money: hot water short of the requirement, rooms under their minimum, the store charged over its limit. Variant by
variant against main at the SAME price: a point is past the bar in a variant when the head's figure is beyond main's by more than main's own
spread over the variants (the null) and past BAR. The row is WORSE when the mean over the variants is, or two or more variants alone are. One
variant alone is `alone`: it is named and played again with two more prices before the row gets a word.
"""
import numpy as np

#: water: K*h missing in the day (the head's own miss on the first day, what it misses beyond main on the day after); window: K*h inside a use
#: window; opening: K under what a window asks for as it opens; cold, over: beyond main's.
BAR = {"water": 0.5, "window": 0.02, "opening": 2.0, "cold": 0.05, "over": 0.05}
SAYS = {"water": "hot water short by over 0.5 K*h", "window": "hot water short inside a use window", "opening": "store over 2 K under what a window asks for as it opens",
        "cold": "rooms colder than their minimum", "over": "store charged over its limit"}
VERSION = "2026-12-25.4"


def points(d, walk, need, when=None, flow=None):
    """What the house meets on ``walk``: K*h over (hot) and under (cold) the rooms' limits, missing hot water, and the store over its limit."""
    dt, when = 0.25, when or {}
    air = [np.array(walk[k], dtype=float)[1:] for k in ("upper", "lower") if d[k]] or [np.array(walk["room"], dtype=float)[1:]]
    out = {"cold": dt * float(np.maximum(d["min"] - np.min(air, axis=0), 0).sum()), "hot": dt * float(np.maximum(np.max(air, axis=0) - d["max"], 0).sum())}
    out["low"] = float(np.min(air))  # the coldest a room gets, C; under the minimum it is a hard point, above it a figure to read
    tank = np.array(walk["dhw"], dtype=float)[1:] if walk.get("dhw") is not None and len(walk["dhw"]) else np.zeros(0)
    m = min(len(tank), len(need or ()))
    gap = np.maximum(np.array(need, dtype=float)[:m] - tank[:m], 0) if m else np.zeros(0)
    inside = np.array(when.get("inside") or [1] * m, dtype=float)[:m]  # without the marks every step counts as inside a window
    out["water"], out["window"] = dt * float(gap.sum()), dt * float((gap * inside).sum())
    out["opening"] = max((float(gap[i]) for i in when.get("opening") or () if i < m), default=0.0)
    out["over"] = out["over_user"] = 0.0
    if d.get("buffer") and walk.get("buffer") is not None and len(walk["buffer"]):
        store = np.array(walk["buffer"], dtype=float)
        limit = np.full(len(store) - 1, d["top"], dtype=float)
        out["over_user"] = float(np.maximum(store[1:] - np.maximum(store[:-1], limit), 0).sum())  # the user's limit alone, no permission of the tree's own
        if d.get("combi") and flow is not None and len(flow) == len(limit):
            limit = np.maximum(limit, np.array(flow) + 0.05)
        if d.get("cycle"):  # met where the store stood within half a kelvin of it for twenty minutes
            met = np.flatnonzero((store[1:-1] >= d["cycle"] - 0.5) & (store[2:] >= d["cycle"] - 0.5))
            limit[:met[0] + 2 if len(met) else None] = np.maximum(limit[:met[0] + 2 if len(met) else None], d["cycle"])
        out["over"] = float(np.maximum(store[1:] - np.maximum(store[:-1], limit), 0).sum())
    return out


def held(d, walk):
    """The end heat of the masses with the store and the separate tank held to the user's limits, and in full: kWh by mass."""
    left = {k: mass * float(walk[k][-1]) for k, mass in d["mass"].items() if mass and walk.get(k) is not None and len(walk[k])}
    top = {"buffer": d["top"], "dhw": d.get("hot_top") or 1e9}
    return {k: min(v, d["mass"][k] * top.get(k, 1e9)) for k, v in left.items()}, left


def unit(px):
    """The price a kWh of end heat is worth, where no objective prices it."""
    return (float(np.percentile(px, 25)) / 4.0 + float(np.mean(px)) / 3.0) / 2.0


def hard(ms, hs, second=False):
    """(worse, alone) over the variants, ``ms`` and ``hs`` paired at the same price. ``second``: the day after."""
    worse, alone = [], []
    for k, bar in BAR.items():
        a, b = np.array([m[k] for m in ms], dtype=float), np.array([h[k] for h in hs], dtype=float)
        null = float(a.max() - a.min())

        def past(gap, level):
            if gap <= null + 1e-9:
                return False
            if k == "opening":
                return level > bar and gap > 0.02
            return (level if k == "water" and not second else gap) > bar
        single = [bool(past(y - x, y)) for x, y in zip(a, b)]
        if past(float((b - a).mean()), float(b.mean())) or sum(single) > 1:
            worse.append(k)
        elif sum(single) == 1:
            alone.append(k)
    return worse, alone


def word(ma, he, tol):
    """The word on the number: every variant past every one of main's, or not."""
    return "WORSE" if min(he) > max(ma) + tol else "better" if max(he) < min(ma) - tol else "LEANS" if np.median(he) > np.median(ma) + tol else "equal"
