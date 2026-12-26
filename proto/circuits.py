"""circuits.py: one- and two-zone houses behind a valve that have learned their emitters, on emitter part 2's snapshot.

Today's explicit step against the zone engine at 30 s steps, one day. `share`: the engine as it stands, total times `emitter_share`;
`list`: the engine reading one conductance per zone. Prints the circuits, the curve at -15 degC and the largest difference of any zone's air, K."""
import dataclasses, warnings
warnings.simplefilter("ignore")
import numpy as np
from heatpump_optimizer import emitters as EM, sysid as S, thermal_model as TM, valve_store as VS, zone_physics as ZP
from heatpump_optimizer.zone_groups import legacy_zone_groups, zone_arrays, zone_loss
LIST = EM.zone_conductances
def share(p):
    return EM.emitter_circuits(p.legacy).total * zone_arrays(p.zone_groups).emitter_share
def use(f):
    for m in (VS, ZP, S): m.zone_conductances = f
def switched(p):
    q = dataclasses.replace(p); q.legacy = p; q.zone_groups = legacy_zone_groups(p)
    q.zone_loss_ratios = (1.0, p.lower_floor_loss_ratio)[:len(q.zone_groups)]
    return q
M, n = 30, 96
t = np.arange(n * M) / (4 * M)
w = TM.WeatherSeries(outdoor_temps=-5 + 5 * np.sin(t / 4), solar_radiation=np.maximum(0, 300 * np.sin(t / 4 - 1)))
power = np.where(t % 4 < 2, 1.5, 0.)[None]
st = TM.ThermalState(room_temperature=21., slab_temperature=23., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=35.)
R, F = "radiators", "floor"
for zones, up, low, stay in ((2, R, F, ""), (1, None, F, ""), (1, None, R, ""), (2, F, F, " (stays at the nameplate)")):
    for ev in (0., .5, 1.):
        p = TM.ThermalParameters(two_zone_enabled=zones == 2, mixing_valve_mode="manual", emitter_evidence=ev, upper_floor_emitter=up, lower_floor_emitter=low)
        old = TM.ThermalModel(p); a = old.simulate_trajectory_batch(st, power, w, dt_hours=.25 / M)
        ref = np.stack([a["upper"][0], a["lower"][0]] if zones == 2 else [a["room"][0]])
        curve = float(old.flow_target_for_indoor(21., -15.))
        out = []
        for name, f in (("share", share), ("list", LIST)):
            use(f); q = switched(p); m = TM.ThermalModel(q)
            b = m.simulate_trajectory_batch(st, power, w, dt_hours=.25 / M)["zone_air"][0]
            out.append(f"{name} {np.round(f(q), 3).tolist()} curve {VS.nzone_flow_set(q, zone_loss(m, [0.], [0.]), [-15.], [21.])[0]:.2f} off {np.abs(b - ref).max():.4f} K")
        print(f"{zones} zone(s) {up or ''}/{low}{stay} evidence {ev}: today {np.round(list(VS.two_zone_uas(p)) if zones == 2 else [VS.valve_ua(p)], 3).tolist()} curve {curve:.2f} | " + " | ".join(out))
