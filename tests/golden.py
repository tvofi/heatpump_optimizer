"""Characterization harness: pin current optimizer behaviour as golden fixtures.

    PYTHONPATH=tests/hastub python tests/golden.py                  # check
    GOLDEN_MODE=strict PYTHONPATH=tests/hastub python tests/golden.py
    PYTHONPATH=tests/hastub python tests/golden.py --record         # re-record

WHICH COMPARISON YOU GET. `GOLDEN_MODE` and `GOLDEN_REF` are read here, by
this file, and not only by `tests/run.sh` (#341) — see `resolve_mode` below
for why the default is `drift` and what asks for `strict`.

The rest of the suite asserts on *outcomes* — savings percentages, comfort
bounds, solver status. That catches a change that makes the optimizer obviously
worse. It does not catch one that quietly shifts a plan by one interval, drops a
constraint in a rare branch, or changes a learned parameter's convergence. Those
are exactly the failures a refactor produces, and they are invisible to every
other test here.

So this records the *entire* output of a broad scenario matrix — every power
schedule, setpoint, trajectory, cost, reason code and diagnostic figure — and
diffs against it byte for byte. A refactor that changes any of it is either a
bug or a deliberate change that has to be justified and re-recorded on purpose.

The optimizer is deterministic (verified: two runs of the same scenario are
bitwise identical), which is what makes this possible at all.

**When a diff appears, read it before re-recording.** The whole value of this
file is that `--record` is an explicit decision rather than a reflex.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np
import voluptuous as vol

from profiles import DT, house, prices, weather
from profiles import solve_inputs  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.presets import BuildingPreset, derive
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
)

GOLDEN_DIR = Path("tests/golden")
START = datetime(2026, 1, 15, 0, 0)

#: Rounds ``capture_config_flow`` gives its derived option seed to settle
#: (#547). Two are enough today: one finds the entity fields an unseeded
#: install shows, and one finds the fields those reveal. The ceiling is a guard
#: rather than a budget: exhausting it raises instead of recording a half-seeded
#: render.
_SEED_ROUNDS = 8

# --- which comparison this invocation makes (#341) --------------------------
#
# `tests/run.sh` has read GOLDEN_MODE and GOLDEN_REF since drift mode existed.
# This file never did, so run on its own it always performed the strict,
# bit-exact comparison against fixtures recorded on some other machine. That
# comparison is the one `tests/env_drift.py`'s own header says does not
# reproduce, and on a clean checkout of main it reports nearly all scenarios changed (56 of 57 on the verifier's run).
# A noise floor that high is not a gate: the thirty-fifth scenario, the one a
# diff actually moved, is indistinguishable from the thirty-four that always
# move. `config_flow` — the stale fixture of #326, which survived two
# releases — was hidden in that strict-run noise (it now passes strict on its own).
#
# So the default is `drift`: the comparison CI runs, and the only one that
# reproduces on an arbitrary machine. Strict is still here and still bites; it
# is asked for by name. `tests/run.sh` EXPORTS both variables, so when the
# suite decides the mode that decision reaches this process and the gate's own
# behaviour does not move.
MODE_ENV = "GOLDEN_MODE"
REF_ENV = "GOLDEN_REF"
DEFAULT_MODE = "drift"
DEFAULT_REF = "origin/main"
DRIFT_SCRIPT = "tests/env_drift.py"

# Values are rounded before storage and compared exactly against that rounding.
# Six decimals is far finer than any behavioural change worth making — a
# one-interval shift or a dropped constraint moves things by whole kilowatts —
# while tolerating last-bit floating point noise that carries no meaning.
PRECISION = 6


class Resolved(NamedTuple):
    """What `resolve_mode` decided, and why, in a form a test can assert on."""

    mode: str      # "strict" or "drift"
    ref: str       # the comparison ref drift mode captures against
    note: str      # printed on every run: what was decided and who decided it
    error: str     # non-empty when the request cannot be honoured at all


def resolve_mode(env, record: bool = False, only: str | None = None) -> Resolved:
    """Pick the comparison from the environment. Pure: no I/O, no globals.

    Three rules, and the second is the one that keeps the gate honest:

    * Unset means `drift` — the CI comparison — because an accidental strict
      run on a machine whose BLAS differs reports a fixed thirty-four
      scenarios changed, and a review signal that always fires is not one.
    * Anything that is set and is not exactly `drift` means `strict`. That
      mirrors `tests/run.sh`, which branches on `= "drift"` and treats every
      other value as strict. Mirroring matters more than validating: if the
      two disagreed about a typo, `GOLDEN_MODE=stict ./tests/run.sh` would
      run the strict lane in the suite and a drift comparison inside it.
      Erring towards strict also errs towards the *stricter* of the two.
    * `--record` and `--only` name committed fixtures, and only the strict
      comparison reads those. Given by default they select strict and say so
      (this is the path `tests/derive_closures.sh` records golden.py on, with
      `--only __no_such_scenario__`). Given against an explicit
      `GOLDEN_MODE=drift` they are a contradiction, not a preference, and
      `error` says so rather than quietly dropping the argument.
    """
    raw = (env.get(MODE_ENV) or "").strip()
    ref_raw = (env.get(REF_ENV) or "").strip()
    ref = ref_raw or DEFAULT_REF
    asked = bool(raw)
    mode = "drift" if raw == "drift" else ("strict" if asked else DEFAULT_MODE)
    where = "set" if asked else f"unset, defaulting to {DEFAULT_MODE}"
    ref_where = "set" if ref_raw else "unset, defaulting to the fork point"
    note = (
        f"  {MODE_ENV}={mode} ({where})"
        f"   {REF_ENV}={ref} ({ref_where})"
    )

    flag = "--record" if record else ("--only" if only is not None else "")
    if mode == "drift" and flag:
        if asked:
            return Resolved(mode, ref, note, (
                f"{flag} names committed fixtures, which only the strict\n"
                f"comparison reads; {MODE_ENV}=drift compares two captures of\n"
                f"this machine and has no per-fixture form. Drop {flag}, or\n"
                f"ask for {MODE_ENV}=strict."
            ))
        return Resolved("strict", ref, (
            f"  {MODE_ENV}=strict ({flag} names committed fixtures, and only\n"
            f"  the strict comparison reads those; {MODE_ENV} is unset)"
            f"\n  {REF_ENV}={ref} ({ref_where}; unused in strict mode)"
        ), "")
    return Resolved(mode, ref, note, "")


def drift_command(ref: str) -> list[str]:
    """The drift comparison, as `tests/run.sh` spells it in its drift lane.

    Named separately from the call so a test can pin the argv without
    spending twenty-five minutes capturing two trees to find out.
    """
    return [sys.executable, DRIFT_SCRIPT, "--all", ref]


def run_drift(ref: str) -> int:
    """Hand the whole comparison to tests/env_drift.py --all, as the gate does.

    Not a reimplementation: the same script, the same arguments, the same exit
    status, so a direct run and the gate lane answer the same question.
    """
    repo = Path(__file__).resolve().parent.parent
    cmd = drift_command(ref)
    print("  " + " ".join(cmd) + "\n", flush=True)
    return subprocess.run(cmd, cwd=repo).returncode


def _walk_finite(node, path, problems) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            _walk_finite(v, f"{path}.{k}", problems)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node):
            _walk_finite(v, f"{path}[{i}]", problems)
    elif isinstance(node, float) and not math.isfinite(node):
        problems.append(f"{path}: non-finite value {node!r}")


def _walk_nan(node, path, problems) -> None:
    if isinstance(node, dict):
        for k, v in node.items():
            _walk_nan(v, f"{path}.{k}", problems)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node):
            _walk_nan(v, f"{path}[{i}]", problems)
    elif isinstance(node, float) and math.isnan(node):
        problems.append(f"{path}: NaN")


def assert_invariants(name: str, payload: dict, params) -> None:
    """Hard physical facts every captured plan must satisfy.

    The exact comparison pins behaviour; this layer pins *possibility*.
    Without it, ``--record`` would happily bake a NaN, a negative power or
    a diverged trajectory into a fixture, and from then on the suite would
    defend the bug. Runs on both record and check, in every mode.
    """
    problems: list[str] = []
    _walk_finite(payload, name, problems)

    n = len(payload.get("prices") or [])
    p_max = float(params.max_electrical_power)
    space = payload.get("power_schedule") or []
    dhw = payload.get("dhw_power_schedule") or []
    for label, series in (("power_schedule", space), ("dhw_power_schedule", dhw)):
        if series and len(series) != n:
            problems.append(f"{label}: {len(series)} values for {n} steps")
        for i, v in enumerate(series):
            if v < -1e-9:
                problems.append(f"{label}[{i}]: negative power {v}")
                break
    if space:
        combined = (
            [a + b for a, b in zip(space, dhw)] if len(dhw) == len(space) else space
        )
        worst = max(combined)
        if worst > p_max + 1e-6:
            problems.append(
                f"electrical draw peaks at {worst:.3f} kW, above the "
                f"{p_max:.3f} kW compressor maximum"
            )

    for key in (
        "room_temp_trajectory",
        "slab_temp_trajectory",
        "buffer_temp_trajectory",
        "wood_temp_trajectory",
        "upper_temp_trajectory",
        "lower_temp_trajectory",
        "dhw_temp_trajectory",
    ):
        series = payload.get(key) or []
        if series and len(series) != n + 1:
            problems.append(f"{key}: {len(series)} values for {n}-step horizon")
        for i, v in enumerate(series):
            if not -40.0 <= v <= 120.0:
                problems.append(f"{key}[{i}]: {v} °C is outside -40..120 °C")
                break

    savings = payload.get("savings_percentage")
    if isinstance(savings, (int, float)) and savings > 100.0 + 1e-6:
        problems.append(f"savings_percentage {savings} claims more than 100%")

    if problems:
        for line in problems[:10]:
            print(f"  INVARIANT {line}", file=sys.stderr)
        raise SystemExit(
            f"golden scenario {name!r} violates {len(problems)} physical "
            "invariant(s); refusing to record or compare it"
        )


def r(value):
    """Round anything array-like to the stored precision, as plain Python."""
    if value is None:
        return None
    if isinstance(value, (bool, np.bool_)):
        return bool(value)
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return round(float(value), PRECISION)
    if isinstance(value, (list, tuple, np.ndarray)):
        return [r(v) for v in value]
    if isinstance(value, dict):
        return {k: r(v) for k, v in value.items()}
    return value


# ---------------------------------------------------------------------------
# Scenario construction
# ---------------------------------------------------------------------------


def make(
    *,
    two_zone=False,
    dhw=True,
    price_profile="winter_typical",
    weather_profile="winter_cold",
    hours=24,
    state_overrides=None,
    config_overrides=None,
    opt_overrides=None,
    param_overrides=None,
):
    """Build one fully specified scenario."""
    cfg = house(two_zone=two_zone, dhw=dhw)
    cfg.update(config_overrides or {})

    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    for key, value in (param_overrides or {}).items():
        setattr(params, key, value)

    opt_cfg = OptimizationConfig(
        horizon_hours=hours,
        time_step_minutes=15,
        target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"],
        max_temp=cfg["max_temperature"],
    )
    for key, value in (opt_overrides or {}).items():
        setattr(opt_cfg, key, value)

    price_series = prices(price_profile, START)
    outdoor, wind, rain, solar = weather(weather_profile, START)

    # A horizon longer than the profiles cover is tiled, which is what the
    # coordinator effectively does when the weather forecast runs out.
    need = int(hours / DT)
    def fit(arr):
        arr = np.asarray(arr, dtype=float)
        if len(arr) >= need:
            return arr[:need]
        reps = int(np.ceil(need / len(arr)))
        return np.tile(arr, reps)[:need]

    state = ThermalState(
        room_temperature=21.0,
        slab_temperature=22.0,
        outdoor_temperature=float(outdoor[0]),
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        dhw_temperature=50.0,
        dhw_hours_since_legionella=20.0,
        buffer_tank_temperature=40.0,
    )
    for key, value in (state_overrides or {}).items():
        setattr(state, key, value)

    return {
        "optimizer": HeatPumpOptimizer(ThermalModel(params), opt_cfg),
        "state": state,
        "prices": fit(price_series),
        "outdoor": fit(outdoor),
        "wind": fit(wind),
        "rain": fit(rain),
        "solar": fit(solar),
    }


def known_mask(n, known_steps):
    mask = np.zeros(n, dtype=bool)
    mask[: min(known_steps, n)] = True
    return mask


# ---------------------------------------------------------------------------
# The scenario matrix
# ---------------------------------------------------------------------------
#
# Chosen to reach every branch a refactor could plausibly damage, not to be
# representative. Each entry names what it is there to protect.

SCENARIOS: dict[str, dict] = {
    # --- the core paths ---------------------------------------------------
    "winter_single_dhw": dict(),
    "winter_two_zone_dhw": dict(two_zone=True),
    "winter_single_no_dhw": dict(dhw=False),
    "winter_two_zone_no_dhw": dict(two_zone=True, dhw=False),
    # --- seasons ----------------------------------------------------------
    "summer_dhw_only": dict(
        price_profile="summer_typical", weather_profile="summer_warm"
    ),
    "shoulder": dict(price_profile="shoulder", weather_profile="shoulder"),
    "shoulder_two_zone": dict(
        two_zone=True, price_profile="shoulder", weather_profile="shoulder"
    ),
    # --- price shapes -----------------------------------------------------
    "extreme_prices": dict(price_profile="winter_extreme"),
    "negative_prices": dict(
        price_profile="summer_negative", weather_profile="summer_warm"
    ),
    "flat_prices": dict(price_profile="flat"),
    # --- weather ----------------------------------------------------------
    "mild_windy_rain": dict(weather_profile="winter_mild"),
    "cool_rainy_summer": dict(
        price_profile="summer_typical", weather_profile="summer_cool"
    ),
    # --- DHW branches -----------------------------------------------------
    "legionella_due": dict(
        state_overrides={"dhw_hours_since_legionella": 170.0},
    ),
    # The control that separates the two halves of v5.1.10. With
    # disinfection switched off the everyday ceiling *is* the setpoint on
    # both sides of the per-step ceiling change, so anything that moves here
    # moved ORDINARY hot-water planning rather than the cycle. It does move,
    # and the claim file says exactly what by: the capacity clamp is exact
    # now, and the floor repair no longer buys heat the tank refuses. That is
    # 13.34 kWh of published schedule against 6.53, for the same peak, the same
    # end state, and the same heat actually delivered. A shift here that the
    # claim file does not account for is a leak from the cycle work into
    # everyday planning, which is what this fixture is here to catch.
    "legionella_off": dict(
        config_overrides={"dhw_legionella_enabled": False},
    ),
    # A cycle due against a charge limit well below the disinfection
    # temperature: the owner's 52/60 pair. Pins that the boost still
    # reaches 60 while the rest of the day stays at 52.
    "legionella_due_low_setpoint": dict(
        config_overrides={"dhw_setpoint": 52.0},
        state_overrides={"dhw_hours_since_legionella": 150.0},
    ),
    "dhw_schedule_off": dict(
        config_overrides={"dhw_schedule_enabled": False},
    ),
    "dhw_learned_windows": dict(
        config_overrides={"dhw_windows": ""},
    ),
    "dhw_cold_tank": dict(state_overrides={"dhw_temperature": 30.0}),
    "dhw_large_tank": dict(config_overrides={"dhw_tank_volume": 1500.0}),
    # --- comfort band edges ------------------------------------------------
    "start_below_band": dict(
        state_overrides={
            "room_temperature": 15.0,
            "upper_floor_temperature": 15.0,
            "lower_floor_temperature": 15.0,
            "slab_temperature": 16.0,
        }
    ),
    "start_above_band": dict(
        state_overrides={
            "room_temperature": 25.0,
            "upper_floor_temperature": 25.0,
            "lower_floor_temperature": 25.0,
        }
    ),
    "narrow_band": dict(
        config_overrides={"min_temperature": 20.9, "target_temperature": 21.0},
    ),
    "wide_band": dict(
        config_overrides={"min_temperature": 12.0, "max_temperature": 28.0},
    ),
    # --- horizons ----------------------------------------------------------
    "horizon_48h": dict(hours=48),
    "horizon_6h": dict(hours=6),
    # --- v2.8.0 features ---------------------------------------------------
    "capacity_tariff": dict(
        opt_overrides={
            "peak_price_per_kw": 20.0,
            # Near what this house actually draws, which is where a real peak
            # tracker puts it. A threshold far below the house's demand asks
            # the plan to avoid an unavoidable peak, which is not a case any
            # user has and tells us nothing useful.
            "peak_threshold_kw": 6.5,
            "peak_window_minutes": 60,
            "baseline_load_kw": 1.5,
        }
    ),
    "capacity_tariff_15min": dict(
        opt_overrides={
            "peak_price_per_kw": 20.0,
            "peak_threshold_kw": 6.0,
            "peak_window_minutes": 15,
            "baseline_load_kw": 1.0,
        }
    ),
    "cycling_cost": dict(opt_overrides={"cycling_cost": 1.5}),
    "external_heat_active": dict(
        state_overrides={"external_heat_active": True, "dhw_temperature": 58.0},
    ),
    "cop_scale_learned": dict(param_overrides={"cop_scale": 1.3}),
    "away_setback": dict(
        config_overrides={
            "min_temperature": 16.0,
            "target_temperature": 16.0,
            "comfort_temp_day": 16.0,
            "comfort_temp_night": 16.0,
        },
        opt_overrides={
            "min_temp": 16.0,
            "comfort_temp_day": 16.0,
            "comfort_temp_night": 16.0,
        },
    ),
    "building_preset": dict(
        config_overrides=derive(BuildingPreset(heated_area_m2=180)),
    ),
    # --- the buffer tank as a store (items 27/29) -------------------------
    #
    # Not one scenario in this matrix exercised a mixing valve before these,
    # across four releases of work on the feature. The discharge law, the
    # weather-curve cap, the hard power constraint and the store threshold all
    # landed without a single recorded scenario able to see them. Every fixture
    # here pins a valve on.
    "valve_storage": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        },
        state_overrides={"buffer_tank_temperature": 32.0},
    ),
    # The valve pinned at the comfort target rather than left at its ceiling
    # default. This is the setting that works the tank hardest, so a storage
    # regression shows here first.
    "valve_storage_low_target": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "manual",
            "mixing_valve_target": 21.0,
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        },
        state_overrides={"buffer_tank_temperature": 32.0},
    ),
    # Flat prices are the null control: with nothing to arbitrage the store
    # should barely move. A fixture that cycles as hard here as on a peaky day
    # is a bug no cost assertion would catch.
    "valve_storage_flat_prices": dict(
        two_zone=True,
        dhw=False,
        price_profile="flat",
        config_overrides={
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        },
        state_overrides={"buffer_tank_temperature": 32.0},
    ),
    # Below `BUFFER_STORE_MIN_VOLUME`, so the planner stops treating the tank as
    # a store while the physics stay modelled -- the branch where the discharge
    # bound is the only thing keeping the trajectory physical.
    "valve_storage_small_tank": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 35.0,
            "buffer_max_temperature": 70.0,
        },
        state_overrides={"buffer_tank_temperature": 32.0},
    ),
    # A commanded valve, which is the only mode that can hold its charge for
    # the peak. Pinned because the hold schedule is a *derived* candidate:
    # a change to the derivation, the adoption rule or the per-step target in
    # the model all show up here as a moved schedule, and nowhere else.
    "valve_storage_smart_write": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve_write",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
        },
        state_overrides={"buffer_tank_temperature": 32.0},
    ),
    # --- the two-tank topology (issue #40) ---------------------------------
    #
    # A hot wood tank beside the heat-pump tank, the 4-way valve drawing
    # wood-while-usable, and an active burn charging the wood side. The burn
    # must land in the WOOD tank: the HP's modelled COP and its cap headroom
    # stay its own, which is the entire fix these fixtures pin.
    "wood_two_tank": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "wood_tank_top_entity": "sensor.wood_top",
            "wood_tank_volume": 500.0,
        },
        state_overrides={
            "buffer_tank_temperature": 32.0,
            "wood_tank_temperature": 55.0,
        },
    ),
    # The commanded valve on the same plumbing: hold-schedule derivation and
    # the two-tank draw law interact nowhere else.
    "wood_two_tank_smart_write": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "smart_write",
            "mixing_valve_write_entity": "number.valve_write",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "wood_tank_top_entity": "sensor.wood_top",
            "wood_tank_volume": 500.0,
        },
        state_overrides={
            "buffer_tank_temperature": 32.0,
            "wood_tank_temperature": 55.0,
        },
    ),
    # The DHW refill coil (v3.15.1): hot water joins the two-tank plumbing,
    # so refill water is preheated by the wood side and the electric DHW
    # demand falls exactly by what the coil pulls from that tank.
    "wood_coil": dict(
        two_zone=True,
        config_overrides={
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "wood_tank_top_entity": "sensor.wood_top",
            "wood_tank_volume": 500.0,
            "dhw_wood_coil_enabled": True,
        },
        state_overrides={
            "buffer_tank_temperature": 32.0,
            "wood_tank_temperature": 55.0,
        },
    ),
    # The stored-layout override (v3.16.0): the slab drinks raw tank water,
    # so a hot tank drains into the floor with no curve cap — the layout
    # the pre-v3.14.1 drawing showed, now honestly modelled.
    "valve_upper_direct_slab": dict(
        two_zone=True,
        dhw=False,
        config_overrides={
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "topology_layout": "valve_upper_direct_slab",
        },
        state_overrides={"buffer_tank_temperature": 32.0},
    ),
    # --- combinations, because features interact --------------------------
    "tariff_plus_two_zone": dict(
        two_zone=True,
        opt_overrides={
            "peak_price_per_kw": 25.0,
            "peak_threshold_kw": 7.0,
            "baseline_load_kw": 2.0,
        },
    ),
    "everything_on": dict(
        two_zone=True,
        opt_overrides={
            "peak_price_per_kw": 15.0,
            "peak_threshold_kw": 7.0,
            "baseline_load_kw": 1.2,
            "cycling_cost": 0.5,
        },
        param_overrides={"cop_scale": 1.15},
        state_overrides={"dhw_hours_since_legionella": 160.0},
    ),
    # --- v4.0.0 T1: the bill beyond spot -----------------------------------
    # The #13 masks ON: a Nov-Mar weekday-daytime tariff with half-rate
    # off-peak hours, on a January Thursday. Pins the per-window factor
    # composition through the whole solve.
    "peak_masked": dict(
        opt_overrides={
            "peak_price_per_kw": 20.0,
            "peak_threshold_kw": 6.5,
            "peak_window_minutes": 60,
            "baseline_load_kw": 1.5,
            "peak_months": frozenset({11, 12, 1, 2, 3}),
            "peak_hours": ((7.0, 19.0),),
            "peak_weekdays_only": True,
            "peak_offpeak_factor": 0.5,
        }
    ),
    # #34 ON: a risk premium on the prior-guessed 45% of the horizon. The
    # sigma vector is synthetic (the capture harness has no learned prior)
    # but rides the exact production path through the objective.
    "price_risk": dict(opt_overrides={"price_risk_lambda": 1.0}),
    # --- v4.0.0 T2: peak & power --------------------------------------------
    # #3/#7 ON: an external total-power cap at 60% of nameplate on the DHW
    # winter day. Pins every piece of the cap composition through one solve:
    # the DHW block's bounded run power, space headroom under a DHW block,
    # and the ``power_cap_breach_c`` report.
    "fuse_guard": dict(),
    # --- T4b (#17 #30) ----------------------------------------------------
    # The learned capacity envelope arrives through the same caps_extra
    # channel as the fuse guard, but VARYING per step. The fuse fixture
    # only ever exercised a constant cap, so a per-step regression in the
    # cap handling was invisible until this one.
    "capacity_curve": dict(),
    # The rain multiplier weighted by liquid fraction (#30): the first
    # half of the wet, mild day falls as snow (fraction 0), the second as
    # rain (fraction 1). The pre-weighted array is exactly what the
    # coordinator hands the optimizer with the flag on.
    "precip_snow": dict(weather_profile="winter_mild"),
    # --- T5 (#16 #54) -------------------------------------------------------
    # Both comfort-floor adjustments riding one solve: a lead-shaped margin
    # ramp on the min bounds and a flat mold floor, the shapes the
    # coordinator actually produces with the flags on.
    "confidence_margins": dict(),
    # --- #1067 W1067-G3 -----------------------------------------------------
    # The flow-curve lift ON, on a direct plant whose curve crosses the 35 degC
    # reference (a 3 kW pump on two 0.2 kW/K zones; the stock house's curve
    # sits near 24 degC and would price nothing). It carries a +5 K learned bias
    # and hot water on, so the one fixture pins the lifted space price, the
    # bias being spent and hot water staying unlifted beside it.
    "direct_flow_carnot": dict(
        config_overrides={
            "flow_curve_cop_enabled": True,
            "heat_pump_max_power": 3.0,
            "upper_floor_heat_loss": 0.2,
            "lower_floor_heat_loss": 0.2,
        },
        param_overrides={"flow_curve_bias": 5.0},
    ),
}

# Scenarios where prices past a point are the learned prior rather than
# published, exercising the provenance mask through the whole result.
PARTIAL_PRICE_SCENARIOS = {"winter_single_dhw", "horizon_48h", "price_risk"}

# Scenarios given a synthetic per-step sigma on the guessed steps (#34).
RISK_SCENARIOS = {"price_risk"}

# Scenarios solved under an external total-power cap (T2, items 3/7). The
# cap is derived from the scenario's own nameplate so the fixture cannot
# silently go slack if the harness house ever changes size.
CAP_SCENARIOS = {"fuse_guard"}

# T4b #17: a per-step VARYING electrical cap, shaped like a cold snap
# tightening the learned envelope toward its 0.6 × nameplate floor.
ENVELOPE_CAP_SCENARIOS = {"capacity_curve"}

# T4b #30: precipitation pre-weighted by liquid fraction, the transform
# the coordinator applies with precip_type_enabled on.
SNOW_SCENARIOS = {"precip_snow"}

# T5: per-step comfort-floor adjustments (#16 margins, #54 mold floor).
MARGIN_SCENARIOS = {"confidence_margins"}

# Scenarios given a PV surplus profile, which changes the marginal price.
PV_SCENARIOS = {"shoulder", "summer_dhw_only"}

# Scenarios with an active wood burn: the shape forecast_free_heat produces,
# a rate fading linearly over the detector's two-hour horizon.
EXTERNAL_HEAT_SCENARIOS = {
    "wood_two_tank", "wood_two_tank_smart_write", "wood_coil",
}


def external_heat_for(n):
    steps = min(n, int(2.0 / DT))
    arr = np.zeros(n)
    for i in range(steps):
        arr[i] = 8.0 * (1.0 - i / max(steps, 1))
    return arr


def pv_surplus_for(n, solar):
    """A plausible surplus profile derived from the scenario's own irradiance."""
    production = np.clip(np.asarray(solar, dtype=float) / 1000.0 * 8.0 * 0.8, 0, 8.0)
    return np.clip(production - 1.0, 0.0, None)[:n]


# ---------------------------------------------------------------------------
# Recording
# ---------------------------------------------------------------------------


def capture(name: str, spec: dict) -> dict:
    """Run one scenario and record everything the optimizer produced."""
    built = make(**spec)
    opt = built["optimizer"]
    n = len(built["prices"])

    price_known = None
    if name in PARTIAL_PRICE_SCENARIOS:
        price_known = known_mask(n, int(n * 0.55))
    price_sigma = None
    if name in RISK_SCENARIOS and price_known is not None:
        price_sigma = np.where(price_known, 0.0, 0.5)
    surplus = None
    if name in PV_SCENARIOS:
        surplus = pv_surplus_for(n, built["solar"])
    ext = None
    if name in EXTERNAL_HEAT_SCENARIOS:
        ext = external_heat_for(n)
    caps = None
    if name in CAP_SCENARIOS:
        caps = np.full(n, opt.model.params.max_electrical_power * 0.6)
    if name in ENVELOPE_CAP_SCENARIOS:
        p_max = opt.model.params.max_electrical_power
        caps = np.clip(
            p_max * np.linspace(1.0, 0.6, n), 0.6 * p_max, p_max
        )
    if name in SNOW_SCENARIOS:
        liquid = np.where(np.arange(n) < n // 2, 0.0, 1.0)
        built["rain"] = np.asarray(built["rain"], dtype=float) * liquid
    margins = None
    floors = None
    if name in MARGIN_SCENARIOS:
        # #16's real shape: expected error grows with lead, capped at 0.8.
        margins = np.minimum(0.1 + np.arange(n) * (0.7 / max(n - 1, 1)), 0.8)
        # #54's: a modest flat floor between the config's min and target.
        floors = np.full(n, 18.5)

    result = opt.optimize(inputs=solve_inputs(
        initial_state=built["state"],
        prices=built["prices"],
        outdoor_temps=built["outdoor"],
        wind_speeds=built["wind"],
        precipitation=built["rain"],
        solar_radiation=built["solar"],
        start_time=START,
        price_known=price_known,
        pv_surplus=surplus,
        external_heat_kw=ext,
        price_sigma=price_sigma,
        power_caps_extra=caps,
        min_temp_margins=margins,
        min_temp_floors=floors,
    ))

    # Everything that describes the plan. Trajectories included: a constraint
    # dropped in a rare branch shows up there before it shows up in the cost.
    payload = {
        "power_schedule": r(result.power_schedule),
        "dhw_power_schedule": r(result.dhw_power_schedule),
        "optimal_setpoints": r(result.optimal_setpoints),
        "upper_setpoints": r(result.upper_setpoints),
        "lower_setpoints": r(result.lower_setpoints),
        "displace_schedule": r(result.displace_schedule),
        "heat_pump_on_schedule": r(result.heat_pump_on_schedule),
        "room_temp_trajectory": r(result.room_temp_trajectory),
        "slab_temp_trajectory": r(result.slab_temp_trajectory),
        "buffer_temp_trajectory": r(result.buffer_temp_trajectory),
        "wood_temp_trajectory": r(result.wood_temp_trajectory),
        "valve_target_schedule": r(result.valve_target_schedule),
        "upper_temp_trajectory": r(result.upper_temp_trajectory),
        "lower_temp_trajectory": r(result.lower_temp_trajectory),
        "dhw_temp_trajectory": r(result.dhw_temp_trajectory),
        "solar_gain_trajectory": r(result.solar_gain_trajectory),
        "prices": r(result.prices),
        "outdoor_temps": r(result.outdoor_temps),
        "predicted_cost": r(result.predicted_cost),
        "baseline_cost": r(result.baseline_cost),
        "predicted_savings": r(result.predicted_savings),
        "savings_percentage": r(result.savings_percentage),
        "deferred_energy_cost": r(result.deferred_energy_cost),
        "dhw_heating_cost": r(result.dhw_heating_cost),
        "status": result.status,
        "space_reasons": result.space_reasons,
        "dhw_reasons": result.dhw_reasons,
        "price_known": r(result.price_known),
        "projected_peak_kw": r(result.projected_peak_kw),
        "peak_cost": r(result.peak_cost),
        "compressor_starts": r(result.compressor_starts),
        "pv_surplus": r(result.pv_surplus),
        "pv_self_consumed_kwh": r(result.pv_self_consumed_kwh),
        # ``solve_time_ms`` is deliberately excluded: it is the one field that
        # legitimately varies run to run, and including it would make every
        # diff noise.
        "predictive_info": r(
            {
                k: v
                for k, v in (result.predictive_info or {}).items()
                if k != "solve_time_ms"
            }
        ),
    }
    assert_invariants(name, payload, opt.model.params)
    return payload


# ---------------------------------------------------------------------------
# Coordinator-level captures
# ---------------------------------------------------------------------------
#
# The optimizer captures above protect the plan. They say nothing about the
# layer that assembles the optimizer's inputs and publishes its outputs — which
# is where the config plumbing, the learners and the entity payloads live, and
# which is just as easy to break silently. So the forecast assembly, the
# published data dictionary, and each sensor's ``native_value`` /
# ``extra_state_attributes`` get pinned too. Without the entity half, a
# sensor can return ``None`` for every state and the golden lane stays
# green: it never evaluated a property (#806).


def coordinator_scenarios() -> dict[str, dict]:
    """Configurations exercising the coordinator's own branches."""
    base = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "target_temperature": 21.0,
        "min_temperature": 17.0,
        "max_temperature": 23.0,
    }
    return {
        "coord_minimal": base,
        "coord_dhw": {
            **base,
            "dhw_tank_volume": 200.0,
            "dhw_setpoint": 55.0,
            "dhw_min_temperature": 45.0,
            "dhw_windows": "06:00-08:30, 17:00-22:00",
        },
        "coord_two_zone": {
            **base,
            "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0,
            "upper_floor_heat_loss": 0.08,
            "lower_floor_heat_loss": 0.07,
        },
        "coord_grid_fee": {
            **base,
            "grid_fee_mode": "rules",
            "grid_fee_rules": "Mon-Fri 06:00-22:00 = 0.25",
            "grid_fee_fixed": 0.05,
            "contract_fixed_price": 1.2,
        },
        "coord_all_features": {
            **base,
            "dhw_tank_volume": 200.0,
            "peak_tariff_enabled": True,
            "peak_tariff_price_per_kw": 45.0,
            "pv_enabled": True,
            "pv_peak_kw": 8.0,
            "pv_export_price": 0.3,
            "away_enabled": True,
            "external_heat_detection_enabled": True,
            "comfort_learning_enabled": True,
            "system_identification_enabled": True,
            "compressor_cycling_cost": 0.5,
        },
        "coord_pv_forecast_sensor": {
            **base,
            "pv_enabled": True,
            "pv_peak_kw": 8.0,
            "pv_export_price": 0.3,
            "pv_forecast_entities": ["sensor.pv_forecast"],
        },
    }


#: Home Assistant's configured zone for every coordinator scenario: the zone
#: the committed coord_* fixtures were recorded in.
SCENARIO_ZONE = timezone.utc


def capture_coordinator(config: dict) -> dict:
    """Everything the coordinator assembles and publishes, for one config.

    The clock is frozen for the duration: the coordinator publishes
    time-derived values such as "hours until the next hot water window".
    Without this every replay would differ from the recording by however long
    the two runs were apart, and the fixture would be pure noise.
    """
    from harness import FakeEntry, FakeHass
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

    # Home Assistant's configured zone is an input of the installation the
    # scenario describes, as its tariff is: a grid fee's peak hours and the
    # energy totals' day are local, so the payload rightly moves with the
    # zone. The fixtures were recorded for an installation configured in
    # UTC, so the capture names that zone at this boundary instead of
    # inheriting HASTUB_TZ. Under America/New_York coord_grid_fee's forecast
    # prices took the peak fee five hours early, and under Asia/Tokyo the
    # naive START, read as Tokyo wall time, put the clock nine hours before
    # the first price. In the scenario's zone START is the instant it names.
    saved_zone = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = SCENARIO_ZONE
    dt_util.freeze(START)
    try:
        payload = _capture_coordinator(config)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved_zone
    # Coordinator payloads mix strings, nulls and numbers, so the only
    # invariant cheap enough to hold everywhere is "no NaN". Infinity is
    # deliberately allowed: `peak_threshold_kw` publishes +inf as "no
    # capacity tariff configured", and the committed fixtures carry it.
    problems: list[str] = []
    _walk_nan(payload, "coordinator", problems)
    if problems:
        for line in problems[:10]:
            print(f"  INVARIANT {line}", file=sys.stderr)
        raise SystemExit(
            f"coordinator capture violates {len(problems)} invariant(s)"
        )
    return payload


def _capture_coordinator(config: dict) -> dict:
    from harness import FakeEntry, FakeHass, FakeState
    from heatpump_optimizer.coordinator import (
        HeatPumpOptimizerCoordinator,
        _with_sensor_advisor,
    )

    hass = FakeHass()
    for eid in config.get("pv_forecast_entities") or ():
        t0 = START.replace(tzinfo=SCENARIO_ZONE)
        hass.states.set(
            eid,
            FakeState(
                "0",
                attributes={
                    "detailedForecast": [
                        {
                            "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                            "pv_estimate": round(max(0.0, 5.0 * math.sin(math.pi * (i - 12) / 24.0)), 3)
                            if 12 <= i <= 36 else 0.0,
                        }
                        for i in range(48)
                    ]
                },
                last_updated=t0,
            ),
        )
    entry = FakeEntry(data=config)
    coord = HeatPumpOptimizerCoordinator(hass, entry)

    # Deterministic inputs: real Tibber-shaped prices for a fixed day, so the
    # published dict does not depend on when the test runs.
    coord._price_feed.rows = [
        {
            "total": round(0.6 + 0.5 * (h % 12) / 12.0, 4),
            "starts_at": (START + timedelta(hours=h)).isoformat(),
            "level": "NORMAL",
        }
        for h in range(48)
    ]
    coord._weather.rows = [
        {
            "datetime": (START + timedelta(hours=h)).isoformat(),
            "temperature": -5.0 + 3.0 * (h % 24) / 24.0,
            "wind_speed": 3.0,
            "precipitation": 0.0,
            "humidity": 85.0,
        }
        for h in range(48)
    ]
    for _row, _sun in zip(coord._weather.rows, [
        max(0.0, 200.0 * (1 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
    ]):
        _row["solar_irradiance"] = _sun

    arrays = coord._forecast_arrays()
    data = coord._build_data_dict()
    # Sensors read ``coordinator.data``. Leaving it unset is why a
    # ``native_value`` mutant executed no line while these fixtures built.
    # They read what a cycle publishes: the built dict (``data`` below, as
    # recorded) plus the sensor advisor's ranking, which the cycle adds off
    # the loop (D9-s2-01) and the plan sensors publish.
    coord.data = asyncio.run(_with_sensor_advisor(coord, dict(data)))

    # ``last_optimization``/``next_optimization`` are wall-clock and would make
    # every diff noise; the rest of the dictionary is a pure function of state.
    volatile = {"last_optimization", "next_optimization", "solve_time_ms"}
    return {
        "forecast_prices": r(arrays[0]),
        "forecast_outdoor": r(arrays[1]),
        "forecast_wind": r(arrays[2]),
        "forecast_rain": r(arrays[3]),
        "forecast_solar": r(arrays[4]),
        "forecast_price_known": r(arrays[5]),
        "forecast_pv_surplus": r(arrays[6]),
        "data": r({k: v for k, v in data.items() if k not in volatile}),
        "sensors": _capture_sensors(hass, entry, coord, volatile),
    }


def _jsonable(value):
    """``r()`` plus the datetimes sensors publish as ``native_value``."""
    if isinstance(value, datetime):
        return value.isoformat()
    return r(value)


def _capture_sensors(hass, entry, coord, volatile: set[str]) -> dict:
    """Each sensor's published pair, keyed by the stable ``_key``.

    Driven through the real ``async_setup_entry`` so a sensor that is
    written but never registered still shows up as missing. Wall-clock
    sensors are dropped for the same reason the data dict drops them.
    """
    from heatpump_optimizer import sensor as sensor_mod

    entry.runtime_data = coord
    added: list = []

    def add_entities(entities):
        added.extend(entities)

    asyncio.run(sensor_mod.async_setup_entry(hass, entry, add_entities))
    published = {}
    for ent in added:
        key = getattr(ent, "_key", None) or type(ent).__name__
        if key in volatile:
            continue
        published[str(key)] = {
            "native_value": _jsonable(ent.native_value),
            "extra_state_attributes": _jsonable(
                getattr(ent, "extra_state_attributes", None)
            ),
        }
    return published


def _nested_schema(value):
    """The inner ``vol.Schema`` of a ``section()``, or ``None`` for a leaf.

    Keyed on the nesting itself rather than on ``isinstance(value, section)``,
    because what hides fields from a capture is an inner schema, whatever the
    class holding it is called. Every selector in ``helpers/selector.py``
    carries a ``config`` dict and no ``schema``, so this separates the two
    without naming either; an ``isinstance`` against the imported class would
    put the blindness below one Home Assistant rename away from returning.
    """
    inner = getattr(value, "schema", None)
    return inner if isinstance(inner, vol.Schema) else None


def _presented_fields(schema):
    """``(key, validator)`` for every field a page presents, flattened.

    A ``section()`` nests the *form*, never the option keys -- a grouped field
    is still stored and read under its own name -- so the seed built from this
    stays flat while the fingerprint above keeps the nesting.
    """
    for key, value in (schema.schema.items() if schema else []):
        inner = _nested_schema(value)
        if inner is None:
            yield key, value
        else:
            yield from _presented_fields(inner)


def empty_section_payload(schema):
    """The nested empty dicts that make ``schema(...)`` apply inner defaults.

    An ungrouped page yields ``{}``, so ``schema({})`` stays the control.
    A grouped page yields ``{group: {}}`` per section; voluptuous then
    substitutes each inner field's default the same way it does at top level.
    """
    payload = {}
    for key, value in (schema.schema.items() if schema else []):
        inner = _nested_schema(value)
        if inner is not None:
            payload[str(getattr(key, "schema", key))] = empty_section_payload(inner)
    return payload


def nest_flat(schema, flat: dict) -> dict:
    """Place flat option keys into the section shape the frontend posts."""
    remaining = dict(flat)
    nested = _pack_sections(schema, remaining)
    nested.update(remaining)
    return nested


def _pack_sections(schema, remaining: dict) -> dict:
    nested = {}
    for key, value in (schema.schema.items() if schema else []):
        name = str(getattr(key, "schema", key))
        inner = _nested_schema(value)
        if inner is None:
            if name in remaining:
                nested[name] = remaining.pop(name)
        else:
            nested[name] = _pack_sections(inner, remaining)
    return nested


def schema_fingerprint(schema) -> dict:
    """Every field a page presents, section nesting included (#516).

    At module level, not a closure inside ``capture_config_flow``, so a test
    can hand it a schema directly. That is not tidying: the one-level walk
    this replaces was reachable only by rendering a whole fixture, which is
    why nothing ever asked it what it did with a nested page.

    ``section()`` groups fields into a collapsible block without changing
    their option keys, and a one-level walk recorded the section marker and
    nothing underneath it. Grouping ``comfort``'s eleven fields dropped all
    eleven. From then on, adding a field inside that section, removing one, or
    rewriting a selector's bounds each left this fixture byte-identical. Thus
    "no drift" would have meant nothing on exactly the pages #516 exists to
    group.

    A section's presentation config lives on ``options``; only selectors have
    ``config``. It is read from there and recorded in the same slot, so a
    block that silently becomes collapsed moves this fixture the same way a
    selector whose bounds move does.
    """
    fields = {}
    for key, value in (schema.schema.items() if schema else []):
        inner = _nested_schema(value)
        config = (
            getattr(value, "options", None)
            if inner is not None
            else getattr(value, "config", None)
        )
        try:
            default = repr(key.default())
        except Exception:
            default = None
        if default is None:
            # A field can also be pre-filled from ``description`` rather than
            # from a voluptuous default, and the frontend shows and posts the
            # two alike -- so "what this page presents" is both. Reading only
            # ``default()`` recorded None for every ``suggested_value`` field
            # and left the fixture blind to the pre-fill question it exists to
            # answer. A stored entity is offered as a ``suggested_value``
            # precisely so a cleared picker (which posts the key ABSENT, and
            # which voluptuous therefore refills only from a ``default``) can
            # stay cleared. A fingerprint that could not see one could not
            # see the arm #547's seeded render was added to make visible.
            suggested = (getattr(key, "description", None) or {}).get(
                "suggested_value"
            )
            if suggested is not None:
                default = repr(suggested)
        marker = {
            "selector": type(value).__name__,
            "config": (
                {k: repr(v) for k, v in sorted(dict(config).items())}
                if config
                else None
            ),
            "default": default,
            "required": type(key).__name__,
        }
        # Only sections gain ``fields``; a flat page's markers keep the exact
        # four keys they had, which is what leaves the committed fixture
        # unmoved by this change.
        if inner is not None:
            marker["fields"] = schema_fingerprint(inner)
        fields[str(key)] = marker
    return fields


def capture_config_flow() -> dict:
    """Every option page's schema, field by field.

    The config flow has no runtime behaviour to pin, as it is a declaration.
    That makes it *more* worth fingerprinting, not less: a selector whose
    bounds or default silently change produces a form that still works and
    quietly means something different.
    """
    import asyncio

    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import config_flow, settings_index
    from heatpump_optimizer.config_flow import (
        HeatPumpOptimizerConfigFlow as InitialFlow,
        HeatPumpOptimizerOptionsFlow as Flow,
    )

    flow = Flow(
        FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"})
    )
    flow.hass = FakeHass()

    option_steps = [p.step for p in config_flow._OPTION_PAGES]
    pages = {}
    for step in option_steps:
        result = asyncio.run(getattr(flow, f"async_step_{step}")())
        pages[step] = schema_fingerprint(result.get("data_schema"))

    # The initial flow (v4.1.0): fingerprinted since its restructure, because
    # a first-run form that silently gains or loses a field is exactly the
    # kind of change this fixture exists to make deliberate. Menu steps are
    # recorded as their ordered option list.
    initial = InitialFlow()
    initial.hass = FakeHass()
    initial_pages = {}
    for step in (
        "user",
        "price_tibber",
        "price_sensor",
        "user_sensors",
        "finish_setup",
        # The quick-setup path off the finish menu: five house questions plus
        # the building questionnaire, recorded like any other initial step.
        "quick_setup",
        # The offer page W1067-POST1 reaches from the second screen's submit
        # when the pre-fill offer is switched on (#1067): its first form is
        # recorded like any other, so the field it asks with is pinned.
        "device_prefill",
        "temperature",
        "building",
        "building_describe",
        "building_extras",
        "thermal",
        "zones",
        "dhw",
        "weather_sensitivity",
        "setup_overview",
    ):
        # env_drift.py runs this on the reference tree too, which may lack a page.
        if not hasattr(initial, f"async_step_{step}"):
            continue
        result = asyncio.run(getattr(initial, f"async_step_{step}")())
        if step == "quick_setup" and result.get("step_id") == "device_prefill":
            # The quick path opens on the device page; left empty, its questions follow.
            result = asyncio.run(initial.async_step_device_prefill({}))
        if result.get("type") == "menu":
            initial_pages[step] = {
                "menu": [[k, v] for k, v in result["menu_options"].items()]
            }
        else:
            initial_pages[step] = schema_fingerprint(result.get("data_schema"))
    pages["_initial"] = initial_pages

    # The menu tree is structure the schemas cannot see: which page sits on
    # which menu, and in what order. Recorded as ordered pairs,
    # because ``sort_keys`` would alphabetise a dict and silently drop the
    # order users actually see.
    menus = {}

    for step in (
        "init",
        *(n.step for n in config_flow._MENU_NODES if isinstance(n, settings_index.Menu)),
    ):
        result = asyncio.run(getattr(flow, f"async_step_{step}")())
        menus[step] = [[k, v] for k, v in result["menu_options"].items()]
    pages["_menu"] = menus

    # The stored-value arm (#547). Everything above renders an entry with NO
    # options, so the two-armed helpers (``_entity``/``_entity_default``) only
    # ever take their empty branch and every entity marker records
    # ``"default": null``. A byte-identical fixture therefore proved nothing
    # about the arm a configured install actually sees, while reading as
    # though it proved everything: mutating that arm on eleven of the twelve
    # pages carrying it left this fixture, ``config_flow_steps.py`` and
    # ``entities.py`` all green.
    #
    # The seed is DERIVED from the render and iterated to a fixed point, never
    # written down. A hand-kept list would quietly stop covering a field that
    # was renamed or added -- the exact failure mode this block exists to
    # close -- whereas a derived one moves with the schema and shows the move
    # here, in ``_seed``.
    #
    # The rule: every field an option page presents whose validator is an
    # entity picker gets a synthetic entity id, and every boolean field gets
    # ``True``. Those two are the field kinds whose value can be derived from
    # the schema alone without inventing semantics. A number's or a select's
    # stored value cannot: there is no value derivable from the spec alone, and
    # one picked merely to satisfy a selector spec is not a configuration.
    #
    # An earlier version of this comment also claimed that choosing a number or
    # select decides which fields the page then renders. That was MEASURED
    # FALSE by #553's review: all 16 selects exercised with real option values
    # and all 75 numbers at min and max change which fields render in exactly
    # zero cases. For example, ``mixing_valve_mode`` leaves ``building`` at 10
    # fields under all four modes, and the DHW window grammar is a TextSelector
    # affecting validation, not rendering. The decision to leave them unseeded stands on
    # the two grounds above; the third was a precondition with no control.
    #
    # Iterating is what reaches the gated blocks, and it is not theoretical.
    # The booleans found in the first round turn on features whose own entity
    # fields only exist once they are on. The second round is where
    # ``external_heat_entity`` (#542's key, on the page that owns it) first
    # appears at all.
    seed: dict[str, object] = {}
    schemas = {}
    for _ in range(_SEED_ROUNDS):
        seeded = Flow(
            FakeEntry(
                data={"tibber_token": "x", "weather_entity": "weather.home"},
                options=dict(seed),
            )
        )
        seeded.hass = FakeHass()
        schemas = {
            step: asyncio.run(getattr(seeded, f"async_step_{step}")()).get(
                "data_schema"
            )
            for step in option_steps
        }
        grown = {}
        for schema in schemas.values():
            # Flattened, so grouping a page into sections cannot quietly stop
            # seeding the fields inside it -- which would leave ``_seeded``
            # present but rendering the empty arm #547 added it to reach.
            for key, value in _presented_fields(schema):
                name = str(key)
                if name in seed:
                    continue
                # ``bool`` itself, not only the selector: the wood-furnace
                # toggle is declared as the bare builtin, and it is the gate
                # the paragraph above turns on.
                if type(value).__name__ == "EntitySelector":
                    grown[name] = f"sensor.seed_{name}"
                elif value is bool or type(value).__name__ == "BooleanSelector":
                    grown[name] = True
        if not grown:
            break
        seed.update(grown)
    else:
        # Not a soft failure: a seed that never settles means each round
        # reveals fields the last did not, and the fixture below would record
        # whichever round the budget happened to stop on.
        raise AssertionError(
            f"the seeded config-flow render did not converge in "
            f"{_SEED_ROUNDS} rounds ({len(seed)} keys seeded)"
        )
    pages["_seed"] = dict(sorted(seed.items()))
    pages["_seeded"] = {step: schema_fingerprint(s) for step, s in schemas.items()}
    return pages


def record_all(only: str | None = None) -> None:
    """Record fixtures; ``only`` filters by substring, exactly like checking.

    The filter is honoured here for a reason with a scar attached: five
    fixtures are machine-sensitive (scipy finds a different local optimum
    per environment) and must NEVER be re-recorded casually. A --record
    that silently ignored --only rewrote all of them in one keystroke.
    """
    GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
    recorded = 0
    for name, spec in SCENARIOS.items():
        if only and only not in name:
            continue
        payload = capture(name, spec)
        path = GOLDEN_DIR / f"{name}.json"
        path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
        print(f"  recorded {name} ({path.stat().st_size // 1024} KB)")
        recorded += 1
    for name, config in coordinator_scenarios().items():
        if only and only not in name:
            continue
        payload = capture_coordinator(config)
        path = GOLDEN_DIR / f"{name}.json"
        path.write_text(json.dumps(payload, indent=1, sort_keys=True) + "\n")
        print(f"  recorded {name} ({path.stat().st_size // 1024} KB)")
        recorded += 1
    if not only or only in "config_flow":
        path = GOLDEN_DIR / "config_flow.json"
        path.write_text(
            json.dumps(capture_config_flow(), indent=1, sort_keys=True) + "\n"
        )
        print(f"  recorded config_flow ({path.stat().st_size // 1024} KB)")
        recorded += 1
    print(f"\nRecorded {recorded} golden fixture(s) in {GOLDEN_DIR}/")


# ---------------------------------------------------------------------------
# Checking
# ---------------------------------------------------------------------------


def describe_diff(name: str, key: str, expected, actual) -> str:
    """A diff a human can act on, not a wall of numbers."""
    if isinstance(expected, dict) and isinstance(actual, dict):
        # Recurse to the leaf that actually changed. Printing two whole
        # dictionaries names nothing and buries the one field that moved.
        sub = []
        for k in sorted(set(expected) | set(actual)):
            if k not in expected:
                sub.append(f"{key}.{k}: new")
            elif k not in actual:
                sub.append(f"{key}.{k}: removed")
            elif expected[k] != actual[k]:
                sub.append(describe_diff(name, f"{key}.{k}", expected[k], actual[k]))
        if not sub:
            return f"{key}: differs but no leaf found"
        head = "; ".join(sub[:3])
        return head + (f"; (+{len(sub) - 3} more)" if len(sub) > 3 else "")
    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            return f"{key}: length {len(expected)} -> {len(actual)}"
        bad = [
            i
            for i, (e, a) in enumerate(zip(expected, actual))
            if e != a
        ]
        first = bad[0]
        e, a = expected[first], actual[first]
        # A refactor bug very often shifts a series by one step; say so
        # explicitly, because it is otherwise easy to misread as noise.
        shifted = (
            len(expected) > 2
            and expected[:-1] == actual[1:]
            or expected[1:] == actual[:-1]
        )
        hint = "  (looks like a one-step shift)" if shifted else ""
        return (
            f"{key}: {len(bad)}/{len(expected)} values differ, "
            f"first at index {first}: {e} -> {a}{hint}"
        )
    return f"{key}: {expected!r} -> {actual!r}"


def check_all(only: str | None = None) -> int:
    if not GOLDEN_DIR.exists():
        print(
            f"No fixtures in {GOLDEN_DIR}/. Run with --record first.",
            file=sys.stderr,
        )
        return 1

    failures = 0
    checked = 0
    missing = []

    cases = [(name, ("plan", spec)) for name, spec in SCENARIOS.items()]
    cases += [
        (name, ("coordinator", config))
        for name, config in coordinator_scenarios().items()
    ]
    cases.append(("config_flow", ("config_flow", None)))

    for name, (kind, spec) in cases:
        if only and only not in name:
            continue
        path = GOLDEN_DIR / f"{name}.json"
        if not path.exists():
            missing.append(name)
            continue

        expected = json.loads(path.read_text())
        if kind == "plan":
            actual = capture(name, spec)
        elif kind == "coordinator":
            actual = capture_coordinator(spec)
        else:
            actual = capture_config_flow()
        checked += 1

        diffs = []
        for key in sorted(set(expected) | set(actual)):
            if key not in expected:
                diffs.append(f"{key}: new field")
            elif key not in actual:
                diffs.append(f"{key}: field removed")
            elif expected[key] != actual[key]:
                diffs.append(describe_diff(name, key, expected[key], actual[key]))

        if diffs:
            failures += 1
            print(f"  DIFF {name}")
            for d in diffs[:6]:
                print(f"         {d}")
            if len(diffs) > 6:
                print(f"         ... and {len(diffs) - 6} more fields")
        else:
            print(f"  ok   {name}")

    if missing:
        print(f"\n{len(missing)} scenario(s) have no fixture: {', '.join(missing)}")
        print("Run with --record to add them.")
        failures += len(missing)

    print()
    if failures:
        print(f"{failures} of {checked} GOLDEN SCENARIOS CHANGED")
        print(
            "\nRead the diffs before re-recording. A change here is either a bug\n"
            "or a deliberate behaviour change that should be justified in the\n"
            "commit message; `--record` is meant to be a decision, not a reflex."
        )
        return 1
    print(f"ALL {checked} GOLDEN SCENARIOS UNCHANGED")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--record",
        action="store_true",
        help="re-record the fixtures from current behaviour",
    )
    parser.add_argument(
        "--only", help="only run scenarios whose name contains this substring"
    )
    args = parser.parse_args()

    print("=== Golden characterization ===\n")
    resolved = resolve_mode(os.environ, record=args.record, only=args.only)
    print(resolved.note + "\n")
    if resolved.error:
        print(resolved.error, file=sys.stderr)
        return 2
    if resolved.mode == "drift":
        return run_drift(resolved.ref)
    if args.record:
        record_all(args.only)
        return 0
    return check_all(args.only)


if __name__ == "__main__":
    sys.exit(main())
