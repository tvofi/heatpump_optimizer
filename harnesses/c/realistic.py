"""Realistic unit mistakes on the fee, export-price and import-price entities. Arg: fee|export|price.
Prints the value planned with, issues raised, price_bound verdict, and the plan against the intended value."""
import os, sys
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[k] = "1"
sys.path[:0] = [os.path.abspath(p) for p in ("tests/hastub", "tests", "custom_components")]
import asyncio, datetime as dt, math, logging
from zoneinfo import ZoneInfo
logging.disable(logging.CRITICAL)
from homeassistant.util import dt as du
TZ = ZoneInfo("Europe/Stockholm"); du.DEFAULT_TIME_ZONE = TZ
NOW = dt.datetime(2026, 4, 15, 6, 0, tzinfo=TZ); du.freeze(NOW)
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer import const, price_model, inputs
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

D0 = NOW.replace(hour=0)
BASE = [0.5,0.45,0.4,0.4,0.5,0.8,1.4,2.0,1.8,1.3,1.0,0.8,0.7,0.7,0.8,1.0,1.4,2.1,2.3,1.8,1.3,1.0,0.8,0.6]
MEAN = sum(BASE) / 24
SHAPE = [b / MEAN for b in BASE] * 2          # mean 1
WEATHER = [{"datetime": (D0 + dt.timedelta(hours=h)).isoformat(), "temperature": 1.0 + 4 * math.sin((h - 9) / 24 * 2 * math.pi),
            "wind_speed": 3.0, "precipitation": 0.0,
            "solar_irradiance": max(0.0, 700 * math.sin((h % 24 - 6) / 12 * math.pi))} for h in range(72)]
slot = sys.argv[1]; only = sys.argv[2:]

def solve(value, unit, base_price=0.9, trace=False):
    """``value``/``unit`` is what the slot's entity publishes (for price: the series mean)."""
    scale = value if slot == "price" else base_price
    rows = [{"start": (D0 + dt.timedelta(hours=h)).isoformat(), "value": round(SHAPE[h] * scale, 6)} for h in range(48)]
    punit = unit if slot == "price" else "SEK/kWh"
    attrs = {"raw_today": rows[:24], "raw_tomorrow": rows[24:]}
    if punit: attrs["unit_of_measurement"] = punit
    states = {"sensor.price": FakeState("1.0", unit=punit, attributes=attrs), "sensor.in": FakeState("21", unit="°C"),
              "sensor.out": FakeState("1", unit="°C"), "sensor.dhw": FakeState("46", unit="°C"),
              "weather.home": FakeState("sunny", attributes={"temperature": 1.0, "temperature_unit": "°C"})}
    cfg = {"weather_entity": "weather.home", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price",
           const.CONF_INDOOR_TEMP_ENTITY: "sensor.in", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out",
           const.CONF_DHW_TEMP_ENTITY: "sensor.dhw", const.CONF_DHW_TANK_VOLUME: 200.0}
    if slot == "fee":
        cfg.update({"grid_fee_mode": "entity", "grid_fee_entity": "sensor.x"})
    if slot == "export":
        cfg.update({"pv_enabled": True, "pv_peak_kw": 8.0, "pv_export_price_entity": "sensor.x"})
    if slot != "price":
        states["sensor.x"] = FakeState(str(value), unit=unit)
    hass = FakeHass(states)
    async def forecasts(call): return {"weather.home": {"forecast": WEATHER}}
    hass.services.async_register("weather", "get_forecasts", forecasts)
    async def go():
        c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        await c._async_update_data(); await c.async_run_optimization()
        d = c._build_data_dict()
        r = c._optimization_result
        step = c._opt_config.dt_hours
        used = {"fee": lambda: c._current_grid_fee(NOW), "export": c._pv_export_price,
                "price": lambda: d.get("current_price")}[slot]()
        issues = sorted(i[1].replace("_test_entry", "") for i in getattr(hass, "issues", []) if any(w in i[1] for w in ("fee", "price", "currency")))
        hz = d.get("horizon", {})
        low = lambda k: min((x for x in hz.get(k, []) if isinstance(x, (int, float))), default=float("nan"))
        return {"room_min": low("room"), "dhw_min": low("dhw"), "used": used, "issues": issues, "status": d.get("optimization_status"),
                "space": [float(x) for x in r.power_schedule], "dhw": [float(x) for x in (r.dhw_power_schedule or [])],
                "dt": step, "cost": d.get("predicted_cost"), "saving": d.get("predicted_savings"), "pv": d.get("pv", {})}
    return asyncio.run(go())

def cmp(a, b):
    moved = sum(0.5 * sum(abs(x - y) for x, y in zip(a[k], b[k])) * a["dt"] for k in ("space", "dhw"))
    total = lambda r: sum(sum(r[k]) * r["dt"] for k in ("space", "dhw"))
    return moved, total(a), total(b)

converted = lambda v, u: v if inputs.normalize_price_per_kwh(v, u) is None else inputs.normalize_price_per_kwh(v, u)
UNITS = [None, "öre/kWh", "SEK/kWh", "SEK/MWh", "EUR/MWh"]
# (value, unit, intended in SEK/kWh)
CASES = [(v, u, v / 100) for v in (45, 4.5) for u in UNITS]
CASES += [(-0.45, "SEK/kWh", 0.45), (-45, "öre/kWh", 0.45), (12000, "W", 0.45), (12000, "kWh", 0.45)]
refs = {}
def ref(x):
    if x not in refs: refs[x] = solve(x, "SEK/kWh")
    return refs[x]
again = solve(0.45, "SEK/kWh"); m = cmp(again, ref(0.45))
print(f"{slot} null(correct twice): moved {m[0]:.2f} kWh, status {again['status']}, planned kWh {m[2]:.1f}, issues {again['issues']}")
for value, unit, intended in CASES:
    refused = abs(converted(value, unit)) > price_model.price_bound("SEK")
    if only and str(value) not in only: continue
    try: r = solve(value, unit)
    except Exception as e:
        print(f"{slot} {value!s:>6} {str(unit):8} bound_refuses={refused} no plan: {type(e).__name__}: {e}", flush=True); continue
    w = ref(intended); moved, got, want = cmp(r, w)
    part = lambda x, k: sum(x[k]) * x["dt"]
    used = r["used"]
    print(f"{slot} {value!s:>6} {str(unit):8} used={'None' if used is None else f'{used:.4g}':>8} intended={intended:<6g} issues={r['issues']} "
          f"bound_refuses={refused} moved={moved:.2f}kWh space={part(r,'space'):.1f}/{part(w,'space'):.1f} dhw={part(r,'dhw'):.1f}/{part(w,'dhw'):.1f} cost={r['cost']:.3g}/{w['cost']:.3g} saving={r['saving']:.3g}/{w['saving']:.3g} room_min={r['room_min']:.1f}/{w['room_min']:.1f} dhw_min={r['dhw_min']:.1f}/{w['dhw_min']:.1f} status={r['status']}", flush=True)
