#!/usr/bin/env python3
"""The coordinator-cycle lane: per-cycle cost of a real coordinator update.

Finding D9-s3-02: the stress gate reads the solver and one-shot peaks, so a
2x regression in a PER-CYCLE quantity of
``HeatPumpOptimizerCoordinator._async_update_data`` (solves per cycle, bytes
published, bytes retained between cycles, GIL yields, loop-side Python calls)
left every gate reading unchanged. This script drives one warm-up cycle and
four measured cycles of a real coordinator on five sweep scenarios. The
coordinator runs on FakeHass with the three fetchers no-ops, and the worker
pipe ``_run_in_process`` is replaced by an inline call so the solve is
countable. Five readings are compared with ``tests/cycle_budgets.json``:

    solves      entries to optimizer._multi_start_minimize; FAIL above record
    payload_b   bytes of json.dumps(returned dict); FAIL above 1.5 x record
    retained_b_per_cycle
                least-squares slope of tracemalloc current after gc.collect()
                over TRACE_MEASURED cycles after TRACE_WARMUP cycles; FAIL
                above max(1.5 x record, RETAIN_FLOOR_B)
    yields      optimizer sleep calls, zero-length ones included; FAIL below
                record / 1.5
    loop_calls  Python calls in heatpump_optimizer package frames, solve
                excluded (sys.setprofile misses C/numpy calls); FAIL above
                1.5 x record

A sixth, real_yields (optimizer sleeps longer than zero), has no record: FAIL
below the solve's own floor, one pause per L-BFGS-B restart and one per start
after the first of each multi-start.

Every channel is a count or bytes, never a time, so the lane is
contention-immune and runs with the parallel lanes. The clock is frozen at
FROZEN_NOW for every cycle: the solve count reads the wall clock otherwise
(see FROZEN_NOW).

    PYTHONPATH=tests/hastub python3 tests/cycle_lane.py [--record|--self-check|--arm X]

``--record`` writes the budgets. ``--arm`` (clean, solves2x, payload2x,
retain, noyield, zeropause) injects a regression that must redden its own
channel.
``--self-check`` runs every arm in a subprocess and passes only if each arm
fails on its own channel and the clean arm passes.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import array  # noqa: E402
import asyncio  # noqa: E402
import contextlib  # noqa: E402
import copy  # noqa: E402
import dataclasses  # noqa: E402
import gc  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import tracemalloc  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

_argv = sys.argv
sys.argv = [_argv[0]]
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import stress  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402
from heatpump_optimizer import optimizer as opt  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402

sys.argv = _argv

BUDGETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cycle_budgets.json")
LABELS = ["winter/1z/space", "winter/1z/dhw", "winter/2z/dhw",
          "heavy_old/shoulder", "winter/cycle"]
LANE_CHANNELS = ("solves", "payload_b", "retained_b_per_cycle", "yields", "loop_calls")
ARMS = ("clean", "solves2x", "payload2x", "retain", "noyield", "zeropause")
OWN_CHANNEL = {"solves2x": "solves", "payload2x": "payload_b",
               "retain": "retained_b_per_cycle", "noyield": "yields",
               "zeropause": "real_yields"}
WARMUP, MEASURED = 1, 4
# Traced coordinator pass (#4591): accuracy.py caps lead_pending at 512
# entries (5/cycle under FROZEN_NOW -> saturates at cycle 103). At 8178ae9f36,
# 150 warm-up + 60 measured cycles read 41.5-89.2 B/cycle across all 5 labels.
TRACE_WARMUP, TRACE_MEASURED = 150, 60
#: Every cycle runs at this instant. Unfrozen, the readings follow the wall
#: clock, which places the price and forecast series and the DHW draw hours.
#: On one M1, ``winter/2z/dhw`` read 2 solves frozen at 2026-11-19 00:57 and
#: 00:59 UTC, and 1 at 00:07, 01:07, 18:55 and 19:30; the second solve is the
#: DHW/space co-optimization's (``HeatPumpOptimizer._co_optimize``). CI's run at 00:57
#: read 2 against a record of 1 made at another time of day.
FROZEN_NOW = datetime(2026, 1, 15, 12, 7, tzinfo=timezone.utc)
RATIO = 1.5
# Clean slopes after 150 warm-up cycles read 41.5-89.2 B/cycle at 8178ae9f36.
# 512 B/cycle leaves 5.7x headroom above 89.2 and sits at 2.57x B4 (199.5).
RETAIN_FLOOR_MAX_B4_FACTOR = 3.0
RETAIN_FLOOR_B = 512

_C = {"msm": 0, "yield": 0, "calls": 0, "in_solve": False, "noyield": False,
      "real": 0, "restarts": 0, "starts": 0, "zeropause": False,
      "replay": None, "replay_idx": 0, "record": []}
_LEAK: list = []
_real_sleep = time.sleep


def _sleep(s):
    """Count sleeps whose caller is optimizer.py (covers `_time_mod.sleep`,
    the same module attribute, and the function-local `import time` site)."""
    if sys._getframe(1).f_code.co_filename.endswith("optimizer.py"):
        if _C["noyield"]:
            return
        if _C["zeropause"]:
            s = 0
        _C["yield"] += 1
        _C["real"] += s > 0
    _real_sleep(s)


_PKG_PREFIX = os.path.dirname(os.path.abspath(cm.__file__)).replace("\\", "/").rstrip("/") + "/"


def _profile(frame, event, _arg):
    if (event == "call" and not _C["in_solve"]
            and frame.f_code.co_filename.replace("\\", "/").startswith(_PKG_PREFIX)):
        _C["calls"] += 1


def check_profile_filter() -> None:
    """Regression check (#4592): exclude checkout paths named heatpump_optimizer."""
    saved_calls, saved_in_solve = _C["calls"], _C["in_solve"]

    class _Code:
        def __init__(self, filename: str):
            self.co_filename = filename

    class _Frame:
        def __init__(self, filename: str):
            self.f_code = _Code(filename)

    pkg_dir = os.path.dirname(os.path.abspath(cm.__file__))
    repo_root = os.path.dirname(os.path.dirname(pkg_dir))
    cases = (
        ("/ci/work/heatpump_optimizer/heatpump_optimizer/tests/hastub/homeassistant/util/dt.py", False, 0),
        (os.path.join(repo_root, "tests", "hastub", "homeassistant", "util", "dt.py"), False, 0),
        (os.path.join(pkg_dir + "_other", "coordinator.py"), False, 0),
        (os.path.join(pkg_dir, "coordinator.py"), False, 1),
        (os.path.join(pkg_dir, "sub", "helper.py"), False, 1),
        (os.path.join(pkg_dir, "coordinator.py").replace("/", "\\"), False, 1),
        (os.path.join(pkg_dir, "coordinator.py"), True, 0),
    )
    try:
        for filename, in_solve, want in cases:
            _C["calls"], _C["in_solve"] = 0, in_solve
            _profile(_Frame(filename), "call", None)
            if _C["calls"] != want:
                raise AssertionError(
                    f"_profile({filename!r}, in_solve={in_solve}) counted {_C['calls']}, want {want}"
                )
    finally:
        _C["calls"], _C["in_solve"] = saved_calls, saved_in_solve


def _inline_run(fn, a, _cancelled=None):
    """Run the worker call inline. In the memory pass the solves recorded by
    the counting pass are replayed instead: tracemalloc slows a solve ~13x
    and the retained bytes concern the coordinator, not the solver. Bytes a
    solve retains are therefore invisible here; ``stress.py``'s retention
    arm (``retention_readings``) meters them in one long-lived process."""
    if _C["replay"] is not None:
        idx = _C["replay_idx"] % len(_C["replay"])
        _C["replay_idx"] += 1
        return copy.deepcopy(_C["replay"][idx])
    _C["in_solve"] = True
    try:
        r = fn(*a)
        _C["record"].append(r)
        return r
    finally:
        _C["in_solve"] = False


@contextlib.contextmanager
def instrument(arm_name):
    orig_msm = opt._multi_start_minimize

    def msm(*a, **k):
        _C["msm"] += 1
        return orig_msm(*a, **k)

    orig_run, orig_restart = opt._lbfgsb_run, opt._lbfgsb_restart

    def run_(*a, **k):
        # A multi-start's own starts; restarts and other callers are not.
        _C["starts"] += sys._getframe(1).f_code.co_name == "_multi_start_minimize"
        return orig_run(*a, **k)

    def restart(*a, **k):
        _C["restarts"] += 1
        return orig_restart(*a, **k)

    saved = [(opt, "_multi_start_minimize", orig_msm), (time, "sleep", _real_sleep),
             (opt, "_lbfgsb_run", orig_run), (opt, "_lbfgsb_restart", orig_restart),
             (cm, "_run_in_process", cm._run_in_process)]
    opt._multi_start_minimize = msm
    opt._lbfgsb_run, opt._lbfgsb_restart = run_, restart
    time.sleep = _sleep
    cm._run_in_process = _inline_run
    C = cm.HeatPumpOptimizerCoordinator

    def swap(obj, attr, val):
        saved.append((obj, attr, getattr(obj, attr)))
        setattr(obj, attr, val)

    if arm_name == "solves2x":
        orig = cm.optimize_in_process

        def twice(optimizer, inputs):
            orig(optimizer, inputs)
            return orig(optimizer, inputs)
        swap(cm, "optimize_in_process", twice)
    elif arm_name in ("payload2x", "retain"):
        orig_b = C._build_data_dict

        def build(self, *a, **k):
            d = orig_b(self, *a, **k)
            if arm_name == "payload2x":
                d["_dup"] = copy.deepcopy(dict(d))
            else:
                _LEAK.append(copy.deepcopy(d))
            return d
        swap(C, "_build_data_dict", build)
    elif arm_name == "noyield":
        _C["noyield"] = True
    elif arm_name == "zeropause":
        _C["zeropause"] = True
    try:
        yield
    finally:
        _C["noyield"] = _C["zeropause"] = False
        for obj, attr, val in reversed(saved):
            setattr(obj, attr, val)
        _LEAK.clear()


def measure(label: str, trace: bool) -> dict:
    """One label's readings, with the clock frozen at FROZEN_NOW."""
    dt_util.freeze(FROZEN_NOW)
    try:
        return _measure(label, trace)
    finally:
        dt_util.freeze(None)


def _house_spec(combo: dict) -> dict:
    """The sweep spec's house settings, as `stress.build_case` reads them."""
    return {k: combo[k] for k in ("two_zone", "dhw", "building", "config", "cycling")
            if k in combo}


def check_scenario_house(coord, combo: dict) -> None:
    """The coordinator solves the house the sweep solves under the same label
    (D9-s3-07). `defrost_derate` is the coordinator's own learned table."""
    _, params, opt_cfg = stress.case_model(**_house_spec(combo))
    got = coord._thermal_params
    wrong = {f.name: (getattr(params, f.name), getattr(got, f.name))
             for f in dataclasses.fields(params)
             if f.name != "defrost_derate" and getattr(params, f.name) != getattr(got, f.name)}
    for name in ("target_temp", "min_temp", "max_temp", "horizon_hours", "time_step_minutes"):
        if getattr(opt_cfg, name) != getattr(coord._opt_config, name):
            wrong[name] = (getattr(opt_cfg, name), getattr(coord._opt_config, name))
    if coord._effective_cycling_cost() != opt_cfg.cycling_cost:
        wrong["cycling_cost"] = (opt_cfg.cycling_cost, coord._effective_cycling_cost())
    if wrong:
        raise AssertionError(f"{combo['label']}: (sweep, lane) differ: {wrong}")


def _measure(label: str, trace: bool) -> dict:
    combo = next(c for c in stress.sweep_combinations() if c["label"] == label)
    cold = combo.get("season", "winter") == "winter"
    t_out = -3.0 if cold else 6.0
    cfg = {**stress.case_model(**_house_spec(combo))[0],
           "tibber_token": "x", "weather_entity": "weather.home",
           "dhw_enabled": bool(combo.get("dhw")),
           "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
           "two_zone_mode": "on" if combo.get("two_zone") else "off",
           "compressor_cycling_cost": combo.get("cycling", 0.0)}
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0"))
    hass.states.set("sensor.outdoor", FakeState(str(t_out)))
    coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
    check_scenario_house(coord, combo)
    hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
    coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL",
                      "starts_at": (hour + timedelta(hours=h - 2)).isoformat()}
                     for h in range(50)]
    coord._weather_forecast = [
        {"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": t_out - 2.0,
         "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]

    async def nf():
        return None
    coord._fetch_tibber_prices = coord._fetch_weather_forecast = nf
    coord._fetch_solar_forecast = nf
    rows = []
    mem = array.array("q", [0] * TRACE_MEASURED) if trace else None
    warmup, measured = (TRACE_WARMUP, TRACE_MEASURED) if trace else (WARMUP, MEASURED)

    async def go():
        await asyncio.gather(*getattr(hass, "_tasks", []))
        if trace:
            tracemalloc.start()
        for i in range(warmup + measured):
            m0, y0, c0 = _C["msm"], _C["yield"], _C["calls"]
            r0, x0, s0 = _C["real"], _C["restarts"], _C["starts"]
            if not trace:
                sys.setprofile(_profile)
            try:
                d = await coord._async_update_data()
            finally:
                if not trace:
                    sys.setprofile(None)
            if not trace:
                rows.append((_C["msm"] - m0, len(json.dumps(d, default=str).encode()),
                             _C["yield"] - y0, _C["calls"] - c0,
                             (_C["real"] - r0, _C["restarts"] - x0 + _C["starts"] - s0
                              - (_C["msm"] - m0))))
            del d
            gc.collect()
            if trace and i >= warmup:
                mem[i - warmup] = tracemalloc.get_traced_memory()[0]
        if trace:
            tracemalloc.stop()
    asyncio.run(go())
    if trace:
        return {"solves": 0, "payload_b": 0,
                "retained_b_per_cycle": round(stress.retained_slope_b_per_solve(mem)),
                "yields": 0, "loop_calls": 0}
    rows = rows[warmup:]
    return {"solves": max(r[0] for r in rows), "payload_b": max(r[1] for r in rows),
            "retained_b_per_cycle": 0,
            "yields": max(r[2] for r in rows), "loop_calls": max(r[3] for r in rows),
            # (real pauses, floor) of the cycle with the least to spare.
            "real_yields": min((r[4] for r in rows), key=lambda p: p[0] - p[1])}


def measure_label(label: str) -> dict:
    """Counting pass (real solves, no tracemalloc), then the memory pass."""
    _C["record"], _C["replay"], _C["replay_idx"] = [], None, 0
    out = measure(label, False)
    _C["replay"], _C["replay_idx"] = _C["record"], 0
    try:
        out["retained_b_per_cycle"] = measure(label, True)["retained_b_per_cycle"]
    finally:
        _C["replay"], _C["replay_idx"] = None, 0
    return out


def limit_and_ok(ch: str, v, rec):
    """(limit, ok) for one reading against its record."""
    if ch == "solves":
        return rec, v <= rec
    if ch == "yields":
        lim = rec / RATIO
        return round(lim, 1), v >= lim
    lim = RATIO * rec
    if ch == "retained_b_per_cycle":
        lim = max(lim, RETAIN_FLOOR_B)
    return round(lim), v <= lim


def run(arm_name: str, record: bool) -> tuple[int, int, list]:
    check_profile_filter()
    floor_cap = RETAIN_FLOOR_MAX_B4_FACTOR * stress.RETAIN_BUDGET_B_PER_SOLVE
    if RETAIN_FLOOR_B > floor_cap:
        raise RuntimeError(
            f"RETAIN_FLOOR_B {RETAIN_FLOOR_B} exceeds {RETAIN_FLOOR_MAX_B4_FACTOR}x B4 ({floor_cap:.1f})"
        )
    budgets = {}
    if not record:
        with open(BUDGETS) as f:
            budgets = json.load(f)
    out, results, bad, total = {}, [], 0, 0
    with instrument(arm_name):
        for label in LABELS:
            out[label] = measure_label(label)
    real = {label: out[label].pop("real_yields") for label in LABELS}
    for label in LABELS:
        if not record:
            got, floor = real[label]
            ok = got >= floor > 0
            total, bad = total + 1, bad + (not ok)
            results.append((label, "real_yields", ok))
            print(f"RESULT {label} real_yields={got} floor={floor} {'ok' if ok else 'FAIL'}")
        for ch in LANE_CHANNELS:
            v = out[label][ch]
            if record:
                continue
            total += 1
            row = budgets.get(label)
            if row is None:
                print(f"RESULT {label} {ch}={v} record=MISSING limit=- FAIL")
                bad += 1
                results.append((label, ch, False))
                continue
            lim, ok = limit_and_ok(ch, v, row[ch])
            bad += not ok
            results.append((label, ch, ok))
            print(f"RESULT {label} {ch}={v} record={row[ch]} limit={lim} {'ok' if ok else 'FAIL'}")
    if record:
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True).stdout.strip()
        with open(BUDGETS, "w") as f:
            json.dump({**out, "recorded_at": rev}, f, indent=1, sort_keys=True)
            f.write("\n")
        print(f"recorded {len(out)} scenarios to {BUDGETS}")
    return total, bad, results


def self_check() -> int:
    fails = 0
    for arm_name in ARMS:
        p = subprocess.run([sys.executable, __file__, "--arm", arm_name],
                           capture_output=True, text=True, env=os.environ)
        failed = {ln.split()[2].split("=")[0] for ln in p.stdout.splitlines()
                  if ln.startswith("RESULT") and ln.endswith("FAIL")}
        want = OWN_CHANNEL.get(arm_name)
        ok = (p.returncode == 0 and not failed) if want is None else want in failed
        fails += not ok
        print(f"SELF-CHECK {arm_name}: failed channels={sorted(failed) or 'none'} "
              f"{'ok' if ok else 'FAIL'}")
    print("SELF-CHECK PASSED" if not fails else f"SELF-CHECK FAILED {fails} arm(s)")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--arm", choices=ARMS, default="clean")
    args = ap.parse_args()
    if args.self_check:
        return self_check()
    total, bad, _ = run(args.arm, args.record)
    if args.record:
        return 0
    if bad:
        print(f"FAILED {bad} of {total} checks")
        return 1
    print(f"ALL {total} checks PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
