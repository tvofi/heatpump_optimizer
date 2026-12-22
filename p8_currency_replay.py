#!/usr/bin/env python3
"""P8 currency-precedence replay detector on the nightly replay fixture.

Metric: count of published monetary entities/attributes carrying the HA instance
currency (SEK) when the price feed declares EUR/kWh (bugclasses.json P8 detector_idea),
plus scenario_savings / narrative currency consistency.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s3/p8_currency_replay.py
Perturbation: --arm eur-feed sets price feed unit_of_measurement="EUR/kWh" on a SEK
HA instance (expected mismatch_count==0 if fixed; >0 if P8 regresses). --arm sek-feed
sets SEK/kWh on SEK instance (null control, expected 0). --arm plant-bad simulates
divergence on one money sensor unit to verify the detector fires (>0).
Expected on baseline 3b7bae2f98: eur_feed_mismatch_count=0 (or >0 if a surface leaks).
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import contextlib
import io
import json
import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return resource.getrusage(resource.RUSAGE_SELF).ru_nswap


def run_arm(arm: str) -> tuple[int, int, int, list[str]]:
    from harness import FakeEntry, FakeHass, FakeState
    import heatpump_optimizer as integration
    from heatpump_optimizer import coordinator as cm
    from heatpump_optimizer import currency as cur_mod
    from heatpump_optimizer import scenario_offer
    import importlib
    import replay as rp
    from homeassistant.util import dt as dt_util

    src = json.loads((ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    entry_data = dict(src["entry"]["data"])
    entry_options = dict(src["entry"]["options"])
    feed_cur = "EUR" if arm in ("eur-feed", "plant-bad") else "SEK"
    inst_cur = "SEK"
    entry_options["optimization_interval"] = 30
    start = datetime.fromisoformat(src["window"]["start"])
    price_entity = entry_data["price_entity"]

    hass = FakeHass()
    hass.config.currency = inst_cur
    # Seed valid states at start
    rec = rp.Recording(src["states"])
    dt_util.freeze(dt_util.as_utc(start))
    for eid in src["inputs"]:
        row = rec.at(eid, dt_util.as_utc(start))
        if row is None:
            continue
        updated, state, attrs, reported = row
        attrs = dict(attrs or {})
        if eid == price_entity:
            attrs["unit_of_measurement"] = f"{feed_cur}/kWh"
        hass.states.set(
            eid,
            FakeState(state, last_updated=updated, last_reported=updated, attributes=attrs),
        )

    entry = FakeEntry(data=entry_data, options=entry_options)
    worker = rp.InProcessWorker()
    orig_ensure = cm._ensure_worker
    cm._ensure_worker = lambda: worker
    orig_fig = cur_mod.figure_currency
    orig_cm_fig = cm.figure_currency
    orig_so_fig = scenario_offer.figure_currency
    if arm == "plant-bad":
        cur_mod.figure_currency = lambda _h, _e=None, _a=None: inst_cur
        cm.figure_currency = lambda _h, _e=None, _a=None: inst_cur
        scenario_offer.figure_currency = lambda _h, _e=None, _a=None: inst_cur

    weather_id = entry_data.get("weather_entity")
    if weather_id:
        async def _forecasts(_call):
            rows = rec.after(weather_id, dt_util.as_utc(start))
            if not rows:
                return {}
            out = []
            for h in range(48):
                t = dt_util.as_utc(start) + timedelta(hours=h)
                row = next((r for r in reversed(rows) if r[0] <= t), rows[0])
                attrs = row[2] or {}
                out.append({"datetime": t.isoformat(), "temperature": attrs.get("temperature", 0.0),
                            "wind_speed": attrs.get("wind_speed", 0.0),
                            "precipitation": attrs.get("precipitation", 0.0), "condition": row[1]})
            return {weather_id: {"forecast": out}}
        hass.services.async_register("weather", "get_forecasts", _forecasts)

    try:
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord

        async def _no_solar():
            coord._open_meteo = None

        coord._fetch_solar_forecast = _no_solar
        entities = []
        for platform in integration.PLATFORM_LIST:
            mod = importlib.import_module(f"heatpump_optimizer.{str(platform)}")
            asyncio.run(mod.async_setup_entry(hass, entry, entities.extend))

        with contextlib.redirect_stdout(io.StringIO()):
            data = asyncio.run(coord._async_update_data())
        coord.data = data
        coord.last_update_success = True
        records = rp.sweep(entities, data.get("current_action") or {}, [], dt_util.as_utc(start))

        # Check all monetary sensors/units AND scenario_offer currency helper
        money_checked = 0
        mismatches: list[str] = []
        for r in records:
            unit = r.get("unit")
            dc = str(r.get("device_class") or "")
            if dc == "monetary" or (isinstance(unit, str) and (inst_cur in unit or feed_cur in unit)):
                money_checked += 1
                if isinstance(unit, str) and feed_cur != inst_cur and inst_cur in unit and feed_cur not in unit:
                    mismatches.append(f"{r['entity_id']}: unit={unit!r} (expected {feed_cur})")
            attrs = r.get("attributes") or {}
            if isinstance(attrs, dict) and "currency" in attrs:
                money_checked += 1
                if attrs["currency"] != feed_cur:
                    mismatches.append(f"{r['entity_id']}.currency={attrs['currency']!r} (expected {feed_cur})")

        # Also check scenario_offer validation helper (in W)
        sc_cur = scenario_offer.figure_currency(hass, price_entity)
        sc_checked = 1
        if sc_cur != feed_cur:
            mismatches.append(f"scenario_offer.figure_currency={sc_cur!r} (expected {feed_cur})")

        return len(mismatches), money_checked, sc_checked, mismatches
    finally:
        dt_util.freeze(None)
        cm._ensure_worker = orig_ensure
        cur_mod.figure_currency = orig_fig
        cm.figure_currency = orig_cm_fig
        scenario_offer.figure_currency = orig_so_fig


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", choices=("all", "eur-feed", "sek-feed", "plant-bad"), default="all")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    arms = ("eur-feed", "sek-feed", "plant-bad") if args.arm == "all" else (args.arm,)
    for arm in arms:
        mm, checked, sc_chk, details = run_arm(arm)
        key = arm.replace("-", "_")
        print(f"RESULT {key}_mismatch_count={mm} count")
        print(f"RESULT {key}_surfaces_checked={checked + sc_chk} count")
        if details:
            print(f"# mismatches[{arm}]: {details[:8]}")

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
