"""Bit identity: random houses, one to three zones, every store; a digest per case. Run at both trees and diffed."""
import sys; from common import *; load(sys.argv[1])
import random, hashlib
from dataclasses import fields, replace
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters as P
SC = [f.name for f in fields(P) if f.compare and str(f.type) == "float" and f.name not in ("cop_reference_temp", "comfort_ceiling", "mixing_valve_target", "buffer_max_temp", "dhw_effectiveness", "dhw_charge_below")]
err = 0
for H, mk, S0 in houses():
    rng = random.Random("ident" + H); live = ThermalModel(mk())
    for i in range(60):
        p = mk()
        for f in rng.sample(SC, 12):
            v = getattr(p, f); setattr(p, f, v * rng.uniform(0.6, 1.6))
        if p.zone_groups: p.zone_loss_ratios = tuple(rng.uniform(.7, 1.4) for _ in p.zone_groups)
        s = replace(S0, room_temperature=rng.uniform(16, 24), slab_temperature=rng.uniform(18, 32), buffer_tank_temperature=rng.uniform(25, 68))
        steps = [dict(electrical_power=rng.choice([0.0, rng.uniform(.5, 6)]), outdoor_temp=rng.uniform(-20, 15), wind_speed=rng.choice([0.0, rng.uniform(0, 12)]), precipitation=rng.choice([0.0, 2.0]),
                 solar_radiation=rng.choice([0.0, rng.uniform(0, 700)]), dt_hours=rng.choice([.25, .5, 1.0]), external_heat_kw=rng.choice([0.0, 2.0]), humidity=rng.choice([None, 90.0]), hour_of_day=rng.uniform(0, 24)) for _ in range(12)]
        if i % 2: live.params = p; m = live          # one model walked through the houses
        else: m = ThermalModel(p)
        try: r = repr(out(m, s, True, steps))
        except Exception as e: r = type(e).__name__ + str(e); err += 1
        print(H, i, hashlib.sha256(r.encode()).hexdigest())
print("errors", err)
