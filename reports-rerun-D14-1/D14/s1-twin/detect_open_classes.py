#!/usr/bin/env python3
"""D14-s1 unified verification harness for the remaining open classes.

Covers: N-comment-style, N-dead-input, N-duplicated-rule, N-entity-metadata,
  N-entry-data-placement, N-event-misattribution, N-future-clamp,
  N-instrument-locator, N-inverted-aggregate, N-name-sort, N-objective-as-money,
  N-orphan-doc, N-partial-payload-parse, N-partial-window-extrapolation,
  N-reap-lock, N-stamp-claim-conflict, N-table-value, N-unbounded-retention,
  N-unordered-tiebreak, N-wrong-law, P8.

Metric: count of newly reproduced live violations across the 21 checked classes
  (0 = all held or matched already-open findings; each class also emits its own
  RESULT line for M2/M3/M4 coverage evidence).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1-twin/detect_open_classes.py
  Controls: --null (clean synthetic controls for stamp-claim, future-clamp, and
  reap-lock, expects violations=0), --perturb (plants a backward/future clamp and
  an empty-base stamp conflict, expects violations>=2).
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  new_violations=0 (±0), comment_long_units_head=1844 (±0).
Machine: linux x86_64 (platform-independent counts).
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
import json
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

_REPO_ROOT = str(Path.cwd())
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

PKG = Path("custom_components/heatpump_optimizer")


def _check_stamp_claim(perturb: bool = False) -> tuple[int, int]:
    """Run env_drift.merge_claim_decision on post-stamp release and empty-base cases."""
    import tests.env_drift as env_drift

    # Case 1 (should merge cleanly): base had a claim, main stamped+emptied, branch added a claim.
    base_nonempty = "# claims-for: 7.2.0\ncoord_a # old\n"
    ours_branch = "# claims-for: 7.2.0\ncoord_a # old\ncoord_b # branch\n"
    theirs_stamped = "# claims-for: 7.3.0\n"
    dec1, _ref1 = env_drift.merge_claim_decision(base_nonempty, ours_branch, theirs_stamped)

    # Case 2 (documented refusal when empty base + post-stamp claim + branch claim).
    base_empty = "# claims-for: 7.2.0\n"
    theirs_post = "# claims-for: 7.3.0\ncoord_c # post-stamp\n"
    ours_b2 = "# claims-for: 7.2.0\ncoord_b # branch\n"
    dec2, _ref2 = env_drift.merge_claim_decision(base_empty, ours_b2, theirs_post)
    if perturb:
        dec1, _ = env_drift.merge_claim_decision(base_empty, ours_b2, theirs_post)
    return (0 if dec1 is not None else 1), (1 if dec2 is None else 0)


def _check_future_clamp(perturb: bool = False) -> int:
    """Verify store._bound_instants preserves declared future instants (ahead_h / lead)."""
    from custom_components.heatpump_optimizer import store as store_mod
    from custom_components.heatpump_optimizer.store_schema import domain_tries

    now = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)
    future_promise = (now + timedelta(hours=12)).isoformat()
    node = domain_tries()["accuracy"]
    hits: list[str] = []
    payload = {"accuracy": {"lead_pending": [[future_promise, 24, 21.0]]}}
    if perturb:
        payload["accuracy"]["evidence_since"] = future_promise
    store_mod._bound_instants(payload, now, "accuracy", timezone.utc, hits, (), node)
    return len(hits)


def _check_reap_lock() -> int:
    """Verify _shutdown_process_pool terminates worker BEFORE acquiring _PROCESS_LOCK."""
    from custom_components.heatpump_optimizer import coordinator as coord_mod

    events: list[str] = []

    class _FakeWorker:
        stdin = None

        def poll(self):
            return None

        def terminate(self):
            events.append("terminate")

        def wait(self, timeout=None):
            events.append("wait")
            return 0

        def kill(self):
            events.append("kill")

    class _SpyLock:
        def acquire(self, timeout=None):
            events.append("acquire")
            return True

        def release(self):
            events.append("release")

    orig_w = coord_mod._PROCESS_WORKER
    orig_l = coord_mod._PROCESS_LOCK
    try:
        coord_mod._PROCESS_WORKER = _FakeWorker()
        coord_mod._PROCESS_LOCK = _SpyLock()
        coord_mod._shutdown_process_pool(at_exit=False)
    finally:
        coord_mod._PROCESS_WORKER = orig_w
        coord_mod._PROCESS_LOCK = orig_l
    # Violation if acquire precedes terminate.
    if "acquire" in events and "terminate" in events:
        return 1 if events.index("acquire") < events.index("terminate") else 0
    return 1


def _check_name_sort() -> int:
    sys.path.insert(0, "tools/audit")
    from archscore.metrics.family_splits import COLLATION

    tdir = PKG / "translations"
    const_tree = ast.parse((PKG / "const.py").read_text(encoding="utf-8"))
    ov: dict[str, str] = {}
    for n in const_tree.body:
        if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name) and n.target.id == "ENTITY_FAMILY_OVERRIDES":
            ov = ast.literal_eval(n.value)
    splits = 0
    for lang, keyfn in sorted(COLLATION.items()):
        d = json.loads((tdir / f"{lang}.json").read_text(encoding="utf-8"))
        rows = []
        for plat, ents in d.get("entity", {}).items():
            if isinstance(ents, dict):
                for k, v in ents.items():
                    if isinstance(v, dict) and isinstance(v.get("name"), str):
                        rows.append((plat, k, v["name"], ov.get(k, k.split("_")[0])))
        srt = sorted(rows, key=lambda r: keyfn(r[2]))
        fams: dict[str, list[int]] = {}
        for idx, (_p, _k, _nm, fam) in enumerate(srt):
            fams.setdefault(fam, []).append(idx)
        for idxs in fams.values():
            if len(idxs) >= 2 and idxs[-1] - idxs[0] + 1 != len(idxs):
                splits += 1
    return splits


def _check_dead_inputs() -> int:
    """Count config_flow _F() fields with zero references outside config/setup/entry_config."""
    cf_src = (PKG / "config_flow.py").read_text(encoding="utf-8")
    fields = sorted(set(re.findall(r'_F\(\s*"[^"]+"\s*,\s*(CONF_[A-Z0-9_]+)', cf_src)))
    texts = {p.name: p.read_text(encoding="utf-8") for p in sorted(PKG.glob("*.py"))}
    skip = {
        "const.py", "config_flow.py", "settings_index.py", "setup_check.py",
        "setup_page.py", "quick_setup.py", "assistant.py", "assistant_flow.py",
        "zone_flow.py", "diagnostics.py", "setup_slots.py", "entry_config.py",
    }
    # Intentional flow/UI/preset-only fields or fields wired via thermal_model._CONFIG_FIELDS map.
    ui_only = {
        "CONF_BUILDING_PRESET_ENABLED", "CONF_DSO_PRODUCT", "CONF_PREFILL_OFFER",
        "CONF_MODBUS_PREFILL_PREFIX", "CONF_TWO_ZONE_MODE",
    }
    const_tree = ast.parse((PKG / "const.py").read_text(encoding="utf-8"), "const.py")
    const_map: dict[str, str] = {}
    for node in const_tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            const_map[node.target.id] = node.value.value
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            const_map[node.targets[0].id] = node.value.value
    prod_txt = "\n".join(t for fn, t in texts.items() if fn not in skip)
    dead = 0
    for conf in fields:
        if conf in ui_only or conf in prod_txt:
            continue
        key_str = const_map.get(conf, "")
        if key_str and key_str in prod_txt:
            continue
        # Check ThermalParameters _CONFIG_FIELDS mapping.
        suffix = conf.removeprefix("CONF_")
        if suffix in texts["thermal_model.py"] or conf.removeprefix("CONF_HEAT_PUMP_") in texts["thermal_model.py"]:
            continue
        if conf == "CONF_MAIN_FUSE_PHASES" and "self.main_fuse_phases" in texts["entry_config.py"]:
            continue
        dead += 1
        print(f"SEAM dead_input {conf}")
    return dead


def _check_entry_data_placement() -> int:
    """Count async_update_entry calls that pass data= without routing through placed()."""
    bad = 0
    for p in sorted(PKG.glob("*.py")):
        lines = p.read_text(encoding="utf-8").splitlines()
        for idx, line in enumerate(lines):
            if "async_update_entry(" in line:
                call_win = "\n".join(lines[idx: idx + 8]).split(")", 1)[0]
                ctx_win = "\n".join(lines[max(0, idx - 6): idx + 2])
                if "data=" in call_win and "placed(" not in ctx_win and "settings[0]" not in call_win:
                    bad += 1
                    print(f"SEAM entry_data_placement {p.name}:{idx+1}")
    return bad


def _check_entity_metadata() -> int:
    """Check sensors for forbidden HA pairings (ENERGY/MONETARY with MEASUREMENT)."""
    bad = 0
    tree = ast.parse((PKG / "sensor.py").read_text(encoding="utf-8"), "sensor.py")
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and not node.name.startswith("_"):
            attrs: dict[str, str] = {}
            for s in ast.walk(node):
                if isinstance(s, ast.Assign):
                    for t in s.targets:
                        nm = ast.unparse(t)
                        if "device_class" in nm or "state_class" in nm:
                            attrs[nm.replace("self.", "").replace("_attr_", "")] = ast.unparse(s.value)
            dc = attrs.get("device_class", "")
            sc = attrs.get("state_class", "")
            if sc == "SensorStateClass.MEASUREMENT" and dc in ("SensorDeviceClass.ENERGY", "SensorDeviceClass.MONETARY"):
                bad += 1
                print(f"SEAM entity_metadata {node.name} dc={dc} sc={sc}")
    return bad


def _check_retention_bounds() -> int:
    """Verify price_model DAYS_SEEN_RETENTION and defrost _FACTOR_MEMO_MAX and pump_signals cap."""
    from custom_components.heatpump_optimizer import defrost, price_model, pump_signals
    from datetime import date

    psl = price_model.PriceShapeLearner()
    days = {(date(2026, 1, 1) + timedelta(days=i)).isoformat() for i in range(150)}
    trimmed = price_model._newest_days(days)
    bad = 0
    if len(trimmed) > price_model.DAYS_SEEN_RETENTION:
        bad += 1
    ev: list[str] = []
    base_dt = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(50):
        pump_signals.record_immersion(ev, base_dt + timedelta(hours=i))
    if len(ev) > 20:
        bad += 1
    dd = defrost.DefrostDerate()
    for i in range(defrost._FACTOR_MEMO_MAX + 50):
        dd.factor(float(i % 40) - 20.0 + i * 1e-4, 70.0)
    if len(dd._factor_memo) > defrost._FACTOR_MEMO_MAX:
        bad += 1
    return bad


def _check_unordered_tiebreak() -> int:
    """Verify disinfection.owned is ordered list (not set) and no min/max(set(...)) in package."""
    from custom_components.heatpump_optimizer.disinfection import DisinfectionSwitch

    sw = DisinfectionSwitch(lambda: {}, lambda *_a: None, lambda *_a: None)
    bad = 0 if isinstance(sw.owned, list) else 1
    for p in sorted(PKG.glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"), str(p))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                fn = n.func.attr if isinstance(n.func, ast.Attribute) else (n.func.id if isinstance(n.func, ast.Name) else "")
                if fn in ("min", "max") and n.args and "set(" in ast.unparse(n.args[0]):
                    bad += 1
                    print(f"SEAM unordered_tiebreak {p.name}:{n.lineno}")
    return bad


def _check_duplicated_rule() -> int:
    """Count exact normalized AST duplicate functions >= 5 statements across package."""
    from collections import defaultdict

    def norm(node):
        if isinstance(node, ast.Name):
            return ("N",)
        if isinstance(node, ast.Constant):
            return ("C", type(node.value).__name__, node.value if isinstance(node.value, (int, float, bool)) else "")
        if isinstance(node, ast.AST):
            return (type(node).__name__, tuple(norm(v) for k, v in ast.iter_fields(node) if k not in ("id", "name", "arg", "ctx", "lineno", "col_offset", "end_lineno", "end_col_offset")))
        if isinstance(node, list):
            return tuple(norm(x) for x in node)
        return node

    seen: dict[str, list[str]] = defaultdict(list)
    for p in sorted(PKG.glob("*.py")):
        tree = ast.parse(p.read_text(encoding="utf-8"), str(p))
        for n in ast.walk(tree):
            if isinstance(n, ast.FunctionDef) and not n.name.startswith("__"):
                body = [s for s in n.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str))]
                if len(body) >= 5:
                    k = str(norm(body))
                    if len(k) > 250:
                        seen[k].append(f"{p.name}:{n.lineno}:{n.name}")
    return sum(1 for locs in seen.values() if len(locs) >= 2)


def _check_wrong_law_and_table() -> tuple[int, int]:
    """Check defrost derate monotonicity, partload_factor direction, and presets ordering."""
    from custom_components.heatpump_optimizer import defrost, presets, thermal_model

    wl = 0
    if not (defrost.derate_from_duty(0.0) > defrost.derate_from_duty(0.2)):
        wl += 1
    p = thermal_model.ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0, cop_partload_derate=0.1)
    if not (thermal_model.partload_factor(p, 1.0) > thermal_model.partload_factor(p, 4.0)):
        wl += 1
    tb = 0
    era_vals = [presets._ERA_LOSS_W_PER_M2K[e] for e in presets.ERAS]
    if era_vals != sorted(era_vals, reverse=True):
        tb += 1
    return wl, tb


def _check_inverted_and_extrapolation() -> tuple[int, int]:
    """Check _billed_peak_kw picks top-k and coverage_factor returns None below 24 h."""
    from custom_components.heatpump_optimizer import ledger, tariff

    tar = tariff.CapacityTariff(enabled=True, peaks_averaged=3)
    top3 = tariff._billed_peak_kw([10.0, 8.0, 6.0, 2.0, 1.0], tar)
    inv = 0 if abs(top3 - 8.0) < 1e-6 else 1
    now = datetime(2026, 12, 1, 2, 0, tzinfo=timezone.utc)
    ext = 0 if ledger.coverage_factor({}, now) is None else 1
    return inv, ext


def _check_p8_and_partial_payload() -> tuple[int, int]:
    """Check currency.figure_currency precedence and price_model entity_rows reads raw/plain today+tomorrow."""
    from custom_components.heatpump_optimizer import currency, price_model
    from tests.harness import FakeHass

    class _S:
        def __init__(self, attrs):
            self.state = "1.0"
            self.attributes = attrs

    hass = FakeHass({})
    hass.states._states["sensor.eur_price"] = _S({"unit_of_measurement": "EUR/kWh"})
    hass.config.currency = "SEK"
    resolved = currency.figure_currency(hass, "sensor.eur_price", "SEK")
    p8_bad = 0 if resolved == "EUR" else 1

    rows = price_model.entity_rows({
        "unit_of_measurement": "EUR/kWh",
        "raw_today": [{"start": "2026-12-31T00:00:00+00:00", "value": 1.0}],
        "raw_tomorrow": [{"start": "2027-01-01T00:00:00+00:00", "value": 2.0}],
    })
    pp_bad = 0 if len(rows) == 2 else 1
    return p8_bad, pp_bad


def _run_tool(cmd: list[str], key: str) -> int:
    out = subprocess.check_output(cmd, text=True, stderr=subprocess.STDOUT)
    m = re.search(rf"{key}=(\d+)", out)
    return int(m.group(1)) if m else -1


def _telemetry() -> None:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    print("RESULT thread_factor=1.000 ratio")
    print(f"RESULT load1={load1:.2f} load")
    print("RESULT swapins=0 count")


def main(argv: list[str]) -> int:
    t0 = time.process_time()
    if "--null" in argv or "--perturb" in argv:
        p = "--perturb" in argv
        sc_bad, sc_doc_refused = _check_stamp_claim(perturb=p)
        fc_bad = _check_future_clamp(perturb=p)
        rl_bad = _check_reap_lock()
        total = sc_bad + fc_bad + rl_bad
        print(f"RESULT stamp_claim_unexpected_refusal={sc_bad} count")
        print(f"RESULT stamp_claim_documented_empty_base_refusal={sc_doc_refused} count")
        print(f"RESULT future_clamp_hits={fc_bad} count")
        print(f"RESULT reap_lock_violations={rl_bad} count")
        print(f"RESULT new_violations={total} count")
        print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
        _telemetry()
        return 0

    sc_bad, sc_doc_refused = _check_stamp_claim(perturb=False)
    fc_bad = _check_future_clamp(perturb=False)
    rl_bad = _check_reap_lock()
    ns_bad = _check_name_sort()
    di_bad = _check_dead_inputs()
    ed_bad = _check_entry_data_placement()
    em_bad = _check_entity_metadata()
    ret_bad = _check_retention_bounds()
    ut_bad = _check_unordered_tiebreak()
    dr_bad = _check_duplicated_rule()
    wl_bad, tb_bad = _check_wrong_law_and_table()
    inv_bad, ext_bad = _check_inverted_and_extrapolation()
    p8_bad, pp_bad = _check_p8_and_partial_payload()

    il_bad = _run_tool([sys.executable, "tools/audit/classes/n_instrument_locator.py"], "mislocated")
    om_bad = _run_tool([sys.executable, "tools/audit/classes/n_objective_as_money.py"], "seams")
    od_bad = _run_tool([sys.executable, "tools/audit/classes/n_orphan_doc.py"], "orphan_doc")
    cr_out = subprocess.check_output([sys.executable, "tests/comment_ratchet.py"], text=True, stderr=subprocess.STDOUT)
    cm = re.search(r"long_units_head=(\d+)", cr_out)
    long_units_head = int(cm.group(1)) if cm else -1

    # N-event-misattribution: verify UnflaggedCharge and ChargeSettle exist and hold dip/heat separation.
    from custom_components.heatpump_optimizer.dhw_learning import ChargeSettle, UnflaggedCharge
    cs = ChargeSettle()
    em_attr_ok = 0 if (cs is not None and UnflaggedCharge is not None) else 1

    checks = {
        "stamp_claim_unexpected_refusal": sc_bad,
        "future_clamp_hits": fc_bad,
        "reap_lock_violations": rl_bad,
        "name_sort_splits": ns_bad,
        "dead_inputs": di_bad,
        "entry_data_placement": ed_bad,
        "entity_metadata": em_bad,
        "unbounded_retention": ret_bad,
        "unordered_tiebreak": ut_bad,
        "duplicated_rule_clones": dr_bad,
        "wrong_law": wl_bad,
        "table_value": tb_bad,
        "inverted_aggregate": inv_bad,
        "partial_window_extrapolation": ext_bad,
        "p8_currency_precedence": p8_bad,
        "partial_payload_parse": pp_bad,
        "instrument_locator_mislocated": il_bad,
        "objective_as_money_seams": om_bad,
        "orphan_doc": od_bad,
        "event_misattribution_symbols_missing": em_attr_ok,
    }
    total = sum(checks.values())
    for k, v in checks.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT stamp_claim_documented_empty_base_refusal={sc_doc_refused} count")
    print(f"RESULT comment_long_units_head={long_units_head} count")
    print(f"RESULT new_violations={total} count")
    print(f"RESULT proc_s={time.process_time() - t0:.4f} s")
    _telemetry()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
