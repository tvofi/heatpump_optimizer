#!/usr/bin/env python3
"""D15-s1 (round 12) synthetic rehearsal harness for D15.M1-M4.

Metric (one line): per-step counts for D15.M1 (version/gap intake), D15.M2
(LEAK_PROBES, replay-half privacy, non-replay credential-key scan), D15.M3
(debug_ingest checks and vacuous empty-section checks), and D15.M4 (store
_sanitize/quarantines/off_domain, real loaders, and version-mismatch refusal).
Command (from repository root):
    PYTHONPATH=tests/hastub:tests:custom_components:tools/replay python3 dev/audit/rounds/round12/D15/s1/rehearse_m1_m4.py [--bundle B] [--days 7] [--perturb MODE]
Expected (synthetic 7-day bundle, --perturb none, exact counts):
    RESULT m1_restart_gaps=0 unit=count
    RESULT m2_leak_probes_failed=0 unit=count
    RESULT m2_replay_violations=0 unit=count
    RESULT m2_elsewhere_credential_violations=0 unit=count
    RESULT m2_elsewhere_to_redact_bare=21 unit=count
    RESULT m2_elsewhere_to_redact_after_pass=0 unit=count
    RESULT m3_ingest_fails=0 unit=count
    RESULT m3_vacuous_checks=1 unit=count
    RESULT m4_stores_quarantined=0 unit=count
    RESULT m4_stores_off_domain=0 unit=count
    RESULT m4_store_versions_refused=0 unit=count
    RESULT m4_loader_failures=0 unit=count
Baseline SHA: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: Linux x86_64, Python 3.14 CI venv.
Perturbation (--perturb):
    restart_gap            -> m1_restart_gaps rises 0 -> 1 (5400 s tail shift)
    leak_elsewhere         -> m2_elsewhere_credential_violations rises 0 -> 1
    corrupt_accuracy       -> m3_ingest_fails rises 0 -> 1, m3_accuracy_loaded drops 192 -> 0
    corrupt_store          -> m4_stores_quarantined rises 0 -> 7, m4_stores_off_domain rises 0 -> 8
    store_version_mismatch -> m4_store_versions_refused rises 0 -> 1
Null control: --perturb none on tools/replay/dbg_bundle_gen.py synthetic week.
Instrumented symbols: d15_restart_gaps:unwrap, tests.replay:leak_probes,
    replay_doc:violations, replay_doc:SECRET_KEY, replay_doc:SECRET_TEXT,
    diagnostics:TO_REDACT, diagnostics:redacted, debug_ingest:ingest, store:_sanitize,
    store:quarantines, store:off_domain, store:QuarantiningStore,
    accuracy:AccuracyTracker.from_dict, dhw_draws:DrawStats.from_dict,
    dhw_learning:StandbyCooling.load, price_model:PriceShapeModel.from_dict,
    away:parse_return_time, slab_seed:kept.
Count keys: m1_restart_gaps keys on consecutive cycle_rows[].t spacing >= 3 *
    interval_s; m2_elsewhere_credential_violations keys on non-redacted leaves
    under (diagnostics.TO_REDACT - {"name"}) or replay_doc.SECRET_KEY or
    matching replay_doc.SECRET_TEXT outside replay; m2_elsewhere_to_redact_*
    adds "name" before/after diagnostics.redacted; m3_vacuous_checks keys on
    passed debug_ingest checks whose target section is empty;
    m4_stores_quarantined keys on store.quarantines(doc); m4_stores_off_domain
    keys on total paths returned by store.off_domain(key, doc).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import copy
import io
import json
import sys
import time
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

ROOT = Path.cwd()
for _p in (
    ROOT / "tests" / "hastub",
    ROOT / "tests",
    ROOT / "custom_components",
    ROOT / "tools" / "replay",
    ROOT / "dev" / "audit" / "harnesses",
):
    s = str(_p)
    if s not in sys.path:
        sys.path.insert(0, s)

import d15_restart_gaps  # noqa: E402
import dbg_bundle_gen  # noqa: E402
import debug_ingest  # noqa: E402
import replay as replay_tests  # noqa: E402
from homeassistant.components.diagnostics import REDACTED  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away,
    const,
    diagnostics,
    dhw_draws,
    dhw_learning,
    price_model,
    replay_doc,
    slab_seed,
    store as store_mod,
)
from heatpump_optimizer.accuracy import AccuracyTracker  # noqa: E402


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return round(os.getloadavg()[0], 2)
    except OSError:
        return -1.0


def _scan_credentials(
    node: object,
    path: str,
    hits: list[str],
    *,
    include_name: bool,
) -> None:
    keys = diagnostics.TO_REDACT if include_name else (diagnostics.TO_REDACT - {"name"})
    if isinstance(node, dict):
        for key, value in node.items():
            key_s = str(key)
            here = f"{path}.{key_s}" if path else key_s
            is_sensitive = key_s in keys or bool(replay_doc.SECRET_KEY.search(key_s))
            if is_sensitive:
                if value in (None, "", REDACTED) or isinstance(value, bool):
                    continue
                if isinstance(value, (dict, list)) and not value:
                    continue
                hits.append(f"{here}: sensitive key not redacted")
                continue
            _scan_credentials(value, here, hits, include_name=include_name)
    elif isinstance(node, list):
        for idx, item in enumerate(node):
            _scan_credentials(item, f"{path}[{idx}]", hits, include_name=include_name)
    elif isinstance(node, str):
        if any(pat.search(node) for pat in replay_doc.SECRET_TEXT):
            hits.append(f"{path}: SECRET_TEXT match")


def _inject_nan(doc: object) -> bool:
    if isinstance(doc, dict):
        for k, v in list(doc.items()):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                doc[k] = "NaN"
                return True
            if _inject_nan(v):
                return True
        doc["_poison_probe"] = "NaN"
        return True
    if isinstance(doc, list) and doc:
        if isinstance(doc[0], (int, float)) and not isinstance(doc[0], bool):
            doc[0] = "NaN"
            return True
        return _inject_nan(doc[0])
    return False


def _run_m1(raw_doc: dict, perturb: str) -> dict[str, object]:
    bundle, config = d15_restart_gaps.unwrap(raw_doc)
    named = config.get(const.CONF_OPTIMIZATION_INTERVAL)
    interval_s = float(
        named if named is not None else const.DEFAULT_OPTIMIZATION_INTERVAL
    ) * 60.0
    rows = bundle.get("cycle_rows") or []
    stamps = [datetime.fromisoformat(r["t"]) for r in rows]
    if perturb == "restart_gap" and len(stamps) >= 3:
        mid = len(stamps) // 2
        shift = timedelta(seconds=5400.0) - (stamps[mid + 1] - stamps[mid])
        stamps = stamps[: mid + 1] + [t + shift for t in stamps[mid + 1 :]]
    spacing = [(b - c).total_seconds() for c, b in zip(stamps, stamps[1:])]
    gaps = [s for s in spacing if s >= d15_restart_gaps.GAP_INTERVALS * interval_s]
    replay_states = (bundle.get("replay") or {}).get("states") or {}
    return {
        "schema": bundle.get("schema", "unknown"),
        "rows": len(rows),
        "rows_with_version": sum(1 for r in rows if "version" in r),
        "has_manifest_version": int(
            bool((bundle.get("manifest") or {}).get("integration_version"))
        ),
        "restart_gaps": len(gaps),
        "lifecycle_rows": len(bundle.get("lifecycle") or []),
        "replay_empty": int(len(replay_states) == 0),
    }


def _run_m2(bundle: dict, perturb: str, skip_leak_probes: bool) -> dict[str, object]:
    if skip_leak_probes:
        leak_total, leak_failed = 0, 0
    else:
        with redirect_stdout(io.StringIO()):
            probes = replay_tests.leak_probes()
        leak_total = len(probes)
        leak_failed = sum(1 for _name, ok, _detail in probes if not ok)
    export = debug_ingest.load_export()
    replay_found = export.violations(bundle.get("replay") or {})
    planted = copy.deepcopy(bundle.get("replay") or {})
    planted.setdefault("states", {})["sensor.secret_leak"] = [
        ["2026-01-15T00:00:00+00:00", debug_ingest.PLANTED_SECRET, {}, None]
    ]
    planted_caught = export.violations(planted)

    elsewhere = {k: v for k, v in bundle.items() if k != "replay"}
    if perturb == "leak_elsewhere":
        elsewhere = copy.deepcopy(elsewhere)
        diag = elsewhere.setdefault("diagnostics", {})
        if isinstance(diag, dict):
            diag["api_key"] = "SYNTH_UNREDACTED_KEY_12345"
    elsewhere_hits: list[str] = []
    _scan_credentials(elsewhere, "", elsewhere_hits, include_name=False)
    to_redact_bare: list[str] = []
    _scan_credentials(elsewhere, "", to_redact_bare, include_name=True)
    redacted_elsewhere = diagnostics.redacted(copy.deepcopy(elsewhere), [{}, {}])
    to_redact_after: list[str] = []
    _scan_credentials(redacted_elsewhere, "", to_redact_after, include_name=True)
    return {
        "leak_probes_total": leak_total,
        "leak_probes_failed": leak_failed,
        "replay_violations": len(replay_found),
        "planted_caught": len(planted_caught),
        "elsewhere_credential_violations": len(elsewhere_hits),
        "elsewhere_to_redact_bare": len(to_redact_bare),
        "elsewhere_to_redact_after_pass": len(to_redact_after),
    }


def _run_m3(bundle: dict, perturb: str) -> dict[str, object]:
    corrupt = "accuracy" if perturb == "corrupt_accuracy" else ""
    with redirect_stdout(io.StringIO()):
        res = debug_ingest.ingest(copy.deepcopy(bundle), corrupt=corrupt)
    vacuous = 0
    if "lifecycle-rows" in res.passed and not (bundle.get("lifecycle") or []):
        vacuous += 1
    acc_docs = [k for k in (bundle.get("stores") or {}) if k.endswith("_accuracy")]
    loaded_n = 0
    if acc_docs:
        doc = copy.deepcopy(bundle["stores"][acc_docs[0]])
        if corrupt == "accuracy":
            if "accuracy" in doc:
                doc["accuracy"] = {"samples": "poisoned"}
            else:
                doc["samples"] = "poisoned"
        loaded_n = len(AccuracyTracker.from_dict(doc.get("accuracy", doc)).samples)
    return {
        "ingest_passed": len(res.passed),
        "ingest_fails": len(res.fails),
        "ingest_unfinished": len(res.unfinished),
        "vacuous_checks": vacuous,
        "accuracy_loaded": loaded_n,
    }


def _exercise_loader(name: str, payload: dict) -> tuple[bool, str]:
    try:
        if name == "accuracy":
            tr = AccuracyTracker.from_dict(payload.get("accuracy", payload))
            return True, f"samples={len(tr.samples)}"
        if name == "away":
            _ = bool(payload.get("active"))
            _ = away.parse_return_time(payload.get("return_time"))
            _ = isinstance(payload.get("migrated_helpers", False), bool)
            return True, "parsed"
        if name == "dhw_draws":
            ds = dhw_draws.DrawStats.from_dict(payload)
            return True, f"reservoirs={len(ds.reservoirs)}"
        if name == "dhw_profile":
            async def _noop() -> None:
                return None

            sc = dhw_learning.StandbyCooling(
                lambda: SimpleNamespace(dhw_cooling_rate=0.5),
                lambda **_kw: None,
                _noop,
            )
            sc.load(payload)
            return True, f"samples={sc.samples}"
        if name == "energy":
            since = payload.get("since")
            if since is not None and not isinstance(since, str):
                return False, "bad since"
            return True, f"keys={len(payload)}"
        if name == "price_model":
            price_model.PriceShapeModel.from_dict(payload.get("model"))
            return True, f"days_seen={payload.get('days_seen')}"
        if name == "slab_state":
            now = datetime.fromisoformat(payload["at"]) if payload.get("at") else datetime.now(timezone.utc)
            val = slab_seed.kept(
                payload,
                False,
                now,
                SimpleNamespace(room_temperature=20.0, lower_floor_temperature=20.0),
                SimpleNamespace(
                    slab_thermal_mass=1.0,
                    slab_heat_transfer_floored=0.5,
                    two_zone_enabled=False,
                ),
            )
            return True, f"kept={val is not None}"
        return True, "no_specific_loader"
    except Exception as err:  # noqa: BLE001 - report loader refusal/failure
        return False, type(err).__name__


def _run_m4(bundle: dict, perturb: str) -> dict[str, object]:
    stores = copy.deepcopy(bundle.get("stores") or {})
    if perturb == "corrupt_store":
        for doc in stores.values():
            _inject_nan(doc)
    quarantined = 0
    off_domain_total = 0
    undeclared = 0
    loader_failures = 0
    for key, doc in sorted(stores.items()):
        name = store_mod.store_name(key)
        if name is None:
            undeclared += 1
        if store_mod.quarantines(doc):
            quarantined += 1
        off = store_mod.off_domain(key, doc)
        off_domain_total += len(off)
        sanitized = store_mod._sanitize(doc)
        if name is not None and isinstance(sanitized, dict):
            ok, _detail = _exercise_loader(name, sanitized)
            if not ok:
                loader_failures += 1

    # Refused version check via QuarantiningStore._async_migrate_func.
    versions_refused = 0
    test_key = "heatpump_optimizer_rehearsal_version_probe"
    qs = store_mod.QuarantiningStore(
        SimpleNamespace(config=SimpleNamespace(config_dir="")),
        1,
        test_key,
    )
    old_major = 99 if perturb == "store_version_mismatch" else 1
    if old_major != 1:
        orig_surface = qs._surface_version
        qs._surface_version = lambda *_a, **_kw: None
        try:
            try:
                asyncio.run(qs._async_migrate_func(old_major, 0, {}))
            except NotImplementedError:
                if test_key in store_mod._NEWER_ON_DISK:
                    versions_refused += 1
        finally:
            qs._surface_version = orig_surface
            store_mod._NEWER_ON_DISK.discard(test_key)
    return {
        "stores_total": len(stores),
        "stores_undeclared": undeclared,
        "stores_quarantined": quarantined,
        "stores_off_domain": off_domain_total,
        "loader_failures": loader_failures,
        "store_versions_refused": versions_refused,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", default="", help="path to bundle.json[.gz]; synthetic when omitted")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument(
        "--perturb",
        choices=[
            "none",
            "restart_gap",
            "leak_elsewhere",
            "corrupt_accuracy",
            "corrupt_store",
            "store_version_mismatch",
        ],
        default="none",
    )
    ap.add_argument("--skip-leak-probes", action="store_true")
    args = ap.parse_args(argv)

    p0, t0 = time.process_time(), time.thread_time()
    sw0 = _swapins()

    if args.bundle:
        raw_doc = debug_ingest.read_download(Path(args.bundle))
        bundle = debug_ingest.unwrap_download(raw_doc)
    else:
        with redirect_stdout(io.StringIO()):
            bundle = dbg_bundle_gen.build_bundle(args.days)
        raw_doc = bundle

    m1 = _run_m1(raw_doc, args.perturb)
    m2 = _run_m2(bundle, args.perturb, args.skip_leak_probes)
    m3 = _run_m3(bundle, args.perturb)
    m4 = _run_m4(bundle, args.perturb)

    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    sw1 = _swapins()

    print(f"RESULT perturb={args.perturb} unit=mode")
    for prefix, data in (("m1", m1), ("m2", m2), ("m3", m3), ("m4", m4)):
        for k, v in data.items():
            unit = "identifier" if k == "schema" else "count"
            print(f"RESULT {prefix}_{k}={v} unit={unit}")
    print(f"RESULT thread_factor={round(dp / dt, 4)} unit=ratio")
    print(f"RESULT load1={_load1()} unit=load")
    print(f"RESULT swapins={sw1 - sw0} unit=count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
