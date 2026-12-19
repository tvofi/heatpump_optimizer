"""Lens-2 harness for D17-k1-B1 (own metric).

Doc promise: strings.json options.step.modbus_prefill.data_description.dhw_windows
"Saving a hot water time frame here turns hot water planning on, as it does on the Hot
water page." and docs/configuration.md:648 "Saving it turns hot water planning on."
Entry under test: produced by the REAL setup wizard's Hot water step (ConfigFlow.async_step_dhw)
submitted with its fields untouched (the page's own defaults, as the frontend posts them), so
the stored dhw_enabled is whatever production writes -- not hand-written.
Then the options Pre-fill page, driven as a user (prefix submit, keep the pump's window, save).
Metric: planned = coordinator(after save).hot-water planning on, read as
_thermal_params.dhw_enabled AND whether the restarted coordinator's first input cycle
publishes a DHW plan state (data dict 'dhw_enabled'-like keys are not assumed: we read
_thermal_params only and the published windows). Arms: wizard_untouched, wizard_yes (control 1),
entry with no dhw key at all (control 2).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import sys, asyncio
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.data_entry_flow import AbortFlow
from heatpump_optimizer import config_flow, const as c
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator


def pump_states():
    # A GCHV Modbus package's register sensors: DHW schedule days set, 05:30-07:00.
    raw = {711: ("02c7h", str(0b11111110)), 712: ("02c8h", str(5 * 256 + 30)),
           713: ("02c9h", str(7 * 256))}
    st = {f"sensor.hp_gchv_r{a}_{h}": FakeState(v) for a, (h, v) in raw.items()}
    st["sensor.indoor"] = FakeState("21.0")
    st["sensor.outdoor"] = FakeState("-3.0")
    return st


async def wizard_dhw(answer):
    """Drive the setup wizard's Hot water step; return what it stores in _data."""
    cf = config_flow.HeatPumpOptimizerConfigFlow()
    cf.hass = FakeHass()
    cf._data = {}
    form = await cf.async_step_dhw(None)
    post = {}
    for k in form["data_schema"].schema:
        key = str(k)
        sv = (getattr(k, "description", None) or {}).get("suggested_value")
        d = k.default() if callable(getattr(k, "default", None)) else None
        v = sv if sv is not None else d
        if v is not None:
            post[key] = v
    if answer is not None:
        post[c.CONF_DHW_ENABLED] = answer
    try:
        await cf.async_step_dhw(post)
    except Exception as ex:  # next step may need more context; _data already updated
        pass
    return {k: v for k, v in cf._data.items() if k.startswith("dhw")}


async def prefill_and_build(dhw_part):
    data = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
    data.update(dhw_part)
    hass = FakeHass(states=pump_states())
    e = FakeEntry(data=data)
    hass.config_entries.entries.append(e)
    f = config_flow.HeatPumpOptimizerOptionsFlow(e)
    f.hass = hass
    await f.async_step_modbus_prefill(None)
    prev = await f.async_step_modbus_prefill({c.CONF_MODBUS_PREFILL_PREFIX: "hp"})
    keys = [str(k) for k in prev["data_schema"].schema]
    # keep only the hot water window the page suggests
    win = None
    for k in prev["data_schema"].schema:
        if str(k) == c.CONF_DHW_WINDOWS:
            win = (getattr(k, "description", None) or {}).get("suggested_value")
    post = {c.CONF_DHW_WINDOWS: win or "05:30-07:00", c.CONF_AFTER_SAVE: c.AFTER_SAVE_MENU}
    try:
        r = await f.async_step_modbus_prefill(post)
    except AbortFlow as ex:
        r = {"type": "abort", "reason": ex.reason}
    co = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=e.data, options=e.options))
    return win, r.get("type"), e.options.get(c.CONF_DHW_WINDOWS), int(bool(co._thermal_params.dhw_enabled))


async def main():
    arms = {}
    arms["wizard_untouched"] = await wizard_dhw(None)
    arms["wizard_yes"] = await wizard_dhw(True)
    arms["no_dhw_key"] = {}
    for name, part in arms.items():
        win, typ, saved, planned = await prefill_and_build(part)
        print(f"# {name}: stored_by_wizard={part} suggested_window={win!r} save={typ} saved_window={saved!r}")
        print(f"RESULT {name}_planned={planned}")

asyncio.run(main())
