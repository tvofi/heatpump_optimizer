"""Why the hot rows lose against the rail (point 1 of the verdict): one number split by term, same plan pairs as plant.py.
python3 proto/hot.py <dir of plans>, from the repository root."""
import sys; folder = sys.argv[1]; src = open(__file__.replace("hot.py", "plant.py")).read().split("print(\"plant valve")[0]
src = src.replace("under += dt", "ROOMS.append(list(T)) if k % 15 == 14 else None; under += dt"); ROOMS = []
__file__ = __file__.replace("hot.py", "plant.py"); sys.argv = ["plant.py", folder]; exec(src)
W = 5.0
def number(name, valve, fs, rule, level, seed):
    ROOMS.clear(); two, tank, room, _, litres, shift, ua = CASES[name]; pl = np.load(f"{folder}/{name}.{level}.npz")
    v = day(two, tank, room, litres, shift, ua, valve, pl["power"], pl["mask"], rule, fs, seed)
    z = np.array(ROOMS); lo, hi, tg = 20.0, 23.0, 21.0; kwh = float(pl["power"].sum() / 4)
    pen = W / z.shape[1] * float((10 * np.maximum(0, lo - z) ** 2 + 5 * np.maximum(0, z - hi) ** 2 + 2 * np.maximum(0, lo - z)).sum())
    pull = 0.025 * W / z.shape[1] * float((((z - tg) / 1.5) ** 2).sum())
    return np.array([v[3], pen, pull, kwh])
print("hot rows, mean of 4 draws: money net of end heat | limits | pull to the target | kWh bought; today's rail with the plan that does not know -> with the plan that knows")
for name in [c for c in CASES if c.endswith("hot")]:
    for valve in ("3way", "4way"):
        for fs in (0.7,) if CASES[name][0] else (0.0, 1.0):
            g = {l: np.mean([number(name, valve, fs, r, lv, s) for s in range(4)], axis=0) for l, r, lv in (("driven", "always", "on"), ("rail", "today", "on"), ("told", "today", "today"), ("told+stop", "guarded", "today"))}
            print(f"{valve} {name:12s} {fs} " + " | ".join(f"{k}: money {v[0]:.2f} limits {v[1]:.2f} pull {v[2]:.2f} kWh {v[3]:.1f} sum {v[:3].sum():.2f}" for k, v in g.items()))
