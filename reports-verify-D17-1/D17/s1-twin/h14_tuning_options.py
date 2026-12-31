#!/usr/bin/env python3
"""D17-s1-twin continuation harness (h14): end-to-end verification of all 5
tuning.* options:
  - tuning.compressor_cycling_cost
  - tuning.confidence_margins_enabled
  - tuning.optimization_interval
  - tuning.price_risk_lambda
  - tuning.price_tiles_enabled

Metric: counts of options whose documented observable moves as promised in
strings.json on a coordinator built from the entry configuration, including
cycling cost in plan/effective cost, confidence margin cap (0.8 C) & decay,
update_interval timing, price risk lambda premium, and price tile rotation /
clear-on-disable.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1-twin/h14_tuning_options.py
Expected: every option moves its documented observable; mismatches printed.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux-x86_64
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
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest import mock

for _p in (".", "tests"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import harness
from harness import FakeEntry, FakeHass, FakeState
import numpy as np
from heatpump_optimizer import const, price_tiles, solve_record
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

T0 = datetime(2026, 1, 12, 10, 0, tzinfo=timezone.utc)


def _base_cfg(**extra) -> dict:
    return {
        const.CONF_PRICE_SOURCE: "entity",
        const.CONF_PRICE_ENTITY: "sensor.price",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        "target_temperature": 21.0,
        "min_temperature": 18.0,
        "max_temperature": 24.0,
        const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
        const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        **extra,
    }


def _make_setup(cfg: dict, entry_id: str, now: datetime = T0):
    raw_today = [
        {"start": (now + timedelta(hours=h)).isoformat(), "end": (now + timedelta(hours=h + 1)).isoformat(), "value": 0.4 if h % 2 == 0 else 2.5}
        for h in range(24)
    ]
    states = {
        "sensor.price": FakeState("0.5", attributes={"raw_today": raw_today, "raw_tomorrow": raw_today, "currency": "SEK"}, last_updated=now),
        "weather.home": FakeState("cloudy", attributes={"temperature": -2.0, "humidity": 80.0}, last_updated=now),
        "sensor.indoor": FakeState("20.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
        "sensor.outdoor": FakeState("-2.0", attributes={"unit_of_measurement": "°C"}, last_updated=now),
    }
    hass = FakeHass(states)
    hass.config.language = "en"
    hass.config.currency = "SEK"
    hass.config.latitude = 59.33
    hass.config.longitude = 18.07
    entry = FakeEntry(data=dict(cfg), entry_id=entry_id)
    entry.state = ConfigEntryState.LOADED
    hass.config_entries.entries.append(entry)
    coord = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    coord._prices = [
        {"total": 0.4 if h % 2 == 0 else 2.5, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 2.0, "precipitation": 0.0, "humidity": 80.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [0.0] * 48
    return hass, entry, coord


async def _run() -> tuple[dict[str, bool], dict[str, str]]:
    res: dict[str, bool] = {}
    obs: dict[str, str] = {}

    # 1. compressor_cycling_cost (0 vs 5.0 reduces starts / changes power schedule & effective cycling cost)
    async def _cyc(cost: float, eid: str):
        cfg = _base_cfg(**{const.CONF_CYCLING_COST: cost, const.CONF_COMPRESSOR_MODULATION: "on_off"})
        _, _, coord = _make_setup(cfg, eid)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            r = coord._pipeline.hub.result
            sched = list(r.power_schedule)
            starts = sum(1 for i in range(1, len(sched)) if sched[i - 1] < 0.1 and sched[i] >= 0.1)
            return coord._effective_cycling_cost(), starts, round(sum(sched), 3)

    cy0 = await _cyc(0.0, "cy0")
    cy5 = await _cyc(5.0, "cy5")
    res["tuning.compressor_cycling_cost"] = (cy0[0] == 0.0 and cy5[0] == 5.0 and cy5[1] <= cy0[1])
    obs["cycling_cost"] = f"c0={cy0} c5={cy5}"

    # 2. confidence_margins_enabled (off -> None; on with large error -> capped at 0.8 C; on with tiny error -> smaller)
    from heatpump_optimizer.accuracy import AccuracySample
    async def _cm(enabled: bool, err: float, eid: str):
        cfg = _base_cfg(**{const.CONF_CONFIDENCE_MARGINS_ENABLED: enabled})
        _, _, coord = _make_setup(cfg, eid)
        for lead in (1.0, 2.0, 6.0, 12.0):
            coord._accuracy.lead_sigma[lead] = err
            coord._accuracy.lead_counts[lead] = 15
        for i in range(10):
            coord._accuracy.record(AccuracySample(when=T0 - timedelta(hours=i + 1), predicted_temp=20.0, actual_temp=20.0 + err))
        m = coord._confidence_margins(24)
        return None if m is None else (round(float(np.min(m)), 4), round(float(np.max(m)), 4))

    cm_off = await _cm(False, 5.0, "cm_off")
    cm_big = await _cm(True, 5.0, "cm_big")
    cm_small = await _cm(True, 0.1, "cm_small")
    res["tuning.confidence_margins_enabled"] = (
        cm_off is None
        and cm_big is not None and 0.0 < cm_big[1] <= 0.8 + 1e-6
        and (cm_small is None or cm_small[1] < cm_big[1])
    )
    obs["confidence_margins"] = f"off={cm_off} big_err={cm_big} small_err={cm_small}"

    # 3. optimization_interval (15 vs 60 changes coordinator update_interval & longest_sample_hours)
    _, _, c_15 = _make_setup(_base_cfg(**{const.CONF_OPTIMIZATION_INTERVAL: 15}), "oi_15")
    _, _, c_60 = _make_setup(_base_cfg(**{const.CONF_OPTIMIZATION_INTERVAL: 60}), "oi_60")
    u15 = c_15.update_interval
    u60 = c_60.update_interval
    res["tuning.optimization_interval"] = (u15 == timedelta(minutes=15) and u60 == timedelta(minutes=60))
    obs["opt_interval"] = f"i15={u15} i60={u60}"

    # 4. price_risk_lambda (0 vs 2.0 with guessed prices past published horizon changes schedule)
    async def _prl(lam: float, eid: str):
        cfg = _base_cfg(**{
            const.CONF_PRICE_RISK_LAMBDA: lam,
            const.CONF_PRICE_PRIOR_ENABLED: True,
        })
        _, _, coord = _make_setup(cfg, eid)
        coord._prices = [
            {"total": 0.5 + 0.2 * h, "starts_at": (T0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
            for h in range(6)
        ]
        for d in range(5):
            base = T0.replace(hour=0) - timedelta(days=d + 1)
            day_prices = [
                {"total": (0.2 if d % 2 == 0 else 2.5) + 0.1 * (h % 6), "starts_at": (base + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
                for h in range(24)
            ]
            coord._price_learner.fold(day_prices)
        with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
            await coord._update_current_state()
            await coord._pipeline.run_solve()
            r = coord._pipeline.hub.result
            return round(float(coord._ctx._config.price_risk_lambda), 3), round(sum(r.power_schedule), 4)

    pr0 = await _prl(0.0, "pr0")
    pr2 = await _prl(2.0, "pr2")
    res["tuning.price_risk_lambda"] = (pr0[0] == 0.0 and pr2[0] == 2.0 and pr0[1] != pr2[1])
    obs["price_risk_lambda"] = f"l0={pr0} l2={pr2}"

    # 5. price_tiles_enabled (on computes a tile and records in book; off clears book)
    from dataclasses import replace as dc_replace
    from heatpump_optimizer import solve_gate
    cfg_pt = _base_cfg(**{const.CONF_PRICE_TILES_ENABLED: True})
    _, _, c_pt = _make_setup(cfg_pt, "pt_on")
    with mock.patch.object(dt_util, "now", return_value=T0), mock.patch.object(dt_util, "utcnow", return_value=T0):
        await c_pt._update_current_state()
        await c_pt._pipeline.run_solve()
        rec = c_pt._solve_record(T0, c_pt._forecast_arrays(T0))
        solve_gate.gate_for(c_pt).asked = price_tiles.asked_under(c_pt._mode, c_pt._prices, rec.config)
        await c_pt._maybe_refresh_price_tile(rec)
        book_on = len(price_tiles.book(c_pt))
        object.__setattr__(c_pt._ctx, "_config", dc_replace(c_pt._ctx._config, price_tiles_enabled=False))
        await c_pt._maybe_refresh_price_tile(rec)
        book_off = len(price_tiles.book(c_pt))
    res["tuning.price_tiles_enabled"] = (book_on >= 1 and book_off == 0)
    obs["price_tiles"] = f"book_on={book_on} book_off={book_off}"

    return res, obs


def main() -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    res, obs = asyncio.run(_run())
    for k, v in sorted(obs.items()):
        print(f"INFO {k}: {v}")
    for k, v in sorted(res.items()):
        print(f"RESULT {k}={1 if v else 0} count")
    passed = sum(1 for v in res.values() if v)
    failed = [k for k, v in sorted(res.items()) if not v]
    print(f"RESULT h14_total={len(res)} count")
    print(f"RESULT h14_passed={passed} count")
    print(f"RESULT h14_failed={len(failed)} count")
    if failed:
        print(f"INFO failed={failed}")
    cpu = time.process_time() - t0
    thr = max(time.thread_time() - th0, 1e-9)
    print(f"RESULT thread_factor={cpu / thr:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
