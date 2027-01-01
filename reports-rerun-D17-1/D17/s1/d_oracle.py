"""D17-s1 d_oracle: the documented direction of an option's effect, not only that something moved.

METRIC: per row, the documented quantity in the published plan or payload at two option values saved through the
options page; HOLDS when it moves the way strings.json says (or stays equal where it says no effect).
KEY: published horizon/payload and writes. RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/d_oracle.py [--only re] [--v]
PERTURBATION: --blind drops the saved option before the coordinator is built: directional rows fail.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, re
from datetime import datetime, timedelta, timezone
from concurrent.futures import ProcessPoolExecutor
from ctx import CTX, SAT, METER, METER_ST

def hrs(d): return [datetime.fromisoformat(t) for t in d["horizon"]["t"]]
def tot(d): return [a + b for a, b in zip(d["horizon"]["space_power"], d["horizon"]["dhw_power"])]
def sel(d, xs, f): return [x for t, x in zip(hrs(d), xs) if x is not None and f(t)]
H = lambda k: (lambda d: d["horizon"][k])
def in_h(a, b, day=None): return lambda t: (a <= t.hour < b if a < b else (t.hour >= a or t.hour < b)) and (day is None or t.day == day)
def mean(x): return sum(x) / len(x) if x else float("nan")
M = {
    "room_max": lambda d: max(d["horizon"]["room"]), "room_min": lambda d: min(d["horizon"]["room"]),
    "room_mean": lambda d: mean(d["horizon"]["room"]), "room_swing": lambda d: max(d["horizon"]["room"]) - min(d["horizon"]["room"]),
    "room_day": lambda d: mean(sel(d, d["horizon"]["room"], in_h(12, 21))),
    "room_night_min": lambda d: min(sel(d, d["horizon"]["room"], in_h(23, 6))),
    "room_night": lambda d: mean(sel(d, d["horizon"]["room"], in_h(0, 5))),
    "space_kwh": lambda d: sum(d["horizon"]["space_power"]) / 4, "dhw_kwh": lambda d: sum(d["horizon"]["dhw_power"]) / 4,
    "power_max": lambda d: max(tot(d)), "power_min_on": lambda d: min([x for x in tot(d) if x > 0.05] or [0]),
    "power_silent": lambda d: max(sel(d, tot(d), in_h(7, 12, 15)) or [0]),
    "tank_max": lambda d: max(x for x in d["horizon"]["dhw_temp"] if x), "tank_min": lambda d: min(x for x in d["horizon"]["dhw_temp"] if x),
    "tank_17": lambda d: mean(sel(d, d["horizon"]["dhw_temp"], in_h(17, 18, 15))),
    "tank_11": lambda d: mean(sel(d, d["horizon"]["dhw_temp"], in_h(10, 12))),
    "price_mean": lambda d: mean(d["horizon"]["price"]), "solar": lambda d: sum(d["horizon"]["solar_gain"]),
    "displace_max": lambda d: max(d["horizon"]["displace"]), "displace_min": lambda d: min(d["horizon"]["displace"]),
    "hour_max": lambda d: max(sum(tot(d)[i:i + 4]) / 4 for i in range(0, len(tot(d)) - 3, 4)), "starts": lambda d: sum(1 for a, b in zip(tot(d), tot(d)[1:]) if a <= 0.05 < b),
    "peak_7_19": lambda d: max(sel(d, tot(d), in_h(7, 19)) or [0]), "cost": lambda d: d["predicted_cost"], "peak_cost": lambda d: d["projected_peak_cost"],
}
SUN = {"now": datetime(2026, 3, 20, 7, 0, tzinfo=timezone.utc)}
AWAYHOL = {"options": {**CTX["away"]["options"], "holiday_calendar_entity": "calendar.hol"}, "states": {**CTX["away"]["states"], "calendar.hol": "on"}}
def sun(co):
    for w in co._weather_forecast:
        hr = datetime.fromisoformat(w["datetime"]).hour; w["temperature"] = 4.0
        w["solar_irradiance"] = 600.0 if 8 <= hr < 17 else 0.0
    co._solar_radiation_forecast = [w["solar_irradiance"] for w in co._weather_forecast]
def peaks(day):
    def f(co): co._peak_tracker.month = "2026-01"; co._peak_tracker._keep_ranked([(4.0, "2026-01-03"), (3.5, "2026-01-05"), (3.0, "2026-01-08")])
    return f
def due(co): co._legionella.last_cycle = rig.dt_util.now() - timedelta(days=6, hours=20)
def swing(co):
    for p in co._prices: p["total"] = 0.05 if datetime.fromisoformat(p["starts_at"]).hour in range(8, 14) else 3.0
PREP = {"sun": sun, "pvsun": sun, "tariffp": peaks(15), "tariffp_sat": peaks(17), "leg": due, "swing": swing, "mildswing": lambda co: (swing(co), [w.update(temperature=8.0) for w in co._weather_forecast]), "coast": lambda co: (swing(co), [w.update(temperature=-15.0) for w in co._weather_forecast]), "swingmold": swing}
C = {"pvsun": {"options": {**CTX["pv"]["options"], "pv_production_entity": None}, **SUN}, "tariffp": CTX["tariff"], "tariffp_sat": CTX["tariff_sat"],
     "leg": CTX["meter"], "swing": {}, "coast": {"options": {"comfort_weight": 1.0, "house_heat_loss_coefficient": 0.12, "house_thermal_mass": 4.0}, "states": {"sensor.outdoor": "-15"}}, "swingmold": {"options": CTX["mold"]["options"], "states": {"sensor.rh": "60"}}, "bydayfri": {**CTX["byday"], "now": CTX["friday"]["now"]},
     "fuse13": {**CTX["fuse"], "options": {k: v for k, v in CTX["fuse"]["options"].items() if "silent" not in k}},
     "wear": {"options": {"wear_autotune_enabled": True, "compressor_rated_starts": 1000}}, **CTX, "awayhol": AWAYHOL, "sun": SUN, "cold": {"states": {"sensor.outdoor": "-12"}}}
# (step, field, value a, value b, context, metric, direction of b against a, extra page answers)
R = [
    ("comfort", "max_temperature", 21.5, 25, "swing", "room_max", "up"),
    ("comfort", "min_temperature", 16, 19.5, "coast", "room_min", "up"),
    ("comfort", "night_min_offset", 0, 3, "coast", "room_night_min", "down", {"comfort_temp_night": 19.5}),
    ("comfort", "comfort_temp_day", 20, 22.5, "base", "room_day", "up"),
    ("comfort", "comfort_temp_night", 19, 21, "base", "room_night", "up"),
    ("comfort", "day_start_hour", 5, 10, "base", "room_mean", "down"),
    ("comfort", "day_end_hour", 18, 23, "base", "room_mean", "up"),
    ("comfort", "comfort_temp_day_weekend", 20, 22.5, "weekend", "room_day", "up"),
    ("comfort", "comfort_temp_night_weekend", 19, 21, "weekend", "room_night", "up"),
    ("comfort", "day_start_hour_weekend", 5, 10, "weekend", "room_mean", "down"),
    ("comfort", "day_end_hour_weekend", 18, 23, "weekend", "room_mean", "up"),
    ("comfort", "comfort_temp_day_weekend", 20, 22.5, "base", "room_day", "same"),
    ("comfort", "holiday_comfort_temp_day", 20, 22.5, "holiday", "room_day", "up"),
    ("comfort", "holiday_comfort_temp_night", 19, 21, "holiday", "room_night", "up"),
    ("comfort", "holiday_day_start_hour", 5, 10, "holiday", "room_mean", "down"),
    ("comfort", "holiday_day_end_hour", 18, 23, "holiday", "room_mean", "up"),
    ("comfort", "holiday_comfort_temp_day", 20, 22.5, "base", "room_day", "same"),
    ("comfort", "holiday_comfort_temp_day", 20, 22.5, "awayhol", "room_day", "same"),
    ("comfort", "mold_guard_enabled", False, True, "mold", "room_min", "up"),
    ("comfort", "thermal_bridge_frsi", 0.9, 0.6, "swingmold", "room_min", "up"),
    ("hot_water", "dhw_min_temperature", 40, 50, "base", "tank_17", "up"),
    ("hot_water", "dhw_setpoint", 52, 60, "base", "tank_max", "up"),
    ("hot_water", "dhw_idle_min_temperature", 15, 40, "base", "tank_min", "up"),
    ("hot_water", "dhw_schedule_enabled", True, False, "base", "dhw_kwh", "up"),
    ("hot_water", "dhw_windows", "06:00-08:00", "06:00-08:00, 10:00-12:00", "base", "tank_11", "up"),
    ("hot_water", "holiday_dhw_windows", "06:00-08:00", "10:00-12:00", "holiday", "tank_11", "up"),
    ("hot_water", "holiday_dhw_windows", "06:00-08:00", "10:00-12:00", "base", "tank_11", "same"),
    ("hot_water", "dhw_windows_fri", "06:00-08:00", "10:00-12:00", "bydayfri", "tank_11", "up"),
    ("hot_water", "dhw_legionella_temperature", 60, 68, "leg", "tank_max", "up"),
    ("away", "away_temperature", 14, 18, "away", "room_min", "up"),
    ("away", "away_dhw_min_temperature", 15, 45, "away", "dhw_kwh", "up"),
    ("tuning", "comfort_weight", 1, 20, "base", "room_swing", "down"),
    ("tuning", "price_weight", 0.2, 5, "base", "room_swing", "up"),
    ("tuning", "compressor_cycling_cost", 0, 10, "base", "starts", "down"),
    ("tuning", "compressor_replacement_cost", 0, 50000, "wear", "starts", "down"),
    ("thermal_model", "heat_pump_max_power", 3, 8, "base", "power_max", "up"),
    ("thermal_model", "heat_pump_min_power", 0.5, 2.5, "base", "power_min_on", "up"),
    ("thermal_model", "heat_pump_cop_nominal", 2.5, 5, "base", "space_kwh", "down"),
    ("thermal_model", "heat_pump_cop_partload_derate", 0, 0.3, "base", "space_kwh", "up"),
    ("thermal_model", "house_heat_loss_coefficient", 0.1, 0.3, "base", "space_kwh", "up"),
    ("thermal_model", "house_thermal_mass", 2, 20, "base", "room_swing", "down"),
    ("thermal_model", "heat_pump_max_outlet_temp", 45, 65, "base", "tank_max", "up"),
    ("thermal_model_zones", "lower_floor_heat_loss", 0.05, 0.2, "zone", "space_kwh", "up"),
    ("thermal_model_zones", "upper_floor_heat_loss", 0.05, 0.2, "zone", "space_kwh", "up"),
    ("thermal_model_zones", "solar_orientation_factor", 0.3, 1.0, "sun", "solar", "up"),
    ("building_preset", "window_area", 5, 40, "sun", "solar", "up"),
    ("building_preset", "solar_heat_gain_coefficient", 0.3, 0.8, "sun", "solar", "up"),
    ("building_preset", "wind_sensitivity_factor", 0, 0.1, "base", "space_kwh", "up"),
    ("grid_connection", "silent_mode_power_fraction", 1.0, 0.4, "fuse", "power_silent", "down"),
    ("grid_connection", "silent_mode_windows", "", "05:00-12:00", "fuse", "power_silent", "down"),
    ("grid_connection", "main_fuse_amperes", 35, 13, "fuse13", "power_max", "down"),
    ("grid_connection", "main_fuse_phases", 3, 1, "fuse13", "power_max", "down"),
    ("grid", "peak_tariff_price_per_kw", 1, 200, "tariffp", "power_max", "down"),
    ("grid", "peak_tariff_enabled", False, True, "tariffp", "power_max", "down"),
    ("grid", "peak_tariff_months", "Jan-Mar", "Jun-Aug", "tariffp", "hour_max", "up"),
    ("grid", "peak_tariff_weekdays_only", False, True, "tariffp_sat", "hour_max", "up"),
    ("grid", "peak_tariff_hours", "", "18:00-19:00", "tariffp", "hour_max", "up", {"peak_tariff_offpeak_factor": 0.0}),
    ("grid", "peak_tariff_offpeak_factor", 1.0, 0.0, "tariffp_sat", "hour_max", "up", {"peak_tariff_weekdays_only": True}),
    ("grid_fees", "grid_fee_fixed", 0, 0.5, "fee", "price_mean", "up"),
    ("grid_fees", "grid_fee_mode", "none", "rules", "fee", "price_mean", "up"),
    ("grid_fees", "grid_fee_rules", "06:00-22:00 = 0.10", "06:00-22:00 = 0.90", "fee", "price_mean", "up"),
    ("heat_curve", "ecl110_displace_max", 3, 15, "mqtt", "displace_max", "up"),
    ("heat_curve", "ecl110_displace_min", -15, -3, "mqtt", "displace_min", "up"),
    ("solar_pv", "pv_export_price", 0.0, 1.5, "pvsun", "cost", "up"),
    ("solar_pv", "pv_peak_kw", 2, 12, "pvsun", "cost", "down"),
    ("solar_pv", "pv_system_efficiency", 0.5, 0.95, "pvsun", "cost", "down"),
    ("hot_water_tank", "dhw_cooling_rate", 0.1, 1.5, "base", "dhw_kwh", "up"),
    ("hot_water_tank", "dhw_daily_consumption", 50, 400, "base", "dhw_kwh", "up"),
    ("hot_water_tank", "dhw_inlet_temp", 4, 16, "base", "dhw_kwh", "down"),
    ("hot_water_tank", "greywater_recovery_effectiveness", 0, 0.6, "base", "dhw_kwh", "down"),
]
def one(row):
    step, field, a, b, cn, m, want, *more = row
    c = C[cn]; out = []
    data, opts = {**rig.BASE_DATA, **c.get("data", {})}, dict(c.get("options", {}))
    for v in (a, b):
        try:
            res, e = asyncio.run(rig.save_option(step, field, v, data, opts, extra=more[0] if more else None))
            if res.get("errors"): return row, "REFUSED", v, repr(res["errors"])
            if "--blind" in sys.argv: e.options = dict(opts)
            from homeassistant.helpers import storage; storage._reset_store_disk()
            now = c.get("now", rig.NOW)
            for r in range(2):  # the second coordinator is the restart the effect has to outlive
                h, co = rig.build_coord(e, c.get("states", {}), now=now)
                if cn in PREP: PREP[cn](co)
                d = rig.run_cycles(co, 1)
            out.append(float(M[m](d)))
        except Exception as x: return row, "RAISED", v, f"{type(x).__name__}: {x}"[:140]
    x, y = out
    ok = {"up": y > x + 1e-3, "down": y < x - 1e-3, "same": abs(x - y) < 1e-6, "any": abs(x - y) > 1e-6}[want]
    return row, "HOLDS" if ok else "FAILS", round(x, 3), round(y, 3)
if __name__ == "__main__":
    rows = [r for r in R if "--only" not in sys.argv or re.search(sys.argv[sys.argv.index("--only") + 1], f"{r[0]}.{r[1]}")]
    with ProcessPoolExecutor(4) as ex: rs = list(ex.map(one, rows))
    n = {}
    for r, s, x, y in sorted(rs, key=lambda q: q[1]):
        n[s] = n.get(s, 0) + 1
        if s != "HOLDS" or "--v" in sys.argv: print(s, f"{r[0]}.{r[1]} {r[2]}->{r[3]} [{r[4]}] {r[5]} want {r[6]}: {x} -> {y}")
    for k, v in n.items(): print(f"RESULT oracle_{k.lower()}={v} count")
    print(f"RESULT rows={len(rows)} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
