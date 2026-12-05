"""Reviewer's probe: a wood month's row read after wood is removed from the config.
Run from the checkout with PYTHONPATH=tests/hastub:custom_components:tests."""
import sys
from datetime import datetime, timedelta, timezone
import harness  # noqa: F401  (installs the HA stubs)
from heatpump_optimizer import ledger as L, wood_fuel as WF, const as C
CFG = {C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
       C.CONF_EXTERNAL_HEAT_ENABLED: True, C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet",
       C.CONF_WOOD_TYPE: "birch", C.CONF_WOOD_PACKING: "packed", C.CONF_WOOD_PRICE_SEK_M3: 600.0,
       C.CONF_WOOD_FURNACE_EFFICIENCY: 80.0}
def build(cfg):
    led = L.MonthlyLedger()
    for i in range(400):
        led.observe_spot_and_settle_savings(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * i),
                                            1.0, {"power": 1.6, "baseline_kw": 2.0, **WF.wood_settlement(cfg, True, 3.0)}, 0.4, 0.25)
    return led
now = datetime(2026, 2, 10, tzinfo=timezone.utc)
keys = ("savings_sek", "fuel_sek", "saving_wood_cost")
priced = build(CFG)
print("RESULT priced, wood configured:", {k: priced.savings_months(now, wood_configured=True)[0].get(k, "ABSENT") for k in keys})
print("RESULT priced, wood removed later:", {k: priced.savings_months(now, wood_configured=False)[0].get(k, "ABSENT") for k in keys})
cfg_noprice = {k: v for k, v in CFG.items() if k != C.CONF_WOOD_PRICE_SEK_M3}
unp = build(cfg_noprice)
print("RESULT unpriced, wood configured:", {k: unp.savings_months(now, wood_configured=True)[0].get(k, "ABSENT") for k in keys})
print("RESULT unpriced, wood removed later:", {k: unp.savings_months(now, wood_configured=False)[0].get(k, "ABSENT") for k in keys})
