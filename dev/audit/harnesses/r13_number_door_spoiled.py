#!/usr/bin/env python3
"""R13-NUMBER-DOOR: what each store loader makes of a damaged leaf, in two trees.

Takes one healthy document per loader, puts each damaged value in each leaf in turn, as the store's own scrub
leaves it and raw, and lists every (loader, leaf, value) whose loaded state differs between the trees.
A difference is not a fault: the group changes what some damaged values mean. Each must be one it states.

RESULT healthy_moved: loaders whose healthy document loads differently. 0 wanted.
RESULT cases, moved: the damaged cases tried, and those that load differently.
RESULT raised_before, raised_after: cases in which the loader raised. 0 wanted after.

Command:
  python3 dev/audit/harnesses/r13_number_door_spoiled.py --before <tree at the base> [--after <tree>] [--list]
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
from pathlib import Path

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

HERE = Path(__file__).resolve()
STAMP, DAY = "2026-01-14T12:00:00+00:00", "2026-01-14"
DAMAGED = {"none": None, "nan": float("nan"), "inf": float("inf"), "-inf": float("-inf"), "minus": -1, "text": "x", "digits": "3",
           "true": True, "half": 2.5, "huge": 10 ** 400, "large": 10 ** 12, "list": [], "dict": {}}
DOCUMENTS = {
    "AccuracyTracker": {"lead_sigma": {"6.0": 0.4}, "lead_counts": {"6.0": 20}, "lead_pending": [[STAMP, 6.0, 21.0]],
                        "promises": {DAY: {"start": STAMP, "step_minutes": 15, "room": [21, 21.1], "cost": [0, 0.5]}}},
    "ComfortLearner": {"configured_weight": 5.0, "learned_weight": 6.0, "evidence": 2.0, "overrides": 3,
                       "history": [{"t": STAMP, "delta_c": 1.0, "indoor_temp": 20.0, "planned_setpoint": 21.0, "relative_price": 1.1}]},
    "CurveLearner": {"bias": 0.5, "comfortable_days": 2, "resets": 1, "open_day": DAY, "open_worst": 0.2},
    "Cusum": {"stat": 1.0, "tripped": False, "reference": [1.0], "reference_cov": [1.0]},
    "DefrostDerate": {"version": 2, "factors": [[0.9, 0.9]], "counts": [[4, 4]], "duty": [[0.1, 0.1]], "duty_counts": [[3, 3]], "duty_events": [[1, 1]]},
    "DrawRange": {"config": [1.0, 4.0], "samples": [[1.5, 1.4, 45, 50], [2.0, 1.9, 45, 50]], "engaged": True, "idle": [0.1, 0.2],
                  "ceiling": [[2.0, 5.0]], "overdraws": 2, "floor_kw": 1.5, "floor_since": 1,
                  "sweep": {"start_s": 1, "last_s": 2, "kwh": 3, "levels": [[1, 2, 3, 4]]}},
    "DrawStats": {"reservoirs": {"06:00-08:00": [2.0, 3.0]}, "open_label": "06:00-08:00", "open_date": DAY, "open_kwh": 0.5},
    "FlowCurveBias": {"bias_k": 1.5, "samples": 20, "charge_space": [3.0, 3.5], "charge_dhw": [4.0], "coupling": [0.5]},
    "FrequencyMap": {"3": [0.03, 12]},
    "MeasuredCop": {"cop": 3.0, "curve_dhw": True, "dhw_temp": 50.0, "at": STAMP},
    "MonthlyLedger": {"months": {"2026-01": {"lines": {"space": {"kwh": 2.0, "sek": 3.0}}, "meta": {"spot": {"sum": 2.0, "count": 2}}}}},
    "PeakTracker": {"month": "2026-01", "peaks": [5.2, 4.1], "peak_days": [DAY, "2026-01-13"], "closed_month": "2025-12", "closed_peaks": [3.0],
                    "window_key": "k", "window_sum": 6.0, "window_samples": 3, "window_factor": 0.5, "window_wsum": 4.0, "window_weight": 2.0},
    "PriceShapeModel": {"days": [20, 8], "quarter_days": [5, 2], "residual_var": [[0.1] * 24, [0.1] * 24], "shapes": [[1.0] * 24, [1.0] * 24]},
    "SnapshotRing": {"bias_days": 2, "alarmed": False},
    "StartCounter": {"lifetime": 900, "months": {"2026-01": 42}, "running": True},
    "StandbyCooling": {"cooling_rate": 0.5, "cooling_samples": 9},
    "day_book": {"day": DAY, "kwh": 2.0, "sek": 3.0, "free_streak": 1.0, "spot_sum": 4.0, "spot_h": 2.0, "bought": {"1.0": [2.0, 3.0]}},
    "thermal_learning scalar": {"cop_scale": 1.25, "cop_samples": 5},
    "thermal_learning folds": {"3": [5.5, 9], "4": [6.0, 2]},
    "internal gains": {"hours": [0.3] * 24},
    "fault_log": {"since_s": 1_700_000_000, "source": None, "episodes": [], "dropped": 1},
    "emitter evidence": {"position": 0.5},
    "switch row": {"k": 1.0, "kept_w": 2.0, "decayed_at": STAMP, "first_day": DAY, "last_day": DAY, "usable": True, "off_s": [60.0],
                   "stopped": 2, "kept": 1, "void": 0, "censored": 0},
}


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


def loaders():
    from heatpump_optimizer import (
        accuracy, comfort_learning, curve_learning, defrost, dhw_draws, dhw_learning, draw_range, drift, driving_grade, duty_switch,
        emitter_learning, fabric_learning, fault_log, flow_lift, freq_control, ledger, price_model, snapshots, tariff, thermal_learning,
        thermal_model, wear,
    )
    from heatpump_optimizer.store_schema import admitted

    params = thermal_model.ThermalParameters.from_config({})

    def cusum(doc):
        held = drift.Cusum(threshold=5.0, drift=0.1)
        held.load(doc)
        return held

    def standby(doc):
        held = dhw_learning.StandbyCooling(lambda: params, lambda **_k: None, lambda: None)
        held.load(doc)
        return held.rate, held.samples

    def scalar(doc):
        held = []
        return thermal_learning._stored_learner(doc, "cop_scale", "cop_samples", thermal_learning._refuses_non_finite(
            lambda _self, v: held.append(v)).__get__(held)), held

    return {
        "AccuracyTracker": accuracy.AccuracyTracker.from_dict, "ComfortLearner": lambda d: comfort_learning.ComfortLearner.from_dict(d, 5.0),
        "CurveLearner": curve_learning.CurveLearner.from_dict, "Cusum": cusum, "DefrostDerate": defrost.DefrostDerate.from_dict,
        "DrawRange": draw_range.DrawRange.from_dict, "DrawStats": dhw_draws.DrawStats.from_dict, "FlowCurveBias": flow_lift.FlowCurveBias.from_dict,
        "FrequencyMap": freq_control.FrequencyMap.from_dict, "MeasuredCop": accuracy.MeasuredCop.from_dict, "MonthlyLedger": ledger.MonthlyLedger.from_dict,
        "PeakTracker": tariff.PeakTracker.from_dict, "PriceShapeModel": price_model.PriceShapeModel.from_dict, "SnapshotRing": snapshots.SnapshotRing.from_dict,
        "StartCounter": wear.StartCounter.from_dict, "StandbyCooling": standby,
        "day_book": lambda d: driving_grade.stored_book(d, lambda part: admitted("ledger", {"score_day": part})),
        "thermal_learning scalar": scalar, "thermal_learning folds": lambda d: thermal_learning._learned_pairs(d, int),
        "internal gains": lambda d: fabric_learning.restored_gains_profile(d["hours"], None), "fault_log": lambda d: fault_log.loaded(d, 1_800_000_000),
        "emitter evidence": lambda d: emitter_learning.seed_scales_from_evidence(d, params), "switch row": duty_switch.Direction.from_row,
    }


def paths(node, at=()):
    """Every leaf's path; of a run of numbers, its first two."""
    if isinstance(node, dict) and node:
        for key, value in node.items():
            yield from paths(value, (*at, key))
    elif isinstance(node, list) and node:
        for index, value in enumerate(node[:2]):
            yield from paths(value, (*at, index))
    else:
        yield at


def shown(value, depth=0):
    """A loaded state as comparable text; an object by its fields."""
    if depth < 6 and hasattr(value, "__dict__") and not isinstance(value, type):
        return {k: shown(v, depth + 1) for k, v in sorted(vars(value).items())}
    if isinstance(value, dict):
        return {str(k): shown(v, depth + 1) for k, v in value.items()}
    if isinstance(value, (list, tuple)) or type(value).__name__ == "deque":
        return [shown(v, depth + 1) for v in value]
    return repr(value) if type(value).__module__ in ("builtins", "datetime", "numpy") else type(value).__name__


def taken():
    from heatpump_optimizer.store import _sanitize

    out = {}
    for name, load in loaders().items():
        def said(doc, call=load):
            try:
                return shown(call(copy.deepcopy(doc)))
            except Exception as exc:  # noqa: BLE001 -- a raise is a result here
                return f"raised {type(exc).__name__}"
        out[f"{name}|healthy"] = said(DOCUMENTS[name])
        for path in paths(DOCUMENTS[name]):
            for label, value in DAMAGED.items():
                doc = copy.deepcopy(DOCUMENTS[name])
                node = doc
                for step in path[:-1]:
                    node = node[step]
                node[path[-1]] = copy.deepcopy(value)
                where = "/".join(map(str, path))
                out[f"{name}|{where}|{label}|raw"] = said(doc)
                out[f"{name}|{where}|{label}|stored"] = said(_sanitize(doc))
    return out


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--before")
    ask.add_argument("--after", default=str(repo_root(HERE)))
    ask.add_argument("--take", action="store_true")
    ask.add_argument("--list", action="store_true")
    args = ask.parse_args()
    if args.take:
        import logging
        logging.disable(logging.CRITICAL)
        sys.path[:0] = [str(Path.cwd() / part) for part in ("tests/hastub", "tests", "custom_components")]
        print(json.dumps(taken()))
        return
    before, after = (json.loads(subprocess.run([sys.executable, str(HERE), "--take"], cwd=tree, check=True, capture_output=True, text=True).stdout)
                     for tree in (args.before, args.after))
    moved = [case for case in after if before[case] != after[case]]
    if args.list:
        for case in moved:
            print(f"MOVED {case}: {differing(before[case], after[case])}")
    cases = [case for case in after if not case.endswith("|healthy")]
    print(f"RESULT healthy_moved={sum(case.endswith('|healthy') for case in moved)}")
    print(f"RESULT cases={len(cases)}")
    print(f"RESULT moved={sum(not case.endswith('|healthy') for case in moved)}")
    for when, rows in (("before", before), ("after", after)):
        raised = [case for case in cases if str(rows[case]).startswith("raised") and not case.startswith("switch row")]
        print(f"RESULT raised_{when}={len(raised)}")


def differing(one, two, at=""):
    """The fields in which two shown states differ, shortly."""
    if isinstance(one, dict) and isinstance(two, dict):
        return "; ".join(filter(None, (differing(one.get(k), two.get(k), f"{at}.{k}") for k in {**one, **two} if one.get(k) != two.get(k))))
    return f"{at} {str(one)[:60]} -> {str(two)[:60]}"


if __name__ == "__main__":
    main()
