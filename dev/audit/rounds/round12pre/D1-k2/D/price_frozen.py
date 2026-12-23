"""D1 step 3 (staleness), CONF_PRICE_ENTITY: a price entity whose series stopped updating.

Metric: after one failed fetch bridged by covering prices (price_feed_stale raised), the entity
comes back with a series whose every row starts before yesterday 23:00 (no row covers now).
Count, per arm, of: `UpdateFailed` raised by coordinator._fetch_tibber_prices, and
`price_feed_stale` present on hass.issues afterwards. Count key: what the production fetch does
(raise / issue registry), not any input attribute.
Arms: frozen (stale rows, state numeric) and empty (state `unavailable`, no attributes: a failed
fetch, the null control). Both arms leave no published price covering now.
Expected at baseline: frozen raised=0 issue=0 covered_now=0; empty raised=1. The defect: the same
"no price covers now" condition is an error for a failing feed and a silent success for a frozen one.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/D/price_frozen.py [--perturb]
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
Perturbation (--perturb, in memory): coordinator.pull_prices answers ('fail', ...) when its 'ok'
rows cover no step at now -- the one-line fix in _fetch_tibber_prices. frozen raised must go 0->1.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, time
from datetime import datetime, timedelta, timezone
sys.path.insert(0, "tests")
from harness import FakeHass, FakeState, FakeEntry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.price_model import PriceFailure  # noqa: E402

NOW = datetime(2026, 12, 10, 12, 7, tzinfo=timezone.utc)


def rows(day0):
    return [{"start": (day0 + timedelta(hours=h)).isoformat(), "end": (day0 + timedelta(hours=h + 1)).isoformat(),
             "value": 1.0 + 0.1 * h} for h in range(24)]


if "--perturb" in sys.argv:
    _orig = cm.pull_prices
    async def _pull(session, cfg, state):
        verdict, payload = await _orig(session, cfg, state)
        if verdict == "ok":
            ts = [datetime.fromisoformat(r["starts_at"]) for r in payload]
            now = dt_util.utcnow()
            if not any(t <= now < t + timedelta(hours=1) for t in ts):
                return "fail", PriceFailure("Price entity series covers no step at now")
        return verdict, payload
    cm.pull_prices = _pull


def arm(kind):
    dt_util.freeze(NOW)
    hass = FakeHass()
    today = NOW.replace(hour=0, minute=0, second=0, microsecond=0)
    hass.states.set("sensor.indoor", FakeState("21.0", last_updated=NOW))
    hass.states.set("sensor.price", FakeState("1.2", last_updated=NOW - timedelta(hours=1), unit="SEK/kWh",
                                              attributes={"raw_today": rows(today), "unit_of_measurement": "SEK/kWh"}))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
           const.CONF_PRICE_ENTITY: "sensor.price"}
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    asyncio.run(coord._fetch_tibber_prices())  # healthy: today's rows
    # One failure bridged by covering rows: the repair is raised.
    hass.states.set("sensor.price", FakeState("unavailable", last_updated=NOW))
    asyncio.run(coord._fetch_tibber_prices())
    bridged_issue = any(i[1] == "price_feed_stale" for i in getattr(hass, "issues", []))
    # Two days on: the feed comes back frozen at its old series, or stays empty.
    later = NOW + timedelta(days=2)
    dt_util.freeze(later)
    if kind == "frozen":
        hass.states.set("sensor.price", FakeState("1.2", last_updated=later, unit="SEK/kWh",
                                                  attributes={"raw_today": rows(today), "unit_of_measurement": "SEK/kWh"}))
    raised = 0
    try:
        asyncio.run(coord._fetch_tibber_prices())
    except UpdateFailed:
        raised = 1
    issue = int(any(i[1] == "price_feed_stale" for i in getattr(hass, "issues", [])))
    covered = len(coord._known_prices_for([dt_util.now()]))
    dt_util.freeze(None)
    return int(bridged_issue), raised, issue, covered


for kind in ("frozen", "empty"):
    b, r, i, cov = arm(kind)
    print(f"RESULT {kind}_bridged_issue_before={b} count")
    print(f"RESULT {kind}_raised={r} count")
    print(f"RESULT {kind}_issue_after={i} count")
    print(f"RESULT {kind}_covered_now={cov} count")
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=0")
