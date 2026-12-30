"""The production route: a new params object published on the same model."""
import copy, dataclasses, numpy as np, os, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.expanduser("~/out/exp_inplace.py")).read())
bad = 0
for vm in ("none", "manual"):
    for f, v in (("two_zone_enabled", False), ("house_heat_loss_scale", 1.5), ("upper_floor_heat_loss", .3), ("slab_thermal_mass", 4.), ("inter_zone_transfer", .8), ("buffer_tank_volume", 100.), ("emitter_design_delta_t", 4.), ("radiator_power_fraction", .8), ("cop_nominal", 2.), ("internal_gains", 1.5), ("emitter_evidence", 1.)):
        p = ThermalParameters(two_zone_enabled=True, mixing_valve_mode=vm, mixing_valve_target=21., buffer_tank_volume=500.); q = dataclasses.replace(p, **{f: v})
        for nm, g in (("walk", walk), ("step", step)):
            m = ThermalModel(p); g(m); m.params = q; d = np.abs(g(m)-g(ThermalModel(dataclasses.replace(q)))).max()
            if d: bad += 1; print("STALE on a new object", f, vm, nm, d)
print("published params:", bad, "stale")
# many short-lived objects: an identity key could meet a reused address
m = ThermalModel(p); w0 = 0
for i in range(3000):
    m.params = dataclasses.replace(p, house_heat_loss_scale=.5+i/3000.); a = step(m)
    if i % 50 == 0: w0 = max(w0, np.abs(a-step(ThermalModel(dataclasses.replace(p, house_heat_loss_scale=.5+i/3000.)))).max())
print("reused address, worst", w0)
