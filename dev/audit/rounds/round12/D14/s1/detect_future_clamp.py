#!/usr/bin/env python3
"""D14-s1 detector for N-future-clamp (C16, C38, C58, C61).

Metric: count of store._tries() Domain('instant') leaves where a legitimately
future timestamp is clamped by store._bound_instants given its store's declared
lead and ahead_h.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/s1/detect_future_clamp.py
Expected: clamped_future_suspects on baseline (0 if every future-named leaf is guarded); increases under --perturb.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce
Machine: linux-x86_64
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _common

_common.pin_threads()

import argparse
import ast
from datetime import datetime, timedelta, timezone

from custom_components.heatpump_optimizer import const, store

_FUTURE_NAME_TOKENS = (
    "until", "expires", "expiry", "due", "next", "scheduled", "deadline",
    "return_time", "resume", "hold_until", "lead_pending",
)
_PAST_STAMP_EXCLUDES = ("promises/*/start", "written/night_end_")


def _walk_instant_leaves(node: dict, path: str = "") -> list[tuple[str, store.Domain]]:
    out: list[tuple[str, store.Domain]] = []
    if not isinstance(node, dict):
        return out
    dom = node.get("")
    if isinstance(dom, store.Domain) and dom.kind == "instant":
        out.append((path, dom))
    for k, v in node.items():
        if k == "":
            continue
        out.extend(_walk_instant_leaves(v, f"{path}/{k}" if path else str(k)))
    return out


def _scan_store_leads(pkg: Path) -> dict[str, str]:
    """Return store_name -> lead= expression text discovered from QuarantiningStore(...) calls."""
    leads: dict[str, str] = {}
    for py in sorted(pkg.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"), str(py))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                fn = ast.unparse(n.func)
                if not fn.endswith(("QuarantiningStore", "LedgerStore", "DhwStore")):
                    continue
                if len(n.args) >= 3:
                    key_txt = ast.unparse(n.args[2])
                    lead_txt = "default"
                    for kw in n.keywords:
                        if kw.arg == "lead":
                            lead_txt = ast.unparse(kw.value)
                    for store_name in store._tries():
                        if store_name in key_txt:
                            leads[store_name] = lead_txt
    return leads


def _build_nested(path: str, val: str) -> dict | list:
    parts = path.split("/")
    cur: object = val
    for part in reversed(parts):
        if part == "#":
            cur = [cur]
        elif part == "*":
            cur = {"k0": cur}
        else:
            cur = {part: cur}
    assert isinstance(cur, dict)
    return cur


def _extract_nested(obj: object, path: str) -> str | None:
    cur = obj
    for part in path.split("/"):
        if part == "#" and isinstance(cur, list) and cur:
            cur = cur[0]
        elif part == "*" and isinstance(cur, dict) and "k0" in cur:
            cur = cur["k0"]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return None
    return cur if isinstance(cur, str) else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true", help="Zero ahead_h and lead during _bound_instants probe")
    ap.add_argument("--clean", action="store_true", help="Probe a single declared future-instant leaf with lead=None")
    args = ap.parse_args()

    meter = _common.Meter()
    now = datetime(2026, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
    future_2h = (now + timedelta(hours=2)).isoformat()

    if args.clean:
        trie = {"until": {"": store.Domain("instant", ahead_h=0.0 if args.perturb else 24.0)}}
        hits: list[str] = []
        res = store._bound_instants({"until": future_2h}, now, "clean_test", timezone.utc, hits, (), trie)
        clamped = int(res["until"] != future_2h)
        m = meter.finish()
        _common.emit_results([
            ("stores_scanned", 1, "count"),
            ("instant_leaves_checked", 1, "count"),
            ("clamped_at_2h_default_lead", clamped, "count"),
            ("suspect_future_clamped", clamped, "count"),
        ], m)
        return 0

    tries = store._tries()
    lead_map = _scan_store_leads(Path("custom_components/heatpump_optimizer"))
    # Known explicit store leads from production constructions (None = unbounded user time).
    lead_hours: dict[str, float | None] = {
        "away": None,
        "room_source": None,
        "hybrid_source": None,
        "scenario_offer": None,
        "manual_plan": float(getattr(const, "MANUAL_PLAN_WINDOW_HOURS", 48.0)),
    }
    try:
        from custom_components.heatpump_optimizer import boost
        lead_hours["boost"] = boost._MAX_LEAD.total_seconds() / 3600.0
    except Exception:
        pass

    leaves_total = 0
    clamped_at_2h = 0
    suspect_clamped = 0
    unbounded_user_stores = 0

    for sname, trie in sorted(tries.items()):
        lh = lead_hours.get(sname, 0.0)
        if lh is None:
            unbounded_user_stores += 1
            if not args.perturb:
                continue
            lh = 0.0
        bound = now if args.perturb else (now + timedelta(hours=lh))
        eff_trie = trie
        if args.perturb:
            # Drop ahead_h across the trie in memory (without mutating store globals).
            def _strip(node: dict) -> dict:
                out = {}
                for k, v in node.items():
                    if k == "" and isinstance(v, store.Domain) and v.kind == "instant":
                        out[k] = v._replace(ahead_h=0.0)
                    elif isinstance(v, dict):
                        out[k] = _strip(v)
                    else:
                        out[k] = v
                return out
            eff_trie = _strip(trie)
        for path, _dom in _walk_instant_leaves(trie):
            leaves_total += 1
            payload = _build_nested(path, future_2h)
            hits: list[str] = []
            got_obj = store._bound_instants(payload, bound, sname, timezone.utc, hits, (), eff_trie)
            got = _extract_nested(got_obj, path)
            is_clamped = (got != future_2h)
            if is_clamped:
                clamped_at_2h += 1
            if is_clamped and any(tok in path.lower() for tok in _FUTURE_NAME_TOKENS):
                suspect_clamped += 1
                print(f"SUSPECT_CLAMP store={sname} path={path} lead_h={lh} ahead_h={_dom.ahead_h} got={got}")

    # Also test a +72h future instant on boost and manual_plan and away (user-set future times).
    future_72h = (now + timedelta(hours=72)).isoformat()
    for sname in ("away", "boost", "manual_plan"):
        lh = lead_hours.get(sname)
        bound = None if (lh is None and not args.perturb) else (now if args.perturb else now + timedelta(hours=lh or 0.0))
        if bound is None:
            continue
        trie = tries.get(sname, {})
        for path, dom in _walk_instant_leaves(trie):
            if not any(tok in path.lower() for tok in ("until", "expires", "return_time", "end", "start")):
                continue
            hits = []
            got_obj = store._bound_instants(_build_nested(path, future_72h), bound, sname, timezone.utc, hits, (), trie)
            got = _extract_nested(got_obj, path)
            if got != future_72h:
                print(f"NOTE_72H_CLAMP store={sname} path={path} lead_h={lh} ahead_h={dom.ahead_h} (bounded to window)")

    m = meter.finish()
    _common.emit_results([
        ("stores_scanned", len(tries), "count"),
        ("unbounded_user_stores", unbounded_user_stores, "count"),
        ("instant_leaves_checked", leaves_total, "count"),
        ("clamped_at_2h_default_lead", clamped_at_2h, "count"),
        ("suspect_future_clamped", suspect_clamped, "count"),
        ("lead_constructions_found", len(lead_map), "count"),
    ], m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
