"""D6-s1 harness: docs/setup.md 'Reconfigure reopens only the first screen'
vs the screens HeatPumpOptimizerConfigFlow.async_step_reconfigure shows.
Run from a worktree root: PYTHONPATH=tests/hastub python3 <this>
Walks a reconfigure over an existing entry (price-entity source, so no
network), submitting each form it is shown unchanged, and counts the distinct
form steps shown before reconfigure_successful. Key: the step_id of each
form result the production flow returns.
"""
import asyncio, os, re, sys
root = os.getcwd()
sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, os.path.join(root, "custom_components"))
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow, const
from homeassistant.data_entry_flow import AbortFlow
doc = " ".join(open(os.path.join(root, "docs/setup.md")).read().split())
data = {config_flow.CONF_NAME: "Pump", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.nordpool", const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}
hass = FakeHass()
entry = FakeEntry(data=dict(data), entry_id="e1", unique_id=config_flow.entry_identity(data))
hass.config_entries.entries.append(entry)
flow = config_flow.HeatPumpOptimizerConfigFlow(); flow.hass = hass
flow.context = {"source": "reconfigure", "entry_id": "e1"}
async def walk():
    shown = []
    res = await flow.async_step_reconfigure(None)
    answers = {"user": {k: data[k] for k in (config_flow.CONF_NAME, const.CONF_PRICE_SOURCE, const.CONF_PRICE_ENTITY, const.CONF_WEATHER_ENTITY)},
               "user_sensors": {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}}
    for _ in range(6):
        if res.get("type") != "form":
            break
        step = res["step_id"]; shown.append(step)
        try:
            res = await getattr(flow, f"async_step_{step}")(dict(answers.get(step, {})))
        except AbortFlow as err:
            res = {"type": "abort", "reason": err.reason}
    return shown, res
shown, last = asyncio.run(walk())
claims = re.findall(r"\*\*Reconfigure\*\* (?:reopens only the first screen|re-opens just the first screen)", doc)
print(f"reconfigure_forms={shown} end={last.get('type')}/{last.get('reason')}")
print(f"doc_claims_one_screen={len(claims)}")
print(f"NULL reconfigure_ends_on_same_entry={last.get('reason') == 'reconfigure_successful'}")
print(f"RESULT false_reconfigure_claims={len(claims) if len(shown) != 1 else 0} screens_shown={len(shown)}")
