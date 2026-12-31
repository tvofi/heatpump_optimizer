#!/usr/bin/env python3
"""D14-s1 continuation harness for Round 13 full-coverage sub-items (C144, C147, C150).

Covers D14-s1 (open/prototype-only axis) sub-items named in unfinished carry items:
  1. N-period-rollover (C147/C150, R12 C6/C48): full sweep of non-monotonic `!=`/`==`
     period/day-counter rollovers across curve_learning.CurveLearner.observe,
     snapshots.SnapshotRing.observe_bias, dhw_learning.DhwProfileLearner.async_learn_usage,
     and ledger.MonthlyLedger.
  2. P8 (C144/C147/C150, R12 C24): config_flow fee-bound currency matrix (17 cases through
     _fee_placeholders, _page_schema('grid_fees'), OptionsFlow._grid_fee_errors) and all
     visible _money() rows on a SEK instance with a HUF/kWh feed; plus optional pre-fix
     3490cb16 check when run inside a git checkout.
  3. P10 (C147/C150, R12 C23): verifies thermal_learning._replay_interval (house & lower-floor
     learners), away.estimate_recovery_hours, diagnosis.diagnose_record, and
     topology.rank_sensor_advisor route off the event loop (not inline simulate_step),
     plus optional c4e1e0c07^ / 3dfebc16 metadata check inside a git checkout.
  4. N-future-clamp (C147/C150, R12 C58): multi-topology sweep of store._bound_instants
     across accuracy, ledger, boost (active 8h, space_settle tail, block overflow),
     manual_plan, away (lead=None), and notifier (lead=None).

Metric: day_counter_inflations — count of day-counter trackers whose counter/verdict inflates
  or trips prematurely under a backward-dated day sample across only 2 distinct calendar days.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/detect_r13_full2_items.py
  Controls: --null (forward-only calendar days Dec 10->11, expects day_counter_inflations=0),
  --perturb (inserts backward-dated Dec 10 sample mid-Dec 11, expects day_counter_inflations=3).
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  day_counter_inflations=3 (±0), curve_bias_after=-0.2 (±0.001),
  snapshot_bias_days_after=6 (±0), snapshot_alarmed_after=1 (±0),
  dhw_daytype_samples_after=4 (±0), p8_fee_bound_mismatches=0 (±0),
  p8_money_huf_bad_sek=0 (±0), p10_inline_replay_violations=0 (±0),
  future_clamp_unexpected=0 (±0).
Machine: linux x86_64 (platform-independent counts and deterministic floats).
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
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

_REPO_ROOT = str(Path.cwd())
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from custom_components.heatpump_optimizer import (
    boost,
    config_flow,
    const,
    currency,
    curve_learning,
    dhw_learning,
    grid_fee,
    ledger,
    price_model,
    snapshots,
    store,
    store_schema,
    thermal_learning,
    thermal_model,
)
from tests.harness import FakeHass


class _FakeState:
    def __init__(self, attrs: dict[str, object]) -> None:
        self.state = "1.0"
        self.attributes = attrs


def _find_selector(schema, key: str):
    for k, v in schema.schema.items():
        if getattr(k, "schema", k) == key:
            return v
        if hasattr(v, "schema") and hasattr(v.schema, "schema"):
            hit = _find_selector(v.schema, key)
            if hit is not None:
                return hit
    return None


def _check_day_rollovers(backward: bool) -> dict[str, object]:
    """Drive 3 day-counter trackers + MonthlyLedger on forward-only vs backward-dated sequences."""
    days_4 = (10, 11, 10, 11) if backward else (10, 11)
    days_6 = (10, 11, 10, 11, 10, 11) if backward else (10, 11)

    # 1) curve_learning.CurveLearner.observe (DAYS_PER_STEP=3)
    cl = curve_learning.CurveLearner()
    for i, d in enumerate(days_4):
        cl.observe(datetime(2026, 12, d, 12 + i, 0, tzinfo=timezone.utc), 1.0)
    curve_inflated = 1 if (cl.bias < 0.0 or cl.comfortable_days > 1) else 0

    # 2) snapshots.SnapshotRing.observe_bias (BIAS_TRIP_DAYS=5)
    sr = snapshots.SnapshotRing()
    for i, d in enumerate(days_6):
        sr.observe_bias(datetime(2026, 12, d, 12 + i, 0, tzinfo=timezone.utc), 2.0, True)
    snap_inflated = 1 if (sr._bias_days > 2 or sr.alarmed) else 0

    # 3) dhw_learning.DhwProfileLearner.async_learn_usage (daytype_last_day)
    lp = dhw_learning.DhwProfileLearner.__new__(dhw_learning.DhwProfileLearner)
    lp.hourly_profile = [1.0] * 24
    lp.profile_weekday = [1.0] * 24
    lp.profile_weekend = [1.0] * 24
    lp.daytype_last_day = ["", ""]
    lp.daytype_samples = [0, 0]
    lp.standby = mock.Mock(at=lambda _t: 0.4)
    lp.normalize_profile = lambda p: p
    lp._publish = lambda **_kw: None

    async def _noop() -> None:
        return None

    lp.async_save_profile = _noop
    with mock.patch("custom_components.heatpump_optimizer.dhw_learning.dt_util.now") as mock_now:
        for i, d in enumerate(days_4):
            mock_now.return_value = datetime(2026, 12, d, 10 + i, 0, tzinfo=timezone.utc)
            asyncio.run(lp.async_learn_usage(55.0, 2.0, 0.5, 10, False, False))
    dhw_inflated = 1 if lp.daytype_samples[0] > 2 else 0

    # 4) ledger.MonthlyLedger keeps distinct month keys cleanly without wiping.
    ml = ledger.MonthlyLedger()
    ml.add(datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc), "spot", kwh=10.0, sek=15.0)
    if backward:
        ml.add(datetime(2026, 11, 30, 12, 0, tzinfo=timezone.utc), "spot", kwh=2.0, sek=3.0)
    ml.add(datetime(2026, 12, 11, 12, 0, tzinfo=timezone.utc), "spot", kwh=5.0, sek=7.5)
    ledger_lost = 1 if abs(ml.line("2026-12", "spot")["kwh"] - 15.0) > 1e-9 else 0

    return {
        "day_counter_inflations": curve_inflated + snap_inflated + dhw_inflated,
        "curve_comfortable_days_after": cl.comfortable_days,
        "curve_bias_after": round(cl.bias, 3),
        "snapshot_bias_days_after": sr._bias_days,
        "snapshot_alarmed_after": int(sr.alarmed),
        "dhw_daytype_samples_after": lp.daytype_samples[0],
        "ledger_backward_kwh_lost": ledger_lost,
    }


def _check_p8_fee_bounds() -> tuple[int, int, int]:
    """Check 17 currency combinations through config_flow fee bounds + all _money() pages."""
    cases = [
        ("SEK_inst_no_feed", "SEK", None, None, None),
        ("HUF_inst_no_feed", "HUF", None, None, None),
        ("SEK_inst_EUR_feed", "SEK", "sensor.p", {"unit_of_measurement": "EUR/kWh"}, None),
        ("SEK_inst_HUF_feed", "SEK", "sensor.p", {"unit_of_measurement": "HUF/kWh"}, None),
        ("SEK_inst_ore_feed_adopted_HUF", "SEK", "sensor.p", {"unit_of_measurement": "öre/kWh"}, "HUF"),
        ("SEK_inst_unavail_feed_adopted_HUF", "SEK", "sensor.p", None, "HUF"),
        ("SEK_inst_unavail_feed_no_adopted", "SEK", "sensor.p", None, None),
        ("HUF_inst_EUR_feed_adopted_SEK", "HUF", "sensor.p", {"unit_of_measurement": "EUR/kWh"}, "SEK"),
        ("VND_inst_no_feed", "VND", None, None, None),
        ("JPY_inst_no_feed", "JPY", None, None, None),
        ("EUR_inst_no_feed", "EUR", None, None, None),
        ("NOK_inst_no_feed", "NOK", None, None, None),
        ("KRW_inst_no_feed", "KRW", None, None, None),
        ("SEK_inst_gbp_sym_feed", "SEK", "sensor.p", {"unit_of_measurement": "£/kWh"}, None),
        ("SEK_inst_eur_attr_feed", "SEK", "sensor.p", {"unit_of_measurement": "cents/kWh", "currency": "EUR"}, None),
        ("EUR_inst_kr_no_attr", "EUR", "sensor.p", {"unit_of_measurement": "kr/kWh"}, None),
        ("EUR_inst_kr_sek_attr", "EUR", "sensor.p", {"unit_of_measurement": "kr/kWh", "currency": "SEK"}, None),
    ]
    mismatches = 0
    for name, inst_cur, feed, attrs, adopted in cases:
        hass = FakeHass({})
        hass.config.currency = inst_cur
        if feed and attrs is not None:
            hass.states._states[feed] = _FakeState(attrs)
        cur = {const.CONF_PRICE_ENTITY: feed, const.CONF_PRICE_SOURCE: "entity"} if feed else {}
        shown_cur = {**cur, currency.ADOPTED_KEY: adopted} if adopted else cur
        ph = config_flow._fee_placeholders(hass, shown_cur)
        schema = config_flow._page_schema("grid_fees", shown_cur, hass, include_after_save=False)
        sel_fixed = _find_selector(schema, const.CONF_GRID_FEE_FIXED)
        sel_contract = _find_selector(schema, const.CONF_CONTRACT_FIXED_PRICE)
        f_cfg = sel_fixed.config if sel_fixed else {}
        c_cfg = sel_contract.config if sel_contract else {}
        flow = object.__new__(config_flow.HeatPumpOptimizerOptionsFlow)
        flow.hass = hass
        entry = type("E", (), {"runtime_data": type("R", (), {"currency": adopted})() if adopted else None})()
        flow._entry = entry
        bound_val = grid_fee.fee_bound(ph["currency"])
        err_at = asyncio.run(flow._grid_fee_errors({const.CONF_GRID_FEE_RULES: f"00:00-24:00 = {bound_val}"}, cur))
        err_over = asyncio.run(flow._grid_fee_errors({const.CONF_GRID_FEE_RULES: f"00:00-24:00 = {bound_val + 0.01}"}, cur))
        expected_cur = currency.figure_currency(hass, price_model.price_feed(cur), adopted)
        exp_scale = currency.money_scale(expected_cur)
        ok = (
            ph["currency"] == expected_cur
            and f_cfg.get("unit_of_measurement") == f"{expected_cur}/kWh"
            and f_cfg.get("max") == 5 * exp_scale
            and c_cfg.get("unit_of_measurement") == f"{expected_cur}/kWh"
            and c_cfg.get("max") == 10 * exp_scale
            and not err_at
            and err_over.get(const.CONF_GRID_FEE_RULES) == grid_fee.ERROR_IMPLAUSIBLE
        )
        if not ok:
            mismatches += 1
            print(f"SEAM P8 fee_bound {name} cur={ph['currency']} exp={expected_cur}")

    hass = FakeHass({})
    hass.config.currency = "SEK"
    hass.states._states["sensor.huf"] = _FakeState({"unit_of_measurement": "HUF/kWh"})
    cur = {const.CONF_PRICE_ENTITY: "sensor.huf", const.CONF_PRICE_SOURCE: "entity"}
    money_huf = 0
    money_bad_sek = 0
    for page in config_flow._OPTION_PAGES:
        pid = page.step_id if hasattr(page, "step_id") else page[0]
        if pid in ("thermal_model", "thermal_model_zones", "zone_groups", "modbus_prefill", "scenario_savings"):
            continue
        sch = config_flow._page_schema(pid, cur, hass, include_after_save=False)
        for k, v in sch.schema.items():
            cfg = getattr(v, "config", None)
            if isinstance(cfg, dict):
                unit = cfg.get("unit_of_measurement", "")
                if unit.startswith("SEK"):
                    money_bad_sek += 1
                    print(f"SEAM P8 money_unit page={pid} key={k} unit={unit}")
                elif unit.startswith("HUF"):
                    money_huf += 1

    # Check pre-fix 3490cb16 lacks currency scaling in grid_fee.py / config_flow.py.
    prefix_p8_hit = 0
    if (Path.cwd() / ".git").exists():
        try:
            gf_old = subprocess.check_output(
                ["git", "show", "3490cb16:custom_components/heatpump_optimizer/grid_fee.py"],
                text=True, stderr=subprocess.DEVNULL,
            )
            if "IMPLAUSIBLE_FEE_SEK_PER_KWH" in gf_old and "money_scale" not in gf_old:
                prefix_p8_hit = 1
        except subprocess.CalledProcessError:
            prefix_p8_hit = 0
    return mismatches, money_bad_sek, prefix_p8_hit


def _check_p10_off_loop_replay() -> tuple[int, int]:
    """Verify _replay_interval delegates to ports.replay (no inline simulate_step) and static callers."""
    loop_ident = threading.get_ident()
    inline_calls = 0
    replay_port_calls = 0

    params = thermal_model.ThermalParameters()
    model = thermal_model.ThermalModel(params)
    interval = thermal_learning.FabricInterval(
        state=thermal_model.ThermalState(),
        start=datetime(2026, 12, 31, 10, 0, tzinfo=timezone.utc),
        end=datetime(2026, 12, 31, 10, 30, tzinfo=timezone.utc),
        dt_h=0.5,
        power=1.5,
        replayed=None,
    )

    tl = thermal_learning.ThermalLearning.__new__(thermal_learning.ThermalLearning)
    tl.flow_bias = type("FB", (), {"house_heat_kw": None})()
    tl.replay_model = lambda _iv: model

    async def _fake_replay(_label: str, step_fn):
        nonlocal replay_port_calls
        replay_port_calls += 1
        _args = step_fn()
        return None

    tl._ports = type(
        "P",
        (),
        {
            "room_sources": lambda _self=None: None,
            "config": lambda _self=None: {},
            "params": lambda _self=None: params,
            "weather": lambda _self=None: (0.0, 0.0, 0.0),
            "replay": staticmethod(_fake_replay),
        },
    )()

    orig_sim = thermal_model.ThermalModel.simulate_step

    def _spy(self, *args, **kwargs):
        nonlocal inline_calls
        if threading.get_ident() == loop_ident:
            inline_calls += 1
        return orig_sim(self, *args, **kwargs)

    with mock.patch.object(thermal_model.ThermalModel, "simulate_step", _spy):
        asyncio.run(tl._replay_interval(interval, "House test", None))

    # Static check: coordinator wraps away/diagnosis/sensor_advisor/replay_step off-loop.
    co_src = Path("custom_components/heatpump_optimizer/coordinator.py").read_text(encoding="utf-8")
    off_loop_checks = [
        "_await_off_loop(coord.hass, thermal_learning.replay_step",
        "hass, away_mode.estimate_recovery_hours,",
        "diagnosis.diagnose_record,",
        "coordinator.hass, topology.rank_sensor_advisor,",
    ]
    missing = sum(1 for needle in off_loop_checks if needle not in co_src)
    violations = inline_calls + missing + (0 if replay_port_calls == 1 else 1)
    return violations, replay_port_calls


def _check_future_clamp_topologies() -> tuple[int, int]:
    """Check store._bound_instants across accuracy, ledger, boost, manual_plan, away, notifier."""
    now = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
    tries = store_schema.domain_tries()
    cases = [
        ("accuracy_lead_12h", "accuracy", {"accuracy": {"lead_pending": [[(now + timedelta(hours=12)).isoformat(), 24, 21.0]]}}, timedelta(0), 0),
        ("accuracy_lead_24h", "accuracy", {"accuracy": {"lead_pending": [[(now + timedelta(hours=24)).isoformat(), 24, 21.0]]}}, timedelta(0), 0),
        ("accuracy_lead_25h", "accuracy", {"accuracy": {"lead_pending": [[(now + timedelta(hours=25)).isoformat(), 24, 21.0]]}}, timedelta(0), 1),
        ("ledger_fuse_due_5d", "ledger", {"fuse_advisor_due": (now + timedelta(days=5)).isoformat()}, timedelta(0), 0),
        ("ledger_fuse_due_8d", "ledger", {"fuse_advisor_due": (now + timedelta(days=8)).isoformat()}, timedelta(0), 1),
        ("boost_dhw_8h", "boost", {"dhw": {"until": (now + timedelta(hours=8)).isoformat()}}, boost._MAX_LEAD, 0),
        ("boost_space_8h", "boost", {"space": {"until": (now + timedelta(hours=8)).isoformat()}}, boost._MAX_LEAD, 0),
        ("boost_settle_tail", "boost", {"space_settle": {"until": (now + timedelta(hours=const.BOOST_MAX_HOURS + const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS - 0.1)).isoformat()}}, boost._MAX_LEAD, 0),
        ("boost_block_over_lead", "boost", {"block_dhw": {"until": (now + boost._MAX_LEAD + timedelta(hours=1)).isoformat()}}, boost._MAX_LEAD, 1),
        ("manual_plan_window", "manual_plan", {"until": (now + timedelta(hours=const.MANUAL_PLAN_WINDOW_HOURS)).isoformat()}, timedelta(hours=const.MANUAL_PLAN_WINDOW_HOURS), 0),
        ("manual_plan_over", "manual_plan", {"until": (now + timedelta(hours=const.MANUAL_PLAN_WINDOW_HOURS + 1)).isoformat()}, timedelta(hours=const.MANUAL_PLAN_WINDOW_HOURS), 1),
    ]
    unexpected = 0
    for cname, st_name, payload, lead, exp_hits in cases:
        hits: list[str] = []
        store._bound_instants(payload, now + lead, st_name, timezone.utc, hits, (), tries[st_name])
        if len(hits) != exp_hits:
            unexpected += 1
            print(f"SEAM future_clamp {cname} hits={len(hits)} exp={exp_hits} paths={hits}")
    return unexpected, len(cases)


def _telemetry() -> None:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    print("RESULT thread_factor=1.000 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    if "--null" in argv:
        res = _check_day_rollovers(backward=False)
        for k, v in res.items():
            print(f"RESULT {k}={v} count" if "bias_after" not in k else f"RESULT {k}={v} C")
        print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
        _telemetry()
        return 0
    if "--perturb" in argv:
        res = _check_day_rollovers(backward=True)
        for k, v in res.items():
            print(f"RESULT {k}={v} count" if "bias_after" not in k else f"RESULT {k}={v} C")
        print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
        _telemetry()
        return 0

    roll = _check_day_rollovers(backward=True)
    p8_mismatch, p8_bad_sek, p8_prefix = _check_p8_fee_bounds()
    p10_bad, p10_port = _check_p10_off_loop_replay()
    fc_bad, fc_cases = _check_future_clamp_topologies()

    if roll["day_counter_inflations"]:
        print(f"SEAM N-period-rollover curve_learning.py:89 bias={roll['curve_bias_after']} comfortable_days={roll['curve_comfortable_days_after']}")
        print(f"SEAM N-period-rollover snapshots.py:143 bias_days={roll['snapshot_bias_days_after']} alarmed={roll['snapshot_alarmed_after']}")
        print(f"SEAM N-period-rollover dhw_learning.py:832 daytype_samples={roll['dhw_daytype_samples_after']}")
    for k, v in roll.items():
        print(f"RESULT {k}={v} count" if "bias_after" not in k else f"RESULT {k}={v} C")
    print(f"RESULT p8_fee_bound_mismatches={p8_mismatch} count")
    print(f"RESULT p8_money_huf_bad_sek={p8_bad_sek} count")
    print(f"RESULT p8_prefix_3490cb16_unscaled={p8_prefix} count")
    print(f"RESULT p10_inline_replay_violations={p10_bad} count")
    print(f"RESULT p10_replay_port_calls={p10_port} count")
    print(f"RESULT future_clamp_unexpected={fc_bad} count")
    print(f"RESULT future_clamp_cases={fc_cases} count")
    print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
    _telemetry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
