"""D17-k1 B1: a hot water time frame saved on the pre-fill page does not turn
hot water planning on for an entry set up without hot water.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/B/b1_prefill_dhw_windows.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox.

Oracle (strings.json options.step.modbus_prefill.data_description.dhw_windows;
docs/configuration.md "When you need hot water ... Saving it turns hot water
planning on"): after the options flow's Pre-fill page saves a pump-read
hot water window, the coordinator built from the entry plans hot water.

Metric: dhw_planned = HeatPumpOptimizerCoordinator(...)._thermal_params.dhw_enabled
(0/1) on a coordinator built from the entry AFTER the save (a restart), keyed
on the value the coordinator delivers, not on the stored keys.
Arm "wizard_no": the entry as the setup wizard's Hot water step stores an
untouched "no" (dhw_enabled: False, config_flow.async_step_dhw).
--perturb: the same entry with no dhw_enabled key (config change) -> 1.
Expected: dhw_planned=0 at baseline, 1 under --perturb; windows_saved=1 both.
Control arm: the same save through the options Hot water page (the page the
help text says behaves the same) is printed as hot_water_page_dhw_planned.
"""
import asyncio
import sys

sys.path.insert(0, "dev/audit/rounds/r12pre/D17-k1/B")
from _common import FakeEntry, FakeHass, FakeState, const, options_flow, submit, tail  # noqa: E402

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

PERTURB = "--perturb" in sys.argv


def g7_states(prefix="hp"):
    raw = {404: ("0194h", "520"), 406: ("0196h", "420"), 518: ("0206h", str(22 * 256)),
           519: ("0207h", str(6 * 256)), 711: ("02c7h", str(0b11111110)),
           712: ("02c8h", str(5 * 256 + 30)), 713: ("02c9h", str(7 * 256)),
           714: ("02cah", str((1 << 7) | (1 << 1)))}
    states = {f"sensor.{prefix}_gchv_r{a}_{h}": FakeState(v) for a, (h, v) in raw.items()}
    states["sensor.indoor"] = FakeState("21.0")
    states[f"sensor.{prefix}_outdoor_air_temperature"] = FakeState("-3.5")
    return states


def entry_data():
    data = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.hp_outdoor_air_temperature"}
    if not PERTURB:
        data[const.CONF_DHW_ENABLED] = False
    return data


async def prefill_arm():
    entry = FakeEntry(data=entry_data())
    hass = FakeHass(states=g7_states())
    hass.config_entries.entries.append(entry)
    flow = options_flow(entry, hass)
    await flow.async_step_modbus_prefill(None)
    preview = await submit(flow, "modbus_prefill", {const.CONF_MODBUS_PREFILL_PREFIX: "hp"})
    keys = [str(k) for k in preview["data_schema"].schema]
    assert const.CONF_DHW_WINDOWS in keys, keys
    res = await submit(flow, "modbus_prefill", {
        const.CONF_DHW_WINDOWS: "05:30-07:00",
        const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
    saved = entry.options.get(const.CONF_DHW_WINDOWS) == "05:30-07:00"
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=entry.data, options=entry.options))
    return res, saved, int(bool(coord._thermal_params.dhw_enabled))


async def hot_water_arm():
    entry = FakeEntry(data=entry_data())
    hass = FakeHass(states=g7_states())
    hass.config_entries.entries.append(entry)
    flow = options_flow(entry, hass)
    shown = await flow.async_step_hot_water(None)
    res = await submit(flow, "hot_water", {
        const.CONF_DHW_WINDOWS: "05:30-07:00", const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=entry.data, options=entry.options))
    return shown, res, int(bool(coord._thermal_params.dhw_enabled)), entry.options


res, saved, planned = asyncio.run(prefill_arm())
print(f"# arm={'no dhw_enabled key' if PERTURB else 'wizard_no (dhw_enabled False)'}; save -> {res.get('type')}/{res.get('step_id')}")
print(f"RESULT windows_saved={int(saved)}")
print(f"RESULT dhw_planned={planned}")
shown, res2, planned2, opts2 = asyncio.run(hot_water_arm())
print(f"# hot_water page fields include dhw_enabled: {const.CONF_DHW_ENABLED in [str(k) for k in shown['data_schema'].schema]}; save -> {res2.get('type')} options={opts2}")
print(f"RESULT hot_water_page_dhw_planned={planned2}")
tail()
