#!/usr/bin/env python3
"""Independent adversarial reproducers for R13-FREQ-SPLIT (base 463533c559 vs head 22d6a213f6).

Usage:
    python3 repro_all.py --base <base-tree> --head <head-tree>
"""
from __future__ import annotations

import argparse
import asyncio
import inspect
import json
import logging
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace


def _setup(tree: str):
    logging.disable(logging.CRITICAL)
    for part in ("tests/hastub", "tests", "custom_components"):
        p = str(Path(tree) / part)
        if p not in sys.path:
            sys.path.insert(0, p)
    import plants
    from harness import FakeEntry, FakeState
    from heatpump_optimizer import boost, duty_switch, fault_hold, freq_control, pump_arbiter, pump_mode, pump_signals
    return SimpleNamespace(
        plants=plants, FakeEntry=FakeEntry, FakeState=FakeState,
        boost=boost, duty_switch=duty_switch, fault_hold=fault_hold,
        freq_control=freq_control, pump_arbiter=pump_arbiter,
        pump_mode=pump_mode, pump_signals=pump_signals,
    )


def _make_coord(m, duties: str, *, mode_entity="select.pump_mode",
                mode_options=("Heating", "DHW", "Heating + DHW"),
                room=(), min_heat=0, min_dhw=0, tank=40.0,
                powers=None, extra_cfg=None, extra_states=None):
    plants = m.plants
    t0 = plants._R11AR_T0
    plants._r11ar_dt.freeze(t0)
    hass = plants._r11ar_hass({**plants._R11AR_BASE})
    if mode_entity:
        attrs = {"options": list(mode_options)} if mode_options is not None else {}
        hass.states.set(mode_entity, m.FakeState("Heating", attributes=attrs))
    hass.states.set("sensor.tank", m.FakeState(str(tank), unit="°C", last_updated=t0))
    hass.states.set("sensor.power", m.FakeState("1.5", unit="kW", last_updated=t0))
    for k, v in (extra_states or {}).items():
        hass.states.set(k, v)
    cfg = {
        **plants._r11ar_config(),
        "heat_pump_mode_entity": mode_entity,
        "dhw_temp_entity": "sensor.tank",
        "heat_pump_power_entity": "sensor.power",
        "heat_pump_min_power": 1.0,
        "heat_pump_max_power": 4.0,
        "optimization_interval": 20,
        "mode_leg_heat_min_minutes": min_heat,
        "mode_leg_dhw_min_minutes": min_dhw,
        "freq_control_mode": "control",
        "pump_duty_mode": "control",
        **(extra_cfg or {}),
    }
    entry = m.FakeEntry(data={k: v for k, v in cfg.items() if v is not None}, entry_id="rev2")
    coord = plants._r11ar_coord(hass, entry)
    coord._mode = plants._R11AR_AUTO
    plan = plants._r11ar_plan(duties.lower())
    if powers is not None:
        plan.power_schedule = [p[0] for p in powers]
        plan.dhw_power_schedule = [p[1] for p in powers]
        plan.heat_pump_on_schedule = [p[0] + p[1] > 0 for p in powers]
    if room:
        plan.dhw_room_kw = list(room)
    coord._optimization_result = plan
    coord._learned.freq_map.recommend = lambda kw, lo, hi: min(max(20.0 * kw, lo), hi) if kw > 0.0 else None
    coord._freq_last_write = None
    return hass, coord, t0


def _call_served_kw(m, coord, split, signals):
    if len(inspect.signature(m.pump_arbiter.served_kw).parameters) == 2:
        return m.pump_arbiter.served_kw(coord, split)
    return m.pump_arbiter.served_kw(coord, split, signals)


def case_f1_watchdog_blind_while_barred(m):
    """Watchdog trips after 3 ticks at base; stays at 0 strikes / grace=True at head while writing 32 Hz."""
    hass, coord, t0 = _make_coord(
        m, "dssss", room=(4.0, 1.6, 1.6, 1.6, 1.6),
        powers=[(0.0, 2.0), (1.5, 0.0), (1.5, 0.0), (1.5, 0.0), (1.5, 0.0)],
    )
    take = hass.services.async_call
    async def deaf(domain, service, call=None, **kw):
        if service == "select_option":
            return None
        return await take(domain, service, call, **kw)
    hass.services.async_call = deaf
    writes, trace = [], []
    async def run():
        hass.states.get("select.pump_mode").state = "DHW"
        coord._last_optimization = t0
        coord._cut_action()
        coord._pump_signals = m.pump_arbiter.own(coord, m.pump_signals.PumpSignals(
            mode=m.pump_mode.MODES["DHW"], mode_observed=True))
        await coord._command_frequency()
        calls = m.plants._r11ar_settle(hass)
        writes.extend((0, float(d["value"])) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq")
        for min_i in (15, 21, 27, 33, 39):
            now = t0 + timedelta(minutes=min_i)
            m.plants._r11ar_dt.freeze(now)
            hass.states.get("sensor.tank").last_updated = now
            hass.states.get("sensor.power").last_updated = now
            coord._last_optimization = now
            coord._cut_action()
            coord._pump_signals = m.pump_arbiter.own(coord, m.pump_signals.PumpSignals(
                mode=m.pump_mode.MODES["heat"], mode_observed=True))
            await coord._command_frequency()
            calls = m.plants._r11ar_settle(hass)
            writes.extend((min_i, float(d["value"])) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq")
            hass.states.set("number.freq", m.FakeState("80.0", attributes={"min": 20, "max": 120}, last_updated=now))
            coord._observe_frequency()
            trace.append({
                "m": min_i, "reported": coord._freq_entity_reading()[0],
                "commanded": coord._freq_watchdog.commanded, "strikes": coord._freq_watchdog.strikes,
                "grace": coord._freq_watchdog.grace, "tripped": coord._freq_watchdog.tripped,
                "mode": coord._freq_mode(),
            })
    asyncio.run(run())
    # Also test 2 prior strikes wiped by 1 barred tick.
    hass2, coord2, t02 = _make_coord(
        m, "dssss", room=(4.0, 1.6, 1.6, 1.6, 1.6),
        powers=[(0.0, 2.0), (1.5, 0.0), (1.5, 0.0), (1.5, 0.0), (1.5, 0.0)],
    )
    coord2._freq_watchdog.commanded, coord2._freq_watchdog.strikes, coord2._freq_watchdog.grace = 30.0, 2, False
    hass2.states.set("number.freq", m.FakeState("80.0", attributes={"min": 20, "max": 120}, last_updated=t02 + timedelta(minutes=15)))
    hass2.states.get("select.pump_mode").state = "DHW"
    m.plants._r11ar_dt.freeze(t02 + timedelta(minutes=15))
    coord2._last_optimization = t02 + timedelta(minutes=15)
    coord2._cut_action()
    coord2._pump_signals = m.pump_arbiter.own(coord2, m.pump_signals.PumpSignals(
        mode=m.pump_mode.MODES["DHW"], mode_observed=True))
    coord2._observe_frequency()
    return {"writes": writes, "trace": trace, "fallback": coord._freq_fallback,
            "strikes_after_1_barred_tick": coord2._freq_watchdog.strikes}


def case_f2_reset_keeps_last_due(m):
    """FrequencyWatchdog.reset() leaves last_due; re-arming control writes stale pre-trip frequency."""
    if not hasattr(m.freq_control.FrequencyWatchdog(), "due"):
        return {"supported": False}
    hass, coord, t0 = _make_coord(m, "ds", room=(4.0, 4.0), powers=[(0.0, 2.0), (1.5, 0.0)])
    take = hass.services.async_call
    async def deaf(domain, service, call=None, **kw):
        if service == "select_option":
            return None
        return await take(domain, service, call, **kw)
    hass.services.async_call = deaf
    writes = []
    async def run():
        hass.states.get("select.pump_mode").state = "DHW"
        coord._last_optimization = t0
        coord._cut_action()
        coord._pump_signals = m.pump_arbiter.own(coord, m.pump_signals.PumpSignals(
            mode=m.pump_mode.MODES["DHW"], mode_observed=True))
        await coord._command_frequency()
        calls = m.plants._r11ar_settle(hass)
        writes.extend((0, float(d["value"])) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq")
        coord._freq_fallback = True
        coord._ctx = type(coord._ctx)(**{**coord._ctx.__dict__, "_config": type(coord._ctx._config)(**{**coord._ctx._config.__dict__, "freq_control_mode": "observe"})})
        coord._observe_frequency()
        after_reset = (coord._freq_watchdog.commanded, {k: v[0] for k, v in coord._freq_watchdog.last_due.items()})
        coord._ctx = type(coord._ctx)(**{**coord._ctx.__dict__, "_config": type(coord._ctx._config)(**{**coord._ctx._config.__dict__, "freq_control_mode": "control"})})
        now = t0 + timedelta(minutes=15)
        m.plants._r11ar_dt.freeze(now)
        coord._last_optimization = now
        coord._cut_action()
        await coord._command_frequency()
        calls = m.plants._r11ar_settle(hass)
        writes.extend((15, float(d["value"])) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq")
        return after_reset
    ar = asyncio.run(run())
    wd = m.freq_control.FrequencyWatchdog()
    rec = lambda kw: 20.0 * kw if kw > 0 else None
    wd.due("DHW", "DHW", 2.0, 4.0, rec, t0)
    wd.note_command(40.0)
    wd.stand_easy()
    after_stand_easy = wd.due("DHW", "heat", 1.5, 4.0, rec, t0 + timedelta(minutes=15))
    return {"supported": True, "writes": writes, "commanded_after_reset": ar[0],
            "last_due_after_reset": ar[1], "after_stand_easy_due": after_stand_easy}


def case_f3_dhw_room_zero_raises_freq(m):
    """dhw_room_kw == 0.0 on a space step (1.5 kW) is overridden by max(kw, 0.0), raising 20 -> 30 Hz in DHW."""
    hass, coord, t0 = _make_coord(m, "ds", room=(4.0, 0.0), powers=[(0.0, 2.0), (1.5, 0.0)])
    take = hass.services.async_call
    async def deaf(domain, service, call=None, **kw):
        if service == "select_option":
            return None
        return await take(domain, service, call, **kw)
    hass.services.async_call = deaf
    writes = []
    async def run():
        hass.states.get("select.pump_mode").state = "DHW"
        coord._last_optimization = t0
        coord._cut_action()
        coord._pump_signals = m.pump_arbiter.own(coord, m.pump_signals.PumpSignals(
            mode=m.pump_mode.MODES["DHW"], mode_observed=True))
        await coord._command_frequency()
        calls = m.plants._r11ar_settle(hass)
        writes.extend((0, float(d["value"])) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq")
        coord._freq_watchdog.commanded = 20.0
        now = t0 + timedelta(minutes=15)
        m.plants._r11ar_dt.freeze(now)
        coord._last_optimization = now
        coord._cut_action()
        await coord._command_frequency()
        calls = m.plants._r11ar_settle(hass)
        writes.extend((15, float(d["value"])) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq")
    asyncio.run(run())
    return {"writes": writes}


def case_f4_cooling_not_barred(m):
    """Pump live in Cooling / Cooling + DHW is not barred; dhw_in_Cooling regresses from 0.0 to 40.0 Hz."""
    results = {}
    for label, power_pair, mode_word in (
        ("space_in_Cooling", (1.5, 0.0), "Cooling"),
        ("space_in_CoolDHW", (1.5, 0.0), "Cooling + DHW"),
        ("dhw_in_Cooling", (0.0, 2.0), "Cooling"),
    ):
        hass, coord, t0 = _make_coord(
            m, "s", mode_options=("Heating", "DHW", "Heating + DHW", "Cooling", "Cooling + DHW"),
            powers=[power_pair],
        )
        coord._last_optimization = t0
        coord._cut_action()
        coord._pump_signals = m.pump_arbiter.own(coord, m.pump_signals.PumpSignals(
            mode=m.pump_mode.MODES["heat"], mode_observed=True))
        hass.states.get("select.pump_mode").state = mode_word
        split = coord._pump_signals.plan_split(coord._current_action) if hasattr(coord._pump_signals, "plan_split") else coord._commanded_split()
        is_barred = m.pump_arbiter.barred(coord, split, coord._pump_signals) if hasattr(m.pump_arbiter, "barred") else None
        skw = _call_served_kw(m, coord, split, coord._pump_signals)
        view_hz = coord._freq_view()["recommended_hz"]
        asyncio.run(coord._command_frequency())
        calls = m.plants._r11ar_settle(hass)
        writes = [float(d["value"]) for _dm, _s, d in calls if (d or {}).get("entity_id") == "number.freq"]
        results[label] = {"split": split, "barred": is_barred, "served_kw": skw, "view_hz": view_hz, "writes": writes}
    return results


def case_f5_barred_mutates_rec(m):
    """barred() mutates live duty_switch record via _effective(rec, ...), including under fault_hold."""
    if not hasattr(m.pump_arbiter, "barred"):
        return {"supported": False}
    t0 = m.plants._R11AR_T0
    hass, coord, t0 = _make_coord(
        m, "sd", tank=45.0, powers=[(1.5, 0.0), (0.0, 2.0)],
        extra_cfg={"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold_enabled": True},
        extra_states={"binary_sensor.fault": m.FakeState("on", last_updated=t0)},
    )
    now = t0 + timedelta(minutes=15)
    m.plants._r11ar_dt.freeze(now)
    hass.states.get("sensor.tank").last_updated = now
    hass.states.get("binary_sensor.fault").last_updated = now
    coord._last_optimization = now
    coord._cut_action()
    rec = m.duty_switch.record_for(coord)
    rec.loaded = True
    faulted = m.fault_hold.consult(coord.entry, coord.arbiter_inputs(), now)
    snap = lambda: {"charge": rec.charge, "charge_peak_c": rec.charge_peak_c, "run_open": rec.run_open,
                    "run_step": None if rec.run_step is None else rec.run_step.isoformat()}
    before = snap()
    res = m.pump_arbiter.barred(coord, (0.0, 2.0), None)
    after = snap()
    return {"supported": True, "faulted": faulted, "barred": res, "before": before, "after": after, "mutated": before != after}


def case_f6_last_due_edges(m):
    """(a) both-step 70 Hz leaks into last_due[DHW]; (b) stale step_cut writes ''; (c) expired last_due uses heat commanded;
    (d) inverted step_bounds still writes last_due[DHW]."""
    if not hasattr(m.freq_control.FrequencyWatchdog(), "due"):
        return {"supported": False}
    t0 = datetime(2026, 1, 10, 6, 0, tzinfo=timezone.utc)
    rec = lambda kw: 20.0 * kw if kw > 0 else None
    wd = m.freq_control.FrequencyWatchdog()
    wd.due("DHW", "DHW", 2.0, 4.0, rec, t0)
    wd.note_command(40.0)
    both_hz = wd.due("DHW", "DHW", 3.5, 4.0, rec, t0 + timedelta(minutes=15))
    wd.note_command(both_hz)
    after_both = wd.due("DHW", "heat", 1.5, 4.0, rec, t0 + timedelta(minutes=30))
    wd_c = m.freq_control.FrequencyWatchdog()
    wd_c.due("DHW", "DHW", 2.0, 4.0, rec, t0)
    wd_c.note_command(40.0)
    heat_hz = wd_c.due("heat", "heat", 3.0, 4.0, rec, t0 + timedelta(minutes=15))
    wd_c.note_command(heat_hz)
    after_expire = wd_c.due("DHW", "heat", 1.5, 2.2, rec, t0 + timedelta(minutes=45))
    hass, coord, rt0 = _make_coord(m, "ss", powers=[(1.5, 0.0), (1.5, 0.0)])
    coord._last_optimization = rt0
    coord._cut_action()
    m.plants._r11ar_dt.freeze(rt0 + timedelta(minutes=15, seconds=1))
    asyncio.run(coord._command_frequency())
    blank_keys = {k: v[0] for k, v in coord._freq_watchdog.last_due.items()}
    hass2, coord2, rt02 = _make_coord(m, "ds", powers=[(0.0, 2.0), (1.5, 0.0)])
    hass2.states.set("number.freq", m.FakeState("50", attributes={"min": 20, "max": 21, "step": 5.0}))
    coord2._last_optimization = rt02
    coord2._cut_action()
    ret2 = asyncio.run(coord2._command_frequency())
    return {
        "supported": True,
        "a_both_hz": both_hz, "a_after_both_space_step_in_dhw": after_both,
        "b_last_due_on_stale_step_cut": blank_keys,
        "c_heat_hz": heat_hz, "c_after_dhw_expire_in_dhw": after_expire,
        "d_inverted_bounds_returned": ret2, "d_commanded": coord2._freq_watchdog.commanded,
        "d_last_due": {k: v[0] for k, v in coord2._freq_watchdog.last_due.items()},
    }


def case_f7_power_sweep_cold_tank_repeat(m):
    """Cold-tank power sweep re-runs apply() and 5-writer tail every minute at head (1/1 at base)."""
    hass, coord, t0 = _make_coord(m, "ddsd", tank=40.0, powers=[(0.0, 2.0), (0.0, 2.0), (1.5, 0.0), (0.0, 2.0)])
    coord._current_state.dhw_start_hysteresis_k = 5.0
    coord._current_state.dhw_temperature = 40.0
    real_overlay = coord._overlay_boost
    active = [False]
    def overlaid(*a):
        real_overlay(*a)
        if active[0]:
            coord._current_action = {**coord._current_action, "mode": "system_identification", "kind": "power_sweep", "power": 3.0, "dhw_power": 0.0}
    coord._overlay_boost = overlaid
    counts = {"apply": 0, "tail": 0, "sweep_cold": [], "barred": [], "pending": []}
    real_apply = m.pump_arbiter.apply
    async def counted_apply(*a, **kw):
        counts["apply"] += 1
        return await real_apply(*a, **kw)
    m.pump_arbiter.apply = counted_apply
    real_tail = coord._async_step_tail
    async def counted_tail(*a, **kw):
        counts["tail"] += 1
        return await real_tail(*a, **kw)
    coord._async_step_tail = counted_tail
    async def run():
        held = m.pump_arbiter.state_for(coord)
        for minute in range(20, 26):
            now = t0 + timedelta(minutes=minute)
            m.plants._r11ar_dt.freeze(now)
            hass.states.get("sensor.tank").last_updated = now
            active[0] = True
            if minute == 20:
                coord._last_optimization = now
                coord._cut_action()
                await coord._actuate_plan()
            counts["sweep_cold"].append(m.pump_arbiter._sweep_tank_cold(coord.arbiter_inputs()))
            if hasattr(m.pump_arbiter, "barred"):
                counts["barred"].append(m.pump_arbiter.barred(coord, coord._pump_signals.plan_split(coord._current_action), coord._pump_signals))
            m.plants._r11ar_settle(hass)
            if held.wiring is not None:
                await m.pump_arbiter.supply_tick(held, held.wiring)
            counts["pending"].append(held.step_pending)
            m.plants._r11ar_settle(hass)
    asyncio.run(run())
    m.pump_arbiter.apply = real_apply
    return {**counts, "final_mode": hass.states.get("select.pump_mode").state}


def case_f8_real_sensor_no_options(m):
    """Real sensor.pump_mode (no options attr) is ignored under strict=True."""
    hass, coord, t0 = _make_coord(m, "sd", mode_entity="sensor.pump_mode", mode_options=None, powers=[(1.5, 0.0), (1.5, 0.0)])
    hass.states.get("sensor.pump_mode").state = "DHW"
    now = t0 + timedelta(minutes=15)
    m.plants._r11ar_dt.freeze(now)
    hass.states.get("sensor.tank").last_updated = now
    coord._last_optimization = now
    coord._cut_action()
    sig_strict = m.pump_mode.shown(hass.states.get("sensor.pump_mode"), coord._pump_signals, strict=True).key if hasattr(m.pump_mode, "shown") else "n/a"
    is_barred = m.pump_arbiter.barred(coord, (1.5, 0.0), coord._pump_signals) if hasattr(m.pump_arbiter, "barred") else "n/a"
    return {"sensor_has_options": "options" in hass.states.get("sensor.pump_mode").attributes,
            "shown_strict_key": sig_strict, "barred_when_sensor_reads_DHW": is_barred}


def _run_tree(tree: str):
    m = _setup(tree)
    out = {
        "F1_watchdog_blind_while_barred": case_f1_watchdog_blind_while_barred(m),
        "F2_reset_keeps_last_due": case_f2_reset_keeps_last_due(m),
        "F3_dhw_room_zero_raises_freq": case_f3_dhw_room_zero_raises_freq(m),
        "F4_cooling_not_barred": case_f4_cooling_not_barred(m),
        "F5_barred_mutates_rec": case_f5_barred_mutates_rec(m),
        "F6_last_due_edges": case_f6_last_due_edges(m),
        "F7_power_sweep_cold_tank_repeat": case_f7_power_sweep_cold_tank_repeat(m),
        "F8_real_sensor_no_options": case_f8_real_sensor_no_options(m),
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
