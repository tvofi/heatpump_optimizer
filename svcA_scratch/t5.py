import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
async def main(dhw):
    _reset_store_disk()
    data = {"dhw_tank_volume":180.0} if dhw else {}
    hass, entry = make(data)
    await setup(hass, entry); d0=await cycle(entry)
    c=entry.runtime_data
    keys=["day_start_hour","day_end_hour","comfort_temp_day","target_temperature","dhw_setpoint","dhw_min_temperature","dhw_windows","quiet_silent_windows","quiet_off_windows","silent_mode_power_fraction"]
    print("before", {k: getattr(c.effective_config,k,None) for k in keys})
    r = await hass.services.async_call("heatpump_optimizer","apply_schedule",{"day_start_hour":8,"day_end_hour":20,"comfort_temp_day":22.5,"target_temperature":21.5,"dhw_setpoint":55,"dhw_min_temperature":45,"dhw_windows":"06:00-08:00","quiet_silent_windows":"22:00-06:00","quiet_off_windows":"","silent_mode_power_fraction":0.4})
    print("resp", r)
    print("options", {k:entry.options.get(k) for k in keys})
    await integ.async_update_options(hass, entry)
    print("reload requested", hass.config_entries.reloaded)
    await reload(hass, entry); d1=await cycle(entry); c=entry.runtime_data
    print("after", {k: getattr(c.effective_config,k,None) for k in keys})
    print("payload", {k:d1.get(k) for k in ["day_start_hour","day_end_hour","comfort_temp_day","dhw_setpoint","dhw_min_temperature","dhw_windows","dhw_enabled"]})
    print("opt target", c._ctx._opt_config.target_temp, "silent frac params", getattr(c._ctx._thermal_params,"silent_mode_fraction",None))
asyncio.run(main(True)); asyncio.run(main(False))
