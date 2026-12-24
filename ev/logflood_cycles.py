"""Reviewer's harness: WARNING records from entry_config over real coordinator
update cycles and entity state reads, for a stored zone list the reader refuses
(one key a later version might add). Controls: a valid list, and no list.
Run from the head's worktree with PYTHONPATH=tests/hastub.
"""
import asyncio
import logging
import os
import sys

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
from harness import FakeEntry, FakeHass  # noqa: E402

from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402

rows = []
handler = logging.Handler()
handler.emit = lambda r: rows.append(r.getMessage()) if r.levelno >= logging.WARNING else None
log = logging.getLogger("heatpump_optimizer.entry_config")
log.addHandler(handler)
log.propagate = False
DATA = {"tibber_token": "x", "price_source": "tibber", "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
GOOD = [{"group_id": "a", "label": "A"}]


async def noop(*_a, **_k):
    return None


def drive(options):
    rows.clear()
    c = Coord(FakeHass(), FakeEntry(data=dict(DATA), options=options))
    out = [len(rows)]
    for name in ("_fetch_tibber_prices", "_fetch_weather_forecast", "_fetch_solar_forecast", "_async_learn_price_shape"):
        setattr(c, name, noop)
    for _ in range(3):
        rows.clear()
        try:
            asyncio.run(c._async_update_data())
        except Exception as err:  # the cycle's own refusal, printed so a cut cycle is seen
            print("  cycle ended early:", type(err).__name__, str(err)[:120])
        out.append(len(rows))
    rows.clear()
    for _ in range(10):
        c.target_temperature
    return out, len(rows)


for name, options in (("absent", {}), ("valid", {"zone_groups": GOOD}),
                      ("refused", {"zone_groups": [{**GOOD[0], "later_key": 1}]})):
    cycles, reads = drive(options)
    print(f"RESULT logflood_cycles {name} setup={cycles[0]} per_cycle={cycles[1:]} ten_target_temperature_reads={reads}")
