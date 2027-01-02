"""A settings reset and what the kept meters are, beside an entry that never declared it. Run in a tree: python small.py"""
from heatpump_optimizer import entry_config as E, thermal_model as TM

data = {"weather_entity": "weather.h", "indoor_temp_entity": "sensor.i", "heat_pump_power_entity": "sensor.p",
        "heat_pump_heat_energy_entity": "sensor.heat", "heat_pump_cop_entity": "sensor.cop", "heat_pump_mode_entity": "select.mode",
        "dhw_enabled": True, "dhw_temp_entity": "sensor.t"}
for name, more in (("declared", {"heat_meter_sees_dhw": True, "no_cooling_circuit": True}), ("control: never declared", {})):
    old = {**data, **more}
    d, o = E.factory_settings(old, {}, two_zone=False, dhw=True, wood=False)
    new = {**d, **o}
    a, b = TM.probe_install(old), TM.probe_install(new)
    print(f"reset, {name}: heat meter kept as {new.get('heat_pump_heat_energy_entity')}; the meter sees hot water {a.heat_sees_dhw} -> {b.heat_sees_dhw}; "
          f"efficiency of hot water measured {a.cop_sees_dhw} -> {b.cop_sees_dhw}; no cooling circuit {old.get('no_cooling_circuit')} -> {new.get('no_cooling_circuit')}")
