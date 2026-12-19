"""Lens-2 harness for D17-k3-10 (independent).

Doc promise: docs/automations.md:182 'Where wood is configured, the monthly receipt's message says the saving
subtracts an estimated firewood cost (saving_wood_cost), or, where the price or the sensors that estimate it
are missing, that it includes heat from wood and firewood's cost is not counted (saving_includes_wood).'
Metric: for wood installs where the price OR the estimating sensors are missing (three configurations that
differ from the finder's single one: price set but no tank sensor; tank sensor but no price; detector off),
whether the rendered Monthly receipt message (Jinja2, HA-like round that raises on non-numbers) of the
heatpump_optimizer_monthly_receipt event the real Notifier fires, for a month booked by the real MonthlyLedger
over 28 days, mentions wood at all ('wood' in the text). Counted per arm; also prints the event fields.
Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k3-10.py
"""
import os, sys
from datetime import UTC, datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests", "custom_components", "tests/hastub")]
sys.path.append(os.path.join(HERE, "..", "..", "jlib"))
import jinja2, yaml
from harness import FakeHass
from heatpump_optimizer import const, ledger as L, notifier, wood_fuel


class Ld(yaml.SafeLoader):
    pass


Ld.add_constructor("!input", lambda l, n: l.construct_scalar(n))
bp = yaml.load(open("blueprints/automation/notifications.yaml").read(), Loader=Ld)
msg_tpl = None
for step in bp["action"]:
    for opt in step.get("choose", []) if isinstance(step, dict) else []:
        if opt.get("alias") == "Monthly receipt":
            msg_tpl = opt["sequence"][0]["data"]["message"]


def ha_round(v, p=0):
    try:
        return round(float(v), int(p)) if p else int(round(float(v)))
    except (TypeError, ValueError):
        raise ValueError("round: invalid input, no default")


env = jinja2.Environment(); env.filters["round"] = ha_round
COMMON = {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TYPE: "pine", const.CONF_WOOD_PACKING: "packed",
          const.CONF_WOOD_FURNACE_EFFICIENCY: 70.0}
ARMS = {
    "price_no_sensor": {**COMMON, const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_PRICE_SEK_M3: 900.0},
    "sensor_no_price": {**COMMON, const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.top",
                        const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout"},
    "detector_off": {**COMMON, const.CONF_EXTERNAL_HEAT_ENABLED: False, const.CONF_WOOD_PRICE_SEK_M3: 900.0,
                     const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.top", const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout"},
    "priced_control": {**COMMON, const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_PRICE_SEK_M3: 900.0,
                       const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.top", const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout"},
}


def fire(cfg):
    led = L.MonthlyLedger()
    t0 = datetime(2027, 2, 1, tzinfo=UTC)
    for h in range(28 * 24):
        w = t0 + timedelta(hours=h)
        price = 0.8 + 0.6 * (8 <= h % 24 <= 19)
        led.add(w, "spot", kwh=1.2, sek=1.2 * price)
        pend = {"baseline_kw": 1.9, "power": 1.3, **wood_fuel.wood_settlement(cfg, h % 8 < 2, 4.0)}
        led.observe_spot_and_settle_savings(w, price, pend, 1.2, 1.0)
    rep = L.freeze_month_report(led, "2027-02", compressor_starts=0, contract_comparison={})
    rows = led.savings_months(datetime(2027, 3, 3, tzinfo=UTC), wood_configured=wood_fuel.wood_furnace_on(cfg))
    hass = FakeHass(); got = []
    hass.bus.async_fire = lambda e, d: got.append((e, d))
    n = notifier.Notifier(hass, "e", lambda c: c.close()); n._baseline = False
    n.handle({"insight": {"monthly_report": rep}, "savings_months": rows, "currency": "SEK",
              "wood_fuel": {"show_whatif": True}, **wood_fuel.wood_fuel_price(cfg)})
    ev = [d for e, d in got if e == notifier.EVENT_MONTHLY_RECEIPT][0]
    try:
        text = " ".join(env.from_string(msg_tpl).render(data=ev).split())
    except Exception as exc:
        text = f"<render error {exc}>"
    return ev, text


for name, cfg in ARMS.items():
    ev, text = fire(cfg)
    print(f"# {name}: saving_sek={ev.get('saving_sek')} includes_wood={ev.get('saving_includes_wood')} "
          f"wood_cost={ev.get('saving_wood_cost', 'ABSENT')} | {text}")
    print(f"RESULT {name}_wood_cost={ev.get('saving_wood_cost', 'ABSENT')} {name}_mentions_wood={int('wood' in text.lower())}")
