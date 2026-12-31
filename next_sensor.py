"""Ask the three next-sensor answers the same question of the same config. usage: PYTHONPATH=tests/hastub:. python3 next_sensor.py"""
from custom_components.heatpump_optimizer import topology as t, thermal_model as m
house = [3.0, 6.0, 9.0, 4.0] * 24; hp = [1.0, 2.0, 3.0, 1.0] * 24
for name, cfg in {"nothing": {}, "pump power meter only": {"heat_pump_power_entity": "sensor.p"}, "all three priced slots filled": {"house_power_entity": "sensor.h", "outdoor_temp_entity": "sensor.o", "dhw_temp_entity": "sensor.d"}}.items():
    print("==", name)
    g = t.rank_sensor_gaps(cfg, house_kw=house, hp_kw=hp, outdoor_load_kw=2, outdoor_hours=700, outdoor_price=1.5, dhw_extra_kwh=20, dhw_price=1.5)
    print(" gaps    ", [(r["key"], r["sek_per_month"]) for r in g if r["empty"]])
    a = t.rank_sensor_advisor(cfg, hp)
    print(" advisor ", a and [(r["key"], r.get("spread_c", "unpriced")) for r in a["candidates"]])
    print(" feedback", [r["key"] for r in m.feedback_gaps(cfg)])
