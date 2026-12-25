import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from e2_common import *
from heatpump_optimizer import price_tiles
from heatpump_optimizer.ledger import BILLED_LINES

async def load(label, sek_cell, sum_cell):
    c = coordinator()
    line = {"kwh": 5.0} if sek_cell == "absent" else {"kwh": 5.0, "sek": sek_cell}
    day = {"day": "2026-03-09", "count": 1} if sum_cell == "absent" else {"day": "2026-03-09", "count": 1, "sum": sum_cell}
    name = price_tiles.TILE_NAMES[0]
    put(c._ledger_store, {"month_reports": {"2026-02": {"month": "2026-02", "lines": {BILLED_LINES[0]: line}}},
                          "price_tiles": {name: {"days": [day]}}})
    try:
        await c._async_load_ledger()
        show(f"{label} load", "ok")
    except Exception as err:
        show(f"{label} load", f"raised {type(err).__name__}: {err}")
    show(f"{label} receipts", c._month_reports)
    show(f"{label} published tiles", tried(lambda: price_tiles.published(price_tiles.book(c), T0.date())))

run(load("LINE WITHOUT sek", "absent", 2.0))
run(load("DAY WITHOUT sum", 7.5, "absent"))
run(load("OVERSIZE (1e300 scrubbed)", 1e300, 1e300))
run(load("BOOL cell", True, True))
run(load("ORDINARY", 7.5, 2.0))
