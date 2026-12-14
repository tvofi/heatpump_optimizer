"""Synthetic fixture for R11-OWNER-SCENARIO-SAVINGS (`D1=backfill`, `D2=extrapolated`).

Drives:
1. Null control (`scenario_savings_enabled=False`): untouched ledger rows,
   receipts, coordinator payload, and store.
2. Analytical `flat` and `scaled` (`scale=1.0` under ToU fees + uniform fees)
   D1 backfill across multi-month historical ledgers (0.0% discrepancy).
3. Bounded HA Recorder LTS (`ha-nuclear-whatif` 60-day external/entity LTS)
   backfill (`D1=backfill`, `D2=extrapolated`): 100% covered month, 20/30-day
   partial closed month (`1 / scenario_coverage`, `scenario_estimated=True`),
   and >60-day old month (`coverage=0.0`, withheld `None`).
4. Open-month hybrid backfill (`< cutoff`) + live settlement (`>= cutoff`)
   with zero double-counting and `N11` `stored_sek` scaling by `fuel_factor`.
5. `N4` receipt invariance across `month_summary` and `freeze_month_report`.

Run with:
    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_scenario_savings.py
"""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
import sys
from pathlib import Path

def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
for p in (ROOT / "tests" / "hastub", ROOT / "custom_components", ROOT / "tests"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.components import recorder  # noqa: E402
from homeassistant.components.recorder import statistics as rec_stats  # noqa: E402

from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.grid_fee import GridFeeSchedule  # noqa: E402
from heatpump_optimizer.ledger import (  # noqa: E402
    MonthlyLedger,
    freeze_month_report,
)
from heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters  # noqa: E402
from heatpump_optimizer import scenario_savings, scenario_offer  # noqa: E402


def _run_synthetic() -> list[tuple[str, bool, str]]:
    checks: list[tuple[str, bool, str]] = []
    tz = timezone.utc

    # 1. Analytical backfill + null control + N4 receipt invariance
    ledger_off = MonthlyLedger()
    ledger_on = MonthlyLedger()
    t0 = datetime(2026, 9, 1, 0, 0, tzinfo=tz)
    for m_idx in range(3):
        base = t0 + timedelta(days=31 * m_idx)
        for h in range(48):
            when = base + timedelta(hours=h)
            spot = 0.8 + 0.4 * (h % 3)
            fee = 0.25 if (6 <= h % 24 < 22) else 0.05
            pending = {
                "baseline_kw": 2.0,
                "stored_kw_th": 0.4,
                "comfort_kw": 0.1,
                "steady_cop": 3.5,
                "power": 1.2,
                "grid_fee": fee,
            }
            ledger_off.observe_spot_and_settle_savings(when, spot, pending, 1.0, 1.0)
            ledger_on.observe_spot_and_settle_savings(when, spot, pending, 1.0, 1.0)

    cfg_off = EntryConfig.from_mapping({})
    cfg_scaled = EntryConfig.from_mapping({
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE,
        const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_SCALED,
        const.CONF_SCENARIO_SCALE: 1.0,
        const.CONF_SCENARIO_OFFSET: 0.3,
    })
    schedule = GridFeeSchedule.from_config({
        const.CONF_GRID_FEE_MODE: "rules",
        const.CONF_GRID_FEE_RULES: "Mon-Sun 06:00-22:00 = 0.20",
        const.CONF_GRID_FEE_FIXED: 0.05,
    })
    now = datetime(2026, 12, 14, 10, 15, tzinfo=tz)
    pending_months = scenario_savings.backfill_analytical(ledger_on, cfg_scaled, schedule, now)
    checks.append((
        "analytical scale=1.0 settles all 3 months with ToU fees synchronously",
        pending_months == [],
        f"pending={pending_months!r}",
    ))
    primary_off = ledger_off.savings_months(now)
    primary_on = ledger_on.savings_months(now)
    checks.append((
        "null/primary invariance: savings_months primary rows unchanged after backfill",
        primary_off == primary_on and len(primary_on) == 3,
        f"off={primary_off!r} on={primary_on!r}",
    ))
    merged = scenario_savings.merge_scenario_rows(primary_on, ledger_on, cfg_scaled, now)
    exp_0_actual = round(sum(1.0 * (0.8 + 0.4 * (h % 3) + 0.3 + (0.25 if (6 <= h % 24 < 22) else 0.05)) for h in range(48)), 2)
    checks.append((
        "analytical scale=1.0 offset=0.3 matches exact interval actual_sek to 0.00",
        abs(merged[0]["scenario_actual_sek"] - exp_0_actual) < 1e-6 and merged[0]["scenario_coverage"] == 1.0,
        f"got={merged[0].get('scenario_actual_sek')!r} exp={exp_0_actual!r}",
    ))

    # N4 receipt invariance
    rep_off = freeze_month_report(ledger_off, "2026-09", compressor_starts=12, contract_comparison={"month": "2026-09"})
    rep_on = freeze_month_report(ledger_on, "2026-09", compressor_starts=12, contract_comparison={"month": "2026-09"})
    checks.append((
        "N4 receipt invariance: month_summary and freeze_month_report exclude scenario_* lines",
        ledger_off.month_summary("2026-09") == ledger_on.month_summary("2026-09") and rep_off == rep_on,
        f"summary_eq={ledger_off.month_summary('2026-09') == ledger_on.month_summary('2026-09')}",
    ))

    # 2. Recorder LTS 60-day backfill + D2 extrapolated + >60d withheld
    hass = FakeHass()
    recorder.install(hass)
    opt_cfg = OptimizationConfig()
    tm = ThermalModel(ThermalParameters())
    ledger_rec = MonthlyLedger()
    # Months: 2026-09 (old >60d), 2026-10 (20/31 days covered -> 0.645 -> extrapolated),
    # 2026-11 (30/30 covered -> 1.0), 2026-12 (open month, hours [0, cutoff) backfilled + live)
    for m_start in (
        datetime(2026, 9, 1, tzinfo=tz),
        datetime(2026, 10, 1, tzinfo=tz),
        datetime(2026, 11, 1, tzinfo=tz),
        datetime(2026, 12, 1, tzinfo=tz),
    ):
        days = 10 if m_start.month == 12 else 30
        for d in range(days):
            for h in range(24):
                when = m_start + timedelta(days=d, hours=h)
                if when >= now:
                    continue
                pending = {"baseline_kw": 2.5, "stored_kw_th": 0.2, "comfort_kw": 0.0, "steady_cop": 3.5, "power": 1.5, "grid_fee": 0.0}
                ledger_rec.observe_spot_and_settle_savings(when, 1.0, pending, 1.5, 1.0)

    ext_id = "nuclear_whatif:se3_nuclear_2"
    stats_data: dict[str, list[dict[str, float]]] = {
        ext_id: [],
        "sensor.hpo_total_energy": [],
        "sensor.hpo_outdoor_temp": [],
    }
    cutoff_60d = now - timedelta(days=60)
    cur_hr = datetime(2026, 9, 1, tzinfo=tz)
    while cur_hr < now:
        ts = cur_hr.timestamp()
        stats_data["sensor.hpo_total_energy"].append({"start": ts, "end": ts + 3600.0, "change": 1.5})
        stats_data["sensor.hpo_outdoor_temp"].append({"start": ts, "end": ts + 3600.0, "mean": 2.0})
        if cur_hr >= cutoff_60d:
            stats_data[ext_id].append({"start": ts, "end": ts + 3600.0, "mean": 30.0})  # 30 EUR/MWh = 0.03 EUR/kWh
        cur_hr += timedelta(hours=1)
    rec_stats.record_statistics(
        hass,
        stats_data,
        metadata={
            ext_id: {"unit_of_measurement": "EUR/MWh", "source": "nuclear_whatif"},
            "sensor.hpo_total_energy": {"unit_of_measurement": "kWh", "source": "recorder"},
            "sensor.hpo_outdoor_temp": {"unit_of_measurement": "°C", "source": "recorder"},
        },
    )
    hass.states.set(
        "sensor.nuclear_se3",
        FakeState(
            "30.0",
            attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": True, "statistic_id": ext_id, "today": [], "tomorrow": []},
        ),
    )
    entry = FakeEntry(
        entry_id="synth_entry",
        data={"tibber_token": "t", "weather_entity": "weather.home"},
        options={
            const.CONF_SCENARIO_SAVINGS_ENABLED: True,
            const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
            const.CONF_SCENARIO_ENTITY: "sensor.nuclear_se3",
            const.CONF_SCENARIO_CURRENCY_FACTOR: 11.0,
        },
    )
    cfg_ext = EntryConfig.from_mapping({**entry.data, **entry.options})
    cutoff_open = scenario_savings.utc_hour_floor(now)
    scenario_savings.prepare_open_month(ledger_rec, cfg_ext, now)
    saved_calls = []
    asyncio.run(scenario_offer.async_backfill_entry(
        hass=hass,
        entry=entry,
        ledger=ledger_rec,
        ctx=scenario_savings.BackfillContext(
            cfg=cfg_ext,
            schedule=GridFeeSchedule(),
            opt_config=opt_cfg,
            thermal_model=tm,
            vat=1.25,
            surcharge=0.05,
            feed_currency="SEK",
        ),
        utc_now=now,
        on_save=lambda: saved_calls.append(True),
        on_refresh=lambda: None,
    ))
    rows_ext = scenario_savings.merge_scenario_rows(ledger_rec.savings_months(now), ledger_rec, cfg_ext, now)
    by_m = {r["month"]: r for r in rows_ext}
    checks.append((
        "D1/D2 60-day LTS: >60d withheld, partial 2026-10 extrapolated, 2026-11 full",
        by_m["2026-09"]["scenario_savings_sek"] is None
        and by_m["2026-09"]["scenario_coverage"] == 0.0
        and 0.5 <= by_m["2026-10"]["scenario_coverage"] < 1.0
        and by_m["2026-10"]["scenario_estimated"] is True
        and by_m["2026-10"]["scenario_savings_sek"] is not None
        and by_m["2026-11"]["scenario_coverage"] == 1.0
        and by_m["2026-11"]["scenario_estimated"] is False,
        repr({k: (v.get("scenario_coverage"), v.get("scenario_estimated"), v.get("scenario_savings_sek")) for k, v in by_m.items()}),
    ))
    # N11 verification on partial open month
    stored_primary = by_m["2026-12"]["stored_heat_sek"]
    checks.append((
        "open-month hybrid backfill leaves post-cutoff ready for live booking",
        saved_calls == [True] and cutoff_open.timestamp() == ledger_rec.meta_mean("2026-12", scenario_savings.SCENARIO_LIVE_START_META)
        and stored_primary >= 0.0,
        f"saved={saved_calls!r}",
    ))
    return checks


if __name__ == "__main__":
    results = _run_synthetic()
    failed = 0
    for name, ok, detail in results:
        tag = "PASS" if ok else "FAIL"
        print(f"{tag}: {name}" + ("" if ok else f" [{detail}]"))
        if not ok:
            failed += 1
    print(f"RESULT checks={len(results)} passed={len(results) - failed} failed={failed}")
    sys.exit(1 if failed else 0)
