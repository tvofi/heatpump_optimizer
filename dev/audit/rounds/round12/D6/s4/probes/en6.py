"""Measures whether 14 card strings are shown where executed code says otherwise (false arm) and not in a neighbouring state (control).

From the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en6.py   (needs node; runs en6.mjs)
Expected: 28 PROBE lines, 14 arm=false with misleads=1 and 14 arm=control with misleads=0.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import json
import logging
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.abspath("tests"), os.path.abspath("tests/hastub"), os.path.abspath("custom_components")]
logging.disable(logging.CRITICAL)

import numpy as np
from homeassistant.util import dt as dt_util

from harness import FakeEntry, FakeHass, FakeState
from profiles import solve_inputs
from heatpump_optimizer import const, driving_grade, narrative
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord, compose_scores, machine_score
from heatpump_optimizer.external_heat import ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.sensor import HeatPumpActionSensor, SpaceHeatingPlanSensor
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, probe_install

NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
MS = int(NOW.timestamp() * 1000)
LINES = []


def card(jobs):
    """Render every job through the real card; {name: what it shows}."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "jobs.json"
        path.write_text(json.dumps({k: {"now": MS, **v} for k, v in jobs.items()}))
        here = Path(__file__).resolve().parent / "en6.mjs"
        run = subprocess.run(["node", str(here), str(path)], capture_output=True, text=True, timeout=40)
        if run.returncode:
            raise SystemExit(run.stderr[-2000:])
        return json.loads(run.stdout.splitlines()[-1])


def emit(key, arm, misleads, facts):
    LINES.append(f"PROBE {key} arm={arm} misleads={int(bool(misleads))} {facts}")


def score_states(scores):
    return {"plan_optimization_score": {"state": str(scores["overall"]), "attributes": scores}}


# --- headline.score_title ---------------------------------------------------
def score_title():
    for arm, house in (("false", 5.0), ("control", 100.0)):
        s = compose_scores((house, None, []), (100.0, None, []), (100.0, None, []))
        got = card({"h": {"kind": "headline", "states": score_states(s)}})["h"]
        whole = round(sum(s[k] for k in ("envelope", "machine", "operation")) / 3, 1)
        shown = got["title"] in got["shown"]
        emit("headline.score_title", arm, shown and s["overall"] - whole >= 10,
             f"shown={shown} house={s['envelope']} headline={s['overall']} mean_of_all_three={whole}")


# --- score.part_machine, score.reason_cop_unmeasurable ----------------------
def cop_rows():
    power = {const.CONF_POWER_ENTITY: "sensor.p"}
    baseline = {(0, False): [3.0, 20]}
    for arm, cfg in (("false", {**power, const.CONF_COP_ENTITY: "sensor.cop"}),
                     ("control", {**power, const.CONF_THERMAL_POWER_ENTITY: "sensor.heat"})):
        cap = probe_install(cfg)
        grade = machine_score(baseline, 0.0, cap.cop_measured(False))
        s = compose_scores((50.0, None, []), grade, (None, "no_scored_day", []))
        got = card({"s": {"kind": "score", "states": score_states(s)}})["s"]["shown"][1]
        shown = "Without a metered heat reading there is no grade at all" in got
        emit("score.part_machine", arm, shown and s["machine"] is not None and not cap.measured_heat,
             f"shown={shown} metered_heat={cap.measured_heat} cop_sensor={cap.cop_sensor} grade={s['machine']}")
    wanted = {**power, const.CONF_HEAT_ENERGY_ENTITY: "sensor.heat_kwh"}
    for arm, cfg in (("false", wanted), ("control", power)):
        cap = probe_install(cfg)
        s = compose_scores((50.0, None, []), machine_score(baseline, 0.0, cap.cop_measured(False)),
                           (None, "no_scored_day", []))
        got = card({"s": {"kind": "score", "states": score_states(s)}})["s"]["reasons"]["machine"] or ""
        shown = "heat energy meter or a thermal power meter" in got
        has_both = bool(cap.measured_heat and cap.measured_power)
        sensor = probe_install({**power, const.CONF_COP_ENTITY: "sensor.cop"}).cop_measured(False)
        emit("score.reason_cop_unmeasurable", arm, shown and has_both,
             f"shown={shown} has_heat_meter_and_power_meter={has_both} cop_measured={cap.cop_measured(False)} "
             f"unnamed_cop_sensor_route_measured={sensor}")


# --- Driving drivers ---------------------------------------------------------
def one_day(prices, kwh):
    book = {}
    for price, k in zip(prices, kwh):
        book = driving_grade.tally(book, k, k * price, price, 1.0)
    held = {}
    mean = sum(prices) / len(prices)
    grade = driving_grade.fold(held, None, book, mean)
    s = compose_scores((50.0, None, []), (None, "cop_watch_learning", []),
                       (grade, None, driving_grade.published(held, grade)))
    text = card({"s": {"kind": "score", "states": score_states(s)}})["s"]["drivers"]["operation"]
    cheap = 0.0
    wrong_cheap = wrong_dear = 0.0
    seen = []
    for price, k in zip(prices, kwh):
        seen.append(price)
        is_cheap = price < sum(seen) / len(seen)  # the split tally() makes, checked against its book below
        if is_cheap:
            cheap += k
            wrong_cheap += k if price >= mean else 0.0
        else:
            wrong_dear += k if price <= mean else 0.0
    assert abs(cheap - book.get("kwh_lo", 0.0)) < 1e-9
    paid = sum(p * k for p, k in zip(prices, kwh)) / sum(kwh)
    return text, mean, paid, wrong_cheap, wrong_dear, grade


def driver_rows():
    rising = [float(h + 1) for h in range(24)]
    falling = rising[::-1]
    step = [20.0] * 12 + [5.0] * 12
    both = one_day(step, [1.0 if h == 0 else 3.0 if h == 12 else 0.0 for h in range(24)])
    arms = {
        "score.driver_cheap_hours": ("below the day's mean price", 3,
                                     one_day(falling, [10.0 if h == 23 else 1.0 if 5 < h < 12 else 0.0 for h in range(24)])),
        "score.driver_dear_hours": ("above the day's mean price", 4,
                                    one_day(rising, [1.0 if h < 6 else 0.0 for h in range(24)])),
    }
    for key, (phrase, slot, false_day) in arms.items():
        for arm, day in (("false", false_day), ("control", both)):
            text, mean, paid, wrong_cheap, wrong_dear, grade = day
            shown = phrase in text
            wrong = (wrong_cheap, wrong_dear)[slot - 3]
            emit(key, arm, shown and wrong > 0,
                 f"shown={shown} day_mean={mean} paid_mean={paid:.2f} kwh_on_the_other_side_of_mean={wrong} text='{text}'")
    for arm, kwh in (("false", [1.0 if h > 19 else 0.0 for h in range(24)]), ("control", [1.0] * 24)):
        text, mean, paid, _, _, grade = one_day(rising, kwh)
        shown = text == "bought at the day's flat mean price"
        emit("score.driver_typical_operation", arm, shown and abs(paid - mean) > 0.01,
             f"shown={shown} day_mean={mean} paid_mean={paid:.2f} grade={grade}")


# --- one real solve for the PV cost and the external-heat rows ----------------
def solve(*, surplus=0.0, dhw=False, external=False):
    params = ThermalParameters(dhw_enabled=dhw)
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(pv_export_price=0.0))
    n = 96
    hours = np.arange(n) / 4.0
    state = ThermalState(room_temperature=20.5, slab_temperature=21.5, outdoor_temperature=-5.0,
                         dhw_temperature=52.0, external_heat_active=external)
    result = opt.optimize(inputs=solve_inputs(
        initial_state=state, prices=1.0 + 0.6 * np.sin(hours / 24 * 4 * np.pi),
        outdoor_temps=np.full(n, -5.0), wind_speeds=np.zeros(n), precipitation=np.zeros(n),
        solar_radiation=np.zeros(n), start_time=NOW, pv_surplus=np.full(n, surplus)))
    return result


def coordinator(cfg=None, states=None, entry="p"):
    base = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
    hass = FakeHass({"sensor.indoor": FakeState("21", unit="°C"), "sensor.outdoor": FakeState("-5", unit="°C"),
                     **(states or {})})
    return Coord(hass, FakeEntry(data={**base, **(cfg or {})}, entry_id=entry)), hass


def cost_rows():
    for arm, surplus in (("false", 1.0), ("control", 0.0)):
        result = solve(surplus=surplus)
        coord, _ = coordinator()
        view = coord._build_plan_views(result, {})["space_plan"]
        items = narrative.build(
            {"powers": list(result.power_schedule), "prices": list(result.prices), "reasons": list(result.space_reasons)},
            {"powers": [], "prices": [], "reasons": []}, 0.25)
        lines = narrative.render(items, "en", "SEK")
        got = card({
            "t": {"kind": "tiles", "states": {"space": {"attributes": {"total_cost": view["total_cost"]}},
                                              "dhw": {"state": "unavailable"}}},
            "n": {"kind": "narrative", "states": {"plan_narrative": {
                "state": "ok", "attributes": {"items": items, "lines": lines}}}}})
        plan = result.predicted_cost
        total = sum(i["sek"] for i in items)
        for key, figure, text in (("tiles.cost_title", view["total_cost"], got["t"]["shown"]),
                                  ("fold.narrative_total", total, got["n"]["shown"])):
            shown = f"{figure:.2f}" in text
            emit(key, arm, shown and figure - plan > 0.05 * max(plan, 1.0),
                 f"shown={shown} pv_surplus_kw={surplus} card_cost={figure:.2f} plan_predicted_cost={plan:.2f}")


def external_rows():
    for arm, dhw in (("false", False), ("control", True)):
        det = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
        det.update(ExternalHeatObservation(now=NOW, override=True))
        free = max(det.forecast_free_heat(96, 0.25))
        held, open_ = solve(dhw=dhw, external=det.suppressing), solve(dhw=dhw)

        def planned(r):
            return float(np.sum(r.power_schedule) + np.sum(r.dhw_power_schedule or [0.0])) / 4

        got = card({"p": {"kind": "pill", "states": {
            "binary_sensor.heat_pump_optimizer_external_heat_source": {"state": "on"}}}})["p"]
        shown = got["key"] == "external_heat" and "Planned heating is held back" in got["shown"]
        same = (np.allclose(held.power_schedule, open_.power_schedule)
                and np.allclose(held.dhw_power_schedule or [0.0], open_.dhw_power_schedule or [0.0]))
        emit("status.external_heat_title", arm, shown and same,
             f"shown={shown} dhw={dhw} detector_active={det.state.active} free_heat_kw={free} "
             f"planned_kwh_flagged={planned(held):.2f} unflagged={planned(open_):.2f}")


# --- status.fallback, status.fallback_title -----------------------------------
async def fallback_rows():
    for arm, mode in (("false", const.MODE_COMFORT), ("control", const.MODE_OFF)):
        coord, hass = coordinator({"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": FakeState("off")},
                                  entry=f"fb_{mode}")
        coord._mode = mode
        dt_util.freeze(NOW)
        try:
            await coord._update_current_state()
            coord.adopt_action(coord._fixed_mode_action())
            coord.data = coord._build_data_dict()
            await coord._apply_action()
        finally:
            dt_util.freeze(None)
        state = SpaceHeatingPlanSensor(coord, coord.entry).native_value
        writes = [(d, s) for d, s, data in hass.services.calls if (data or {}).get("entity_id") == "switch.hp"]
        got = card({"p": {"kind": "pill", "states": {"space": {"state": state}, "dhw": {"state": state}}}})["p"]
        for key, phrase in (("status.fallback", "Fallback: pump's own curve"),
                            ("status.fallback_title", "so the pump runs on its own curve")):
            shown = phrase in got["shown"]
            emit(key, arm, shown and bool(writes),
                 f"shown={shown} mode={mode} plan_state='{state}' switch_writes={writes}")


# --- slots.lane_aria -----------------------------------------------------------
def lane_row():
    for arm, run in (("false", [8, 88]), ("control", [0, 0])):
        got = card({"l": {"kind": "lane", "run": run}})["l"]
        shown = "Press Enter to add a slot" in got["shown"]
        emit("slots.lane_aria", arm, shown and "Add" not in got["menu"],
             f"shown={shown} plan_run_steps={run} menu_after_enter='{got['menu']}'")


# --- editor.price_help ----------------------------------------------------------
def price_row():
    for arm, extra in (("false", {const.CONF_GRID_FEE_MODE: "rules", const.CONF_GRID_FEE_RULES: "Jan-Dec = 0.25"}),
                       ("control", {})):
        coord, _ = coordinator(extra, entry=f"fee_{arm}")
        midnight = NOW.replace(hour=0)
        coord._prices = [{"starts_at": (midnight + timedelta(hours=h)).isoformat(), "total": 1.0} for h in range(48)]
        dt_util.freeze(NOW)
        try:
            prices = coord._price_series(8, midnight, 48)[0]
        finally:
            dt_util.freeze(None)
        shown = "spot price" in card({"h": {"kind": "helper", "name": "price"}})["h"]["shown"]
        emit("editor.price_help", arm, shown and abs(float(prices[0]) - 1.0) > 1e-6,
             f"shown={shown} feed_spot=1.00 series_value={float(prices[0]):.2f}")


# --- editor.actioned_help ---------------------------------------------------------
async def actioned_row():
    for arm, kw in (("false", "0"), ("control", "2.5")):
        coord, hass = coordinator({"heat_pump_power_entity": "sensor.p"},
                                  {"sensor.p": FakeState(kw, unit="kW")}, entry=f"act_{arm}")
        coord._mode = const.MODE_COMFORT
        dt_util.freeze(NOW)
        try:
            await coord._update_current_state()
            coord.adopt_action(coord._fixed_mode_action())
            coord.data = coord._build_data_dict()
        finally:
            dt_util.freeze(None)
        sensor = HeatPumpActionSensor(coord, coord.entry)
        measured = coord._measured_power
        row = {"state": sensor.native_value, "attributes": sensor.extra_state_attributes}
        got = card({
            "h": {"kind": "helper", "name": "actioned"},
            "b": {"kind": "history", "log": [{"ago": a, **row} for a in (14, 13, 12, 11)]}})
        shown = "actually ran heating" in got["h"]["shown"] and got["b"]["bands"] > 0
        emit("editor.actioned_help", arm, shown and measured == 0.0,
             f"help_and_band_shown={shown} recorded_mode={row['state']} measured_power_kw={measured} "
             f"bands={got['b']['bands']}")


score_title()
cop_rows()
driver_rows()
cost_rows()
external_rows()
asyncio.run(fallback_rows())
lane_row()
price_row()
asyncio.run(actioned_row())
print("\n".join(LINES))
