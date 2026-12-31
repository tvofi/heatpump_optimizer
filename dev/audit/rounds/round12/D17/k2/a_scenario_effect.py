"""D17 k2 slice A: the scenario_savings fields, as the setup step stores them, change the
counterfactual price the coordinator captures for the interval (pending["scenario_price"]),
as strings.json config.step.scenario_savings.data_description promises.

Metric: per arm, the scenario_price HeatPumpOptimizerCoordinator._record_accuracy writes into
  _pending_prediction at a known current price (spot 2.0 /kWh after ingress), keyed on the
  value the production seam delivers.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/a_scenario_effect.py
Expected (tol 1e-9): off=None, flat=0.77, scaled=2*1.3+0.11=2.71, entity=3.0*0.5=1.5 (VAT 1, surcharge 0),
  external=1.5, entity_mismatch(EUR entity, factor 1.0)=None status currency_mismatch, flat after restart=0.77.
  RESULT mismatches=0
Perturb: --perturb swaps scenario_savings._resolve_template_price to ignore the offset; the
  scaled arm must move to 2.60 and mismatches to 1.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox. Counts/values, load-immune.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, tempfile, math
from datetime import timedelta
from unittest import mock
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
TMP = tempfile.mkdtemp()
from harness import FakeHass, FakeEntry, FakeState  # noqa
from homeassistant.util import dt as dt_util  # noqa
from heatpump_optimizer import const as c, scenario_savings  # noqa
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa

BASE = {c.CONF_PRICE_SOURCE: c.PRICE_SOURCE_ENTITY, c.CONF_PRICE_ENTITY: "sensor.nordpool",
        c.CONF_WEATHER_ENTITY: "weather.home", c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}
SC = {c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_TEMPLATE,
      c.CONF_SCENARIO_FLAT_PRICE: 0.77, c.CONF_SCENARIO_SCALE: 1.3, c.CONF_SCENARIO_OFFSET: 0.11,
      c.CONF_SCENARIO_CURRENCY_FACTOR: 0.5, c.CONF_SCENARIO_ENTITY: "sensor.alt"}


def rows(price, start):
    return [{"start": (start + timedelta(hours=h)).isoformat(), "value": price} for h in range(-24, 24)]


def run(extra, alt_unit="SEK/kWh", entry=None):
    hass = FakeHass()
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.nordpool", FakeState("2.0", unit="SEK/kWh", attributes={"raw_today": rows(2.0, now)}))
    hass.states.set("sensor.alt", FakeState("3.0", unit=alt_unit, attributes={"raw_today": rows(3.0, now)}))
    entry = entry or FakeEntry(data={**BASE, **extra})
    co = HeatPumpOptimizerCoordinator(hass, entry)
    co._prices = [{"total": 2.0, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(-24, 24)]
    co._record_accuracy()
    p = co._pending_prediction or {}
    return p.get("scenario_price", "absent"), entry


def main():
    perturb = "--perturb" in sys.argv
    ctx = mock.patch.object(scenario_savings, "_resolve_template_price",
                            lambda cfg, spot: (float(spot) * float(cfg.scenario_scale), "ok")
                            if cfg.scenario_template == c.SCENARIO_TEMPLATE_SCALED else _orig(cfg, spot)) if perturb else None
    if ctx:
        ctx.start()
    arms = {}
    arms["off"], _ = run({})
    arms["flat"], e_flat = run({**SC, c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_FLAT})
    arms["scaled"], _ = run({**SC, c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_SCALED})
    arms["entity"], _ = run({**SC, c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_ENTITY})
    arms["entity_mismatch"], _ = run({**SC, c.CONF_SCENARIO_TEMPLATE: c.SCENARIO_TEMPLATE_ENTITY,
                                       c.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}, alt_unit="EUR/kWh")
    arms["external"], _ = run({**SC, c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL})
    arms["flat_restart"], _ = run({}, entry=e_flat)
    exp = {"off": "absent", "flat": 0.77, "scaled": 2.71, "entity": 1.5, "external": 1.5, "entity_mismatch": None, "flat_restart": 0.77}
    mism = 0
    for k, v in arms.items():
        e = exp[k]
        ok = (v == e) if not isinstance(e, float) else (isinstance(v, float) and abs(v - e) < 1e-9)
        mism += not ok
        print("RESULT scenario_price_%s=%s per_kWh" % (k, v))
    print("RESULT mismatches=%d count" % mism)


_orig = scenario_savings._resolve_template_price
t0p, t0t = time.process_time(), time.thread_time()
main()
print("RESULT thread_factor=%.3f" % ((time.process_time() - t0p) / max(1e-9, time.thread_time() - t0t)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
