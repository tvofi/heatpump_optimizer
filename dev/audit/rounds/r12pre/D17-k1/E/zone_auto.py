"""D17-k1 E: Two-zone model page in Automatic: does saving a zone value turn two-zone on?

Oracle: strings.json options.step.thermal_model.description "with Two-zone model set to
Automatic, saving a zone value turns the two-zone model on", and thermal_model_zones
sections.mode two_zone_mode "Automatic uses two-zone as soon as any zone value has ever been
saved". The zone values are the page's fields whose own data_description begins "Two-zone
systems only" (read from strings.json, not from the code).
Metric: per such field, the field alone is changed on the page with the mode left Automatic and
saved; a coordinator is rebuilt from the entry. RESULT not_turned_on=<zone fields after whose
save ThermalParameters.two_zone_enabled is still False>.
Key: coord._ctx._thermal_params.two_zone_enabled on the rebuilt coordinator.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/zone_auto.py [--perturb]
Expected at 20d2f3a9: not_turned_on=2 of 5 (upper_floor_heat_loss, lower_floor_heat_loss).
--perturb extends thermal_model.TWO_ZONE_FIELDS with the heat-loss keys: not_turned_on=0.
Null control: the thermal-mass and radiator-fraction fields turn it on in both readings.
Machine: shared sandbox, linux.
"""
import sys, asyncio, json
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE
from heatpump_optimizer import thermal_model
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

if "--perturb" in sys.argv:
    thermal_model.TWO_ZONE_FIELDS = (*thermal_model.TWO_ZONE_FIELDS, "upper_floor_heat_loss",
                                     "lower_floor_heat_loss", "upper_floor_area_ratio")

S = json.load(open("custom_components/heatpump_optimizer/strings.json"))["options"]["step"]["thermal_model_zones"]
ZONE = {}
for sec, body in S["sections"].items():
    for k, txt in (body.get("data_description") or {}).items():
        if txt.startswith("Two-zone systems only"):
            ZONE[k] = sec
NUDGE = {"upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 9.0, "upper_floor_heat_loss": 0.12,
         "lower_floor_heat_loss": 0.11, "upper_floor_area_ratio": 0.6, "radiator_power_fraction": 0.5,
         "inter_zone_transfer": 0.3}


async def main():
    base = HeatPumpOptimizerCoordinator(hass_with_states(), FakeEntry(data=dict(BASE)))._ctx._thermal_params.two_zone_enabled
    print(f"zone fields by their own help text: {ZONE}; single-zone before any save: {not base}")
    miss = []
    for key, sec in ZONE.items():
        flow, entry, _ = options_flow()
        shown = await flow.async_step_thermal_model_zones(None)
        body = untouched_post(shown["data_schema"])
        body.setdefault(sec, {})[key] = NUDGE.get(key, 0.5)
        body["after_save"] = "menu"
        res = await flow.async_step_thermal_model_zones(body)
        c = HeatPumpOptimizerCoordinator(hass_with_states(), FakeEntry(data=dict(entry.data), options=dict(entry.options)))
        on = c._ctx._thermal_params.two_zone_enabled
        print(f"{key}: saved={res.get('type')} stored={entry.options.get(key)!r} mode={c.effective_config.get('two_zone_mode')!r} two_zone_enabled={on}")
        if not on:
            miss.append(key)
    print(f"RESULT zone_fields={len(ZONE)}")
    print(f"RESULT not_turned_on={len(miss)}")
    tail()

asyncio.run(main())
