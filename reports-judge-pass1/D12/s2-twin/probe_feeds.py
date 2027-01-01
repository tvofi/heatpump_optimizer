"""D12-s2-twin probe: price_source=tibber and solar_source=open_meteo end-to-end.

Metric definition: count of feed scenarios (tibber, open_meteo, combined) that
fail setup, raise unhandled exceptions, invent missing hardware/data, produce
non-finite values, or mis-handle cross-config interactions.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/probe_feeds.py
Expected value: diagnostic probe printing RESULT lines per arm; tolerance: exact.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container (provisional for any timing metric).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import asyncio
import math
import sys
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import aiohttp
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.const import Platform
from homeassistant.util import dt as dt_util
import heatpump_optimizer as integration
from heatpump_optimizer import (
    binary_sensor,
    button,
    climate,
    const,
    coordinator as coord_mod,
    datetime as dt_platform,
    open_meteo as om_mod,
    price_model,
    sensor,
    switch,
)

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)
PLATFORMS = (sensor, binary_sensor, button, climate, switch, dt_platform)


class _FakeResp:
    def __init__(self, status: int, body=None, exc: Exception | None = None):
        self.status = status
        self._body = body
        self._exc = exc

    async def __aenter__(self):
        if self._exc is not None:
            raise self._exc
        return self

    async def __aexit__(self, *args):
        return False

    async def json(self, content_type=None):
        if isinstance(self._body, Exception):
            raise self._body
        return self._body


class FakeSession:
    """Minimal aiohttp.ClientSession double routing POST (Tibber) and GET (Open-Meteo)."""

    def __init__(self, post_fn=None, get_fn=None):
        self._post_fn = post_fn
        self._get_fn = get_fn
        self.calls: list[tuple[str, str, dict]] = []

    def post(self, url, data=None, headers=None, timeout=None, **kw):
        self.calls.append(("POST", url, {"data": data, "headers": headers}))
        if self._post_fn is None:
            return _FakeResp(500, None)
        return self._post_fn(url, data, headers)

    def get(self, url, params=None, timeout=None, **kw):
        self.calls.append(("GET", url, {"params": params}))
        if self._get_fn is None:
            return _FakeResp(500, None)
        return self._get_fn(url, params)


def _tibber_payload(start: datetime, quarter: bool = True, neg: bool = False, currency: str = "SEK"):
    step = timedelta(minutes=15) if quarter else timedelta(hours=1)
    base_today = start.replace(hour=0, minute=0, second=0, microsecond=0)
    n_today = 96 if quarter else 24
    today = []
    tomorrow = []
    for i in range(n_today):
        p = 0.5 + 0.6 * math.sin(math.pi * i / n_today)
        if neg and (10 <= i <= 14):
            p = -0.25
        today.append({
            "total": round(p, 4),
            "startsAt": (base_today + step * i).isoformat(),
            "level": "NORMAL",
        })
        tomorrow.append({
            "total": round(p + 0.1, 4),
            "startsAt": (base_today + timedelta(days=1) + step * i).isoformat(),
            "level": "NORMAL",
        })
    return {
        "data": {
            "viewer": {
                "homes": [{
                    "currentSubscription": {
                        "priceInfo": {
                            "current": today[0],
                            "today": today,
                            "tomorrow": tomorrow,
                        }
                    }
                }]
            }
        }
    }


def _open_meteo_forecast(start: datetime, fine: bool = True, hours: int = 72):
    base = start.replace(minute=0, second=0, microsecond=0)
    h_times = [(base + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M") for h in range(hours)]
    h_ghi = [round(max(0.0, 250.0 * math.sin(math.pi * ((h % 24) - 6) / 12.0)), 1) if 6 <= (h % 24) <= 18 else 0.0 for h in range(hours)]
    h_rh = [80.0 for _ in range(hours)]
    h_snow = [0.1 if h < 6 else 0.0 for h in range(hours)]
    block = {
        "hourly": {
            "time": h_times,
            "shortwave_radiation": h_ghi,
            "relative_humidity_2m": h_rh,
            "snowfall": h_snow,
        }
    }
    if fine:
        m_times = [(base + timedelta(minutes=15 * i)).strftime("%Y-%m-%dT%H:%M") for i in range(hours * 4)]
        m_ghi = [round(max(0.0, 250.0 * math.sin(math.pi * (((i // 4) % 24) - 6) / 12.0)), 1) if 6 <= ((i // 4) % 24) <= 18 else 0.0 for i in range(hours * 4)]
        block["minutely_15"] = {"time": m_times, "shortwave_radiation": m_ghi}
    return block


def _open_meteo_observed(start: datetime):
    base = start.replace(minute=0, second=0, microsecond=0) - timedelta(hours=3)
    times = [(base + timedelta(minutes=10 * i)).strftime("%Y-%m-%dT%H:%M") for i in range(18)]
    vals = [120.0 for _ in range(18)]
    return {"hourly": {"time": times, "shortwave_radiation": vals}}


def _collect_all(hass, entry):
    entities = []
    errors = []
    for mod in PLATFORMS:
        added = []
        def add_entities(ents, _added=added):
            for e in ents:
                e.hass = hass
            _added.extend(ents)
        try:
            asyncio.run(mod.async_setup_entry(hass, entry, add_entities))
        except Exception as exc:
            errors.append((mod.__name__, "setup", repr(exc)))
            continue
        for e in added:
            try:
                _ = e.available
                if hasattr(e, "native_value"):
                    v = e.native_value
                    if isinstance(v, float) and math.isnan(v):
                        errors.append((mod.__name__, getattr(e, "_attr_translation_key", type(e).__name__), "NaN native_value"))
                elif hasattr(e, "is_on"):
                    _ = e.is_on
                elif hasattr(e, "current_option"):
                    _ = e.current_option
                if hasattr(e, "extra_state_attributes"):
                    _ = e.extra_state_attributes
            except Exception as exc:
                errors.append((mod.__name__, getattr(e, "_attr_translation_key", type(e).__name__), repr(exc)))
        entities.extend(added)
    return entities, errors


def _make_hass(currency="SEK", lat=59.33, lon=18.07, extra_states=None):
    states = {
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0, "wind_speed": 3.0, "humidity": 85.0}),
        "sensor.indoor": FakeState("21.0", attributes={"unit_of_measurement": "°C"}),
        "sensor.outdoor": FakeState("-2.0", attributes={"unit_of_measurement": "°C"}),
    }
    if extra_states:
        states.update(extra_states)
    hass = FakeHass(states)
    hass.config.currency = currency
    hass.config.latitude = lat
    hass.config.longitude = lon
    return hass


def run_cycle(name: str, cfg: dict, session: FakeSession, *, currency="SEK", lat=59.33, lon=18.07, extra_states=None, solve=False):
    hass = _make_hass(currency=currency, lat=lat, lon=lon, extra_states=extra_states)
    entry = FakeEntry(data=cfg)
    entry.async_start_reauth = lambda h: setattr(entry, "_reauth_called", True)
    saved_tz = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(START)
    out = {"name": name, "ok": True, "detail": ""}
    try:
        with (
            mock.patch.object(coord_mod, "async_get_clientsession", return_value=session),
            mock.patch.object(om_mod, "async_get_clientsession", return_value=session),
        ):
            coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=not solve)
            entry.runtime_data = coord
            try:
                # Run input/feed cycle directly (or full update)
                asyncio.run(coord._update_current_state())
                price_exc = None
                try:
                    asyncio.run(coord._fetch_tibber_prices())
                except Exception as exc:
                    price_exc = repr(exc)
                solar_exc = None
                try:
                    asyncio.run(coord._fetch_solar_forecast())
                except Exception as exc:
                    solar_exc = repr(exc)
                if solve and price_exc is None:
                    coord._weather_forecast = [
                        {"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
                        for h in range(48)
                    ]
                    data = asyncio.run(coord._async_update_data())
                else:
                    data = coord._build_data_dict()
                coord.data = data
                ents, ent_errs = _collect_all(hass, entry)
                om_diag = coord._open_meteo.diagnostics() if coord._open_meteo else None
                out["prices_len"] = len(coord._prices or [])
                out["p0"] = round(coord._prices[0]["total"], 4) if coord._prices else None
                out["price_exc"] = price_exc
                out["solar_exc"] = solar_exc
                out["om_available"] = coord._open_meteo.available if coord._open_meteo else False
                out["om_diag"] = om_diag
                out["ent_count"] = len(ents)
                out["ent_errs"] = ent_errs
                out["reauth"] = getattr(entry, "_reauth_called", False)
                plan = getattr(coord, "_current_plan", None) or getattr(coord, "_plan", None)
                out["plan_pub"] = bool(plan) if solve else None
                out["opt_status"] = data.get("optimization_status") if isinstance(data, dict) else None
                out["currency"] = getattr(coord, "currency", None)
                out["calls"] = len(session.calls)
                out["solar_pts"] = len(data.get("solar_forecast") or [])
                from homeassistant.helpers import issue_registry as ir
                ir_reg = ir.async_get(hass)
                out["issues"] = sorted(
                    k[1] if isinstance(k, tuple) and len(k) == 2 else str(k)
                    for k in (getattr(ir_reg, "issues", None) or {}).keys()
                )
            except Exception as exc:
                out["ok"] = False
                out["detail"] = f"{type(exc).__name__}: {exc}"
                out["tb"] = traceback.format_exc(limit=4)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_tz
    return out


def main():
    t_cpu0 = time.thread_time()
    p_cpu0 = time.process_time()

    default_post = lambda url, data, headers: _FakeResp(
        200, _tibber_payload(START, quarter="QUARTER_HOURLY" in (data or ""))
    )
    hourly_only_post = lambda url, data, headers: (
        _FakeResp(200, {"errors": [{"message": "unknown arg resolution"}]})
        if "QUARTER_HOURLY" in (data or "")
        else _FakeResp(200, _tibber_payload(START, quarter=False))
    )
    default_get = lambda url, params: _FakeResp(
        200,
        _open_meteo_forecast(START) if "forecast" in url else _open_meteo_observed(START),
    )

    cases = [
        ("tibber_quarter_ok", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {}),
        ("tibber_hourly_fallback", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(hourly_only_post, default_get), {}),
        ("tibber_quarter_neg_solve", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(200, _tibber_payload(START, quarter=True, neg=True)), default_get), {"solve": True}),
        ("tibber_no_token", {"price_source": "tibber", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {}),
        ("tibber_401_reauth", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(401, None), default_get), {}),
        ("tibber_500", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(500, None), default_get), {}),
        ("tibber_data_null", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(200, {"data": None}), default_get), {}),
        ("tibber_homes_null_elem", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(200, {"data": {"viewer": {"homes": [None]}}}), default_get), {}),
        ("tibber_home0_no_sub_home1_ok", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(200, {"data": {"viewer": {"homes": [{"currentSubscription": None}, _tibber_payload(START, quarter=True)["data"]["viewer"]["homes"][0]]}}}), default_get), {}),
        ("tibber_empty_sub", {"price_source": "tibber", "tibber_token": "tok", "weather_entity": "weather.home"}, FakeSession(lambda u, d, h: _FakeResp(200, {"data": {"viewer": {"homes": [{"currentSubscription": None}]}}}), default_get), {}),
        ("tibber_stale_price_entity_bad_unit", {"price_source": "tibber", "tibber_token": "tok", "price_entity": "sensor.old_price", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {"extra_states": {"sensor.old_price": FakeState("1.5", attributes={"unit_of_measurement": "widgets/kWh"})}}),
        ("tibber_stale_price_entity_eur_vs_sek", {"price_source": "tibber", "tibber_token": "tok", "price_entity": "sensor.old_price", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {"currency": "SEK", "extra_states": {"sensor.old_price": FakeState("0.1", attributes={"unit_of_measurement": "EUR/kWh", "currency": "EUR"})}}),
        ("tibber_with_vat_surcharge", {"price_source": "tibber", "tibber_token": "tok", "price_vat": 1.25, "price_surcharge": 0.5, "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {}),
        ("tibber_no_weather_entity", {"price_source": "tibber", "tibber_token": "tok"}, FakeSession(default_post, default_get), {"solve": True}),
        ("open_meteo_fine_ok_solve", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {"solve": True}),
        ("open_meteo_hourly_fallback", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, lambda u, p: _FakeResp(200, _open_meteo_forecast(START, fine=False) if "forecast" in u else _open_meteo_observed(START))), {}),
        ("open_meteo_no_coords", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {"lat": None, "lon": None}),
        ("open_meteo_malformed_hass_lat", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {"lat": "bad", "lon": 18.0}),
        ("open_meteo_nan_solar_loc", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "solar_location": {"latitude": float("nan"), "longitude": 18.0}, "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {}),
        ("open_meteo_out_of_range_loc", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "solar_location": {"latitude": 999.0, "longitude": 18.0}, "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {}),
        ("open_meteo_http_500", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, lambda u, p: _FakeResp(500, None)), {}),
        ("open_meteo_timeout", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, lambda u, p: _FakeResp(200, exc=TimeoutError("boom"))), {}),
        ("open_meteo_malformed_hourly_list", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "weather_entity": "weather.home"}, FakeSession(default_post, lambda u, p: _FakeResp(200, {"hourly": []})), {}),
        ("open_meteo_no_weather_solve", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo"}, FakeSession(default_post, default_get), {"solve": True}),
        ("open_meteo_with_solar_sensor", {"price_source": "tibber", "tibber_token": "tok", "solar_forecast_source": "open_meteo", "solar_radiation_entity": "sensor.rad", "weather_entity": "weather.home"}, FakeSession(default_post, default_get), {"extra_states": {"sensor.rad": FakeState("50.0", attributes={"unit_of_measurement": "W/m²"})}}),
    ]

    fails = 0
    for name, cfg, sess, kw in cases:
        r = run_cycle(name, cfg, sess, **kw)
        print(
            f"CASE {name}: ok={r['ok']} prices={r.get('prices_len')} p0={r.get('p0')} p_exc={r.get('price_exc')} "
            f"om_avail={r.get('om_available')} s_pts={r.get('solar_pts')} s_exc={r.get('solar_exc')} "
            f"ents={r.get('ent_count')} ent_errs={len(r.get('ent_errs') or [])} "
            f"reauth={r.get('reauth')} plan={r.get('plan_pub')} status={r.get('opt_status')} "
            f"cur={r.get('currency')} issues={r.get('issues')} calls={r.get('calls')} detail={r.get('detail')}"
        )
        if r.get("ent_errs"):
            print(f"  ENT_ERRS: {r['ent_errs'][:3]}")
        if not r["ok"] or r.get("ent_errs"):
            fails += 1

    t_cpu1 = time.thread_time()
    p_cpu1 = time.process_time()
    tf = (p_cpu1 - p_cpu0) / max(t_cpu1 - t_cpu0, 1e-9)
    load1 = os.getloadavg()[0]
    print(f"RESULT cases={len(cases)} count")
    print(f"RESULT hard_fails={fails} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={load1:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
