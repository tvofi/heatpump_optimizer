"""F1: in how many of the setup's own two-floor houses the floors' losses miss the house's figure.   python3 p1_setup_share.py <tree>"""
import itertools
import sys

import lib

lib.use(sys.argv[1])
from heatpump_optimizer import presets as P  # noqa: E402

n = miss = 0
for s, e, f, area, r in itertools.product(P.STRUCTURES, P.ERAS, P.FOUNDATIONS, range(80, 261, 5), (0.35, 0.4, 0.45, 0.5, 0.55, 0.6)):
    d = P.derive(P.BuildingPreset(
        structure=s, era=e, foundation=f, heated_area_m2=float(area), upper_emitter=P.EMITTER_RADIATORS,
        lower_emitter=P.EMITTER_FLOOR, upper_area_ratio=r, two_zone=True).validate())
    n += 1
    miss += round(d["upper_floor_heat_loss"] + d["lower_floor_heat_loss"], 8) != round(d["house_heat_loss_coefficient"], 8)
print(f"{miss} of {n} setups: upper + lower is not the house's figure at 8 decimals")
