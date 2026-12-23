"""Batch-1 card strings: is each shown in a state where the backend's own facts contradict it (false arm) and right next door (control arm)?

Run from the export root:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en1.py
Expected: 10 PROBE lines, 5 with arm=false misleads=1, 5 with arm=control misleads=0.
Baseline SHA 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import json
import logging
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

sys.path[:0] = ["tests", "custom_components"]
logging.disable(logging.CRITICAL)

from harness import FakeHass, FakeState
from homeassistant.config_entries import ConfigEntry
from heatpump_optimizer import circulation, ledger, pump_signals, topology, wood_fuel
from heatpump_optimizer.accuracy import AccuracySample
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.inputs import UNBOUNDED, InputReader

NOW = datetime.now(timezone.utc)
BASE = {"tibber_token": "x", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
cases = []


def hass_with(states):
    hass = FakeHass()
    for entity, (value, unit) in states.items():
        hass.states.set(entity, FakeState(value, last_updated=NOW, unit=unit))
    return hass


def coordinator(hass, cfg):
    coord = HeatPumpOptimizerCoordinator(hass, ConfigEntry(entry_id="p", data=cfg, options={}))
    coord._snapshots_loaded = True
    return coord


# 1. "All inputs fresh" against every configured entity, read by the production reader.
for arm, stove in (("false", "unavailable"), ("control", "off")):
    cfg = {**BASE, "external_heat_entity": "binary_sensor.stove"}
    hass = hass_with({"sensor.indoor": ("21", "°C"), "sensor.outdoor": ("5", "°C"), "binary_sensor.stove": (stove, None)})
    coord = coordinator(hass, cfg)
    asyncio.run(coord._update_current_state())
    problems = coord._input_health_view()["input_problems"]
    unreadable = [k for k in cfg if k.endswith("temp_entity") or k == "external_heat_entity"
                  if InputReader(hass, cfg).read_state(k, max_age_minutes=UNBOUNDED).problem]
    cases.append({"key": "health.pill_ok", "arm": arm, "problems": problems, "contradicts": bool(unreadable),
                  "facts": f"input_problems={len(problems)} unreadable_configured={unreadable}"})

# 2. "charging hot water" against the pump's own duty report, read by the backend.
for arm, duty in (("false", "heating"), ("control", "hot_water")):
    cfg = {**BASE, "dhw_enabled": True, "dhw_tank_volume": 200.0,
           "heat_pump_duty_entity": "sensor.duty", "heat_pump_power_entity": "sensor.power"}
    raw = {"sensor.duty": (duty, None), "sensor.power": ("2", "kW")}
    served, _since = pump_signals.read_duty(InputReader(hass_with(raw), cfg))
    states = {k: {"state": v, "attributes": {"unit_of_measurement": u}} for k, (v, u) in raw.items()}
    cases.append({"key": "process.charging_hot_water", "arm": arm, "topo": topology.describe_setup(cfg),
                  "states": states, "dhwActive": True, "contradicts": served != "dhw",
                  "facts": f"plan_dhw=True pump_reports_duty={served}"})

# 3. "Hot-water circulation" drawn, against the circulation pump the backend would drive.
for arm, extra in (("false", {}), ("control", {"vvc_pump_entity": "switch.vvc"})):
    cfg = {**BASE, "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_exchanger": "coil", **extra}
    pump = circulation._ENTITY_OF[circulation.DHW](EntryConfig.from_mapping(cfg))
    cases.append({"key": "process.pump_dhw_circulation", "arm": arm, "topo": topology.describe_setup(cfg),
                  "contradicts": pump is None, "facts": f"configured_circulation_pump={pump}"})

# 4. "A heat source's fuel has no price": wood settlement -> ledger -> the savings sensor's reason.
WOOD = {"wood_furnace_enabled": True, "external_heat_detection_enabled": True, "external_heat_enabled": True,
        "wood_tank_top_entity": "sensor.top", "valve_outlet_temp_entity": "sensor.outlet", "wood_price_sek_m3": 800.0, "wood_type": "birch",
        "wood_packing": "packed", "wood_furnace_efficiency": 75.0}
T0 = datetime(2026, 3, 2, 12, tzinfo=timezone.utc)
for arm, before, after in (("false", {}, WOOD), ("control", {**WOOD, "wood_price_sek_m3": None}, {**WOOD, "wood_price_sek_m3": None})):
    book = ledger.MonthlyLedger()
    for day, cfg, heating in ((0, before, False), (9, after, True)):
        pending = {"baseline_kw": 2.0, **wood_fuel.wood_settlement(cfg, heating, 1.0)}
        book.observe_spot_and_settle_savings(T0 + timedelta(days=day), 1.0, pending, 1.0, 24.0)
    reason = ledger.savings_wait_reason(book.savings_months(T0 + timedelta(days=10), wood_configured=True))
    unpriced = [m for m in book.months["2026-03"]["meta"] if m.endswith(ledger.UNPRICED_META_SUFFIX)]
    price = wood_fuel.wood_fuel_sek_per_kwh(after)
    cases.append({"key": "health.savings_wait_fuel_unpriced", "arm": arm, "waiting_for": reason,
                  "contradicts": price is not None and not unpriced,
                  "facts": f"waiting_for={reason} wood_price_per_kwh={None if price is None else round(price, 3)} unpriced_hours_booked={unpriced}"})

# 5. "under half the metered energy": the coordinator's own settlement, without and with a power meter.
for arm, meter in (("false", None), ("control", 3.0)):
    cfg = {**BASE, **({"heat_pump_power_entity": "sensor.power"} if meter else {})}
    coord = coordinator(hass_with({}), cfg)
    for day in (0, 1):
        when = T0 + timedelta(days=day)
        pending = {"when": when, "price": 1.0, "spot_price": 1.0, "baseline_kw": 1.0,
                   "power": 2.5, "space_power": 2.5, "dhw_power": 0.5}
        coord._accumulate_energy(AccuracySample(when=when, actual_power_kw=meter), 24.0, pending)
    reason = ledger.savings_wait_reason(coord._ledger.savings_months(T0 + timedelta(days=2)))
    line = coord._ledger.line("2026-03", "savings_actual")["kwh"]
    cases.append({"key": "health.savings_wait_below_meter_floor", "arm": arm, "waiting_for": reason,
                  "contradicts": meter is None,
                  "facts": f"waiting_for={reason} power_meter={meter is not None} compared_kwh={line:.0f} metered_kwh={line if meter else 0:.0f}"})

with tempfile.TemporaryDirectory() as tmp:
    path = os.path.join(tmp, "cases.json")
    with open(path, "w") as handle:
        json.dump(cases, handle, default=str)
    sys.stdout.flush()
    sys.exit(subprocess.run(["node", os.path.join(os.path.dirname(__file__), "en1.mjs"), path]).returncode)
