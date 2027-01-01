"""S253: two tanks joined top and bottom with the pump on the joining pipe (tank_coupling=joined, pump_inlet=joining_pipe):
the reference's pump flow charges its wood tank, so the tank's assumed temperature sizes the coupling flux."""
from hx import *
cfg = house(two_zone=True, dhw=False, mixing_valve_mode="manual", wood_furnace_enabled=True, wood_tank_volume=500.0,
            buffer_tank_volume=500.0, tank_coupling="joined", pump_inlet="joining_pipe", topology_layout="two_tank_4way",
            wood_tank_top_entity="sensor.wood")
for out in (-5.0, 5.0):
    o = opt_of(cfg, hours=24.0)
    p = o.model.params
    s = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=out, upper_floor_temperature=21.0,
                     lower_floor_temperature=21.0, buffer_tank_temperature=35.0, wood_tank_temperature=40.0)
    print("layout", p.topology_layout, p.two_tank_modelled, p.tank_coupling, p.pump_inlet)
    show("out=%g" % out, o.optimize(inputs=inputs(s, 48, out, 1.5)))
