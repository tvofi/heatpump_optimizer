"""Which bare valves stay lowered, and how they enter the room law's `openings` (a shape for `room_law.py`, not production code). Run: python3 count.py
`lowered` is one function for the plan ([K, b]: rooms, schedules) and for the valves (b = 1). `openings` is the room law's own at dba2b8de8c05, word for word, and
`openings4` the same with bare valves in it."""
import itertools
import numpy as np
BAND_K, MOST_LIFT_K, _LIFT_HALVINGS = 1.0, 12.0, 14
LOWER_FROM_C = dict(switch=5., position=2.)                    # the two numbers, in one place
TABLE = {"switch": (0., None, 0.), "position": (.7, .9, .25)}  # heat the plan reckons with: lowered when mild, when cold (None: open), and the lowest opening


def _opened(s, a): return np.minimum(np.maximum((s - a) / BAND_K + 0.5, 0.0), 1.0)


def openings(setpoints, air, flow, ours):
    opened, parts = _opened(setpoints, air), flow[:, None]; short = (parts * opened).sum(0) < 1.0
    if not (ours.any() and short.any()): return opened
    low, high = np.zeros(air.shape[1]), np.full(air.shape[1], MOST_LIFT_K)
    for _ in range(_LIFT_HALVINGS):
        mid = 0.5 * (low + high); enough = (parts * _opened(setpoints + mid * ours[:, None], air)).sum(0) >= 1.0; low, high = np.where(enough, low, mid), np.where(enough, mid, high)
    return _opened(setpoints + np.where(short, high, 0.0) * ours[:, None], air)


def may(kind, proven, coldest):
    """The least share of its heat a lowered valve leaves, 1: never lowered. coldest: the reading and the next 24 h, None for none."""
    mild = proven or (coldest is not None and coldest >= LOWER_FROM_C[kind]); warm, cold, _ = TABLE[kind]; return warm if mild else (1. if cold is None else cold)


def lowered(want, warm, flow, radiators, half, answers, pump=True):
    """Which of the rooms that `want` it stay lowered, [K, b]. warm: air less ceiling; flow: each bare valve's part of the pump's
    least flow, 0 for a thermostat, which may close by itself, and for a silent valve; half: unproven and shut when lowered; radiators: valves, a floor loop one, over the whole house `radiators.sum()`. The coolest opens first, until both limits hold. pump: it has a least flow."""
    down, f, n = want.copy(), flow[:, None], (radiators * half)[:, None]; every = radiators.sum()
    alone = half & answers & (2 * radiators > every); down[alone] = False
    for _ in range(len(down)):
        over = 2 * (n * down).sum(0) > every; short = pump & ((f * ~down).sum(0) < 1.0 - 1e-9)
        can = down & answers[:, None] & (half[:, None] | ~over); go = (over | short) & can.any(0)
        if not go.any(): break
        pick = np.where(can, warm, np.inf).argmin(0); down[pick[go], np.flatnonzero(go)] = False
    return down


def openings4(setpoints, air, flow, ours, bare=None, least=None, radiators=None, half=None, answers=None):
    """`openings` with bare valves, heat shares. `bare` [K] marks them, `least` [K, b] is `may` at each step. A bare valve is a room that is open (setpoint +inf) or
    lowered (-inf), which the room law knows already, so `openings` itself does not change; without one this is the same call."""
    if bare is None or not bare.any(): return openings(setpoints, air, flow, ours)
    want = bare[:, None] & (air > setpoints) & (least < 1.); mine = np.where(bare, flow * answers, 0.)
    down = lowered(want, air - setpoints, mine, radiators, half, answers)
    told = np.where(bare[:, None], np.where(down, -np.inf, np.inf), setpoints)
    return np.maximum(openings(told, air, np.where(bare, mine, flow), ours & ~bare), np.where(down, least, 0.))


def by_hand(kinds, rad, warm, coldest, need, answers):
    """The same rule room by room, written apart from `lowered`, for the check."""
    every = sum(rad); share = [r / every for r in rad]; un = [k == "unproven" for k in kinds]
    down = {i for i, k in enumerate(kinds) if k != "thermostat" and warm[i] > 0 and may("position" if "position" in k else "switch", "unproven" not in k, coldest) < 1 and not (un[i] and answers[i] and 2 * rad[i] > every)}
    while True:
        over = 2 * sum(rad[i] for i in down if un[i]) > every; short = sum(share[i] for i, k in enumerate(kinds) if k != "thermostat" and i not in down and answers[i]) < need - 1e-9
        can = [i for i in down if answers[i] and (un[i] or not over)]
        if not (over or short) or not can: return down, over, bool(can)
        down.discard(min(can, key=lambda i: warm[i]))


def ours4(kinds, rad, warm, coldest, need, answers):
    rad = np.array(rad, float); bare = np.array([k != "thermostat" for k in kinds]); K = len(kinds); least = np.array([[may("position" if "position" in k else "switch", "unproven" not in k, coldest) if k != "thermostat" else 1.] for k in kinds])
    air = 21. + np.array(warm, float)[:, None]; flow = rad / rad.sum() / max(need, 1e-9); half = np.array([k == "unproven" for k in kinds]); a = np.array(answers)
    short = flow * a * bare if need else np.zeros(K); down = lowered(bare[:, None] & (air > 21.) & (least < 1.), air - 21., short, rad, half, a, need > 0)
    return set(np.flatnonzero(down[:, 0]))


CASES = (("4 rooms, unproven", ["unproven"] * 4, [1] * 4), ("5 rooms, unproven", ["unproven"] * 5, [1] * 5), ("1 room, 1 or 2 radiators, unproven", ["unproven"], [2]), ("1 room, position", ["position, unproven"], [1]),
         ("3 rooms, the first with 2 radiators, unproven", ["unproven"] * 3, [2, 1, 1]), ("slab of 5 loops and 3 radiators, unproven", ["unproven"] * 4, [5, 1, 1, 1]), ("slab of 3 loops and 3 radiators, unproven", ["unproven"] * 4, [3, 1, 1, 1]),
         ("2 proven, 2 unproven", ["proven", "proven", "unproven", "unproven"], [1] * 4), ("2 position, 3 unproven", ["position, unproven"] * 2 + ["unproven"] * 3, [1] * 5), ("3 thermostats, 2 unproven", ["thermostat"] * 3 + ["unproven"] * 2, [1] * 5), ("5 proven", ["proven"] * 5, [1] * 5))

if __name__ == "__main__":
    print(f"rooms that stay lowered when every bare room is too warm, the last one most\n{'house':48s}" + "".join(f"{t:>16s}" for t in ("+5 C", "+2 to +5 C", "under +2 C", "no forecast")) + "   (a position valve under +2 C: at 75 %)")
    for n, k, r in CASES:
        w = [1 + i / 10 for i in range(len(k))]; print(f"{n:48s}" + "".join(f"{' '.join(str(i + 1) for i in sorted(ours4(k, r, w, c, 0., [True] * len(k)))) or 'none':>16s}" for c in (5., 3., 0., None)))
    m = bad = apart = 0
    for n in range(1, 6):
        for kinds in itertools.product(("unproven", "proven", "position, unproven", "thermostat"), repeat=n):
            for first, c, mute, need in itertools.product((1, 3), (6., 3., None), (False, True), (0., .4)):
                rad = [first] + [1] * (n - 1); w = [1 + (7 * i % 5) / 2 + i / 100 for i in range(n)]; ans = [not (mute and i == 0) for i in range(n)]; d, over, can = by_hand(kinds, rad, w, c, need, ans); m += 1
                bad += over and can; apart += ours4(kinds, rad, w, c, need, ans) != d
                bad += c is None and any(kinds[i] == "unproven" for i in d) or (c == 3. and any(kinds[i] == "unproven" for i in d))
    print(f"{m} houses of up to five rooms, one valve silent or none: {bad} over a limit that a valve still answering could mend; {apart} where `lowered` and the rule written room by room differ")
    rng = np.random.default_rng(4); same = far = 0
    for _ in range(4000):
        K, b = rng.integers(1, 9), 16; s, a, f, o = rng.choice([17., 20., 21., np.inf, -np.inf], (K, 1)) + rng.normal(0, .5, (K, b)), 21 + rng.normal(0, 1.5, (K, b)), rng.random(K) * 2 / K * 2, rng.random(K) < .7
        want = openings(s, a, f, o); no = np.zeros(K, bool); same += np.array_equal(openings4(s, a, f, o, no), want) and np.array_equal(openings4(s, a, f, o), want)
        # a bare valve that is never to be lowered is a room without a thermostat
        one = no.copy(); one[0] = True; s2 = s.copy(); s2[0] = np.inf; o2 = o.copy(); o2[0] = False
        far += np.array_equal(openings4(s, a, f, o, one, np.ones((K, b)), np.ones(K), no, np.ones(K, bool)), openings(s2, a, f, o2))
    print(f"4000 random houses of 1 to 8 rooms, 16 schedules each: without bare valves `openings` the same to the last bit in {same}; one bare valve that may not be lowered is an open room in {far}")
