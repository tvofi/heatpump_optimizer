"""en4: does the backend put a batch-4 English string's card state where the fact is otherwise?

Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s4/probes/en4.py
Expected: 8 keys, 16 lines; every arm=false misleads=1, every arm=control misleads=0.
The card side is rendered by en4.mjs beside this file.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Linux x86_64, 4 cores.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

sys.dont_write_bytecode = True
sys.path[:0] = ["tests", "custom_components"]

import numpy as np

from profiles import house, prices, solve_inputs, weather
from heatpump_optimizer import duty_legs, duty_switch, quiet_windows
from heatpump_optimizer import optimizer as O
from heatpump_optimizer.accuracy import AccuracyTracker
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

HERE = os.path.dirname(os.path.relpath(__file__))
T0 = datetime(2026, 1, 15, tzinfo=timezone.utc)


def card(**req):
    out = subprocess.run(["node", os.path.join(HERE, "en4.mjs"), "render"], input=json.dumps([req]),
                         capture_output=True, text=True, check=True, timeout=30)
    return json.loads(out.stdout.strip().splitlines()[-1])[0]


def line(key, arm, misleads, facts):
    print(f"PROBE {key} arm={arm} misleads={int(bool(misleads))} {facts}", flush=True)


# -- expected-error band -------------------------------------------------------
def band(arm, err_1h, err_24h):
    tr = AccuracyTracker()
    for lead, err in ((1.0, err_1h), (24.0, err_24h)):
        tr.note_lead_prediction(T0, lead, 50.0)
        tr.score_lead_predictions(T0, 50.0 + err)
    lo, hi = Coord._dhw_confidence_band(NS(_dhw_accuracy=tr), [50.0] * 96, 0.25)
    near, far = hi[3] - lo[3], hi[95] - lo[95]
    for key, floored in (("series.dhw_band_note", False), ("series.dhw_band_note_floored", True)):
        shown = card(fn="bandNote", key=key, floored=floored)["shown"] and lo[95] is not None
        line(key, arm, shown and far <= near, f"shown={shown} width_1h={near:g}K width_24h={far:g}K")


# -- a real solve --------------------------------------------------------------
def solve(**limits):
    cfg = house()
    params = ThermalParameters.from_config(cfg)
    opt = O.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=17.0, max_temp=23.0)
    outdoor, wind, rain, solar = weather("winter_cold", T0)
    state = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
                         upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
                         dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    return O.HeatPumpOptimizer(ThermalModel(params), opt).optimize(inputs=solve_inputs(
        initial_state=state, prices=prices("winter_typical", T0), outdoor_temps=outdoor, wind_speeds=wind,
        precipitation=rain, solar_radiation=solar, start_time=T0, **limits))


def space_blocked():
    for arm, planned_blocked in (("false", True), ("control", False)):
        r = solve(space_blocked=planned_blocked)
        kw = max(r.power_schedule)
        shown = card(fn="spaceBlocked", blocked=True)["shown"]
        # a blocked pump can run the plan exactly when the plan asks it for no space heat
        line("plan.space_blocked", arm, shown and kw < 1e-6,
             f"shown={shown} plan_solved_blocked={planned_blocked} planned_space_kw_max={kw:.2f}")


def pinned():
    pins = np.full(96, np.nan)
    pins[40:44] = 1.0
    kept = solve(space_pins=pins.copy())  # the same slots kept: does keeping them break a limit?
    for arm, spec in (("false", "10:00-11:00"), ("control", "")):
        q = quiet_windows.compose(None, {quiet_windows.CONF_QUIET_OFF_WINDOWS: spec} if spec else {},
                                  None, T0, 96, 0.25, 6.0)
        r = solve(space_pins=pins.copy(), off_steps=q.off_steps) if spec else kept
        kw = max(r.power_schedule[40:44])
        lo, hi = min(kept.room_temp_trajectory), max(kept.room_temp_trajectory)
        # dropped for no limit: the plan that keeps the slots is no colder than the one shown, and not over the maximum
        keeping_is_safe = lo >= min(r.room_temp_trajectory) - 1e-6 and hi <= 23.0 + 1e-6
        shown = card(fn="pinned")["shown"]
        line("slots.pinned_result", arm, shown and kw < 1e-6 and keeping_is_safe,
             f"shown={shown} off_window={spec or 'none'} pinned_on_kw_max={kw:.2f} "
             f"released={len(r.manual_released_space)} room_min_kept={lo:.3f} room_min_shown={min(r.room_temp_trajectory):.3f} room_max_kept={hi:.1f} limits=17..23")


# -- leg order -----------------------------------------------------------------
def legs():
    result = NS(timestamps=[T0], power_schedule=[1.0], dhw_power_schedule=[1.0], duty_floor_kw=None)
    for arm, learned in (("false", True), ("control", False)):
        rec = duty_switch._Record(None, None, loaded=True)
        if learned:
            d = rec.learner.directions[duty_switch.DIRECTIONS[0]]  # hot water -> heating stops it
            d.k, d.usable, d.off_s = 10.0, True, [300.0]
        first = duty_switch.served_leg(rec, result, 0, "both", T0, EntryConfig.from_mapping({}), 15.0)
        shown = card(fn="shared", space=1.0, dhw=1.0)
        for key, which in (("plan.shared_step_tooltip", "tooltip"), ("plan.shared_band_title", "title")):
            line(key, arm, shown[which] and first != "dhw", f"shown={shown[which]} learned_stop={learned} first_leg_served={first}")


# -- preheat_weather -----------------------------------------------------------
def preheat():
    n = 20
    model = ThermalModel(ThermalParameters())
    for arm, temps in (("false", np.linspace(-2.0, 4.0, n)), ("control", np.linspace(4.0, -12.0, n))):
        wind = np.array([8.0] + [0.0] * (n - 1))
        f = O._weather_loss_factors(model, wind, np.zeros(n), n)
        code = O.classify_space_steps(np.ones(n), np.ones(n), np.full(n + 1, 22.0), np.full(n, 19.0), f, None, n)[0]
        shown = code == "preheat_weather" and card(fn="reason", reason=code, key="reasons.preheat_weather")["shown"]
        colder = bool(temps[1:].min() < temps[0] or wind[1:].max() > wind[0])
        line("reasons.preheat_weather", arm, shown and not colder,
             f"shown={shown} code={code} colder_or_windier_later={colder} temp_now={temps[0]:g} temp_min_later={temps[1:].min():.1f} wind_now=8 wind_later=0")


# -- idle_other_channel --------------------------------------------------------
def other():
    n, p_max = 4, 6.0
    for arm, space_kw in (("false", 0.3), ("control", p_max)):
        code = O.classify_dhw_steps(
            np.zeros(n), np.zeros(n, bool), np.zeros(n), None, n,
            idle=O.IdleContext(prices=np.ones(n), level=np.full(n + 1, 55.0), floor=np.full(n, 40.0),
                               other=np.full(n, space_kw)))[0]
        shown = card(fn="why", reason=code, tank=55.0, min=40.0)["shown"]
        spare = float(duty_legs.space_headroom(p_max, np.array([space_kw]), None, None)[0])
        line("why.sub_other", arm, shown and spare > 0.05,
             f"shown={shown} code={code} other_kw={space_kw:g} spare_kw={spare:g} tank=55 min=40")


band("false", 2.0, 0.5)
band("control", 0.5, 2.0)
space_blocked()
pinned()
legs()
preheat()
other()
