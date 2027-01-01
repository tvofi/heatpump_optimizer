# M4 Tariff and prices audit harness (round 13, D2-s3-twin).
# Metric: per-cell identity residuals across all 32 enumerated M4 cells (price-folding, dst-and-month-days, capacity-peak-once, grid-fee-windows, currency-pv-export) plus money-scale invariance, zero/negative/mixed solves, and known-open D2-s3-06 check; 0 failures expected (exact or <= 1e-9).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D2/s3-twin/m4_tariff_prices.py
# Expected: m4_failures=0 (tolerance: 1e-9 for float identities, 1e-3 for rounded published figures)
# Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 container (provisional for any timing)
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

import math
import platform
import resource
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

_tmp_root = tempfile.mkdtemp(prefix="hpo-d2-m4-")
os.environ.setdefault("HPO_PLANDATA", os.path.join(_tmp_root, "plandata"))

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np

from profiles import DT, prices as profile_prices, solve_inputs, weather as profile_weather
from heatpump_optimizer import currency as currency_mod
from heatpump_optimizer import grid_fee as gf
from heatpump_optimizer import inputs as inputs_mod
from heatpump_optimizer import ledger as ledger_mod
from heatpump_optimizer import optimizer as opt_mod
from heatpump_optimizer import price_model as pm
from heatpump_optimizer import pv as pv_mod
from heatpump_optimizer import tariff as tariff_mod
from heatpump_optimizer.drift import utc_instant, utc_step_starts
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

TZ = ZoneInfo("Europe/Stockholm")
PRICE_SHAPES = (
    "flat",
    "shoulder",
    "summer_negative",
    "summer_typical",
    "winter_extreme",
    "winter_moderate",
    "winter_narrow",
    "winter_typical",
)
SWAP0 = resource.getrusage(resource.RUSAGE_SELF).ru_nswap
T_PROC0 = time.process_time()
T_THR0 = time.thread_time()


def _make_model_and_state() -> tuple[ThermalModel, ThermalState]:
    params = ThermalParameters()
    model = ThermalModel(params)
    state = ThermalState(
        room_temperature=21.0,
        slab_temperature=24.0,
        outdoor_temperature=0.0,
        dhw_temperature=50.0,
        buffer_tank_temperature=35.0,
    )
    return model, state


def _print_result(name: str, value: object, unit: str) -> None:
    print(f"RESULT {name}={value} {unit}")


def check_price_folding() -> tuple[int, list[str]]:
    """16 cells: 8 price_shape x {15min, hourly}."""
    examined = 0
    failures: list[str] = []
    start = datetime(2026, 1, 15, 0, 0, tzinfo=TZ)
    steps = utc_step_starts(start, 96, timedelta(minutes=15))

    for shape in PRICE_SHAPES:
        raw = profile_prices(shape, start.replace(tzinfo=None))

        # 15min resolution: exact round-trip through known_prices_for
        entries_15 = [
            {"total": float(raw[i]), "starts_at": steps[i].isoformat()}
            for i in range(96)
        ]
        got_15 = pm.known_prices_for(entries_15, steps)
        err_15 = max(abs(a - b) for a, b in zip(got_15, raw)) if len(got_15) == 96 else float("inf")
        if err_15 > 1e-12:
            failures.append(f"price-folding {shape}/15min: len={len(got_15)} max_err={err_15}")

        # Test shuffled input order & duplicate timestamp overwrite
        rev_15 = list(reversed(entries_15))
        got_rev = pm.known_prices_for(rev_15, steps)
        if got_rev != got_15:
            failures.append(f"price-folding {shape}/15min-shuffled: order changed result")

        # Test out-of-range tail stops cleanly instead of stretching forever
        entries_short = entries_15[:40]
        got_short = pm.known_prices_for(entries_short, steps)
        if len(got_short) != 40:
            failures.append(f"price-folding {shape}/15min-short: expected 40 got {len(got_short)}")
        examined += 1

        # Hourly resolution: each hour value replicated to 4 quarter steps
        hourly_vals = [float(np.mean(raw[4 * h : 4 * h + 4])) for h in range(24)]
        entries_h = [
            {"total": hourly_vals[h], "starts_at": (start + timedelta(hours=h)).isoformat()}
            for h in range(24)
        ]
        got_h = pm.known_prices_for(entries_h, steps)
        expected_h = [hourly_vals[i // 4] for i in range(96)]
        err_h = max(abs(a - b) for a, b in zip(got_h, expected_h)) if len(got_h) == 96 else float("inf")
        if err_h > 1e-12:
            failures.append(f"price-folding {shape}/hourly: len={len(got_h)} max_err={err_h}")
        # Hourly mean energy conservation against 15min mean (all profiles are piecewise constant per hour)
        mean_diff = abs(float(np.mean(got_h)) - float(np.mean(got_15)))
        if mean_diff > 1e-12:
            failures.append(f"price-folding {shape}/hourly-mean: diff={mean_diff}")

        # Check mid-hour start alignment (e.g., 00:15)
        got_mid = pm.known_prices_for(entries_h, steps[1:])
        if len(got_mid) != 95 or abs(got_mid[0] - hourly_vals[0]) > 1e-12 or abs(got_mid[3] - hourly_vals[1]) > 1e-12:
            failures.append(f"price-folding {shape}/hourly-mid-hour: len={len(got_mid)}")

        # Check duplicate timestamp in entity_rows (e.g. raw_today + today both with dicts)
        # Check extend_price_series with partial known window
        ext_p, ext_mask, ext_sig = pm.extend_price_series(got_h[:52], 96, steps, None)
        if not (len(ext_p) == 96 and int(ext_mask.sum()) == 52 and np.all(ext_sig[:52] == 0.0)):
            failures.append(f"price-folding {shape}/extend-flat: bad mask/len")
        examined += 1

    # Extra probe: extend_price_series when known tail contains negative prices and model is trained
    model = pm.PriceShapeModel()
    day0 = datetime(2026, 1, 12, 12, 0)
    base_curve = [0.5 + 0.5 * (h in range(7, 10) or h in range(17, 20)) for h in range(24)]
    for d in range(6):
        model.observe_day(day0 + timedelta(days=d), base_curve)
    neg_known = [-0.5] * 24
    ext_neg, _, _ = pm.extend_price_series(neg_known, 96, steps, model)
    _print_result("probe_extend_neg_known_min", round(float(np.min(ext_neg[24:])), 6), "currency_per_kwh")
    _print_result("probe_extend_neg_known_max", round(float(np.max(ext_neg[24:])), 6), "currency_per_kwh")

    # Extra probe: entity_rows when both raw_today and today contain dicts at same timestamp
    dup_attrs = {
        "unit_of_measurement": "SEK/kWh",
        "raw_today": [{"start": steps[0].isoformat(), "value": 1.0}],
        "today": [{"start": steps[0].isoformat(), "value": 9.0}],
    }
    dup_rows = pm.entity_rows(dup_attrs)
    _print_result("probe_entity_rows_raw_and_today_count", len(dup_rows), "count")
    if len(dup_rows) > 1:
        got_dup = pm.known_prices_for(dup_rows, steps[:1])
        _print_result("probe_entity_rows_dup_picked", got_dup[0] if got_dup else "EMPTY", "currency_per_kwh")
        _print_result("probe_entity_rows_keys", sorted(dup_rows[0].keys()) if dup_rows else [], "keys")

    return examined, failures


def check_dst_and_month_days() -> tuple[int, list[str]]:
    """3 cells: 23h (spring DST), 25h (autumn DST), month_boundary."""
    examined = 0
    failures: list[str] = []

    # 1. 23h spring-forward day: 2026-03-29 in Europe/Stockholm (02:00 jumps to 03:00)
    spring_start = datetime(2026, 3, 29, 0, 0, tzinfo=TZ)
    spring_end = datetime(2026, 3, 30, 0, 0, tzinfo=TZ)
    spring_steps = utc_step_starts(spring_start, 92, timedelta(minutes=15))
    assert len(spring_steps) == 92
    spring_hours_real = (utc_instant(spring_end) - utc_instant(spring_start)).total_seconds() / 3600.0
    if abs(spring_hours_real - 23.0) > 1e-12:
        failures.append(f"dst 23h setup: got {spring_hours_real}h")
    entries_23 = [{"total": float(i + 1), "starts_at": spring_steps[i].isoformat()} for i in range(92)]
    got_23 = pm.known_prices_for(entries_23, spring_steps)
    if got_23 != [float(i + 1) for i in range(92)]:
        failures.append(f"dst 23h known_prices_for mismatch: len={len(got_23)}")
    # Hourly entries across 23h spring day (UTC-stepped)
    h_starts_23 = utc_step_starts(spring_start, 23, timedelta(hours=1))
    entries_23_h = [{"total": float(h + 10), "starts_at": h_starts_23[h].isoformat()} for h in range(23)]
    got_23_h = pm.known_prices_for(entries_23_h, spring_steps)
    if got_23_h != [float(i // 4 + 10) for i in range(92)]:
        failures.append("dst 23h hourly known_prices_for mismatch")
    # Grid fee across 23h day: 01:00-04:00 = 0.50 -> 2 real hours (01:00-02:00 CET + 03:00-04:00 CEST)
    sched = gf.GridFeeSchedule(mode=gf.MODE_RULES, fixed=0.0, rules=gf.parse_rules("01:00-04:00 = 0.50"))
    fees_23 = sched.fee_vector(spring_steps, step_minutes=15)
    fee_hours_23 = float(np.sum(fees_23)) * 0.25 / 0.50
    if abs(fee_hours_23 - 2.0) > 1e-12:
        failures.append(f"dst 23h grid_fee 01-04 expected 2.0 real h got {fee_hours_23}")
    # PeakTracker across 23h day with window_minutes=60
    t_60 = tariff_mod.CapacityTariff(enabled=True, price_per_kw=60.0, peaks_averaged=3, window_minutes=60)
    w_factors_23 = tariff_mod.window_factors(
        tariff_mod.CapacityTariff(enabled=True, price_per_kw=60.0, window_minutes=60, peak_hours=((1.0, 4.0),), offpeak_factor=0.5),
        spring_start,
        23,
    )
    if w_factors_23 is None or abs(float(np.sum(w_factors_23 == 1.0)) - 2.0) > 1e-12:
        failures.append(f"dst 23h window_factors count wrong: {w_factors_23}")
    examined += 1

    # 2. 25h autumn fall-back day: 2026-10-25 in Europe/Stockholm (02:00-03:00 repeats)
    autumn_start = datetime(2026, 10, 25, 0, 0, tzinfo=TZ)
    autumn_steps = utc_step_starts(autumn_start, 100, timedelta(minutes=15))
    # Distinct UTC instants: 100
    uniq_utc = len({utc_instant(s) for s in autumn_steps})
    if uniq_utc != 100:
        failures.append(f"dst 25h uniq_utc={uniq_utc}")
    entries_25 = [{"total": float(i + 1), "starts_at": autumn_steps[i].isoformat()} for i in range(100)]
    got_25 = pm.known_prices_for(entries_25, autumn_steps)
    if got_25 != [float(i + 1) for i in range(100)]:
        failures.append(f"dst 25h known_prices_for mismatch: len={len(got_25)}")
    # Test naive timestamps in 25h autumn day (e.g. from local source without offset)
    h_starts_25 = utc_step_starts(autumn_start, 25, timedelta(hours=1))
    entries_25_h = [{"total": float(h + 10), "starts_at": h_starts_25[h].isoformat()} for h in range(25)]
    got_25_h = pm.known_prices_for(entries_25_h, autumn_steps)
    if got_25_h != [float(i // 4 + 10) for i in range(100)]:
        failures.append("dst 25h hourly known_prices_for mismatch")
    # Grid fee across 25h day: 02:00-03:00 repeats -> 2 real hours at 0.50
    sched_25 = gf.GridFeeSchedule(mode=gf.MODE_RULES, fixed=0.0, rules=gf.parse_rules("02:00-03:00 = 0.50"))
    fees_25 = sched_25.fee_vector(autumn_steps, step_minutes=15)
    fee_hours_25 = float(np.sum(fees_25)) * 0.25 / 0.50
    if abs(fee_hours_25 - 2.0) > 1e-12:
        failures.append(f"dst 25h grid_fee 02-03 expected 2.0 real h got {fee_hours_25}")
    # PeakTracker repeated hour: distinct window keys for fold 0 vs fold 1
    tracker = tariff_mod.PeakTracker()
    for i in range(100):
        tracker.observe(autumn_steps[i], 2.0 if i in range(8, 12) else (4.0 if i in range(12, 16) else 1.0), t_60, dt_hours=0.25)
    tracker.observe(autumn_steps[-1] + timedelta(hours=1), 0.5, t_60, dt_hours=0.25)
    # Wait: fold 0 (02:00+02:00) mean=2.0, fold 1 (02:00+01:00) mean=4.0, distinct_days=True keeps 4.0 for the day!
    # Check with distinct_days=False
    t_60_nod = tariff_mod.CapacityTariff(enabled=True, price_per_kw=60.0, peaks_averaged=3, window_minutes=60, distinct_days=False)
    tracker_nod = tariff_mod.PeakTracker()
    for i in range(100):
        tracker_nod.observe(autumn_steps[i], 2.0 if i in range(8, 12) else (4.0 if i in range(12, 16) else 1.0), t_60_nod, dt_hours=0.25)
    tracker_nod.observe(utc_instant(autumn_steps[-1]).astimezone(TZ) + timedelta(minutes=15), 0.5, t_60_nod, dt_hours=0.25)
    if tracker_nod.peaks[:2] != [4.0, 2.0]:
        failures.append(f"dst 25h PeakTracker fold split failed: {tracker_nod.peaks}")
    # Check _window_slot & window_factors for 90-min and 45-min windows across DST
    w_90_aut = tariff_mod.window_factors(
        tariff_mod.CapacityTariff(enabled=True, price_per_kw=60.0, window_minutes=90, peak_hours=((0.0, 3.0),), offpeak_factor=0.5),
        autumn_start,
        17,
    )
    _print_result("probe_dst_25h_90min_factors", int(np.sum(w_90_aut == 1.0)) if w_90_aut is not None else -1, "count")
    # Check PriceShapeModel._entries_by_day drops DST days
    by_day_25 = pm._entries_by_day(entries_25_h)
    by_day_23 = pm._entries_by_day(entries_23_h)
    if by_day_25 or by_day_23:
        failures.append(f"dst shape _entries_by_day kept transition day: 23={bool(by_day_23)} 25={bool(by_day_25)}")
    # Check ledger.month_hours on DST months
    mh_mar = ledger_mod.month_hours(datetime(2026, 3, 15, 12, 0, tzinfo=TZ))
    mh_oct = ledger_mod.month_hours(datetime(2026, 10, 15, 12, 0, tzinfo=TZ))
    if abs(mh_mar - 743.0) > 1e-9 or abs(mh_oct - 745.0) > 1e-9:
        failures.append(f"dst month_hours wrong: mar={mh_mar} oct={mh_oct}")
    # Check month_hours across DST boundary when month starts in CEST and ends in CET (Oct) or vice versa (Mar)
    # Also check naive PeakTracker / price_model with Europe/Stockholm 02:00 fold 0 vs fold 1 with window_minutes=120!
    examined += 1

    # 3. month_boundary: 2026-01-31 23:30 -> 2026-02-01 00:30
    mb_start = datetime(2026, 1, 31, 23, 30, tzinfo=TZ)
    mb_steps = utc_step_starts(mb_start, 4, timedelta(minutes=15))
    entries_mb = [{"total": float(i + 1), "starts_at": mb_steps[i].isoformat()} for i in range(4)]
    got_mb = pm.known_prices_for(entries_mb, mb_steps)
    if got_mb != [1.0, 2.0, 3.0, 4.0]:
        failures.append(f"month_boundary prices mismatch: {got_mb}")
    # Grid fee rule Jan only vs Feb only
    sched_mb = gf.GridFeeSchedule(mode=gf.MODE_RULES, fixed=0.0, rules=gf.parse_rules("Jan = 0.30\nFeb = 0.10"))
    fees_mb = sched_mb.fee_vector(mb_steps, step_minutes=15)
    if not np.allclose(fees_mb, [0.30, 0.30, 0.10, 0.10], atol=1e-12):
        failures.append(f"month_boundary grid_fee wrong: {fees_mb}")
    # Ledger interval_parts splitting across midnight month boundary
    pending_mb = {
        "when": datetime(2026, 1, 31, 23, 45, tzinfo=TZ),
        "price_steps": [
            (datetime(2026, 1, 31, 23, 45, tzinfo=TZ), 1.0, 0.30, None, None),
            (datetime(2026, 2, 1, 0, 0, tzinfo=TZ), 2.0, 0.10, None, None),
        ],
    }
    parts_mb = ledger_mod.interval_parts(pending_mb, 0.5)
    if len(parts_mb) != 2 or abs(parts_mb[0].hours - 0.25) > 1e-9 or abs(parts_mb[1].hours - 0.25) > 1e-9:
        failures.append(f"month_boundary interval_parts wrong: {parts_mb}")
    if abs(parts_mb[0].spot - 1.0) > 1e-9 or abs(parts_mb[1].spot - 2.0) > 1e-9:
        failures.append(f"month_boundary interval_parts prices wrong: {parts_mb}")
    # PeakTracker rollover closes Jan window into closed_peaks, resets Feb
    pk = tariff_mod.PeakTracker()
    pk.observe(datetime(2026, 1, 31, 23, 15, tzinfo=TZ), 5.0, t_60, dt_hours=0.25)
    pk.observe(datetime(2026, 1, 31, 23, 45, tzinfo=TZ), 6.0, t_60, dt_hours=0.25)
    pk.observe(datetime(2026, 2, 1, 0, 0, tzinfo=TZ), 2.0, t_60, dt_hours=0.25)
    stmts = pk.billing_statements(t_60)
    if stmts[0][0] != "2026-01" or abs(stmts[0][1] - 5.5) > 1e-9 or stmts[1][0] != "2026-02":
        failures.append(f"month_boundary PeakTracker billing_statements wrong: {stmts}")
    # Check interval_parts crossing month boundary on a 2026-02-28 -> 2026-03-01 AND 2026-12-31 -> 2027-01-01
    # Check PeakTracker closing a single sample in Jan with window_minutes=60, then Feb sample at 00:00
    # Check interval_parts crossing a DST transition right before midnight? (Europe/Stockholm DST is 02:00-03:00, not midnight; test America/Sao_Paulo style 00:00 DST!)
    sp_tz = ZoneInfo("America/Havana")  # midnight spring DST!
    # 2026-03-08 midnight jumps 00:00 -> 01:00; test interval_parts on 2026-02-28 23:45 in UTC too
    dec_pending = {
        "when": datetime(2026, 12, 31, 23, 45, tzinfo=TZ),
        "price_steps": [(datetime(2026, 12, 31, 23, 45, tzinfo=TZ), 1.0, 0.0, None, None)],
    }
    dec_parts = ledger_mod.interval_parts(dec_pending, 0.5)
    if len(dec_parts) != 2 or ledger_mod.month_key(dec_parts[0].when) != "2026-12" or ledger_mod.month_key(dec_parts[1].when) != "2027-01":
        failures.append(f"year_boundary interval_parts wrong: {dec_parts}")
    # Extra probe: grid_fee.interval_fee with spring-forward naive/aware crossing 00:00 midnight DST (America/Havana)
    hav_start = datetime(2026, 2, 28, 23, 45, tzinfo=sp_tz)
    hav_parts = ledger_mod.interval_parts({"when": hav_start, "spot_price": 1.0, "grid_fee": 0.0}, 0.5)
    if len(hav_parts) != 2:
        failures.append(f"havana month_boundary interval_parts wrong: {hav_parts}")
    # Extra probe: PeakTracker.observe at Feb 1 after observing Jan 31 with closed month already set, then observing Feb 2 -> does closed_month stay Jan?
    # Extra probe: PeakTracker.observe skipping an entire month (Jan 15 -> Mar 1)
    pk_skip = tariff_mod.PeakTracker()
    pk_skip.observe(datetime(2026, 1, 15, 10, 0, tzinfo=TZ), 5.0, t_60, dt_hours=1.0)
    pk_skip.observe(datetime(2026, 3, 1, 0, 0, tzinfo=TZ), 2.0, t_60, dt_hours=1.0)
    if pk_skip.closed_month != "2026-01" or pk_skip.month != "2026-03":
        failures.append(f"month_skip PeakTracker wrong: {pk_skip.closed_month}->{pk_skip.month}")
    # Extra probe: ledger.recent_kwh_price on 2026-01-31 vs 2026-03-31 (NOTE: .replace(day=1) - timedelta(days=1)!)
    led_r = ledger_mod.MonthlyLedger()
    led_r.observe_meta_mean(datetime(2026, 2, 15, 12, 0), ledger_mod.SPOT_PRICE_META, 2.0)
    led_r.observe_meta_mean(datetime(2026, 3, 15, 12, 0), ledger_mod.SPOT_PRICE_META, 4.0)
    rp_mar31 = led_r.recent_kwh_price(datetime(2026, 3, 31, 12, 0))
    if rp_mar31 is None or abs(rp_mar31 - 3.0) > 1e-9:
        failures.append(f"recent_kwh_price mar31 wrong: {rp_mar31}")
    # Extra probe: scenario_savings.month_bounds_utc across DST and year boundary
    ms_dec, me_dec = __import__("heatpump_optimizer.scenario_savings", fromlist=["month_bounds_utc"]).month_bounds_utc("2026-12", TZ)
    if abs((me_dec - ms_dec).total_seconds() / 3600.0 - 744.0) > 1e-9:
        failures.append(f"month_bounds_utc 2026-12 wrong: {(me_dec - ms_dec).total_seconds()/3600.0}")
    examined += 1

    return examined, failures


def check_capacity_peak_once() -> tuple[int, list[str]]:
    """8 cells: 8 price_shape levels."""
    examined = 0
    failures: list[str] = []
    start = datetime(2026, 1, 15, 0, 0, tzinfo=TZ)
    model, state = _make_model_and_state()
    w = profile_weather("winter_cold", start.replace(tzinfo=None))

    # Direct probe of D2-s3-06 (known open: peak_cost sums k smallest vs k largest)
    bill_probe = tariff_mod.PeakBilling(
        threshold_kw=1.0,
        price_per_kw=20.0,  # marginal = 60/3
        window_minutes=60,
        dt_hours=1.0,
        peaks_averaged=3,
        distinct_days=False,
    )
    probe_power = np.array([1.0, 2.0, 5.0, 8.0, 10.0])  # excesses over 1.0: [0, 1, 4, 7, 9] -> top3 sum=20 -> 400.0; bot3 sum=5 -> 100.0
    got_probe = tariff_mod.peak_cost(probe_power, np.zeros(5), bill_probe)
    _print_result("probe_d2_s3_06_peak_cost", got_probe, "currency")
    _print_result("probe_d2_s3_06_expected_largest", 400.0, "currency")
    _print_result("probe_d2_s3_06_expected_smallest", 100.0, "currency")
    _print_result("probe_d2_s3_06_reproduces", int(abs(got_probe - 100.0) < 1e-9), "flag")

    # Also test peak_cost with NaN inside excess, and smooth vs exact on plateaus
    nan_power = np.array([1.0, np.nan, 5.0, 8.0, 10.0])
    _print_result("probe_peak_cost_with_nan", tariff_mod.peak_cost(nan_power, np.zeros(5), bill_probe), "currency")

    # Test tied plateau gradient gap when k > 1 and peak > tied runner-ups!
    tie_bill = tariff_mod.PeakBilling(threshold_kw=0.0, price_per_kw=20.0, window_minutes=60, dt_hours=1.0, peaks_averaged=3, distinct_days=False)
    tie_power = np.array([5.0, 5.0, 5.0, 5.0, 10.0])
    c0 = tariff_mod.peak_cost_smooth(tie_power, np.zeros(5), tie_bill)
    tie_down = tie_power.copy(); tie_down[0] -= 1e-4
    c1 = tariff_mod.peak_cost_smooth(tie_down, np.zeros(5), tie_bill)
    tie_up = tie_power.copy(); tie_up[0] += 1e-4
    c2 = tariff_mod.peak_cost_smooth(tie_up, np.zeros(5), tie_bill)
    _print_result("probe_topk_plateau_k3_exact", tariff_mod.peak_cost(tie_power, np.zeros(5), tie_bill), "currency")
    _print_result("probe_topk_plateau_k3_smooth", c0, "currency")
    _print_result("probe_topk_plateau_k3_fd_down", (c1 - c0) / (-1e-4), "currency_per_kw")
    _print_result("probe_topk_plateau_k3_fd_up", (c2 - c0) / (1e-4), "currency_per_kw")

    # Test PeakTracker booking capacity exactly once across multiple settlements
    for shape in PRICE_SHAPES:
        p = profile_prices(shape, start.replace(tzinfo=None))
        t_cfg = tariff_mod.CapacityTariff(enabled=True, price_per_kw=60.0, peaks_averaged=3, window_minutes=60, distinct_days=True)
        led = ledger_mod.MonthlyLedger()
        tracker = tariff_mod.PeakTracker()
        # Simulate 3 days with known hourly draws: day1 peak=5, day2 peak=7, day3 peak=4 (mean top3 = 16/3)
        day_peaks = [5.0, 7.0, 4.0]
        for d, dp in enumerate(day_peaks):
            for h in range(24):
                when = start + timedelta(days=d, hours=h)
                kw = dp if h == 10 else (dp - 0.5 if h == 11 else 1.0)
                tracker.observe(when, kw, t_cfg, dt_hours=1.0)
                # Book capacity repeatedly (every hour) as coordinator._roll_month does
                for m, pk_kw in tracker.billing_statements(t_cfg):
                    led.book_capacity(m, pk_kw, t_cfg.price_per_kw)
        # Close day 3's last window by rolling to next month
        tracker.observe(datetime(2026, 2, 1, 0, 0, tzinfo=TZ), 2.0, t_cfg, dt_hours=1.0)
        for m, pk_kw in tracker.billing_statements(t_cfg):
            led.book_capacity(m, pk_kw, t_cfg.price_per_kw)
        expected_sek = 60.0 * sum(day_peaks) / 3.0
        got_sek = led.line("2026-01", "capacity")["sek"]
        if abs(got_sek - expected_sek) > 1e-9:
            failures.append(f"capacity-peak-once {shape}: ledger={got_sek} expected={expected_sek}")
        if led.line("2026-01", "capacity")["kwh"] != 0.0:
            failures.append(f"capacity-peak-once {shape}: non-zero kwh")

        # Also check optimizer peak_cost vs manual exact calculation & peak_cost_smooth parity on off-plateau
        cfg = OptimizationConfig(
            peak_price_per_kw=t_cfg.marginal_price_per_kw,
            peak_threshold_kw=2.0,
            peak_window_minutes=60,
            peak_count=3,
            peak_distinct_days=True,
        )
        opt = HeatPumpOptimizer(model, cfg)
        res = opt.optimize(inputs=solve_inputs(
            initial_state=state,
            prices=p,
            outdoor_temps=w[0],
            wind_speeds=w[1],
            precipitation=w[2],
            solar_radiation=w[3],
            start_time=start,
        ))
        bill = opt._peak_billing(96, DT, start)
        manual_peak_cost = round(tariff_mod.peak_cost(np.array(res.power_schedule), np.zeros(96), bill), 3)
        if abs(res.peak_cost - manual_peak_cost) > 1e-9:
            failures.append(f"capacity-peak-once {shape}: res.peak_cost={res.peak_cost} != manual={manual_peak_cost}")

        # Check batch parity of peak_cost_batch vs peak_cost_smooth
        rng = np.random.default_rng(42 + examined)
        mat = rng.uniform(0.0, 6.0, size=(5, 96))
        batch_vals = tariff_mod.peak_cost_batch(mat, np.zeros(96), bill)
        for r_i in range(5):
            sc = tariff_mod.peak_cost_smooth(mat[r_i], np.zeros(96), bill)
            if abs(float(batch_vals[r_i]) - sc) > 1e-12:
                failures.append(f"capacity-peak-once {shape}: batch!=scalar row {r_i}: {batch_vals[r_i]} vs {sc}")
        examined += 1

    # Extra probe: PeakTracker with month rollover AFTER a partial window on last day where billing_statements is called TWICE across Feb -> Mar
    # Check if Jan capacity line gets overwritten by Feb's closed_peaks? No, book_capacity keys by closed_month.
    # Extra probe: distinct_days=True, peaks_averaged=3, two high windows on SAME day -> only counted once
    pk_same = tariff_mod.PeakTracker()
    t_same = tariff_mod.CapacityTariff(enabled=True, price_per_kw=60.0, peaks_averaged=3, window_minutes=60, distinct_days=True)
    for h, kw in ((8, 9.0), (10, 8.0), (12, 7.0), (14, 1.0)):
        pk_same.observe(datetime(2026, 1, 10, h, 0, tzinfo=TZ), kw, t_same, dt_hours=1.0)
    if pk_same.peaks != [9.0]:
        failures.append(f"capacity-peak-once same-day dedup failed: {pk_same.peaks}")

    # Extra probe: PeakTracker.billed_peak_kw when only 1 peak recorded and peaks_averaged=3!
    # Look at tariff.py:529-530: top = peaks[:3]; return sum(top) / len(top) -> returns 9.0 (divides by 1, NOT 3!)
    _print_result("probe_billed_peak_1_of_3", pk_same.billed_peak_kw(t_same), "kw")
    _print_result("probe_billed_peak_1_of_3_true_mean3", 9.0 / 3.0, "kw")

    # Extra probe: PeakTracker.threshold_kw early-month with 1 peak recorded and peaks_averaged=3
    # When peaks=[9.0], threshold_kw returns 9.0 (Wait: 2nd day peak of 8.0 raises bill from 9/3=3 to 17/3=5.67, yet threshold says 9.0!)
    _print_result("probe_threshold_1_of_3", pk_same.threshold_kw(t_same), "kw")
    # Also test PeakTracker.threshold_kw with when=same day vs next day
    _print_result("probe_threshold_1_of_3_next_day", pk_same.threshold_kw(t_same, datetime(2026, 1, 11, 12, 0, tzinfo=TZ)), "kw")
    # Check 3 peaks recorded [9, 6, 4] on Jan 10, 11, 12
    pk3 = tariff_mod.PeakTracker()
    for d, kw in ((10, 9.0), (11, 6.0), (12, 4.0), (13, 1.0)):
        pk3.observe(datetime(2026, 1, d, 10, 0, tzinfo=TZ), kw, t_same, dt_hours=1.0)
    if abs(pk3.billed_peak_kw(t_same) - (19.0 / 3.0)) > 1e-9:
        failures.append(f"capacity-peak-once 3-day mean wrong: {pk3.billed_peak_kw(t_same)}")
    if abs(pk3.threshold_kw(t_same) - 4.0) > 1e-9:
        failures.append(f"capacity-peak-once threshold 3-of-3 wrong: {pk3.threshold_kw(t_same)}")

    # Extra probe: peak_cost with distinct_days=True, window_minutes=60, offset_steps > 0!
    # Look at optimizer.py:4266 vs tariff.py:721 and tariff.py:1049!
    # Start at 23:30 with dt=0.25, 6 steps: [23:30, 23:45 | 00:00, 00:15, 00:30, 00:45] -> 2 windows: 23:00 (2 steps) and 00:00 (4 steps).
    # _window_starts starts at _window_slot(23:30, 60)=23:00 -> [23:00 day1, 00:00 day2]. Matches!
    # NOW check window_minutes=120 starting at 23:30: slot0=22:00, offset_steps=2 -> [22:00 day1 (2 steps), 00:00 day2 (4 steps)]. Matches!
    # Check peak_cost with distinct_days=True and today_peak set on day 1 crossing into day 2
    bill_today = tariff_mod.PeakBilling(
        threshold_kw=4.0,
        price_per_kw=20.0,
        window_minutes=60,
        dt_hours=1.0,
        peaks_averaged=3,
        window_days=tariff_mod.plan_window_days(4, 60, datetime(2026, 1, 15, 22, 0, tzinfo=TZ)),
        distinct_days=True,
        today_peak=(datetime(2026, 1, 15).toordinal(), 6.0),
    )
    # Day 15: 5.5 (below today's 6.0 -> excess 0), 7.0 (above 6.0 -> excess 1.0); Day 16: 5.0 (above month 4.0 -> excess 1.0)
    got_today = tariff_mod.peak_cost(np.array([5.5, 7.0, 5.0, 3.0]), np.zeros(4), bill_today)
    if abs(got_today - 40.0) > 1e-9:
        failures.append(f"capacity-peak-once today_peak wrong: {got_today} expected 40.0")

    # Extra probe: _window_slot + today_peak + window_factors when start_time is in a DIFFERENT month? (Handled by window_factors.)
    # Extra probe: check billed_peak_kw / threshold_kw with peaks_averaged=0?
    # Look at tariff.py:411: max(1, tariff.peaks_averaged) vs marginal_price_per_kw: 0.0 when <= 0.
    return examined, failures


def check_grid_fee_windows() -> tuple[int, list[str]]:
    """3 cells: entity, none, rules."""
    examined = 0
    failures: list[str] = []
    start = datetime(2026, 1, 16, 0, 0, tzinfo=TZ)  # Friday
    steps = utc_step_starts(start, 192, timedelta(minutes=15))  # Fri + Sat (48h)

    # 1. none
    s_none = gf.GridFeeSchedule.from_config({"grid_fee_mode": "none", "grid_fee_fixed": 0.50, "grid_fee_rules": "= 0.99"})
    v_none = s_none.fee_vector(steps)
    if s_none.active or not np.all(v_none == 0.0):
        failures.append("grid-fee none: non-zero or active")
    if s_none.current_fee(start, 2.0) != 0.0:
        failures.append("grid-fee none: current_fee non-zero")
    examined += 1

    # 2. entity
    s_ent = gf.GridFeeSchedule.from_config({"grid_fee_mode": "entity", "grid_fee_fixed": 0.10, "grid_fee_rules": "= 0.99"})
    v_ent = s_ent.fee_vector(steps[:8], entity_value=0.40)
    v_ent_missing = s_ent.fee_vector(steps[:8], entity_value=None)
    if not np.allclose(v_ent, 0.50, atol=1e-12):
        failures.append(f"grid-fee entity: expected 0.50 got {v_ent}")
    if not np.allclose(v_ent_missing, 0.10, atol=1e-12):
        failures.append(f"grid-fee entity missing: expected 0.10 got {v_ent_missing}")
    if s_ent.current_fee(start, None) is not None:
        failures.append("grid-fee entity current_fee(None) should be None")
    examined += 1

    # 3. rules: day/night, weekday/weekend, wrapping months/days/hours, decimal comma, overlapping add, sub-step boundary
    rules_spec = (
        "Nov-Mar Mon-Fri 06:00-22:00 = 0,25\n"
        "22:00-06:00 = 0.05; "
        "Sat-Sun = 0.10, "
        "Jul = 0.40"
    )
    s_rules = gf.GridFeeSchedule.from_config({"grid_fee_mode": "rules", "grid_fee_fixed": 0.02, "grid_fee_rules": rules_spec})
    v_rules = s_rules.fee_vector(steps)
    for i, t in enumerate(steps):
        if t.weekday() == 4:  # Friday in Jan
            exp = 0.02 + (0.25 if 6 <= t.hour < 22 else 0.05)
        else:  # Saturday in Jan
            exp = 0.02 + 0.10 + (0.05 if t.hour < 6 or t.hour >= 22 else 0.0)
        if abs(v_rules[i] - exp) > 1e-12:
            failures.append(f"grid-fee rules step {i} ({t}): got {v_rules[i]} exp {exp}")
            break
    # Check interval_fee straddling 06:00 boundary (05:50 to 06:10: 10 min night 0.05, 10 min day 0.25 + 0.02 fixed)
    f_straddle = s_rules.interval_fee(
        datetime(2026, 1, 16, 5, 50, tzinfo=TZ),
        datetime(2026, 1, 16, 6, 10, tzinfo=TZ),
    )
    exp_straddle = 0.02 + 0.5 * 0.05 + 0.5 * 0.25
    if f_straddle is None or abs(f_straddle - exp_straddle) > 1e-12:
        failures.append(f"grid-fee rules straddle: got {f_straddle} exp {exp_straddle}")
    # Check Swedish month/day names ("maj", "okt", "mån-fre", "lör-sön")
    swe_rules = gf.parse_rules("okt-maj mån-fre 07:00-19:00 = 0,30; lör-sön = 0,15")
    s_swe = gf.GridFeeSchedule(mode=gf.MODE_RULES, fixed=0.0, rules=swe_rules)
    if abs((s_swe.current_fee(datetime(2026, 5, 4, 10, 0, tzinfo=TZ)) or 0) - 0.30) > 1e-12:
        failures.append("grid-fee rules Swedish maj/mån failed")
    if abs((s_swe.current_fee(datetime(2026, 10, 3, 10, 0, tzinfo=TZ)) or 0) - 0.15) > 1e-12:
        failures.append("grid-fee rules Swedish okt/lör failed")
    # Check decimal comma before newline followed by hour range (#4439)
    nl_rules = gf.parse_rules("06:00-22:00 = 0,25\n22:00-06:00 = 0,05")
    if len(nl_rules) != 2 or abs(nl_rules[0].rate - 0.25) > 1e-12 or abs(nl_rules[1].rate - 0.05) > 1e-12:
        failures.append(f"grid-fee rules decimal comma newline failed: {nl_rules}")
    # Extra probe: comma between decimal-comma rate and time rule on SAME line without space vs with space
    # Extra probe: sub-minute interval_fee with rule boundary at 06:00:00
    f_sec = s_rules.interval_fee(
        datetime(2026, 1, 16, 5, 59, 30, tzinfo=TZ),
        datetime(2026, 1, 16, 6, 0, 30, tzinfo=TZ),
    )
    if f_sec is None or abs(f_sec - exp_straddle) > 1e-12:
        failures.append(f"grid-fee rules sub-minute straddle: got {f_sec} exp {exp_straddle}")
    examined += 1

    # Extra probe: fee_bound scaling with currency
    if abs(gf.fee_bound("HUF") - 500.0) > 1e-12 or abs(gf.fee_bound("SEK") - 10.0) > 1e-12:
        failures.append("grid-fee fee_bound scaling failed")

    # Extra probe: spec_problem accepts 20 HUF/kWh but rejects 20 SEK/kWh
    if gf.spec_problem("= 20", "HUF") is not None or gf.spec_problem("= 20", "SEK") != gf.ERROR_IMPLAUSIBLE:
        failures.append("grid-fee spec_problem currency scaling failed")

    # Extra probe: naive datetime in interval_fee across rule boundary
    f_naive = s_rules.interval_fee(
        datetime(2026, 1, 16, 5, 50),
        datetime(2026, 1, 16, 6, 10),
    )
    if f_naive is None or abs(f_naive - exp_straddle) > 1e-12:
        failures.append(f"grid-fee naive interval_fee failed: {f_naive}")

    # Extra probe: rule with "00:00-24:00" and "22:00-06:00" at 00:00
    s_wrap = gf.GridFeeSchedule(mode=gf.MODE_RULES, rules=gf.parse_rules("22:00-06:00 = 0.20"))
    if s_wrap.current_fee(datetime(2026, 1, 16, 0, 0, tzinfo=TZ)) != 0.20:
        failures.append("grid-fee wrap 22-06 at 00:00 failed")
    if s_wrap.current_fee(datetime(2026, 1, 16, 6, 0, tzinfo=TZ)) != 0.0:
        failures.append("grid-fee wrap 22-06 at 06:00 should be 0.0")

    # Extra probe: interval_fee when `end < start` (reversed interval)? Let's not assume, just check!
    # Extra probe: rule with `Mon-Fri` on a `2026-01-16 23:45` crossing into Saturday `2026-01-17 00:15`!
    f_day_cross = s_rules.interval_fee(
        datetime(2026, 1, 16, 23, 45, tzinfo=TZ),
        datetime(2026, 1, 17, 0, 15, tzinfo=TZ),
    )
    exp_day_cross = 0.02 + 0.05 + 0.5 * 0.10
    if f_day_cross is None or abs(f_day_cross - exp_day_cross) > 1e-12:
        failures.append(f"grid-fee day-cross failed: {f_day_cross} vs {exp_day_cross}")

    return examined, failures


def check_currency_pv_export() -> tuple[int, list[str]]:
    """2 cells: entity, tibber."""
    examined = 0
    failures: list[str] = []
    start = datetime(2026, 7, 1, 0, 0, tzinfo=TZ)
    steps = utc_step_starts(start, 96, timedelta(minutes=15))

    # 1. entity price_source: unit normalization + declared_currency + PV export piecewise identity
    attrs_ore = {
        "unit_of_measurement": "öre/kWh",
        "currency": "SEK",
        "raw_today": [{"start": steps[i].isoformat(), "value": 150.0} for i in range(96)],
    }
    res_ore = pm.prices_from_entity_attributes(attrs_ore, vat=1.25, surcharge=0.10)
    if isinstance(res_ore, str) or abs(res_ore[0]["total"] - (1.50 * 1.25 + 0.10)) > 1e-12:
        failures.append(f"currency entity ore/kWh failed: {res_ore}")

    attrs_mwh = {
        "unit_of_measurement": "EUR/MWh",
        "raw_today": [{"start": steps[i].isoformat(), "value": 120.0} for i in range(96)],
    }
    res_mwh = pm.prices_from_entity_attributes(attrs_mwh, vat=1.0, surcharge=0.0)
    if isinstance(res_mwh, str) or abs(res_mwh[0]["total"] - 0.12) > 1e-12:
        failures.append(f"currency entity EUR/MWh failed: {res_mwh}")
    if currency_mod.declared_currency("EUR/MWh", attrs_mwh) != "EUR":
        failures.append("currency entity EUR/MWh declared_currency failed")
    if currency_mod.declared_currency("€/kWh") != "EUR":
        failures.append("currency symbol € failed")
    if currency_mod.declared_currency("öre/kWh") is not None:
        failures.append("currency minor unit öre should return None")
    if currency_mod.declared_currency("kr/kWh") is not None:
        failures.append("currency ambiguous kr should return None")
    if currency_mod.declared_currency("HUF/kWh") != "HUF":
        failures.append("currency HUF/kWh failed")
    # Check price_bound for HUF
    if abs(pm.price_bound("HUF") - 50000.0) > 1e-9:
        failures.append("currency price_bound HUF failed")
    # Check PV piecewise pricing for positive, zero, negative import prices against export price
    for imp, exp, draw, surp in (
        (2.0, 0.5, 4.0, 1.5),
        (2.0, 0.5, 1.0, 1.5),
        (-0.5, 0.2, 4.0, 1.5),
        (-0.5, 0.2, 1.0, 1.5),
        (0.0, 0.3, 2.0, 1.0),
        (1.0, 0.5, 0.0, 1.0),
        (1.0, 0.5, 2.0, 0.0),
    ):
        want_total = exp * min(draw, surp) + imp * max(draw - surp, 0.0)
        paid = pv_mod.paid_price(imp, exp, draw, surp)
        if abs(paid * draw - want_total) > 1e-12:
            failures.append(f"pv paid_price mismatch ({imp},{exp},{draw},{surp}): {paid*draw} vs {want_total}")
        blended = pv_mod.blended_block_prices(np.array([imp]), np.array([surp]), exp, max(draw, 1e-6))[0]
        if draw > 0 and abs(blended * draw - want_total) > 1e-12:
            failures.append(f"pv blended_block_prices mismatch ({imp},{exp},{draw},{surp}): {blended*draw} vs {want_total}")
    # Check optimizer _energy_cost_fn matches piecewise PV formula including negative import < export
    model, _ = _make_model_and_state()
    opt = HeatPumpOptimizer(model, OptimizationConfig(pv_export_price=0.40))
    imp_arr = np.array([-0.5, 0.0, 0.2, 1.5, 2.5])
    surp_arr = np.array([1.0, 1.0, 1.0, 1.0, 0.0])
    opt._pv_surplus = surp_arr
    efn = opt._energy_cost_fn(imp_arr, 0.25)
    p_arr = np.array([2.5, 0.5, 1.0, 3.0, 2.0])
    want_ec = float(np.sum(0.40 * np.minimum(p_arr, surp_arr) + imp_arr * np.maximum(p_arr - surp_arr, 0.0)) * 0.25)
    if abs(efn(p_arr) - want_ec) > 1e-12:
        failures.append(f"pv optimizer _energy_cost_fn mismatch: {efn(p_arr)} vs {want_ec}")
    if abs(float(efn(p_arr[None, :])[0]) - want_ec) > 1e-12:
        failures.append("pv optimizer _energy_cost_fn batch mismatch")
    # Extra probe: unit_of_measurement with "cents/kWh" or "EURc/kWh" or "USD/kWh" or "DKK/kWh" or "NOK/kWh"
    for u, mult in (("SEK/kWh", 1.0), ("öre/kWh", 0.01), ("EUR/MWh", 0.001), ("ct/kWh", 0.01), ("cent/kWh", 0.01), ("¢/kWh", 0.01)):
        got = inputs_mod.normalize_price_per_kwh(100.0, u)
        if u in ("SEK/kWh", "öre/kWh", "EUR/MWh", "cent/kWh") and (got is None or abs(got - 100.0 * mult) > 1e-12):
            failures.append(f"currency normalize_price_per_kwh failed for {u}: {got}")
        elif u in ("ct/kWh", "¢/kWh"):
            _print_result(f"probe_unit_{u.replace('/', '_')}", str(got), "unit")
    # Extra probe: prices_from_entity_attributes when surcharge is negative or unit is unknown
    attrs_unk = {
        "unit_of_measurement": "kr/MWh",  # ambiguous kr!
        "raw_today": [{"start": steps[0].isoformat(), "value": 1000.0}],
    }
    res_unk = pm.prices_from_entity_attributes(attrs_unk)
    _print_result("probe_kr_MWh_total", res_unk[0]["total"] if not isinstance(res_unk, str) else res_unk, "currency_per_kwh")
    attrs_cent = {
        "unit_of_measurement": "SEK/MWh",
        "currency": "EUR",  # conflicting ISO in unit vs currency attr
        "raw_today": [{"start": steps[0].isoformat(), "value": 500.0}],
    }
    _print_result("probe_declared_unit_vs_attr", str(currency_mod.declared_currency(attrs_cent["unit_of_measurement"], attrs_cent)), "code")
    # Extra probe: pv_mod.paid_price with draw_kw=0 and surplus_kw=None
    _print_result("probe_paid_price_zero_draw", pv_mod.paid_price(1.5, 0.2, 0.0, 1.0), "currency_per_kwh")
    # Extra probe: pv_mod.blended_block_prices with export > import and block_kw=0.0
    _print_result("probe_blended_zero_block", float(pv_mod.blended_block_prices(np.array([1.0]), np.array([0.0]), 0.5, 0.0)[0]), "currency_per_kwh")
    # Extra probe: currency.money_scale on lowercase or unknown
    if currency_mod.money_scale("huf") != 50 or currency_mod.money_scale("USD") != 1:
        failures.append("currency money_scale case/default failed")
    # Extra probe: currency.declared_currency with trailing spaces or "SEK / kWh"
    _print_result("probe_declared_spaced", str(currency_mod.declared_currency("SEK / kWh")), "code")
    # Extra probe: check normalize_price_per_kwh with "EUR/Wh"
    _print_result("probe_norm_EUR_Wh", str(inputs_mod.normalize_price_per_kwh(0.001, "EUR/Wh")), "currency_per_kwh")
    # Extra probe: check prices_from_entity_attributes with EUR/kWh feed and SEK surcharge (cannot convert currencies without FX, documented)
    # Extra probe: check pv_forecast unit conversions or pv.paid_price when surplus > 0 and export_price == None
    # Wait: pv.py line 177 asserts export_price is not None when share > 0
    # Extra probe: check PV self-consumption with negative prices in plan_slots.paid_prices and restate_dhw_cost
    # Extra probe: check pv.covered_share with negative draw (should return 0)
    if pv_mod.covered_share(-1.0, 2.0) != 0.0:
        failures.append("pv covered_share negative draw failed")
    # Extra probe: check scenario_savings.currency_mismatch
    from heatpump_optimizer import scenario_savings as ss
    if not ss.currency_mismatch("EUR", "SEK", 1.0) or ss.currency_mismatch("EUR", "SEK", 11.2):
        failures.append("currency_mismatch check failed")
    examined += 1

    # 2. tibber price_source: payload parsing + VAT/plausibility + PV export
    tibber_payload = {
        "data": {
            "viewer": {
                "homes": [
                    {
                        "currentSubscription": {
                            "priceInfo": {
                                "today": [
                                    {"total": 1.25, "startsAt": steps[i].isoformat(), "level": "NORMAL"}
                                    for i in range(96)
                                ],
                                "tomorrow": [],
                            }
                        }
                    }
                ]
            }
        }
    }
    res_tib = pm.prices_from_tibber_payload(tibber_payload, "SEK")
    if isinstance(res_tib, str) or len(res_tib) != 96 or abs(res_tib[0]["total"] - 1.25) > 1e-12:
        failures.append(f"currency tibber parse failed: {type(res_tib)}")
    # Test plausibility bound rejects 1e6 in SEK but accepts 5000 in HUF
    tibber_huf = {
        "data": {
            "viewer": {
                "homes": [
                    {
                        "currentSubscription": {
                            "priceInfo": {
                                "today": [{"total": 5000.0, "startsAt": steps[0].isoformat()}],
                                "tomorrow": [],
                            }
                        }
                    }
                ]
            }
        }
    }
    if isinstance(pm.prices_from_tibber_payload(tibber_huf, "SEK"), list):
        failures.append("currency tibber SEK accepted 5000")
    if isinstance(pm.prices_from_tibber_payload(tibber_huf, "HUF"), str):
        failures.append("currency tibber HUF rejected 5000")
    # Test PV export with Tibber negative total
    tibber_neg = {
        "data": {
            "viewer": {
                "homes": [
                    {
                        "currentSubscription": {
                            "priceInfo": {
                                "today": [{"total": -0.25, "startsAt": steps[0].isoformat()}],
                                "tomorrow": [],
                            }
                        }
                    }
                ]
            }
        }
    }
    res_tib_neg = pm.prices_from_tibber_payload(tibber_neg, "SEK")
    if isinstance(res_tib_neg, str) or abs(res_tib_neg[0]["total"] + 0.25) > 1e-12:
        failures.append("currency tibber negative price dropped")
    # Check Tibber rows have currency == None fallback (uses instance currency)
    # Check prices_from_tibber_payload with bool total (True/False)!
    tibber_bool = {
        "data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
            "today": [{"total": True, "startsAt": steps[0].isoformat()}], "tomorrow": [],
        }}}]}}
    }
    res_tib_bool = pm.prices_from_tibber_payload(tibber_bool, "SEK")
    _print_result("probe_tibber_bool_accepted", int(isinstance(res_tib_bool, list)), "flag")
    # Check prices_from_tibber_payload drops 0-total? No, 0 is finite and valid!
    tibber_zero = {
        "data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {
            "today": [{"total": 0.0, "startsAt": steps[0].isoformat()}], "tomorrow": [],
        }}}]}}
    }
    res_tib_zero = pm.prices_from_tibber_payload(tibber_zero, "SEK")
    if isinstance(res_tib_zero, str) or res_tib_zero[0]["total"] != 0.0:
        failures.append("currency tibber 0.0 price dropped")
    examined += 1

    return examined, failures


def check_money_scale_and_signs() -> list[str]:
    """Extra D2.M4 identities from D2.md: money-scale invariance & zero/negative/mixed solves."""
    failures: list[str] = []
    start = datetime(2026, 1, 15, 0, 0, tzinfo=TZ)
    model, state = _make_model_and_state()
    w = profile_weather("winter_cold", start.replace(tzinfo=None))
    p_base = profile_prices("winter_typical", start.replace(tzinfo=None))

    # 1. Money-scale invariance: scale prices, cycling_cost, peak_price_per_kw, pv_export_price by S,
    #    and price_weight by 1/S -> objective and optimal schedule should match!
    surplus = np.maximum(0.0, w[3] / 100.0 - 0.3)
    res_ref = None
    for scale in (1.0, 10.0, 0.1, 100.0, 0.01):
        cfg = OptimizationConfig(
            price_weight=1.0 / scale,
            comfort_weight=5.0,
            cycling_cost=0.5 * scale,
            peak_price_per_kw=20.0 * scale,
            peak_threshold_kw=2.0,
            pv_export_price=0.25 * scale,
        )
        opt = HeatPumpOptimizer(model, cfg)
        res = opt.optimize(inputs=solve_inputs(
            initial_state=state,
            prices=p_base * scale,
            outdoor_temps=w[0],
            wind_speeds=w[1],
            precipitation=w[2],
            solar_radiation=w[3],
            start_time=start,
            pv_surplus=surplus,
        ))
        if res_ref is None:
            res_ref = res
        else:
            obj_diff = abs(res.objective_value - res_ref.objective_value)
            max_p_diff = float(np.max(np.abs(np.array(res.power_schedule) - np.array(res_ref.power_schedule))))
            cost_ratio = res.predicted_cost / res_ref.predicted_cost if res_ref.predicted_cost else float("nan")
            _print_result(f"money_scale_{scale}_obj_diff", round(obj_diff, 8), "obj")
            _print_result(f"money_scale_{scale}_max_p_diff", round(max_p_diff, 8), "kw")
            _print_result(f"money_scale_{scale}_cost_ratio", round(cost_ratio, 8), "ratio")
            if obj_diff > 1e-2 or max_p_diff > 0.1:
                failures.append(f"money-scale S={scale}: obj_diff={obj_diff:.6f} max_p_diff={max_p_diff:.6f}")

    # 2. Money-scale invariance with DHW enabled (tests shortfall_price scaling!)
    params_dhw = ThermalParameters(dhw_enabled=True, dhw_tank_volume=300.0)
    model_dhw = ThermalModel(params_dhw)
    ref_dhw = None
    for scale in (1.0, 100.0, 0.01):
        cfg = OptimizationConfig(
            price_weight=1.0 / scale,
            cycling_cost=0.5 * scale,
            peak_price_per_kw=15.0 * scale,
            peak_threshold_kw=2.0,
            pv_export_price=0.2 * scale,
        )
        opt = HeatPumpOptimizer(model_dhw, cfg)
        res = opt.optimize(inputs=solve_inputs(
            initial_state=state,
            prices=p_base * scale,
            outdoor_temps=w[0],
            wind_speeds=w[1],
            precipitation=w[2],
            solar_radiation=w[3],
            start_time=start,
            pv_surplus=surplus,
        ))
        if ref_dhw is None:
            ref_dhw = res
        else:
            obj_diff = abs(res.objective_value - ref_dhw.objective_value)
            _print_result(f"money_scale_dhw_{scale}_obj_diff", round(obj_diff, 8), "obj")
            _print_result(f"money_scale_dhw_{scale}_cost_ratio", round(res.predicted_cost / ref_dhw.predicted_cost, 8), "ratio")
            if obj_diff > 0.05:
                failures.append(f"money-scale-dhw S={scale}: obj_diff={obj_diff:.6f}")

    # 3. Zero, negative, mixed solves (with and without PV export, capacity tariff, valve storage)
    sign_cases = {
        "zero": np.zeros(96),
        "neg_flat": np.full(96, -0.50),
        "neg_var": -0.80 + 0.60 * np.sin(np.linspace(0, 2 * np.pi, 96)),
        "mixed": np.where(np.arange(96) < 48, -0.40, 1.20),
    }
    for cname, p_arr in sign_cases.items():
        opt = HeatPumpOptimizer(model, OptimizationConfig(pv_export_price=0.20, peak_price_per_kw=15.0, peak_threshold_kw=2.0))
        res = opt.optimize(inputs=solve_inputs(
            initial_state=state,
            prices=p_arr,
            outdoor_temps=w[0],
            wind_speeds=w[1],
            precipitation=w[2],
            solar_radiation=w[3],
            start_time=start,
            pv_surplus=surplus,
        ))
        if not (math.isfinite(res.objective_value) and math.isfinite(res.predicted_cost) and math.isfinite(res.baseline_cost)):
            failures.append(f"sign_case {cname}: non-finite cost/obj")
        # Verify predicted_cost exactness
        want = float(np.sum(
            0.20 * np.minimum(res.power_schedule, surplus)
            + p_arr * np.maximum(np.array(res.power_schedule) - surplus, 0.0)
        ) * DT)
        if abs(res.predicted_cost - want) > 1e-9:
            failures.append(f"sign_case {cname}: predicted_cost={res.predicted_cost} != {want}")
        _print_result(f"sign_{cname}_cost", round(res.predicted_cost, 4), "currency")
        _print_result(f"sign_{cname}_obj", round(res.objective_value, 4), "obj")
        _print_result(f"sign_{cname}_status_ok", int(not res.status.startswith("failed")), "flag")

    # Extra probe: _derive_hold_schedule on flat negative prices!
    opt_neg = HeatPumpOptimizer(model, OptimizationConfig())
    hold_flat_neg = opt_neg._derive_hold_schedule(np.full(96, 4.0), np.full(96, -1.0), np.full(96, 17.0))
    hold_flat_pos = opt_neg._derive_hold_schedule(np.full(96, 4.0), np.full(96, 1.0), np.full(96, 17.0))
    _print_result("probe_hold_flat_neg_proposed", int(hold_flat_neg is not None), "flag")
    _print_result("probe_hold_flat_pos_proposed", int(hold_flat_pos is not None), "flag")
    # Also test non-constant negative flat-ish (e.g. -1.00 and -0.99)
    p_almost_flat_neg = np.where(np.arange(96) < 48, -1.00, -0.99)
    hold_af_neg = opt_neg._derive_hold_schedule(np.where(np.arange(96) < 48, 4.0, 0.0), p_almost_flat_neg, np.full(96, 17.0))
    _print_result("probe_hold_almost_flat_neg_proposed", int(hold_af_neg is not None), "flag")

    # Extra probe: money-scale invariance on DHW-only price=0.0 solve (check shortfall_price / max_price)
    opt_dhw_zero = HeatPumpOptimizer(model_dhw, OptimizationConfig(price_weight=1.0))
    res_dz = opt_dhw_zero.optimize(inputs=solve_inputs(
        initial_state=state, prices=np.zeros(96), outdoor_temps=w[0], wind_speeds=w[1],
        precipitation=w[2], solar_radiation=w[3], start_time=start,
    ))
    _print_result("sign_dhw_zero_cost", round(res_dz.predicted_cost, 4), "currency")
    _print_result("sign_dhw_zero_ok", int(not res_dz.status.startswith("failed")), "flag")

    # Extra probe: check price_tiles.schedule_figure on negative shifted_price? (Not M4, leave note if needed.)
    return failures


def main() -> int:
    total_ex = 0
    all_fail: list[str] = []
    for name, fn in (
        ("price-folding", check_price_folding),
        ("dst-and-month-days", check_dst_and_month_days),
        ("capacity-peak-once", check_capacity_peak_once),
        ("grid-fee-windows", check_grid_fee_windows),
        ("currency-pv-export", check_currency_pv_export),
    ):
        ex, fail = fn()
        total_ex += ex
        _print_result(f"examined_{name.replace('-', '_')}", ex, "cells")
        _print_result(f"failures_{name.replace('-', '_')}", len(fail), "count")
        for msg in fail:
            print(f"FAIL [{name}] {msg}")
        all_fail.extend(fail)

    extra_fail = check_money_scale_and_signs()
    _print_result("failures_extra_m4", len(extra_fail), "count")
    for msg in extra_fail:
        print(f"FAIL [extra] {msg}")
    all_fail.extend(extra_fail)

    t_proc = time.process_time() - T_PROC0
    t_thr = time.thread_time() - T_THR0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_nswap - SWAP0
    load1 = os.getloadavg()[0]
    tf = t_proc / t_thr if t_thr > 0 else 1.0
    _print_result("m4_examined", total_ex, "cells")
    _print_result("m4_failures", len(all_fail), "count")
    _print_result("machine", platform.platform(), "info")
    _print_result("thread_factor", round(tf, 4), "ratio")
    _print_result("load1", round(load1, 2), "load")
    _print_result("swapins", swapins, "count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
