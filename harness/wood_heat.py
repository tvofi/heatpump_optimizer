"""Reviewer's own: one 15-minute model step with and without 6 kW of wood heat, no wood tank probe. Which node gains?
usage: PYTHONPATH=tests:tests/hastub python3 wood_heat.py <checkout>"""
import sys, inspect, dataclasses
sys.path.insert(0, sys.argv[1] + "/custom_components")
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
names = [n for n in dir(ThermalModel) if "step" in n or "simulate" in n]
f = getattr(ThermalModel, "step", None) or getattr(ThermalModel, "simulate_step"); sig = inspect.signature(f); print("step", sig, names)
wood = next(p for p in sig.parameters if "wood" in p or "external" in p or "ext" in p)
for zones in (1, 2):
  for valve in ("none", "manual"):
    for em in ("floor", "radiators"):
        c = {"mixing_valve_mode": valve, "buffer_tank_volume": 500, "wood_furnace_enabled": True, "wood_tank_volume": 750, "dhw_enabled": False, "upper_floor_emitter": em, "lower_floor_emitter": em, "emitter_type": em, "heating_emitter": em}
        if zones == 2: c.update(two_zone_mode="on")
        p = ThermalParameters.from_config(c); m = ThermalModel(p)
        s = ThermalState(room_temperature=20.0, slab_temperature=24.0, buffer_tank_temperature=35.0, outdoor_temperature=0.0)
        kw = {}
        for n, q in sig.parameters.items():
            if n in ("self", "state", wood) or q.default is not inspect._empty: continue
            kw[n] = {"electrical_power": 1.5, "power": 1.5, "outdoor_temp": 0.0, "dt": 0.25, "dt_hours": 0.25, "solar": 0.0, "solar_irradiance": 0.0}.get(n, 0.0)
        a, b = f(m, s, **kw, **{wood: 0.0}), f(m, s, **kw, **{wood: 6.0})
        g = {k.name: round(getattr(b, k.name) - getattr(a, k.name), 3) for k in dataclasses.fields(a) if isinstance(getattr(a, k.name), float) and abs(getattr(b, k.name) - getattr(a, k.name)) > 1e-3}
        print(f"{zones} zone(s) valve={valve:6} {em:9} slab-emitters={[k for k in ('slab_present','has_slab') if getattr(p,k,None) is not None]} gains: {g}")
