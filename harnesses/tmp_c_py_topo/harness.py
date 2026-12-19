"""c_py_topo candidate harnesses. Run from a tree root: PYTHONPATH=tests/hastub python3 <this> fold|req_two|novalve_loss
Count key: installs (config arms) on which the text the production code publishes states a fact the production
model/predicate contradicts. Drives topology.describe_setup / render_text_summary and ThermalModel.simulate_step."""
import sys, os
sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import topology as T, const as C, mixing_valve as MV
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState
BASE = {C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out", C.CONF_INDOOR_TEMP_ENTITY: "sensor.in"}
VALVE = {C.CONF_MIXING_VALVE_MODE: MV.MODE_SMART_READ, C.CONF_BUFFER_TANK_VOLUME: 300}
TWO = {C.CONF_TWO_ZONE_MODE: C.TWO_ZONE_MODE_ON}
WOOD = {C.CONF_WOOD_FURNACE_ENABLED: True}
def cfg(*parts):
    d = dict(BASE)
    for p in parts: d.update(p)
    return d
mode = sys.argv[1]
if mode == "fold":
    CAP = "(modelled as heat into the heat-pump tank)"
    arms = {"no_valve_1zone": cfg(WOOD), "no_valve_2zone": cfg(WOOD, TWO),
            "valve_1zone(null)": cfg(WOOD, VALVE), "valve_2zone(null)": cfg(WOOD, VALVE, TWO)}
    bad = null_bad = 0
    for name, c in arms.items():
        shown = CAP in T.render_text_summary(T.describe_setup(c))
        p = ThermalParameters.from_config(c); m = ThermalModel(p)
        def tank(ext):
            st = ThermalState(); st.buffer_tank_temperature = 40.0
            return m.simulate_step(st, 0.0, 5.0, external_heat_kw=ext, valve_target=20.0).buffer_tank_temperature
        d = tank(5.0) - tank(0.0)
        wrong = shown and d <= 1e-9
        print(f"ARM {name} caption_shown={shown} tank_dT_from_5kW_external={d:.3f} wrong={wrong}")
        if "null" in name: null_bad += wrong
        else: bad += wrong
    print(f"RESULT false_arms={bad} null_false_arms={null_bad}")
elif mode == "req_two":
    bad = 0
    for name, probes in {"top": {C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.t"}, "bottom": {C.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.b"},
                         "both": {C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.t", C.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.b"}, "none(null)": {}}.items():
        c = cfg(WOOD, VALVE, TWO, probes)
        e = next(x for x in T.describe_setup(c)["catalog"] if x["key"] == C.TOPOLOGY_TWO_TANK_4WAY)
        says_top = "top probe" in e["requirement"]
        predicted = (C.CONF_WOOD_TANK_TOP_ENTITY in probes) if says_top else bool(probes)
        wrong = predicted != e["valid"]
        print(f"ARM {name} requirement={e['requirement']!r} valid={e['valid']} text_predicts={predicted} wrong={wrong}")
        bad += wrong
    print(f"RESULT false_arms={bad}")
elif mode == "novalve_loss":
    bad = 0
    desc = T.LAYOUTS[C.TOPOLOGY_NO_VALVE].description
    for name, c in {"1zone": cfg(), "2zone(null)": cfg(TWO)}.items():
        m = ThermalModel(ThermalParameters.from_config(c)); st = ThermalState(); st.buffer_tank_temperature = 45.0
        d = m.simulate_step(st, 0.0, 5.0).buffer_tank_temperature - 45.0
        wrong = ("standing loss" in desc) and d >= 0.0
        print(f"ARM {name} tank_dT_no_input={d:.4f} text_claims_loss={'standing loss' in desc} wrong={wrong}")
        bad += wrong
    print(f"RESULT false_arms={bad}")
