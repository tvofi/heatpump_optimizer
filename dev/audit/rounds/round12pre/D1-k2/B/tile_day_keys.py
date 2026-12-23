"""D1 step 2 (ledger store, LEDGER_STORE_VERSION v1->2 and v2): a stored price-tile day row
missing one of its keys passes price_tiles.restore and takes setup down on every retry.

Metric: for the healthy ledger record with one price_tiles day row's key deleted (`day`, `sum`,
`count`; each saved at version 1 -- the upgrade -- and at version 2), the number of full entry
setups (tests/harness.py:ha_setup_entry, real-loop hass) that end in an escape
(ConfigEntryNotReady from the first refresh), counted over RETRIES consecutive setups on the
same stored document (Home Assistant's retry), plus the healthy record (null control).
Count key: the setup outcome (escape list), never the input.
Instrumented: price_tiles.restore (admits the row) -> price_tiles.published/_within (indexes it)
via coordinator._build_data_dict in the first refresh.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1-k2/B/tile_day_keys.py
Expected at baseline: failed_setups = 6 cases x RETRIES (=18), control 0.
Perturbation: price_tiles.restore admits a day only with its three keys, i.e. in
  `days = [d for d in tile["days"] if isinstance(d, dict) and admit(...)]` add
  `and {"day", "sum", "count"} <= d.keys()`  ->  failed_setups = 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os
import sys

for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import copy  # noqa: E402

import common as C  # noqa: E402

RETRIES = 3


def main() -> int:
    payloads = C.seed()
    key = C.PFX + "ledger"
    failed = 0
    detail = []
    healthy = copy.deepcopy(payloads[key])
    today = C.dt_util.now().date()
    for k, row in enumerate(healthy["price_tiles"]["target_plus_1"]["days"]):
        row["day"] = (today - C.timedelta(days=2 - k)).isoformat()
    ctl = C.run({**payloads, key: healthy}, cycles=0)
    print(f"control healthy: escapes={ctl['escapes']}")
    for version in (1, 2):
        for field in ("day", "sum", "count"):
            doc = copy.deepcopy(payloads[key])
            # days inside the tile horizon, so the publisher reads sum and count too
            today = C.dt_util.now().date()
            for k, row in enumerate(doc["price_tiles"]["target_plus_1"]["days"]):
                row["day"] = (today - C.timedelta(days=2 - k)).isoformat()
            del doc["price_tiles"]["target_plus_1"]["days"][1][field]
            for attempt in range(RETRIES):
                out = C.run({**payloads, key: doc}, versions={key: version}, cycles=0)
                if out["escapes"] or out.get("task_errors"):
                    failed += 1
                    if attempt == 0:
                        detail.append((version, field, (out["escapes"] or out["task_errors"])[0][:120]))
    for d in detail:
        print("case", d)
    print(f"RESULT control_failed_setups={int(bool(ctl['escapes']))} setups")
    print(f"RESULT failed_setups={failed} setups")
    print(f"RESULT cases={6 * RETRIES} setups")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
