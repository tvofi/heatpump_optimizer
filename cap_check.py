"""The failing test of the cap on cooler rooms: hand-made houses at one price of 1.00, through ``build_savings_row``.

Run from the prototype's tree: PYTHONPATH=tests/hastub python3 cap_check.py. Exit 1 when a house reads wrong.
"""
import sys
sys.path[:0] = ["custom_components", "tests/hastub"]
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import ledger as L

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
# title, thermostat kW, pump kW, heat stored kW, comfort kW (both as heat, COP 3), cooler rooms wanted as a share of ``comfort_sek``
HOUSES = (
    ("warming up after an absence, heat stored", 1.5, 1.7, 2.0, 0.4, 1.0),
    ("the same hours, no heat stored", 1.5, 1.1, 0.0, 0.4, 1.0),
    ("pump too small, heat taken from the house", 1.0, 0.9, -2.0, 0.4, 0.0),
    ("null: the pump draws what the thermostat would", 1.0, 1.0, 0.0, 0.0, 1.0),
)
bad = 0
for title, base, power, stored, comfort, share in HOUSES:
    led = L.MonthlyLedger()
    for h in range(30):
        led.observe_spot_and_settle_savings(T0 + timedelta(hours=h), 1.0, {
            "baseline_kw": base, "power": power, "stored_kw_th": stored, "comfort_kw": comfort, "steady_cop": 3.0,
            "paid_pieces": ((1.0, 1.0, None),), "grid_fee": 0.0, "pv_export_price": None}, power, 1.0)
    r = L.build_savings_row(led, "2026-01", datetime(2026, 2, 2, tzinfo=timezone.utc))
    parts = [r[k] for k in ("cheaper_hours_sek", "less_energy_sek", "cooler_rooms_sek", "stored_heat_sek")]
    want = round(share * r["comfort_sek"], 2)
    ok = parts[2] == want and round(sum(parts), 2) == r["savings_sek"]
    bad += not ok
    print("ok  " if ok else "FAIL", f"{title:47s} saved {r['savings_sek']:6.2f} | hours {parts[0]:.2f} less {parts[1]:.2f} cooler {parts[2]:.2f} (want {want:.2f}) stored {parts[3]:.2f}")
sys.exit(bad > 0)
