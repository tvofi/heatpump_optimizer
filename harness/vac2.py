"""features.py's check 'a modelled wood tank is claimed as its own store', on the tree as it is and with the abstraction line printed beside a modelled tank too. Work tree root, PYTHONPATH=tests/hastub"""
import sys, re, pathlib; sys.path.insert(0, ".")
from custom_components.heatpump_optimizer import topology as t
cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 4.5, "dhw_tank_volume": 200.0, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "external_heat_detection_enabled": True, "wood_tank_top_entity": "sensor.wood_top"}  # features.py's _full_cfg
src = pathlib.Path(t.__file__).read_text(); bad = src.replace("        if not two_tank:\n            wood.append(", "        if True:\n            wood.append("); assert bad != src
def lines(ns): return ns["render_text_summary"](ns["describe_setup"](cfg))
for name, s in (("as it is", src), ("fault planted", bad)):
    ns = {"__name__": t.__name__, "__package__": t.__package__, "__file__": t.__file__}
    import types; m = types.ModuleType(t.__name__); m.__dict__.update(ns); sys.modules[t.__name__] = m; exec(compile(s, t.__file__, "exec"), m.__dict__)
    x = lines(m.__dict__); print(name, "| own store:", "modelled as its own store" in x, "| abstraction line printed:", "(modelled as " in x, "| the check's `not in` part passes:", "modelled as wood heat into the buffer (with a valve) or the heating circuits (without one)" not in x, "| WHOLE CHECK:", "ok" if "modelled as its own store" in x and "modelled as wood heat into the buffer (with a valve) or the heating circuits (without one)" not in x and "Heat pump tank: 750 L" in x else "FAIL")
