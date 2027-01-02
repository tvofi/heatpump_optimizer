"""Standalone adversarial reproduction harness for R13-NOTICES.

Run with:
  PYTHONPATH=custom_components:tests:tests/hastub python3 repro_notices.py <base|head>
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import hastub  # noqa: F401
from homeassistant.helpers import issue_registry as ir


class _FakeEntries:
    def __init__(self, entries):
        self._entries = entries

    def async_entries(self, domain):
        return list(self._entries)


class _FakeHass:
    def __init__(self, entries=()):
        self.issues = []
        self.issues_ignored = set()
        self.config_entries = _FakeEntries(entries)


class _FakeEntry:
    def __init__(self, entry_id, disabled_by=None, title="Home"):
        self.entry_id = entry_id
        self.disabled_by = disabled_by
        self.title = title


class _FakeStore:
    def __init__(self, unread=False):
        self._unread = unread

    def keeps_document(self):
        return self._unread


def _run_base():
    from heatpump_optimizer import issues, setpoint_check
    has_adopt = hasattr(issues, "adopt")
    has_withdraw = hasattr(issues, "withdraw")
    has_settle = hasattr(issues, "settle")
    has_notice_id = hasattr(issues, "notice_id")
    print(
        f"[BASE] adopt={has_adopt} withdraw={has_withdraw} settle={has_settle} "
        f"notice_id={has_notice_id} Finding={hasattr(setpoint_check, 'Finding')}"
    )


def _run_head():
    from heatpump_optimizer import arbiter_record, const, issues, power_guard, running_cycle, whatif

    # --- N1: adopt() skips disabled entry A, hands to enabled entry B, deletes unscoped original!
    ent_a = _FakeEntry("entry_a", disabled_by="user")
    ent_b = _FakeEntry("entry_b", disabled_by=None)
    hass = _FakeHass([ent_a, ent_b])
    ir.async_create_issue(
        hass, const.DOMAIN, "cop_degradation", is_fixable=False, is_persistent=True,
        severity=ir.IssueSeverity.WARNING, translation_key="cop_degradation", translation_placeholders={},
    )
    issues.adopt(hass)
    ids_n1 = sorted(i[1] for i in hass.issues)
    # B has clean store with cop_degradation=False -> settle clears B's copy
    issues.settle(hass, ent_b, {}, lambda: {"cop_degradation": (False, _FakeStore(unread=False))})
    ids_n1_after = sorted(i[1] for i in hass.issues)
    print(f"[N1] adopt w/ disabled A & enabled B -> after_adopt={ids_n1} after_B_settle={ids_n1_after}")

    # --- N2a: adopt() copies a deleted entry's dismissed inactive notice onto every live entry!
    ent_live = _FakeEntry("live_entry", disabled_by=None)
    hass = _FakeHass([ent_live])
    old_id = "setup_check_tank_level_dhw_12345678_deleted_entry"
    ir.async_create_issue(
        hass, const.DOMAIN, old_id, is_fixable=False, is_persistent=False, active=False,
        severity=ir.IssueSeverity.WARNING, translation_key="setup_check_tank_level", translation_placeholders={},
    )
    ir.async_ignore_issue(hass, const.DOMAIN, old_id, True)
    issues.adopt(hass)
    ids_n2a = [(i[1], (const.DOMAIN, i[1]) in hass.issues_ignored) for i in hass.issues]
    print(f"[N2a] deleted entry's dismissed setup_check after adopt -> {ids_n2a}")

    # --- N2b: adopt() hands over dismissed inactive non-persistent notice, then Cycle 1 settle() deletes it and erases dismissed_version!
    ent_live = _FakeEntry("live_entry", disabled_by=None)
    hass = _FakeHass([ent_live])
    ir.async_create_issue(
        hass, const.DOMAIN, "price_feed_stale", is_fixable=False, is_persistent=False, active=False,
        severity=ir.IssueSeverity.WARNING, translation_key="price_feed_stale", translation_placeholders={"error": "timeout"},
    )
    ir.async_ignore_issue(hass, const.DOMAIN, "price_feed_stale", True)
    issues.adopt(hass)
    after_adopt_ignored = (const.DOMAIN, "price_feed_stale_live_entry") in hass.issues_ignored
    after_adopt_active = ir.async_get(hass).issues[(const.DOMAIN, "price_feed_stale_live_entry")].active
    issues.settle(hass, ent_live, {}, lambda: {})
    after_settle_present = (const.DOMAIN, "price_feed_stale_live_entry") in ir.async_get(hass).issues
    after_settle_ignored = (const.DOMAIN, "price_feed_stale_live_entry") in hass.issues_ignored
    # Price outage recurs in Cycle 2: user's dismissal is gone!
    issues.set_issue(hass, "price_feed_stale", True, placeholders={"error": "timeout"}, entry_id="live_entry")
    after_recur_ignored = (const.DOMAIN, "price_feed_stale_live_entry") in hass.issues_ignored
    print(
        f"[N2b] dismissed non-persistent notice: after_adopt(active={after_adopt_active},ignored={after_adopt_ignored}) "
        f"-> after_settle(present={after_settle_present},ignored={after_settle_ignored}) -> after_recur_ignored={after_recur_ignored}"
    )

    # --- N3: withdraw("home") collides with "home_2" notices and leaves _HANDED entry behind!
    ent_1 = _FakeEntry("home")
    ent_2 = _FakeEntry("home_2")
    hass = _FakeHass([ent_1, ent_2])
    issues.set_issue(hass, "solve_failures", True, persistent=True, entry_id="home")
    issues.set_issue(hass, "solve_failures", True, persistent=True, entry_id="home_2")
    issues.create_issue(hass, const.DOMAIN, f"store_version_{const.DOMAIN}_home_2_learned", is_fixable=False)
    issues._HANDED.setdefault(hass, set()).add("dhw_legionella_unreachable_home")
    issues.withdraw(hass, "home")
    remaining = sorted(i[1] for i in hass.issues)
    handed_left = sorted(issues._HANDED.get(hass, set()))
    print(f"[N3] withdraw('home') -> remaining={remaining} handed_left={handed_left}")

    # --- N5: FloorReturnWatch.handle() with input_problems=None after reload lets settle() clear floor_return_silent
    ent_f = _FakeEntry("e1")
    hass = _FakeHass([ent_f])
    t0 = datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc)
    issues.set_issue(hass, issues.ISSUE_FLOOR_RETURN_SILENT, True, placeholders={"entity_id": "sensor.fr", "minutes": "60"}, entry_id="e1")
    issues.release(hass, "e1")
    issues.settle(hass, ent_f, {"input_problems": None}, lambda: {})
    n5_after = (const.DOMAIN, f"{issues.ISSUE_FLOOR_RETURN_SILENT}_e1") in ir.async_get(hass).issues
    print(f"[N5] floor_return_silent after reload + input_problems=None settle -> still_up={n5_after}")

    # --- N6: power_guard.throttled() and whatif.limited_answer() bypass cooldown on clock setback
    pg = power_guard.GuardState()
    pg._last_event = t0
    pg_back = pg.throttled(t0 - timedelta(seconds=1))
    pg_fwd = pg.throttled(t0 + timedelta(seconds=1))
    wi = whatif.WhatIfState()
    wi.last_at = t0
    wi.last_answer = {"ok": True}
    wi_back = whatif.limited_answer(wi, t0 - timedelta(seconds=1))
    wi_fwd = whatif.limited_answer(wi, t0 + timedelta(seconds=1))
    print(
        f"[N6] MIN_EVENT_SPACING_S={power_guard.MIN_EVENT_SPACING_S} "
        f"SIMULATE_MIN_INTERVAL_SECONDS={whatif.SIMULATE_MIN_INTERVAL_SECONDS} | "
        f"clock -1s: power_guard.throttled={pg_back} (fwd+1s={pg_fwd}), "
        f"whatif.limited_answer={wi_back} (fwd+1s={wi_fwd is not None})"
    )

    # --- N7: note_shortened() keeps solve_shortened over reload when 1 <= in_a_row < 48 (contradicts docstring)
    ent_s = _FakeEntry("s1")
    hass = _FakeHass([ent_s])
    issues.note_shortened(hass, "s1", issues.SHORTENED_NOTICE_AFTER)
    issues.release(hass, "s1")
    issues.note_shortened(hass, "s1", 1)
    issues.settle(hass, ent_s, {}, lambda: {})
    n7_kept = (const.DOMAIN, "solve_shortened_s1") in ir.async_get(hass).issues
    print(f"[N7] solve_shortened after reload with in_a_row=1 -> still_up={n7_kept}")

    # --- N8: judge_ignored() does not clear resolved entity while another slot is in held.retry
    ent_j = _FakeEntry("j1")
    hass = _FakeHass([ent_j])
    issues.set_issue(hass, arbiter_record.ISSUE_IGNORED, True, placeholders={"entity": "number.space"}, entry_id="j1")
    issues.release(hass, "j1")
    arb = arbiter_record.ArbiterState()
    arbiter_record.keep_ignored(arb, hass, "j1", True)
    arb.retry["mode"] = t0 + timedelta(minutes=5)
    arbiter_record.judge_ignored(arb, hass, "j1", {"number.space"}, ["number.space"])
    n8_up = (const.DOMAIN, f"{arbiter_record.ISSUE_IGNORED}_j1") in ir.async_get(hass).issues
    print(f"[N8] judge_ignored(taken={{'number.space'}}, other slot retrying) -> still_up={n8_up}")

    # --- Sanity check: RunningCycle.bound + arbiter_record.waiting on clock setback
    rc = running_cycle.RunningCycle(started=t0)
    b_back = rc.bound(t0 - timedelta(hours=2), t0)
    b_after = rc.bound(t0 - timedelta(hours=1), t0)
    arb2 = arbiter_record.ArbiterState()
    arb2.retry["space_setpoint"] = t0 + timedelta(minutes=5)
    w_back = arb2.waiting("space_setpoint", t0 - timedelta(hours=1), timedelta(minutes=5))
    w_due = arb2.retry["space_setpoint"]
    print(f"[OK] RunningCycle.bound setback: {b_back.isoformat()} then {b_after.isoformat()}; waiting={w_back} clamped_due={w_due.isoformat()}")


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    print(f"=== repro_notices ({label}) ===")
    if label == "base":
        _run_base()
    else:
        _run_head()


if __name__ == "__main__":
    main()
