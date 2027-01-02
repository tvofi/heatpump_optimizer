"""Independent adversarial reproducers for R13-MESSAGE-PATH."""
from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from harness import FakeHass

from heatpump_optimizer import cold_watch, issues, messages, notifier
from heatpump_optimizer.store_schema import admitted

print("== 1. cold_watch STALLED reset on day/night setback ==")
t0 = datetime(2026, 1, 10, 8, 0, tzinfo=timezone.utc)

def sim_dead_pump(night_floor: float | None):
    c = cold_watch.Cold()
    for h in range(10):
        c = cold_watch.step(c, t0 + timedelta(hours=h), 16.0, 16.0)
    for h in range(10, 160):
        hod = (8 + h) % 24
        fl = 20.0 if (night_floor is None or 6 <= hod < 22) else night_floor
        c = cold_watch.step(c, t0 + timedelta(hours=h), 14.5, fl)
        if c.standing:
            return h - 10
    return None

print(f"  constant_20C_fires_at_h={sim_dead_pump(None)}")
print(f"  day20_night19_fires_at_h={sim_dead_pump(19.0)}")
print(f"  day20_night19p5_fires_at_h={sim_dead_pump(19.5)}")

print("== 2. Outbox.held_back DST transitions (fall-back resend + spring-forward drop) ==")
tz = ZoneInfo("Europe/Stockholm")
# Normal 24 h day (2026-10-23 -> 2026-10-24)
ob_n = notifier.Outbox({"plan_stale": notifier.Told("stale", datetime(2026, 10, 23, 7, 30, tzinfo=tz), 1)})
print("  normal_day_0730_resent=", ob_n.held_back(
    datetime(2026, 10, 23, 22, 0, tzinfo=tz), datetime(2026, 10, 24, 7, 0, tzinfo=tz),
    None, datetime(2026, 10, 23, 7, 0, tzinfo=tz)))
# DST fall-back 25 h day (2026-10-24 -> 2026-10-25): daytime 07:30 message falsely resent
ob_fb = notifier.Outbox({"plan_stale": notifier.Told("stale", datetime(2026, 10, 24, 7, 30, tzinfo=tz), 1)})
print("  dst_fallback_0730_resent=", ob_fb.held_back(
    datetime(2026, 10, 24, 22, 0, tzinfo=tz), datetime(2026, 10, 25, 7, 0, tzinfo=tz),
    None, datetime(2026, 10, 24, 7, 0, tzinfo=tz)))
# DST spring-forward 23 h day (2026-03-28 -> 2026-03-29): missed quiet-hours 06:30 message dropped
ob_sf = notifier.Outbox({"plan_stale": notifier.Told("stale", datetime(2026, 3, 28, 6, 30, tzinfo=tz), 1)})
print("  dst_springforward_missed_0630_returned=", ob_sf.held_back(
    datetime(2026, 3, 28, 22, 0, tzinfo=tz), datetime(2026, 3, 29, 7, 0, tzinfo=tz),
    None, datetime(2026, 3, 27, 7, 0, tzinfo=tz)))

print("== 3. Notifier.messages_held advances reader cursor across unrequested groups ==")
hass3 = FakeHass()
hass3.config.language = "en"
n3 = notifier.Notifier(hass3, "e1", lambda coro: asyncio.create_task(coro), "Home")
t_q0 = datetime(2026, 1, 10, 22, 0, tzinfo=timezone.utc)
t_q1 = datetime(2026, 1, 11, 2, 0, tzinfo=timezone.utc)
t_q2 = datetime(2026, 1, 11, 7, 0, tzinfo=timezone.utc)
issues.set_issue(hass3, "plan_below_comfort_floor", True, entry_id="e1", placeholders={"name": "Home", "shortfall": "1.0"})
issues.set_issue(hass3, "valve_target_above_comfort", True, entry_id="e1")
n3._outbox.told["plan_below_comfort_floor"] = notifier.Told("up", t_q1, 1)
n3._outbox.told["valve_target_above_comfort"] = notifier.Told("up", t_q1, 1)

async def run_m3():
    first = n3.messages_held(t_q0, t_q2, ["house"], "automation.notify")
    second = n3.messages_held(t_q0, t_q2, ["settings"], "automation.notify")
    n3_empty = notifier.Notifier(hass3, "e2", lambda coro: asyncio.create_task(coro), "Home2")
    n3_empty._outbox.told["valve_target_above_comfort"] = notifier.Told("up", t_q1, 1)
    issues.set_issue(hass3, "valve_target_above_comfort", True, entry_id="e2")
    empty_first = n3_empty.messages_held(t_q0, t_q2, [], "automation.notify")
    after_empty = n3_empty.messages_held(t_q0, t_q2, ["settings"], "automation.notify")
    await asyncio.sleep(0)
    print("  first_house=", [m["id"] for m in first], "second_settings=", [m["id"] for m in second])
    print("  empty_first=", empty_first, "after_empty=", [m["id"] for m in after_empty])

asyncio.run(run_m3())

print("== 4. notifier._held_floor reads index 0 even when zone 0 is unheated ==")
payload4 = {
    "min_temperature": 20.0,
    "mode": "auto",
    "horizon": {"t": ["2026-01-10T12:00:00+00:00"], "room": [17.0], "space_reason": ["pump_mode"]},
}
occ4 = notifier._comfort(payload4, lambda _dt: (15.0, 20.0))["comfort"]
occ4_ctrl = notifier._comfort(payload4, lambda _dt: (20.0, 15.0))["comfort"]
print("  zone0_unheated_15_zone1_heated_20_room_17: kept=", occ4.kept, "slight=", occ4.slight, "told=", occ4.told)
print("  control_zone0_heated_20_room_17: kept=", occ4_ctrl.kept, "slight=", occ4_ctrl.slight, "told=", occ4_ctrl.told)

print("== 5. Notifier._message picks ids[0] button/url when group mixes event and notice ==")
hass5 = FakeHass()
hass5.config.language = "en"
n5 = notifier.Notifier(hass5, "e5", lambda coro: None, "Home5")
issues.set_issue(hass5, "solve_failures", True, entry_id="e5")
n5._seen["plan_stale"] = {"plan_stale": notifier.Occurrence(notifier.EVENT_PLAN_STALE, "stale", {"age_minutes": 120}, (("message_plan_stale", {"age": "120"}),))}
n5._outbox.told["plan_stale"] = notifier.Told("stale", t_q1, 1)
n5._outbox.told["solve_failures"] = notifier.Told("up", t_q1, 1)
bundles = messages.due({"plan_stale": "stale", "solve_failures": "up"}, {})
print("  due_bundle=", bundles, "ev_first_url=", n5._message(bundles[0])["url"], "nt_first_url=", n5._message(["solve_failures", "plan_stale"])["url"])

print("== 6. issues.up_now and issues.withdraw substring collisions ==")
hass6 = FakeHass()
issues.create_issue(hass6, "heatpump_optimizer", "store_version_heat_2_learned", is_persistent=True)
issues.create_issue(hass6, "heatpump_optimizer", "house_cold", entry_id="a_b", is_persistent=False)
print("  up_now_for_heat_sees_heat_2=", "store_version_heat_2_learned" in issues.up_now(hass6, "heat"))
issues.withdraw(hass6, "a")
print("  after_withdraw_a_entry_a_b_still_exists=", issues.row(hass6, "house_cold", "a_b") is not None)

print("== 7. store_schema.admitted on notifier payload ==")
dump7 = {
    "sent": {"comfort": "at_risk"},
    "told": {"comfort": notifier.Told("at_risk", t_q1, 1).as_record(), "old": notifier.Told("up", None, 1).as_record()},
    "read": {"automation.notify": t_q2.isoformat()},
    "cold": cold_watch.dump(cold_watch.step(cold_watch.Cold(), t0, 18.0, 20.0)),
}
print("  admitted_notifier=", admitted("notifier", dump7))

print("== 8. Check services count vs README.md:804 ==")
import re
from pathlib import Path
svc_src = Path("custom_components/heatpump_optimizer/services.py").read_text(encoding="utf-8")
admin_n = len(re.findall(r"async_register_admin_service\(", svc_src))
open_n = len(re.findall(r"hass\.services\.async_register\(", svc_src))
readme = Path("README.md").read_text(encoding="utf-8").splitlines()
print(f"  services: admin={admin_n} open={open_n} total={admin_n + open_n}")
print(f"  README:804: {readme[803]!r}")
