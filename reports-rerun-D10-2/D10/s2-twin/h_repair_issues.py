"""D10-s2-71 / D10-s2-72 harness: repair-issues scoping and unload deletion.

Metric: counts bare cross-entry issue_id sites, runtime overwritten visible issues,
        peer issues wiped by clear_issue without entry_id, and issues deleted on unload.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s2-twin/h_repair_issues.py
Perturb: --perturb=scope (for D10-s2-71) | --perturb=keep-on-unload (for D10-s2-72)
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  bare_issue_id_sites=35 count (exact)
  missing_entry_id_sites=6 count (exact)
  direct_ir_delete_sites=1 count (exact)
  overwritten_visible_issues=1 count (exact)
  distinct_registry_ids_two_entries=1 count (exact)
  clear_without_entry_id_wipes_peer=1 count (exact)
  unload_deleted_issues=4 count (exact)
  recreated_peer_issues=1 count (exact)
  issues_json_count=91 count (exact)
  issues_tr_ph_mismatches=0 count (exact)
  config_entry_id_passed=0 count (exact)
Machine: linux x86_64 shared cloud container (counts are contention-immune).
"""
from __future__ import annotations

import os
for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import ast
import json
import pathlib
import re
import resource
import sys
import time
from unittest.mock import patch

ROOT = pathlib.Path("custom_components/heatpump_optimizer")
sys.path.insert(0, os.getcwd())
sys.path.insert(0, "tests")

from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402

from custom_components.heatpump_optimizer import coordinator as coord_mod, issues  # noqa: E402


def _thread_factor_and_host() -> tuple[float, float, int]:
    t_cpu = time.thread_time()
    p_cpu = time.process_time()
    tf = (p_cpu / t_cpu) if t_cpu > 0 else 1.0
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    return tf, load1, swapins


def _ast_census() -> dict[str, int]:
    bare = 0
    scoped = 0
    missing_eid = 0
    direct_del = 0
    for p in sorted(ROOT.glob("*.py")):
        tree = ast.parse(p.read_text(), filename=p.name)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            name = fn.id if isinstance(fn, ast.Name) else (fn.attr if isinstance(fn, ast.Attribute) else None)
            if name == "async_delete_issue" and p.name != "issues.py":
                direct_del += 1
            if name in ("set_issue", "create_issue", "_create_issue"):
                if p.name == "issues.py" and node.lineno in (94, 112):
                    continue
                kws = {kw.arg: ast.unparse(kw.value) for kw in node.keywords if kw.arg}
                args = [ast.unparse(a) for a in node.args]
                if name == "set_issue":
                    id_expr = args[1] if len(args) > 1 else ""
                    eid_expr = kws.get("entry_id")
                else:
                    id_expr = args[2] if len(args) > 2 else ""
                    eid_expr = kws.get("entry_id") or (args[3] if len(args) > 3 else None)
                if "entry_id" in id_expr or "entry.entry_id" in id_expr or "suffix" in id_expr:
                    scoped += 1
                else:
                    bare += 1
                if not eid_expr:
                    missing_eid += 1
    return {
        "scoped_issue_id_sites": scoped,
        "bare_issue_id_sites": bare,
        "missing_entry_id_sites": missing_eid,
        "direct_ir_delete_sites": direct_del,
    }


def _translations_check() -> tuple[int, int]:
    strings = json.loads((ROOT / "strings.json").read_text())
    iss_entries = strings.get("issues", {})
    mismatches = 0
    for lf in sorted((ROOT / "translations").glob("*.json")):
        t = json.loads(lf.read_text())
        for k, v in iss_entries.items():
            for fld in ("title", "description"):
                sp = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", v.get(fld, "")))
                tp = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", t.get("issues", {}).get(k, {}).get(fld, "")))
                if sp != tp:
                    mismatches += 1
    return len(iss_entries), mismatches


def _run_runtime(perturb: str) -> dict[str, int]:
    hass = FakeHass()
    e1 = FakeEntry(data={"name": "House A"}, options={}, entry_id="entry_A")
    e1.title = "House A"
    e2 = FakeEntry(data={"name": "House B"}, options={}, entry_id="entry_B")
    e2.title = "House B"

    registry: dict[str, dict[str, object]] = {}
    calls: list[tuple[str, str, dict[str, object]]] = []

    def spy_create(_h, _domain, issue_id, **kwargs):
        calls.append(("create", issue_id, dict(kwargs)))
        registry[issue_id] = dict(kwargs)

    def spy_delete(_h, _domain, issue_id, **_kwargs):
        calls.append(("delete", issue_id, {}))
        registry.pop(issue_id, None)

    orig_create = issues.create_issue
    orig_clear = issues.clear_issue
    orig_release = issues.release
    orig_breaches = issues.note_plan_breaches
    orig_clear_wf = coord_mod._clear_worker_fallback

    def p_create(h, domain, issue_id, entry_id=None, **kwargs):
        if perturb == "scope" and entry_id is not None and entry_id not in issue_id:
            issue_id = f"{issue_id}_{entry_id}"
        return orig_create(h, domain, issue_id, entry_id, **kwargs)

    def p_clear(h, issue_id, entry_id=None):
        if perturb == "scope" and entry_id is not None and entry_id not in issue_id:
            issue_id = f"{issue_id}_{entry_id}"
        return orig_clear(h, issue_id, entry_id)

    def p_release(_h, _entry_id):
        if perturb == "keep-on-unload":
            return
        return orig_release(_h, _entry_id)

    def p_breaches(h, entry, data):
        if perturb == "keep-on-unload" and data is None:
            return
        return orig_breaches(h, entry, data)

    def p_clear_wf(_h, _entry_id=None):
        if perturb == "keep-on-unload":
            return
        return orig_clear_wf(_h, _entry_id)

    with (
        patch.object(ir, "async_create_issue", side_effect=spy_create),
        patch.object(ir, "async_delete_issue", side_effect=spy_delete),
        patch.object(issues, "create_issue", side_effect=p_create),
        patch.object(issues, "clear_issue", side_effect=p_clear),
        patch.object(issues, "release", side_effect=p_release),
        patch.object(issues, "note_plan_breaches", side_effect=p_breaches),
        patch.object(coord_mod, "_clear_worker_fallback", side_effect=p_clear_wf),
    ):
        # 1. Multi-entry active collision on price_feed_stale
        calls.clear()
        registry.clear()
        issues.set_issue(hass, "price_feed_stale", True, entry_id=e1.entry_id, placeholders={"error": "err_A"})
        issues.set_issue(hass, "price_feed_stale", True, entry_id=e2.entry_id, placeholders={"error": "err_B"})
        distinct_two = len([k for k in registry if "price_feed_stale" in k])
        err_a_visible = any(
            (v.get("translation_placeholders") or {}).get("error") == "err_A"
            for v in registry.values()
        )
        overwritten = 0 if err_a_visible else 1
        cfg_eid_passed = sum(1 for c in calls if c[0] == "create" and c[2].get("config_entry_id"))

        # 2. repairs.py clear_issue without entry_id while two entries hold dhw_setpoint_mismatch
        calls.clear()
        registry.clear()
        issues.set_issue(
            hass, "dhw_setpoint_mismatch", True, fixable=True, entry_id=e1.entry_id,
            placeholders={"entity": "number.dhw_a", "current": "50", "target": "55"},
        )
        issues.set_issue(
            hass, "dhw_setpoint_mismatch", True, fixable=True, entry_id=e2.entry_id,
            placeholders={"entity": "number.dhw_b", "current": "45", "target": "55"},
        )
        if perturb == "scope":
            issues.clear_issue(hass, "dhw_setpoint_mismatch", e1.entry_id)
        else:
            issues.clear_issue(hass, "dhw_setpoint_mismatch")
        peer_present = any(
            (v.get("translation_placeholders") or {}).get("entity") == "number.dhw_b"
            for v in registry.values()
        )
        clear_wipes_peer = 0 if peer_present else 1

        # 3. Unload deletion: plan breaches + non-persistent release + persistent worker fallback + peer re-create
        calls.clear()
        registry.clear()
        issues.set_issue(hass, "price_feed_stale", True, entry_id=e1.entry_id, placeholders={"error": "p_A"})
        issues.set_issue(hass, "price_feed_stale", True, entry_id=e2.entry_id, placeholders={"error": "p_B"})
        issues.set_issue(hass, "solve_shortened", True, entry_id=e1.entry_id)
        coord_mod._note_worker_fallback(hass, RuntimeError("spawn_failed"), e1.entry_id)
        calls.clear()
        issues.note_plan_breaches(hass, e1, None)
        issues.release(hass, e1.entry_id)
        coord_mod._clear_worker_fallback(hass, e1.entry_id)
        unload_deleted = sum(1 for c in calls if c[0] == "delete")
        recreated_peer = sum(
            1 for c in calls
            if c[0] == "create" and (c[2].get("translation_placeholders") or {}).get("error") == "p_B"
        )

    return {
        "overwritten_visible_issues": overwritten,
        "distinct_registry_ids_two_entries": distinct_two,
        "clear_without_entry_id_wipes_peer": clear_wipes_peer,
        "unload_deleted_issues": unload_deleted,
        "recreated_peer_issues": recreated_peer,
        "config_entry_id_passed": cfg_eid_passed,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=["none", "scope", "keep-on-unload"], default="none")
    args = ap.parse_args()

    census = _ast_census()
    iss_count, tr_mismatches = _translations_check()
    rt = _run_runtime(args.perturb)

    for k, v in {**census, **rt}.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT issues_json_count={iss_count} count")
    print(f"RESULT issues_tr_ph_mismatches={tr_mismatches} count")
    tf, load1, swapins = _thread_factor_and_host()
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
