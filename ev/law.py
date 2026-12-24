"""The re-anchor law of the base against the head's with one ratio, to the bit; run once per tree, then compared."""
import random
import sys

side = sys.argv[1]
rng = random.Random(20261224)
B = {"scale_bounds": (0.3, 3.0), "ratio_bounds": (0.3, 3.0)}
if side == "base":
    from heatpump_optimizer.thermal_model import heat_loss_anchor_pair as pair, reanchor_heat_loss as law
else:
    from heatpump_optimizer.zone_groups import reanchor_zone_losses, zone_anchor_pair

    def pair(then, now, ratio, **k):
        got = zone_anchor_pair((then[0], (then[1],)), (now[0], (now[1] or 0.0,)), (ratio,), **k)
        return None if got is None else tuple((a, b[0]) for a, b in got)

    def law(then, now, scale, ratio, phi, **k):
        s, r, sr, rr = reanchor_zone_losses((then[0], (then[1],)), (now[0], (now[1],)), scale, (ratio,), (phi[0], (phi[1],)), **k)
        return s, r[0], sr, bool(rr)
none = resets = 0
for i in range(120000):
    lone = rng.random() < 0.2
    then = (rng.uniform(0.02, 0.6), 0.0 if lone else rng.uniform(0.0, 0.3))
    ratio, scale = rng.uniform(0.3, 3.0), rng.uniform(0.3, 3.0)
    now = (rng.uniform(0.02, 0.6), 0.0 if lone else rng.choice((then[1], rng.uniform(0.0, 0.3))))
    if rng.random() < 0.3:
        now = (then[0] * rng.uniform(0.93, 1.07), then[1] * rng.uniform(0.93, 1.07))
    phi = (rng.choice((0.0, 1.0, rng.random())), rng.choice((0.0, 1.0, rng.random())))
    p = pair(then, now, ratio, void=rng.random() < 0.1, step=0.05)
    if p is None:
        none += 1
        print("None")
        continue
    try:
        got = law(*p, scale, ratio, phi, **B)
    except (ZeroDivisionError, ValueError) as err:
        got = (type(err).__name__,)
    resets += any(x is True for x in got)
    print([x.hex() if isinstance(x, float) else x for pp in p for x in pp], [x.hex() if isinstance(x, float) else x for x in got])
print("none", none, "resets", resets, file=sys.stderr)
