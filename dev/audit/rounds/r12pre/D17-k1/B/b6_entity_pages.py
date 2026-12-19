"""D17-k1 B6: the three entity pages save what the user picks or clears, and the
coordinator built from the saved entry (a reload) reads exactly that.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b6_entity_pages.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracle: strings.json options.step.entities.description ("Choose which Home
Assistant entities the optimizer uses ... Clear a field to stop using that
entity"); entities_metering ("Electrical meters, solar irradiance and compressor
frequency"); entities_pump ("What the heat pump reports about itself").
Metric: page_mismatch_<step> = keys whose value on the rebuilt coordinator's
EntryConfig differs from what the page was given (a picked entity, or None for
a cleared one); cleared_still_read = 1 when a cleared hot water sensor still
reads on the rebuilt coordinator. The post is what the frontend sends: the
rendered form's defaults and suggestions, then the user's edits, a cleared
field left out.
--perturb: the clearing step (config_flow._clear_absent) is replaced by the
identity in memory: the cleared slot keeps its old entity, cleared_still_read -> 1.
"""
import asyncio
import sys

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import FakeEntry, FakeHass, FakeState, config_flow, const, options_flow, submit, tail  # noqa: E402

import voluptuous as vol  # noqa: E402
from golden import _nested_schema  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

if "--perturb" in sys.argv:
    config_flow._clear_absent = lambda user_input, step, current: config_flow._flatten_section_input(dict(user_input))

C = const
DATA = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        C.CONF_TIBBER_TOKEN: "tok", C.CONF_WEATHER_ENTITY: "weather.home",
        C.CONF_DHW_TEMP_ENTITY: "sensor.tank", C.CONF_DHW_TANK_VOLUME: 200.0}
STATES = {e: FakeState("20.0") for e in ("sensor.indoor", "sensor.indoor2", "sensor.outdoor", "sensor.tank", "sensor.p",
                                         "sensor.hz")}
STATES["binary_sensor.def"] = FakeState("off")
STATES["select.m"] = FakeState("Heating", attributes={"options": ["Heating", "Cooling"]})


def post_of(schema):
    out = {}
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested_schema(value)
        if inner is not None:
            out.update(post_of(inner))
            continue
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        sug = (getattr(marker, "description", None) or {}).get("suggested_value")
        if sug is not None:
            out[key] = sug
    return out


EDITS = {
    "entities": ({C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor2"}, [C.CONF_DHW_TEMP_ENTITY]),
    "entities_metering": ({C.CONF_POWER_ENTITY: "sensor.p", C.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}, []),
    "entities_pump": ({C.CONF_HEAT_PUMP_DEFROST_ENTITY: "binary_sensor.def", C.CONF_HEAT_PUMP_MODE_ENTITY: "select.m",
                       C.CONF_FAULT_HOLD: False, C.CONF_PUMP_DUTY_MODE: "observe"}, []),
}


async def main():
    entry = FakeEntry(data=dict(DATA), entry_id="d17b6")
    hass = FakeHass(states=dict(STATES))
    hass.config_entries.entries.append(entry)
    for step, (edits, cleared) in EDITS.items():
        flow = options_flow(entry, hass)
        shown = await getattr(flow, f"async_step_{step}")(None)
        post = {k: v for k, v in post_of(shown["data_schema"]).items() if k not in cleared}
        post.update(edits)
        post[C.CONF_AFTER_SAVE] = C.AFTER_SAVE_MENU
        res = await submit(flow, step, post)
        coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=entry.data, options=entry.options, entry_id="d17b6"))
        cfg = coord.effective_config
        want = {**edits, **{k: None for k in cleared}}
        mism = {k: (v, getattr(cfg, k, "<no attr>")) for k, v in want.items() if getattr(cfg, k, "<no attr>") != v}
        print(f"# {step}: save -> {res.get('type')}/{res.get('step_id')} errors={res.get('errors')} mismatched={mism}")
        print(f"RESULT page_mismatch_{step}={len(mism)}")
        if step == "entities":
            await coord._update_current_state()
            print(f"RESULT cleared_still_read={int(bool(coord._reading_ok(C.CONF_DHW_TEMP_ENTITY)))}")


asyncio.run(main())
tail()
