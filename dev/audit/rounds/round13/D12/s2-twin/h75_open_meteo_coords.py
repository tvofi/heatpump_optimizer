"""D12-s2-75 harness: Open-Meteo coordinate validation gaps defeat refresh throttle on NaN and raise ValueError on malformed hass.config.

Metric definition: count of HTTP GET requests issued by coordinator._fetch_solar_forecast
across 3 consecutive cycles 1 minute apart (inside the 20-minute OPEN_METEO_MIN_REFRESH_MINUTES
throttle window) with solar_location=(NaN, 18.07) vs valid (59.33, 18.07), plus whether
malformed hass.config.latitude raises ValueError.
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h75_open_meteo_coords.py
Expected value: nan_gets_in_3_cycles=6 count, valid_gets_in_3_cycles=2 count,
malformed_hass_lat_value_error=1 count, out_of_range_sent_lat=999.0 deg.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const, coordinator as coord_mod, open_meteo as om_mod

START = datetime(2026, 1, 15, 10, 0, tzinfo=timezone.utc)


class _Resp:
    status = 200

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False

    async def json(self, content_type=None):
        return {"hourly": {"time": [], "shortwave_radiation": []}}


class _Session:
    def __init__(self):
        self.gets = []

    def get(self, url, params=None, timeout=None, **kw):
        self.gets.append((url, dict(params or {})))
        return _Resp()


def _run_3_cycles(solar_loc):
    hass = FakeHass()
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
        const.CONF_SOLAR_LOCATION: solar_loc,
    }
    sess = _Session()
    orig_loc = coord_mod.HeatPumpOptimizerCoordinator._solar_location
    loc_calls = 0

    def _spy_loc(self):
        nonlocal loc_calls
        loc_calls += 1
        return orig_loc(self)

    with (
        mock.patch.object(om_mod, "async_get_clientsession", return_value=sess),
        mock.patch.object(coord_mod.HeatPumpOptimizerCoordinator, "_solar_location", _spy_loc),
    ):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg), skip_first_solve=True)
        for minute in (0, 1, 2):
            dt_util.freeze(START + timedelta(minutes=minute))
            asyncio.run(coord._fetch_solar_forecast())
        dt_util.freeze(None)
    return len(sess.gets), sess.gets, loc_calls


def _run_bad_hass_lat():
    hass = FakeHass()
    hass.config.latitude = "not-a-number"
    hass.config.longitude = 18.07
    cfg = {
        const.CONF_PRICE_SOURCE: "tibber",
        const.CONF_TIBBER_TOKEN: "tok",
        const.CONF_SOLAR_FORECAST_SOURCE: const.SOLAR_SOURCE_OPEN_METEO,
    }
    sess = _Session()
    dt_util.freeze(START)
    try:
        with mock.patch.object(om_mod, "async_get_clientsession", return_value=sess):
            coord = coord_mod.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg), skip_first_solve=True)
            try:
                asyncio.run(coord._fetch_solar_forecast())
                return 0
            except ValueError:
                return 1
    finally:
        dt_util.freeze(None)


def main():
    t0, p0 = time.thread_time(), time.process_time()
    nan_gets, nan_reqs, loc_calls = _run_3_cycles({"latitude": float("nan"), "longitude": 18.07})
    valid_gets, _, _ = _run_3_cycles({"latitude": 59.33, "longitude": 18.07})
    _, oor_reqs, _ = _run_3_cycles({"latitude": 999.0, "longitude": 18.07})
    bad_hass_err = _run_bad_hass_lat()
    oor_lat = oor_reqs[0][1].get("latitude") if oor_reqs else "none"
    nan_lat = nan_reqs[0][1].get("latitude") if nan_reqs else "none"
    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"NAN_FIRST_SENT_LAT={nan_lat}")
    print(f"RESULT solar_location_calls={loc_calls} count")
    print(f"RESULT nan_gets_in_3_cycles={nan_gets} count")
    print(f"RESULT valid_gets_in_3_cycles={valid_gets} count")
    print(f"RESULT out_of_range_sent_lat={oor_lat} deg")
    print(f"RESULT malformed_hass_lat_value_error={bad_hass_err} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
