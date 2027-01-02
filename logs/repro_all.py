#!/usr/bin/env python3
"""Independent adversarial reproducers for R13-LEARN-EVIDENCE (base 463533c559 vs head f5163930b9).

Usage:
    python3 repro_all.py --base <base-tree> --head <head-tree>
"""
from __future__ import annotations

import argparse
import inspect
import json
import logging
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace


def _setup(tree: str):
    logging.disable(logging.CRITICAL)
    for part in ("tests/hastub", "tests", "custom_components"):
        p = str(Path(tree) / part)
        if p not in sys.path:
            sys.path.insert(0, p)
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import (
        accuracy, dhw_learning, draw_range, drift, fabric_learning,
        heat_energy, learning_freeze, snapshots, sysid, thermal_learning,
    )
    from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState
    return SimpleNamespace(
        dt_util=dt_util, accuracy=accuracy, dhw_learning=dhw_learning,
        draw_range=draw_range, drift=drift, fabric_learning=fabric_learning,
        heat_energy=heat_energy, learning_freeze=learning_freeze,
        snapshots=snapshots, sysid=sysid, thermal_learning=thermal_learning,
        ThermalParameters=ThermalParameters, ThermalState=ThermalState,
    )


def case_e1_taught_non_numeric_and_negative(m):
    """StandbyCooling.load() applies an unsampled/corrupt cooling_rate when cooling_samples is None, 'bad', NaN, or -3."""
    def make_sc():
        params = lambda: SimpleNamespace(dhw_cooling_rate=0.1, dhw_tank_volume=200.0, tank_room_temp=20.0)
        return m.dhw_learning.StandbyCooling(params, lambda **_kw: None, lambda: None)

    out = {}
    for label, payload in (
        ("zero", {"cooling_rate": 0.4, "cooling_samples": 0}),
        ("none", {"cooling_rate": 0.4, "cooling_samples": None}),
        ("bad_str", {"cooling_rate": 0.4, "cooling_samples": "bad"}),
        ("nan", {"cooling_rate": 0.4, "cooling_samples": float("nan")}),
        ("negative", {"cooling_rate": 0.4, "cooling_samples": -3}),
        ("absent_legacy", {"cooling_rate": 0.4}),
    ):
        sc = make_sc()
        sc.load(payload)
        out[label] = {"rate": sc.rate, "samples": sc.samples}

    if hasattr(m.fabric_learning, "taught"):
        out["taught_checks"] = {
            "0": m.fabric_learning.taught(0),
            "None": m.fabric_learning.taught(None),
            "bad": m.fabric_learning.taught("bad"),
            "nan": m.fabric_learning.taught(float("nan")),
            "-3": m.fabric_learning.taught(-3),
        }
    return out


def case_e2_observe_bias_inf_not_silent(m):
    """SnapshotRing.observe_bias() treats bias=inf as out-of-band after BIAS_LAPSE_DAYS instead of silent/resetting."""
    ring = m.snapshots.SnapshotRing()
    t0 = datetime(2026, 1, 1, 1, 0, tzinfo=timezone.utc)
    if not hasattr(m.snapshots, "BIAS_LAPSE_DAYS"):
        changed = ring.observe_bias(t0, float("inf"), True)
        return {"supported": False, "bias_days": ring._bias_days, "alarmed": ring.alarmed, "changed": changed}
    lapse = m.snapshots.BIAS_LAPSE_DAYS
    for d in range(lapse):
        ring.observe_bias(t0 + timedelta(days=d), float("inf"), True)
    return {
        "supported": True,
        "lapse_days": lapse,
        "bias_days_after_inf_lapse": ring._bias_days,
        "silent_days": ring._silent_days,
        "streak_started": ring._streak_started,
        "judged_c": ring._judged_c,
    }


def case_e3_utc_vs_local_drift_double_count(m):
    """SnapshotRing.opens()/_last_day uses now.date() (UTC) while DriftDays uses as_local(now).date(), double-counting a local day."""
    if not hasattr(m.drift, "DriftDays"):
        return {"supported": False}
    real_as_local = m.dt_util.as_local
    utc_plus_2 = timezone(timedelta(hours=2))
    m.dt_util.as_local = lambda dt: dt.astimezone(utc_plus_2)
    try:
        d = m.drift.DriftDays()
        # Local date 2026-01-05 closed with 6 promises at mean error +1.0 K.
        for _ in range(6):
            d.note(date(2026, 1, 5), 12.0, 1.0)
        ring = m.snapshots.SnapshotRing()
        # Tick 1: 2026-01-05 23:30 UTC == 2026-01-06 01:30 UTC+2.
        t1 = datetime(2026, 1, 5, 23, 30, tzinfo=timezone.utc)
        ring.observe_bias(t1, d.closed_day_error(m.dt_util.as_local(t1).date()), True)
        after_t1 = {"last_day": ring._last_day, "bias_days": ring._bias_days, "streak_started": ring._streak_started}
        # Tick 2: 2026-01-06 00:00 UTC == 2026-01-06 02:00 UTC+2 (same local day!).
        t2 = datetime(2026, 1, 6, 0, 0, tzinfo=timezone.utc)
        ring.observe_bias(t2, d.closed_day_error(m.dt_util.as_local(t2).date()), True)
        after_t2 = {"last_day": ring._last_day, "bias_days": ring._bias_days, "streak_started": ring._streak_started}
        return {"supported": True, "after_2330_utc": after_t1, "after_0000_utc_same_local_day": after_t2}
    finally:
        m.dt_util.as_local = real_as_local


def case_e4_sysid_omits_cfg_min_kw(m):
    """sysid.py calls probe.learned_max_kw(now.timestamp()) without cfg_min_kw, disagreeing with solve_band on cold start / min edit."""
    dr = m.draw_range.DrawRange()
    t0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc).timestamp()
    # 12 ceiling probe samples at 2.0 kW; no ordinary samples yet (draw.config is None).
    for i in range(m.draw_range.CEILING_MIN_SAMPLES):
        dr.ceiling.append([2.0, t0 + i, m.draw_range.SOURCE_PROBE])
    params = m.ThermalParameters(min_electrical_power=1.5, max_electrical_power=5.0)
    band = m.draw_range.solve_band(dr, params, SimpleNamespace(plan_writes_power=lambda: False), t0 + 100)
    sig = inspect.signature(dr.learned_max_kw)
    without_cfg_min = dr.learned_max_kw(t0 + 100)
    with_cfg_min = dr.learned_max_kw(t0 + 100, 1.5) if len(sig.parameters) >= 2 else "n/a"
    # Also inspect sysid.py source lines calling learned_max_kw.
    src_calls = []
    for lineno, line in enumerate(Path(m.sysid.__file__).read_text().splitlines(), 1):
        if "learned_max_kw(" in line:
            src_calls.append(f"{lineno}: {line.strip()}")
    return {
        "solve_band_learned_max_kw": band.learned_max_kw,
        "solve_band_reason": band.reason,
        "learned_max_kw_no_cfg_min": without_cfg_min,
        "learned_max_kw_with_cfg_min": with_cfg_min,
        "sysid_calls": src_calls,
    }


def case_e6_stood_passed_and_clock_and_offline_flap(m):
    """Stood edge cases: (a) 25-min stove/fault between reads gives passed=True so settle_room keeps clean_since unbroken;
    (b) clock set back in observe() leaves inverted span (began > ended);
    (c) three 10-min offline outages 2h50m apart are treated as flapping."""
    if not hasattr(m.learning_freeze, "Stood"):
        return {"supported": False}
    t0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)
    # (a) 25-min stove fire inside 30-min cycle, cleared before cycle read
    st = m.learning_freeze.Stood()
    st.observe(t0, ())
    st.saw("external_heat_source", t0 + timedelta(minutes=2), t0 + timedelta(minutes=27))
    st.observe(t0 + timedelta(minutes=30), ())
    since = st.since(t0, t0 + timedelta(minutes=30))
    passed = st.passed("external_heat_source")
    acc = m.accuracy.AccuracyTracker()
    acc.drift.clean_since = t0 - timedelta(hours=12)
    cfg = {"pump_duty_mode": "control"}
    state = m.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
    acc.settle_room(t0 + timedelta(minutes=30), 21.0, 0.5, "external_heat_source", False, cfg, state, True, False, passed=passed)
    clean_after_stove = acc.drift.clean_since.isoformat()
    # (b) clock set back leaves inverted span
    st2 = m.learning_freeze.Stood()
    t_fwd = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    st2.observe(t_fwd, ())
    st2.saw("pump_fault", t_fwd, t_fwd + timedelta(minutes=20))
    st2.observe(t_fwd - timedelta(hours=1), ())
    inverted = [(b.isoformat(), e.isoformat(), b > e) for b, e in st2._passed.get("pump_fault", [])]
    # (c) three 10-min offline outages 2h50m apart -> third dismissed as flap
    st3 = m.learning_freeze.Stood()
    for off_h in (0, 2.8333, 5.6666):
        b = t0 + timedelta(hours=off_h, minutes=10)
        e = b + timedelta(minutes=10)
        st3.saw("pump_offline", b, e)
    st3.observe(t0 + timedelta(hours=6), ())
    offline_in_since = "pump_offline" in st3.since(t0 + timedelta(hours=5, minutes=30), t0 + timedelta(hours=6))
    return {
        "supported": True,
        "a_since": sorted(since),
        "a_passed_after_25min_stove": passed,
        "a_clean_since_before": (t0 - timedelta(hours=12)).isoformat(),
        "a_clean_since_after": clean_after_stove,
        "a_clean_since_preserved": clean_after_stove == (t0 - timedelta(hours=12)).isoformat(),
        "b_inverted_spans": inverted,
        "c_3rd_10min_outage_blocks": offline_in_since,
    }


def case_e7_standby_coarse_and_aperture(m):
    """StandbyDecay permanently latches coarse=True on a single flat reading; DriftDays 12h clean_since vs 8h night."""
    out = {}
    if hasattr(m.fabric_learning, "StandbyDecay"):
        d = m.fabric_learning.StandbyDecay(0.25, 5.0)
        d.fold(0.1, 50.0, 50.0, 0.25, (0.01, 2.0), 20.0)
        out["coarse_after_one_flat_read"] = d.coarse
        d.interrupt()
        out["coarse_after_interrupt"] = d.coarse
    else:
        out["standby_decay"] = False
    if hasattr(m.drift, "DriftDays"):
        # 10h dark winter/spring night (daylight resets clean_since daily): 0 twelve-hour promises ever settle.
        dd = m.drift.DriftDays()
        t0 = datetime(2026, 3, 20, 0, 0, tzinfo=timezone.utc)
        for day_i in range(3):
            for half_h in range(48):
                now = t0 + timedelta(days=day_i, minutes=30 * half_h)
                dark = (half_h < 10 or half_h >= 38)  # 10h dark span
                dd.follow(now, dark, True, False)
                dd.settle(now, 12.0, now.date(), 1.5)
        out["drift_12h_settled_over_3_days_with_10h_nights"] = dict(dd.days)
    # Solar aperture restore with negative / bad n
    out["solar_aperture_min_samples"] = getattr(m.fabric_learning, "SOLAR_APERTURE_MIN_SAMPLES", None)
    return out


def case_e8_mode_dwell_setback_desync(m):
    """ModeDwell.observe() after a mid-cycle hear() followed by an earlier timestamp leaves read_at < seen_at."""
    dw = m.heat_energy.ModeDwell()
    t0 = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)
    dw.observe(t0, "space", None)
    if hasattr(dw, "hear"):
        dw.hear(t0 + timedelta(minutes=5), "dhw", t0 + timedelta(minutes=5))
    dw.observe(t0 + timedelta(minutes=2), "space", None)
    return {
        "has_hear": hasattr(dw, "hear"),
        "seen_at": None if dw.seen_at is None else dw.seen_at.isoformat(),
        "read_at": None if not hasattr(dw, "read_at") or dw.read_at is None else dw.read_at.isoformat(),
        "segments": [(s.start.isoformat(), s.duty, getattr(s, "unread", None)) for s in dw.segments],
    }


def _run_tree(tree: str):
    m = _setup(tree)
    out = {
        "E1_taught_non_numeric_and_negative": case_e1_taught_non_numeric_and_negative(m),
        "E2_observe_bias_inf_not_silent": case_e2_observe_bias_inf_not_silent(m),
        "E3_utc_vs_local_drift_double_count": case_e3_utc_vs_local_drift_double_count(m),
        "E4_sysid_omits_cfg_min_kw": case_e4_sysid_omits_cfg_min_kw(m),
        "E6_stood_passed_and_clock_and_offline_flap": case_e6_stood_passed_and_clock_and_offline_flap(m),
        "E7_standby_coarse_and_drift_10h_night": case_e7_standby_coarse_and_aperture(m),
        "E8_mode_dwell_setback_desync": case_e8_mode_dwell_setback_desync(m),
    }
    print(json.dumps(out, indent=2, sort_keys=True))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--base")
    p.add_argument("--head")
    p.add_argument("--tree")
    args = p.parse_args()
    if args.tree:
        _run_tree(args.tree)
        return
    for label, tree in (("base", args.base), ("head", args.head)):
        print(f"=== {label} ===")
        r = subprocess.run([sys.executable, __file__, "--tree", tree], capture_output=True, text=True, cwd=tree)
        if r.returncode:
            print(r.stderr)
            raise SystemExit(r.returncode)
        print(r.stdout)


if __name__ == "__main__":
    main()
