"""What does a two-floor house's measured heat loss become when one floor's configured loss is set to 0, and then set back?

The stored learner (level, ratio, samples) goes through the production re-anchoring (`zone_learning.reanchored`), as an
options change does. Usage: python3 p2_reanchor.py <tree> [upper lower]
"""
import logging
import sys

from lib import use

label = use(sys.argv[1])
logging.disable(logging.CRITICAL)
from heatpump_optimizer import fabric_learning as fl, zone_learning as zl  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

UP, LOW = (float(x) for x in (sys.argv[2:4] or ("0.1", "0.1")))


def house(upper, lower):
    cfg = {"two_zone_mode": "on", "upper_floor_heat_loss": upper, "lower_floor_heat_loss": lower}
    return cfg, ThermalParameters.from_config(cfg)


def kw_per_k(p, level, split):
    return level * (p.upper_floor_heat_loss + p.lower_floor_heat_loss * split.ratio)


def edit(level, n, split, old, new):
    (cfg_a, a), (cfg_b, b) = house(*old), house(*new)
    stored = fl.heat_loss_anchors(a, cfg_a, False, split.ratio)
    live = fl.heat_loss_anchors(b, cfg_b, False, split.ratio)
    got = zl.reanchored((level, n), {zl.LOWER: split}, {zl.LOWER: split.ratio}, stored, live)
    if got is None:
        return level, n, split
    (level, n), splits = got
    return min(max(level, fl.HOUSE_HEAT_LOSS_SCALE_MIN), fl.HOUSE_HEAT_LOSS_SCALE_MAX), n, splits[zl.LOWER]._replace(ratio=zl.clipped(splits[zl.LOWER].ratio))


print(f"{label}: upper {UP} lower {LOW}; kW/K of the house: measured | lower floor set to 0 | set back (samples of level, ratio)")
for level in (1.0, 1.2, 1.4, 1.6, 2.0):
    for ratio in (0.7, 1.0, 1.3, 1.6, 2.0):
        for n in (400,):
            s0 = zl.Split(ratio, n)
            first = kw_per_k(house(UP, LOW)[1], level, s0)
            l1, n1, s1 = edit(level, n, s0, (UP, LOW), (UP, 0.0))
            zero = kw_per_k(house(UP, 0.0)[1], l1, s1)
            l2, n2, s2 = edit(l1, n1, s1, (UP, 0.0), (UP, LOW))
            back = kw_per_k(house(UP, LOW)[1], l2, s2)
            print(f"  level {level:.1f} ratio {ratio:.1f}: {first:.3f} | {zero:.3f} (level {l1:.2f}, n {n1}) | {back:.3f} (level {l2:.2f}, ratio {s2.ratio:.2f}, n {n2}, {s2.samples})")
