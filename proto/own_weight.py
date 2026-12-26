"""own_weight.py: part 1's loss, a legacy zone's own weight, against today's over random houses, to the bit. `share` is revision 1's shape."""
import random, warnings
warnings.simplefilter("ignore")
from heatpump_optimizer import thermal_model as TM
from heatpump_optimizer.zone_groups import ZoneGroupSpec, legacy_zone_groups
def bases(p):
    own = tuple(g.ua_share for g in legacy_zone_groups(p))
    if not p.zone_groups:
        return own
    house, shares = sum(own), sum(g.ua_share for g in p.zone_groups)
    return tuple(house * g.ua_share / shares for g in p.zone_groups)
def by_share(p):
    own = [g.ua_share for g in legacy_zone_groups(p)]
    return tuple(sum(own) * u / sum(own) for u in own)
r = random.Random(1); N = 20000
moved = {f"{h}, {a}": 0 for h in ("one zone", "two zones") for a in ("own weight", "share")}; groups = 0
def u(): return r.uniform(.02, .6)
for i in range(N):
    for name, kw in (("one zone", dict(heat_loss_coefficient=u())),
                     ("two zones", dict(two_zone_enabled=True, upper_floor_heat_loss=u(), lower_floor_heat_loss=u(), lower_floor_loss_ratio=r.uniform(.5, 2.)))):
        p = TM.ThermalParameters(**kw); ratios = (1.0, p.lower_floor_loss_ratio) if p.two_zone_enabled else (1.0,)
        today = ((p.upper_floor_heat_loss, p.lower_floor_heat_loss_learned) if p.two_zone_enabled else (p.heat_loss_coefficient,), p.house_heat_loss_base)
        for arm, f in (("own weight", bases), ("share", by_share)):
            loss = tuple(b * q for b, q in zip(f(p), ratios)); moved[f"{name}, {arm}"] += (loss, sum(loss)) != today
        p.zone_groups = tuple(ZoneGroupSpec(group_id=f"g{k}", label="g", ua_share=u()) for k in range(r.randint(1, 6)))
        groups += bases(p) != p.zone_loss_bases
print(f"{N} random houses each; houses whose zone losses or house loss move by a bit: {moved}; stored groups: {groups} of {2 * N}")
