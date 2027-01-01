"""Ceiling-probe duration and fit step an unvalved house is given (public SystemIdentification.arm/step)."""
import logging; logging.disable(50)
from datetime import datetime, timedelta, timezone
import numpy as np
from custom_components.heatpump_optimizer import sysid as s
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel
NIGHT = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
cheap = np.full(96, 0.5); cheap[40:] = 2.0
def sizes(p, out):
    m = ThermalModel(p); cop = m.compute_cop(out); h = s.HousePlant.of_params(p)
    two = p if p.two_zone_enabled else None
    e = s.SystemIdentification(s.SysIdConfig()); e._two_zone_plant = two
    probe = s.probe_step_hours(h, two, 21.0, out, h.delivered_heat(cop, p.max_electrical_power), e.config)
    fit = e._size_step_power(p.max_electrical_power, cop, 21.0, out, h)
    return probe, fit
for two in (False, True):
  for pw in (3.0, 5.0, 8.0, 12.0):
    for ua, c in ((0.15, 8.0), (0.3, 15.0), (0.5, 40.0)):
      for heat in (35.0, 45.0, 55.0):
        for der in (0.0, 0.2):
          kw = dict(upper_floor_heat_loss=ua/2, lower_floor_heat_loss=ua/2, upper_floor_thermal_mass=c/2, lower_floor_thermal_mass=c/2) if two else {}
          p = ThermalParameters(two_zone_enabled=two, heat_loss_coefficient=ua, room_thermal_mass=c, max_electrical_power=pw, flow_heat_c=heat, cop_partload_derate=der, **kw)
          for out in (-5.0, 2.0, 10.0):
            print(two, pw, ua, c, heat, der, out, sizes(p, out))
