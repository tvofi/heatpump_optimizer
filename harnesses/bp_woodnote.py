"""bp_woodnote -- notifications blueprint, Monthly receipt: the firewood-not-counted note.

Metric: per arm, 1 if the notifications blueprint's Monthly receipt message,
rendered with Jinja2 against the heatpump_optimizer_monthly_receipt event the
real Notifier fires for a month booked by the real MonthlyLedger, contains the
sentence the docs promise for that arm, else 0. Count key: the rendered message
text from the event data production fires.
Oracle: docs/automations.md:182 -- "Where wood is configured, the monthly
receipt's message says the saving subtracts an estimated firewood cost
(saving_wood_cost), or, where the price or the sensors that estimate it are
missing, that it includes heat from wood and firewood's cost is not counted
(saving_includes_wood)."
Command:  PYTHONPATH=tests/hastub python3 <path>/bp_woodnote.py [--perturb]
Expected: baseline RESULT not_counted_note=0 (the arm the doc names; the
          branch is guarded by saving_sek is not none, and a not_counted month
          states saving_sek null), estimated_note=1 (control branch works),
          nowood_any_wood_note=0 (null control); --perturb (drop the
          'data.saving_sek is not none and' guard from the elif) not_counted_note=1.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared audit box.
Instrumented: heatpump_optimizer.ledger:MonthlyLedger.observe_spot_and_settle_savings,
  ledger:freeze_month_report, MonthlyLedger.savings_months,
  heatpump_optimizer.wood_fuel:wood_settlement, heatpump_optimizer.notifier:Notifier.handle.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import subprocess, sys, tempfile
from datetime import UTC, datetime, timedelta

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
TMP = tempfile.mkdtemp(prefix="bp_woodnote_")


def _jinja():
    try:
        import jinja2  # noqa: F401
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--target",
                        os.path.join(TMP, "lib"), "jinja2"], check=True)
        sys.path.insert(0, os.path.join(TMP, "lib"))
    import jinja2
    return jinja2


import yaml  # noqa: E402
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import const, ledger as L, notifier, wood_fuel  # noqa: E402

PERTURB = "--perturb" in sys.argv
GUARD = "data.saving_sek is not none and data.saving_includes_wood"
NOTE_NOT_COUNTED = "Firewood's cost is not counted"
NOTE_ESTIMATED = "subtracts an estimated firewood cost"


class _L(yaml.SafeLoader):
    pass


_L.add_constructor("!input", lambda l, n: l.construct_scalar(n))
BP = yaml.load(open("blueprints/automation/notifications.yaml").read(), Loader=_L)
MSG = next(o["sequence"][0]["data"]["message"] for st in BP["action"] if "choose" in st
           for o in st["choose"] if o.get("alias") == "Monthly receipt")
assert GUARD in MSG, "guard text moved"
if PERTURB:
    MSG = MSG.replace(GUARD, "data.saving_includes_wood")
J = _jinja()


def _round(value, precision=0):  # Home Assistant's forgiving_round without a default
    try:
        v = round(float(value), int(precision))
        return int(v) if int(precision) == 0 else v
    except (TypeError, ValueError):
        raise ValueError(f"round got invalid input {value!r} but no default was specified")


ENV = J.Environment()
ENV.filters["round"] = _round

WOOD_BASE = {const.CONF_WOOD_FURNACE_ENABLED: True}
WOOD_PRICED = {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt",
               const.CONF_EXTERNAL_HEAT_ENABLED: True, const.CONF_WOOD_TYPE: "birch",
               const.CONF_WOOD_PACKING: "packed", const.CONF_WOOD_PRICE_SEK_M3: 800.0,
               const.CONF_WOOD_FURNACE_EFFICIENCY: 75.0,
               const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vo"}


def receipt(cfg):
    led = L.MonthlyLedger()
    start = datetime(2026, 12, 1, tzinfo=UTC)
    for h in range(31 * 24):
        when = start + timedelta(hours=h)
        led.add(when, "spot", kwh=1.5, sek=1.5)
        pending = {"baseline_kw": 2.0, "power": 1.6,
                   **wood_fuel.wood_settlement(cfg, h % 6 == 0, 3.0)}
        led.observe_spot_and_settle_savings(when, 1.0, pending, 1.5, 1.0)
    report = L.freeze_month_report(led, "2026-12", compressor_starts=0, contract_comparison={})
    now = datetime(2027, 1, 2, tzinfo=UTC)
    rows = led.savings_months(now, wood_configured=wood_fuel.wood_furnace_on(cfg))
    payload = {"insight": {"monthly_report": report}, "savings_months": rows, "currency": "SEK",
               "wood_fuel": {"show_whatif": wood_fuel.wood_furnace_on(cfg)},
               **wood_fuel.wood_fuel_price(cfg)}
    hass = FakeHass()
    fired = []
    hass.bus.async_fire = lambda ev, data: fired.append((ev, data))
    n = notifier.Notifier(hass, "entry1", lambda coro: coro.close())
    n._baseline = False  # an install whose notifier store exists: the month is news
    n.handle(payload)
    ev = [d for e, d in fired if e == notifier.EVENT_MONTHLY_RECEIPT]
    assert len(ev) == 1, fired
    text = " ".join(ENV.from_string(MSG).render(data=ev[0]).split())
    return ev[0], text


arms = {"not_counted": WOOD_BASE, "estimated": WOOD_PRICED, "nowood": {}}
out = {}
for name, cfg in arms.items():
    data, text = receipt(cfg)
    out[name] = text
    print(f"{name}: saving_sek={data.get('saving_sek')} includes_wood={data.get('saving_includes_wood')} "
          f"wood_cost={data.get('saving_wood_cost', 'ABSENT')}\n   message: {text}")
print(f"RESULT not_counted_note={int(NOTE_NOT_COUNTED in out['not_counted'])}")
print(f"RESULT estimated_note={int(NOTE_ESTIMATED in out['estimated'])}")
print(f"RESULT nowood_any_wood_note={int(NOTE_NOT_COUNTED in out['nowood'] or NOTE_ESTIMATED in out['nowood'])}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
