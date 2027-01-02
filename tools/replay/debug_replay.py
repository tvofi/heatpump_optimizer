#!/usr/bin/env python3
"""Replay a debugger bundle through ``tests/replay.py:run_fixture``.

``run_fixture`` constructs the coordinator against ``FakeEntry``'s default id
``test_entry`` and runs its store loads. This driver writes the bundle's store
documents into the HA-stub ``Store._DISK`` under that id, their entity ids renamed
to the replay half's (``home_download.seed_documents``), so the first cycle starts
from what the home had learned. ``learners_restarted`` names the configuration keys
whose learner still belongs to another sensor and starts again. Local times are the
home's own: ``run_fixture`` takes the document's ``time_zone``.

A home that fetches its own prices replays on the prices its price sensor recorded
and, past the recording's end, on those its own solves were issued
(``issued_forecasts``); ``price_steps_issued`` counts them. Later steps are unknown
to the replay as they were to the home.

    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B.json
    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --fixture F.json --start ISO --end ISO
    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_replay.py --bundle B.json --trace --start ISO --end ISO

``--trace`` replays from the minute trace (R10-DRAW-MAP-EVIDENCE part F). Each
column is mapped back to its entity through the replay half's own entry, the
way ``debugger.trace_columns`` keyed it. Its minute values replace that
entity's rows; every other entity keeps the replay half's rows. Attributes are
the replay half's, in force at the minute (its first, before it begins), so a
price forecast outside the replay half is not the one the install had. The
document says which entities were rebuilt (``downsampled``).

A ``controls.cold_restarts`` list of ISO instants in the replay half restarts
the integration there with no handover, at the first cycle at or after it; each
prints one ``cold_restart`` line, the payload its first refresh published (D15
step 8's ``unsolved_publish``). One outside the window prints nothing; one after
the window's last cycle prints ``cold_restart_not_replayed``: move ``--end`` on.

A bundle's stores are read when it is exported, so a window cut before then
(``--start``, ``--end``, ``--offender``) would replay with what the learners took
from its own future. Such a window is seeded from the newest snapshot of the
bundle's own ring taken at or before its start; ``seed_missing`` names the stores
no snapshot holds, which start empty. With no such snapshot the export's stores
are seeded, ``SEED LATER`` says by how much, and ``smoke_verdict=void``: no
verdict of that window is a finding. An uncut replay is seeded from the export's
stores, as it always was, and prints how late they are.
"""
from __future__ import annotations

import argparse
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
import home_download  # noqa: E402

DOMAIN = "heatpump_optimizer"
#: The invariants a replay is judged on; ``agreement`` is printed, never a failure.
JUDGED = ("finite", "unit", "no_default", "agreement", "cycle", "spawned", "booked")
REPLAY_ENTRY_ID = "test_entry"  # tests/harness.py FakeEntry default
# The pre-study's single agreement offender: first-day 23:00 UTC on the
# synthetic week (debugger-prestudy.md section 5).
OFFENDER_INSTANT = "2026-01-15T23:00:00+00:00"


def seed_stores(stores: dict, *, entry_id: str = REPLAY_ENTRY_ID) -> list[str]:
    """Write bundle stores onto ``Store._DISK`` under ``entry_id``'s keys."""
    from heatpump_optimizer import store_schema as store_mod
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


def _snapshot_documents(learners: dict) -> dict[str, dict]:
    """A snapshot's learners (``_learner_snapshot_payloads``) as the store documents
    their loaders read: three are the document, the price model and the accuracy
    store's three learners sit under a key of theirs."""
    held = {name: value for name, value in learners.items() if isinstance(value, dict)}
    documents = {name: held[name] for name in ("thermal_learning", "dhw_profile", "dhw_draws")
                 if name in held}
    if "price_model" in held:
        documents["price_model"] = {"model": held["price_model"]}
    if accuracy := {name: held[name] for name in ("accuracy", "comfort", "defrost") if name in held}:
        documents["accuracy"] = accuracy
    return {f"{DOMAIN}_{REPLAY_ENTRY_ID}_{name}": doc for name, doc in documents.items()}


def snapshot_before(stores: dict, start: datetime) -> tuple[datetime, dict] | None:
    """The newest snapshot of the bundle's ring at or before ``start``: when it was taken
    and its store documents. ``None`` without one, or where it is a factory reset's undo
    point: the reset voided that state, so it is not what the window started with."""
    from heatpump_optimizer import store_schema as store_mod
    from heatpump_optimizer.drift import stored_instant
    from heatpump_optimizer.snapshots import SnapshotRing
    ring = SnapshotRing.from_dict(next(
        (doc for key, doc in stores.items() if store_mod.store_name(key) == "snapshots"), None))
    held = [(when, snap) for snap in ring.snapshots
            if (when := stored_instant(snap.get("taken_at"))) is not None and when <= start]
    if not held:
        return None
    when, snap = max(held, key=lambda pair: pair[0])
    learners = snap.get("learners")
    documents = _snapshot_documents(learners) if isinstance(learners, dict) else {}
    return (when, documents) if documents and "before_reset" not in snap else None


def seed_for(bundle: dict, start: datetime, end: datetime, cut: bool) -> tuple[dict, list[str], bool]:
    """The stores to seed a window starting at ``start`` with, the lines that say which,
    and whether the seed voids the window's verdict (a ``cut`` one seeded too late). The
    export is dated by the newest cycle row, else by ``end``, the uncut document's:
    ``generated_at`` is the wall clock on a synthetic bundle."""
    from heatpump_optimizer import store_schema as store_mod
    stores = bundle.get("stores") or {}
    if not stores:
        return {}, ["RESULT seed=none unit=identifier"], False
    at = max((datetime.fromisoformat(row["t"]) for row in bundle.get("cycle_rows", ())), default=end)
    late = at > start
    if cut and late and (held := snapshot_before(stores, start)):
        when, documents = held
        named = {store_mod.store_name(key) for key in documents}
        missing = sorted({store_mod.store_name(key) for key in stores} - named - {None, "snapshots"})
        return documents, [
            "RESULT seed=snapshot unit=identifier",
            f"RESULT seed_minus_start_s={(when - start).total_seconds():g} unit=s",
            f"RESULT seed_missing={','.join(missing) or 'none'} unit=identifier"], False
    gap = f"{(at - start).total_seconds():g}"
    lines = ["RESULT seed=export unit=identifier", f"RESULT seed_minus_start_s={gap} unit=s"]
    if late:
        lines.append(f"SEED LATER than the window's start by {gap} s: the learners hold its future")
    return stores, lines, cut and late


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
    # Its entry is the only key from a column to its entity.
    skeleton = home_download.replay_half(bundle)
    columns = debugger.trace_columns(home_download.config_of(skeleton))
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
    seed_stores(stores or {})
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "fixture.json"
        path.write_text(json.dumps(replay_doc))
        return replay_mod.run_fixture(path, step_minutes, None)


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


def start_lines(bundle: dict, first: datetime, last: datetime) -> list[str]:
    """How often the integration started inside the window, by the download's own lifecycle
    rows, and under which releases: the replay runs through each start as if it had not stopped."""
    loads = [row for row in bundle.get("lifecycle") or () if row.get("event") == "load"
             and first < datetime.fromisoformat(row["t"]) < last]
    told = [f"RESULT starts_in_window={len(loads)} unit=count"]
    if loads:
        releases = sorted({str(row.get("version", "unknown")) for row in loads})
        told.append(f"STARTED under {', '.join(releases)}: the replay runs this tree without a stop; "
                    "controls.cold_restarts replays one")
    return told


def _main_checks(replay_doc: dict) -> list[tuple[str, bool, str]]:
    """``main()``'s own output, in an interpreter of its own: restarts before the window,
    between two of its cycles, after its last and at its end; then the same day with no
    row of the home's power meter."""
    import replay as replay_mod
    from heatpump_optimizer.const import CONF_POWER_ENTITY
    start = datetime.fromisoformat(replay_doc["window"]["start"]).astimezone(
        timezone.utc) + timedelta(hours=2)
    at = {m: (start + timedelta(minutes=m)).isoformat() for m in (-45, 10, 30, 75, 90)}
    meter = home_download.config_of(replay_doc)[CONF_POWER_ENTITY]
    runs = []
    for changed in ({"controls": {"cold_restarts": [at[m] for m in (90, 75, 10, -45)]}},
                    {"states": {**replay_doc["states"], meter: []}}):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.json"
            path.write_text(json.dumps({**replay_doc, **changed}))
            runs.append(subprocess.run(
                [sys.executable, str(Path(__file__).resolve()), "--fixture", str(path),
                 "--start", start.isoformat(), "--end", at[90], "--step-minutes", "30"],
                capture_output=True, text=True, cwd=ROOT,
                env=replay_mod.child_env("UTC")))  # the document's zone holds, not the caller's
    (proc, said), (unmetered, told) = ((run, run.stdout.splitlines()) for run in runs)
    lines = [ln for ln in said if ln.startswith("RESULT cold_restart")]
    replayed = [json.loads(ln.split("=", 1)[1]) for ln in lines
                if ln.startswith("RESULT cold_restart=")]
    booked = [ln for ln in told if "booked" in ln or "without_a_row" in ln or "verdict" in ln]
    return [(
        "debug replay: the command line prints one cold_restart line for the restart its window "
        "replays, names the one after the last cycle as not replayed, and neither for one "
        "before the window or at its end; run from a shell in UTC it replays in the home's zone",
        proc.returncode == 0 and f"RESULT time_zone={replay_doc['time_zone']} unit=identifier" in said
        and "RESULT cycles=3 unit=count" in said
        and [(row["t"], row["optimization_status"]) for row in replayed] == [(at[30], "not_run")]
        and [ln for ln in lines if not ln.startswith("RESULT cold_restart=")]
        == [f"RESULT cold_restart_not_replayed={at[75]}"],
        f"rc={proc.returncode} {lines} {proc.stderr.strip()[-300:]}"),
        ("debug replay: of a window's spans the one a restart cut open alone is left out of the booked "
         "energy and cost, and the command line counts the spans it compared",
         [ln for ln in said if "booked" in ln] == [
             "RESULT booked=0 unit=count", "RESULT booked_energy_spans=1 of=2 unit=count",
             "RESULT booked_cost_spans=1 of=2 unit=count"], str([ln for ln in said if "booked" in ln])),
        ("debug replay: a home whose mapped power meter has no row does not pass: the command line names the "
         "meter and each total that was compared over nothing",
         unmetered.returncode == 1 and len(booked) == 7 and booked[:3] == [
             "RESULT booked=2 unit=count", "RESULT booked_energy_spans=0 of=2 unit=count",
             "RESULT booked_cost_spans=0 of=2 unit=count"]
         and [ln.split(":")[0] for ln in booked[3:5]] == ["RESULT booked_line=cost", "RESULT booked_line=energy"]
         and booked[5:] == [f"RESULT inputs_without_a_row={meter} unit=identifier",
                            "RESULT smoke_verdict=fail unit=verdict"],
         f"rc={unmetered.returncode} {booked} {unmetered.stderr.strip()[-300:]}")]


def _seed_checks(replay_doc: dict) -> list[tuple[str, bool, str]]:
    """Which stores ``main()`` hands the replay for a window, and what it prints of them."""
    import contextlib
    import io
    from unittest import mock
    from heatpump_optimizer import store_schema as store_mod
    start = datetime.fromisoformat(replay_doc["window"]["start"])
    end = datetime.fromisoformat(replay_doc["window"]["end"])

    def hours(count: float) -> str:
        return (start + timedelta(hours=count)).isoformat()

    def snap(count: float, label: float, **extra) -> dict:
        curve = {"learned_weight": label}
        return {"taken_at": hours(count), "learners": {
            "thermal_learning": {"n": label}, "dhw_profile": {"n": label}, "dhw_draws": {"n": label},
            "price_model": {"days": [label]}, "accuracy": {"samples": []}, "comfort": curve,
            "defrost": None}, **extra}

    told: list[str] = []  # what the last run printed of the booked totals and the download's gaps
    final = {f"{DOMAIN}_x_energy": {"total_energy_kwh": 9.0}, f"{DOMAIN}_x_thermal_learning": {"n": 99}}
    rows = [{"t": hours(count)} for count in (0.5, 20, 10)]

    def run(snapshots: list, *argv: str, cycle_rows=rows, stores=final, counts=None, cycles=1):
        held = {**stores, **({f"{DOMAIN}_x_snapshots": {"snapshots": snapshots}} if snapshots else {})}
        bundle = {"replay": replay_doc, "cycle_rows": cycle_rows, "stores": held}
        seen, out = [], io.StringIO()

        def seeded(doc, given, _step):
            seen.append((doc["window"], given))
            return {"cycles": cycles, "time_zone": "UTC", "counts": {**dict.fromkeys(JUDGED, 0), **(counts or {})},
                    "results": {"agreement": [], "booked": ["energy: x"] if (counts or {}).get("booked") else []},
                    "booked_spans": {"energy": [0, 3]}, "booked_waived": {"cost": "why"},
                    "cold_restarts": [], "cold_restarts_not_replayed": []}

        with mock.patch.object(debug_ingest, "load_bundle", lambda _path: bundle), \
                mock.patch.dict(globals(), run_seeded=seeded), contextlib.redirect_stdout(out):
            main(["--bundle", "B", *argv])
        lines = out.getvalue().splitlines()
        told[:] = [ln for ln in lines if "booked" in ln or "withheld" in ln]
        return seen[0][1], [ln for ln in lines if "seed" in ln.lower()], lines[-1], held

    def verdict(word: str) -> str:
        return f"RESULT smoke_verdict={word} unit=verdict"

    window = ("--start", hours(6), "--end", hours(8))
    key = f"{DOMAIN}_{REPLAY_ENTRY_ID}_"
    good, good_lines, good_word, _ = run([snap(6, 2), snap(7, 3), snap(1, 1)], *window)
    late, late_lines, late_word, late_held = run([snap(7, 3)], *window)
    reset, _, reset_word, reset_held = run([snap(1, 1), snap(5, 2, before_reset={"scope": "x"})], *window)
    whole, whole_lines, whole_word, whole_held = run([snap(-1, 1)])
    spelled, _, _, spelled_held = run([snap(-1, 1)], "--start", start.isoformat(), "--end", end.isoformat())
    tail, tail_lines, tail_word, tail_held = run([snap(1, 1)], "--start", hours(20), "--end", hours(22))
    bare, bare_lines, bare_word, _ = run([], *window, stores={})
    _, norow_lines, _, _ = run([], *window, cycle_rows=[])
    _, _, failed, _ = run([snap(1, 1)], *window, counts={"finite": 1})
    _, _, idle, _ = run([snap(1, 1)], *window, cycles=0)
    _, _, unbooked, _ = run([snap(1, 1)], *window, counts={"booked": 1})
    unbooked_told = list(told)
    _, _, voided, _ = run([], *window, counts={"finite": 1})
    # One edge cut alone: the other half of ``cut`` reads the bundle's own edge.
    head_late, _, head_word, head_held = run([snap(7, 3)], "--start", hours(6))
    tail_late, _, end_word, end_held = run([snap(7, 3)], "--end", hours(8))
    head_good, _, head_good_word, _ = run([snap(5, 2)], "--start", hours(6))
    tail_good, _, end_good_word, _ = run([snap(-1, 2)], "--end", hours(8))
    odd, _, odd_word, _ = run([{"taken_at": "x", "learners": {}}, {"taken_at": hours(2), "learners": None}], *window)
    return [
        ("debug replay: a cut window is seeded from the newest snapshot at or before its start, "
         "each learner in its store's own document, and the stores no snapshot holds are named",
         good == {key + "thermal_learning": {"n": 2}, key + "dhw_profile": {"n": 2}, key + "dhw_draws": {"n": 2},
                  key + "price_model": {"model": {"days": [2]}},
                  key + "accuracy": {"accuracy": {"samples": []}, "comfort": {"learned_weight": 2}}}
         and {store_mod.store_name(name) for name in good} <= set(store_mod.DOMAINS)
         and good_lines == ["RESULT seed=snapshot unit=identifier", "RESULT seed_minus_start_s=0 unit=s",
                            "RESULT seed_missing=energy unit=identifier"]
         and good_word == verdict("pass"), f"{good} {good_lines} {good_word}"),
        ("debug replay: a cut window with no snapshot before it, or only a reset's undo point, is "
         "seeded from the export, says by how much that is later, and its verdict is void either way",
         late == late_held and late_word == reset_word == voided == odd_word == verdict("void") and reset == reset_held
         and late_lines == ["RESULT seed=export unit=identifier", "RESULT seed_minus_start_s=50400 unit=s",
                            "SEED LATER than the window's start by 50400 s: the learners hold its future"]
         and failed == verdict("fail") and len(odd) == 3, f"{late_lines} {late_word} {reset_word} {failed}"),
        ("debug replay: the starts inside the window are counted and their releases named",
         start_lines({"lifecycle": [{"t": hours(count), "event": event, "version": version} for count, event, version in (
             (1, "load", "1.0"), (7, "close", "1.0"), (7.2, "load", "1.0"), (7.5, "load", "1.1"), (9, "load", "1.2"))]},
                     start + timedelta(hours=6), start + timedelta(hours=8))
         == ["RESULT starts_in_window=2 unit=count", "STARTED under 1.0, 1.1: the replay runs this tree without a "
             "stop; controls.cold_restarts replays one"]
         and start_lines({}, start, end) == ["RESULT starts_in_window=0 unit=count"], ""),
        ("debug replay: a window that replayed no cycle, or whose booked cost is not the meter's, "
         "does not pass; the output counts the spans compared and names what was not judged, and why",
         idle == unbooked == verdict("fail") and unbooked_told == [
             "RESULT booked=1 unit=count", "RESULT booked_energy_spans=0 of=3 unit=count",
             "NOT JUDGED booked cost: why", "RESULT booked_line=energy: x", "RESULT withheld={}"],
         f"{idle} {unbooked} {unbooked_told}"),
        ("debug replay: a window cut by --start alone is void with no snapshot before it, and is "
         "seeded from one that is",
         head_late == head_held and head_word == verdict("void")
         and head_good.get(key + "thermal_learning") == {"n": 2} and head_good_word == verdict("pass"),
         f"{head_word} {head_good} {head_good_word}"),
        ("debug replay: a window cut by --end alone is void with no snapshot before it, and is "
         "seeded from one that is",
         tail_late == end_held and end_word == verdict("void")
         and tail_good.get(key + "thermal_learning") == {"n": 2} and end_good_word == verdict("pass"),
         f"{end_word} {tail_good} {end_good_word}"),
        ("debug replay: the uncut replay keeps the export's stores and its verdict, spelled out or "
         "not, though a snapshot precedes it",
         whole == whole_held and spelled == spelled_held and whole_word == verdict("pass")
         and whole_lines[:2] == ["RESULT seed=export unit=identifier", "RESULT seed_minus_start_s=72000 unit=s"],
         f"{whole_lines} {whole_word}"),
        ("debug replay: a window from the export on is not late, one with no stores is seeded with "
         "none, and without cycle rows the replay half's end dates the export",
         tail == tail_held and tail_word == verdict("pass")
         and tail_lines == ["RESULT seed=export unit=identifier", "RESULT seed_minus_start_s=0 unit=s"]
         and not bare and bare_lines == ["RESULT seed=none unit=identifier"] and bare_word == verdict("pass")
         and norow_lines[1] == "RESULT seed_minus_start_s=64800 unit=s",
         f"{tail_lines} {bare_lines} {norow_lines}"),
    ]


def gate_checks() -> list[tuple[str, bool, str]]:
    from heatpump_optimizer import store_schema as store_mod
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
        *_main_checks(replay),
        *_seed_checks(replay),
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
    bundle: dict = {}
    restarted: list[str] = []
    if args.bundle:
        bundle = debug_ingest.load_bundle(args.bundle)
        half = home_download.replay_half(bundle)
        bundle["stores"], restarted = home_download.seed_documents(bundle)
        replay_doc = {**(trace_document(bundle) if args.trace else half),
                      "issued_prices": home_download.issued_prices(bundle)}
    elif args.fixture:
        replay_doc = json.loads(args.fixture.read_text())
    else:
        parser.error("pass --bundle or --fixture")
    held = [datetime.fromisoformat(replay_doc["window"][edge]) for edge in ("start", "end")]
    if args.offender:
        replay_doc = offender_window(replay_doc)
    elif args.start or args.end:
        start = datetime.fromisoformat(args.start or replay_doc["window"]["start"])
        end = datetime.fromisoformat(args.end or replay_doc["window"]["end"])
        replay_doc = trim_replay(replay_doc, start, end)
    first, last = (datetime.fromisoformat(replay_doc["window"][edge]) for edge in ("start", "end"))
    stores, seed_lines, void = seed_for(bundle, first, held[1], cut=first > held[0] or last < held[1])
    verdict = run_seeded(replay_doc, stores or None, args.step_minutes)
    counts, cycles = verdict["counts"], verdict["cycles"]
    print(f"RESULT cycles={cycles} unit=count")
    for name in JUDGED:
        print(f"RESULT {name}={counts[name]} unit=count")
    for name, (judged, spans) in verdict["booked_spans"].items():
        print(f"RESULT booked_{name}_spans={judged} of={spans} unit=count")
    for name, why in verdict["booked_waived"].items():
        print(f"NOT JUDGED booked {name}: {why}")
    for line in verdict["results"]["booked"]:
        print(f"RESULT booked_line={line}")
    for line in home_download.lacking_lines(replay_doc):
        print(line)
    print(f"RESULT time_zone={verdict['time_zone']} unit=identifier")
    if not replay_doc.get("time_zone"):
        print("NO ZONE: the document names none, so its local times are read as UTC")
    print(f"RESULT price_steps_issued={len(replay_doc.get('issued_prices') or ())} unit=count")
    if replay_doc.get("price_series_entity") and not replay_doc.get("issued_prices"):
        print("PRICES END with the recording: no issued price fills the horizon past it, which the "
              "replay plans on its own price model")
    print("WEATHER ENDS with the recording: the forecast past it is the last recorded weather, not "
          "the one the home was given")
    print(f"RESULT learners_restarted={','.join(restarted) or 'none'} unit=identifier")
    for line in [*start_lines(bundle, first, last), *cold_restart_lines(verdict)]:
        print(line)
    for line in seed_lines:
        print(line)
    for line in verdict["results"]["agreement"][:8]:
        print(f"RESULT agreement_line={line}")
    # No cycle replayed is nothing judged, never a pass.
    failed = not cycles or any(counts[name] for name in JUDGED if name != "agreement")
    print(f"RESULT smoke_verdict={'void' if void else 'fail' if failed else 'pass'} unit=verdict")
    return 1 if failed and not void else 0


if __name__ == "__main__":
    raise SystemExit(main())
