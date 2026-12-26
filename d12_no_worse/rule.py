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
#: 26.1: the reading rules are word for word those of 25.8; the houses get every setting from the program's own coordinator (settings.py).
VERSION = "2026-12-26.1"


def points(d, walk, need, when=None, flow=None):
    """What the house meets on ``walk``: K*h over (hot) and under (cold) the rooms' limits, the minimum as the product holds it in each step (``floor``), missing hot water, and the store over its limit."""
    dt, when = 0.25, when or {}
    air = [np.array(walk[k], dtype=float)[1:] for k in ("upper", "lower") if d[k]] or [np.array(walk["room"], dtype=float)[1:]]
    out = {"cold": dt * float(np.maximum(np.array(d["floor"], dtype=float) - np.min(air, axis=0), 0).sum()), "hot": dt * float(np.maximum(np.max(air, axis=0) - d["max"], 0).sum())}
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


#: Which of the two prices of `water_price` holds a row back over TWICE: "tap" or "store".
GATE = "store"


def excused(ms, hs):
    """Main leaves hot water short beyond its own null and the bar, and the head does not by as much: what the water costs is not held against the head."""
    a, b = [m["water"] for m in ms], [h["water"] for h in hs]
    return min(a) - max(b) > max(BAR["water"], max(a) - min(a))


def tenth(ms, hs):
    """The rooms' extra warmth over their maximum is at most a tenth of the hot water gained, both in K*h."""
    mid = lambda x, k: float(np.median([v[k] for v in x]))
    return mid(hs, "hot") - mid(ms, "hot") <= 0.1 * (min(m["water"] for m in ms) - max(h["water"] for h in hs))


def water_price(ms, hs, *after):
    """What the hot water served beyond main's costs, over the day, or over both days where the day after (ms, hs) is given as well.

    (extra money, kWh more at the tap, `tap` price, the factor GATE names, times over `tap`, `store` price, times over `store`). Extra money: the bills less
    the worth of the end heat, head less main, the end heat counted ONCE, after the last day. `tap`: the pump makes that tap heat at its hot-water COP at the
    day's mean outdoor temperature and the highest temperature asked for, at the day's mean price; printed, judges nothing. `store`: one store heats taps and
    rooms, so main's own heat and the extra tap heat made at the store temperatures the head keeps, less what main used. Over TWICE it the row does not pass."""
    mid = lambda x, k: float(np.median([v[k] for v in x]))
    spans = [(ms, hs), *([after] if after else [])]
    extra = sum(mid(h, "money") - mid(m, "money") for m, h in spans) - (mid(spans[-1][1], "stock") - mid(spans[-1][0], "stock"))
    kwh = tap = store = 0.0
    for m, h in spans:
        more = mid(h, "served") - mid(m, "served")
        kwh += more
        tap += max(more, 0.0) * mid(m, "tap_price")
        store += mid(m, "mean_price") * ((mid(m, "kwh") * mid(m, "cop") + more) / max(mid(h, "cop"), 0.1) - mid(m, "kwh"))
    times = lambda price: round(extra / price, 2) if price > 0.005 else (0.0 if extra <= 0.02 else 999.0)
    got = {"tap": times(tap), "store": times(store)}
    return round(extra, 2), round(kwh, 2), round(tap, 2), got[GATE], got["tap"], round(store, 2), got["store"]


def idle(walk, need, emit):
    """(K*h the store stands above what anything asks of it, K*h of store temperature in all). Asked: the hot-water requirement of the step, which
    holds the use windows and their run-up, or the flow the emitters need in the step, whichever is higher."""
    store = np.array(walk["buffer"], dtype=float)[1:] if walk.get("buffer") is not None and len(walk["buffer"]) else np.zeros(0)
    if not len(store) or len(need or ()) < len(store):
        return 0.0, 0.0
    ask = np.array(need, dtype=float)[:len(store)]
    if emit is not None and len(emit) == len(store):
        ask = np.maximum(ask, np.array(emit, dtype=float))
    return float(np.maximum(store - ask, 0).sum()) / 4, float(store.sum()) / 4


def needless(ms, hs):
    """(idle on main, idle on the head, extra store heat of the head, named): named where over half of the extra store heat, in K*h, is asked for by nobody."""
    mid = lambda x, k: float(np.median([v[k] for v in x]))
    more, extra = mid(hs, "idle") - mid(ms, "idle"), mid(hs, "store_kh") - mid(ms, "store_kh")
    return round(mid(ms, "idle"), 1), round(mid(hs, "idle"), 1), round(extra, 1), bool(more > 1.0 and more > 0.5 * extra)


def by_number(name):
    """A slab fed straight from a combi store with two zones keeps main's piping plan: judged on the one number, by the coordinator's ruling."""
    return "valve_upper_direct_slab/zones=True" in name and "dhw=combi" in name


def unit(px):
    """The price a kWh of end heat is worth, where no objective prices it."""
    return (float(np.percentile(px, 25)) / 4.0 + float(np.mean(px)) / 3.0) / 2.0


def hard(ms, hs, second=False, only=None):
    """(worse, alone) over the variants, ``ms`` and ``hs`` paired at the same price. ``second``: the day after, where the store over its limit is left out:
    a tree that breaks that limit by itself says nothing about the plan it started from, so each tree's OWN day after is asked for it (``only``)."""
    worse, alone = [], []
    for k, bar in BAR.items():
        if (k not in only) if only else (second and k == "over"):
            continue
        a, b = np.array([m[k] for m in ms], dtype=float), np.array([h[k] for h in hs], dtype=float)
        null = float(a.max() - a.min())

        def past(gap, level):
            if gap <= max(null, 0.02):  # the null, and never less than what the figures' own last digits move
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
