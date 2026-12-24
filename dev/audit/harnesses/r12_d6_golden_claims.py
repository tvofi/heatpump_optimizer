#!/usr/bin/env python3
"""Round 12 D6.M2 golden-scenario claim harness: drive optimizer & coordinator scenarios live.

Runs ``tests/golden.py``'s real scenario matrix (``SCENARIOS`` and
``coordinator_scenarios()``) against production code on the current tree so D6
finders can execute behavioural claims (round 11 carry C4) instead of relying
on comments or stale fixture reads.

Always executes live production code by default; ``--compare-fixture`` reports
any divergence from the committed ``tests/golden/<name>.json`` alongside the
live result without trusting the fixture as ground truth.

Modes:
  (default) | --probe NAME [...]  Run built-in paired claim probes (one RESULT line each).
  --list                            List built-in probes, golden scenarios, and coord scenarios.
  --perturb                         Apply each probe's in-memory scenario/code
                                    perturbation (restored in ``finally``) and
                                    require the measured value to move.
  --scenario NAME [...]             Execute named optimizer scenario(s) live.
  --all                             Execute every scenario in ``golden.SCENARIOS``.
  --coord NAME [...]                Execute named coordinator scenario(s) live.
  --all-coord                       Execute every scenario in ``golden.coordinator_scenarios()``.
  --compare A B                     Run two optimizer scenarios live and report deltas.
  --base NAME [--config-override JSON] [--param-override JSON]
              [--opt-override JSON] [--state-override JSON]
                                    Execute a perturbed custom scenario built from NAME.
  --compare-fixture                 Include live-vs-committed-fixture field diff counts.
  --json                            Emit structured JSON instead of text lines.
  --self-test                       Verify probes, perturbation sensitivity, custom
                                    overrides, compare mode, and null-control refusals.

Usage:
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --list
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --probe legionella_boost --probe horizon_lengths
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --compare winter_single_dhw winter_single_no_dhw
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --base legionella_due --param-override '{"dhw_legionella_enabled": false}'
  PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_d6_golden_claims.py --self-test

No external network access or GitHub history is used.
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

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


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


ROOT = repo_root(Path(__file__))
for _p in (ROOT / "custom_components", ROOT / "tests", ROOT / "tests" / "hastub"):
    _s = str(_p)
    if _s not in sys.path:
        sys.path.insert(0, _s)

import golden  # noqa: E402
from profiles import DT  # noqa: E402

GOLDEN_DIR = ROOT / "tests" / "golden"


def _stats(vals: Any) -> dict[str, float] | None:
    if not vals:
        return None
    nums = [float(v) for v in vals if v is not None and isinstance(v, (int, float)) and math.isfinite(v)]
    if not nums:
        return None
    return {
        "min": round(min(nums), 4),
        "max": round(max(nums), 4),
        "mean": round(sum(nums) / len(nums), 4),
    }


def summarize_plan(name: str, payload: dict[str, Any]) -> dict[str, Any]:
    power = [float(v or 0.0) for v in payload.get("power_schedule") or []]
    dhw_power = [float(v or 0.0) for v in payload.get("dhw_power_schedule") or []]
    prices = [float(v) for v in payload.get("prices") or []]
    price_known = list(payload.get("price_known") or [])
    neg_power = [p for p, pr in zip(power, prices) if pr < 0.0]
    pos_power = [p for p, pr in zip(power, prices) if pr > 0.0]
    upper = payload.get("upper_temp_trajectory") or []
    lower = payload.get("lower_temp_trajectory") or []
    ul_diff = (
        round(max(abs(float(a) - float(b)) for a, b in zip(upper, lower)), 4)
        if upper and lower and len(upper) == len(lower)
        else 0.0
    )
    return {
        "scenario": name,
        "status": payload.get("status"),
        "steps": len(power),
        "predicted_cost": payload.get("predicted_cost"),
        "baseline_cost": payload.get("baseline_cost"),
        "predicted_savings": payload.get("predicted_savings"),
        "savings_percentage": payload.get("savings_percentage"),
        "deferred_energy_cost": payload.get("deferred_energy_cost"),
        "dhw_heating_cost": payload.get("dhw_heating_cost"),
        "projected_peak_kw": payload.get("projected_peak_kw"),
        "peak_cost": payload.get("peak_cost"),
        "compressor_starts": payload.get("compressor_starts"),
        "pv_self_consumed_kwh": payload.get("pv_self_consumed_kwh"),
        "space_energy_kwh": round(sum(power) * DT, 4),
        "dhw_energy_kwh": round(sum(dhw_power) * DT, 4),
        "room_temp_c": _stats(payload.get("room_temp_trajectory")),
        "dhw_temp_c": _stats(payload.get("dhw_temp_trajectory")),
        "upper_temp_c": _stats(upper),
        "lower_temp_c": _stats(lower),
        "upper_lower_max_diff_k": ul_diff,
        "has_zone_setpoints": bool(payload.get("upper_setpoints") and payload.get("lower_setpoints")),
        "buffer_temp_c": _stats(payload.get("buffer_temp_trajectory")),
        "wood_temp_c": _stats(payload.get("wood_temp_trajectory")),
        "valve_target_c": _stats(payload.get("valve_target_schedule")),
        "legionella_reason_steps": sum(1 for r in payload.get("dhw_reasons") or [] if r and "legionella" in str(r).lower()),
        "price_known_fraction": round(sum(1 for x in price_known if x) / len(price_known), 4) if price_known else None,
        "neg_price_slots": len(neg_power),
        "neg_price_mean_kw": round(sum(neg_power) / len(neg_power), 4) if neg_power else None,
        "pos_price_mean_kw": round(sum(pos_power) / len(pos_power), 4) if pos_power else None,
    }


def _fixture_diff_count(name: str, payload: dict[str, Any]) -> dict[str, Any]:
    path = GOLDEN_DIR / f"{name}.json"
    if not path.is_file():
        return {"fixture_present": False, "diff_keys": []}
    expected = json.loads(path.read_text(encoding="utf-8"))
    diff_keys = sorted(
        k for k in (set(expected) | set(payload))
        if expected.get(k) != payload.get(k)
    )
    return {"fixture_present": True, "diff_key_count": len(diff_keys), "diff_keys": diff_keys[:20]}


def run_scenario(name: str, overrides: dict[str, Any] | None = None,
                 compare_fixture: bool = False) -> tuple[dict[str, Any], dict[str, Any]]:
    if name not in golden.SCENARIOS:
        raise KeyError(f"unknown scenario: {name!r}")
    spec = dict(golden.SCENARIOS[name])
    if overrides:
        for k, v in overrides.items():
            if isinstance(v, dict) and isinstance(spec.get(k), dict):
                spec[k] = {**spec[k], **v}
            else:
                spec[k] = v
    payload = golden.capture(name, spec)
    summary = summarize_plan(name, payload)
    if compare_fixture:
        summary["fixture_diff"] = _fixture_diff_count(name, payload)
    return summary, payload


def run_coord_scenario(name: str, compare_fixture: bool = False) -> dict[str, Any]:
    coords = golden.coordinator_scenarios()
    if name not in coords:
        raise KeyError(f"unknown coordinator scenario: {name!r}")
    payload = golden.capture_coordinator(coords[name])
    data = payload.get("data") or {}
    sensors = payload.get("sensors") or {}
    surplus = payload.get("forecast_pv_surplus") or []
    summary: dict[str, Any] = {
        "scenario": name,
        "data_key_count": len(data),
        "sensor_count": len(sensors),
        "forecast_steps": len(payload.get("forecast_prices") or []),
        "pv_surplus_sum": round(sum(float(v or 0.0) for v in surplus), 4),
        "has_dhw_next_window": "dhw_next_window_in_hours" in data,
        "dhw_next_window_in_hours": data.get("dhw_next_window_in_hours"),
    }
    if compare_fixture:
        summary["fixture_diff"] = _fixture_diff_count(name, payload)
    return summary


def compare_scenarios(name_a: str, name_b: str) -> dict[str, Any]:
    a, _ = run_scenario(name_a)
    b, _ = run_scenario(name_b)
    keys = (
        "steps", "predicted_cost", "baseline_cost", "predicted_savings",
        "savings_percentage", "dhw_heating_cost", "projected_peak_kw",
        "peak_cost", "compressor_starts", "space_energy_kwh", "dhw_energy_kwh",
    )
    deltas = {}
    for k in keys:
        va, vb = a.get(k), b.get(k)
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)):
            deltas[k] = round(vb - va, 4)
    return {"a": a, "b": b, "delta_b_minus_a": deltas}


# ---------------------------------------------------------------------------
# Built-in paired claim probes (each supports in-memory perturbation)
# ---------------------------------------------------------------------------

def _probe(name: str, value: Any, unit: str, detail: dict[str, Any]) -> dict[str, Any]:
    return {"probe": name, "value": value, "unit": unit, "detail": detail}


def probe_legionella_boost(perturb: bool = False) -> dict[str, Any]:
    ov = {"param_overrides": {"dhw_legionella_enabled": False}} if perturb else None
    due, _ = run_scenario("legionella_due", overrides=ov)
    off, _ = run_scenario("legionella_off")
    due_max = (due["dhw_temp_c"] or {}).get("max", 0.0)
    off_max = (off["dhw_temp_c"] or {}).get("max", 0.0)
    return _probe(
        "legionella_boost",
        round(due_max - off_max, 4),
        "K",
        {"due_max_c": due_max, "off_max_c": off_max, "due_legionella_steps": due["legionella_reason_steps"]},
    )


def probe_flat_vs_extreme_prices(perturb: bool = False) -> dict[str, Any]:
    flat, _ = run_scenario("flat_prices", overrides={"price_profile": "winter_extreme"} if perturb else None)
    ext, _ = run_scenario("extreme_prices")
    delta = round(float(ext["savings_percentage"] or 0.0) - float(flat["savings_percentage"] or 0.0), 4)
    return _probe(
        "flat_vs_extreme_prices",
        delta,
        "pct_pts",
        {"flat_savings_pct": flat["savings_percentage"], "extreme_savings_pct": ext["savings_percentage"]},
    )


def probe_negative_prices_run(perturb: bool = False) -> dict[str, Any]:
    neg, _ = run_scenario("negative_prices", overrides={"price_profile": "flat"} if perturb else None)
    return _probe(
        "negative_prices_run",
        int(neg["neg_price_slots"]),
        "slots",
        {"neg_price_mean_kw": neg["neg_price_mean_kw"], "pos_price_mean_kw": neg["pos_price_mean_kw"]},
    )


def probe_horizon_lengths(perturb: bool = False) -> dict[str, Any]:
    short, _ = run_scenario("horizon_6h", overrides={"hours": 12} if perturb else None)
    long_, _ = run_scenario("horizon_48h")
    return _probe(
        "horizon_lengths",
        long_["steps"] - short["steps"],
        "steps",
        {"horizon_6h_steps": short["steps"], "horizon_48h_steps": long_["steps"]},
    )


def probe_dhw_toggle(perturb: bool = False) -> dict[str, Any]:
    with_dhw, _ = run_scenario("winter_single_dhw", overrides={"dhw": False} if perturb else None)
    no_dhw, _ = run_scenario("winter_single_no_dhw")
    delta = round(with_dhw["dhw_energy_kwh"] - no_dhw["dhw_energy_kwh"], 4)
    return _probe(
        "dhw_toggle",
        delta,
        "kWh",
        {
            "with_dhw_kwh": with_dhw["dhw_energy_kwh"],
            "no_dhw_kwh": no_dhw["dhw_energy_kwh"],
            "with_dhw_cost": with_dhw["dhw_heating_cost"],
        },
    )


def probe_two_zone_outputs(perturb: bool = False) -> dict[str, Any]:
    two, _ = run_scenario("winter_two_zone_dhw", overrides={"two_zone": False} if perturb else None)
    single, _ = run_scenario("winter_single_dhw")
    return _probe(
        "two_zone_outputs",
        two["upper_lower_max_diff_k"],
        "K",
        {
            "two_has_zone_setpoints": two["has_zone_setpoints"],
            "single_upper_lower_diff_k": single["upper_lower_max_diff_k"],
            "single_has_zone_setpoints": single["has_zone_setpoints"],
        },
    )


def probe_away_setback_drop(perturb: bool = False) -> dict[str, Any]:
    ov = {"opt_overrides": {"min_temp": 20.5}} if perturb else None
    away, _ = run_scenario("away_setback", overrides=ov)
    base, _ = run_scenario("winter_single_dhw")
    away_min = (away["room_temp_c"] or {}).get("min", 0.0)
    base_min = (base["room_temp_c"] or {}).get("min", 0.0)
    return _probe(
        "away_setback_drop",
        round(away_min - base_min, 4),
        "K",
        {"away_room_c": away["room_temp_c"], "base_room_c": base["room_temp_c"]},
    )


def probe_capacity_peak_limit(perturb: bool = False) -> dict[str, Any]:
    ov = {"param_overrides": {"max_electrical_power": 12.0}} if perturb else None
    cap, _ = run_scenario("fuse_guard", overrides=ov)
    return _probe(
        "capacity_peak_limit",
        round(float(cap["projected_peak_kw"] or 0.0), 4),
        "kW",
        {"peak_cost": cap["peak_cost"], "status": cap["status"]},
    )


def probe_cycling_cost_starts(perturb: bool = False) -> dict[str, Any]:
    ov = {"opt_overrides": {"cycling_cost": 0.0}} if perturb else None
    cyc, _ = run_scenario("cycling_cost", overrides=ov)
    base, _ = run_scenario("winter_single_dhw")
    return _probe(
        "cycling_cost_starts",
        int(cyc["compressor_starts"] or 0) - int(base["compressor_starts"] or 0),
        "starts",
        {"cycling_starts": cyc["compressor_starts"], "base_starts": base["compressor_starts"]},
    )


def probe_external_heat_offset(perturb: bool = False) -> dict[str, Any]:
    orig = set(golden.EXTERNAL_HEAT_SCENARIOS)
    try:
        if perturb:
            golden.EXTERNAL_HEAT_SCENARIOS.discard("wood_two_tank")
        ext, ext_p = run_scenario("wood_two_tank")
        base, base_p = run_scenario("winter_single_dhw")
        ext_kw = round(sum(float(v or 0.0) for v in (ext_p["power_schedule"] or [])[:8]) / 8.0, 4)
        base_kw = round(sum(float(v or 0.0) for v in (base_p["power_schedule"] or [])[:8]) / 8.0, 4)
        return _probe(
            "external_heat_offset",
            round(ext_kw - base_kw, 4),
            "kW",
            {"ext_scenario": "wood_two_tank", "ext_first2h_mean_kw": ext_kw, "base_first2h_mean_kw": base_kw,
             "ext_status": ext["status"], "base_status": base["status"]},
        )
    finally:
        golden.EXTERNAL_HEAT_SCENARIOS.clear()
        golden.EXTERNAL_HEAT_SCENARIOS.update(orig)


def probe_partial_price_risk(perturb: bool = False) -> dict[str, Any]:
    orig = set(golden.PARTIAL_PRICE_SCENARIOS)
    try:
        if perturb:
            golden.PARTIAL_PRICE_SCENARIOS.discard("price_risk")
        pr, _ = run_scenario("price_risk")
        frac = 1.0 if pr["price_known_fraction"] is None else float(pr["price_known_fraction"])
        return _probe(
            "partial_price_risk",
            frac,
            "fraction",
            {"deferred_energy_cost": pr["deferred_energy_cost"], "status": pr["status"]},
        )
    finally:
        golden.PARTIAL_PRICE_SCENARIOS.clear()
        golden.PARTIAL_PRICE_SCENARIOS.update(orig)


def probe_coord_matrix(perturb: bool = False) -> dict[str, Any]:
    minimal = run_coord_scenario("coord_minimal")
    pv_name = "coord_minimal" if perturb else "coord_pv_forecast_sensor"
    pv = run_coord_scenario(pv_name)
    return _probe(
        "coord_matrix",
        pv["pv_surplus_sum"],
        "kW_sum",
        {"minimal_data_keys": minimal["data_key_count"], "minimal_sensors": minimal["sensor_count"], "pv_scenario": pv_name, "pv_sensors": pv["sensor_count"]},
    )


PROBES = {
    "legionella_boost": probe_legionella_boost,
    "flat_vs_extreme_prices": probe_flat_vs_extreme_prices,
    "negative_prices_run": probe_negative_prices_run,
    "horizon_lengths": probe_horizon_lengths,
    "dhw_toggle": probe_dhw_toggle,
    "two_zone_outputs": probe_two_zone_outputs,
    "away_setback_drop": probe_away_setback_drop,
    "capacity_peak_limit": probe_capacity_peak_limit,
    "cycling_cost_starts": probe_cycling_cost_starts,
    "external_heat_offset": probe_external_heat_offset,
    "partial_price_risk": probe_partial_price_risk,
    "coord_matrix": probe_coord_matrix,
}


def run_self_test() -> int:
    fails: list[str] = []
    checks = 0

    def check(name: str, cond: bool, detail: str = "") -> None:
        nonlocal checks
        checks += 1
        mark = "ok  " if cond else "FAIL"
        print(f"{mark} {name}" + (f" ({detail})" if detail and not cond else ""))
        if not cond:
            fails.append(name)

    for name, fn in PROBES.items():
        base = fn(perturb=False)
        pert = fn(perturb=True)
        check(f"{name}: executes cleanly", isinstance(base["value"], (int, float)), repr(base))
        check(f"{name}: perturbation moves metric ({base['value']} -> {pert['value']})",
              base["value"] != pert["value"], f"base={base['value']} pert={pert['value']}")

    # Custom override arm drives production optimizer live.
    custom, _ = run_scenario("horizon_6h", overrides={"hours": 8})
    check("custom override changes horizon_6h step count to 32", custom["steps"] == 32, repr(custom["steps"]))

    # Compare arm returns deltas.
    cmp_out = compare_scenarios("winter_single_dhw", "winter_single_no_dhw")
    check("compare returns delta_b_minus_a", "dhw_energy_kwh" in cmp_out["delta_b_minus_a"], repr(cmp_out["delta_b_minus_a"]))

    # Null control: unknown scenario / coord scenario refused.
    for fn, arg, label in ((run_scenario, "no_such_scenario", "scenario"), (run_coord_scenario, "no_such_coord", "coord")):
        try:
            fn(arg)
            refused = False
        except KeyError:
            refused = True
        check(f"null control: unknown {label} raises KeyError", refused)

    print(f"r12_d6_golden_claims self-test: {checks} checks, {len(fails)} failed")
    return 1 if fails else 0


def _parse_json_arg(raw: str | None, name: str) -> dict[str, Any]:
    if not raw:
        return {}
    val = json.loads(raw)
    if not isinstance(val, dict):
        raise ValueError(f"{name} must be a JSON object")
    return val


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--probe", action="append", choices=sorted(PROBES))
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--scenario", action="append")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--coord", action="append")
    ap.add_argument("--all-coord", action="store_true")
    ap.add_argument("--compare", nargs=2, metavar=("SCENARIO_A", "SCENARIO_B"))
    ap.add_argument("--base")
    ap.add_argument("--config-override")
    ap.add_argument("--param-override")
    ap.add_argument("--opt-override")
    ap.add_argument("--state-override")
    ap.add_argument("--compare-fixture", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if args.list:
        payload = {
            "probes": sorted(PROBES),
            "scenarios": sorted(golden.SCENARIOS),
            "coordinator_scenarios": sorted(golden.coordinator_scenarios()),
        }
        if args.json:
            print(json.dumps(payload, indent=2, sort_keys=True))
        else:
            print("PROBES:", ", ".join(payload["probes"]))
            print(f"SCENARIOS ({len(payload['scenarios'])}):", ", ".join(payload["scenarios"]))
            print(f"COORD_SCENARIOS ({len(payload['coordinator_scenarios'])}):", ", ".join(payload["coordinator_scenarios"]))
        return 0
    try:
        if args.compare:
            out = compare_scenarios(args.compare[0], args.compare[1])
            if args.json:
                print(json.dumps(out, indent=2, sort_keys=True))
            else:
                print(f"RESULT compare={args.compare[0]}_vs_{args.compare[1]} deltas={json.dumps(out['delta_b_minus_a'], sort_keys=True)}")
            return 0
        if args.base:
            overrides: dict[str, Any] = {}
            for field, raw in (
                ("config_overrides", args.config_override),
                ("param_overrides", args.param_override),
                ("opt_overrides", args.opt_override),
                ("state_overrides", args.state_override),
            ):
                if raw:
                    overrides[field] = _parse_json_arg(raw, field)
            summary, _ = run_scenario(args.base, overrides=overrides, compare_fixture=args.compare_fixture)
            if args.json:
                print(json.dumps(summary, indent=2, sort_keys=True))
            else:
                print(f"RESULT scenario={summary['scenario']} status={summary['status']} steps={summary['steps']} savings_pct={summary['savings_percentage']}")
            return 0
        if args.scenario or args.all or args.coord or args.all_coord:
            s_names = sorted(golden.SCENARIOS) if args.all else (args.scenario or [])
            c_names = sorted(golden.coordinator_scenarios()) if args.all_coord else (args.coord or [])
            s_out = [run_scenario(n, compare_fixture=args.compare_fixture)[0] for n in s_names]
            c_out = [run_coord_scenario(n, compare_fixture=args.compare_fixture) for n in c_names]
            if args.json:
                print(json.dumps({"scenarios": s_out, "coordinator_scenarios": c_out}, indent=2, sort_keys=True))
            else:
                for s in s_out:
                    print(f"RESULT scenario={s['scenario']} status={s['status']} steps={s['steps']} savings_pct={s['savings_percentage']}")
                for s in c_out:
                    print(f"RESULT coord={s['scenario']} data_keys={s['data_key_count']} sensors={s['sensor_count']}")
            return 0
    except KeyError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    names = args.probe or list(PROBES)
    results = []
    moved_all = True
    for name in names:
        res = PROBES[name](perturb=args.perturb)
        if args.perturb:
            base = PROBES[name](perturb=False)
            res["baseline_value"] = base["value"]
            res["moved"] = res["value"] != base["value"]
            moved_all &= res["moved"]
        results.append(res)
    if args.json:
        print(json.dumps({"results": results}, indent=2, sort_keys=True))
    else:
        for r in results:
            suffix = f" (base={r['baseline_value']} moved={int(r['moved'])})" if args.perturb else ""
            print(f"RESULT {r['probe']}={r['value']} {r['unit']}{suffix}")
    return 0 if (not args.perturb or moved_all) else 1


if __name__ == "__main__":
    raise SystemExit(main())
