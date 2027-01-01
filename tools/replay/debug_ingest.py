#!/usr/bin/env python3
"""Ingest and validate an ``hpo-debug/1``, ``hpo-debug/2`` or ``hpo-debug/3`` debugger bundle.

Generalises the R9-DBG-0 smoke (``dbg_ingest_smoke.py`` at ``eae236d66``):
schema and manifest, ``export.violations`` over the replay half with a
planted-credential null control, and every store document through
``store._sanitize`` and ``AccuracyTracker.from_dict``. The accuracy
monitor is also re-derived from the store window vs the bundle's own cycle rows.
Version 2 adds the minute trace and the lifecycle rows (R10-DRAW-MAP-EVIDENCE
part F): every trace block decodes to its own count, and the manifest's minutes
and missing minutes are re-derived. No trace key is spelled like an entity id, and
a cell either diagnostics pass redacted is counted as a flagged gap. On a
version 1 bundle each of those checks is unfinished, never passed. Version 3
adds ``issued_forecasts``, decoded through the shared ``issued_forecasts``
codec; on v1 and v2 bundles those checks are unfinished. The last
sweep in the download's draw-range view is read with each level weighed by its
steady minutes (``sweep_levels``); with no sweep on record it is unfinished.

    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_ingest.py --bundle B.json
    PYTHONPATH=tests/hastub:tests python3 tools/replay/debug_ingest.py --bundle B.json --corrupt accuracy
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import os
import sys
from datetime import datetime, timedelta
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

import home_download  # noqa: E402
from home_download import load_bundle, missing_replay, read_download, unwrap_download  # noqa: E402,F401

SCHEMAS = ("hpo-debug/1", "hpo-debug/2", "hpo-debug/3")
SCHEMA = SCHEMAS[-1]
#: ``homeassistant.components.diagnostics.REDACTED``: what both passes write.
REDACTED = "**REDACTED**"
TRACE_GAP = "~"  # ``debugger.TRACE_GAP``
TRACE_CHECKS = ("trace-present", "trace-decodes", "trace-manifest", "trace-keys",
                "trace-arbiter", "lifecycle-rows")
ISSUED_FORECAST_CHECKS = ("issued-forecasts-present", "issued-forecasts-decodes",
                          "issued-forecasts-manifest", "issued-forecasts-dropped-order")
PLANTED_SECRET = "sk-ant-api03-abcdefghijklmnop1234567890"


def load_export():
    spec = importlib.util.spec_from_file_location(
        "hpo_replay_export", HERE / "export.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Results:
    def __init__(self) -> None:
        self.fails: list[str] = []
        self.passed: list[str] = []
        self.unfinished: list[str] = []

    def check(self, name: str, ok: bool, note: str = "") -> None:
        mark = "ok" if ok else "FAIL"
        print(f"  {mark}: {name}" + (f" -- {note}" if note else ""))
        (self.passed if ok else self.fails).append(name)

    def unfinish(self, name: str, why: str) -> None:
        """A check the bundle cannot answer: neither passed nor failed."""
        print(f"  unfinished: {name} -- {why}")
        self.unfinished.append(name)


def decode_trace(blocks: list) -> dict:
    """The trace as ``minutes`` (each sampled minute) and ``cols`` (key -> the value
    in force at each, ``None`` for a gap), with what could not be read.

    An empty cell repeats the cell before it; ``TRACE_GAP`` is no reading; a cell
    holding ``REDACTED`` is a gap counted under ``redacted``. A column whose cell
    count is not its block's (a redaction that spanned a separator) is a gap
    for that block, listed under ``broken``.
    """
    minutes: list[datetime] = []
    cols: dict[str, list] = {}
    redacted: dict[str, int] = {}
    broken: list[str] = []
    for index, block in enumerate(blocks):
        n, gaps = block.get("n"), str(block.get("gap", "")).split(",")
        if not isinstance(n, int) or len(gaps) != n or not all(c.isdigit() for c in gaps if c):
            broken.append(f"block {index}: gap")
            continue
        at = datetime.fromisoformat(block["start"])
        offset = len(minutes)
        for i, cell in enumerate(gaps):
            at += timedelta(minutes=(1 + int(cell or 0)) if i else 0)
            minutes.append(at)
        for series in cols.values():
            series.extend([None] * n)
        for key, text in (block.get("cols") or {}).items():
            series = cols.setdefault(key, [None] * (offset + n))
            cells = str(text).split(",")
            if len(cells) != n:
                broken.append(f"block {index}: {key}")
                continue
            value = None
            for i, cell in enumerate(cells):
                if REDACTED in cell:
                    value, redacted[key] = None, redacted.get(key, 0) + 1
                elif cell:
                    value = None if cell == TRACE_GAP else cell
                series[offset + i] = value
    span = int((minutes[-1] - minutes[0]) / timedelta(minutes=1)) + 1 if minutes else 0
    return {"minutes": minutes, "cols": cols, "redacted": redacted, "broken": broken,
            "missing": span - len(minutes)}


def _redacted_fields(node: object, path: str = "") -> set[str]:
    """Each field a diagnostics pass redacted, as ``store_schema.off_domain`` spells it."""
    if isinstance(node, str):
        return {path} if REDACTED in node else set()
    items = node.items() if isinstance(node, dict) else enumerate(node) if isinstance(node, list) else ()
    return {found for key, value in items
            for found in _redacted_fields(value, f"{path}/{key}" if path else str(key))}


def trace_stage(bundle: dict, results: Results) -> None:
    """Stage 5: the trace and the lifecycle rows; unfinished on a version 1 bundle."""
    print("stage 5: the minute trace and the lifecycle rows")
    if bundle.get("schema") not in ("hpo-debug/2", "hpo-debug/3"):
        for name in TRACE_CHECKS:
            results.unfinish(name, f"{bundle.get('schema')!r} carries no trace")
        return
    summary = (bundle.get("manifest") or {}).get("trace") or {}
    decoded = decode_trace(bundle.get("trace") or [])
    keys = list(decoded["cols"])
    print(f"RESULT trace_minutes={len(decoded['minutes'])} unit=count")
    print(f"RESULT trace_missing_minutes={decoded['missing']} unit=count")
    print(f"RESULT trace_columns={len(keys)} unit=count")
    print(f"RESULT trace_redacted_cells={sum(decoded['redacted'].values())} unit=count")
    results.check("trace-present", bool(decoded["minutes"]), f"{len(keys)} columns")
    results.check("trace-decodes", not decoded["broken"], "; ".join(decoded["broken"]))
    results.check("trace-manifest", summary.get("minutes") == len(decoded["minutes"])
                  and summary.get("missing_minutes") == decoded["missing"],
                  f"manifest={summary.get('minutes')}/{summary.get('missing_minutes')} "
                  f"decoded={len(decoded['minutes'])}/{decoded['missing']}")
    results.check("trace-keys", not any("." in key for key in keys),
                  ",".join(k for k in keys if "." in k))
    if summary.get("arbiter") == "present":
        results.check("trace-arbiter", any(k.startswith("arbiter/") for k in keys))
    else:
        results.unfinish("trace-arbiter", str(summary.get("arbiter")))
    rows = bundle.get("lifecycle")
    results.check("lifecycle-rows", isinstance(rows, list) and all(
        isinstance(r, dict) and {"t", "event"} <= r.keys() for r in rows),
        f"{len(rows) if isinstance(rows, list) else rows!r} rows")


def sweep_levels(record: object) -> dict | None:
    """``draw_range.diagnostics_view``'s ``last_sweep`` as a fit may read it.

    A level is weighed by its steady minutes, never by its presence: one under
    ``draw_range.SEGMENT_STEADY_MIN`` of them, or with no drawn mean, is
    ``collapsed`` and never a point. ``kept`` rows are ``(level_kw,
    drawn_mean_kw, steady_minutes)``. ``None`` for a record whose shape is not
    the sweep's.
    """
    from heatpump_optimizer.draw_range import SEGMENT_STEADY_MIN
    levels = record.get("levels") if isinstance(record, dict) else None
    if not isinstance(levels, list) or not all(isinstance(level, dict) for level in levels):
        return None
    kept, collapsed = [], []
    for level in levels:
        cells = [level.get(key) for key in ("level_kw", "drawn_mean_kw", "steady_minutes")]
        read = all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in cells)
        if read and cells[2] >= SEGMENT_STEADY_MIN:
            kept.append(tuple(float(c) for c in cells))
        else:
            collapsed.append(level.get("level_kw"))
    return {"kept": kept, "collapsed": collapsed}


def sweep_fit(points: list[tuple[float, float, float]]) -> tuple[float, float] | None:
    """Drawn mean on level, least squares with each point weighed by its third
    cell (its steady minutes): ``(gain, offset_kw)``, or ``None`` under two
    distinct levels."""
    total = sum(w for _x, _y, w in points)
    if total <= 0 or len({x for x, _y, _w in points}) < 2:
        return None
    mx = sum(x * w for x, _y, w in points) / total
    my = sum(y * w for _x, y, w in points) / total
    sxx = sum(w * (x - mx) ** 2 for x, _y, w in points)
    gain = sum(w * (x - mx) * (y - my) for x, y, w in points) / sxx
    return gain, my - gain * mx


def sweep_stage(bundle: dict, results: Results) -> None:
    """Stage 7: the last sweep's yield in the download's draw-range view."""
    print("stage 7: the last sweep, each level weighed by its steady minutes")
    view = (bundle.get("diagnostics") or {}).get("draw_range")
    record = view.get("last_sweep") if isinstance(view, dict) else None
    if record is None:
        results.unfinish("sweep-levels", "no sweep on record in the draw-range view")
        return
    levels = sweep_levels(record)
    results.check("sweep-levels", levels is not None, f"last_sweep is {type(record).__name__}")
    if levels is None:
        return
    fit = sweep_fit(levels["kept"])
    print(f"RESULT sweep_levels_kept={len(levels['kept'])} unit=count")
    print(f"RESULT sweep_levels_collapsed={len(levels['collapsed'])} unit=count")
    print(f"RESULT sweep_steady_minutes={sum(w for _x, _y, w in levels['kept']):g} unit=minute")
    print(f"RESULT sweep_draw_on_level_gain={'none' if fit is None else round(fit[0], 3)} unit=ratio")


def ingest(bundle: dict, *, corrupt: str = "") -> Results:
    results = Results()
    print("stage 1: schema and manifest")
    results.check("schema", bundle.get("schema") in SCHEMAS,
                  f"schema={bundle.get('schema')!r}")
    manifest = bundle.get("manifest") or {}
    results.check("manifest-cycles", isinstance(manifest.get("cycles"), int)
                  and manifest["cycles"] > 0)
    results.check("manifest-version", bool(manifest.get("integration_version")))
    # A cycle that publishes more than once has a row for each; before the manifest
    # counted both, ``cycles`` was the rows.
    results.check("rows-match", len(bundle.get("cycle_rows") or [])
                  == manifest.get("rows", manifest.get("cycles")))

    print("stage 2: privacy gate over the replay half (export.violations)")
    export = load_export()
    why = missing_replay(bundle)
    results.check("replay-present", why is None, why or "")
    replay_doc = {} if why else bundle["replay"]
    found = export.violations(replay_doc)
    results.check("replay-clean", not found, "; ".join(found[:3]))

    print("stage 2b: null control -- a planted credential must be caught")
    planted = copy.deepcopy(replay_doc)
    planted.setdefault("states", {})["sensor.secret_leak"] = [
        ["2026-01-15T00:00:00+00:00", PLANTED_SECRET, {}, None]]
    caught = export.violations(planted)
    print(f"RESULT planted_leak_caused_violations={len(caught)} unit=count")
    results.check("planted-leak-caught", bool(caught), "; ".join(caught[:2]))

    print("stage 3: store documents through the real loaders")
    from heatpump_optimizer import store as store_mod
    from heatpump_optimizer.accuracy import AccuracyTracker
    from heatpump_optimizer.store_schema import off_domain
    stores = copy.deepcopy(bundle.get("stores") or {})
    results.check("stores-present", bool(stores), f"{len(stores)} stores")
    undeclared = [k for k in stores if store_mod.store_name(k) is None]
    results.check("stores-declared", not undeclared, ",".join(undeclared[:3]))
    dirty = [k for k, document in stores.items()
             if store_mod.quarantines(document)]
    results.check("stores-sanitize-idempotent", not dirty, ",".join(dirty[:3]))
    off = [f"{k}: {field}" for k, document in stores.items() if k not in undeclared
           for field in off_domain(k, document) if field not in _redacted_fields(document)]
    results.check("stores-in-domain", not off, "; ".join(off[:3]))

    accuracy_docs = [k for k in stores if k.endswith("_accuracy")]
    if corrupt == "accuracy" and accuracy_docs:
        document = stores[accuracy_docs[0]]
        if "accuracy" in document:
            document["accuracy"] = {"samples": "poisoned"}
        else:
            document["samples"] = "poisoned"
    tracker = None
    if accuracy_docs:
        document = stores[accuracy_docs[0]]
        payload = document.get("accuracy", document)
        tracker = AccuracyTracker.from_dict(payload)
        loaded = len(tracker.samples)
        print(f"RESULT accuracy_samples_loaded={loaded} unit=count")
        if corrupt == "accuracy":
            results.check("corruption-refused", loaded == 0)
        else:
            results.check("accuracy-loaded", loaded > 0)

    print("stage 4: monitor re-derivation (store window vs bundle rows)")
    if tracker is not None and tracker.samples:
        from heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker as _AT
        # The store holds the tracker's window; the rows hold one sample per
        # cycle, and the tracker may sample less often than cycles run, so a
        # sample repeats across rows. Compare the samples both sides hold,
        # each counted once, keyed by the sample's own time.
        by_time = {}
        for row in bundle.get("cycle_rows", ()):
            sample = row.get("accuracy_sample")
            if sample:
                parsed = AccuracySample.from_dict(
                    {**sample, "t": sample.get("t") or row.get("t")})
                if parsed is not None:
                    by_time.setdefault(parsed.when, parsed)
        held = {s.when: s for s in tracker.samples}
        shared = sorted(set(held) & set(by_time))
        store_tracker, row_tracker = _AT(), _AT()
        store_tracker.samples.extend(held[w] for w in shared)
        row_tracker.samples.extend(by_time[w] for w in shared)
        print(f"RESULT store_window_samples={len(held)} unit=count")
        print(f"RESULT rows_distinct_samples={len(by_time)} unit=count")
        print(f"RESULT shared_samples={len(shared)} unit=count")
        recomputed = store_tracker.temperature_bias()
        row_bias = row_tracker.temperature_bias()
        published = ((bundle.get("diagnostics") or {}).get("accuracy")
                     or {}).get("temperature_bias")
        delta = (abs(recomputed - row_bias)
                 if recomputed is not None and row_bias is not None else None)
        print(f"RESULT store_window_bias={recomputed} unit=celsius")
        print(f"RESULT rows_window_bias={row_bias} unit=celsius")
        print(f"RESULT live_deque_bias={published} unit=celsius")
        print(f"RESULT accuracy_bias_delta={delta} unit=celsius")
        results.check("bias-rederived",
                      delta is not None and delta < 0.05,
                      f"store={recomputed} rows={row_bias} live-deque={published} "
                      f"shared={len(shared)}/{len(held)}")
    else:
        results.check("bias-rederived", False, "no accuracy samples to re-derive")
    trace_stage(bundle, results)
    issued_forecasts_stage(bundle, results)
    sweep_stage(bundle, results)
    return results


def _typed(section: object, key: str, kind: type):
    """``section[key]`` when it is a ``kind``; ``None`` for an absent or misshapen one."""
    value = section.get(key) if isinstance(section, dict) else None
    return value if isinstance(value, kind) else None


def issued_forecasts_stage(bundle: dict, results: Results) -> None:
    """Stage 6: issued_forecasts; unfinished on v1 and v2 bundles."""
    print("stage 6: issued forecasts")
    if bundle.get("schema") != "hpo-debug/3":
        for name in ISSUED_FORECAST_CHECKS:
            results.unfinish(name, f"{bundle.get('schema')!r} carries no issued_forecasts")
        return
    from heatpump_optimizer import const, issued_forecasts
    rows = bundle.get("issued_forecasts")
    rows_ok = isinstance(rows, list)
    results.check("issued-forecasts-present", rows_ok and bool(rows),
                  f"{len(rows) if rows_ok else rows!r} rows")
    broken: list[str] = []
    published = 0
    redacted_cells = 0
    if rows_ok:
        for index, row in enumerate(rows):
            try:
                decoded = issued_forecasts.decode_row(row, price_sources=const.PRICE_SOURCES)
            except ValueError as err:
                broken.append(f"row {index}: {err}")
                continue
            published += sum(1 for pk in decoded["cols"]["price_known"] if pk == 1)
            redacted_cells += sum(decoded["redacted"].values())
    print(f"RESULT issued_forecasts_rows={len(rows) if rows_ok else 0} unit=count")
    print(f"RESULT issued_forecasts_published_steps={published} unit=count")
    print(f"RESULT issued_forecasts_redacted_cells={redacted_cells} unit=count")
    results.check("issued-forecasts-decodes", rows_ok and not broken, "; ".join(broken[:3]))
    manifest = _typed(bundle, "manifest", dict)
    counted = _typed(_typed(manifest, "issued_forecasts", dict), "rows", int)
    dropped = _typed(manifest, "dropped", list)
    if dropped is None:
        results.check("issued-forecasts-manifest", False, "the manifest lists no drops")
        results.check("issued-forecasts-dropped-order", False, "the manifest lists no drops")
        return
    fc_drop = [i for i, d in enumerate(dropped) if isinstance(d, str) and d.startswith("issued_forecasts: ")]
    tr_drop = [i for i, d in enumerate(dropped) if isinstance(d, str) and d.startswith("trace: ")]
    manifest_ok = rows_ok and counted is not None and (
        len(rows) <= counted if fc_drop else len(rows) == counted)
    results.check("issued-forecasts-manifest", manifest_ok,
                  f"manifest={counted} rows={len(rows) if rows_ok else rows!r}")
    order_ok = (not fc_drop) or (
        bundle.get("trace") == [] and (not tr_drop or max(tr_drop) < min(fc_drop))
    )
    results.check("issued-forecasts-dropped-order", order_ok, f"dropped={dropped}")


def _mini_bundle() -> dict:
    """A cheap bundle the gate can ingest: committed replay fixture plus one sample."""
    replay = json.loads((ROOT / "tests" / "replay" / "synthetic-dhw-only.json").read_text())
    sample = {
        "t": "2026-01-15T12:00:00+00:00",
        "predicted_temp": 20.0, "actual_temp": 20.1,
        "predicted_power_kw": 1.0, "actual_power_kw": 1.0,
        "outdoor_temp": -5.0,
    }
    forecast = {
        "t": "2026-01-15T12:00:00+00:00", "n": 2, "step_minutes": 15, "price_source": "tibber",
        "cols": {"prices": "1.2500,~", "price_known": "1,0", "outdoor_temps": "-5.00,",
                 "wind_speeds": "2.00,", "precipitation": "0.00,", "solar_radiation": "0.0,",
                 "humidity": "80.0,"},
    }
    return {
        "schema": SCHEMA,
        "manifest": {"cycles": 1, "integration_version": "gate", "days": 1, "dropped": [],
                     "trace": {"minutes": 3, "missing_minutes": 1, "arbiter": "absent: gate"},
                     "issued_forecasts": {"rows": 1, "first_t": forecast["t"],
                                          "last_t": forecast["t"], "min_steps": 2, "max_steps": 2,
                                          "columns": sorted(forecast["cols"])}},
        "replay": replay,
        "trace": [{"start": "2026-01-15T12:00:00+00:00", "n": 3, "gap": "0,,1",
                   "cols": {"indoor_temp_entity": "21.5,,21.75", "heat_pump_mode_entity": "heat,,~"}}],
        "issued_forecasts": [forecast],
        "lifecycle": [{"t": "2026-01-15T12:00:00+00:00", "event": "start", "version": "gate"}],
        "cycle_rows": [{"t": sample["t"], "accuracy_sample": {
            k: sample[k] for k in sample if k != "t"}}],
        "payload_snapshots": [],
        "stores": {"heatpump_optimizer_foreign_accuracy": {"accuracy": {
            "samples": [sample]}}},
        "store_save_counts": {},
        "diagnostics": {"accuracy": {"temperature_bias": -0.1}},
    }


def _download(bundle: dict) -> dict:
    """The "Download diagnostics" file as Home Assistant writes it: the
    debugger bundle sits under ``data.debug`` beside the entry's own sections."""
    return {"home_assistant": {"version": "gate"}, "data": {"debug": bundle}}


def _tail_repeat_bundle(*, tamper: bool = False, disjoint: bool = False) -> dict:
    """Four store samples, rows covering the newest two and repeating the
    newest across the tail -- the shape a live bundle has when the tracker
    stops sampling while cycle rows continue."""
    base = _mini_bundle()
    stamps = [f"2026-01-15T1{n}:00:00+00:00" for n in range(4)]
    temps = [(20.0, 20.4), (20.0, 19.0), (20.0, 20.1), (20.0, 20.2)]
    samples = [{"t": t, "predicted_temp": p, "actual_temp": a,
                "predicted_power_kw": 1.0, "actual_power_kw": 1.0,
                "outdoor_temp": -5.0} for t, (p, a) in zip(stamps, temps)]
    seq = [samples[2], samples[3], samples[3], samples[3]]
    rows = [{"t": f"2026-01-15T2{n}:00:00+00:00",
             "accuracy_sample": copy.deepcopy(s)} for n, s in enumerate(seq)]
    if tamper:
        rows[1]["accuracy_sample"]["actual_temp"] = 25.0
        rows[2]["accuracy_sample"]["actual_temp"] = 25.0
    if disjoint:
        for row in rows:
            row["accuracy_sample"]["t"] = "2026-02-01T00:00:00+00:00"
    base["manifest"]["cycles"] = len(rows)
    base["cycle_rows"] = rows
    base["stores"] = {"heatpump_optimizer_foreign_accuracy": {"accuracy": {
        "samples": samples}}}
    base["diagnostics"] = {"accuracy": {"temperature_bias": 0.0}}
    return base


def _quiet_ingest(bundle: dict, **kw) -> Results:
    import io
    from contextlib import redirect_stdout
    with redirect_stdout(io.StringIO()):
        return ingest(bundle, **kw)


def _via_file(doc: dict, reader=None) -> dict:
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "download.json"
        path.write_text(json.dumps(doc))
        return (reader or load_bundle)(path)


def gate_checks() -> list[tuple[str, bool, str]]:
    """Cheap ingest arms for ``tests/entities.py``; no coordinator tick."""
    import io
    import tempfile
    from contextlib import redirect_stdout
    bundle = _mini_bundle()
    buf = io.StringIO()
    with redirect_stdout(buf):
        clean = ingest(bundle)
        poisoned = ingest(copy.deepcopy(bundle), corrupt="accuracy")
    leaked = "planted-leak-caught" not in clean.fails
    download = _download(bundle)
    as_handed = _via_file(download, read_download)
    wrapped = _quiet_ingest(_via_file(download))
    repeat = _quiet_ingest(_tail_repeat_bundle())
    tampered = _quiet_ingest(_tail_repeat_bundle(tamper=True))
    disjoint = _quiet_ingest(_tail_repeat_bundle(disjoint=True))
    older = _quiet_ingest({**copy.deepcopy(bundle), "schema": "hpo-debug/1"})
    older_v2 = _quiet_ingest({**copy.deepcopy(bundle), "schema": "hpo-debug/2"})
    bad_len = copy.deepcopy(bundle)
    bad_len["issued_forecasts"][0]["cols"]["wind_speeds"] = "1.0,2.0,3.0"
    bad_len_r = _quiet_ingest(bad_len)
    bad_naive = copy.deepcopy(bundle)
    bad_naive["issued_forecasts"][0]["t"] = "2026-01-15T12:00:00"
    bad_naive_r = _quiet_ingest(bad_naive)
    bad_prior = copy.deepcopy(bundle)
    bad_prior["issued_forecasts"][0]["cols"]["prices"] = "1.2500,9.9999"
    bad_prior_r = _quiet_ingest(bad_prior)
    fc_cut = copy.deepcopy(bundle)
    fc_cut["trace"] = []
    fc_cut["manifest"]["trace"] = {"minutes": 0, "missing_minutes": 0, "arbiter": "absent: gate"}
    fc_cut["issued_forecasts"] = []
    fc_cut["manifest"]["dropped"] = [
        "trace: the oldest 1 of 1 blocks",
        "issued_forecasts: the oldest 1 of 1 rows",
    ]
    fc_cut_r = _quiet_ingest(fc_cut)
    fc_cut_eq = copy.deepcopy(fc_cut)
    fc_cut_eq["manifest"]["issued_forecasts"]["rows"] = 0
    fc_cut_eq_r = _quiet_ingest(fc_cut_eq)
    fc_bad_order = copy.deepcopy(fc_cut)
    fc_bad_order["manifest"]["dropped"] = [
        "issued_forecasts: the oldest 1 of 1 rows",
        "trace: the oldest 1 of 1 blocks",
    ]
    fc_bad_order_r = _quiet_ingest(fc_bad_order)
    split = copy.deepcopy(bundle)
    split["trace"][0]["cols"]["heat_pump_mode_entity"] = REDACTED + ",~"
    cut = _quiet_ingest(split)
    hidden = copy.deepcopy(bundle)
    hidden["trace"][0]["cols"]["heat_pump_mode_entity"] = f"heat,{REDACTED},"
    decoded = decode_trace(hidden["trace"])
    good = bundle["trace"][0]
    gaps = [decode_trace([{**good, "gap": gap}])["broken"] for gap in ("0,", "0,x,1")]
    dotted = copy.deepcopy(bundle)
    dotted["trace"][0]["cols"]["sensor.indoor"] = "1,,"
    keyed = _quiet_ingest(dotted)

    def variant(**change) -> Results:
        changed = copy.deepcopy(bundle)
        for key, value in change.items():
            *path, last = key.split("__")
            node = changed
            for part in path:
                node = node[part]
            node[last] = value
        return _quiet_ingest(changed)

    arms = {
        "schema": variant(schema="hpo-debug/9").fails,
        "empty": variant(trace=[]).fails,
        "manifest": variant(manifest__trace={**bundle["manifest"]["trace"], "minutes": 4}).fails,
        "claimed": variant(manifest__trace={**bundle["manifest"]["trace"], "arbiter": "present"}).fails,
        "lifecycle": variant(lifecycle=[{"t": "2026-01-15T12:00:00+00:00"}]).fails,
        "no replay": variant(replay=None).fails,
        "no configuration": variant(replay__entry={}).fails,
        "no state": variant(replay__states={"sensor.price": []}).fails,
        "text for a number": variant(
            stores={**bundle["stores"], "x_energy": {"total_energy_kwh": "seven"}}).fails,
        "a redacted number": variant(
            stores={**bundle["stores"], "x_energy": {"total_energy_kwh": REDACTED}}).fails,
    }
    present = copy.deepcopy(bundle)
    present["manifest"]["trace"]["arbiter"] = "present"
    present["trace"][0]["cols"]["arbiter/origin"] = "plan,,"
    arbiter = _quiet_ingest(present)
    lead = decode_trace([{**good, "cols": {"a": "5,,", "b": ",,7"}}])["cols"]["b"]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "bundle.json"
        path.write_text(json.dumps(bundle))
        with redirect_stdout(io.StringIO()):
            rc = main(["--bundle", str(path)])
    return [
        ("debug ingest: schema, stores, accuracy, bias, planted leak",
         not clean.fails, ",".join(clean.fails)),
        ("debug ingest: --corrupt accuracy is refused by the loader",
         "corruption-refused" not in poisoned.fails
         and "accuracy-loaded" not in poisoned.fails,
         ",".join(poisoned.fails)),
        ("debug ingest: planted credential is the null control",
         leaked, buf.getvalue()[-200:]),
        ("debug ingest: a download wrapped as HA writes it ingests like the bare bundle",
         not wrapped.fails, ",".join(wrapped.fails)),
        ("debug ingest: read_download keeps the wrapper the harnesses measure",
         as_handed == download, ",".join(sorted(as_handed))),
        ("debug ingest: rows repeating the newest sample and covering half the store re-derive the bias",
         not repeat.fails, ",".join(repeat.fails)),
        ("debug ingest: a shared sample whose row disagrees with the store still fails bias-rederived",
         "bias-rederived" in tampered.fails, ",".join(tampered.fails)),
        ("debug ingest: rows sharing no sample with the store fail bias-rederived (not vacuous)",
         "bias-rederived" in disjoint.fails, ",".join(disjoint.fails)),
        ("debug ingest: an hpo-debug/1 bundle leaves trace and issued_forecasts checks unfinished, none passed",
         set(TRACE_CHECKS) | set(ISSUED_FORECAST_CHECKS) <= set(older.unfinished)
         and not (set(TRACE_CHECKS) | set(ISSUED_FORECAST_CHECKS)) & set(older.passed + older.fails),
         f"unfinished={older.unfinished} passed={older.passed}"),
        ("debug ingest: an hpo-debug/2 bundle runs trace checks and leaves issued_forecasts unfinished",
         set(ISSUED_FORECAST_CHECKS) <= set(older_v2.unfinished)
         and not set(ISSUED_FORECAST_CHECKS) & set(older_v2.passed + older_v2.fails)
         and "trace-present" in older_v2.passed,
         f"unfinished={older_v2.unfinished} passed={older_v2.passed}"),
        ("debug ingest: hpo-debug/3 refuses corrupted length, naive stamp, prior-step numeric price, and out-of-order drops; dropped-row cut relaxes exact count check",
         "issued-forecasts-decodes" in bad_len_r.fails
         and "issued-forecasts-decodes" in bad_naive_r.fails
         and "issued-forecasts-decodes" in bad_prior_r.fails
         and "issued-forecasts-manifest" in fc_cut_r.passed
         and "issued-forecasts-manifest" in fc_cut_eq_r.passed
         and "RESULT issued_forecasts_published_steps=1 unit=count" in buf.getvalue()
         and "issued-forecasts-dropped-order" in fc_cut_r.passed
         and "issued-forecasts-dropped-order" in fc_bad_order_r.fails,
         f"len={bad_len_r.fails} naive={bad_naive_r.fails} prior={bad_prior_r.fails} "
         f"cut={fc_cut_r.fails} eq={fc_cut_eq_r.fails} order={fc_bad_order_r.fails}"),
        ("debug ingest: a trace column a redaction shortened fails trace-decodes",
         "trace-decodes" in cut.fails, ",".join(cut.fails)),
        ("debug ingest: a redacted cell decodes as a counted gap, and the next empty cell "
         "repeats the gap, not the value before it",
         decoded["cols"]["heat_pump_mode_entity"] == ["heat", None, None]
         and decoded["redacted"] == {"heat_pump_mode_entity": 1}
         and decoded["cols"]["indoor_temp_entity"] == ["21.5", "21.5", "21.75"]
         and decoded["missing"] == 1, str(decoded["cols"])),
        ("debug ingest: a gap column of the wrong count or holding a non-number breaks its block",
         gaps == [["block 0: gap"], ["block 0: gap"]], str(gaps)),
        ("debug ingest: a trace key spelled like an entity id fails trace-keys",
         "trace-keys" in keyed.fails and "trace-keys" not in clean.fails, ",".join(keyed.fails)),
        ("debug ingest: an unknown schema, an empty trace, a manifest whose minutes disagree, "
         "a claimed arbiter column that is missing, a lifecycle row without its event, a replay "
         "half that is missing or holds no configuration or no state, and a stored number "
         "replaced by text each fail their own check; a redacted field does not",
         arms == {"schema": ["schema"], "empty": ["trace-present", "trace-manifest"],
                  "manifest": ["trace-manifest"], "claimed": ["trace-arbiter"],
                  "lifecycle": ["lifecycle-rows"], "no replay": ["replay-present"],
                  "no configuration": ["replay-present"], "no state": ["replay-present"],
                  "text for a number": ["stores-in-domain"], "a redacted number": []}, str(arms)),
        ("debug ingest: a present arbiter column passes trace-arbiter; an absent one leaves it "
         "unfinished",
         "trace-arbiter" in arbiter.passed and "trace-arbiter" in clean.unfinished,
         f"{arbiter.passed} {clean.unfinished}"),
        ("debug ingest: a column opening on an empty cell decodes a gap until its first value",
         lead == [None, None, "7"], str(lead)),
        ("debug ingest: the CLI ingests a clean bundle and exits 0", rc == 0, str(rc)),
        *_sweep_gate_checks(clean),
        *home_download.gate_checks(),
    ]


#: A planted sweep: the draw follows the level at ``SWEEP_GAIN``; one level kept two
#: steady minutes of a warm-up transient, one a single minute, and one none.
SWEEP_GAIN = 1.0


def planted_sweep() -> dict:
    levels = [{"fraction": None, "level_kw": kw, "held_c": 30.0 + 5.0 * kw,
               "steady_minutes": 40, "drawn_mean_kw": SWEEP_GAIN * kw, "inlet_mean_c": 30.0}
              for kw in (1.5, 2.0, 2.5, 3.0)]
    levels.insert(0, {**levels[0], "level_kw": 1.0, "steady_minutes": 2, "drawn_mean_kw": 2.2})
    levels.insert(0, {**levels[0], "level_kw": 0.75, "steady_minutes": 1, "drawn_mean_kw": 3.0})
    levels.insert(0, {**levels[0], "level_kw": 0.5, "steady_minutes": 0, "drawn_mean_kw": None})
    return {"started_s": 0.0, "metered_kwh": 1.0, "levels": levels}


def _sweep_gate_checks(clean: Results) -> list[tuple[str, bool, str]]:
    levels = sweep_levels(planted_sweep())
    weighed = sweep_fit(levels["kept"])
    by_presence = sweep_fit([(kw, drawn, 1.0) for kw, drawn, _minutes in levels["kept"]])
    base = _mini_bundle()

    def staged(record: object) -> Results:
        return _quiet_ingest({**copy.deepcopy(base), "diagnostics": {
            **base["diagnostics"], "draw_range": {"last_sweep": record}}})

    held, bad = staged(planted_sweep()), staged({"levels": [3]})
    return [
        ("debug ingest: a sweep level with no steady minutes, or fewer than a steady run's, is "
         "collapsed, never a point, and the kept levels carry their minutes as weights",
         levels["collapsed"] == [0.5, 0.75] and [w for _x, _y, w in levels["kept"]] == [2.0] + [40.0] * 4,
         str(levels)),
        ("debug ingest: the sweep's fit weighs a level by its steady minutes; weighed by "
         "presence (the null) the two-minute level moves the gain further from the planted one",
         weighed is not None and by_presence is not None
         and abs(weighed[0] - SWEEP_GAIN) < 0.1 < abs(by_presence[0] - SWEEP_GAIN)
         and sweep_fit(levels["kept"][:1]) is None and sweep_fit([]) is None,
         f"weighed={weighed} by_presence={by_presence}"),
        ("debug ingest: levels with no weight between them give no fit, and weights summing "
         "to one give the line through them",
         sweep_fit([(1.0, 1.0, 0.0), (2.0, 2.0, 0.0)]) is None
         and sweep_fit([(1.0, 3.0, 0.5), (2.0, 5.0, 0.5)]) == (2.0, 1.0),
         str(sweep_fit([(1.0, 3.0, 0.5), (2.0, 5.0, 0.5)]))),
        ("debug ingest: a lifecycle row holding exactly its instant and its event passes",
         "lifecycle-rows" in _quiet_ingest({**copy.deepcopy(base), "lifecycle": [
             {"t": "2026-01-15T12:00:00+00:00", "event": "start"}]}).passed, ""),
        ("debug ingest: a download with a sweep on record passes sweep-levels, one without "
         "leaves it unfinished, and a record that is not a sweep's fails it",
         "sweep-levels" in held.passed and "sweep-levels" in clean.unfinished
         and "sweep-levels" in bad.fails and sweep_levels("x") is None,
         f"{held.passed} {clean.unfinished} {bad.fails}"),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--bundle", required=True, type=Path)
    parser.add_argument("--corrupt", choices=["", "accuracy"], default="")
    args = parser.parse_args(argv)
    results = ingest(load_bundle(args.bundle), corrupt=args.corrupt)
    ok = not results.fails
    ran = len(results.passed) + len(results.fails)
    print(f"RESULT stages_ok={len(results.passed)}/{ran} unit=count")
    print(f"RESULT unfinished={len(results.unfinished)} unit=count")
    print(f"RESULT smoke_verdict={'pass' if ok else 'fail'} unit=verdict")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
