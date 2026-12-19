"""D6 harness: the card's heat-pump-grade texts vs coordinator.machine_score.

Run from the worktree root: PYTHONPATH=tests/hastub python3 <this>
Instrumented symbols: coordinator.machine_score with measurable taken as
coordinator.py:10309 takes it, thermal_model.probe_install(config).cop_measured(False).
Count key: install configs with NO heat meter and NO thermal power entity
(the card says: "Without a metered heat reading there is no grade at all";
"it needs a heat energy meter or a thermal power meter ... and a power meter")
for which machine_score still returns a grade on a watched COP baseline.
Null control row: the same configs' counterpart with no COP sensor either.
"""
import os, re, sys
sys.path.insert(0, os.getcwd())
from custom_components.heatpump_optimizer import coordinator, const
from custom_components.heatpump_optimizer.thermal_model import probe_install

src = open("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js", encoding="utf8").read()
def en(key):
    m = re.search(r'"%s":\s*((?:"[^"]*"\s*\+?\s*)+)' % re.escape(key), src)
    return "".join(re.findall(r'"([^"]*)"', m.group(1)))
part = en("score.part_machine"); unm = en("score.reason_cop_unmeasurable")
claims = ("Without a metered heat reading there is no grade" in part) or ("needs a heat energy meter" in unm)
baseline = {(0, "space"): (3.0, 25.0)}  # one watched 3 degC band (>= COP_BASELINE_MIN_SAMPLES)
configs = {
    "cop_sensor_meter_source": {const.CONF_COP_ENTITY: "sensor.pump_cop", const.CONF_COP_SOURCE: const.METER_SOURCE_METER},
    "cop_sensor_auto_source": {const.CONF_COP_ENTITY: "sensor.pump_cop"},
    "cop_sensor_plus_power": {const.CONF_COP_ENTITY: "sensor.pump_cop", const.CONF_POWER_ENTITY: "sensor.pump_power"},
}
null = {"no_heat_no_cop": {const.CONF_POWER_ENTITY: "sensor.pump_power"}}
def grade(cfg):
    return coordinator.machine_score(baseline, 0.0, probe_install(cfg).cop_measured(False))
bad = 0
for name, cfg in configs.items():
    g = grade(cfg); print(name, g[:2])
    bad += int(claims and g[0] is not None)
nul = 0
for name, cfg in null.items():
    g = grade(cfg); print("null", name, g[:2])
    nul += int(claims and g[0] is not None)
print(f"RESULT graded_without_heat_meter={bad} null_graded={nul}")
