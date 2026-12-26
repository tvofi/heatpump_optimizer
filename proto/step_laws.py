"""step_laws.py: the exact zone step's guarantees, its error on real zone groups, and what one call costs."""
import dataclasses, time
import numpy as np
from heatpump_optimizer import thermal_model as TM, zone_physics as ZP
from heatpump_optimizer.zone_groups import ZoneGroupSpec, zone_arrays
import engines as E
rng = np.random.default_rng(3); low = 0.0; back = 0.0; worst_row = 0.0
for _ in range(3000):
    k = int(rng.integers(1, 33)); g = []
    for i in range(k):
        slab = rng.random() < .5
        g.append(ZoneGroupSpec(group_id=f"g{i}", label="g", thermal_mass_kwh_per_k=10 ** rng.uniform(-2, 2), ua_share=1., emitter_kind="slab" if slab else "direct",
                 slab_mass_kwh_per_k=10 ** rng.uniform(-2, 2) if slab else 0., slab_transfer_kw_per_k=10 ** rng.uniform(-3, 1) if slab else 0.,
                 adjacency=() if i == 0 else ((f"g{i-1}", 10 ** rng.uniform(-3, 1)),)))
    z = zone_arrays(tuple(g)); u = 10 ** rng.uniform(-3, 1, (2, k)); o = E.build_exact(z, u, 10 ** rng.uniform(-2, 1))
    low = min(low, o.phi.min(), o.gain.min())
    row = o.phi.sum(axis=2) + np.einsum("nij,nj->ni", o.gain[:, :, :k], u)  # a house at the outdoor temperature stays there
    live = np.concatenate([np.ones(k, bool), z.is_slab]); worst_row = max(worst_row, np.abs(row[:, live] - 1).max())
print(f"3000 random houses of 1 to 32 groups: smallest coefficient {low:.1e}, a house at the outdoor temperature drifts by {worst_row:.1e}")
groups = tuple(ZoneGroupSpec(group_id=f"z{i}", label="z", thermal_mass_kwh_per_k=c, ua_share=s, emitter_share=s, emitter_kind=kind, slab_mass_kwh_per_k=m, slab_transfer_kw_per_k=t, solar_share=s, area_share=s,
              adjacency=() if i == 0 else ((f"z{i-1}", .1),)) for i, (c, s, kind, m, t) in enumerate([(2., .3, "direct", 0., 0.), (1., .2, "slab", 3., .4), (3., .35, "slab", 5., .6), (.6, .15, "direct", 0., 0.)]))
n = 96; w = TM.WeatherSeries(outdoor_temps=-5 + 5 * np.sin(np.arange(n) / 15), solar_radiation=np.maximum(0, 300 * np.sin(np.arange(n) / 15 - 1)))
power = np.where(np.arange(n) % 16 < 8, 1.5, 0.)[None]; st = TM.ThermalState(room_temperature=21., slab_temperature=23., upper_floor_temperature=21., lower_floor_temperature=21., buffer_tank_temperature=35.)
for mode in ("none", "manual"):
    p = TM.ThermalParameters(zone_groups=groups, mixing_valve_mode=mode); runs = {}
    for name, b, s in (("euler", E.BUILD, E.STEP), ("exact", E.build_exact, E.step_exact)):
        ZP.build_step_operators, ZP.step_air_slab = b, s; m = TM.ThermalModel(p)
        ref = m.simulate_trajectory_batch(st, np.repeat(power, 90, axis=1), dataclasses.replace(w, outdoor_temps=np.repeat(w.outdoor_temps, 90), solar_radiation=np.repeat(w.solar_radiation, 90)), dt_hours=.25 / 90)["zone_air"][:, :, ::90]
        runs[name] = float(np.abs(m.simulate_trajectory_batch(st, power, w)["zone_air"] - ref).max())
    print(f"four groups, valve {mode}: worst air error against 10 s steps, K:", {k: round(v, 4) for k, v in runs.items()})
for label, over in (("one zone", {}), ("two zones", {"two_zone_enabled": True}), ("two zones, valve", {"two_zone_enabled": True, "mixing_valve_mode": "manual"})):
    p = TM.ThermalParameters(**over); out = []
    for a in ("today", "one", "exact"):
        m = TM.ThermalModel(E.arm(p, a)); cost = []
        for rows in (1, 97):
            x = np.repeat(power, rows, axis=0); m.simulate_trajectory_batch(st, x, w); t = time.perf_counter()
            for _ in range(20): m.simulate_trajectory_batch(st, x, w)
            cost.append((time.perf_counter() - t) / 20 * 1e3)
        t = time.perf_counter()
        for _ in range(300): m.simulate_step(st, 1.5, 0.)
        out.append(f"{a}: 1 row {cost[0]:.1f} ms, 97 rows {cost[1]:.1f} ms, one step {(time.perf_counter() - t) / 300 * 1e6:.0f} us")
    print(label, "|", " | ".join(out))
