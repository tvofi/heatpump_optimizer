"""probe.py: a pump probe sized on the house as one zone against what the zone groups then do; K groups, no valve."""
import sys, math
from dataclasses import replace
from est import np, ThermalModel, ThermalState, ThermalParameters
from heatpump_optimizer.zone_groups import ZoneGroupSpec, zone_arrays
rng = np.random.default_rng(5)
def rise(m, st, q, hold, hours=2.0, dt=1 / 12):
    a = b = st; worst = 0.0
    for _ in range(round(hours / dt)):
        a = m.simulate_step(a, 0.0, 0.0, 0.0, 0.0, 0.0, dt, measured_heat_kw=q); b = m.simulate_step(b, 0.0, 0.0, 0.0, 0.0, 0.0, dt, measured_heat_kw=hold)
        za, zb = (np.array(x.zone_temperatures or [x.room_temperature]) for x in (a, b)); worst = np.maximum(worst, za - zb)
    return worst
for name, spread in (('null: equal groups', 1.0), ('emitter, mass and loss within x1.5', 1.5), ('within x2.5', 2.5)):
    first, hot = [], []
    for _ in range(40):
        k = int(rng.integers(2, 9)); w = lambda: spread ** rng.uniform(-1, 1, k)
        mass, ua, em = (w() for _ in range(3)); mass = 8 * mass / mass.sum()
        gs = tuple(ZoneGroupSpec(group_id=f'g{i}', label='g', thermal_mass_kwh_per_k=float(mass[i]), ua_share=float(ua[i]), emitter_share=float(em[i]), adjacency=((f'g{i+1}', .03),) if i + 1 < k else ()) for i in range(k))
        # the house as one zone with every emitter on its air: the same total mass and loss
        one = (ZoneGroupSpec(group_id='h', label='h', thermal_mass_kwh_per_k=8.0),)
        P = lambda g: ThermalParameters(heat_loss_coefficient=.2, internal_gains=0.0, zone_groups=g, zone_loss_ratios=(1.0,) * len(g))
        hold = .2 * 21; base = ThermalState(room_temperature=21., slab_temperature=21., outdoor_temperature=0.)
        q = hold + 1.0; per_kw = rise(ThermalModel(P(one)), replace(base, zone_temperatures=(21.,), zone_slab_temperatures=(21.,)), q, hold).max(); q = hold + 0.8 / per_kw   # sized to a 0.8 K rise
        got = rise(ThermalModel(P(gs)), replace(base, zone_temperatures=(21.,) * k, zone_slab_temperatures=(21.,) * k), q, hold); first.append(got[0]); hot.append(got.max())
    print(f"{name:38s} asked 0.80 K; first group {np.min(first):.2f} to {np.max(first):.2f}, hottest group median {np.median(hot):.2f} worst {np.max(hot):.2f}")
