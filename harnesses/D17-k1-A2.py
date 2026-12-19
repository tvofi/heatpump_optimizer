"""Lens-2 harness for D17-k1-A2 (own metric).

Doc promise: docs/configuration.md:1666 (section '### AI setup assistant', line 1654), row
'Assistant JSON reply': "Leave empty to return to **System overview & setup**."
Driven as a user: options flow init -> 'System overview & setup' menu -> 'assistant' step,
then submit the form exactly as the frontend posts it with the reply left empty (the key
omitted, and the key present as ""), and again after a refused first submit (does a second
empty submit ever leave?).
Metric: returns_to_overview = number of the 3 empty submits whose result is the menu step
menu_overview_setup (doc says 3/3). Control: the setup-flow twin async_step_assistant_setup
with an empty reply, and the overview menu itself listing 'assistant'.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, asyncio
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from heatpump_optimizer import config_flow, const as c, assistant


def new_flow():
    hass = FakeHass()
    hass.states._states = {}
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState("0.0"))
    e = FakeEntry(data={c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"},
                  options={})
    hass.config_entries.entries.append(e)
    f = config_flow.HeatPumpOptimizerOptionsFlow(e)
    f.hass = hass
    return f


async def main():
    hits = 0
    f = new_flow()
    r = await f.async_step_init()
    print("RESULT init_type=%s step=%s" % (r.get("type"), r.get("step_id")))
    r = await f.async_step_menu_overview_setup()
    print("RESULT overview_lists_assistant=%d" % int("assistant" in (r.get("menu_options") or {})))
    r = await f.async_step_assistant()
    fields = [str(k) for k in r["data_schema"].schema]
    print("RESULT export_form_fields=%s" % ",".join(fields))
    r = await f.async_step_assistant({})
    print("RESULT empty_omitted type=%s step=%s errors=%s" % (r.get("type"), r.get("step_id"), r.get("errors")))
    hits += r.get("type") == "menu" and r.get("step_id") == "menu_overview_setup"
    r = await f.async_step_assistant({assistant.ANSWER_FIELD: ""})
    print("RESULT empty_again type=%s step=%s errors=%s" % (r.get("type"), r.get("step_id"), r.get("errors")))
    hits += r.get("type") == "menu" and r.get("step_id") == "menu_overview_setup"
    f = new_flow()
    await f.async_step_assistant()
    r = await f.async_step_assistant({assistant.ANSWER_FIELD: "   "})
    print("RESULT empty_whitespace type=%s step=%s errors=%s" % (r.get("type"), r.get("step_id"), r.get("errors")))
    hits += r.get("type") == "menu" and r.get("step_id") == "menu_overview_setup"
    print("RESULT returns_to_overview=%d of 3" % hits)
    # Control: setup-flow twin
    cf = config_flow.HeatPumpOptimizerConfigFlow()
    cf.hass = FakeHass()
    try:
        r = await cf.async_step_assistant_setup({assistant.ANSWER_FIELD: ""})
        print("RESULT setup_twin_empty type=%s step=%s errors=%s" % (r.get("type"), r.get("step_id"), r.get("errors")))
    except Exception as ex:
        print("RESULT setup_twin_empty error=%r" % ex)

asyncio.run(main())
