"""zones_check.py: the same charge below on a house of three zone groups (no D12 row has one): the batch walk and the joint walk agree, the lower zone gains it."""
import dataclasses, sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import numpy as np
from heatpump_optimizer import thermal_model as TM, zone_groups as Z
from heatpump_optimizer.optimizer import _with_dhw_power
for n in (2, 3):
    groups = tuple(Z.ZoneGroupSpec(str(k), str(k), **({"emitter_kind": "slab", "slab_mass_kwh_per_k": 4., "slab_transfer_kw_per_k": .5} if k == 0 else {})) for k in range(n))
    p = TM.ThermalParameters(zone_groups=groups, zone_loss_ratios=(1.,) * n, mixing_valve_mode="manual", buffer_tank_volume=300., dhw_enabled=True, dhw_tank_volume=300., one_store=True, dhw_effectiveness=.85, dhw_charge_below=.7)
    m, s = TM.ThermalModel(p), TM.ThermalState(buffer_tank_temperature=30., dhw_temperature=45.)
    air, sp, hw = TM.WeatherSeries(outdoor_temps=np.zeros(8), dhw_alone=True), np.full(8, .5), np.array([1.5] + [0.] * 7)
    a, b = (m.simulate_trajectory_with_dhw(s, sp, w, air)[5][1] for w in (hw, hw * 0))
    heat = TM.charge_below_kw(p, TM.dhw_charge_kw(m, 45., 1.5, 0., None, 1.5)) * .25
    plan = _with_dhw_power(air, hw, m)
    t = m.simulate_trajectory_batch(s, np.stack([sp, sp]), plan)["buffer"][0], m.simulate_trajectory_batch(s, np.stack([sp, sp]), air)["buffer"][0]
    print(n, "groups active", p.nzone_active, "| heat below %.3f, joint walk gains %.3f, batch gains %.3f of its own %.3f kWh" % (heat, (a - b) * TM.buffer_capacity(p), (t[0][1] - t[1][1]) * TM.buffer_capacity(p), plan.store_below_kw[0] * .25))
