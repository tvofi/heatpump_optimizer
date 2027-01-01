"""V2 of D17-s3-05, -06, -75 (the two notification blueprints, YAML unchanged, run by the finder's small engine bp.py).
receipt_*: share of month-closing receipts the default blueprint sends, over coordinator intervals 5/15/30/60 min and zones UTC and
  Europe/Stockholm; and the clock window in which a receipt would be sent (sweep of 24 h, 15 min).
reload_*: notifications for one override over 3 apply_schedule calls (each reloads the entry, as HA's options listener does) and over a
  reload in which the plan sensor is read from HA's restored "unavailable" state; null: same entry, 3 solves.
replace_*: notifications when the slots change under one expires_at, with the default expiry 10 min later, and for 0 changes.
Baseline 9b111749."""
from common import *  # noqa: F403
import bp
from zoneinfo import ZoneInfo


async def receipt(step, zone):
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo(zone); fresh()
    r = await Rig(price=lambda t: .8, t0=datetime(2026, 1, 31, 21, 52, tzinfo=ZoneInfo(zone))).start(); a = bp.Automation("notifications.yaml", lambda: dt_util.now(), notify_entity="notify.me"); at = []
    for _ in range(int(240 / step)):
        await r.cycle(step)
        for t, d in r.hass.fired:
            if "receipt" in t: at.append(dt_util.now().strftime("%d %H:%M")); a.event(t, d)
        r.hass.fired = []
    print(f"  {zone} every {step} min: fired {at}"); return len(at), len(a.take())


async def rcpt():
    n = [await receipt(s, z) for s, z in ((5, "UTC"), (15, "Europe/Stockholm"), (30, "UTC"), (60, "Europe/Stockholm"))]
    res("receipt_fired", sum(x[0] for x in n), "count"); res("receipt_sent", sum(x[1] for x in n), "count")


async def sweep():
    t = [datetime(2026, 2, 1, tzinfo=timezone.utc)]; ok = []
    a = bp.Automation("notifications.yaml", lambda: t[0], notify_entity="notify.me"); d = {"month": "2026-01", "total_sek": 900.0, "saving_sek": 50.0, "saving_pct": 5.0, "currency": "SEK", "saving_wood_cost": None, "entry_id": "e1"}
    for i in range(96):
        a.event("heatpump_optimizer_monthly_receipt", d); ok += [t[0].strftime("%H:%M")] if a.take() else []; t[0] += timedelta(minutes=15)
    res("receipt_sent_slots_of_96", len(ok), "count"); print("  first/last sent", ok[:1], ok[-1:])

E = lambda a, r: next(e for e in r.ents.values() if e.entity_id == a.inputs["plan_sensor"])  # noqa: E731
step = lambda a, r: a.state(a.inputs["plan_sensor"], bp.snap(E(a, r)))  # noqa: E731


async def begin(**d):
    fresh(); r = Rig(price=lambda t: .8, t_out=5.0); r.vals["sensor.indoor"] = ("22", "°C"); await r.start(); a = bp.Automation("notify_on_manual_plan.yaml", lambda: r.now); step(a, r)
    await r.call("apply_manual_plan", d or {"space_slots": []}); await r.settle(); step(a, r); res("first", len(a.take()), "count"); return r, a


async def reload_():
    r, a = await begin(); await r.cycle(15, 3); step(a, r); res("reload_null_solves", len(a.take()), "count"); n = 0
    for v in (20.5, 21.0, 21.5):
        r.now += timedelta(minutes=20); await r.call("apply_schedule", {"comfort_temp_day": v}); a.state(a.inputs["plan_sensor"], bp.Snap("unavailable", {"restored": True})); await r.reload(); step(a, r); n += len(a.take())
    res("reload_repeats_over_3_schedule_edits", n, "count")


async def replace_():
    t = lambda r, i: (r.now.replace(minute=0) + timedelta(hours=i)).isoformat()  # noqa: E731
    exp = (T0 + timedelta(hours=10)).isoformat(); z = lambda *h: [{"start": (T0.replace(minute=0) + timedelta(hours=i)).isoformat(), "end": (T0.replace(minute=0) + timedelta(hours=i + 1)).isoformat()} for i in h]  # noqa: E731
    r, a = await begin(space_slots=z(1, 2), expires_at=exp); m0 = dict(E(a, r).extra_state_attributes["manual_override"]); await r.call("apply_manual_plan", {"space_slots": z(4, 5), "expires_at": exp}); await r.settle(); step(a, r)
    m1 = E(a, r).extra_state_attributes["manual_override"]; print("  slots", str(m0.get("space_slots"))[:90], "->", str(m1.get("space_slots"))[:90], m0["expires_at"], m1["expires_at"]); res("replace_same_expiry_notified", len(a.take()), "count")
    r, a = await begin(space_slots=z(1, 2)); r.now += timedelta(minutes=10); r.touch(); await r.call("apply_manual_plan", {"space_slots": z(4, 5)}); await r.settle(); step(a, r); res("replace_default_expiry_notified", len(a.take()), "count")
    r, a = await begin(space_slots=z(1, 2)); await r.call("apply_manual_plan", {"space_slots": z(4, 5)}); await r.settle(); step(a, r); res("replace_default_expiry_same_minute_notified", len(a.take()), "count")

go({"receipt": rcpt, "sweep": sweep, "reload": reload_, "replace": replace_})
