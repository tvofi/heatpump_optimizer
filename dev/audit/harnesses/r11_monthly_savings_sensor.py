#!/usr/bin/env python3
"""The monthly savings sensor against a synthetic ledger (R11-OWNER-MONTHLY-SAVINGS-UNAVAILABLE).

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_monthly_savings_sensor.py [CUSTOM_COMPONENTS_DIR]

Runs the block of tests/entities.py between its R11-MONTHLY-SAVINGS markers
in seconds, against the integration under CUSTOM_COMPONENTS_DIR (default the
tree's): the rows come from ledger.MonthlyLedger itself, the sensor from
sensor.MonthlySavingsSensor. Prints each check, then

  RESULT checks=<checks run> failed=<checks failed>

EXPECTED RESULT checks=8
EXPECTED RESULT failed=0

Perturbation: point CUSTOM_COMPONENTS_DIR at a `git archive` of the merge
base's custom_components; it exits 1, its checks failing until the
block reaches ``ledger.savings_wait_reason``, which the base lacks.
"""
import os
import sys
from datetime import datetime, timedelta


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = str(repo_root(__file__))
CC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "custom_components")
sys.path[:0] = [os.path.join(ROOT, "tests", "hastub"), os.path.join(ROOT, "tests"), CC]

from heatpump_optimizer import sensor  # noqa: E402  (before harness, which prepends the tree's)
from harness import FakeEntry  # noqa: E402


class _Results:
    run = failed = 0

    def check(self, label, cond, msg=""):
        self.run += 1
        self.failed += not cond
        print(("  ok   " if cond else "  FAIL ") + label + ("" if cond else f"  [{str(msg)[:300]}]"))


class _Coordinator:
    def __init__(self, data):
        self.data, self.last_update_success, self.currency = data, True, "SEK"


def main() -> int:
    with open(os.path.join(ROOT, "tests", "entities.py"), encoding="utf-8") as fh:
        src = fh.read()
    start = src.index("# >>> R11-MONTHLY-SAVINGS")
    block = src[start:src.index("# <<< R11-MONTHLY-SAVINGS", start)]
    results = _Results()
    env = {"R": results, "sensor": sensor, "datetime": datetime, "timedelta": timedelta,
           "DATA": {"ready": True}, "ENTRY": FakeEntry(), "FakeCoordinator": _Coordinator}
    exec(compile(block, "tests/entities.py:R11-MONTHLY-SAVINGS", "exec"), env)
    print(f"RESULT checks={results.run} failed={results.failed}")
    return 1 if results.failed else 0


if __name__ == "__main__":
    sys.exit(main())
