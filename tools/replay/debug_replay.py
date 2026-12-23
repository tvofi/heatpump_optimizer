#!/usr/bin/env python3
"""Replay a debugger bundle through ``tests/replay.py:run_fixture``.

``run_fixture`` constructs the coordinator against ``FakeEntry``'s default
id ``test_entry`` and ``FakeHass.async_create_task`` closes spawned store
loads without running them. This driver remaps the bundle's store documents
onto that id, writes them into the HA-stub ``Store._DISK``, and runs those
loads so the tick starts from learned state. It does not edit
``tests/replay.py``.

    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B.json
    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --fixture F.json --start ISO --end ISO
    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B.json --trace --start ISO --end ISO

``--trace`` replays from the minute trace (R10-DRAW-MAP-EVIDENCE part F): each
column is mapped back to its entity through the replay half's own entry, the
way ``debugger.trace_columns`` keyed it, and its minute values replace that
entity's rows; every other entity keeps the replay half's rows. Attributes are
the replay half's, in force at the minute (its first, before it begins), so a
price forecast outside the replay half is not the one the install had. The
document says which entities were rebuilt (``downsampled``).

A ``controls.cold_restarts`` list of ISO instants in the replay half restarts
the integration there with no handover, at the first cycle at or after it; each
prints one ``cold_restart`` line, the payload its first refresh published (D15
step 8's ``unsolved_publish``). One outside the window prints nothing; one after
the window's last cycle prints ``cold_restart_not_replayed``: move ``--end`` on.
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components", HERE):
    s = str(_p)
    if s not in sys.path:
        sys.path.insert(0, s)

import debug_ingest  # noqa: E402

DOMAIN = "heatpump_optimizer"
REPLAY_ENTRY_ID = "test_entry"  # tests/harness.py FakeEntry default
LOAD_NAMES = frozenset({
    "async_load_profile", "async_load_draws", "async_load",
    "_async_load_thermal_learning", "_async_load_price_model",
    "_async_load_accuracy", "_async_load_energy_totals",
    "_async_load_ledger", "_async_load_snapshots",
    "_async_load_manual_plan", "restore_session",
})
# The pre-study's single agreement offender: first-day 23:00 UTC on the
# synthetic week (debugger-prestudy.md section 5).
OFFENDER_INSTANT = "2026-01-15T23:00:00+00:00"


def seed_stores(stores: dict, *, entry_id: str = REPLAY_ENTRY_ID) -> list[str]:
    """Write bundle stores onto ``Store._DISK`` under ``entry_id``'s keys."""
    from heatpump_optimizer import store as store_mod
    from homeassistant.helpers import storage as stub
    written: list[str] = []
    for key, document in stores.items():
        suffix = store_mod.store_name(key)
        if suffix is None:
            continue
        dest = f"{DOMAIN}_{entry_id}_{suffix}"
        stub._DISK[dest] = json.dumps(document)
        written.append(dest)
    return written


def enable_store_loads() -> object:
    """Run spawned store-load coroutines that ``FakeHass`` would close."""
    import harness
    original = harness.FakeHass.async_create_task

    def async_create_task(self, coro):
        name = getattr(getattr(coro, "cr_code", None), "co_name", "")
        if name in LOAD_NAMES:
            try:
                asyncio.get_running_loop()
            except RuntimeError:
                asyncio.run(coro)
                return None
            return asyncio.create_task(coro)
        return original(self, coro)

    harness.FakeHass.async_create_task = async_create_task
    return original


def restore_store_loads(original) -> None:
    import harness
    harness.FakeHass.async_create_task = original


def _carry_attrs(rows: list) -> list:
    """Replay needs the attributes in force, not the sparse export deltas."""
    last = None
    out = []
    for updated, state, attrs, reported in rows:
        if attrs is not None:
            last = attrs
        out.append([updated, state, last, reported])
    return out


def trim_replay(replay_doc: dict, start: datetime, end: datetime,
                pad: timedelta = timedelta(hours=6)) -> dict:
    """A windowed copy of an ``hpo-replay/1`` document (the smoke's tail-day): each
    entity's row in force at the padded start, then every row after it. A trace
    writes a row only on a change, so a value held all day has none inside the pad."""
    out = copy.deepcopy(replay_doc)
    out["window"] = {"start": start.isoformat(), "end": end.isoformat()}
    keep_from = start - pad
    for entity_id, rows in list((out.get("states") or {}).items()):
        filled = _carry_attrs(rows)
        before = [r for r in filled if datetime.fromisoformat(r[0]) < keep_from]
        keep = before[-1:] + [r for r in filled if datetime.fromisoformat(r[0]) >= keep_from]
        if keep:
            out["states"][entity_id] = keep
        else:
            del out["states"][entity_id]
    return out


def _attrs_in_force(rows: list, minutes: list[datetime]) -> list:
    """The attributes in force at each of ``minutes`` (ascending) in carried rows; the
    first row's before them."""
    stamps = [datetime.fromisoformat(row[0]) for row in rows]
    out, index, found = [], 0, rows[0][2] if rows else None
    for minute in minutes:
        while index < len(rows) and stamps[index] <= minute:
            found, index = rows[index][2], index + 1
        out.append(found)
    return out


def trace_document(bundle: dict) -> dict:
    """The replay half's document with each traced input rebuilt from the trace."""
    from heatpump_optimizer import debugger
    skeleton = bundle.get("replay")
    if not isinstance(skeleton, dict) or not isinstance(skeleton.get("entry"), dict):
        raise SystemExit("REFUSED: no replay half to map the trace's columns through; "
                         "its entry is the only key from a column to its entity")
    entry = skeleton["entry"]
    columns = debugger.trace_columns({**(entry.get("data") or {}), **(entry.get("options") or {})})
    decoded = debug_ingest.decode_trace(bundle.get("trace") or [])
    if not decoded["minutes"]:
        raise SystemExit("REFUSED: the bundle carries no trace minute")
    doc = copy.deepcopy(skeleton)
    traced = []
    for key, entity_id in sorted(columns.items()):
        series = decoded["cols"].get(key)
        if series is None or all(value is None for value in series):
            continue
        attrs = _attrs_in_force(_carry_attrs(skeleton.get("states", {}).get(entity_id, [])),
                                decoded["minutes"])
        rows, previous = [], None
        for minute, value, held in zip(decoded["minutes"], series, attrs):
            if value is not None and value != previous:
                rows.append([minute.isoformat(), value, held, None])
                previous = value
        doc.setdefault("states", {})[entity_id] = rows
        traced.append(entity_id)
    first, last = decoded["minutes"][0], decoded["minutes"][-1] + timedelta(minutes=1)
    doc["window"] = {"start": first.isoformat(), "end": last.isoformat()}
    doc["downsampled"] = {"source": "trace", "entities": traced,
                          "redacted_cells": sum(decoded["redacted"].values())}
    return doc


def run_seeded(replay_doc: dict, stores: dict | None = None,
               step_minutes: int | None = None) -> dict:
    import replay as replay_mod
    original = enable_store_loads() if stores else None
    try:
        if stores:
            seed_stores(stores)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.json"
            path.write_text(json.dumps(replay_doc))
            return replay_mod.run_fixture(path, step_minutes, None)
    finally:
        if original is not None:
            restore_store_loads(original)


def offender_window(replay_doc: dict, instant: str = OFFENDER_INSTANT,
                    hours: float = 2.0) -> dict:
    at = datetime.fromisoformat(instant)
    half = timedelta(hours=hours / 2)
    return trim_replay(replay_doc, at - half, at + half)


def cold_restart_lines(verdict: dict) -> list[str]:
    """One RESULT line per cold restart in ``run_fixture``'s window, replayed or not."""
    return [f"RESULT cold_restart={json.dumps(row, sort_keys=True)}"
            for row in verdict["cold_restarts"]
            ] + [f"RESULT cold_restart_not_replayed={at}"
                 for at in verdict["cold_restarts_not_replayed"]]


def _main_cold_restart_check(replay_doc: dict) -> tuple[str, bool, str]:
    """``main()``'s own output, in an interpreter of its own: restarts before the
    window, at an instant between two of its cycles, after its last and at its end."""
    import replay as replay_mod
    start = datetime.fromisoformat(replay_doc["window"]["start"]).astimezone(
        timezone.utc) + timedelta(hours=2)
    at = {m: (start + timedelta(minutes=m)).isoformat() for m in (-45, 10, 30, 45, 60)}
    doc = {**replay_doc, "controls": {"cold_restarts": [at[m] for m in (60, 45, 10, -45)]}}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "fixture.json"
        path.write_text(json.dumps(doc))
        proc = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--fixture", str(path),
             "--start", start.isoformat(), "--end", at[60], "--step-minutes", "30"],
            capture_output=True, text=True, cwd=ROOT,
            env=replay_mod.child_env(replay_doc.get("time_zone") or "UTC"))
    lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("RESULT cold_restart")]
    replayed = [json.loads(ln.split("=", 1)[1]) for ln in lines
                if ln.startswith("RESULT cold_restart=")]
    return (
        "debug replay: the command line prints one cold_restart line for the restart its window "
        "replays, names the one after the last cycle as not replayed, and neither for one "
        "before the window or at its end",
        proc.returncode == 0 and "RESULT cycles=2 unit=count" in proc.stdout.splitlines()
        and [(row["t"], row["optimization_status"]) for row in replayed] == [(at[30], "not_run")]
        and [ln for ln in lines if not ln.startswith("RESULT cold_restart=")]
        == [f"RESULT cold_restart_not_replayed={at[45]}"],
        f"rc={proc.returncode} {lines} {proc.stderr.strip()[-300:]}")


def gate_checks() -> list[tuple[str, bool, str]]:
    from heatpump_optimizer import store as store_mod
    from homeassistant.helpers import storage as stub
    before = dict(stub._DISK)
    stores = {
        "heatpump_optimizer_foreign_accuracy": {"accuracy": {"samples": []}},
        "heatpump_optimizer_foreign_energy": {"total_energy_kwh": 7.5},
        "not_a_store": {"x": 1},
        "heatpump_optimizer_foreign_nope": {"x": 1},
    }
    written = seed_stores(stores)
    dest_acc = f"{DOMAIN}_{REPLAY_ENTRY_ID}_accuracy"
    dest_en = f"{DOMAIN}_{REPLAY_ENTRY_ID}_energy"
    loaded = json.loads(stub._DISK.get(dest_en, "{}"))
    undeclared = store_mod.store_name("heatpump_optimizer_foreign_nope")
    replay = json.loads(
        (ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    start = datetime.fromisoformat(replay["window"]["start"])
    trimmed = trim_replay(replay, start, start + timedelta(hours=2))
    seam = offender_window(replay)
    # The fixture's own price entity: the export masks every id to its role.
    np_id = replay["entry"]["data"]["price_entity"]
    filled_np = sum(1 for r in seam["states"].get(np_id, [])
                    if r[2] and r[2].get("raw_today"))
    stub._DISK.clear()
    stub._DISK.update(before)
    import dbg_bundle_gen
    traced = trace_document({"replay": replay, "trace": dbg_bundle_gen.trace_blocks(replay)})
    refusals = []
    for bad in ({}, {"replay": replay, "trace": []}):
        try:
            trace_document(bad)
        except SystemExit as err:
            refusals.append(str(err).split(":")[0])
    # The window's edge: rows two hours and one hour before the padded start, one on
    # it and one after it. The newest row before the edge is the one in force there.
    edge = start - timedelta(hours=6)
    stamps = [(edge + timedelta(hours=h)).isoformat() for h in (-2, -1, 0, 1)]
    kept = trim_replay({"window": replay["window"], "states": {"sensor.x": [
        [stamp, str(i), None, None] for i, stamp in enumerate(stamps)]}},
        start, start + timedelta(hours=2))["states"]["sensor.x"]
    in_force = _attrs_in_force(
        [[stamps[1], "a", {"k": 1}, "r1"], [stamps[3], "b", {"k": 2}, "r2"]],
        [datetime.fromisoformat(stamp) for stamp in stamps])
    # The rebuilt rows: one per change of the traced value, and an input the trace
    # holds no column for keeps the replay half's own rows.
    indoor = replay["entry"]["data"]["indoor_temp_entity"]
    blocks = dbg_bundle_gen.trace_blocks(replay)
    series = debug_ingest.decode_trace(blocks)["cols"]["indoor_temp_entity"]
    changes = [v for i, v in enumerate(series) if v is not None and (i == 0 or v != series[i - 1])]
    untraced = trace_document({"replay": replay, "trace": [
        {**b, "cols": {k: v for k, v in b["cols"].items() if k != "indoor_temp_entity"}}
        for b in blocks]})
    row = {"t": start.isoformat(), "optimization_status": "not_run"}
    cold = trim_replay({**replay, "controls": {"cold_restarts": [row["t"]]}},
                       start, start + timedelta(hours=2))
    return [
        _main_cold_restart_check(replay),
        ("debug replay: a cold restart in the replay half survives the window's trim, and each "
         "one replayed prints one line; a run without any prints none",
         cold["controls"] == {"cold_restarts": [row["t"]]}
         and cold_restart_lines({"cold_restarts": [row, row], "cold_restarts_not_replayed": []})
         == [f"RESULT cold_restart={json.dumps(row, sort_keys=True)}"] * 2
         and cold_restart_lines({"cold_restarts": [], "cold_restarts_not_replayed": []}) == [],
         str(cold.get("controls"))),
        ("debug replay: trim_replay keeps the one row in force at the padded start, the row "
         "on it once and every row after it",
         [row[1] for row in kept] == ["1", "2", "3"], str(kept)),
        ("debug replay: the attributes in force at a minute are the newest row's at or before "
         "it, and the first row's before any",
         in_force == [{"k": 1}, {"k": 1}, {"k": 1}, {"k": 2}], str(in_force)),
        ("debug replay: a traced input's rows are its trace's changes, in order; an input "
         "with no trace column keeps the replay half's rows and is not named as rebuilt",
         [row[1] for row in traced["states"][indoor]] == changes and len(changes) > 1
         and untraced["states"][indoor] == replay["states"][indoor]
         and indoor not in untraced["downsampled"]["entities"],
         f"{len(traced['states'][indoor])} rows against {len(changes)} changes"),
        ("debug replay: a trace document spans the trace's minutes and names the entities it "
         "rebuilt; no replay half or no trace minute is refused",
         traced["window"] == {"start": datetime.fromisoformat(replay["window"]["start"]).astimezone(
             timezone.utc).isoformat(), "end": datetime.fromisoformat(replay["window"]["end"]).astimezone(
             timezone.utc).isoformat()}
         and replay["entry"]["data"]["indoor_temp_entity"] in traced["downsampled"]["entities"]
         and refusals == ["REFUSED", "REFUSED"],
         f"{traced['window']} {traced['downsampled']} {refusals}"),
        ("debug replay: store keys remap onto FakeEntry's test_entry",
         dest_acc in written and dest_en in written and "not_a_store" not in written,
         f"written={written}"),
        ("debug replay: seeded energy document is on the stub disk",
         loaded.get("total_energy_kwh") == 7.5, f"loaded={loaded}"),
        ("debug replay: a key outside DOMAINS is not seeded",
         undeclared is None, f"suffix={undeclared!r}"),
        ("debug replay: trim_replay shortens the window and keeps states",
         trimmed["window"]["end"] != replay["window"]["end"]
         and bool(trimmed.get("states")),
         f"end={trimmed['window']['end']} n={len(trimmed.get('states') or {})}"),
        ("debug replay: trim_replay carries sparse export attributes forward",
         filled_np > 0, f"nordpool_rows_with_raw_today={filled_np}"),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--fixture", type=Path)
    parser.add_argument("--start", help="inclusive window start (ISO)")
    parser.add_argument("--end", help="exclusive window end (ISO)")
    parser.add_argument("--offender", action="store_true",
                        help="trim around the synthetic-week agreement instant")
    parser.add_argument("--step-minutes", type=int)
    parser.add_argument("--trace", action="store_true",
                        help="replay the bundle's minute trace, not its replay half")
    args = parser.parse_args(argv)
    stores: dict = {}
    if args.bundle:
        bundle = debug_ingest.load_bundle(args.bundle)
        replay_doc = trace_document(bundle) if args.trace else bundle.get("replay") or {}
        stores = bundle.get("stores") or {}
    elif args.fixture:
        replay_doc = json.loads(args.fixture.read_text())
    else:
        parser.error("pass --bundle or --fixture")
    if args.offender:
        replay_doc = offender_window(replay_doc)
    elif args.start or args.end:
        start = datetime.fromisoformat(args.start or replay_doc["window"]["start"])
        end = datetime.fromisoformat(args.end or replay_doc["window"]["end"])
        replay_doc = trim_replay(replay_doc, start, end)
    verdict = run_seeded(replay_doc, stores or None, args.step_minutes)
    counts = verdict.get("counts") or {}
    print(f"RESULT cycles={verdict.get('cycles')} unit=count")
    for name in ("finite", "unit", "no_default", "agreement", "cycle"):
        print(f"RESULT {name}={counts.get(name, 0)} unit=count")
    for line in cold_restart_lines(verdict):
        print(line)
    offenders = (verdict.get("results") or {}).get("agreement") or []
    for line in offenders[:8]:
        print(f"RESULT agreement_line={line}")
    print(f"RESULT smoke_verdict={'pass' if not any(counts.get(k) for k in ('finite', 'unit', 'no_default', 'cycle')) else 'fail'} unit=verdict")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
