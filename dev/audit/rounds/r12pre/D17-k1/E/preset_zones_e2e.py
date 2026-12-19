"""D17-k1 E: Building type and emitters (building_preset) and Two-zone model (thermal_model_zones).

Oracles:
 building_preset description: "Describe the building ... and the thermal model's numbers are worked
   out for you"; derivation switch: "overwrites the thermal mass, heat loss and emitter values on
   the Thermal model (expert) page every time this page is saved"; thermal-model warning
   (config_flow PRESET_WARNING en): "Changing any of those fields to a different value switches
   the derivation off, so your value stays".
 thermal_model_zones two_zone_mode: "Automatic uses two-zone as soon as any zone value has ever
   been saved"; "Off forces the single-zone model even though zone values are stored; On forces
   two-zone".
RESULT violations=<cases whose rebuilt coordinator disagrees with the oracle>.
Key: ThermalParameters (heat_loss_coefficient, two_zone_enabled) on a coordinator rebuilt from
the saved entry.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/preset_zones_e2e.py [--perturb]
Expected at 20d2f3a9: violations=1 (auto + a saved upper_floor_heat_loss stays single-zone: the
seam zone_auto.py measures). --perturb no-ops config_flow._disarm_preset_on_derived_edit:
violations=2 (the hand-edited value is overwritten as well).
Machine: shared sandbox, linux.
"""
import sys, asyncio
sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/E")
from common import *  # noqa
from common import untouched_post, options_flow, hass_with_states, tail, BASE
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

if "--perturb" in sys.argv:
    config_flow._disarm_preset_on_derived_edit = lambda saved, stored: None


def params(entry):
    c = HeatPumpOptimizerCoordinator(hass_with_states(), FakeEntry(data=dict(entry.data), options=dict(entry.options)))
    return c._ctx._thermal_params


async def save(entry_opts, step, edit):
    flow, entry, _ = options_flow(options=entry_opts)
    shown = await getattr(flow, f"async_step_{step}")(None)
    body = untouched_post(shown["data_schema"])
    edit(body)
    body["after_save"] = "menu"
    res = await getattr(flow, f"async_step_{step}")(body)
    assert res.get("type") == "menu", (step, res.get("errors"))
    return entry


async def main():
    viol = []
    def chk(name, ok, detail):
        print(("OK   " if ok else "FAIL ") + name + ": " + detail)
        if not ok:
            viol.append(name)

    e0 = await save({}, "building_preset", lambda b: None)
    h0 = params(e0).heat_loss_coefficient
    e1 = await save(dict(e0.options), "building_preset",
                    lambda b: (b["derivation"].update(building_preset_enabled=True), b["questionnaire"].update(heated_area_m2=220.0)))
    h1 = params(e1).heat_loss_coefficient
    chk("preset on + area 220 derives the heat loss", abs(h1 - h0) > 1e-6, f"{h0} -> {h1}")
    e2 = await save(dict(e1.options), "thermal_model", lambda b: b.update(house_heat_loss_coefficient=0.333))
    h2 = params(e2).heat_loss_coefficient
    chk("hand-edited heat loss takes effect", abs(h2 - 0.333) < 1e-9, f"{h2}")
    e3 = await save(dict(e2.options), "building_preset", lambda b: b["questionnaire"].update(heated_area_m2=150.0))
    h3 = params(e3).heat_loss_coefficient
    chk("hand-edited heat loss survives the next preset-page save", abs(h3 - 0.333) < 1e-9, f"{h3}")

    z0 = params(options_flow()[1]).two_zone_enabled
    ez = await save({}, "thermal_model_zones", lambda b: b["zones"].update(upper_floor_heat_loss=0.12))
    chk("auto + a saved zone value turns two-zone on", (not z0) and params(ez).two_zone_enabled, f"{z0} -> {params(ez).two_zone_enabled}")
    eo = await save(dict(ez.options), "thermal_model_zones", lambda b: b["mode"].update(two_zone_mode="off"))
    chk("off forces single-zone over stored zone values", not params(eo).two_zone_enabled, f"{params(eo).two_zone_enabled}")
    en = await save({}, "thermal_model_zones", lambda b: b["mode"].update(two_zone_mode="on"))
    chk("on forces two-zone with no zone values", params(en).two_zone_enabled, f"{params(en).two_zone_enabled}")
    print(f"RESULT cases=7")
    print(f"RESULT violations={len(viol)}")
    tail()

asyncio.run(main())
