"""The hot water sensor goes unavailable. Metric: the published hot water temperature and whether its reading is marked."""
from common import *
async def main():
    cfg = base_cfg()
    ent = cfg.get(C.CONF_DHW_TEMP_ENTITY) or "sensor.dhw"; cfg[C.CONF_DHW_TEMP_ENTITY] = ent
    hass, coord, _ = so.make_hass_and_coord(cfg)
    put(hass, ent, "54.0", {"unit_of_measurement": "°C"}); await coord._update_current_state()
    live = coord._dhw_view()["dhw_temperature"]
    if "--null" not in sys.argv: put(hass, ent, "unavailable", {})
    dt_util.freeze(so.NOW + timedelta(hours=30)) 
    if "--null" in sys.argv: put(hass, ent, "41.0", {"unit_of_measurement": "°C"})
    await coord._update_current_state()
    d = coord._build_data_dict()
    print(f"RESULT live={live} after30h={d['dhw_temperature'] if 'dhw_temperature' in d else coord._dhw_view()['dhw_temperature']} planner_state={coord._ctx._current_state.dhw_temperature:.1f} reading_ok={d.get('state', d).get('reading_ok') if isinstance(d.get('state', d), dict) else None}")
asyncio.run(main())
