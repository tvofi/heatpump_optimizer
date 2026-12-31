#!/usr/bin/env python3
"""Count live-head non-bot ci.yml cancellations from the r12_d14_gh_inputs snapshot.

Metric: count of cancelled pull_request ci.yml attempts at the branch live head
attributed to a @<login> other than @github-actions[bot] over 2026-12-30T00:00:00Z..2026-12-31T19:15:35Z.
Command:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2-twin/livehead_cancel_snapshot.py [--null-head | --perturb] [--inputs PATH]
Expected:  class_count=25, class_minutes_lost=260.3 (exact on snapshot); --null-head -> 0; --perturb -> 0 (to_zero).
Baseline:  9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux x86_64 4 vCPU.
Hooked:    dev/audit/harnesses/livehead_cancels.py:BOT and canceller/classification rule.
"""
from __future__ import annotations

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import importlib.util
import json
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
HERE = Path(__file__).resolve().parent
DEFAULT_SNAPSHOT = HERE / "livehead_snapshot.json"
LIVEHEAD_MOD = ROOT / "dev" / "audit" / "harnesses" / "livehead_cancels.py"


def _load_livehead():
    spec = importlib.util.spec_from_file_location("hpo_livehead_cancels", LIVEHEAD_MOD)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _classify(mod, items: list[dict]) -> tuple[int, float, int]:
    bot_tag = f"@{mod.BOT}"
    hits = [
        it for it in items
        if it.get("live") and str(it.get("by", "")).startswith("@") and it.get("by") != bot_tag
    ]
    unattrib = sum(1 for it in items if it.get("live") and it.get("by") == "unattributed")
    minutes = round(sum(float(it.get("minutes", 0.0)) for it in hits), 1)
    return len(hits), minutes, unattrib


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    th0 = time.thread_time()
    sw0 = _swapins()

    mod = _load_livehead()
    path = Path(argv[argv.index("--inputs") + 1]) if "--inputs" in argv else DEFAULT_SNAPSHOT
    raw = json.loads(path.read_text(encoding="utf-8"))
    if "rows" in raw:
        items = list(raw["rows"]["N-livehead-operator-cancel"]["items"])
    else:
        items = list(raw["items"])

    mode = "baseline"
    if "--perturb" in argv:
        mode = "perturb_bot"
        items = [{**it, "by": f"@{mod.BOT}"} if str(it.get("by", "")).startswith("@") else it for it in items]
    elif "--null-head" in argv:
        mode = "null_head"
        items = [{**it, "live": False} for it in items]

    count, minutes, unattrib = _classify(mod, items)
    print(f"RESULT mode={mode} flag")
    print(f"RESULT class_count={count} count")
    print(f"RESULT class_minutes_lost={minutes:.1f} minutes")
    print(f"RESULT unattributed_live={unattrib} count")
    print(f"RESULT examined={len(items)} count")

    pc = time.process_time() - t0
    tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
