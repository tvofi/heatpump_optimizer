#!/usr/bin/env python3
"""Generate a synthetic-week ``hpo-debug/3`` debugger bundle.

Promoted from the R9-DBG-0 prototype at ``eae236d66``. Drives
``tests/replay.py:run_fixture`` over the committed DHW-only fixture repeated
day by day, records a slim per-cycle row plus one payload snapshot per day,
and harvests every ``heatpump_optimizer_*`` store document from the HA-stub
disk. Its minute trace is the fixture's mapped inputs sampled each minute
through the collector's own encoder (``debugger.trace_cell``, ``trace_add``), so
a replay of the trace and of the replay half read the same week.

    PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 7 --out DIR
    PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 1 --out DIR
    PYTHONPATH=tests/hastub:tests python3 tools/replay/dbg_bundle_gen.py --days 1 --restart 2026-01-15T12:00:00+01:00=9.9.9 --out DIR

Each row names the release that ran it and ``lifecycle`` holds the collection's
start, both as the collector writes them. ``--restart ISO[=VERSION]`` plants a
cold restart there (``controls.cold_restarts``), logged as a close and a load;
VERSION is the release from then on, else the one that ran before it. The first
refresh after it is a row of its own, at the restarted cycle's time.
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import sys
import tempfile
import time
from datetime import timedelta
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

SCHEMA = debug_ingest.SCHEMA
FIXTURE = ROOT / "tests" / "replay" / "synthetic-dhw-only.json"
GENERATOR = "tools/replay/dbg_bundle_gen.py"


def _shift(iso: str | None, days: int) -> str | None:
    if iso is None:
        return None
    from datetime import datetime
    return (datetime.fromisoformat(iso) + timedelta(days=days)).isoformat()


def _shift_times(node: object, days: int) -> object:
    """``node`` with every ISO time in it moved ``days`` days: a price list names the
    hours its prices hold for, and a repeated day's prices hold on that day."""
    from heatpump_optimizer.replay_doc import ISO_TIME
    if isinstance(node, str) and ISO_TIME.match(node):
        return _shift(node, days)
    if isinstance(node, dict):
        return {key: _shift_times(value, days) for key, value in node.items()}
    return [_shift_times(value, days) for value in node] if isinstance(node, list) else node


def extend_fixture(days: int) -> dict:
    """Repeat the recorded day ``days`` times, shifting stamps by whole days."""
    fixture = json.loads(FIXTURE.read_text())
    start = fixture["window"]["start"]
    out_states: dict[str, list] = {}
    for entity, rows in fixture["states"].items():
        extended: list = []
        for day in range(days):
            for updated, state, attrs, reported in rows:
                extended.append([
                    _shift(updated, day), state, _shift_times(attrs, day), _shift(reported, day)])
        out_states[entity] = extended
    fixture["states"] = out_states
    fixture["window"] = {
        "start": start,
        "end": _shift(fixture["window"]["end"], days - 1),
    }
    return fixture


def _value_at(rows: list, minute) -> str | None:
    """The state in force at ``minute`` in sorted export rows, ``None`` before them."""
    from datetime import datetime
    found = None
    for updated, state, _attrs, _reported in rows:
        if datetime.fromisoformat(updated) > minute:
            break
        found = state
    return found


def trace_blocks(fixture: dict) -> list[dict]:
    """The fixture's window sampled each minute as the collector samples it."""
    from datetime import datetime, timezone
    from heatpump_optimizer import debugger
    entry = fixture["entry"]
    columns = debugger.trace_columns({**entry.get("data", {}), **entry.get("options", {})})
    states = fixture["states"]
    minute = datetime.fromisoformat(fixture["window"]["start"]).astimezone(timezone.utc)
    end = datetime.fromisoformat(fixture["window"]["end"]).astimezone(timezone.utc)
    blocks, block = [], None
    while minute < end:
        cells = {key: debugger.trace_cell(eid, _value_at(states.get(eid, []), minute))
                 for key, eid in columns.items()}
        if block is None or not debugger.trace_add(block, minute, cells):
            if block is not None:
                blocks.append(debugger.trace_encode(block))
            block = debugger.trace_open(minute)
            debugger.trace_add(block, minute, cells)
        minute += debugger.TRACE_EVERY
    return blocks + ([debugger.trace_encode(block)] if block else [])


class LifecycleLog:
    """The lifecycle rows of a replayed collection, written by the collector's own
    ``mark``: a start at the first cycle, then a close and a load at the first cycle
    each later coordinator runs. The replay loses no time over a restart, so both
    carry that cycle's time."""

    def __init__(self, restarts: list[tuple[str, str | None]]) -> None:
        from datetime import datetime
        self._releases = [(datetime.fromisoformat(at), release) for at, release in sorted(
            restarts, key=lambda row: datetime.fromisoformat(row[0])) if release]
        self._collector = None
        self._coordinator: object = None

    @property
    def rows(self) -> list[dict]:
        return self._collector.lifecycle if self._collector else []

    def cycle(self, coordinator, now) -> str:
        """Log ``coordinator``'s cycle at ``now``; the release that ran it."""
        from heatpump_optimizer import debugger
        release = (ROOT / "VERSION").read_text().strip()
        for at, planted in self._releases:
            release = planted if at <= now else release
        if self._collector is None:
            self._collector = debugger.DebugCollector(coordinator.hass, "lifecycle", lambda coro: coro.close())
            self._collector.started_at, self._collector.version = now, release
            self._collector.mark("start", now)
        elif coordinator is not self._coordinator:
            self._collector.mark("close", now)
            self._collector.version = release
            self._collector.mark("load", now)
        self._coordinator = coordinator
        return release


def build_bundle(days: int, drop: set[str] | None = None,
                 restarts: list[tuple[str, str | None]] | None = None) -> dict:
    drop = drop or set()
    fixture = extend_fixture(days)
    if restarts:
        fixture.setdefault("controls", {})["cold_restarts"] = [at for at, _ in restarts]
    log = LifecycleLog(restarts or [])
    import replay
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import coordinator as cm, debugger, issued_forecasts

    rows: list[dict] = []
    payload_snapshots: list[dict] = []
    collectors: list[tuple[object, debugger.DebugCollector]] = []
    issued_fc: list[dict] = []
    seen: dict[str, object] = {}
    real_tick = cm.HeatPumpOptimizerCoordinator._async_update_data

    async def recording_tick(self):
        if debugger.collector_for(self) is None:
            col = debugger.DebugCollector(
                self.hass, self.entry.entry_id, lambda coro: coro.close())
            col.started_at = dt_util.utcnow()
            debugger.attach(self, col)
            collectors.append((self, col))
        began = time.perf_counter()
        data = await real_tick(self)
        seen["coord"] = self
        wall_ms = round((time.perf_counter() - began) * 1000.0, 1)
        sample = None
        acc = getattr(self, "_accuracy", None)
        if acc is not None and acc.samples:
            s = acc.samples[-1]
            sample = {
                "predicted_power_kw": s.predicted_power_kw,
                "actual_power_kw": s.actual_power_kw,
                "predicted_temp": s.predicted_temp,
                "actual_temp": s.actual_temp,
                "outdoor_temp": s.outdoor_temp,
            }
        action = data.get("current_action") or {}
        row = {
            "t": dt_util.now().isoformat(),
            "mode": data.get("mode"),
            "action_mode": action.get("mode"),
            "action_kw": action.get("power"),
            "heat_pump_on": action.get("heat_pump_on"),
            "solve_wall_ms": wall_ms,
            "payload_solve_time_ms": data.get("solve_time_ms"),
            "solve_failures": getattr(self, "_solve_failures", None),
            "prices_rows": len(getattr(self, "_prices", ()) or ()),
            "weather_stale_h": data.get("weather_forecast_stale_hours"),
            "indoor_temp": data.get("indoor_temperature"),
            "outdoor_temp": data.get("outdoor_temperature"),
            "dhw_temp": data.get("dhw_temperature"),
            "accuracy_sample": sample,
            "learners_frozen": data.get("learners_frozen"),
            "input_health": data.get("input_health"),
            "version": log.cycle(self, dt_util.utcnow()),
        }
        for key in drop:
            row.pop(key, None)
        rows.append(row)
        if len(rows) % 48 == 1:
            payload_snapshots.append({"cycle": len(rows) - 1, "data": data})
        return data

    import tempfile
    cm.HeatPumpOptimizerCoordinator._async_update_data = recording_tick
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "week-fixture.json"
            path.write_text(json.dumps(fixture))
            verdict = replay.run_fixture(path, None, None)
    finally:
        cm.HeatPumpOptimizerCoordinator._async_update_data = real_tick
        for coord_obj, col in collectors:
            issued_fc.extend(col.issued_forecasts)
            debugger._COLLECTORS.pop(coord_obj, None)

    from homeassistant.helpers import storage as stub_storage
    stores: dict[str, dict] = {}
    save_counts: dict[str, int] = {}
    for key, document in sorted(stub_storage._DISK.items()):
        if not key.startswith("heatpump_optimizer"):
            continue
        stores[key] = json.loads(document)
        save_counts[key] = stub_storage.SAVE_COUNTS.get(key, 0)

    diagnostics_view = None
    coord = seen.get("coord")
    if coord is not None:
        from heatpump_optimizer import diagnostics as diag_mod
        diagnostics_view = diag_mod._coordinator_snapshot(coord)

    version = (ROOT / "VERSION").read_text().strip()
    trace = trace_blocks(fixture)
    return {
        "schema": SCHEMA,
        "manifest": {
            "sections": dict(debugger.SECTION_VERSIONS),
            "trace": debugger.trace_summary(trace),
            "issued_forecasts": issued_forecasts.horizon_summary(issued_fc),
            "dropped": [],
            "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "generator": GENERATOR,
            "integration_version": version,
            "days": days,
            "cycles": len(rows),
            "replay_verdict": verdict,
            "dropped_slim_fields": sorted(drop),
        },
        "replay": fixture,
        "trace": trace,
        "issued_forecasts": issued_fc,
        "lifecycle": log.rows,
        "cycle_rows": rows,
        "payload_snapshots": payload_snapshots,
        "stores": stores,
        "store_save_counts": save_counts,
        "diagnostics": diagnostics_view,
    }


def _restart_reader(bundle: dict, repo: str, *argv: str) -> list[str]:
    """What ``d15_restart_gaps.py`` prints of ``bundle``, dating releases by ``repo``'s tags."""
    import contextlib
    import importlib.util
    import io
    from unittest import mock
    path = ROOT / "dev" / "audit" / "harnesses" / "d15_restart_gaps.py"
    spec = importlib.util.spec_from_file_location("d15_restart_gaps", path)
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()) as out:
        held = Path(tmp) / "bundle.json"
        held.write_text(json.dumps(bundle))
        with mock.patch.object(sys, "argv", [str(path), "--bundle", str(held), "--repo", repo, *argv]):
            reader.main()
    return out.getvalue().splitlines()


def _restart_checks(planted: list[dict]) -> list[tuple[str, bool, str]]:
    """The reader over generated rows, and over tags planted around a gap at 04:00."""
    from throwaway_git import throwaway_git_env, throwaway_git_init
    import subprocess
    rows = [{"t": f"2026-01-15T0{n // 2}:{n % 2 * 3}0:00+00:00"} for n in range(16)]
    tags = {"v1.9.0": 1, "v1.10.0": 2, "v2.0.0-beta.1": 3, "archive/handoff/x": 3, "archive/v3.0.0": 3, "v4.0.0": 6}
    with tempfile.TemporaryDirectory() as repo:
        throwaway_git_init(repo, "-q")
        for name, hour in {None: 0, **tags}.items():
            command = ["commit", "-q", "--allow-empty", "-m", "x"] if name is None else ["tag", "-a", "-m", "x", name]
            subprocess.run(["git", "-C", repo, *command], check=True, env={
                **throwaway_git_env(), "GIT_COMMITTER_DATE": f"2026-01-15T0{hour}:00:00+00:00"})
        spaced = _restart_reader({"cycle_rows": rows}, repo, "--plant", "5400")
        early = _restart_reader({"cycle_rows": [rows[0], rows[4]]}, repo)
    quiet = _restart_reader({"cycle_rows": rows, "lifecycle": planted[:1]}, str(ROOT))
    logged = _restart_reader({"cycle_rows": rows, "lifecycle": planted[:3]}, str(ROOT))
    return [
        ("debug generator: the restart reader dates a gap by the newest vX.Y.Z tag before it, never an "
         "archive or a pre-release tag, and names none where none precedes it",
         [ln for ln in spaced if ln.startswith("GAP")]
         == ["GAP from=2026-01-15T04:00:00+00:00 seconds=5400 release=v1.10.0"]
         and early[-2] == "GAP from=2026-01-15T00:00:00+00:00 seconds=7200 release=unknown", f"{spaced} {early}"),
        ("debug generator: the restart reader prints one RESTART for a lifecycle with one planted "
         "restart, on its release, and none for one with none",
         [ln for ln in quiet if ln.startswith("RESTART")] == []
         and [ln for ln in logged if ln.startswith("RESTART")]
         == [f"RESTART at={planted[2]['t']} version=9.9.9 closed={planted[1]['t']}"], f"{quiet} {logged}"),
    ]


class _StandIn:
    """The coordinator surface a stood-in cycle reads. A class of its own, so the debugger's
    ``WeakKeyDictionary`` can key on it, which a ``SimpleNamespace`` refuses."""

    def __init__(self) -> None:
        from harness import FakeEntry, FakeHass
        self.hass, self.entry = FakeHass(), FakeEntry()


def _built_bundle(*argv: str) -> dict:
    """``main()``'s bundle with the replay stood in for: two cycles of one coordinator, then
    one of a new coordinator per ``cold_restarts`` instant. The cycle itself is not driven."""
    import asyncio
    import contextlib
    import io
    from datetime import datetime
    from unittest import mock
    import replay
    from heatpump_optimizer import coordinator as cm, diagnostics
    from homeassistant.util import dt as dt_util

    async def published(_self) -> dict:
        return {}

    def run_fixture(path, _step, _inject) -> dict:
        fixture = json.loads(path.read_text())
        start = datetime.fromisoformat(fixture["window"]["start"])
        first = _StandIn()
        cycles = [(first, start), (first, start + timedelta(minutes=30))] + [
            (_StandIn(), datetime.fromisoformat(at))
            for at in (fixture["controls"]["cold_restarts"] if "controls" in fixture else [])]
        for coordinator, at in cycles:
            dt_util.freeze(at)
            asyncio.run(cm.HeatPumpOptimizerCoordinator._async_update_data(coordinator))
        dt_util.freeze(None)
        return {}

    with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()), \
            mock.patch.object(cm.HeatPumpOptimizerCoordinator, "_async_update_data", published), \
            mock.patch.object(replay, "run_fixture", run_fixture), \
            mock.patch.object(diagnostics, "_coordinator_snapshot", lambda _coord: {}):
        main(["--days", "1", "--out", out, *argv])
        return json.loads((Path(out) / "bundle.json").read_text())


def gate_checks() -> list[tuple[str, bool, str]]:
    one = extend_fixture(1)
    two = extend_fixture(2)
    entity = next(iter(one["states"]))
    from datetime import datetime, timezone
    from heatpump_optimizer import debugger
    blocks = trace_blocks(one)
    decoded = debug_ingest.decode_trace(blocks)
    columns = debugger.trace_columns({**one["entry"]["data"], **one["entry"].get("options", {})})
    window = [datetime.fromisoformat(one["window"][k]).astimezone(timezone.utc)
              for k in ("start", "end")]

    def held(eid: str, minute) -> str:  # the oracle: the newest row not after the minute
        rows = [r for r in one["states"].get(eid, []) if datetime.fromisoformat(r[0]) <= minute]
        return debugger.trace_cell(eid, rows[-1][1] if rows else None)

    probes = [0, 600, len(decoded["minutes"]) - 1]
    wrong = [(key, i) for key, eid in columns.items() for i in probes
             if (decoded["cols"][key][i] or debugger.TRACE_GAP) != held(eid, decoded["minutes"][i])]
    noon = window[0] + timedelta(hours=12)
    log = LifecycleLog([((noon + timedelta(hours=2)).isoformat(), "9.9.10"), (noon.isoformat(), "9.9.9"),
                        ((noon + timedelta(hours=1)).isoformat(), None)])
    empty = log.rows
    first, second = _StandIn(), _StandIn()
    ran = [log.cycle(coord, noon + timedelta(hours=h)) for coord, h in (
        (first, -1), (first, -0.5), (second, 0), (second, 1), (first, 2))]
    own = (ROOT / "VERSION").read_text().strip()
    marks = [(row["t"], row["event"], row["version"]) for row in log.rows]
    at = [(noon + timedelta(hours=h)).isoformat() for h in (-1, 0, 2)]
    args = _parser().parse_args(["--restart", "A", "--restart", "B=9.9.9"])
    plain = _built_bundle()
    upgraded = _built_bundle("--restart", "2026-01-15T12:00:00+01:00=9.9.9")
    return _restart_checks(log.rows) + [
        ("debug generator: the bundle's rows carry their release and its lifecycle the planted restart, "
         "which its replay half names; one with none planted holds the start alone and no control",
         [row["version"] for row in plain["cycle_rows"]] == [own, own]
         and [row["event"] for row in plain["lifecycle"]] == ["start"] and "controls" not in plain["replay"]
         and [row["version"] for row in upgraded["cycle_rows"]] == [own, own, "9.9.9"]
         and [(row["event"], row["version"]) for row in upgraded["lifecycle"]]
         == [("start", own), ("close", own), ("load", "9.9.9")]
         and upgraded["replay"]["controls"] == {"cold_restarts": ["2026-01-15T12:00:00+01:00"]},
         f"{plain['lifecycle']} {upgraded['lifecycle']} {upgraded['replay'].get('controls')}"),
        ("debug generator: a row names the release that ran it, and the lifecycle holds the start, then "
         "a close by the old release and a load by the new one per restart",
         empty == [] and ran == [own, own, "9.9.9", "9.9.9", "9.9.10"] and marks == [
             (at[0], "start", own), (at[1], "close", own), (at[1], "load", "9.9.9"),
             (at[2], "close", "9.9.9"), (at[2], "load", "9.9.10")], f"{ran} {marks}"),
        ("debug generator: --restart takes an instant with or without the release that follows it",
         args.restart == [("A", None), ("B", "9.9.9")] and _parser().parse_args([]).restart == [],
         str(args.restart)),
        ("debug generator: the trace arm samples every minute of the window, in UTC-day blocks",
         decoded["minutes"][0] == window[0] and decoded["minutes"][-1] == window[1] - debugger.TRACE_EVERY
         and decoded["missing"] == 0 and len(blocks) == 2
         and debugger.trace_summary(blocks)["minutes"] == 1440,
         f"{decoded['minutes'][0]} {decoded['minutes'][-1]} {len(blocks)}"),
        ("debug generator: each traced minute holds the cell of the state in force then",
         not wrong and len(columns) > 3, str(wrong[:5])),
        ("debug generator: before an entity's first row no state is in force",
         _value_at([], window[0]) is None
         and _value_at(one["states"][entity], window[0] - debugger.TRACE_EVERY * 10 ** 6) is None, ""),
        ("debug generator: schema id is hpo-debug/3",
         SCHEMA == "hpo-debug/3", SCHEMA),
        ("debug generator: extend_fixture(1) keeps the committed window",
         one["window"] == json.loads(FIXTURE.read_text())["window"],
         str(one["window"])),
        ("debug generator: extend_fixture(2) doubles state rows and shifts end",
         len(two["states"][entity]) == 2 * len(one["states"][entity])
         and two["window"]["end"] != one["window"]["end"],
         f"n1={len(one['states'][entity])} n2={len(two['states'][entity])}"),
        ("debug generator: --out default is empty so the CLI mkdtemps",
         _parser().parse_args([]).out == "",
         f"default={_parser().parse_args([]).out!r}"),
    ]


def _restart(text: str) -> tuple[str, str | None]:
    at, _, release = text.partition("=")
    return at, release or None


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--days", type=int, default=7)
    parser.add_argument("--out", default="",
                        help="directory for bundle.json[.gz]; mkdtemp when omitted")
    parser.add_argument("--restart", action="append", default=[], type=_restart, metavar="ISO[=VERSION]",
                        help="plant a cold restart, on VERSION from then on; repeatable")
    parser.add_argument("--slim-fields", default="",
                        help="comma list of slim-row fields to drop")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    drop = {s.strip() for s in args.slim_fields.split(",") if s.strip()}
    bundle = build_bundle(args.days, drop, args.restart)

    from datetime import datetime as _dt

    def _default(obj: object) -> object:
        if isinstance(obj, _dt):
            return obj.isoformat()
        raise TypeError(f"unserialisable: {type(obj).__name__}")

    def _dumps(node: object) -> str:
        return json.dumps(node, default=_default)

    raw = _dumps(bundle).encode()
    packed = gzip.compress(raw, 6)
    out_dir = (Path(args.out) if args.out
               else Path(tempfile.mkdtemp(prefix="hpo-debug-bundle-")))
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "bundle.json").write_bytes(raw)
    (out_dir / "bundle.json.gz").write_bytes(packed)
    rows = bundle["cycle_rows"]
    row_bytes = len(_dumps(rows).encode())
    print(f"RESULT bundle_schema={SCHEMA} unit=identifier")
    print(f"RESULT cycles={len(rows)} unit=count")
    print(f"RESULT stores={len(bundle['stores'])} unit=count")
    print(f"RESULT raw_bytes={len(raw)} unit=byte")
    print(f"RESULT gz_bytes={len(packed)} unit=byte")
    print(f"RESULT cycle_row_bytes={row_bytes} unit=byte")
    print(f"RESULT mean_row_bytes={row_bytes // max(len(rows), 1)} unit=byte")
    print("RESULT thread_factor=1.0 unit=ratio")
    print(f"RESULT out_dir={out_dir} unit=path")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
