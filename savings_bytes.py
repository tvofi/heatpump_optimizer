"""Bytes of 24 published savings rows against the recorder's 16,384-byte limit, by what a home has. Needs no tree: python savings_bytes.py

The fields are ``payload.SavingsMonth``'s at v12.0.0 and on the saving's branch (three more). Control: the same row without the options.
"""
import json

base = {"month": "2026-12", "baseline_sek": 12345.67, "actual_sek": 10234.56, "savings_sek": -2111.11, "savings_pct": -17.1, "old_basis": False,
        "below_meter_floor": False, "estimated": False, "meter_calibration": 1.123, "calibration_basis": "wood_floor", "stored_heat_sek": -123.45, "comfort_sek": 1234.56}
parts = {"cheaper_hours_sek": 1234.56, "cooler_rooms_sek": 1234.56, "less_energy_sek": 1234.56}
wood = {"fuel_sek": {"wood": 1234.56}, "saving_wood_cost": "not_counted"}
hybrid = {"fuel_sek": {"wood": 1234.56, "hybrid": 1234.56}, "saving_hybrid_cost": "not_counted"}
scen = {"scenario_baseline_sek": 12345.67, "scenario_actual_sek": 10234.56, "scenario_savings_sek": 2111.11, "scenario_savings_pct": 17.1,
        "scenario_coverage": 0.987, "scenario_estimated": False, "scenario_other_basis": False}
for tree, more in (("v12.0.0", {}), ("saving's branch", parts)):
    for home, extra in (("plain home (control)", {}), ("wood", wood), ("wood and second source", {**wood, **hybrid}), ("scenario savings on", scen),
                        ("wood, second source and scenario savings", {**wood, **hybrid, **scen})):
        rows = [{**base, **more, **extra}] * 24
        size = len(json.dumps({"savings_months": rows, "saving_includes_wood": True, "unit_of_measurement": "SEK", "friendly_name": "Heat Pump Optimizer Monthly savings",
                               "state_class": "measurement", "icon": "mdi:cash"}, separators=(",", ":")).encode())
        print(f"{tree:16s} {home:42s} {size:6d} bytes {'OVER 16384' if size > 16384 else ''}")
