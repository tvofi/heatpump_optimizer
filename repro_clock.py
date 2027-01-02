"""Adversarial repro script: clock jumps, ShadowLedger future/stale days, C6 wish expiry, DST.

Run from worktree root:
    PYTHONPATH=tests/hastub:tests:custom_components python3 repro_clock.py
"""
from __future__ import annotations

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from harness import UTC
from heatpump_optimizer import room_actuation as ra, zone_groups as zg
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalParameters

NOW = datetime(2027, 1, 2, 12, 0, tzinfo=UTC)


def _group(gid: str, eid: str, share: float = 1.0) -> zg.ZoneGroupSpec:
    return zg.ZoneGroupSpec(
        group_id=gid, label=gid, rooms=(eid,),
        thermal_mass_kwh_per_k=2.0, ua_share=0.05, emitter_share=share,
        actuation_slot=zg.ZoneActuationSlot(climate_entities=(eid,), control_mode="climate", min_flow_share=share),
    )


def _reading(gid: str, eid: str, reported_c: float | None, air_c: float | None = 20.0, **kw) -> ra.ActuationReading:
    d = dict(
        group_id=gid, entity_id=eid, reported_c=reported_c, air_c=air_c,
        air_fresh=True, answers=True, hvac_mode="heat", off=False, delivers=True,
        step_k=0.5, therm_min_c=10.0, therm_max_c=30.0,
    )
    d.update(kw)
    return ra.ActuationReading(**d)


def main() -> None:
    print("=== REPRO: CLOCK, DST, WISH EXPIRY, SHADOW LEDGER ===")

    # C1: PersonWish NEVER expires at boundary because st.standing.written stays old!
    g1 = _group("r1", "climate.r1", 1.0)
    rs = ra.RoomState("r1", "climate.r1", status="planned", found_c=21.0, command_c=22.0, written_device_c=22.0, before_c=21.0)
    rs.hydrate_standing()
    rs.standing.kept = True
    # Person sets 12.0 at 12:00 (held until 22:00)
    d1 = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 12.0)}, {"r1": rs}, {"r1": 22.0}, {"r1": (21.5, 24.0)}, NOW)
    # Boundary arrives: 22:01 (wish expired!), thermostat still sits at 12.0
    after_boundary = datetime(2027, 1, 2, 22, 1, tzinfo=UTC)
    d2 = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 12.0)}, d1.states, {"r1": 22.0}, {"r1": (21.5, 24.0)}, after_boundary)
    # Next morning boundary: 06:01
    next_morning = datetime(2027, 1, 3, 6, 1, tzinfo=UTC)
    d3 = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 12.0)}, d2.states, {"r1": 22.0}, {"r1": (21.5, 24.0)}, next_morning)
    print(f"[C1] Wish expiry: t=12:00 until={d1.states['r1'].wish.until.isoformat()}, "
          f"t=22:01 status={d2.states['r1'].status} new_until={d2.states['r1'].wish.until.isoformat() if d2.states['r1'].wish else None}, "
          f"t=06:01 status={d3.states['r1'].status} -> "
          f"{'DEFECT (wish re-triggers forever!)' if d3.states['r1'].status == 'person' else 'OK'}")

    # C2: Person moving setpoint back to old standing.written leaves wish stuck at 12.0!
    d_back = ra.decide((g1,), {"r1": _reading("r1", "climate.r1", 22.0)}, d1.states, {"r1": 22.0}, {"r1": (21.5, 24.0)}, NOW + timedelta(minutes=10))
    print(f"[C2] Person turned thermostat 12.0->22.0 (matching old written): status={d_back.states['r1'].status}, "
          f"planned={d_back.planned_setpoints['r1']} (expected 22.0!) -> "
          f"{'DEFECT (stale wish overrides live reading!)' if d_back.planned_setpoints['r1'] == 12.0 else 'OK'}")

    # C3: ShadowLedger.from_dict does not prune future-dated days -> drops TODAY's real day!
    raw_future = {
        "bindings": "b1",
        "days": [{"day": f"2027-01-{12 + i:02d}", "run_finished": True, "gain_fraction": 0.05, "emitter_confirmed": True} for i in range(10)],
    }
    led = ra.ShadowLedger.from_dict(raw_future)
    ok_today = led.record_day(ra.ShadowDay("2027-01-02", True, 0.05, True), today="2027-01-02")
    kept_days = [d.day for d in led.window()]
    print(f"[C3] 10 future days loaded from store + record_day('2027-01-02'): returned={ok_today}, "
          f"today_kept={'2027-01-02' in kept_days}, first_kept={kept_days[0]} -> "
          f"{'DEFECT (future days evict today!)' if '2027-01-02' not in kept_days else 'OK'}")

    # C4: ShadowLedger string compare (unvalidated non-ISO) + stale calendar days
    led_bad = ra.ShadowLedger(bindings="b1")
    non_iso = led_bad.record_day(ra.ShadowDay("2027-2-01", True, 0.05, True), today="2027-10-01")
    led_old = ra.ShadowLedger(bindings="b1")
    for i in range(7):
        led_old.record_day(ra.ShadowDay(f"2026-10-{i + 1:02d}", True, 0.05, True), today="2027-01-02")
    print(f"[C4a] record_day('2027-2-01', today='2027-10-01'): accepted={non_iso} (lex compare thinks '2'>'1'!)")
    print(f"[C4b] 7 days from Oct 2026 (90 days old): counted_days={led_old.counted_days()} -> "
          f"{'DEFECT (counts old records, not last 10 calendar days!)' if led_old.counted_days() == 7 else 'OK'}")

    # C5: _clamp_wish_clock extends hold on moderate backward jump (< elapsed) and resets infinitely on repeated >60s jumps
    w = ra.PersonWish(value_c=19.0, set_at=NOW, until=NOW + timedelta(hours=3))
    # 2h into hold, clock jumps back 1h to NOW+1h -> elapsed=+1h >= -60s -> unclamped -> 2h left (4h real wait!)
    w_mod = ra._clamp_wish_clock(w, NOW + timedelta(hours=1))
    # Repeated jump back 2h -> always grants full fresh 3h hold!
    w_rep = ra._clamp_wish_clock(w, NOW - timedelta(hours=2))
    w_rep2 = ra._clamp_wish_clock(w_rep, NOW - timedelta(hours=4))
    print(f"[C5] _clamp_wish_clock: moderate jump (2h in, back 1h) until={w_mod.until.isoformat()} (unchanged); "
          f"repeated back-jumps reset until={w_rep2.until.isoformat()} (hold={(w_rep2.until - w_rep2.set_at).total_seconds()/3600:.1f}h from new now)")

    # C6: DST 23h/25h transitions incl. ambiguous/non-existent boundary hours (02:30 Europe/Stockholm)
    sth = ZoneInfo("Europe/Stockholm")
    spring = datetime(2027, 3, 28, 0, 30, tzinfo=sth)  # spring forward 02:00 -> 03:00
    fall = datetime(2027, 10, 31, 0, 30, tzinfo=sth)   # fall back 03:00 -> 02:00
    b_sp = ra.next_boundary(spring, day_start_hour=2.5, night_start_hour=22.0, min_hold_h=2.0)
    b_fa = ra.next_boundary(fall, day_start_hour=2.5, night_start_hour=22.0, min_hold_h=2.0)
    sp_h = (b_sp.astimezone(UTC) - spring.astimezone(UTC)).total_seconds() / 3600.0
    fa_h = (b_fa.astimezone(UTC) - fall.astimezone(UTC)).total_seconds() / 3600.0
    print(f"[C6] DST boundary at 02:30: spring={b_sp} (+{sp_h:.2f}h UTC), fall={b_fa} (+{fa_h:.2f}h UTC) -> "
          f"{'OK' if (sp_h >= 2.0 and fa_h >= 2.0) else 'DEFECT'}")

    # C7: house_entry_reason override_active exits immediately after 1 no_run day
    cfg_ok = EntryConfig.from_mapping({"pump_duty_mode": "control", "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"})
    params = ThermalParameters(mixing_valve_mode="none", zone_groups=(g1,))
    em = ra.EmitterEvidence(1.0, True)
    led_ov = ra.ShadowLedger(bindings="b1", override_active=True)
    why_empty, _ = ra.house_entry_reason(params, cfg_ok, led_ov, em, cooling=False, already_active=True, start_override=True)
    led_ov.record_day(ra.ShadowDay("2027-01-02", False, 0.0, False))
    why_one_norun, _ = ra.house_entry_reason(params, cfg_ok, led_ov, em, cooling=False, already_active=True, start_override=True)
    print(f"[C7] override_active=True: empty={why_empty!r}, after 1 no_run day={why_one_norun!r} -> "
          f"{'DEFECT (single no_run day drops override with no_gain!)' if why_one_norun == 'no_gain' else 'OK'}")


if __name__ == "__main__":
    main()
