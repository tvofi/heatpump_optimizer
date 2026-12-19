"""V2 for D1-k3-8, two parts.
(a) [run with PYTHONPATH=tests/hastub, stub python] the integration's own pair: rows surviving
    _plausible_forecast_rows(_forecast_in_model_units(state, rows)) for 48 valid rows + 1 hostile row,
    per unit set (degC/m/s/mm, degC/km/h/mm, degF/mph/in); 'raise' when the composition raises.
(b) [run with /opt/hpo/venv-ha/bin/python --real-ha] real Home Assistant 2026.12 core's
    WeatherEntity._convert_forecast (the step weather.get_forecasts applies to every provider row before
    the reply is returned) on the same hostile rows: does a non-dict row ever reach the caller?"""
import sys
HOSTILE = ["garbage", 5, None]
def rows(): return [{"datetime": f"2026-12-19T{h%24:02d}:00:00+00:00", "temperature": 4.0, "wind_speed": 3.0, "precipitation": 0.0} for h in range(48)]

if "--real-ha" not in sys.argv:
    sys.path.insert(0, "custom_components")
    from types import SimpleNamespace as NS
    import heatpump_optimizer.coordinator as co
    units = {"metric_ms": {"temperature_unit": "°C", "wind_speed_unit": "m/s", "precipitation_unit": "mm"},
             "metric_kmh": {"temperature_unit": "°C", "wind_speed_unit": "km/h", "precipitation_unit": "mm"},
             "imperial": {"temperature_unit": "°F", "wind_speed_unit": "mph", "precipitation_unit": "in"}}
    for name, attrs in units.items():
        for h in HOSTILE:
            r = rows(); r.insert(10, h)
            try:
                out = co._plausible_forecast_rows(co._forecast_in_model_units(NS(attributes=attrs), r))
                res = f"{len(out)} rows"
            except Exception as e:
                res = f"raise {type(e).__name__}"
            print(f"RESULT integration[{name}][{h!r}] = {res}")
else:
    import asyncio
    from types import SimpleNamespace as NS
    from homeassistant.components.weather import WeatherEntity
    from homeassistant.const import UnitOfTemperature, UnitOfSpeed, UnitOfPrecipitationDepth
    from homeassistant.util.unit_system import METRIC_SYSTEM
    class W(WeatherEntity):
        _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
        _attr_native_wind_speed_unit = UnitOfSpeed.METERS_PER_SECOND
        _attr_native_precipitation_unit = UnitOfPrecipitationDepth.MILLIMETERS
    w = W(); w.hass = NS(config=NS(units=METRIC_SYSTEM))
    try:
        ok = w._convert_forecast([{"datetime": "x", "native_temperature": 4.0}])
        print("RESULT real_ha_clean =", len(ok), "rows", ok[0])
    except Exception as e:
        print("RESULT real_ha_clean raise", type(e).__name__, e)
    for h in HOSTILE:
        r = [{"datetime": "x", "native_temperature": 4.0}] * 48; r = r[:10] + [h] + r[10:]
        try:
            out = w._convert_forecast(r); print(f"RESULT real_ha[{h!r}] = {len(out)} rows (non-dict reached caller: {any(not isinstance(x, dict) for x in out)})")
        except Exception as e:
            print(f"RESULT real_ha[{h!r}] = raise {type(e).__name__}: {e}")
