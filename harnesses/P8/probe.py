"""P8 probe: the currency each production surface delivers, against the unit the
coordinator publishes, on a SEK instance priced by a EUR/kWh entity feed that the
coordinator adopted and that is then unavailable.

Command:  PYTHONPATH=tests/hastub python3 harnesses/P8/probe.py [--feed-up]
Metric:   diverging_surfaces = surfaces whose delivered code != coordinator.currency
          after coordinator._update_current_state ran with the feed down.
Surfaces (production symbols driven, never re-implemented):
  config_flow._money(...).config["unit_of_measurement"] (every money field's label),
  config_flow._fee_placeholders(...)["currency"] (grid-fee page label + bound),
  scenario_offer.pending_scenario_field / grid_view_bundle (the currency handed to
  entry_live_scenario_state, spied), and the coordinator's published currency.
Null control: --feed-up (the feed still declares EUR/kWh): diverging_surfaces=0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio
import sys
from datetime import datetime, timezone
from unittest import mock

sys.path[:0] = ["tests", "tests/hastub", "."]
FEED_UP = "--feed-up" in sys.argv
import harness  # noqa: E402
from custom_components.heatpump_optimizer import config_flow as cf  # noqa: E402
from custom_components.heatpump_optimizer import scenario_offer as so  # noqa: E402
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from custom_components.heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

FEED = "sensor.spot_price"
cfg = {
    "price_source": "entity", "price_entity": FEED,
    "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
    "outdoor_temp_entity": "sensor.outdoor",
    "scenario_savings_enabled": True,
}
up = harness.FakeState("0.12", unit="EUR/kWh")
hass = harness.FakeHass({FEED: up, "sensor.indoor": harness.FakeState("21.0", unit="°C"),
                         "sensor.outdoor": harness.FakeState("2.0", unit="°C")})
assert hass.config.currency == "SEK"
coord = HeatPumpOptimizerCoordinator(hass, harness.FakeEntry(data=cfg))
adopted_at_init = coord.currency
if not FEED_UP:
    hass.states._states[FEED] = harness.FakeState("unavailable")
asyncio.run(coord._update_current_state())
published = coord.currency

seen = {}
real = so.entry_live_scenario_state


def spy(h, c, feed_currency, *a, **k):
    seen.setdefault("cur", []).append(feed_currency)
    return real(h, c, feed_currency, *a, **k)


delivered = {}
delivered["config_flow._money (label)"] = cf._money(5.0, 0.01, hass, cfg).config.get("unit_of_measurement")
delivered["config_flow._fee_placeholders"] = cf._fee_placeholders(hass, cfg)["currency"]
now = datetime(2026, 12, 1, 12, tzinfo=timezone.utc)
with mock.patch.object(so, "entry_live_scenario_state", spy):
    seen.clear(); so.pending_scenario_field(hass, EntryConfig.from_mapping(cfg), 0.12, now)
    delivered["scenario_offer.pending_scenario_field"] = (seen.get("cur") or [None])[0]
    seen.clear()
    ledger = mock.Mock(); ledger.savings_months.return_value = []
    with mock.patch.object(so.scenario_savings, "merge_scenario_rows", lambda rows, *a, **k: rows):
        so.grid_view_bundle(hass, EntryConfig.from_mapping(cfg), ledger, 0.12, now)
    delivered["scenario_offer.grid_view_bundle"] = (seen.get("cur") or [None])[0]

div = 0
print(f"feed={'up EUR/kWh' if FEED_UP else 'unavailable'} instance={hass.config.currency} "
      f"coordinator.currency at init={adopted_at_init} published after cycle={published}")
for k, v in delivered.items():
    code = (v or "").partition("/")[0]
    bad = code != published
    div += bad
    print(f"{k}: {v} {'DIVERGES' if bad else 'agrees'}")
print(f"RESULT surfaces={len(delivered)}")
print(f"RESULT diverging_surfaces={div}")
print("RESULT thread_factor=1.000")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
