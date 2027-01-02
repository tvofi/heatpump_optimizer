"""The reviewer's own draw: seeded houses, half with a pump that takes its mode at once, half that does not; a cap window in half of
them, carried by the plan (dhw_room_kw) with every step inside it. Usage: houses.py <first> <last>. One JSON line per house."""
import os, sys, json, random; sys.path.insert(0, os.path.dirname(__file__))
from own import *
for seed in range(int(sys.argv[1]), int(sys.argv[2])):
    R = random.Random(seed * 7919 + 5); n = R.choice([8, 10, 12]); cap = R.choice([1.8, 2.4, 3.2]); a = R.randrange(1, n - 3); z = R.randrange(a + 2, n + 1)
    capped = R.random() < .5; caps = [cap if capped and a <= i < z else 4.0 for i in range(n)]
    names = []
    for i in range(n):
        d = R.choice("hhwwi"); kw = min(R.choice([1.0, 1.5, 2.0, 2.5, 3.0, 4.0]), caps[i])
        k = f"s{seed}_{i}"; KW[k] = (kw, 0.0) if d == "h" else (0.0, kw) if d == "w" else (0.0, 0.0); names.append(k)
    kind = "takes" if seed % 2 == 0 else R.choice(["late", "ignores", "raises", "ownturn"])
    kw = dict(how="ignores" if kind == "ownturn" else kind, late=R.randrange(1, 12) if kind == "late" else 0)
    if kind in ("ignores", "raises", "ownturn"):
        t, own, du = 0, {}, R.choice(["DHW", "Heating"])
        while t < 15 * n: own[t] = du; du = "DHW" if du == "Heating" else "Heating"; t += R.randrange(5, 75)
        kw["own"] = own
    def hook(r, m, when):
        if when == "before" and m == 0: r.coord._optimization_result.dhw_room_kw = list(caps)
    r, w, _ = measure("", names, show=False, hook=hook, every=R.choice([5, 10, 30, 30, 60]), phase=R.randrange(0, 30), **kw)
    hz = [float(s[FREQ]) for _, s in r.log]; step = [KW[names[m // 15]] for m in range(len(hz))]
    du = ["DHW" if y else "Heating" if x else None for x, y in step]
    other = [m for m in range(6, len(hz)) if du[m] and r.truth[m] != du[m]]
    stand = {m for m in other if abs(hz[m] - 20 * sum(step[m])) < 1}
    own_ = {m for m in range(6, len(hz)) if du[m] and r.truth[m] == du[m] and abs(hz[m] - 20 * sum(step[m])) >= 1}
    over = {m for m in range(6, len(hz)) if du[m] and hz[m] / 20 > caps[m // 15] + .05}
    def longest(q):
        b = c = 0
        for m in range(len(hz)): c = c + 1 if m in q else 0; b = max(b, c)
        return b
    wr = sum(1 for m, v in w if du[min(m, len(hz) - 1)] and r.truth[m] != du[m] and abs(v - 20 * sum(step[m])) < 1)
    print(json.dumps([seed, kind, capped, wr, len(stand), len(own_), len(over), longest(stand | own_), longest(over), len(w)]))
