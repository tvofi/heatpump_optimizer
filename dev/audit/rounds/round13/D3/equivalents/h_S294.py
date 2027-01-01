"""S294: a user's performance map whose COP peaks at a middle supply row (the options flow accepts it: map_errors == {}), on a cold day."""
from hx import *
from custom_components.heatpump_optimizer import cop_law
TEXT = "-15 7\n35 1.6 3.5\n45 2.6 3.6\n55 1.5 2.5"
print("options flow verdict", cop_law.map_errors(TEXT, "heat_pump_cop_map"))
cfg = house(dhw=False, mixing_valve_mode="manual", buffer_tank_volume=750.0, heat_pump_cop_map=TEXT, house_heat_loss_coefficient=0.35)
o = opt_of(cfg, hours=24.0)
for out in (-15.0, -12.0):
    print("out", out, "charge ceiling", round(o._buffer_charge_ceiling(out), 3))
    s = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=out, buffer_tank_temperature=36.0)
    show("plan", o.optimize(inputs=inputs(s, 48, out, np.tile(np.r_[np.full(6, .5), np.full(6, 3.)], 4))))
