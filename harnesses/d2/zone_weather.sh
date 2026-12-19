#!/bin/bash
# docs/how-it-works.md "Heat loss, wind and rain" gives one formula, U_base x scale x (1 + wind_sensitivity x wind)
# x rain multiplier. Evaluates ThermalModel._zone_loss (two-zone) at 10 m/s wind and 3 mm/h rain and counts the
# zones whose coefficient differs from that formula. RESULT zones_off_doc_formula=<n>
ROOT=${1:-.}
cd "$ROOT" && timeout 300 python3 -I - <<'PY'
import sys, types, os
d = os.path.join(os.getcwd(), 'custom_components', 'heatpump_optimizer')
m = types.ModuleType('heatpump_optimizer'); m.__path__ = [d]; sys.modules['heatpump_optimizer'] = m
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
p = ThermalParameters(two_zone_enabled=True)
mdl = ThermalModel(p)
wind, rain = 10.0, 3.0
up, low = mdl._zone_loss(wind, rain)
def doc(u):
    return u * p.house_heat_loss_scale * (1 + p.wind_sensitivity * wind) * p.rain_heat_loss_multiplier
bad = 0
for name, code, base in (('upper', up, p.upper_floor_heat_loss), ('lower', low, p.lower_floor_heat_loss_learned)):
    print(name, 'code', round(float(code), 5), 'doc formula', round(doc(base), 5))
    bad += abs(float(code) - doc(base)) > 1e-9
print(f'RESULT zones_off_doc_formula={bad}')
PY
