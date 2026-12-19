#!/usr/bin/env python3
"""R12 pre-intake D3-s2 probe harness.

Run from the root of an export of baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674:
    PYTHONPATH=tests/hastub python3 -B <this file> <case> [--mutant]
Without --mutant it drives the production symbol of <case> as the tree has it; with --mutant it
copies custom_components/ to a private temp dir, applies the case's one-line production edit
(the surviving mutant, `old` -> `new` at file:line, refused unless the line text matches) and
drives the same symbol there. Count key: the value the production symbol returns or publishes.
Prints `RESULT <case> <metric>=<value>`. OMP/BLAS threads pinned to 1.
"""
import os, sys, shutil, tempfile, importlib, math
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
ROOT = os.getcwd()
P = "custom_components/heatpump_optimizer/"
CASES = {}

def case(name, file, line, old, new):
    def deco(fn):
        CASES[name] = (file, line, old, new, fn)
        return fn
    return deco

def load(mutant, file, line, old, new):
    base = os.path.join(ROOT, "custom_components")
    if mutant:
        tmp = tempfile.mkdtemp(prefix="d3s2-")
        shutil.copytree(base, os.path.join(tmp, "custom_components"))
        path = os.path.join(tmp, "custom_components", file.split("custom_components/")[1])
        lines = open(path).read().split("\n")
        if lines[line - 1].strip() != old.strip():
            sys.exit(f"REFUSED: {file}:{line} is {lines[line-1].strip()!r}, not {old.strip()!r}")
        ind = lines[line - 1][: len(lines[line - 1]) - len(lines[line - 1].lstrip())]
        lines[line - 1] = ind + new.strip()
        open(path, "w").write("\n".join(lines))
        base = os.path.join(tmp, "custom_components")
    sys.path.insert(0, base)
    sys.path.insert(0, os.path.join(ROOT, "tests/hastub"))
    return importlib.import_module("heatpump_optimizer." + file.rsplit("/", 1)[1][:-3])


from datetime import datetime, timedelta, timezone
UTC = timezone.utc

@case("ledger_reason_lines", P + "ledger.py", 846,
      'if not name.startswith("reason:") and not name.startswith(SCENARIO_LINE_PREFIX)',
      'if not name.startswith("reason:") or not name.startswith(SCENARIO_LINE_PREFIX)')
def _(L):
    t = datetime(2026, 3, 5, tzinfo=UTC); led = L.MonthlyLedger()
    led.add(t, "spot", kwh=100.0, sek=150.0); led.add(t, "reason:cheap_hours", kwh=100.0, sek=150.0)
    r = L.freeze_month_report(led, "2026-03", compressor_starts=0, contract_comparison={})
    return {"reason_keys_in_frozen_lines": sum(k.startswith("reason:") for k in r["lines"]),
            "total_sek": r["total_sek"]}

@case("receipt_retention", P + "ledger.py", 924,
      "for old in sorted(kept)[: max(0, len(kept) - KEEP_MONTHS)]:",
      "for old in sorted(kept)[: (0)]:")
def _(L):
    reports = {f"{2020 + i // 12}-{i % 12 + 1:02d}": {"month": "x"} for i in range(L.KEEP_MONTHS)}
    led = L.MonthlyLedger(); led.add(datetime(2022, 1, 15, tzinfo=UTC), "spot", kwh=1.0, sek=1.0)
    fz = lambda m: L.freeze_month_report(led, m, compressor_starts=0, contract_comparison={})
    kept, _c = L.roll_receipts(led, dict(reports), "2022-02", fz)
    return {"receipts_kept_after_roll": len(kept), "keep_months": L.KEEP_MONTHS}

class _St:
    def __init__(s, state, attrs): s.state = state; s.attributes = attrs
class _States(dict):
    def get(s, k, d=None): return dict.get(s, k, d)
class _H:
    def __init__(s, m): s.states = _States(m)

@case("setpoint_zero_step", P + "inputs.py", 678,
      "return step if step is not None and step > 0.0 else DEFAULT_SETPOINT_STEP",
      "return step if step is not None and step >= 0.0 else DEFAULT_SETPOINT_STEP")
def _(I):
    h = _H({"climate.x": _St("heat", {"target_temp_step": 0, "temperature": 21.0, "min_temp": 5, "max_temp": 30})})
    try:
        g = I.on_entity_grid(h, "climate.x", 21.3); err = "none"
    except Exception as ex:
        g = None; err = type(ex).__name__
    return {"setpoint_step": I.setpoint_step(h, "climate.x"), "on_entity_grid_21_3": g, "exception": err}

@case("lead_sigma_alpha", P + "accuracy.py", 161,
      "LEAD_SIGMA_ALPHA = 0.05", "LEAD_SIGMA_ALPHA = 0.1")
def _(A):
    T = datetime(2026, 1, 20, 6, 0, tzinfo=UTC); a = A.AccuracyTracker()
    for k, err in enumerate((0.4, 1.0)):
        t = T + timedelta(hours=k)
        a.note_lead_prediction(t, 3.0, 21.0); a.score_lead_predictions(t, 21.0 - err)
    const = A.AccuracyTracker()
    for k in range(2):
        t = T + timedelta(hours=k)
        const.note_lead_prediction(t, 3.0, 21.0); const.score_lead_predictions(t, 20.6)
    return {"sigma3_varying_errors": round(a.sigma(3.0), 6), "sigma3_constant_error_null": round(const.sigma(3.0), 6)}

@case("lead_nan_actual", P + "accuracy.py", 274,
      "if not np.isfinite(actual_temp):", "if False:")
def _(A):
    T = datetime(2026, 1, 20, 6, 0, tzinfo=UTC); a = A.AccuracyTracker()
    a.note_lead_prediction(T, 3.0, 21.0); a.score_lead_predictions(T, float("nan"))
    s = a.sigma(3.0)
    return {"sigma3_is_nan": int(isinstance(s, float) and math.isnan(s)), "has_lead_history": int(a.has_lead_history()),
            "pending": len(a.lead_pending)}

@case("promise_clamp", P + "accuracy.py", 567,
      "steps = min(int(round(PROMISE_SPAN_H / dt_h)), len(room) - 1, len(space), len(prices))",
      "steps = (int(round(PROMISE_SPAN_H / dt_h)))")
def _(A):
    from homeassistant.util import dt as dtu
    mid = dtu.as_local(datetime(2026, 3, 15, 0, 0, tzinfo=UTC)).replace(hour=0, minute=5, second=0, microsecond=0)
    N = 95
    tank = A.plan_promise(mid, 0.25, [21.0] * (N + 1), [1.0] * N, [0.5] * N, [2.0] * N)
    full = A.plan_promise(mid, 0.25, [21.0] * 97, [1.0] * 96, [0.5] * 96, [2.0] * 96)
    return {"promise_95step_tank": 0 if tank is None else len(tank["room"]),
            "promise_96step_tank_null": 0 if full is None else len(full["room"])}

@case("promise_days", P + "accuracy.py", 72, "PROMISE_DAYS = 2", "PROMISE_DAYS = 4")
def _(A):
    from homeassistant.util import dt as dtu
    a = A.AccuracyTracker()
    for d in range(4):
        mid = dtu.as_local(datetime(2026, 3, 14 + d, 0, 0, tzinfo=UTC)).replace(hour=0, minute=5, second=0, microsecond=0)
        a.note_promise(mid, 0.25, [21.0] * 97, [1.0] * 96, [], [2.0] * 96)
    return {"promises_kept_after_4_midnights": len(a.promises),
            "suite_check_len_eq_constant": int(len(a.promises) == A.PROMISE_DAYS)}

@case("buffer_nan_volume", P + "const.py", 1631,
      "if area <= 0.0 or capacity <= 0.0:", "if False:")
def _(C):
    lo, hi = C.buffer_cooling_rate_bounds(float("nan"))
    return {"bounds_nan_volume_finite": int(math.isfinite(lo) and math.isfinite(hi)), "lo": lo, "hi": hi}

@case("mode_state_text", P + "inputs.py", 1303, "if state is None:", "if False:")
def _(I):
    h = _H({}); h.data = {}
    r = I.InputReader(h, {}, now=lambda: datetime(2026, 12, 19, 12, 0, tzinfo=UTC))
    rd = r.read_state(I.CONF_HEAT_PUMP_MODE_ENTITY if hasattr(I, "CONF_HEAT_PUMP_MODE_ENTITY") else __import__("heatpump_optimizer.const", fromlist=["x"]).CONF_HEAT_PUMP_MODE_ENTITY)
    return {"unconfigured_text_is_none": int(rd.text is None), "ok": int(bool(rd.ok))}

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) != 1 or a[0] not in CASES:
        sys.exit("cases: " + ", ".join(sorted(CASES)))
    file, line, old, new, fn = CASES[a[0]]
    mod = load("--mutant" in sys.argv, file, line, old, new)
    for k, v in fn(mod).items():
        print(f"RESULT {a[0]} {k}={v}")

if __name__ == "__main__":
    main()
