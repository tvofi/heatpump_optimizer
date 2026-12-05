"""Reviewer probe (built by the reviewer, not the finder's): does each surface's
saving_wood_cost agree with the month row it labels? Run from the head tree:
PYTHONPATH=tests/hastub:custom_components:tests python3 <this>"""
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import ledger, notifier, wood_fuel as wf

def month(snapshot, intervals=400):
    led = ledger.MonthlyLedger(); start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(intervals):
        led.observe_spot_and_settle_savings(start + timedelta(minutes=15 * i), 1.0,
            {"power": 1.6, "baseline_kw": 2.0, **(snapshot or {})}, 0.4, 0.25)
    return led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=True)

def receipt(rows, price):
    data = {"insight": {"monthly_report": {"month": "2026-01", "total_sek": 10.0}},
            "savings_months": rows, "currency": "SEK",
            "wood_fuel": {"show_whatif": True}, wf.WOOD_FUEL_PRICE_KEY: price}
    d = notifier._monthly_receipt(data)["receipt"].data
    return {k: d.get(k) for k in ("saving_sek", "saving_wood_cost")}

# Case A: the upgrade month on a priced wood house (no FUEL_BASIS_META), receipt read once priced.
pre = month(None)
print("RESULT A pre-line row:", {k: pre[0].get(k) for k in ("savings_sek", "saving_wood_cost")},
      "receipt with price in force:", receipt(pre, 0.4))
# Case B: a priced, estimated month; at the receipt the price is no longer estimable.
priced = month({"wood_heated": True, "fuel": {"wood": [3.0, 0.4]}})
print("RESULT B priced row:", {k: priced[0].get(k) for k in ("savings_sek", "saving_wood_cost", "fuel_sek")},
      "receipt with price gone:", receipt(priced, None))
# Null: the same rows read while the payload agrees with them.
print("RESULT null A:", receipt(pre, None), "null B:", receipt(priced, 0.4))
