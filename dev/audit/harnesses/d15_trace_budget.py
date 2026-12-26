#!/usr/bin/env python3
"""R10-DRAW-MAP-EVIDENCE part F: the minute trace's bytes, and the debug store's writes.

``--bundle B`` (a "Download diagnostics" file, or a bare ``dbg_bundle_gen.py``
bundle) prices a full 168 h download at indent 2, as ``debugger.download_bytes``
writes it, against the limit the download cuts to. That limit is ``INLINE_CAP_BYTES`` less
``DOWNLOAD_HEADROOM_BYTES`` less the entry's other keys as
``debugger.rest_bytes`` measures them. The bundle's own sections with
``cycle_rows`` are scaled to 168 h and the snapshots to seven. The trace is encoded
by the collector's own functions (``dbg_bundle_gen.trace_blocks``) from the
replay half's minutes, its 24 h block repeated for seven days. The arbiter's
pass record is priced as ``ARBITER_COLUMNS`` copies of the densest input columns (an
upper bound on ``draw_range.PassRecord``'s fields). The draw range's rows are
at ``MAP_ROWS`` and ``WINDOW``, built and written by ``draw_range``'s own
classes. They sit in each of the three places a download holds them: the accuracy
store's record (``stores``), the coordinator snapshot inside the bundle
(``diagnostics``) and the same snapshot beside it (``coordinator``, in the
rest). A bare bundle has no other keys, so its rest is the coordinator
snapshot alone and the limit printed is an upper bound. Prints byte counts
only, never a value.

``--writes`` drives a ``DebugCollector`` through a synthetic week (a cycle
every 30 min, a trace sample every minute over ``--columns`` inputs, each
changing in ``--change`` of its minutes). It prints the bytes its hourly saves
write per day, with the debug option on and off; ``--columns 0`` is the ring
without a trace.

    PYTHONPATH=tests/hastub:tests:custom_components:tools/replay \\
        python3 -I dev/audit/harnesses/d15_trace_budget.py --bundle B
    PYTHONPATH=tests/hastub:tests:custom_components:tools/replay \\
        python3 dev/audit/harnesses/d15_trace_budget.py --writes

``--replay-null B`` (a ``dbg_bundle_gen.py --days 7`` bundle; a one-day bundle has
no offender, and a null with none to move reads nothing) is the trace's null control.
The agreement offenders over ``debug_replay.offender_window`` from the replay
half and from ``debug_replay.trace_document`` must be equal, and the
perturbation (the hot-water column held at ``PERTURB_DHW_C``) must move them.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import random
import sys
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path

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


ROOT = repo_root(__file__)
for _p in ("tests/hastub", "tests", "custom_components", "tools/replay"):
    if str(ROOT / _p) not in sys.path:
        sys.path.insert(0, str(ROOT / _p))

from heatpump_optimizer import debugger  # noqa: E402

from heatpump_optimizer import draw_range  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

ARBITER_COLUMNS = len(draw_range.PassRecord.__dataclass_fields__)
COLUMNS = 27  # the owner bundle's mapped inputs (design P3)
PERTURB_DHW_C = "20"


def _indent(section: str, value: object) -> int:
    return len(json.dumps({"data": {"debug": {section: value}}}, indent=2).encode())


def full_draw() -> draw_range.DrawRange:
    """A draw range holding ``MAP_ROWS`` map rows and ``WINDOW`` commanded samples."""
    rng = random.Random(3106)
    draw = draw_range.DrawRange()
    draw.map.rows.extend(
        (29563210 + 30 * i, 24, 41.5, 25.0, 55.0, 38.2, 1.38, 0.5, 4.0, 55.0,
         round(rng.uniform(30, 42), 3), 0.6, -2.3, round(rng.uniform(0.5, 4), 3), 0.18,
         "plan", "space") for i in range(draw_range.MAP_ROWS))
    for _ in range(draw_range.WINDOW):
        draw.observe(round(rng.uniform(0.5, 4), 3), round(rng.uniform(0.5, 4), 3), 0.5, 4.0,
                     (round(rng.uniform(30, 55), 1), 55.0))
    return draw


def view_of(draw: draw_range.DrawRange) -> dict:
    cap = types.SimpleNamespace(plan_writes_power=lambda: False, can_duty_cycle=lambda: False)
    params = ThermalParameters(max_electrical_power=4.0, min_electrical_power=0.5)
    return draw_range.diagnostics_view(draw, params, cap, 0.0)


def row_bytes() -> dict[str, int]:
    """What the full draw range adds over an empty one, in each place it is written."""
    full, empty = full_draw(), draw_range.DrawRange()

    def stores(draw: draw_range.DrawRange) -> int:
        return _indent("stores", {"x": {"accuracy": {"draw": draw.as_dict()}}})

    def inside(draw: draw_range.DrawRange) -> int:
        return _indent("diagnostics", {"draw_range": view_of(draw)})

    def beside(draw: draw_range.DrawRange) -> int:
        return debugger.rest_bytes({"coordinator": {"draw_range": view_of(draw)}})

    return {"stores": stores(full) - stores(empty), "diagnostics": inside(full) - inside(empty),
            "coordinator": beside(full) - beside(empty)}


def budget(path: Path) -> None:
    import dbg_bundle_gen
    import debug_ingest
    doc = debug_ingest.read_download(path)
    dbg = debug_ingest.unwrap_download(doc)
    whole = dbg is not doc
    others = ({k: v for k, v in doc["data"].items() if k != "debug"} if whole
              else {"coordinator": dbg.get("diagnostics")})
    rep = dbg["replay"]
    span = dbg["manifest"].get("span_hours") or 24.0 * dbg["manifest"]["days"]
    parts = {k: _indent(k, v) for k, v in dbg.items() if k not in ("replay", "trace", "lifecycle")}
    parts["cycle_rows"] = round(parts["cycle_rows"] * 168.0 / span)
    snaps = dbg["payload_snapshots"]
    full_snaps = round(parts["payload_snapshots"] * 7 / len(snaps))
    thin_snaps = round(parts["payload_snapshots"] * 2 / len(snaps))
    start = datetime.fromisoformat(rep["window"]["start"]).astimezone(timezone.utc)
    day = {**rep, "window": {"start": start.isoformat(),
                             "end": (start + timedelta(days=1)).isoformat()}}
    blocks = dbg_bundle_gen.trace_blocks(day)
    cols = {k: v for b in blocks for k, v in b["cols"].items()}
    densest = sorted(cols.values(), key=len, reverse=True)[:ARBITER_COLUMNS]
    densest = (densest * ARBITER_COLUMNS)[:ARBITER_COLUMNS]
    one = {"start": blocks[0]["start"], "n": sum(b["n"] for b in blocks), "gap": blocks[0]["gap"],
           "cols": {**cols, **{f"arbiter/{i}": text for i, text in enumerate(densest)}}}
    trace_inputs = _indent("trace", [{**one, "cols": cols}] * 7)
    trace = _indent("trace", [one] * 7)
    rows = row_bytes()
    rest = debugger.rest_bytes(others) + rows["coordinator"]
    allowed = debugger.INLINE_CAP_BYTES - debugger.DOWNLOAD_HEADROOM_BYTES - rest
    replay_24h = _indent("replay", rep)
    base = sum(parts.values()) - parts["payload_snapshots"]
    for label, snap in (("all 7 snapshots", full_snaps), ("snapshots thinned to 2", thin_snaps)):
        need = base + snap + trace + rows["stores"] + rows["diagnostics"]
        print(f"RESULT {label}: non_replay={need} left_for_replay={allowed - need} "
              f"replay_half={replay_24h} fits={allowed - need >= replay_24h} unit=byte")
    print(f"RESULT rest_sections={'the download' if whole else 'coordinator only (bare bundle)'} "
          f"rest={rest} limit={allowed} unit=byte")
    week = {**parts, "payload_snapshots": full_snaps, "trace": trace,
            "lifecycle": _indent("lifecycle", dbg.get("lifecycle") or []), "replay": replay_24h}
    print("RESULT section_bytes_168h " + " ".join(f"{k}={v}" for k, v in sorted(week.items()))
          + " unit=byte")
    print(f"RESULT trace_columns_inputs={len(cols)} unit=count")
    print(f"RESULT trace_day_inputs={trace_inputs // 7} trace_week_inputs={trace_inputs} unit=byte")
    print(f"RESULT trace_week_with_arbiter_bound={trace} unit=byte")
    print(f"RESULT draw_rows map_rows={draw_range.MAP_ROWS} window_rows={draw_range.WINDOW} "
          f"stores={rows['stores']} diagnostics={rows['diagnostics']} "
          f"coordinator={rows['coordinator']} unit=byte")


class _Coord:
    integration_version = "synthetic"
    optimization_running = False
    solve_failures = 0
    prices = ()

    def __init__(self) -> None:
        self.accuracy = types.SimpleNamespace(samples=[])
        self.data = None

    def async_add_listener(self, _listener):
        return lambda: None


def writes(enabled: bool, columns: int = COLUMNS, change: float = 0.3) -> list[int]:
    """Bytes the debug store's saves write on each of seven synthetic days."""
    from harness import FakeEntry, FakeHass
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer.const import CONF_DEBUG_COLLECT
    storage._DISK.clear()
    entities = {f"col_{i}_entity": f"sensor.col_{i}" for i in range(columns)}
    hass = FakeHass()
    entry = FakeEntry(entry_id="w", data=entities, options={CONF_DEBUG_COLLECT: enabled})
    coord = _Coord()
    written = [0] * 7
    t0 = datetime(2026, 1, 12, tzinfo=timezone.utc)
    now = {"t": t0}
    saves = []
    entry.async_create_background_task = lambda _h, coro, name=None: saves.append(coro)

    async def drive() -> None:
        await debugger.async_setup_debugger(hass, entry, coord)
        collector = debugger.collector_for(coord)
        rng = random.Random(1939)
        for minute in range(7 * 1440):
            at = t0 + timedelta(minutes=minute)
            now["t"] = at
            dt_util.freeze(at)
            for i in range(columns):
                if rng.random() < change:
                    hass.states.set(f"sensor.col_{i}", types.SimpleNamespace(
                        state=f"{20 + rng.random() * 5:.3f}"))
            if collector is not None:
                if minute % 30 == 0:
                    coord.data = {"mode": "auto", "current_action": {"power": 1.0},
                                  "indoor_temperature": 21.0, "learners_frozen": False,
                                  "input_health": "ok"}
                    collector.observe(coord)
                collector.sample(at, {})
            while saves:
                before = dict(storage._DISK)
                await saves.pop(0)
                for key, text in storage._DISK.items():
                    if text is not before.get(key):
                        written[minute // 1440] += len(text.encode())
        dt_util.freeze(None)

    asyncio.run(drive())
    return written


def replay_null(path: Path) -> None:
    import copy
    import debug_ingest
    import debug_replay
    bundle = debug_ingest.load_bundle(path)

    def offenders(doc: dict) -> list:
        verdict = debug_replay.run_seeded(debug_replay.offender_window(doc))
        return (verdict.get("results") or {}).get("agreement") or []

    half = offenders(bundle["replay"])
    traced = offenders(debug_replay.trace_document(bundle))
    moved = copy.deepcopy(bundle)
    for block in moved["trace"]:
        block["cols"]["dhw_temp_entity"] = ",".join([PERTURB_DHW_C] + [""] * (block["n"] - 1))
    perturbed = offenders(debug_replay.trace_document(moved))
    print(f"RESULT offenders_replay_half={len(half)} offenders_trace={len(traced)} "
          f"equal={half == traced} unit=count")
    print(f"RESULT offenders_perturbed={len(perturbed)} moved={perturbed != traced} unit=count")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", type=Path)
    ap.add_argument("--writes", action="store_true")
    ap.add_argument("--replay-null", type=Path)
    ap.add_argument("--columns", type=int, default=COLUMNS)
    ap.add_argument("--change", type=float, default=0.3, help="share of minutes a column changes")
    a = ap.parse_args()
    if a.bundle:
        budget(a.bundle)
    if a.replay_null:
        replay_null(a.replay_null)
    if a.writes:
        for enabled in (True, False):
            per_day = writes(enabled, a.columns, a.change)
            print(f"RESULT option_{'on' if enabled else 'off'} store_bytes_written_per_day="
                  f"{per_day} unit=byte")
    return 0


if __name__ == "__main__":
    sys.exit(main())
