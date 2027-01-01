"""S293: net(lo) exactly 0 on grid-step settings: UA 0.35, 6 kW pump, a performance map with COP 2.05 at 35 C supply that peaks
at 45 C, the buffer-room probe reading 35 C (no standing loss at 35 C) and a -15 C forecast. At 20 C in that room: no tie."""
from hx import *
from custom_components.heatpump_optimizer import cop_law
TEXT = "-15 7\n35 2.05 3.5\n45 2.6 3.6\n55 1.5 2.5"
print("options flow verdict", cop_law.map_errors(TEXT, "heat_pump_cop_map"))
for room in (20.0, 35.0):
    o = opt_of(house(dhw=False, mixing_valve_mode="manual", buffer_tank_volume=750.0, house_heat_loss_coefficient=0.35, heat_pump_cop_map=TEXT), hours=24.0)
    o.model.params.buffer_room_current = room  # what coordinator._live_sensor_fields pushes each cycle
    s = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-15.0, buffer_tank_temperature=36.0)
    print("room", room, "ceiling", round(o._buffer_charge_ceiling(-15.0), 3))
    show("plan", o.optimize(inputs=inputs(s, 48, -15.0, np.tile(np.r_[np.full(6, .5), np.full(6, 3.)], 4))))
