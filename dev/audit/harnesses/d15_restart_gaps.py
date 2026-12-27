"""R10-D15-GRADER harness (#2268 arm b): D15.md M1's restart-gap rule over a bundle.

A restart gap is two consecutive ``cycle_rows[].t`` at least three
``optimization_interval`` apart, read from the download's ``config``, else
``const.DEFAULT_OPTIMIZATION_INTERVAL``. Accepts the whole download (HA's
``data`` wrapper and the ``debug`` key are unwrapped) or a bare bundle, such
as ``tools/replay/dbg_bundle_gen.py``'s.

    PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/d15_restart_gaps.py --bundle B [--plant SECONDS] [--repo DIR]

``--plant`` delays every row after the middle one, so the middle spacing
becomes SECONDS: the perturbation. On the synthetic week (30 min cadence)
restart_gaps reads 0 unplanted, 0 at 3600 (one skipped cycle), 1 at 5400 and
1 at 12054 (the owner's upgrade gap). Each gap's line names the release its
later cycles ran: the newest ``vX.Y.Z`` tag dated before the gap, ``unknown``
without one. Only that form is a release; origin also holds ``archive/`` tags,
some dated between two releases. Option ``--repo`` (default: this tree)
needs its tags fetched.

An ``hpo-debug/2`` bundle also logs each collector load and close with the
release that ran it (``lifecycle``, part F of R10-DRAW-MAP-EVIDENCE). Each
load after the first prints as a ``RESTART`` with the close before it, so a
restart is read, not inferred from spacing. A version 1 bundle has none and
prints ``lifecycle=absent``: the spacing rule is then the only evidence.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

from heatpump_optimizer import const

GAP_INTERVALS = 3
RELEASE = re.compile(r"v\d+\.\d+\.\d+")


def release_tags(repo: str) -> list[tuple[datetime, str]]:
    """``repo``'s ``vX.Y.Z`` tags with their dates, oldest first."""
    out = subprocess.run(["git", "-C", repo, "for-each-ref", "refs/tags",
                          "--format=%(refname:strip=2) %(creatordate:iso-strict)"],
                         capture_output=True, text=True, check=True).stdout
    rows = (line.split(" ", 1) for line in out.splitlines())
    return sorted((datetime.fromisoformat(when), name) for name, when in rows if RELEASE.fullmatch(name))


def unwrap(doc: dict) -> tuple[dict, dict]:
    """(bundle, config): the download's own ``config`` sits beside ``debug``."""
    doc = doc.get("data", doc) if isinstance(doc.get("data"), dict) else doc
    config = doc.get("config") if isinstance(doc.get("config"), dict) else {}
    return (doc["debug"] if isinstance(doc.get("debug"), dict) else doc), config


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--plant", type=float, default=0.0)
    ap.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    a = ap.parse_args()
    with open(a.bundle, encoding="utf-8") as fh:
        bundle, config = unwrap(json.load(fh))
    named = config.get(const.CONF_OPTIMIZATION_INTERVAL)
    interval_s = float(named if named is not None else const.DEFAULT_OPTIMIZATION_INTERVAL) * 60.0
    stamps = [datetime.fromisoformat(r["t"]) for r in bundle.get("cycle_rows", ())]
    if len(stamps) < 2:
        print(f"RESULT rows={len(stamps)} unit=count")
        print("REFUSED fewer than two cycle rows: no spacing to read", file=sys.stderr)
        return 2
    if a.plant:
        mid = len(stamps) // 2
        shift = timedelta(seconds=a.plant) - (stamps[mid + 1] - stamps[mid])
        stamps = stamps[:mid + 1] + [t + shift for t in stamps[mid + 1:]]
    spacing = [(b - c).total_seconds() for c, b in zip(stamps, stamps[1:])]
    gaps = [(stamps[i], s) for i, s in enumerate(spacing) if s >= GAP_INTERVALS * interval_s]
    print(f"RESULT rows={len(stamps)} unit=count")
    print(f"RESULT interval_s={interval_s:g} unit=s source={'config' if named is not None else 'default'}")
    print(f"RESULT max_spacing_s={max(spacing):g} unit=s")
    print(f"RESULT planted_s={a.plant:g} unit=s")
    print(f"RESULT restart_gaps={len(gaps)} unit=count")
    tags = release_tags(a.repo) if gaps else []
    for start, s in gaps:
        ran = [name for when, name in tags if when < start]
        print(f"GAP from={start.isoformat()} seconds={s:g} release={ran[-1] if ran else 'unknown'}")
    lifecycle(bundle.get("lifecycle"))
    return 0


def lifecycle(rows: object) -> None:
    """Each logged restart: a load after the collection began, with the close before it."""
    if not isinstance(rows, list):
        print("RESULT lifecycle=absent unit=flag")
        return
    restarts, closed = [], None
    for row in rows:
        if row.get("event") == "close":
            closed = row
        elif row.get("event") == "load":
            restarts.append((closed, row))
            closed = None
    print(f"RESULT lifecycle_rows={len(rows)} unit=count")
    print(f"RESULT restarts_logged={len(restarts)} unit=count")
    for close, load in restarts:
        print(f"RESTART at={load['t']} version={load.get('version')} "
              f"closed={close['t'] if close else 'unlogged'}")


if __name__ == "__main__":
    sys.exit(main())
