import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
import numpy as np

EXTRA = {"capacity_curve_enabled": True, "heat_pump_power_entity": "sensor.p",
         "heat_pump_thermal_power_entity": "sensor.heat",
         "heat_meter_sees_dhw": True, "heat_pump_power_source": "measured", "heat_pump_thermal_power_source": "measured"}
OUT = np.array([-1.0])

def interval(c, dhw):
    p = c._ctx._thermal_params.max_electrical_power
    c._current_action = {"power": 0.0 if dhw else p, "dhw_power": p if dhw else 0.0}
    c._measured_power = p
    c._ctx._current_state.outdoor_temperature = -1.0
    c._ctx._current_state.dhw_temperature = 50.0
    ref = c._cop_reference_curve()
    heat_kw = ref[0] * p  # the pump delivers exactly the modelled COP, so the COP scale stays put
    refusal = c._fold_cop_evidence(p, p, heat_kw, ref)
    return ref, refusal

def cap(c):
    v = c._capacity_caps(OUT)
    return None if v is None else round(float(v[0]), 3)

def scenario(label, dhw, observed=True):
    c = coordinator(EXTRA)
    c._pump_signals = co.replace(c._pump_signals, mode_observed=observed)
    show(f"{label} install cop_measured(space, dhw)", (co.probe_install(c._ctx._config).cop_measured(False), co.probe_install(c._ctx._config).cop_measured(True)))
    for _ in range(40):
        interval(c, False)
    show(f"{label} cap after 40 space intervals (kW el)", cap(c))
    show(f"{label} envelope after space", {k: [round(v[0], 3), v[1]] for k, v in c._capacity_envelope.items()})
    for _ in range(100):
        ref, refusal = interval(c, dhw)
    show(f"{label} reference (cop, dhw_curve, tank), refusal", (tuple(round(x, 2) if isinstance(x, float) else x for x in ref), refusal))
    show(f"{label} envelope after 100 more", {k: [round(v[0], 3), v[1]] for k, v in c._capacity_envelope.items()})
    show(f"{label} COP scale after", round(c._cop_scale, 3))
    show(f"{label} space power cap after (kW el)", cap(c))
    show(f"{label} nameplate max_electrical_power", c._ctx._thermal_params.max_electrical_power)

scenario("HOT WATER", True)
scenario("ORDINARY space", False)
scenario("HOT WATER, no mode entity", True, observed=False)
