"""What a house meter that dies at 6.4 kW does to the plan's inputs a day later. --null: it repeated one value before it died."""
from common import *
async def main():
    cfg = base_cfg(**{C.CONF_HOUSE_POWER_ENTITY: "sensor.house", "pv_enabled": True, "pv_peak_kw": 6.0})
    hass, coord, _ = so.make_hass_and_coord(cfg)
    kw = {"unit_of_measurement": "kW"}
    for i in range(200):
        at = so.NOW + timedelta(minutes=i); dt_util.freeze(at); put(hass, "sensor.house", 6.2 + i / 1000, kw, at)
        cm._live_reader(coord).read_power_kw(C.CONF_HOUSE_POWER_ENTITY)
    if "--null" in sys.argv:
        s = hass.states.get("sensor.house"); s.last_reported = s.last_updated + timedelta(seconds=30)
        cm._live_reader(coord).read_power_kw(C.CONF_HOUSE_POWER_ENTITY)
    dt_util.freeze(so.NOW + timedelta(hours=27))
    await coord._update_current_state()
    import numpy as np
    surplus, _ = coord._pv_forecast(np.full(4, 700.0), 4)
    print(f"RESULT pv_surplus_kw_at_700W={float(surplus[0]):.2f} house_kw_24h_dead={coord._measured_house_power} planned_house_load_kw={float(coord._baseline_house_load(4)[0]):.2f} "
          f"problems={[p.get('input') for p in coord._input_health.details()]}")
asyncio.run(main())
