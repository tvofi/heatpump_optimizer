"""Reviewer probe: a wood month booked before the fuel line existed (no
FUEL_BASIS_META, no fuel line), read with wood configured and removed."""
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import ledger
from heatpump_optimizer.ledger import FUEL_BASIS_META

def month(heated_pattern, plan=True):
    led = ledger.MonthlyLedger()
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(400):
        snap = {"baseline_kw": 2.0, "wood_heated": heated_pattern(i)}
        if plan:
            snap["power"] = 1.6
        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0, snap, 0.4, 0.25)
    led.months["2026-01"]["meta"].pop(FUEL_BASIS_META, None)  # main's month: no fuel basis
    return led

now = datetime(2026, 2, 10, tzinfo=timezone.utc)
cases = {
    "preline_mixed_fire": month(lambda i: i % 2 == 0),
    "preline_all_fire": month(lambda i: True),
    "preline_all_fireless": month(lambda i: False),
    "preline_mixed_noplan": month(lambda i: i % 2 == 0, plan=False),
}
keys = ("savings_sek", "saving_wood_cost", "calibration_basis", "meter_calibration", "fuel_sek")
for name, led in cases.items():
    for w in (True, False):
        row = led.savings_months(now, wood_configured=w)[0]
        print(name, "wood" if w else "removed", {k: row.get(k, "ABSENT") for k in keys})
