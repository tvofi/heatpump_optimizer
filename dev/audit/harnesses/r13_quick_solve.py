#!/usr/bin/env python3
"""R13-QUICK-SOLVE: the quick solve beside the whole one per kind of house, how often its "sure" is wrong, and what the cut of the plan in hand does.

Kinds: r13_slow_houses.py's behind a valve, and the ones without a small tank below. A house is asked one thing at a time, from today's plan.
Seconds are process CPU over ``stress.reference_solve`` times a Raspberry Pi 4's 0.115 s, good to about 10 % on one machine.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_quick_solve.py "two zones" --asks warmer,wish
    ... --all --jobs 3 --rows FOLDER     every kind and ask, a JSON line per solve; then --table FOLDER prints it
    ... --all --jobs 3 --record          the slowest quick answer of four asks per kind, into tests/work_budgets.json
    ... --all --cut                      the whole solve an hour on: from no plan, from the plan uncut and from the plan cut

An answer is OFF where its settled money is over 5 % of the day's cost and over 0.1, or its coldest room over 0.3 K, from the whole solve's.
PERTURBATION: STILL_SHARE and STILL_K of plan_in_hand.py at 0 and NEAR_SCORE at 0; more sure answers are off.
NULL CONTROL: the ask "same", which a quick solve answers with today's plan.

RESULT thread_factor: the most processor time a reference solve took over its one thread's; 1 wanted.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import json
import os
import subprocess
import sys
import time
from collections.abc import Iterator
from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")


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


ROOT = repo_root(__file__)
if __name__ == "__main__":
    sys.path[:0] = [str(ROOT / part) for part in ("tests/hastub", "custom_components", "tests")]

import golden  # noqa: E402
import numpy as np  # noqa: E402
import r13_slow_houses as slow  # noqa: E402
from heatpump_optimizer import optimizer as om  # noqa: E402
from heatpump_optimizer import plan_in_hand as ph  # noqa: E402

_RADIATORS = {"param_overrides": {"slab_thermal_mass": 0.5}}
_STOPS = {"opt_overrides": {"cycling_cost": 0.5, "duty_switch_stop_probability": (0.4, 0.4), "duty_switch_off_seconds": (600.0, 600.0)}}
_PLANNED_VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve_write"}


def _tank(litres: int, two_zone: bool, dhw: bool = True, config: dict[str, Any] | None = None, **more: Any) -> dict[str, Any]:
    valve = {"mixing_valve_mode": "manual", "buffer_max_temperature": 70.0, **(config or {}), "buffer_tank_volume": float(litres)}
    return {"two_zone": two_zone, "dhw": dhw, "config_overrides": valve, "state_overrides": {"buffer_tank_temperature": 32.0}, **more}


#: Kinds without a small tank, by ``golden.make``'s arguments.
PLAIN: dict[str, dict[str, Any]] = {
    "one zone, floor": {},
    "one zone, radiators": _RADIATORS,
    "one zone, radiators, no hot water": {"dhw": False, **_RADIATORS},
    "two zones": {"two_zone": True},
    "two zones, radiators, pump on or off only": {"two_zone": True, "opt_overrides": {"clamp_planned_levels": True}, **_RADIATORS},
    "two zones, no hot water, heavy floor": {"two_zone": True, "dhw": False, "param_overrides": {"slab_thermal_mass": 9.0}},
    "two zones, a start costs": {"two_zone": True, "opt_overrides": {"cycling_cost": 1.0}},
    "two zones, hot water tank, 300 l": {"two_zone": True, "config_overrides": {"dhw_tank_volume": 300.0}},
    "one zone, leaky": {"param_overrides": {"slab_thermal_mass": 0.3, "heat_loss_coefficient": 0.28}},
    "one zone, small pump": {"param_overrides": {"max_electrical_power": 1.6, "min_electrical_power": 0.5}},
    "one zone, no hot water, spring": {"dhw": False, "price_profile": "shoulder", "weather_profile": "shoulder", **_RADIATORS},
    "one zone, no hot water, prices under zero": {"dhw": False, "price_profile": "summer_negative", "weather_profile": "shoulder"},
    "one zone, a day and a half": {"hours": 36, **_RADIATORS},
    "two zones, a day and a half": {"two_zone": True, "hours": 36},
    "one zone, radiators, tank 200 l": _tank(200, False, **_RADIATORS),
    "one zone, floor, tank 300 l": _tank(300, False),
    "two zones, tank 200 l": _tank(200, True),
    "one zone, tank 250 l, stops": _tank(250, False, **_STOPS),
    "two zones, tank 500 l, summer prices": _tank(500, True, price_profile="summer_typical", weather_profile="shoulder"),
    "one zone, tank 400 l, peak tariff": _tank(400, False, opt_overrides={"peak_price_per_kw": 30.0, "peak_threshold_kw": 4.0, "baseline_load_kw": 1.5}),
    "one zone, tank 120 l, valve set by the plan": _tank(120, False, False, _PLANNED_VALVE),
    "two zones, tank 150 l, valve set by the plan": _tank(150, True, True, _PLANNED_VALVE),
}
KINDS = [*PLAIN, *slow.HOUSES]
ASKS = ("warmer", "cooler", "much cooler", "wish", "later", "night warmer", "night cooler", "lowest down", "lowest up",
        "strict", "loose", "highest down", "start costs", "hotter water", "cooler water")
#: The asks ``--record`` takes the slowest of.
TIMED = ("warmer", "much cooler", "wish", "later")


def built(name: str) -> dict[str, Any]:
    """``golden.make``'s bundle for the kind ``name``, and under ``more`` the solve inputs only it has."""
    if name in slow.HOUSES:
        return slow.built(name)
    return {**golden.make(**copy.deepcopy(PLAIN[name])), "more": {}}


def _move(config: Any, by: float, *fields: str) -> None:
    for field in fields:
        setattr(config, field, getattr(config, field) + by)
    day, night, least = (by if field in fields else 0.0 for field in ("comfort_temp_day", "comfort_temp_night", "min_temp"))
    config.zones = tuple(replace(z, min_c=z.min_c + least, day_c=z.day_c + day, night_c=z.night_c + night) for z in config.zones)


def asked(name: str, ask: str) -> tuple[Any, Any] | None:
    """The kind ``name`` under ``ask``: its optimizer and inputs; ``None`` where it has nothing to ask about."""
    from profiles import solve_inputs

    house = built(name)
    opt, limits = house["optimizer"], {}
    config, params, steps = opt.config, opt.model.params, len(house["prices"])
    inputs = solve_inputs(
        initial_state=house["state"], prices=house["prices"], outdoor_temps=house["outdoor"], wind_speeds=house["wind"],
        precipitation=house["rain"], solar_radiation=house["solar"], start_time=golden.START, **house["more"])
    target = ("target_temp", "comfort_temp_day", "comfort_temp_night")
    if ask in ("hotter water", "cooler water"):
        if not params.dhw_enabled:
            return None
        params.dhw_setpoint += 5.0 if ask == "hotter water" else -5.0
    elif ask in ("warmer", "cooler"):
        _move(config, 1.0 if ask == "warmer" else -1.0, *target)
    elif ask == "much cooler":
        _move(config, -2.5, *target)
        _move(config, -1.0, "min_temp")
    elif ask in ("night warmer", "night cooler"):
        _move(config, 1.0 if ask == "night warmer" else -1.5, "comfort_temp_night")
    elif ask in ("lowest up", "lowest down"):
        _move(config, 1.0 if ask == "lowest up" else -1.0, "min_temp")
    elif ask in ("strict", "loose"):
        config.comfort_weight *= 3.0 if ask == "strict" else 0.3
    elif ask == "start costs":
        config.cycling_cost = (config.cycling_cost or 0.0) + 1.0
    elif ask == "highest down":
        config.max_temp -= 1.0
        params.comfort_ceiling = config.max_temp
    elif ask == "wish":  # 22 degrees as a floor for the next four hours
        floor = np.full(steps, config.min_temp)
        floor[:16] = 22.0
        limits = {"min_temp_floors": floor}
    elif ask == "later":  # an hour on, so that the plan in hand is four steps old
        rows = ("prices", "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation")
        inputs = replace(inputs, start_time=golden.START + timedelta(hours=1), forecast=replace(
            inputs.forecast, **{row: np.roll(np.asarray(getattr(inputs.forecast, row)), -4) for row in rows}))
    else:
        assert ask == "same", ask
    return opt, replace(inputs, limits=replace(inputs.limits, **limits))


def solved(opt: Any, inputs: Any) -> tuple[Any, dict[str, Any]]:
    """One solve, and its row."""
    from stress import reference_solve

    references = [reference_solve() for _ in range(3)]
    began = time.process_time()
    plan = opt.optimize(inputs=inputs)
    cpu_ms = 1000.0 * (time.process_time() - began)
    references += [reference_solve() for _ in range(3)]
    return plan, {
        "pi4_s": round(cpu_ms / float(np.median([cpu for _, cpu, _ in references])) * slow.PI4_REFERENCE_S, 2),
        "score": float(plan.objective_value) + float(plan._ranked_dhw_breach_cost if plan._ranked_dhw_breach_cost is not None else plan.dhw_breach_cost),
        "cost": float(plan.predicted_cost), "settled": float(plan.predicted_cost) + float(plan.deferred_energy_cost),
        "coldest": float(min(min(track) for track in ph.room_tracks(plan, opt.model.params))), "sure": plan.sure,
        "thread_factor": round(max(cpu / max(own, 1e-9) for _, cpu, own in references), 2)}


def recorded() -> dict[str, dict[str, Any]]:
    """Each kind's recorded times."""
    held = slow.budgets()
    return {**held.get("plain", {}), **held["houses"]}


def rows_of(name: str, asks: list[str], ways: tuple[str, ...] = ("whole", "quick")) -> Iterator[dict[str, Any]]:
    """Today's plan of the kind ``name``, and every ask solved in each of the ``ways`` from it."""
    opt, inputs = asked(name, "same")  # type: ignore[misc]
    today, row = solved(opt, inputs)
    yield {"kind": name, "ask": "same", "how": "whole", **row}
    plan = ph.PlanInHand.of(today, opt.model.params)
    for ask in ("same", *asks):
        for how in ("quick",) if ask == "same" else ways:
            if (job := asked(name, ask)) is not None:
                yield {"kind": name, "ask": ask, "how": how,
                       **solved(job[0], replace(job[1], plan=plan, quick=how == "quick", asked=ask != "same"))[1]}


def drawn(name: str, ask: str, draws: int = 5) -> float:
    """The mean seconds of the quick answer to ``ask`` over ``draws`` of the same prices, each price moved by 0 to 4 units in its last place.

    One such solve ends on more or fewer gradients by chance (70, and 108 to 208 under moved prices, in one house), so one is no measure.
    """
    opt, inputs = asked(name, "same")  # type: ignore[misc]
    plan, seconds, dice = ph.PlanInHand.of(solved(opt, inputs)[0], opt.model.params), [], np.random.default_rng(13)
    for _ in range(draws):
        opt, inputs = asked(name, ask)  # type: ignore[misc]
        prices = np.asarray(inputs.forecast.prices, dtype=float)
        moved = prices + dice.integers(0, 5, prices.size) * np.spacing(prices)
        seconds.append(solved(opt, replace(inputs, plan=plan, quick=True, forecast=replace(inputs.forecast, prices=moved)))[1]["pi4_s"])
    return float(np.mean(seconds))


def six_and_day(name: str) -> tuple[float, float]:
    """The seconds of the whole solve of six hours, and of a full day, of the same house. A limit is read on full days alone."""
    figures = []
    for hours in (6, 24):
        opt, inputs = asked(name, "same")  # type: ignore[misc]
        opt.config.horizon_hours = hours
        figures.append(solved(opt, inputs)[1]["pi4_s"])
    return figures[0], figures[1]


def cut_rows(name: str) -> Iterator[dict[str, Any]]:
    """The whole solve an hour on, from no plan, from the plan as it was made, and from it cut to its first step."""
    opt, inputs = asked(name, "same")  # type: ignore[misc]
    plan = ph.PlanInHand.of(solved(opt, inputs)[0], opt.model.params)
    assert plan is not None
    for how, given in (("none", None), ("uncut", replace(plan, start_s=plan.start_s + 3600.0)), ("cut", plan)):
        opt, inputs = asked(name, "later")  # type: ignore[misc]
        yield {"kind": name, "ask": "later", "how": how, **solved(opt, replace(inputs, plan=given))[1]}


def off(quick: dict[str, Any], whole: dict[str, Any]) -> bool:
    return bool(abs(quick["settled"] - whole["settled"]) > max(0.05 * abs(whole["cost"]), 0.1) or abs(quick["coldest"] - whole["coldest"]) > 0.3)


def table(rows: list[dict[str, Any]]) -> None:
    """Per kind the times, the waits and the errors, and the totals."""
    by = {(r["kind"], r["ask"], r["how"]): r for r in rows}
    waits = right = sure = wrong = 0
    for kind in dict.fromkeys(r["kind"] for r in rows):
        pairs = [(ask, by[kind, ask, "quick"], by[kind, ask, "whole"]) for k, ask, how in by if k == kind and how == "quick"]
        asks = [pair for pair in pairs if pair[0] != "same" and pair[2]]
        if not asks:
            continue
        null = by[kind, "same", "quick"]["score"] - by[kind, "same", "whole"]["score"]
        unsure = [(q, w) for _, q, w in asks if not q["sure"]]
        missed = [ask for ask, q, w in asks if q["sure"] and off(q, w)]
        waits, right, sure, wrong = (waits + len(unsure), right + sum(not off(q, w) for q, w in unsure), sure + len(asks) - len(unsure), wrong + len(missed))
        quick, whole = ([pair[k]["pi4_s"] for pair in asks] for k in (1, 2))
        print(f"| {kind} | {len(asks)} | {min(quick):.1f} to {max(quick):.1f} | {min(whole):.1f} to {max(whole):.1f} "
              f"| {max(q['score'] - w['score'] for _, q, w in asks):.2f} | {len(unsure)} | {', '.join(missed) or '-'} | {null:+.3f} |")
    print(f"RESULT thread_factor={max(r.get('thread_factor', 1.0) for r in rows)} ratio")
    print(f"RESULT waits={waits} waits_right={right} sure={sure} sure_off={wrong} count")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    ap.add_argument("kinds", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--asks", default=",".join(ASKS))
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--rows")
    ap.add_argument("--table")
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--cut", action="store_true")
    ap.add_argument("--one", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args()
    if args.table:
        table([json.loads(line) for path in sorted(Path(args.table).glob("*.jsonl")) for line in path.read_text().splitlines() if line.startswith("{")])
        return 0
    asks = list(TIMED) if args.record else args.asks.split(",")
    if args.one:
        for row in cut_rows(args.kinds[0]) if args.cut else rows_of(args.kinds[0], asks):
            print(json.dumps(row), flush=True)
        return 0

    def apart(name: str) -> list[dict[str, Any]]:
        call = [sys.executable, __file__, "--one", name, "--asks", ",".join(asks), *(["--cut"] if args.cut else [])]
        ran = subprocess.run(call, capture_output=True, text=True, check=True).stdout
        if args.rows:
            (Path(args.rows) / f"{name.replace(' ', '_').replace(',', '')}.jsonl").write_text(ran)
        print(f"done {name}", file=sys.stderr, flush=True)
        return [json.loads(line) for line in ran.splitlines() if line.startswith("{")]

    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        measured = list(pool.map(apart, KINDS if args.all else args.kinds))
    if args.cut:
        for none, uncut, cut in measured:
            print(f"| {none['kind']} | " + " | ".join(
                f"{r['settled']:.2f} | {r['score']:.3f} | {r['coldest']:.2f} | {r['pi4_s']:.1f}" for r in (none, uncut, cut)) + " |")
        return 0
    table([row for rows in measured for row in rows])
    if args.record:
        held = json.loads(slow.BUDGETS.read_text())
        for rows in measured:
            kind, slowest = rows[0]["kind"], round(max(r["pi4_s"] for r in rows if r["how"] == "quick" and r["ask"] != "same"), 1)
            block = held["houses"] if kind in slow.HOUSES else held.setdefault("plain", {})
            block.setdefault(kind, {"pi4_s": rows[0]["pi4_s"]})["quick_s"] = slowest
        slow.BUDGETS.write_text(json.dumps(held, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
