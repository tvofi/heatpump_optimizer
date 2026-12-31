#!/usr/bin/env python3
"""D3-s2 M1/M4 equivalence and behavioural-gap unit probes for all 13 debt:D3-s2 sites.

Metric: (a) count of D3-s2 triaged `equivalent` float/reader claims that break
under direct numeric or truthiness probing; (b) count of confirmed behavioural
deltas across all 13 `debt:D3-s2` mutations executed in-memory against the
production functions.

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m1_equiv_check.py
Perturbation:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m1_equiv_check.py --perturb mutate-debt

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  equiv_counterexamples=0 count, debt_probes_total=13 count,
  debt_deltas=0 count (baseline) -> debt_deltas=13 count (--perturb mutate-debt).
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
import math
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests/hastub"))

from heatpump_optimizer import accuracy, inputs, ledger, store  # noqa: E402


def _swapins() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def check_equiv_claims() -> tuple[int, list[str], bool]:
    """Numerically verify float-boundary `equivalent` claims and D3-s3-03."""
    bad: list[str] = []

    # accuracy.py:1094 -- coin * math.log(first/row) >= FOLLOW_SLOPE_MIN * math.log(FOLLOW_ASK_SPAN)
    target = accuracy.FOLLOW_SLOPE_MIN * math.log(accuracy.FOLLOW_ASK_SPAN)
    r_base = math.exp(target)
    r_lo = math.nextafter(r_base, 0.0)
    r_hi = math.nextafter(r_base, math.inf)
    for coin in (1, -1):
        for r in (r_lo, r_base, r_hi):
            val = coin * math.log(r if coin == 1 else 1.0 / r)
            if val == target:
                bad.append(f"accuracy:1094 exact hit coin={coin} r={r!r}")

    # accuracy.py:1450 -- abs(ratio - 1.0) <= COP_ASK_TOLERANCE
    tol = accuracy.COP_ASK_TOLERANCE
    for anchor in (1.0 + tol, 1.0 - tol):
        for d in (
            math.nextafter(anchor, 0.0),
            anchor,
            math.nextafter(anchor, math.inf),
        ):
            if abs(d - 1.0) == tol:
                bad.append(f"accuracy:1450 exact hit ratio={d!r}")

    # store.py:108 & 119 -- _poisoned bools and reader truthiness
    if store._poisoned(True) or store._poisoned(False):
        bad.append("store:108 bool poisoned")
    for val in ({"a": float("nan")}, [float("inf")], (float("nan"),), "NaN", 1e15, 42, None, {}, []):
        if not isinstance(val, (bool, str, int, float)) and bool(store._poisoned(val)) is not False:
            bad.append(f"store:119 unexpected truthiness for {val!r}")

    # Known-open D3-s3-03 check: MonthlyLedger.add non-finite guard
    ml = ledger.MonthlyLedger()
    t0 = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    ml.add(t0, "spot", kwh=float("nan"), sek=1.0)
    d3_s3_03_rejected = not bool(ml.months)
    if not d3_s3_03_rejected:
        bad.append("D3-s3-03 MonthlyLedger.add accepted NaN")

    return len(bad), bad, d3_s3_03_rejected


def _exec_mutated(rel_path: str, lineno: int, old_line: str, new_line: str, base_ns: dict) -> dict:
    lines = (ROOT / rel_path).read_text().splitlines()
    if lines[lineno - 1] != old_line:
        raise RuntimeError(f"{rel_path}:{lineno}: got {lines[lineno - 1]!r}, want {old_line!r}")
    lines[lineno - 1] = new_line
    ns = dict(base_ns)
    exec(compile("\n".join(lines) + "\n", f"<mut:{rel_path}:{lineno}>", "exec"), ns)
    return ns


def _run_debt_probes(mutated: bool) -> list[tuple[str, bool, str]]:
    results: list[tuple[str, bool, str]] = []
    t0 = datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc)
    end24 = t0 + timedelta(hours=accuracy.PROMISE_SPAN_H)

    # 1. accuracy.py:235 note_promise (`if promise is None:` -> `if False:`)
    mod_acc = accuracy
    if mutated:
        ns = _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py",
            235,
            "        if promise is None:",
            "        if False:",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )
        tr_m = ns["AccuracyTracker"]()
        with mock.patch.object(ns["dt_util"], "as_local", return_value=t0.replace(hour=accuracy.PROMISE_HOUR)):
            ns["plan_promise"] = lambda *_a, **_kw: None
            tr_m.note_promise(t0.replace(hour=accuracy.PROMISE_HOUR), 0.25, [], [], [], [])
            ns["plan_promise"] = lambda *_a, **_kw: {"start": t0.isoformat(), "step_minutes": 15.0, "room": [20.0, 20.1], "cost": [0.0, 1.0]}
            tr_m.note_promise(t0.replace(hour=accuracy.PROMISE_HOUR), 0.25, [20.0, 20.1], [1.0], [], [1.0])
        day_val = tr_m.promises.get(t0.date().isoformat())
    else:
        tr_b = mod_acc.AccuracyTracker()
        with mock.patch.object(mod_acc.dt_util, "as_local", return_value=t0.replace(hour=accuracy.PROMISE_HOUR)):
            with mock.patch.object(mod_acc, "plan_promise", return_value=None):
                tr_b.note_promise(t0.replace(hour=accuracy.PROMISE_HOUR), 0.25, [], [], [], [])
            with mock.patch.object(mod_acc, "plan_promise", return_value={"start": t0.isoformat(), "step_minutes": 15.0, "room": [20.0, 20.1], "cost": [0.0, 1.0]}):
                tr_b.note_promise(t0.replace(hour=accuracy.PROMISE_HOUR), 0.25, [20.0, 20.1], [1.0], [], [1.0])
        day_val = tr_b.promises.get(t0.date().isoformat())
    results.append(("debt-acc-235", day_val is None, f"stored={day_val is not None}"))

    # 2. accuracy.py:575a plan_promise (`steps < 1` -> `steps <= 1` drops valid 1-step promise)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 575,
            "    if steps < 1 or (dhw and len(dhw) < steps):",
            "    if steps <= 1 or (dhw and len(dhw) < steps):",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )["plan_promise"]
        if mutated
        else accuracy.plan_promise
    )
    pp_a = fn(t0, 0.25, [20.0, 20.5], [1.0], [], [2.0])
    results.append(("debt-acc-575a", pp_a is None, f"none={pp_a is None}"))

    # 3. accuracy.py:575b plan_promise (`len(dhw) < steps` -> `len(dhw) <= steps` drops valid len(dhw)==steps)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 575,
            "    if steps < 1 or (dhw and len(dhw) < steps):",
            "    if steps < 1 or (dhw and len(dhw) <= steps):",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )["plan_promise"]
        if mutated
        else accuracy.plan_promise
    )
    pp_b = fn(t0, 0.25, [20.0, 20.5], [1.0], [0.5], [2.0])
    results.append(("debt-acc-575b", pp_b is None, f"none={pp_b is None}"))

    # 4. accuracy.py:575g plan_promise (`if steps < 1 or ...:` -> `if False:` admits short dhw -> ValueError/wrong broadcast)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 575,
            "    if steps < 1 or (dhw and len(dhw) < steps):",
            "    if False:",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )["plan_promise"]
        if mutated
        else accuracy.plan_promise
    )
    pp_g = fn(t0, 0.25, [20.0], [], [], [])
    results.append(("debt-acc-575g", pp_g is not None, f"zero_step_accepted={pp_g is not None}"))

    # 5. accuracy.py:611a measured_since (`start < s.when <= end` -> `start <= s.when <= end`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 611,
            "    span = [s for s in samples if start < s.when <= end]",
            "    span = [s for s in samples if start <= s.when <= end]",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )["measured_since"]
        if mutated
        else accuracy.measured_since
    )
    s_start = accuracy.AccuracySample(when=t0, predicted_temp=20.0, actual_temp=20.1, outdoor_temp=0.0, actual_power_kw=1.0, interval_h=0.25)
    ms_a = fn([s_start], t0, {"step_minutes": 15.0, "cost": [0.0, 1.0]})
    results.append(("debt-acc-611a", len(ms_a["t"]) == 1, f"len_t={len(ms_a['t'])}"))

    # 6. accuracy.py:611b measured_since (`start < s.when <= end` -> `start < s.when < end`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 611,
            "    span = [s for s in samples if start < s.when <= end]",
            "    span = [s for s in samples if start < s.when < end]",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )["measured_since"]
        if mutated
        else accuracy.measured_since
    )
    s_end = accuracy.AccuracySample(when=end24, predicted_temp=20.0, actual_temp=20.1, outdoor_temp=0.0, actual_power_kw=1.0, interval_h=0.25)
    ms_b = fn([s_end], t0, {"step_minutes": 15.0, "cost": [0.0, 1.0]})
    results.append(("debt-acc-611b", len(ms_b["t"]) == 0, f"len_t={len(ms_b['t'])}"))

    # 7. accuracy.py:667 _stored_promise (`len(room) < 2` -> `len(room) <= 2`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 667,
            "            or len(room) != len(cost) or len(room) < 2",
            "            or len(room) != len(cost) or len(room) <= 2",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.accuracy"},
        )["_stored_promise"]
        if mutated
        else accuracy._stored_promise
    )
    sp_val = fn({"start": t0.isoformat(), "step_minutes": 15.0, "room": [20.0, 20.5], "cost": [0.0, 0.5]})
    results.append(("debt-acc-667", sp_val is None, f"none={sp_val is None}"))

    # 8. inputs.py:684 setpoint_step (`step > 0.0` -> `step >= 0.0` -> ZeroDivisionError in _on_step)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/inputs.py", 684,
            "    return step if step is not None and step > 0.0 else DEFAULT_SETPOINT_STEP",
            "    return step if step is not None and step >= 0.0 else DEFAULT_SETPOINT_STEP",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.inputs"},
        )["setpoint_step"]
        if mutated
        else inputs.setpoint_step
    )
    fake_hass = SimpleNamespace(states=SimpleNamespace(get=lambda _eid: SimpleNamespace(attributes={"step": 0.0})))
    step_val = fn(fake_hass, "number.target")
    div_err = False
    try:
        inputs._on_step(20.0, step_val, "nearest")
    except ZeroDivisionError:
        div_err = True
    results.append(("debt-inputs-684", div_err, f"step={step_val} zdiv={div_err}"))

    # 9. ledger.py:1157 freeze_month_report kwh tolerance (`<= 0.05` -> `< 0.05`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/ledger.py", 1157,
            '                abs(reason_kwh - raw_spot["kwh"]) <= 0.05',
            '                abs(reason_kwh - raw_spot["kwh"]) < 0.05',
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.ledger"},
        )["freeze_month_report"]
        if mutated
        else ledger.freeze_month_report
    )
    ml_k = ledger.MonthlyLedger()
    ml_k.add(t0, "spot", kwh=0.05, sek=0.0)
    ml_k.add(t0, "reason:hold", kwh=0.0, sek=0.0)
    rep_k = fn(ml_k, "2026-06", compressor_starts=0, contract_comparison={})
    results.append(("debt-ledger-1157", rep_k["reasons_reconcile"] is False, f"reconcile={rep_k['reasons_reconcile']}"))

    # 10. ledger.py:1158 freeze_month_report sek tolerance (`<= 0.05` -> `< 0.05`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/ledger.py", 1158,
            '                and abs(reason_sek - raw_spot["sek"]) <= 0.05',
            '                and abs(reason_sek - raw_spot["sek"]) < 0.05',
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.ledger"},
        )["freeze_month_report"]
        if mutated
        else ledger.freeze_month_report
    )
    ml_s = ledger.MonthlyLedger()
    ml_s.add(t0, "spot", kwh=0.0, sek=0.05)
    ml_s.add(t0, "reason:hold", kwh=0.0, sek=0.0)
    rep_s = fn(ml_s, "2026-06", compressor_starts=0, contract_comparison={})
    results.append(("debt-ledger-1158", rep_s["reasons_reconcile"] is False, f"reconcile={rep_s['reasons_reconcile']}"))

    # 11. ledger.py:1193 roll_receipts (`k < current` -> `k <= current`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/ledger.py", 1193,
            "    closed = sorted(k for k in ledger.months if k < current and k not in reports)",
            "    closed = sorted(k for k in ledger.months if k <= current and k not in reports)",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.ledger"},
        )["roll_receipts"]
        if mutated
        else ledger.roll_receipts
    )
    ml2 = ledger.MonthlyLedger()
    ml2.add(t0, "spot", kwh=1.0, sek=1.0)
    kept, did_close = fn(ml2, {}, "2026-06", lambda m: {"month": m, "lines": {}})
    results.append(("debt-ledger-1193", did_close is True, f"closed={list(kept)} did_close={did_close}"))

    # 12. ledger.py:1213 roll_receipts pruning (`max(0, len(kept) - KEEP_MONTHS)` -> `(0)`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/ledger.py", 1213,
            "    for old in sorted(kept)[: max(0, len(kept) - KEEP_MONTHS)]:",
            "    for old in sorted(kept)[: (0)]:",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.ledger"},
        )["roll_receipts"]
        if mutated
        else ledger.roll_receipts
    )
    old_reps = {"2023-12": {"month": "2023-12", "lines": {}}}
    old_reps.update({f"2024-{m:02d}": {"month": f"2024-{m:02d}", "lines": {}} for m in range(1, 13)})
    old_reps.update({f"2025-{m:02d}": {"month": f"2025-{m:02d}", "lines": {}} for m in range(1, 13)})
    kept2, _ = fn(ledger.MonthlyLedger(), old_reps, "2026-06", lambda m: {"month": m, "lines": {}})
    results.append(("debt-ledger-1213", len(kept2) > ledger.KEEP_MONTHS, f"kept={len(kept2)} cap={ledger.KEEP_MONTHS}"))

    # 13. store.py:134 _sanitize tuple arm (`if isinstance(value, tuple):` -> `if False:`)
    fn = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/store.py", 134,
            "    if isinstance(value, tuple):",
            "    if False:",
            {"__package__": "heatpump_optimizer", "__name__": "heatpump_optimizer.store"},
        )["_sanitize"]
        if mutated
        else store._sanitize
    )
    san_out = fn((float("nan"), 1.0))
    leaked = isinstance(san_out, tuple) and isinstance(san_out[0], float) and math.isnan(san_out[0])
    results.append(("debt-store-134", leaked, f"leaked={leaked}"))

    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "mutate-debt"), default="none")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    n_bad, bad, d3_s3_03_rejected = check_equiv_claims()
    debt_res = _run_debt_probes(mutated=(args.perturb == "mutate-debt"))
    n_delta = sum(1 for _name, hit, _detail in debt_res if hit)

    for b in bad:
        print(f"NOTE equiv_issue={b}")
    for name, hit, detail in debt_res:
        print(f"PROBE {name} delta={int(hit)} {detail}")

    t_proc = time.process_time() - t_proc0
    t_thr = max(time.thread_time() - t_thr0, 1e-9)

    print(f"RESULT perturb={args.perturb} mode")
    print(f"RESULT equiv_counterexamples={n_bad} count")
    print(f"RESULT d3_s3_03_nan_rejected={int(d3_s3_03_rejected)} bool")
    print(f"RESULT debt_probes_total={len(debt_res)} count")
    print(f"RESULT debt_deltas={n_delta} count")
    print(f"RESULT thread_factor={t_proc / t_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
