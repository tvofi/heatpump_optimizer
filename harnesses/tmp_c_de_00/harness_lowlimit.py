#!/usr/bin/env python3
"""D6 c_de_00 harness: de.json says the set-point low-limit sensor is used by the power-feedback option alone
("Nur von dieser Option verwendet; leer ändert sich nichts.", options entities indoor space_setpoint_low_limit_entity).
Drives pump_arbiter:_hold_floor_c (the frost hold's space set-point) with the low-limit reading
(_setpoint_limits_c) set to 40 °C and unset; the hass-facing helpers are stubbed, the decision is production.
Run from a tree root: PYTHONPATH=.:tests/hastub python3 <this>
Key: the frost-hold set-point _hold_floor_c returns. RESULT false_rows=1 when the reading moves it."""
import types
from custom_components.heatpump_optimizer import pump_arbiter as pa
pa.setpoint_range_c = lambda hass, ent: (20.0, 60.0)
pa._entities = lambda cfg: {"space_setpoint": "number.sp"}
pa._flow_unit = lambda cfg: True
pa._bounded = lambda inp, slot, v, **kw: v
inp = types.SimpleNamespace(hass=None, config={})
out = {}
for lim in (40.0, None):
    pa._setpoint_limits_c = lambda i, lim=lim: (lim, None)
    out[lim] = pa._hold_floor_c(inp)
    print(f'low-limit reading={lim}  frost-hold set-point={out[lim]}')
moved = out[40.0] != out[None]
print(f'RESULT false_rows={1 if moved else 0} with_limit={out[40.0]} without={out[None]}')
