"""Can settings the forms accept reach a start past START_MAX? Least losses, strongest pump."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import survivors as r
for house, o in (("one-zone radiators", dict(heat_loss_coefficient=0.01)), ("two-zone radiators/radiators", dict(heat_loss_coefficient=0.01, upper_floor_heat_loss=0.001, lower_floor_heat_loss=0.001))):
    p = r.params(house, max_electrical_power=20.0, **o); print(house, [round(r.M["start:no-upper"]._start_scale(s, 1.0), 1) for s in [x.start for x in r.M["start:no-upper"].zone_specs(p)]])
