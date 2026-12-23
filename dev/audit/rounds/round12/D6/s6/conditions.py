"""Metric: steps a German text gives as enough to turn a feature on (or a rule syntax it shows) that the production code does not accept.
Cases: two-tank model from "probe + throttling valve" in a one-zone house; hot-water planning from "saving a window"; two zones from
"any zone value stored" (7 zone keys); fee rules "one per line".
Hooks thermal_model:ThermalParameters.from_config, dhw_enabled_from_config, two_zone_from_config, grid_fee:spec_problem.
Expected refused: 1, 1, 3 of 7, 1 -> refused_total=6, exact. Null control: the same step with the unstated condition met -> null_refused=0.
Perturbation: --edit makes grid_fee.parse_rules turn a newline into " , " instead of "," (in memory), so no digit-comma-digit forms:
fee_rules 1 -> 0, refused_total 6 -> 5.
Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/conditions.py [--edit]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
K, TM, GF = E.K, E.M("thermal_model"), E.M("grid_fee")
thr = sorted(E.M("mixing_valve").THROTTLING_MODES)[0]
two = {K.CONF_WOOD_FURNACE_ENABLED: True, K.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a", K.CONF_MIXING_VALVE_MODE: thr}
tank = lambda z: bool(TM.ThermalParameters.from_config({**two, K.CONF_TWO_ZONE_MODE: z}).two_tank_modelled)
win = {K.CONF_DHW_WINDOWS: "06:00-08:00"}
ZONE = {K.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, K.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0, K.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1, K.CONF_LOWER_FLOOR_HEAT_LOSS: 0.1,
        K.CONF_INTER_ZONE_TRANSFER: 0.2, K.CONF_RADIATOR_POWER_FRACTION: 0.4, K.CONF_UPPER_FLOOR_AREA_RATIO: 0.5}
zone_bad = [k for k, v in ZONE.items() if not TM.two_zone_from_config({k: v})]
rules = "Nov-Mar Mon-Fri = 0.1\n06:00-22:00 = 0.25"
if "--edit" in sys.argv:
    old = '.replace("\\n", ",")'; code = E.code(GF.parse_rules); assert old in code
    exec(code.replace(old, '.replace("\\n", " , ")'), vars(GF))
r = {"two_tank_one_zone": int(not tank("off")), "dhw_windows_with_dhw_off": int(not TM.dhw_enabled_from_config({**win, K.CONF_DHW_ENABLED: False})),
     "zone_values": len(zone_bad), "fee_rules": int(GF.spec_problem(rules) is not None)}
null = int(not tank("on")) + int(not TM.dhw_enabled_from_config(win)) + int(GF.spec_problem("06:00-22:00 = 0.25\nMon-Fri = 0.1") is not None)
print("zone keys that do not turn two zones on:", zone_bad, "| fee error:", GF.spec_problem(rules))
for k, v in r.items(): print(f"RESULT {k}={v} refused")
print(f"RESULT refused_total={sum(r.values())} refused"); print(f"RESULT null_refused={null} refused")
