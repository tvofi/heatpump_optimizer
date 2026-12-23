"""D1-k2 E: CONF_SCENARIO_ENTITY price resolution under a price list that stops updating.

Metric: scenario_savings.resolve_live_price(...) for the configured scenario entity
(source external_integration) per state: covering (today's hourly rows covering now),
ended (rows whose last hour ended 3 h ago: the source stopped extending), empty
(no rows), unavailable (state unavailable, no attributes), missing (None).
`RESULT accepted_bad` counts the non-covering states that still return a price,
which book_interval would book into the scenario ledger lines.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/E/scenario_entity_states.py
Expected at baseline: price_covering=1.0 (rows 1.0), accepted_bad=0.
Baseline sha 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: shared sandbox, Linux.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import resource
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "tests")
from harness import FakeState  # noqa: E402
from heatpump_optimizer import const, scenario_savings  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

NOW = datetime(2026, 12, 1, 12, 20, tzinfo=timezone.utc)
cfg = EntryConfig.from_mapping({const.CONF_SCENARIO_SAVINGS_ENABLED: True,
                                const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
                                const.CONF_SCENARIO_ENTITY: "sensor.scen"})


def rows(start, n):
    return [{"start": (start + timedelta(hours=i)).isoformat(), "value": 1.0} for i in range(n)]


day = NOW.replace(hour=0, minute=0)
states = {
    "covering": FakeState("1.0", attributes={"raw_today": rows(day, 24), "unit_of_measurement": "SEK/kWh",
                                             "currency": "SEK"}),
    "ended": FakeState("1.0", attributes={"raw_today": rows(day, 9), "unit_of_measurement": "SEK/kWh",
                                          "currency": "SEK"}),
    "empty": FakeState("1.0", attributes={"raw_today": [], "unit_of_measurement": "SEK/kWh"}),
    "unavailable": FakeState("unavailable"),
    "missing": None,
}
c0, t0 = time.process_time(), time.thread_time()
bad = 0
for name, st in states.items():
    price, status = scenario_savings.resolve_live_price(cfg, "SEK", None, st, 1.0, 0.0, NOW)
    print(f"RESULT price_{name}={price} ({status})")
    if name != "covering" and price is not None:
        bad += 1
print(f"RESULT accepted_bad={bad} states")
pc, tc = time.process_time() - c0, time.thread_time() - t0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")
