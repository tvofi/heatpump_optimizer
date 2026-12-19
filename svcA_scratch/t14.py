import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def main(scope):
    _reset_store_disk()
    hass, entry = make({"dhw_tank_volume":180.0,"main_fuse_amperes":20})
    entry.options.update({"target_temperature":22.5,"comfort_temp_day":22.5,"dhw_setpoint":60.0,"day_start_hour":6,"house_heat_loss_coefficient":0.25})
    async def _unl(eid): return await ha_unload_entry(integ, hass, entry)
    async def _set(eid): r = await setup(hass, entry); return r
    hass.config_entries.async_unload=_unl; hass.config_entries.async_setup=_set
    await setup(hass, entry); await cycle(entry)
    c=entry.runtime_data
    c._apply_house_heat_loss_scale(1.3); c._house_heat_loss_samples=50; await c._async_save_thermal_learning()
    view=lambda: ({k:entry.runtime_data.effective_config.get(k) if hasattr(entry.runtime_data.effective_config,'get') else None for k in ("target_temperature","comfort_temp_day","dhw_setpoint","day_start_hour","house_heat_loss_coefficient","indoor_temp_entity","price_source","price_entity","main_fuse_amperes","dhw_tank_volume","dhw_enabled")}, entry.runtime_data._house_heat_loss_scale, entry.runtime_data._house_heat_loss_samples)
    print(scope,"before", view())
    r = await hass.services.async_call("heatpump_optimizer","factory_reset",{"entry_id":"e1","scope":scope})
    print(" resp", r, "runtime is new coord", entry.runtime_data is not c)
    d = await cycle(entry)
    print(" after", view(), "last_opt", d.get("last_optimization") is not None, "opt status", d.get("optimization_status"))
    for _ in range(2): await cycle(entry)
    r2 = await hass.services.async_call("heatpump_optimizer","restore_learned_snapshot",{})
    await cycle(entry)
    print(" undo", r2, view())
for s in ("both",): asyncio.run(main(s))
