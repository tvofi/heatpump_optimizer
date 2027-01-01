#!/usr/bin/env python3
"""Measure frozen monthly receipt capacity-peak loss across month-end rollover.

Metric: receipt_ledger_gap_sek = ledger["2026-01"]["lines"]["capacity"]["sek"] -
month_reports["2026-01"]["lines"]["capacity"]["sek"] after a 30-minute cycle
spanning 2026-01-31T23:45Z -> 2026-02-01T00:15Z with peak_tariff_enabled=True.

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_period_rollover_receipt.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    receipt_ledger_gap_sek=800.0 SEK (exact)
    receipt_peak_gap_kw=8.0 kW (exact)
    perturbed receipt_ledger_gap_sek=0.0 SEK (exact)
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
import importlib
import json
import sys
import tempfile
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-rollover-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

import replay  # noqa: E402
from harness import EndedTask, FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402


def _read_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _run_rollover(*, perturb_order: bool) -> dict[str, object]:
    src = json.loads((ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    entry_data = dict(src["entry"]["data"])
    entry_options = dict(src["entry"]["options"])
    entry_options.update(
        {
            "peak_tariff_enabled": True,
            "peak_tariff_price_per_kw": 100.0,
            "peak_tariff_window_minutes": 60,
            "peak_tariff_peaks_averaged": 1,
            "peak_tariff_hours": "",
            "peak_tariff_months": "",
            "peak_tariff_weekdays_only": False,
            "optimization_interval": 30,
            "house_power_entity": "sensor.house_power",
        }
    )

    worker = replay.InProcessWorker()
    orig_ensure = cm._ensure_worker
    cm._ensure_worker = lambda: worker

    class RestoringHass(FakeHass):
        def __init__(self) -> None:
            super().__init__()
            self.restores: list = []

        def async_create_task(self, coro, name=None, eager_start=None):
            if getattr(coro, "__name__", "") != "restore_session":
                return super().async_create_task(coro)
            self.restores.append(coro)
            return EndedTask()

    hass = RestoringHass()
    entry = FakeEntry(data=entry_data, options=entry_options)

    async def forecasts(_call):
        now = dt_util.now()
        return {
            "weather.weather": {
                "forecast": [
                    {
                        "datetime": (dt_util.as_utc(now) + timedelta(hours=h)).isoformat(),
                        "temperature": 0.0,
                        "wind_speed": 2.0,
                        "precipitation": 0.0,
                        "condition": "cloudy",
                    }
                    for h in range(48)
                ]
            }
        }

    hass.services.async_register("weather", "get_forecasts", forecasts)

    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    while hass.restores:
        asyncio.run(hass.restores.pop(0))

    async def no_solar() -> None:
        coord._open_meteo = None

    coord._fetch_solar_forecast = no_solar

    call_order: list[tuple[str, str]] = []
    orig_roll = coord._roll_month
    orig_track = coord._track_realised_peak
    orig_record = coord._record_accuracy

    def spy_roll(when):
        call_order.append((dt_util.now().isoformat(), "_roll_month"))
        return orig_roll(when)

    def spy_track():
        call_order.append((dt_util.now().isoformat(), "_track_realised_peak"))
        return orig_track()

    def spy_record():
        if perturb_order:
            spy_track()
        return orig_record()

    coord._roll_month = spy_roll
    coord._track_realised_peak = spy_track
    coord._record_accuracy = spy_record

    entities: list = []
    for platform in integration.PLATFORM_LIST:
        module = importlib.import_module(f"heatpump_optimizer.{str(platform)}")
        asyncio.run(module.async_setup_entry(hass, entry, entities.extend))

    try:
        t = datetime(2026, 1, 31, 22, 15, tzinfo=timezone.utc)
        end = datetime(2026, 2, 1, 1, 15, tzinfo=timezone.utc)
        while t < end:
            dt_util.freeze(t)
            if t.month == 1 and t.hour == 23:
                power_kw = 10.0
            elif t.month == 1:
                power_kw = 2.0
            else:
                power_kw = 1.0
            hass.states.set("sensor.indoor_temp", FakeState("21.0", last_updated=t, last_reported=t))
            hass.states.set("sensor.outdoor_temp", FakeState("0.0", last_updated=t, last_reported=t))
            hass.states.set("sensor.dhw_temp", FakeState("52.0", last_updated=t, last_reported=t))
            hass.states.set(
                "sensor.heat_pump_power",
                FakeState(str(power_kw), last_updated=t, last_reported=t, attributes={"unit_of_measurement": "kW"}),
            )
            hass.states.set(
                "sensor.house_power",
                FakeState(str(power_kw), last_updated=t, last_reported=t, attributes={"unit_of_measurement": "kW"}),
            )
            hass.states.set("select.heat_pump_mode", FakeState("auto", last_updated=t, last_reported=t))
            hass.states.set(
                "weather.weather",
                FakeState("cloudy", last_updated=t, last_reported=t, attributes={"temperature": 0.0, "wind_speed": 2.0}),
            )
            day0 = t.replace(hour=0, minute=0, second=0, microsecond=0)
            raw_today = [{"startsAt": (day0 + timedelta(hours=h)).isoformat(), "total": 1.0, "level": "NORMAL"} for h in range(24)]
            raw_tom = [{"startsAt": (day0 + timedelta(days=1, hours=h)).isoformat(), "total": 1.0, "level": "NORMAL"} for h in range(24)]
            hass.states.set(
                "sensor.price",
                FakeState(
                    "1.0",
                    last_updated=t,
                    last_reported=t,
                    attributes={"raw_today": raw_today, "raw_tomorrow": raw_tom, "unit_of_measurement": "SEK/kWh"},
                ),
            )
            coord.data = asyncio.run(coord._async_update_data())
            t += timedelta(minutes=30)
    finally:
        dt_util.freeze(None)
        cm._ensure_worker = orig_ensure

    ledger_cap = float(coord._ledger.months["2026-01"]["lines"]["capacity"]["sek"])
    report = coord._month_reports["2026-01"]
    report_cap = float(report["lines"]["capacity"]["sek"])
    report_pk = float(report.get("capacity_peak_kw", 0.0))
    closed_pk = float(coord._peak_tracker.closed_peaks[0]) if coord._peak_tracker.closed_peaks else 0.0

    receipt_sensor_cap = None
    contract_sensor_cap = None
    for ent in entities:
        attrs = getattr(ent, "extra_state_attributes", None) or {}
        if type(ent).__name__ == "MonthlySavingsSensor" and attrs.get("receipts"):
            receipt_sensor_cap = float(attrs["receipts"][0]["lines"]["capacity"]["sek"])
        if type(ent).__name__ == "ContractComparisonSensor" and attrs.get("monthly_report"):
            contract_sensor_cap = float(attrs["monthly_report"]["lines"]["capacity"]["sek"])

    cross_order = [fn for ts, fn in call_order if ts == "2026-02-01T00:15:00+00:00"]
    return {
        "ledger_cap_sek": ledger_cap,
        "report_cap_sek": report_cap,
        "gap_sek": ledger_cap - report_cap,
        "closed_pk_kw": closed_pk,
        "report_pk_kw": report_pk,
        "gap_kw": closed_pk - report_pk,
        "receipt_sensor_cap_sek": receipt_sensor_cap,
        "contract_sensor_cap_sek": contract_sensor_cap,
        "cross_order": cross_order,
    }


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()
    base = _run_rollover(perturb_order=False)
    pert = _run_rollover(perturb_order=True)
    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"# baseline_cross_order={base['cross_order']}")
    print(f"# perturbed_cross_order={pert['cross_order']}")
    print(f"RESULT ledger_2026_01_capacity_sek={base['ledger_cap_sek']:.1f} SEK")
    print(f"RESULT report_2026_01_capacity_sek={base['report_cap_sek']:.1f} SEK")
    print(f"RESULT receipt_ledger_gap_sek={base['gap_sek']:.1f} SEK")
    print(f"RESULT receipt_peak_gap_kw={base['gap_kw']:.1f} kW")
    print(f"RESULT monthly_savings_receipt_capacity_sek={base['receipt_sensor_cap_sek']:.1f} SEK")
    print(f"RESULT contract_comparison_receipt_capacity_sek={base['contract_sensor_cap_sek']:.1f} SEK")
    print(f"RESULT perturbed_receipt_ledger_gap_sek={pert['gap_sek']:.1f} SEK")
    print(f"RESULT perturbed_receipt_peak_gap_kw={pert['gap_kw']:.1f} kW")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (base["gap_sek"] > 0 and pert["gap_sek"] == 0.0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
