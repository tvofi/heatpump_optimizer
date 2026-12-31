"""D4-s2: with its shipped defaults the notifications blueprint never delivers the monthly receipt it switches on.

METRIC: month closes, of 12, whose receipt event leads to a sent message, when the real rollover, notifier and blueprint
  YAML run a 30-minute cycle across each month end; and standing alarms that begin in quiet hours and are never sent.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/quiet_drop.py
EXPECTED: receipts_fired=12, receipts_sent_default=0/12, receipts_sent_no_quiet=12/12, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6.
INSTRUMENTED: ledger:roll_receipts, notifier:Notifier.handle, blueprints/automation/notifications.yaml
PERTURBATION: --perturb ends the default quiet hours at 00:00 -> the receipts are sent (0 -> 12).
NULL CONTROL: quiet hours off (start == end), the blueprint's own documented way: 12 of 12 are sent.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig, bp
from datetime import datetime, timedelta
from types import SimpleNamespace as NS
from heatpump_optimizer import ledger as led, notifier
END = {"quiet_end": "00:00:00"} if "--perturb" in sys.argv else {}
def make_notifier(events, clock):
    hass = rig.FakeHass()
    hass.bus = NS(async_fire=lambda e, d=None, **k: events.append((clock[0], e, d)))
    n = notifier.Notifier(hass, "e1", lambda c: c.close()); n._baseline = False
    return n
def run_months(phase):
    """Every event the notifier fires over 12 month ends, cycles every 30 min starting ``phase`` minutes past."""
    events, clock = [], [None]
    n = make_notifier(events, clock)
    book, reports = led.MonthlyLedger(), {}
    for m in range(1, 13):
        first = datetime(2026 + (m == 12), m % 12 + 1, 1, tzinfo=bp.TZ)
        t = first - timedelta(hours=6) + timedelta(minutes=phase)
        while t < first + timedelta(hours=14):
            clock[0] = t
            month = t.strftime("%Y-%m")
            reports, _ = led.roll_receipts(book, reports, month, lambda k: {"month": k, "total_sek": 812.0, "lines": {}})
            book.add(t, "space", kwh=1.0, sek=1.5)
            n.handle({"insight": {"monthly_report": reports[max(reports)] if reports else None}, "currency": "SEK",
                      "savings_months": [{"month": k, "savings_sek": 140.0, "savings_pct": 15.0} for k in reports]})
            t += timedelta(minutes=30)
    return events
def sent(events, **inputs):
    auto = bp.load("notifications", notify_entity="notify.phone", **inputs)
    return [m for when, e, d in events for m in bp.Run(when).automation(auto, NS(event=NS(event_type=e, data=d)))]
rows = []
for phase in (0, 5, 10, 17, 25):
    ev = run_months(phase)
    d, off = sent(ev, **END), sent(ev, quiet_start="22:00:00", quiet_end="22:00:00")
    rows.append((len(ev), len(d), len(off)))
    print(f"CELL cycle phase {phase} min: fired={len(ev)} at {sorted({w.strftime('%H:%M') for w, _, _ in ev})} sent default={len(d)} sent quiet-off={len(off)}")
print("SAMPLE", off[0])
# standing alarms: begin at each hour and last 24 h; the plan and the inputs stay bad all along
lost = {"input": 0, "plan": 0}
for hour in range(24):
    events, clock = [], [None]; n = make_notifier(events, clock)
    start = datetime(2026, 3, 10, hour, 0, tzinfo=bp.TZ)
    for i in range(48):
        clock[0] = start + timedelta(minutes=30 * i)
        n.handle({"input_problems": [{"input": "indoor_temp_entity", "entity_id": "sensor.i", "age_minutes": 90.0 + 30 * i, "max_age_minutes": 60.0,
                                      "status": "stale", "problem": "stale"}], "plan_stale": True, "plan_age_minutes": 120.0 + 30 * i})
    kinds = [m["title"] for m in sent(events, **END)]
    if hour == 0: print("EVENTS", [(e, d) for _, e, d in events])
    lost["input"] += any("input_stale" in e for _, e, _ in events) and not any("input" in k for k in kinds)
    lost["plan"] += any("plan_stale" in e for _, e, _ in events) and not any("plan" in k for k in kinds)
print(f"RESULT receipts_fired={rows[0][0]} count")
print(f"RESULT receipts_sent_default={rows[0][1]}/12 count")
print(f"RESULT receipts_sent_no_quiet={rows[0][2]}/12 count")
print(f"RESULT phases_with_zero_sent={sum(1 for r in rows if r[1] == 0)}/{len(rows)} count")
print(f"RESULT day_long_input_alarm_never_sent={lost['input']}/24 start-hours")
print(f"RESULT day_long_plan_alarm_never_sent={lost['plan']}/24 start-hours")
rig.tail()
