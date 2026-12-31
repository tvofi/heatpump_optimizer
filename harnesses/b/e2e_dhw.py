"""Drive the real setup wizard to the Hot water step and submit every page as shown.

Run from the repository root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 e2e_dhw.py [--control] [--dump]
Exit 1 where a chosen tank sensor has the model planning hot water before the step
and an untouched submit turns it off; 0 otherwise. --control chooses no sensor.
The price-token check is stubbed; a suggested value is posted as a browser posts it.
"""
import asyncio
import json
import logging
import sys

from harness import FakeHass, FakeState
from heatpump_optimizer import config_flow as cf, const
from heatpump_optimizer.thermal_model import ThermalParameters, dhw_enabled_from_config
from homeassistant.data_entry_flow import section

logging.disable(logging.CRITICAL)


async def _token_ok(*_args, **_kwargs):
    return None


cf.tibber_token_error = _token_ok


def shown(schema):
    """What an untouched form posts: the suggested value, else the default."""
    out = {}
    for key, widget in (schema.schema.items() if schema else ()):
        if isinstance(widget, section):
            out.update(shown(widget.schema))
            continue
        description = getattr(key, "description", None) or {}
        if "suggested_value" in description:
            out[str(key)] = description["suggested_value"]
            continue
        try:
            value = key.default()
        except Exception:  # noqa: BLE001 - no default
            value = None
        if value is not None and type(value).__name__ != "Undefined":
            out[str(key)] = value
    return out


async def walk(sensor):
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow.hass.states.set("sensor.tank", FakeState("48", unit="°C"))
    result = await flow.async_step_user(None)
    menus = ["temperature", "thermal"]
    before = None
    for _ in range(30):
        if result["type"] == "create_entry":
            return before, {"data": result["data"], "options": result.get("options", {})}
        if result["type"] == "menu":
            pick = menus.pop(0) if menus else list(result["menu_options"])[0]
            result = await getattr(flow, f"async_step_{pick}")(None)
            continue
        step = result["step_id"]
        answers = shown(result.get("data_schema"))
        if step == "user":
            answers.update({"name": "x", const.CONF_WEATHER_ENTITY: "weather.home"})
        if step == "price_tibber":
            answers[const.CONF_TIBBER_TOKEN] = "token"
        if step == "user_sensors" and sensor:
            answers[const.CONF_DHW_TEMP_ENTITY] = "sensor.tank"
        if step == "dhw":
            before = (dhw_enabled_from_config(flow._data), answers.get(const.CONF_DHW_ENABLED))
        result = await getattr(flow, f"async_step_{step}")(answers)
    raise RuntimeError("the flow did not finish")


def main():
    sensor = "--control" not in sys.argv
    (planned_before, suggested), entry = asyncio.run(walk(sensor))
    stored = {**entry["data"], **entry["options"]}
    planned = ThermalParameters.from_config(stored).dhw_enabled
    print(f"tank sensor={sensor} planned before step={planned_before} suggested={suggested} "
          f"stored dhw_enabled={stored.get(const.CONF_DHW_ENABLED)} planned after={planned}")
    if "--dump" in sys.argv:
        print("ENTRY " + json.dumps(stored, sort_keys=True, default=str))
    return 1 if planned_before and not planned else 0


if __name__ == "__main__":
    sys.exit(main())
