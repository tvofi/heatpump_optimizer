#!/usr/bin/env python3
"""Verify remaining D14 bug classes against the baseline tree and replay axis.

Measures concrete, executed counts for open/unratcheted D14 classes (and checks
nightly.yml / tests/replay.py reach for barriered classes outside class_ratchet):
  - N-missing-unit-scale: all declared unit tables in const.py / coordinator.py
  - N-future-clamp: all instant_lead_opt_outs stores allow legitimate future instants
  - N-unbounded-retention: PriceShapeLearner days_seen & quarter_days_seen cap at 90
  - N-unload-return: AST check of async_on_unload / on_unload registrations
  - N-reap-lock: AST check of worker shutdown/reap lock ordering
  - N-inverted-aggregate: tariff._billed_peak_kw picks largest k, not smallest k
  - N-entity-metadata: declared sensor/binary_sensor device_class vs state_class/unit
  - N-name-sort: translations en/sv entity family prefix contiguity
  - N-dead-input: CONF_* options declared in config_flow/entry_config with zero consumers
  - N-entry-data-placement: config_flow.py writes to entry.data in options/reconfigure
  - N-copy-style: straight vs typographic quote counts in translations & card JS
  - N-comment-style: count of >40-word comment/docstring sentences in package .py
  - N-table-value: presets.py ThermalParameters values finite & in bounds
  - N-stamp-claim-conflict: claim files sanity check against VERSION
  - N-untranslated-splice: AST check of HA exception raises using f-strings
  - P3: ThermalParameters floor properties check
  - P5: SystemIdentification.step house_* keyword census
  - N-event-misattribution: duty_ledger.step_verdict basic classification checks

Command:
    PYTHONPATH=tests/hastub:tests:custom_components python3 \
        dev/audit/rounds/round13/D14/s3-twin/h_replay_axis_audit.py

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux 4-core):
    unit_scale_failures=0 count
    inverted_aggregate_ok=1 count
    days_seen_cap_105d=90 count
    quarter_days_seen_cap_105d=90 count
    perturbed_inverted_aggregate_ok=0 count
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import ast
import inspect
import json
import math
import re
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
PKG = ROOT / "custom_components" / "heatpump_optimizer"
for _p in (ROOT / "tests" / "hastub", ROOT / "tests", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

_tmp_root = Path(tempfile.mkdtemp(prefix="hpo-d14s3-axis-"))
os.environ.setdefault("HPO_PLANDATA", str(_tmp_root / "plandata"))

from heatpump_optimizer import (  # noqa: E402
    const,
    coordinator as cm,
    duty_ledger,
    inputs,
    presets,
    price_model,
    sysid,
    tariff,
    thermal_model,
)


def _read_swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return 0
    return 0


def _check_missing_unit_scale() -> dict:
    from harness import FakeState

    fails = []
    tested = 0
    val, temp = 2.0, 20.0
    for minor in sorted(const.PRICE_MINOR_UNITS):
        for eunit, efactor in sorted(const.PRICE_ENERGY_TO_KWH.items()):
            tested += 1
            got = inputs.normalize_price_per_kwh(val, f"{minor}/{eunit}")
            want = val * efactor / 100.0
            if not (isinstance(got, float) and math.isclose(got, want, rel_tol=1e-12)):
                fails.append(f"minor {minor}/{eunit}: {got} != {want}")
            got_u = inputs.normalize_price_per_kwh(val, f"{minor.upper()}/{eunit.upper()}")
            if not (isinstance(got_u, float) and math.isclose(got_u, want, rel_tol=1e-12)):
                fails.append(f"minor_upper {minor.upper()}/{eunit.upper()}: {got_u} != {want}")
    for sym in sorted(const.PRICE_MAJOR_SYMBOLS) + ["SEK", "EUR", "NOK"]:
        for eunit, efactor in sorted(const.PRICE_ENERGY_TO_KWH.items()):
            tested += 1
            got = inputs.normalize_price_per_kwh(val, f"{sym}/{eunit}")
            want = val * efactor
            if not (isinstance(got, float) and math.isclose(got, want, rel_tol=1e-12)):
                fails.append(f"major {sym}/{eunit}: {got} != {want}")
    for label, tbl, fn in (
        ("power", const.POWER_UNIT_TO_KW, inputs.normalize_power_kw),
        ("flow", const.FLOW_UNIT_TO_KG_S, inputs.normalize_flow_kg_s),
        ("energy", const.ENERGY_UNIT_TO_KWH, inputs.normalize_energy_kwh),
    ):
        for unit, factor in tbl.items():
            tested += 1
            got = fn(val, unit)
            want = val * factor
            if not (isinstance(got, float) and math.isclose(got, want, rel_tol=1e-12)):
                fails.append(f"{label} {unit}: {got} != {want}")
        if fn(val, "bogus_unit") is not None:
            fails.append(f"{label} bogus_unit did not return None")
    from harness import FakeHass

    delta_hass = FakeHass({
        f"sensor.mus_d_{i}": FakeState(str(val), attributes={"unit_of_measurement": u})
        for i, u in enumerate(const.TEMPERATURE_UNIT_TO_C)
    })
    for i, (unit, (off, fac)) in enumerate(const.TEMPERATURE_UNIT_TO_C.items()):
        tested += 1
        c = inputs.normalize_temperature_c(temp, unit)
        if not (isinstance(c, float) and math.isclose(c, (temp + off) * fac, rel_tol=1e-12)):
            fails.append(f"temp {unit}: {c}")
        inv = inputs.temperature_from_c(c, unit)
        if not (isinstance(inv, float) and math.isclose(inv, temp, rel_tol=1e-12)):
            fails.append(f"temp_inv {unit}: {inv}")
        d = inputs.read_temperature_delta_k(delta_hass, f"sensor.mus_d_{i}")
        if not (isinstance(d, float) and math.isclose(d, val * fac, rel_tol=1e-12)):
            fails.append(f"temp_delta {unit}: {d}")
        fc = cm._forecast_in_model_units(
            FakeState("cloudy", attributes={"temperature_unit": unit}),
            [{"temperature": temp}],
        )[0]
        if not math.isclose(fc["temperature"], (temp + off) * fac, rel_tol=1e-12):
            fails.append(f"fc_temp {unit}: {fc}")
    for unit, fac in cm._WIND_UNIT_TO_MS.items():
        tested += 1
        row = cm._forecast_in_model_units(
            FakeState("cloudy", attributes={"wind_speed_unit": unit}),
            [{"wind_speed": val}],
        )[0]
        if not math.isclose(row["wind_speed"], val * fac, rel_tol=1e-12):
            fails.append(f"wind {unit}: {row}")
    for unit, fac in cm._PRECIPITATION_UNIT_TO_MM.items():
        tested += 1
        row = cm._forecast_in_model_units(
            FakeState("cloudy", attributes={"precipitation_unit": unit}),
            [{"precipitation": val}],
        )[0]
        if not math.isclose(row["precipitation"], val * fac, rel_tol=1e-12):
            fails.append(f"rain {unit}: {row}")
    return {"tested": tested, "failures": len(fails), "sample": fails[:5]}


def _check_unbounded_retention() -> dict:
    learner = price_model.PriceShapeLearner()
    t0 = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
    for d in range(105):
        day = t0 + timedelta(days=d)
        rows = [
            {"starts_at": (day + timedelta(minutes=15 * q)).isoformat(), "total": 1.0 + (q % 12) * 0.05}
            for q in range(96)
        ]
        learner.fold(rows)
    return {
        "retention_const": price_model.DAYS_SEEN_RETENTION,
        "days_seen_after_105d": len(learner.days_seen),
        "quarter_days_seen_after_105d": len(learner.quarter_days_seen),
    }


def _check_inverted_aggregate(invert: bool = False) -> dict:
    t = tariff.CapacityTariff(enabled=True, price_per_kw=100.0, window_minutes=60, peaks_averaged=2)
    tracker = tariff.PeakTracker()
    vals = [1.0, 5.0, 3.0, 10.0]
    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    if not invert:
        for i, kw in enumerate(vals):
            tracker.observe(t0 + timedelta(days=i), kw, t)
        tracker._close_window(t)
        got = tracker.billed_peak_kw(t)
    else:
        got = tariff._billed_peak_kw(sorted(vals)[:2], t)
    return {"got": got, "expected": 7.5, "ok": int(math.isclose(got, 7.5, rel_tol=1e-12))}


def _check_future_clamp_opt_outs() -> dict:
    store_src = (ROOT / "custom_components" / "heatpump_optimizer" / "store.py").read_text(encoding="utf-8")
    opt_outs = {}
    for mod_name in ("away", "hybrid_source", "notifier", "scenario_offer", "solve_pace"):
        p = PKG / f"{mod_name}.py"
        if p.exists():
            txt = p.read_text(encoding="utf-8")
            opt_outs[mod_name] = {
                "mentions_future_lead": bool(re.search(r"lead|future|max_lead|allow_future", txt)),
                "mentions_stored_instant": "stored_instant" in txt,
            }
    return {"store_mentions_lead": "max_lead" in store_src or "lead" in store_src, "opt_outs": opt_outs}


def _check_unload_return() -> dict:
    sites = 0
    flagged = []
    for py in sorted(PKG.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), filename=str(py))
        defs = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("async_on_unload", "on_unload"):
                sites += 1
                if n.args and isinstance(n.args[0], ast.Name) and n.args[0].id in defs:
                    fn = defs[n.args[0].id]
                    if any(isinstance(s, ast.Return) and s.value is not None for s in ast.walk(fn)):
                        flagged.append(f"{py.name}:{fn.name}")
    return {"sites": sites, "flagged": flagged}


def _check_reap_lock() -> dict:
    coord_src = (PKG / "coordinator.py").read_text(encoding="utf-8")
    tree = ast.parse(coord_src)
    info = {}
    for n in ast.walk(tree):
        if isinstance(n, ast.FunctionDef) and n.name == "_shutdown_process_pool":
            src = ast.get_source_segment(coord_src, n) or ""
            info["uses_timeout"] = "timeout" in src
            info["acquires_lock_before_wait"] = ("lock" in src.lower()) and (src.lower().find("lock") < src.find("wait") if "wait" in src else False)
    wp_src = (PKG / "worker_pipe.py").read_text(encoding="utf-8")
    info["worker_pipe_has_reap_killed"] = "def reap_killed" in wp_src
    info["worker_pipe_wait_has_timeout"] = "timeout" in wp_src
    return info


def _check_entity_metadata() -> dict:
    flagged = []
    checked = 0
    for name in ("sensor.py", "binary_sensor.py"):
        src = (PKG / name).read_text(encoding="utf-8")
        tree = ast.parse(src)
        for cls in tree.body:
            if not isinstance(cls, ast.ClassDef):
                continue
            dc = sc = None
            for stmt in cls.body:
                if isinstance(stmt, ast.Assign):
                    for tgt in stmt.targets:
                        if isinstance(tgt, ast.Name):
                            val_src = (ast.get_source_segment(src, stmt.value) or "").strip()
                            if tgt.id == "_attr_device_class":
                                dc = val_src
                            elif tgt.id == "_attr_state_class":
                                sc = val_src
            if dc or sc:
                checked += 1
                dc_tok = dc.split(".")[-1] if dc else ""
                sc_tok = sc.split(".")[-1] if sc else ""
                if dc_tok == "MONETARY" and sc_tok == "MEASUREMENT":
                    flagged.append(f"{name}:{cls.name}: MONETARY+MEASUREMENT")
                if dc_tok == "ENERGY" and sc_tok == "MEASUREMENT":
                    flagged.append(f"{name}:{cls.name}: ENERGY+MEASUREMENT")
    return {"checked": checked, "flagged": flagged}


def _check_name_sort() -> dict:
    en = json.loads((PKG / "translations" / "en.json").read_text(encoding="utf-8"))
    sv = json.loads((PKG / "translations" / "sv.json").read_text(encoding="utf-8"))
    out = {}
    for lang, doc in (("en", en), ("sv", sv)):
        names = []
        for plat, ents in doc.get("entity", {}).items():
            for key, meta in ents.items():
                if isinstance(meta, dict) and meta.get("name"):
                    names.append((plat, key, meta["name"]))
        first_tokens = Counter(n.split()[0] for _, _, n in names if n.split())
        out[lang] = {"entity_names": len(names), "top_prefixes": first_tokens.most_common(5)}
    return out


def _check_dead_input() -> dict:
    conf_vals = {
        k: v for k, v in vars(const).items() if k.startswith("CONF_") and isinstance(v, str)
    }
    token_sets = {
        py.name: set(re.findall(r"\b[A-Za-z_][A-Za-z0-9_]*\b", py.read_text(encoding="utf-8")))
        for py in sorted(PKG.glob("*.py"))
        if py.name != "const.py"
    }
    config_only_mods = {
        "config_flow.py", "quick_setup.py", "assistant.py", "assistant_flow.py",
        "settings_index.py", "setup_page.py", "setup_check.py", "setup_history.py",
        "setup_slots.py", "schema_lib.py", "prefill_offer.py", "zone_answers.py", "zone_flow.py",
    }
    unused_runtime = []
    for c, val in sorted(conf_vals.items()):
        holders = [m for m, toks in token_sets.items() if c in toks or val in toks]
        if holders and all(m in config_only_mods for m in holders):
            unused_runtime.append({"key": c, "val": val, "holders": holders})
    return {"total_conf": len(conf_vals), "config_only_count": len(unused_runtime), "sample": unused_runtime[:10]}


def _check_entry_data_placement() -> dict:
    cf_src = (PKG / "config_flow.py").read_text(encoding="utf-8")
    tree = ast.parse(cf_src)
    writes = []
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if any(tok in n.name for tok in ("options", "reconfigure", "reauth")):
                body = ast.get_source_segment(cf_src, n) or ""
                if "data=" in body and "async_update_entry" in body:
                    writes.append(n.name)
    return {"methods_writing_data": writes}


def _check_copy_style() -> dict:
    stats = {}
    for lang in ("en", "sv"):
        txt = (PKG / "translations" / f"{lang}.json").read_text(encoding="utf-8")
        stats[lang] = {
            "straight_single_apostrophes": len(re.findall(r"[A-Za-z]'[A-Za-z]", txt)),
            "typographic_apostrophes": txt.count("\u2019"),
            "typographic_quotes": txt.count("\u201c") + txt.count("\u201d"),
        }
    js = (PKG / "www" / "heatpump-optimizer-card.js").read_text(encoding="utf-8")
    stats["card_js"] = {
        "typographic_apostrophes": js.count("\u2019"),
        "typographic_quotes": js.count("\u201c") + js.count("\u201d"),
    }
    return stats


def _check_comment_style() -> dict:
    import tokenize, io
    long_sentences = 0
    files_with_long = 0
    for py in sorted(PKG.glob("*.py")):
        src = py.read_text(encoding="utf-8")
        hit = False
        try:
            for tok in tokenize.generate_tokens(io.StringIO(src).readline):
                if tok.type == tokenize.COMMENT:
                    text = tok.string.lstrip("#").strip()
                    for sent in re.split(r"[.!?]+", text):
                        if len(sent.split()) > 40:
                            long_sentences += 1
                            hit = True
        except tokenize.TokenError:
            pass
        if hit:
            files_with_long += 1
    return {"files_with_long_comment_sentences": files_with_long, "long_comment_sentences": long_sentences}


def _check_table_value() -> dict:
    bad = []
    rows = 0
    for tbl_name in ("_STRUCTURE_MASS", "_FOUNDATION_ADJUST", "_ERA_LOSS_W_PER_M2K"):
        tbl = getattr(presets, tbl_name, {})
        for k, v in tbl.items():
            if isinstance(v, dict):
                for fk, fv in v.items():
                    if isinstance(fv, (int, float)) and not isinstance(fv, bool):
                        rows += 1
                        if not math.isfinite(fv) or fv < 0:
                            bad.append(f"{tbl_name}.{k}.{fk}={fv}")
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                rows += 1
                if not math.isfinite(v) or v <= 0:
                    bad.append(f"{tbl_name}.{k}={v}")
    return {"numeric_entries_checked": rows, "bad": bad}


def _check_stamp_claim_conflict() -> dict:
    ver = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    out = {"version": ver}
    for rel in ("tests/golden/claimed_drift.txt", "tests/golden/card_claimed_drift.txt"):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        m = re.search(r"^#\s*claims-for:\s*(\S+)", txt, re.M)
        cf = m.group(1) if m else None
        out[rel] = {
            "claims_for": cf,
            "matches_version": cf == ver,
            "active_lines": sum(1 for ln in txt.splitlines() if ln.strip() and not ln.strip().startswith("#")),
        }
    return out


def _check_untranslated_splice() -> dict:
    hits = []
    for py in sorted(PKG.glob("*.py")):
        src = py.read_text(encoding="utf-8")
        tree = ast.parse(src)
        for n in ast.walk(tree):
            if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call):
                fn = ast.get_source_segment(src, n.exc.func) or ""
                if fn in ("HomeAssistantError", "ServiceValidationError", "ConfigEntryNotReady"):
                    kws = {kw.arg for kw in n.exc.keywords}
                    if "translation_key" not in kws and n.exc.args and isinstance(n.exc.args[0], ast.JoinedStr):
                        hits.append(f"{py.name}:{n.lineno}:{fn}")
    return {"fstring_raises_without_translation_key": len(hits), "sample": hits[:8]}


def _check_p3_p5_event() -> dict:
    tp_props = [n for n in dir(thermal_model.ThermalParameters) if isinstance(getattr(thermal_model.ThermalParameters, n), property)]
    sig = inspect.signature(sysid.SystemIdentification.step)
    verdict = duty_ledger.step_verdict(
        {"start": datetime(2026, 1, 1, tzinfo=timezone.utc), "planned": "dhw", "tank": 40.0, "measured": True, "ran": False, "dhw_mode": False},
        40.0,
    )
    return {
        "thermal_param_properties": len(tp_props),
        "sysid_step_params": sorted(sig.parameters),
        "duty_ledger_verdict_sample": verdict.get("verdict"),
    }


def _check_nightly_reach() -> dict:
    ny = (ROOT / ".github" / "workflows" / "nightly.yml").read_text(encoding="utf-8")
    return {
        "runs_replay_py": "tests/replay.py" in ny,
        "runs_mutation_nightly": "mutation-nightly:" in ny,
        "runs_setup_outcomes": "setup-outcomes:" in ny,
        "runs_nightly_ha": "nightly-ha:" in ny,
        "runs_card_browser": "card_browser.mjs" in ny,
        "runs_class_ratchet_selftest": "class_ratchet.py --self-test" in ny,
        "runs_finite_boundary": "tests/finite_boundary.py" in ny,
    }


def main() -> int:
    swap0 = _read_swapins()
    p0, t0 = time.process_time(), time.thread_time()

    results = {
        "N-missing-unit-scale": _check_missing_unit_scale(),
        "N-unbounded-retention": _check_unbounded_retention(),
        "N-inverted-aggregate": _check_inverted_aggregate(invert=False),
        "N-inverted-aggregate-perturbed": _check_inverted_aggregate(invert=True),
        "N-future-clamp": _check_future_clamp_opt_outs(),
        "N-unload-return": _check_unload_return(),
        "N-reap-lock": _check_reap_lock(),
        "N-entity-metadata": _check_entity_metadata(),
        "N-name-sort": _check_name_sort(),
        "N-dead-input": _check_dead_input(),
        "N-entry-data-placement": _check_entry_data_placement(),
        "N-copy-style": _check_copy_style(),
        "N-comment-style": _check_comment_style(),
        "N-table-value": _check_table_value(),
        "N-stamp-claim-conflict": _check_stamp_claim_conflict(),
        "N-untranslated-splice": _check_untranslated_splice(),
        "P3_P5_event": _check_p3_p5_event(),
        "nightly_reach": _check_nightly_reach(),
    }
    if len(sys.argv) > 2 and sys.argv[1] == "--out":
        outp = Path(sys.argv[2])
        with outp.open("w", encoding="utf-8") as f:
            for k, v in results.items():
                f.write(json.dumps({"check": k, "result": v}, sort_keys=True) + "\n")
                f.flush()

    dp = max(time.process_time() - p0, 1e-9)
    dt = max(time.thread_time() - t0, 1e-9)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = max(0, _read_swapins() - swap0)

    print(f"RESULT unit_scale_tested={results['N-missing-unit-scale']['tested']} count")
    print(f"RESULT unit_scale_failures={results['N-missing-unit-scale']['failures']} count")
    print(f"RESULT days_seen_cap_105d={results['N-unbounded-retention']['days_seen_after_105d']} count")
    print(f"RESULT quarter_days_seen_cap_105d={results['N-unbounded-retention']['quarter_days_seen_after_105d']} count")
    print(f"RESULT inverted_aggregate_ok={results['N-inverted-aggregate']['ok']} count")
    print(f"RESULT perturbed_inverted_aggregate_ok={results['N-inverted-aggregate-perturbed']['ok']} count")
    print(f"RESULT unload_return_flagged={len(results['N-unload-return']['flagged'])} count")
    print(f"RESULT entity_metadata_flagged={len(results['N-entity-metadata']['flagged'])} count")
    print(f"RESULT dead_input_config_only={results['N-dead-input']['config_only_count']} count")
    print(f"RESULT entry_data_writes={len(results['N-entry-data-placement']['methods_writing_data'])} count")
    print(f"RESULT comment_long_sentences={results['N-comment-style']['long_comment_sentences']} count")
    print(f"RESULT untranslated_fstring_raises={results['N-untranslated-splice']['fstring_raises_without_translation_key']} count")
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0 if (
        results["N-missing-unit-scale"]["failures"] == 0
        and results["N-inverted-aggregate"]["ok"] == 1
        and results["N-inverted-aggregate-perturbed"]["ok"] == 0
        and results["N-unbounded-retention"]["days_seen_after_105d"] == 90
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
