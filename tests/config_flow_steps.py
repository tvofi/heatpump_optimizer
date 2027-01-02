"""The config flows, walked end to end with real validation (#194).

    PYTHONPATH=tests/hastub python tests/config_flow_steps.py
    PYTHONPATH=tests/hastub python tests/config_flow_steps.py --self-check

    What this catches that nothing else in the suite does (issue #194, tranche
    1): the nine-step initial flow had its screens fingerprinted by
``tests/golden.py`` and its first three steps probed one at a time by
``tests/entities.py`` (user, temperature, building_describe -- the token
verdict stubbed to "ok" wherever it mattered). However, no test ever submitted
an answer past the questionnaire: ``building_extras``, ``thermal``,
``zones``, ``dhw`` and ``weather_sensitivity`` were never submitted to
anywhere in the suite. No initial flow was ever walked to
``create_entry``, and the token verdict branches (``invalid_tibber_token``,
``cannot_connect``) were never asserted through the flow at all.  A step
whose handler stopped calling the next one, a validator that stopped
firing, the accumulated ``_data`` losing a page's answers on the way to
``create_entry`` -- all of it would have shipped green.

This driver walks both paths through the flow, questionnaire and expert,

    user -> user_sensors -> finish_setup (menu)
      -> device_prefill -> quick_setup -> finish_setup (menu)
      -> finish_now -> setup_overview -> create_entry
      -> temperature -> building (menu)
        -> building_describe -> building_extras -> dhw -> weather_sensitivity
        -> thermal -> zones -> dhw -> weather_sensitivity
      -> setup_overview -> create_entry

and one optional page off the second screen (#1067 W1067-POST1): with the
pre-fill offer switched on and a heat-pump device in the registry,

    user_sensors -> device_prefill -> finish_setup (menu)

asserting at every hop the next step_id and the data accumulated so far.
It then probes each step's INVALID inputs through the validation code that
really runs (``comfort_band.errors``, ``_power_errors``, the DHW window
grammar). It also drives the two credential behaviours end to end (the
duplicate-entry abort and the reauth round trip) through the fake Tibber
session seam the round-2 D10-B harness used. There, the REAL
``validate_tibber_token`` runs to its verdict against scripted HTTP
responses, so the branches pinned are the production ones, not a stub's.

Tranche 2 (this file's second half) drives the other two flows:

* the 29-page OPTIONS flow (``init``/``advanced`` menus,
  ``setup_overview``, ``entities``, ``comfort``, ``hot_water``,
  ``building``, ``thermal_model``, ``tuning``, ``heat_curve``,
  ``building_preset``, ``grid``, ``solar_pv``, ``away``, ``learning``).
  Every page is submitted through the handler that really runs, and its save
  is persisted through ``async_update_entry`` (``AFTER_SAVE_MENU``, the
  stay-in-the-dialog default) or merged into one ``create_entry``
  (``AFTER_SAVE_CLOSE``). The after-save return is routed to the menu the
  page came from, with every per-page validation error and the
  clearing-an-entity-selector-None write-backs -- including that the
  entities page nulls only its own roster (the PV/away/external-heat
  wipe this handler once shipped).
* the RECONFIGURE flow end to end through the real
  ``validate_tibber_token``: ``tests/entities.py`` drives it with the
  verdict stubbed to accept-anything, so the refused-token and
  unreachable branches, and the whole round trip against scripted HTTP,
  had never run.

``--self-check`` is the mutation-proof mode (tests/README.md). It breaks the
duplicate guard, the token probe, the options grid month validation, the
reconfigure guard's own-identity exemption and the grid page's peak-hours
grammar in-memory, one at a time. The run fails unless the checks that are
supposed to catch each breakage really fail.  Normal mode must
pass on an unmodified tree; the self-check must fail on the broken one.

Expected (tolerance 0): every RESULT line reads full coverage --
``flow_checks_covered=<checks>`` with no failures, every step
``happy=P/P error_branches=P/P``, ``options_steps_covered=25/25``,
``reauth_round_trips=1``, ``reconfigure_round_trips=1``,
``duplicate_aborts=1``.  Baseline measured: 87645f8, re-verified
identical at 6d83f0b (tranche 1; ``config_flow.py`` byte-identical
between the two), extended at 9ab836e (tranche 2, the merge base, whose
``config_flow.py`` carries the #307 reconfigure flow), MacBookAir10,1;
every number here is a count, immune to box load.
"""
from __future__ import annotations

import os

# The thread pin, before anything that could import numpy. Copied from
# tests/stress.py; without it a threaded BLAS inflates process CPU time by
# the thread factor, and the audit harness contract measures that ratio.
for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import ast  # noqa: E402
import asyncio  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
from functools import partial  # noqa: E402
from unittest.mock import patch  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "custom_components",
    ),
)

import numpy as np  # noqa: E402
import voluptuous as vol  # noqa: E402

from harness import FakeEntry, FakeHass, FakeState, Results, TRANSLATED_LANGS  # noqa: E402

# The capture itself, imported rather than re-implemented: a fingerprint
# copied into this file would pin this file's opinion of the golden, not the
# golden (#516, and ``tests/README.md`` on tests that re-implement).
from golden import (  # noqa: E402
    _nested_schema,
    _presented_fields,
    nest_flat,
    schema_fingerprint,
)

from heatpump_optimizer import config_flow, const, quick_setup, room_source, setting_ranges, setting_rules, settings_index, setup_slots, topology  # noqa: E402
from heatpump_optimizer.dhw_schedule import day_overrides_enabled  # noqa: E402
from heatpump_optimizer.freq_control import (  # noqa: E402
    FREQ_MODE_CONTROL,
    FREQ_MODE_OBSERVE,
)
from heatpump_optimizer.presets import (  # noqa: E402
    EMITTER_FLOOR,
    EMITTER_RADIATORS,
    ERA_1980_2005,
    FOUNDATION_NONE,
    STRUCTURE_TIMBER_SLAB,
)
from homeassistant.data_entry_flow import AbortFlow, section  # noqa: E402
from homeassistant.helpers import selector  # noqa: E402

import nightly_ha as _nightly  # noqa: E402

R = Results("Initial config flow, walked end to end")

# The first-screen answers both walks start from. The three `FIRST_SCREEN` answers (two required plus optional identity-bearing field), so the duplicate section has a real
# plant identity to collide on.
FIRST_SCREEN = {
    "name": "Heat Pump Optimizer",
    const.CONF_TIBBER_TOKEN: "tok-a",
    const.CONF_WEATHER_ENTITY: "weather.home",
}
USER_SENSORS = {
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_a",
}
FULL_FIRST_SCREEN = {**FIRST_SCREEN, **USER_SENSORS}

# Valid answers for every form step, at the defaults the forms themselves
# pre-fill. One dict per step so a probe can override a single field and
# still submit an otherwise-valid page.
TEMPERATURE_ANSWERS = {
    const.CONF_TARGET_TEMP: 21.0,
    const.CONF_MIN_TEMP: 19.0,
    const.CONF_MAX_TEMP: 23.0,
    const.CONF_COMFORT_TEMP_DAY: 21.0,
    const.CONF_COMFORT_TEMP_NIGHT: 19.5,
    const.CONF_DAY_START_HOUR: 7,
    const.CONF_DAY_END_HOUR: 22,
}
QUESTIONNAIRE_ANSWERS = {
    const.CONF_BUILDING_STRUCTURE: STRUCTURE_TIMBER_SLAB,
    const.CONF_BUILDING_ERA: ERA_1980_2005,
    const.CONF_BUILDING_FOUNDATION: FOUNDATION_NONE,
    const.CONF_HEATED_AREA: 140.0,
    const.CONF_UPPER_EMITTER: EMITTER_RADIATORS,
    const.CONF_LOWER_EMITTER: EMITTER_FLOOR,
}
EXTRAS_ANSWERS = {
    const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5,
    const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
    const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
}
THERMAL_ANSWERS = {
    const.CONF_HOUSE_THERMAL_MASS: 10.0,
    const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.15,
    const.CONF_SLAB_THERMAL_MASS: 5.0,
    const.CONF_SLAB_HEAT_TRANSFER: 0.8,
    const.CONF_HEAT_PUMP_COP_NOMINAL: 3.5,
    const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
    const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
    const.CONF_OPTIMIZATION_INTERVAL: 30,
    const.CONF_PRICE_WEIGHT: 1.0,
    const.CONF_COMFORT_WEIGHT: 5.0,
}
ZONES_ANSWERS = {
    const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0,
    const.CONF_LOWER_FLOOR_THERMAL_MASS: 3.0,
    const.CONF_INTER_ZONE_TRANSFER: 0.1,
}
# The legionella pair is deliberately a warning case: 60 °C cycle over a
# 52 °C charge limit is legitimate and must PROCEED, with the warning in
# the log. That is a real branch of the dhw handler, counted in the
# ledger like the errors beside it.
DHW_SCREEN_ANSWERS = {
    const.CONF_DHW_TANK_VOLUME: 200.0,
    const.CONF_DHW_SETPOINT: 52.0,
    const.CONF_DHW_MIN_TEMP: 42.0,
    const.CONF_DHW_DAILY_CONSUMPTION: 200.0,
    const.CONF_DHW_COOLING_RATE: 0.2,
    const.CONF_DHW_SCHEDULE_ENABLED: True,
    const.CONF_DHW_WINDOWS: "weekdays 06:00-08:30",
    const.CONF_DHW_IDLE_MIN_TEMP: 20.0,
    const.CONF_DHW_LEGIONELLA_ENABLED: True,
    const.CONF_DHW_LEGIONELLA_TEMP: 60.0,
    const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 14,
}
HOT_WATER_PAGE_ANSWERS = {
    k: v
    for k, v in DHW_SCREEN_ANSWERS.items()
    if k
    in (
        const.CONF_DHW_SCHEDULE_ENABLED,
        const.CONF_DHW_WINDOWS,
        const.CONF_DHW_MIN_TEMP,
        const.CONF_DHW_IDLE_MIN_TEMP,
        const.CONF_DHW_SETPOINT,
        const.CONF_DHW_LEGIONELLA_ENABLED,
        const.CONF_DHW_LEGIONELLA_TEMP,
        const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS,
    )
}
HOT_WATER_TANK_ANSWERS = {
    k: v
    for k, v in DHW_SCREEN_ANSWERS.items()
    if k
    in (
        const.CONF_DHW_TANK_VOLUME,
        const.CONF_DHW_DAILY_CONSUMPTION,
        const.CONF_DHW_COOLING_RATE,
    )
}
WEATHER_ANSWERS = {
    const.CONF_WIND_SENSITIVITY: 0.03,
    const.CONF_RAIN_HEAT_LOSS_MULTIPLIER: 1.15,
}

# Valid answers for the 29 options pages, at the shape each handler
# reads. One dict per page: a page probe overrides one field and submits
# an otherwise-valid page, the same discipline as the initial-flow walks.
COMFORT_PAGE_ANSWERS = {
    **TEMPERATURE_ANSWERS,
    const.CONF_MOLD_GUARD_ENABLED: True,
    const.CONF_THERMAL_BRIDGE_FRSI: 0.7,
    const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.living_humidity",
}
TUNING_ANSWERS = {
    const.CONF_PRICE_WEIGHT: 2.0,
    const.CONF_COMFORT_WEIGHT: 8.0,
    const.CONF_OPTIMIZATION_INTERVAL: 45,
    const.CONF_CYCLING_COST: 0.35,
    const.CONF_PRICE_RISK_LAMBDA: 0.4,
    const.CONF_CONFIDENCE_MARGINS_ENABLED: True,
    const.CONF_COMPRESSOR_REPLACEMENT_COST: 25000,
    const.CONF_COMPRESSOR_RATED_STARTS: 300000,
    const.CONF_WEAR_AUTOTUNE_ENABLED: True,
    const.CONF_PRICE_TILES_ENABLED: True,
}
# The peak-hours field is validated and consumed through ONE grammar. The
# options page checks it with ``is_valid_spec`` (in ``config_flow.py``), bound
# from ``.dhw_schedule`` and not from ``grid_fee``; that function is
# ``parse_windows`` succeeding, which is exactly the predicate the
# coordinator's ``_tariff_hours`` applies to the stored value. So the
# documented form "07:00-19:00" both saves and takes effect.
#
# #327 reported the opposite -- the page validating this field with the
# grid-fee RULES grammar, leaving every non-empty value unsavable or
# silently ignored. Driven end to end through ``async_step_grid`` and back
# through ``_tariff_hours``, that did not reproduce in either direction, at
# the reported 9ab836e or at main; the issue is closed as not-reproducing.
# The likely misread is the module import of ``grid_fee`` sitting three
# lines above the ``.dhw_schedule`` one.
#
# The agreement is now pinned rather than assumed. Neither check keyed on
# the answers below would notice the validator being repointed at the
# grid-fee grammar (``grid_fee.spec_problem``): this happy page carries the
# default empty spec, and the error probe uses "garbage", which no grammar accepts. The
# documented-form check in ``options_error_branches`` is the one that dies,
# and it is what #327's false report bought.
GRID_ANSWERS = {
    const.CONF_PEAK_TARIFF_ENABLED: True,
    const.CONF_PEAK_TARIFF_PRICE: 60.0,
    const.CONF_PEAK_TARIFF_COUNT: 3,
    const.CONF_PEAK_TARIFF_WINDOW: "60",
    const.CONF_PEAK_TARIFF_MONTHS: "nov-feb",
    const.CONF_PEAK_TARIFF_HOURS: "",
    const.CONF_PEAK_TARIFF_WEEKDAYS_ONLY: False,
    const.CONF_PEAK_TARIFF_OFFPEAK_FACTOR: 0.5,
    const.CONF_MAIN_FUSE_A: 16,
    const.CONF_MAIN_FUSE_PHASES: 3,
    const.CONF_FUSE_GUARD_ENABLED: True,
    const.CONF_PEAK_GUARD_ENABLED: True,
    const.CONF_PEAK_GUARD_MARGIN_KW: 1.0,
    const.CONF_GRID_FEE_MODE: config_flow.grid_fee.MODE_RULES,
    const.CONF_GRID_FEE_FIXED: 0.15,
    const.CONF_GRID_FEE_RULES: "06:00-08:00 = 0.5",
    const.CONF_CONTRACT_FIXED_PRICE: 0.9,
}
GRID_PEAK_ANSWERS = {
    k: v
    for k, v in GRID_ANSWERS.items()
    if k.startswith("peak_") or k == const.CONF_PEAK_TARIFF_ENABLED
}
GRID_CONNECTION_ANSWERS = {
    k: v
    for k, v in GRID_ANSWERS.items()
    if k.startswith("main_fuse") or k.startswith("fuse_guard") or k.startswith("peak_guard")
}
GRID_FEES_ANSWERS = {
    k: v
    for k, v in GRID_ANSWERS.items()
    if k.startswith("grid_fee") or k == const.CONF_CONTRACT_FIXED_PRICE
}
BUILDING_PAGE_ANSWERS = {
    const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_NONE,
    const.CONF_MIXING_VALVE_TARGET: 0.0,
    const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: config_flow.mixing_valve.WRITE_TARGET_INDOOR,
    const.CONF_BUFFER_TANK_VOLUME: 250.0,
    const.CONF_BUFFER_MAX_TEMP: 70.0,
    const.CONF_WOOD_FURNACE_ENABLED: False,
    const.CONF_WOOD_TANK_VOLUME: 600.0,
    const.CONF_DHW_WOOD_COIL_ENABLED: True,
}
SOLAR_ANSWERS = {
    const.CONF_PV_ENABLED: True,
    const.CONF_PV_PEAK_KW: 8.5,
    const.CONF_PV_EFFICIENCY: 0.9,
    const.CONF_PV_EXPORT_PRICE: 0.45,
    const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.export_price",
}
AWAY_ANSWERS = {
    const.CONF_AWAY_PRESENCE_ENTITY: "person.home",
    const.CONF_AWAY_TEMPERATURE: 17.0,
    const.CONF_AWAY_DHW_MIN_TEMP: 45.0,
}
LEARNING_ANSWERS = {
    const.CONF_STALENESS_ENABLED: True,
    const.CONF_STALENESS_SCALE: 2.0,
    const.CONF_COMFORT_LEARNING_ENABLED: True,
    const.CONF_SYSID_ENABLED: True,
    const.CONF_PRICE_PRIOR_ENABLED: True,
    const.CONF_OUTAGE_RECOVERY_ENABLED: True,
    const.CONF_OPEN_WINDOW_RELAX_ENABLED: True,
    const.CONF_IMMERSION_FEEDBACK_ENABLED: True,
    const.CONF_PRECIP_TYPE_ENABLED: True,
    const.CONF_SNOW_ROOF_FACTOR_ENABLED: True,
    const.CONF_CAPACITY_CURVE_ENABLED: True,
    const.CONF_SOLAR_APERTURE_LEARNING_ENABLED: True,
    const.CONF_INTERNAL_GAINS_LEARNING_ENABLED: True,
    const.CONF_CURVE_LEARNING_ENABLED: True,
}
HEAT_CURVE_ANSWERS = {
    const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
    const.CONF_ECL110_COMMAND_TOPIC: "ecl/cmd",
    const.CONF_ECL110_STATE_TOPIC: "ecl/state",
    const.CONF_ECL110_QOS: 1,
    const.CONF_ECL110_RETAIN: True,
    const.CONF_ECL110_DISPLACE_MIN: -10.0,
    const.CONF_ECL110_DISPLACE_MAX: 10.0,
    const.CONF_ECL110_PID_TIME_CONSTANT: 1.5,
}


# ---------------------------------------------------------------------------
# The Tibber session seam: the real validate_tibber_token, scripted HTTP.
# Same shape as tools/audit/round2/D10/B/harness.py at 757e164, so what this pins is
# the production verdict logic (401/403 vs errors payload vs connect
# failure), not a stub's.
# ---------------------------------------------------------------------------
class FakeResponse:
    def __init__(self, status, payload=None):
        self.status = status
        self._payload = payload

    async def json(self):
        return self._payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False


class FakeSession:
    """A script of responses, one consumed per POST.

    An entry that is an Exception is raised (connect failure); anything
    else is returned as (status, json payload). When the script runs out,
    the last entry repeats -- an ok-responder for the happy walks, so they
    never depend on how many polls a page does.
    """

    def __init__(self, script):
        self._script = list(script)
        self.posts = 0

    def post(self, *args, **kwargs):
        self.posts += 1
        index = min(self.posts - 1, len(self._script) - 1)
        entry = self._script[index]
        if isinstance(entry, Exception):
            raise entry
        status, payload = entry
        return FakeResponse(status, payload)


TIBBER_VIEWER_OK = (200, {"data": {"viewer": {"name": "Home"}}})


def install_session(module, session):
    """Point a production module's async_get_clientsession at the fake."""
    real = getattr(module, "async_get_clientsession")
    module.async_get_clientsession = lambda hass, verify_ssl=True: session
    return real


def fresh_flow(hass=None, data=None):
    """A new initial flow on a new hass, optionally pre-seeded with data."""
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass or FakeHass()
    if data:
        flow._data.update(data)
    return flow


async def submit(flow, step, answers):
    """Run one step with answers; an AbortFlow comes back as HA renders it.

    There is no flow manager in the stub, so the exception the real manager
    converts into an abort result is caught here instead -- exactly what
    tools/audit/round2/D10/B/harness.py (at 757e164) and tests/entities.py do.
    """
    try:
        return await getattr(flow, f"async_step_{step}")(dict(answers))
    except AbortFlow as err:
        return {"type": "abort", "reason": err.reason}


#: The price source's page, and the fields it asks for (#4424).
PRICE_PAGES = ("price_tibber", "price_sensor")
PRICE_FIELDS = (const.CONF_TIBBER_TOKEN, const.CONF_PRICE_ENTITY)


async def submit_user(flow, creds, step="user"):
    """The first page, then the price page it opens, each posting its own fields."""
    result = await submit(flow, step, {k: v for k, v in creds.items() if k not in PRICE_FIELDS})
    if result.get("step_id") not in PRICE_PAGES:
        return result
    shown = schema_keys(result)
    return await submit(flow, result["step_id"], {k: v for k, v in creds.items() if k in shown})


async def submit_first_screen(flow, creds, sensors=None):
    """Credentials screens, then optional sensors (#198)."""
    result = await submit_user(flow, creds)
    if shows(result, "user_sensors"):
        result = await submit(flow, "user_sensors", sensors if sensors is not None else USER_SENSORS)
    return result


async def submit_reconfigure(flow, answers):
    """Reconfigure through credentials and optional sensors."""
    creds = {k: answers[k] for k in answers if k in FIRST_SCREEN}
    sensors = {k: v for k, v in answers.items() if k not in FIRST_SCREEN}
    result = await submit_user(flow, creds, "reconfigure")
    if shows(result, "user_sensors"):
        result = await submit(flow, "user_sensors", sensors)
    return result


GOOD_TOKEN = TIBBER_VIEWER_OK


def use_good_token():
    """Tibber answers 200 from here on: the user has fixed the token."""
    install_session(config_flow, FakeSession([GOOD_TOKEN]))


# The tail a credentials-screen recovery walks, and an options page's save-and-close.
USER_FINISH = (("user_sensors", USER_SENSORS), ("setup_overview", {}))
SETUP_FINISH = (("setup_overview", {}),)
TOKEN_PAGE = {const.CONF_TIBBER_TOKEN: FIRST_SCREEN[const.CONF_TIBBER_TOKEN]}
DHW_FINISH = (("weather_sensitivity", WEATHER_ANSWERS), ("setup_overview", {}))
SAVE_CLOSE = {const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE}


async def recover(flow, step, fixed, rest=()):
    """The user fixes the cause of an error shown by ``flow`` and finishes THE SAME flow.

    ``fixed`` is resubmitted to ``step`` on the instance that rendered the error,
    then ``rest`` -- (step, answers) pairs -- is walked; the last result is returned.
    """
    result = await submit(flow, step, fixed)
    for next_step, answers in rest:
        result = await submit(flow, next_step, answers)
    check(
        "_recovery",
        "error",
        f"after its {step} error the same flow finishes",
        result.get("type") == "create_entry"
        or (result.get("type") == "abort" and result.get("reason") in Ledger._OK_ABORTS),
        str(result)[:160],
    )
    return result


async def recover_reconfigure(flow, answers):
    """``recover`` for a reconfigure flow refused on its token: that page, then the sensors."""
    creds = {k: v for k, v in answers.items() if k in FIRST_SCREEN}
    sensors = {k: v for k, v in answers.items() if k not in FIRST_SCREEN}
    own = {k: v for k, v in creds.items() if k == const.CONF_TIBBER_TOKEN}
    return await recover(flow, "price_tibber", own, (("user_sensors", sensors),))


# ---------------------------------------------------------------------------
# The coverage ledger: one row per step, happy checks and error branches.
# ---------------------------------------------------------------------------
class Ledger:
    _OK_ABORTS = ("reauth_successful", "reconfigure_successful")

    def __init__(self):
        self.rows = {}

    def install_tracker(self):
        """Record, per flow instance, every error form it renders and whether it finished.

        Installed once on the two production classes, so every flow the script
        builds registers -- the construction sites and async_get_options_flow alike.
        """
        ledger = self

        def rec(flow):
            kind = "options" if isinstance(flow, config_flow.HeatPumpOptimizerOptionsFlow) else "config"
            if kind == "config":
                if getattr(flow, "_reauth_entry", None) is not None:
                    kind = "reauth"
                elif getattr(flow, "_reconfigure_entry", None) is not None:
                    kind = "reconfigure"
            r = flow.__dict__.setdefault("_ledger_track", {"kind": "config", "errors": set(), "done": False})
            if kind != "config":
                r["kind"] = kind
            if flow not in ledger.flows:
                ledger.flows.append(flow)
            return r

        def wrap(cls):
            show, create, abort = cls.async_show_form, cls.async_create_entry, cls.async_abort

            def async_show_form(self, *a, **k):
                r = rec(self)
                for code in (k.get("errors") or {}).values():
                    r["errors"].add((k.get("step_id"), code))
                return show(self, *a, **k)

            def async_create_entry(self, *a, **k):
                rec(self)["done"] = True
                return create(self, *a, **k)

            def async_abort(self, *a, **k):
                reason = k.get("reason") if "reason" in k else (a[0] if a else None)
                r = rec(self)
                if reason in ledger._OK_ABORTS:
                    r["done"] = True
                return abort(self, *a, **k)

            cls.async_show_form, cls.async_create_entry, cls.async_abort = (
                async_show_form, async_create_entry, async_abort)

        self.flows = []
        wrap(config_flow.HeatPumpOptimizerConfigFlow)
        wrap(config_flow.HeatPumpOptimizerOptionsFlow)

    def error_triples(self):
        """(rendered, recovered): (kind, step, code) triples, recovered = some instance finished."""
        rendered, recovered = set(), set()
        for flow in self.flows:
            r = flow.__dict__["_ledger_track"]
            for step, code in r["errors"]:
                rendered.add((r["kind"], step, code))
                if r["done"]:
                    recovered.add((r["kind"], step, code))
        return rendered, recovered

    def record(self, step, kind, name, ok):
        row = self.rows.setdefault(
            step, {"happy": [], "error": [], "happy_ok": 0, "error_ok": 0}
        )
        row[kind].append(name)
        row[f"{kind}_ok"] += int(bool(ok))

    def print_result_lines(self):
        steps = {k: v for k, v in self.rows.items() if not k.startswith("_")}
        total_ok = sum(r["happy_ok"] + r["error_ok"] for r in steps.values())
        total = sum(len(r["happy"]) + len(r["error"]) for r in steps.values())
        print(f"RESULT flow_checks_covered={total_ok}/{total} checks")
        for step in (
            "user",
            "price_tibber",
            "price_sensor",
            "user_sensors",
            "finish_setup",
            "quick_setup",
            "finish_now",
            "temperature",
            "building",
            "building_describe",
            "building_extras",
            "thermal",
            "zones",
            "dhw",
            "weather_sensitivity",
            "setup_overview",
            "reauth_confirm",
        ):
            row = steps.get(step)
            row = self.rows.get(step, {"happy": [], "error": [], "happy_ok": 0, "error_ok": 0})
            happy = f"{row['happy_ok']}/{len(row['happy'])}"
            errors = f"{row['error_ok']}/{len(row['error'])}"
            print(f"RESULT step_{step} happy={happy} error_branches={errors}")
        # Tranche 2 (#194): the 25 options-flow steps. Each row is one
        # of HeatPumpOptimizerOptionsFlow's step methods; the opt_ prefix
        # keeps them apart from the initial-flow steps of the same name.
        options_steps = (
            "opt_init",
            "opt_advanced",
            "opt_setup_overview",
            "opt_entities",
            "opt_entities_metering",
            "opt_entities_pump",
            "opt_comfort",
            "opt_hot_water",
            "opt_hot_water_tank",
            "opt_hot_water_pumps",
            "opt_building",
            "opt_thermal_model",
            "opt_thermal_model_zones",
            "opt_tuning",
            "opt_heat_curve",
            "opt_building_preset",
            "opt_grid",
            "opt_grid_connection",
            "opt_grid_fees",
            "opt_solar_pv",
            "opt_away",
            "opt_learning",
            "opt_learning_features",
            "opt_modbus_prefill",
            "opt_quick_setup",
        )
        covered = 0
        for step in options_steps:
            row = self.rows.get(step, {"happy": [], "error": [], "happy_ok": 0, "error_ok": 0})
            happy = f"{row['happy_ok']}/{len(row['happy'])}"
            errors = f"{row['error_ok']}/{len(row['error'])}"
            print(f"RESULT step_{step} happy={happy} error_branches={errors}")
            if row["happy"]:
                covered += 1
        print(f"RESULT options_steps_covered={covered}/{len(options_steps)} pages")
        row = self.rows.get("reconfigure", {"happy": [], "error": [], "happy_ok": 0, "error_ok": 0})
        print(
            f"RESULT step_reconfigure happy={row['happy_ok']}/{len(row['happy'])} "
            f"error_branches={row['error_ok']}/{len(row['error'])}"
        )
        print(f"RESULT reauth_round_trips={self.rows.get('_reauth', 0)}")
        print(f"RESULT reconfigure_round_trips={self.rows.get('_reconfigure', 0)}")
        print(f"RESULT options_close_round_trips={self.rows.get('_options_close', 0)}")
        print(f"RESULT duplicate_aborts={self.rows.get('_dup', 0)}")


LEDGER = Ledger()


def check(step, kind, name, condition, detail=""):
    """One ledgered check: recorded per step, and pass/fail for the suite."""
    LEDGER.record(step, kind, name, condition)
    return R.check(name, condition, detail)


def shows(result, step_id):
    """The result is a form for this step (or a menu, for menu steps)."""
    if result.get("type") == "menu":
        return result.get("step_id") == step_id
    return result.get("type") == "form" and result.get("step_id") == step_id


FINISH_SETUP_OPTIONS = ("quick_setup", "temperature", "finish_now")


def offers_finish_setup(result):
    """Second-screen submit opened the continue-or-finish menu (UX E2)."""
    return (
        shows_menu(result, "finish_setup")
        and tuple(result.get("menu_options", {})) == FINISH_SETUP_OPTIONS
    )


def overview_summary(flow):
    """Production overview text for this flow's collected answers (UX E3)."""
    return topology.render_text_summary(topology.describe_setup(flow._data))


def shows_config_overview(result, flow):
    """The result is the config-flow setup overview of this flow's data."""
    return (
        shows(result, "setup_overview")
        and result.get("description_placeholders", {}).get("setup_summary")
        == overview_summary(flow)
    )


def shows_menu(result, step_id):
    """The result is an options-flow menu for this step."""
    return result.get("type") == "menu" and result.get("step_id") == step_id


# ---------------------------------------------------------------------------
# user: the credential screen. Token verdicts through the real validate.
# ---------------------------------------------------------------------------
async def user_error_branches():
    R.section("user: refused and unreachable tokens, required fields")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))

    # invalid_auth: Tibber answers 401. The user must be told the TOKEN is
    # wrong, on the same screen, with nothing stored.
    refused = fresh_flow()
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession(
        [(401, None)]
    )
    result = await submit_user(refused, FIRST_SCREEN)
    check(
        "user",
        "error",
        "a 401 re-shows the Tibber page with invalid_tibber_token",
        shows(result, "price_tibber")
        and result.get("errors", {}).get(const.CONF_TIBBER_TOKEN)
        == "invalid_tibber_token",
        str(result.get("errors")),
    )
    check(
        "user",
        "error",
        "a refused token stores nothing",
        not refused._data,
        str(sorted(refused._data)),
    )
    use_good_token()
    await recover(refused, "price_tibber", TOKEN_PAGE, USER_FINISH)

    # cannot_connect: the POST raises. A network failure must NOT call the
    # token invalid -- that message sends the user to retype a correct
    # token and fixes nothing.
    unreachable = fresh_flow()
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession(
        [OSError("router rebooting")]
    )
    result = await submit_user(unreachable, FIRST_SCREEN)
    check(
        "user",
        "error",
        "a connect failure shows cannot_connect, not invalid_tibber_token",
        shows(result, "price_tibber")
        and result.get("errors", {}).get(const.CONF_TIBBER_TOKEN)
        == "cannot_connect",
        str(result.get("errors")),
    )
    use_good_token()
    await recover(unreachable, "price_tibber", TOKEN_PAGE, USER_FINISH)

    # The fourth status class (#304): neither 200 nor 401/403. A server
    # fault is the API failing, not the token being wrong, so it belongs
    # with the transient failures -- calling it invalid_tibber_token would
    # send the user off to replace a token that works.
    server_fault = fresh_flow()
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession(
        [(500, None)]
    )
    result = await submit_user(server_fault, FIRST_SCREEN)
    check(
        "user",
        "error",
        "an HTTP 500 is cannot_connect, not invalid_tibber_token",
        shows(result, "price_tibber")
        and result.get("errors", {}).get(const.CONF_TIBBER_TOKEN) == "cannot_connect",
        str(result.get("errors")),
    )
    check(
        "user",
        "error",
        "a server fault stores nothing",
        not server_fault._data,
        str(sorted(server_fault._data)),
    )
    use_good_token()
    await recover(server_fault, "price_tibber", TOKEN_PAGE, USER_FINISH)

    # The errors payload Tibber answers a bad token with, on HTTP 200.
    errors_payload = fresh_flow()
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession(
        [(200, {"errors": [{"message": "bad token"}]})]
    )
    result = await submit_user(errors_payload, FIRST_SCREEN)
    check(
        "user",
        "error",
        "an errors payload on HTTP 200 is an invalid token too",
        shows(result, "price_tibber")
        and result.get("errors", {}).get(const.CONF_TIBBER_TOKEN)
        == "invalid_tibber_token",
        str(result.get("errors")),
    )
    use_good_token()
    await recover(errors_payload, "price_tibber", TOKEN_PAGE, USER_FINISH)

    # Weather is Required on the first page; the price source's own field is
    # Required on the next one, and only the field of the chosen source shows
    # there on a fresh setup (#4424, D4-k2-A4).
    form = await fresh_flow().async_step_user(None)
    try:
        form["data_schema"]({"name": "x", "weather_entity": "weather.home"})
        token_schema_rejected = False
    except vol.Invalid:
        token_schema_rejected = True
    try:
        form["data_schema"]({"name": "x"})
        weather_rejected = False
    except vol.Invalid:
        weather_rejected = True
    check(
        "user",
        "error",
        "the first-screen schema requires the weather entity, not the token",
        (not token_schema_rejected) and weather_rejected,
        f"token={token_schema_rejected} weather={weather_rejected}",
    )
    missing_token_flow = fresh_flow()
    missing_token = await submit_user(
        missing_token_flow,
        {"name": "x", "weather_entity": "weather.home"},
    )
    check(
        "user",
        "error",
        "Tibber without a token is tibber_token_required",
        shows(missing_token, "price_tibber")
        and missing_token.get("errors", {}).get(const.CONF_TIBBER_TOKEN)
        == "tibber_token_required",
        str(missing_token.get("errors")),
    )
    use_good_token()
    await recover(missing_token_flow, "price_tibber", TOKEN_PAGE, USER_FINISH)
    missing_entity_flow = fresh_flow()
    missing_entity = await submit_user(
        missing_entity_flow,
        {
            "name": "x",
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        },
    )
    check(
        "user",
        "error",
        "an entity source without a price sensor is price_entity_required",
        shows(missing_entity, "price_sensor")
        and missing_entity.get("errors", {}).get(const.CONF_PRICE_ENTITY)
        == "price_entity_required",
        str(missing_entity.get("errors")),
    )
    await recover(
        missing_entity_flow, "price_sensor", {const.CONF_PRICE_ENTITY: "sensor.nordpool"}, USER_FINISH
    )
    entity_ok = await submit_user(
        fresh_flow(price_hass()),
        {
            "name": "x",
            const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: "sensor.nordpool",
        },
    )
    check(
        "user",
        "happy",
        "an entity price source proceeds without a Tibber token",
        entity_ok.get("type") == "form"
        and entity_ok.get("step_id") == "user_sensors",
        f"type={entity_ok.get('type')} step={entity_ok.get('step_id')}",
    )

    config_flow.async_get_clientsession = real


# ---------------------------------------------------------------------------
# duplicate: same plant twice aborts, a second pump proceeds (null control).
# ---------------------------------------------------------------------------
async def duplicate_and_null_control():
    R.section("user: the same plant twice, a second pump once")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    hass = FakeHass()

    first = fresh_flow(hass)
    result = await submit_first_screen(first, FIRST_SCREEN)
    check(
        "user",
        "happy",
        "a valid first screen offers finish-setup-now",
        offers_finish_setup(result),
        str(result)[:120],
    )
    check(
        "user",
        "happy",
        "and carries the plant identity as the flow's unique id",
        bool(first.unique_id),
        repr(first.unique_id),
    )

    # What the flow manager does when that flow finishes: an entry holding
    # the flow's unique id.
    hass.config_entries.entries.append(
        FakeEntry(data=dict(FULL_FIRST_SCREEN), entry_id="first", unique_id=first.unique_id)
    )
    duplicate = await submit_first_screen(fresh_flow(hass), FIRST_SCREEN)
    dup_aborted = duplicate == {"type": "abort", "reason": "already_configured"}
    check(
        "user",
        "error",
        "the same answers a second time abort as already_configured",
        dup_aborted,
        str(duplicate)[:120],
    )

    # Null control: one different entity slot is a different plant -- a
    # second heat pump must go through.
    distinct = await submit_first_screen(
        fresh_flow(hass),
        FIRST_SCREEN,
        {**USER_SENSORS, const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_b"},
    )
    check(
        "user",
        "happy",
        "a second heat pump on the same account proceeds (null control)",
        offers_finish_setup(distinct),
        str(distinct)[:120],
    )

    LEDGER.rows["_dup"] = int(dup_aborted)

    # Nightly A8 (2026-09-12, run 34680074952) posted the stored flat
    # identity onto the grouped user_sensors schema. Real HA validates
    # async_configure before the step; vol.Invalid became InvalidData
    # "not a valid option at indoor_temp_entity" and already_configured
    # never ran. The nest is the payload the form actually accepts.
    a8_flat = {
        const.CONF_WEATHER_ENTITY: FIRST_SCREEN[const.CONF_WEATHER_ENTITY],
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
        const.CONF_HEAT_PUMP_SWITCH_ENTITY: USER_SENSORS[
            const.CONF_HEAT_PUMP_SWITCH_ENTITY
        ],
    }
    sensors_schema = vol.Schema(config_flow._user_sensors_sections(hass))
    flat_invalid = False
    try:
        sensors_schema(a8_flat)
    except (vol.Invalid, vol.MultipleInvalid):
        flat_invalid = True
    nested = _nightly.nest_user_sensors_input(
        a8_flat, config_flow._USER_SENSORS_GROUPS
    )
    nested_ok = True
    try:
        sensors_schema(nested)
    except (vol.Invalid, vol.MultipleInvalid):
        nested_ok = False
    lifted = config_flow._flatten_section_input(nested)
    check(
        "user",
        "error",
        "a flat identity payload is invalid on the grouped setup schema, the nested one is valid",
        flat_invalid
        and nested_ok
        and const.CONF_WEATHER_ENTITY not in nested
        and nested.get("temperatures", {}).get(const.CONF_INDOOR_TEMP_ENTITY)
        == "sensor.indoor"
        and lifted.get(const.CONF_INDOOR_TEMP_ENTITY) == "sensor.indoor"
        and lifted.get(const.CONF_HEAT_PUMP_SWITCH_ENTITY)
        == USER_SENSORS[const.CONF_HEAT_PUMP_SWITCH_ENTITY],
        f"flat_invalid={flat_invalid} nested_ok={nested_ok} nested={nested!r} "
        f"lifted={lifted!r}",
    )
    nested_hass = FakeHass()
    nested_first = fresh_flow(nested_hass)
    nested_result = await submit_first_screen(
        nested_first,
        FIRST_SCREEN,
        _nightly.nest_user_sensors_input(USER_SENSORS, config_flow._USER_SENSORS_GROUPS),
    )
    check(
        "user",
        "happy",
        "a nested user_sensors submit still identifies the plant",
        offers_finish_setup(nested_result)
        and nested_first.unique_id == first.unique_id,
        f"nested_uid={nested_first.unique_id!r} first_uid={first.unique_id!r} "
        f"result={nested_result}",
    )

    config_flow.async_get_clientsession = real


# ---------------------------------------------------------------------------
# The questionnaire walk: building_describe -> building_extras.
# ---------------------------------------------------------------------------
async def walk_questionnaire():
    R.section("walk 1 (questionnaire): user through create_entry")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    flow = fresh_flow()

    result = await submit_first_screen(flow, FIRST_SCREEN)
    check(
        "finish_setup",
        "happy",
        "the accepted first screen offers finish-setup-now",
        offers_finish_setup(result)
        and flow._data.get(const.CONF_TIBBER_TOKEN) == "tok-a"
        and flow._data.get(const.CONF_WEATHER_ENTITY) == "weather.home",
        str(result.get("step_id")),
    )
    result = await flow.async_step_temperature(None)
    check(
        "temperature",
        "happy",
        "continuing setup lands on temperature",
        shows(result, "temperature"),
        str(result.get("step_id")),
    )

    result = await submit(flow, "temperature", TEMPERATURE_ANSWERS)
    check(
        "building",
        "happy",
        "a valid comfort band opens the building menu",
        result.get("type") == "menu"
        and result.get("step_id") == "building"
        and set(result.get("menu_options", {})) == {"building_describe", "thermal"},
        str(result)[:120],
    )
    check(
        "temperature",
        "happy",
        "the band answers are accumulated",
        flow._data.get(const.CONF_TARGET_TEMP) == 21.0
        and flow._data.get(const.CONF_DAY_START_HOUR) == 7,
        str({k: flow._data.get(k) for k in TEMPERATURE_ANSWERS}),
    )

    result = await submit(flow, "building_describe", QUESTIONNAIRE_ANSWERS)
    check(
        "building_describe",
        "happy",
        "the questionnaire proceeds to the heat pump extras",
        shows(result, "building_extras"),
        str(result.get("step_id")),
    )
    derived_present = [
        key
        for key in (
            const.CONF_HOUSE_THERMAL_MASS,
            const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT,
            const.CONF_SLAB_THERMAL_MASS,
            const.CONF_SLAB_HEAT_TRANSFER,
        )
        if key in flow._data
    ]
    check(
        "building_describe",
        "happy",
        "the answers are stored and the physics derived from them",
        flow._data.get(const.CONF_BUILDING_PRESET_ENABLED) is True
        and len(derived_present) == 4,
        f"derived {derived_present}",
    )
    check(
        "building_describe",
        "happy",
        "a fresh questionnaire derives a single-zone model (no zone keys)",
        const.CONF_UPPER_FLOOR_THERMAL_MASS not in flow._data
        and const.CONF_LOWER_FLOOR_THERMAL_MASS not in flow._data,
        str(
            [
                k
                for k in (const.CONF_UPPER_FLOOR_THERMAL_MASS, const.CONF_LOWER_FLOOR_THERMAL_MASS)
                if k in flow._data
            ]
        ),
    )

    result = await submit(flow, "building_extras", EXTRAS_ANSWERS)
    check(
        "building_extras",
        "happy",
        "the nameplate numbers proceed to hot water",
        shows(result, "dhw"),
        str(result.get("step_id")),
    )

    # The dhw step's three errors and one warning, each on its own flow
    # seeded exactly as the walk had it, each still standing on dhw.
    seeded = lambda: fresh_flow(data={**FULL_FIRST_SCREEN, **TEMPERATURE_ANSWERS, **QUESTIONNAIRE_ANSWERS, **EXTRAS_ANSWERS, **derived_into(flow)})  # noqa: E731

    bad_spec_flow = seeded()
    bad_spec = await submit(bad_spec_flow, "dhw", {**DHW_SCREEN_ANSWERS, const.CONF_DHW_WINDOWS: "garbage"})
    check(
        "dhw",
        "error",
        "an unparseable window spec is invalid_dhw_windows",
        shows(bad_spec, "dhw")
        and bad_spec.get("errors", {}).get(const.CONF_DHW_WINDOWS)
        == "invalid_dhw_windows",
        str(bad_spec.get("errors")),
    )
    await recover(bad_spec_flow, "dhw", DHW_SCREEN_ANSWERS, DHW_FINISH)
    too_short_flow = seeded()
    too_short = await submit(
        too_short_flow, "dhw", {**DHW_SCREEN_ANSWERS, const.CONF_DHW_WINDOWS: "06:05-06:10"}
    )
    check(
        "dhw",
        "error",
        "a window shorter than one planning step is dhw_window_too_short",
        shows(too_short, "dhw")
        and too_short.get("errors", {}).get(const.CONF_DHW_WINDOWS)
        == "dhw_window_too_short",
        str(too_short.get("errors")),
    )
    await recover(too_short_flow, "dhw", DHW_SCREEN_ANSWERS, DHW_FINISH)
    too_close_flow = seeded()
    too_close = await submit(
        too_close_flow,
        "dhw",
        {**HOT_WATER_PAGE_ANSWERS, const.CONF_DHW_SETPOINT: 48.0, const.CONF_DHW_MIN_TEMP: 46.0},
    )
    check(
        "dhw",
        "error",
        "a minimum with no deadband below the setpoint is dhw_min_too_close",
        shows(too_close, "dhw")
        and too_close.get("errors", {}).get(const.CONF_DHW_MIN_TEMP)
        == "dhw_min_too_close",
        str(too_close.get("errors")),
    )
    await recover(too_close_flow, "dhw", DHW_SCREEN_ANSWERS, DHW_FINISH)

    # The legionella pair is a WARNING: 60 over 52 proceeds, and says so.
    warnings: list[str] = []

    class Capture(logging.Handler):
        def emit(self, record):
            warnings.append(record.getMessage().lower())

    logger = logging.getLogger("heatpump_optimizer.config_flow")
    logger.addHandler(Capture())
    try:
        result = await submit(flow, "dhw", DHW_SCREEN_ANSWERS)
    finally:
        logger.removeHandler(Capture())
    check(
        "dhw",
        "happy",
        "a valid hot-water page proceeds to weather sensitivity",
        shows(result, "weather_sensitivity"),
        str(result.get("step_id")),
    )
    check(
        "dhw",
        "error",
        "a legionella cycle above the charge limit proceeds with a warning",
        any("legionella" in w for w in warnings) and flow._data.get(const.CONF_DHW_SETPOINT) == 52.0,
        str(warnings[:1]),
    )

    result = await submit(flow, "weather_sensitivity", WEATHER_ANSWERS)
    check(
        "weather_sensitivity",
        "happy",
        "the last questionnaire page shows the setup overview",
        shows_config_overview(result, flow),
        f"{result.get('type')} {result.get('step_id')!r}",
    )
    if not hasattr(flow, "async_step_setup_overview"):
        check(
            "setup_overview",
            "happy",
            "confirming the questionnaire overview creates the entry",
            False,
            "async_step_setup_overview missing",
        )
        check(
            "setup_overview",
            "happy",
            "the entry carries one answer from every page it walked",
            False,
            "async_step_setup_overview missing",
        )
        config_flow.async_get_clientsession = real
        return
    result = await submit(flow, "setup_overview", {})
    entry_data = {**result.get("data", {}), **result.get("options", {})}
    from_every_page = [
        key
        for key in (
            const.CONF_TIBBER_TOKEN,
            const.CONF_TARGET_TEMP,
            const.CONF_BUILDING_ERA,
            const.CONF_HOUSE_THERMAL_MASS,
            const.CONF_HEAT_PUMP_COP_NOMINAL,
            const.CONF_DHW_TANK_VOLUME,
            const.CONF_WIND_SENSITIVITY,
        )
        if key not in entry_data
    ]
    check(
        "setup_overview",
        "happy",
        "confirming the questionnaire overview creates the entry",
        result.get("type") == "create_entry"
        and result.get("title") == "Heat Pump Optimizer",
        f"{result.get('type')} {result.get('title')!r}",
    )
    check(
        "setup_overview",
        "happy",
        "the entry carries one answer from every page it walked",
        result.get("type") == "create_entry" and not from_every_page,
        f"missing {from_every_page}",
    )

    config_flow.async_get_clientsession = real


# ---------------------------------------------------------------------------
# UX E2 + E3: finish-setup-now after the second screen, then the overview.
# ---------------------------------------------------------------------------
async def walk_finish_now():
    R.section("E2/E3: finish-setup-now shows the overview, then creates")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    flow = fresh_flow()
    result = await submit_first_screen(flow, FIRST_SCREEN)
    check(
        "finish_setup",
        "happy",
        "the second screen opens the finish-setup menu",
        offers_finish_setup(result),
        str(result)[:160],
    )
    finish = getattr(flow, "async_step_finish_now", None)
    if finish is None:
        check(
            "finish_now",
            "happy",
            "finish-setup-now shows the setup overview",
            False,
            "async_step_finish_now missing",
        )
        check(
            "setup_overview",
            "happy",
            "confirming the early overview creates the entry",
            False,
            "async_step_finish_now missing",
        )
        check(
            "setup_overview",
            "happy",
            "the early entry carries the first two screens and no later page",
            False,
            "async_step_finish_now missing",
        )
        config_flow.async_get_clientsession = real
        return
    result = await finish(None)
    check(
        "finish_now",
        "happy",
        "finish-setup-now shows the setup overview",
        shows_config_overview(result, flow),
        f"{result.get('type')} {result.get('step_id')!r}",
    )
    overview = getattr(flow, "async_step_setup_overview", None)
    if overview is None:
        check(
            "setup_overview",
            "happy",
            "confirming the early overview creates the entry",
            False,
            "async_step_setup_overview missing",
        )
        check(
            "setup_overview",
            "happy",
            "the early entry carries the first two screens and no later page",
            False,
            "async_step_setup_overview missing",
        )
        config_flow.async_get_clientsession = real
        return
    result = await submit(flow, "setup_overview", {})
    entry_data = {**result.get("data", {}), **result.get("options", {})}
    check(
        "setup_overview",
        "happy",
        "confirming the early overview creates the entry",
        result.get("type") == "create_entry"
        and result.get("title") == "Heat Pump Optimizer",
        f"{result.get('type')} {result.get('title')!r}",
    )
    check(
        "setup_overview",
        "happy",
        "the early entry carries the first two screens and no later page",
        result.get("type") == "create_entry"
        and entry_data.get(const.CONF_TIBBER_TOKEN) == "tok-a"
        and entry_data.get(const.CONF_WEATHER_ENTITY) == "weather.home"
        and const.CONF_TARGET_TEMP not in entry_data
        and const.CONF_DHW_TANK_VOLUME not in entry_data,
        f"keys {sorted(entry_data)}",
    )
    config_flow.async_get_clientsession = real


def derived_into(flow):
    """The keys the questionnaire's derivation wrote into this flow."""
    return {key: flow._data[key] for key in config_flow.DERIVED_THERMAL_KEYS if key in flow._data}


# ---------------------------------------------------------------------------
# The expert walk: thermal -> zones. Its own flow, its own error probes.
# ---------------------------------------------------------------------------
async def walk_expert():
    R.section("walk 2 (expert): thermal values and zones")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))

    seeded = lambda: fresh_flow(  # noqa: E731
        data={**FULL_FIRST_SCREEN, **TEMPERATURE_ANSWERS}
    )

    # building_extras never runs on this path; its error is probed on a
    # flow seeded the way the questionnaire walk would have left it.
    extras_seeded = lambda: fresh_flow(  # noqa: E731
        data={**FULL_FIRST_SCREEN, **TEMPERATURE_ANSWERS, **QUESTIONNAIRE_ANSWERS}
    )
    extras_flow = extras_seeded()
    inverted = await submit(
        extras_flow,
        "building_extras",
        {**EXTRAS_ANSWERS, const.CONF_HEAT_PUMP_MAX_POWER: 3.0, const.CONF_HEAT_PUMP_MIN_POWER: 6.0},
    )
    check(
        "building_extras",
        "error",
        "a modulation floor above the ceiling is min_power_above_max",
        shows(inverted, "building_extras")
        and inverted.get("errors", {}).get(const.CONF_HEAT_PUMP_MIN_POWER)
        == "min_power_above_max",
        str(inverted.get("errors")),
    )
    await recover(extras_flow, "building_extras", EXTRAS_ANSWERS, DHW_FINISH)

    inverted_flow = seeded()
    inverted = await submit(
        inverted_flow, "thermal", {**THERMAL_ANSWERS, const.CONF_HEAT_PUMP_MAX_POWER: 4.0, const.CONF_HEAT_PUMP_MIN_POWER: 8.0}
    )
    check(
        "thermal",
        "error",
        "the thermal page refuses the same inverted power pair",
        shows(inverted, "thermal")
        and inverted.get("errors", {}).get(const.CONF_HEAT_PUMP_MIN_POWER)
        == "min_power_above_max",
        str(inverted.get("errors")),
    )
    await recover(inverted_flow, "thermal", THERMAL_ANSWERS, SETUP_FINISH)

    flow = seeded()
    result = await submit(flow, "thermal", THERMAL_ANSWERS)
    check(
        "thermal",
        "happy",
        "hand-typed thermal values proceed to the optional zones page",
        shows(result, "zones"),
        str(result.get("step_id")),
    )

    result = await submit(flow, "zones", ZONES_ANSWERS)
    check(
        "zones",
        "happy",
        "zone answers proceed to hot water",
        shows(result, "dhw"),
        str(result.get("step_id")),
    )
    check(
        "zones",
        "happy",
        "and the zone keys are accumulated",
        flow._data.get(const.CONF_UPPER_FLOOR_THERMAL_MASS) == 4.0,
        str(flow._data.get(const.CONF_UPPER_FLOOR_THERMAL_MASS)),
    )

    result = await submit(flow, "dhw", {**DHW_SCREEN_ANSWERS, const.CONF_DHW_LEGIONELLA_ENABLED: False})
    check(
        "dhw",
        "happy",
        "hot water without a legionella cycle proceeds too",
        shows(result, "weather_sensitivity"),
        str(result.get("step_id")),
    )
    result = await submit(flow, "weather_sensitivity", WEATHER_ANSWERS)
    check(
        "weather_sensitivity",
        "happy",
        "the expert path shows the setup overview",
        shows_config_overview(result, flow),
        f"{result.get('type')} {result.get('step_id')!r}",
    )
    if not hasattr(flow, "async_step_setup_overview"):
        check(
            "setup_overview",
            "happy",
            "confirming the expert overview creates the entry with the thermal values",
            False,
            "async_step_setup_overview missing",
        )
        config_flow.async_get_clientsession = real
        return
    result = await submit(flow, "setup_overview", {})
    check(
        "setup_overview",
        "happy",
        "confirming the expert overview creates the entry with the thermal values",
        result.get("type") == "create_entry"
        and {**result.get("data", {}), **result.get("options", {})}.get(const.CONF_HOUSE_THERMAL_MASS) == 10.0
        and {**result.get("data", {}), **result.get("options", {})}.get(const.CONF_INTER_ZONE_TRANSFER) == 0.1,
        f"{result.get('type')} "
        f"{({**result.get('data', {}), **result.get('options', {})}).get(const.CONF_HOUSE_THERMAL_MASS)}",
    )

    config_flow.async_get_clientsession = real


# ---------------------------------------------------------------------------
# temperature: every comfort-band contradiction, one field at a time.
# ---------------------------------------------------------------------------
async def temperature_error_branches():
    R.section("temperature: every comfort-band contradiction")
    # Each probe overrides fields so exactly ONE rule fires; the assertion
    # is on the whole errors dict, so a probe that also trips a second rule
    # fails here rather than quietly counting itself covered.
    probes = [
        (
            "min_above_target",
            {const.CONF_MIN_TEMP: 21.5, const.CONF_COMFORT_TEMP_DAY: 22.0, const.CONF_COMFORT_TEMP_NIGHT: 21.5},
            {const.CONF_MIN_TEMP: "min_above_target"},
        ),
        (
            "max_below_target",
            {const.CONF_MAX_TEMP: 20.5, const.CONF_COMFORT_TEMP_DAY: 20.0},
            {const.CONF_MAX_TEMP: "max_below_target"},
        ),
        (
            "night_above_day",
            {const.CONF_COMFORT_TEMP_NIGHT: 22.0},
            {const.CONF_COMFORT_TEMP_NIGHT: "night_above_day"},
        ),
        (
            "day_window_empty",
            {const.CONF_DAY_START_HOUR: 22},
            {const.CONF_DAY_END_HOUR: "day_window_empty"},
        ),
        (
            "comfort_outside_band (day)",
            {const.CONF_COMFORT_TEMP_DAY: 23.5},
            {const.CONF_COMFORT_TEMP_DAY: "comfort_outside_band"},
        ),
        (
            "night_below_limit",
            {const.CONF_COMFORT_TEMP_NIGHT: 18.0},
            {const.CONF_COMFORT_TEMP_NIGHT: "night_below_limit"},
        ),
    ]
    for name, override, expected in probes:
        flow = fresh_flow(data={**FULL_FIRST_SCREEN})
        result = await submit(
            flow, "temperature", {**TEMPERATURE_ANSWERS, **override}
        )
        check(
            "temperature",
            "error",
            f"comfort band: {name} re-shows the page with exactly that error",
            shows(result, "temperature") and result.get("errors") == expected,
            f"got {result.get('errors')}, want {expected}",
        )
        check(
            "temperature",
            "error",
            f"comfort band: {name} stores nothing",
            const.CONF_TARGET_TEMP not in flow._data,
            str(sorted(flow._data)),
        )
        await recover(flow, "temperature", TEMPERATURE_ANSWERS, SETUP_FINISH)


def comfort_band_edges():
    """Each band rule at its own edge, on the base band and the weekend pair.

    The probes above sit well inside or outside the band; these sit on the
    boundary each comparison draws, so a strict rule turned inclusive (or the
    reverse) changes the findings. The weekend pair goes through
    ``_pair_violations``, which the holiday pair shares. Defaults: target 21,
    band 19-23, day 21, night 19.5, day 7-22; the night selector stops at
    ``COMFORT_TEMP_NIGHT_SELECTOR_MAX``, so a minimum above it is exempt from
    the night lower edge and a minimum at it is not.
    """
    from heatpump_optimizer import comfort_band

    R.section("comfort band: every rule at its own edge")
    c = const
    top = c.COMFORT_TEMP_NIGHT_SELECTOR_MAX
    at_top = {c.CONF_MIN_TEMP: top, c.CONF_TARGET_TEMP: top, c.CONF_MAX_TEMP: top + 1,
              c.CONF_COMFORT_TEMP_DAY: top, c.CONF_COMFORT_TEMP_NIGHT: top}
    above_top = {c.CONF_MIN_TEMP: top + 1, c.CONF_TARGET_TEMP: top + 1,
                 c.CONF_MAX_TEMP: top + 1, c.CONF_COMFORT_TEMP_DAY: top + 1,
                 c.CONF_COMFORT_TEMP_NIGHT: top}
    probes = [
        ("night above day refused", {c.CONF_COMFORT_TEMP_NIGHT: 21.5},
         [(c.CONF_COMFORT_TEMP_NIGHT, "night_above_day")]),
        ("day and night on the minimum pass",
         {c.CONF_COMFORT_TEMP_DAY: 19.0, c.CONF_COMFORT_TEMP_NIGHT: 19.0}, []),
        ("night on the minimum passes", {c.CONF_COMFORT_TEMP_NIGHT: 19.0}, []),
        ("day on the maximum passes", {c.CONF_COMFORT_TEMP_DAY: 23.0}, []),
        ("night on the night limit under a minimum at the selector top passes",
         {**at_top, c.CONF_COMFORT_TEMP_NIGHT: top - 0.5}, []),
        ("night on the limit passes, the minimum just past the selector top",
         {**at_top, c.CONF_MIN_TEMP: top + 0.5, c.CONF_TARGET_TEMP: top + 0.5,
          c.CONF_COMFORT_TEMP_DAY: top + 0.5, c.CONF_COMFORT_TEMP_NIGHT: top}, []),
        ("night below a limit equal to the selector top refused",
         {**at_top, c.CONF_MIN_TEMP: top + 0.5, c.CONF_TARGET_TEMP: top + 0.5,
          c.CONF_COMFORT_TEMP_DAY: top + 0.5, c.CONF_COMFORT_TEMP_NIGHT: top - 0.5},
         [(c.CONF_COMFORT_TEMP_NIGHT, "night_below_limit")]),
        ("night below the night limit refused",
         {**at_top, c.CONF_COMFORT_TEMP_NIGHT: top - 1},
         [(c.CONF_COMFORT_TEMP_NIGHT, "night_below_limit")]),
        ("night below a minimum above the selector top exempt", above_top, []),
        ("weekend night equal to weekend day passes",
         {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 21.0, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 21.0}, []),
        ("weekend day starting at its end refused",
         {c.CONF_DAY_START_HOUR_WEEKEND: 10, c.CONF_DAY_END_HOUR_WEEKEND: 10},
         [(c.CONF_DAY_END_HOUR_WEEKEND, "day_window_empty")]),
        ("weekend day and night on the minimum pass",
         {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 19.0, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 19.0}, []),
        ("weekend night on the minimum passes", {c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 19.0}, []),
        ("weekend day on the maximum passes", {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 23.0}, []),
        ("weekend day and night on the maximum pass",
         {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 23.0, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 23.0}, []),
        ("weekend night on the night limit passes under the minimum",
         {c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 18.5}, []),
        ("weekend night under the night limit refused", {c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 18.4},
         [(c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, "night_below_limit")]),
        ("weekend night on the night limit passes",
         {**at_top, c.CONF_COMFORT_TEMP_DAY_WEEKEND: top,
          c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: top - 0.5}, []),
        ("weekend night below a limit equal to the selector top refused",
         {**at_top, c.CONF_MIN_TEMP: top + 0.5, c.CONF_TARGET_TEMP: top + 0.5,
          c.CONF_COMFORT_TEMP_DAY: top + 0.5, c.CONF_COMFORT_TEMP_DAY_WEEKEND: top + 0.5,
          c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: top - 0.5},
         [(c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, "night_below_limit")]),
        ("weekend night below the night limit refused",
         {**at_top, c.CONF_COMFORT_TEMP_DAY_WEEKEND: top,
          c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: top - 1},
         [(c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, "night_below_limit")]),
        ("weekend night below a minimum above the selector top exempt",
         {**above_top, c.CONF_COMFORT_TEMP_DAY_WEEKEND: top + 1,
          c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: top}, []),
    ]
    for name, candidate, expected in probes:
        got = [(v.field, v.code) for v in comfort_band.violations(candidate, {})]
        R.check(f"comfort band edge: {name}", got == expected,
                f"got {got}, want {expected}")


async def night_min_offset_field():
    R.section("comfort: the night minimum offset field")
    for step, kind, form in (
        ("temperature", "setup temperature step",
         await fresh_flow(data={**FULL_FIRST_SCREEN}).async_step_temperature(None)),
        ("opt_comfort", "options comfort page", await bare_options().async_step_comfort(None)),
    ):
        widgets = {str(getattr(m, "schema", m)): w for m, w in _presented_fields(form["data_schema"])}
        widget = widgets.get(const.CONF_NIGHT_MIN_OFFSET)
        config = getattr(widget, "config", {})
        check(
            step,
            "happy",
            f"the {kind} offers night_min_offset as a number from 0 to 3 in 0.1 steps",
            isinstance(widget, selector.NumberSelector)
            and (config.get("min"), config.get("max"), config.get("step")) == (0, 3, 0.1),
            f"got {type(widget).__name__} {config}",
        )


# ---------------------------------------------------------------------------
# reauth: refused entry point, refused confirm, unreachable, then fixed.
# ---------------------------------------------------------------------------
async def reauth_round_trip():
    R.section("reauth: refused, unreachable, then fixed")
    hass = FakeHass()
    entry = FakeEntry(
        data={
            const.CONF_TIBBER_TOKEN: "stale-token",
            const.CONF_WEATHER_ENTITY: "weather.home",
        },
        entry_id="reauth-1",
    )
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    # What the flow manager stamps on a reauth flow: the entry it repairs.
    flow.context = {"entry_id": "reauth-1"}

    result = await flow.async_step_reauth(entry.data)
    check(
        "reauth_confirm",
        "happy",
        "the reauth flow opens on a one-field confirm form",
        result.get("type") == "form"
        and result.get("step_id") == "reauth_confirm",
        f"{result.get('type')}/{result.get('step_id')}",
    )

    real = install_session(
        config_flow,
        FakeSession([(401, None), OSError("router rebooting"), TIBBER_VIEWER_OK]),
    )
    refused = await flow.async_step_reauth_confirm(
        {const.CONF_TIBBER_TOKEN: "stale-token"}
    )
    check(
        "reauth_confirm",
        "error",
        "the refused old token is invalid_tibber_token, not a network error",
        shows(refused, "reauth_confirm")
        and refused.get("errors", {}).get(const.CONF_TIBBER_TOKEN)
        == "invalid_tibber_token",
        str(refused.get("errors")),
    )
    unreachable = await flow.async_step_reauth_confirm(
        {const.CONF_TIBBER_TOKEN: "anything"}
    )
    check(
        "reauth_confirm",
        "error",
        "an unreachable Tibber is cannot_connect on the confirm form too",
        shows(unreachable, "reauth_confirm")
        and unreachable.get("errors", {}).get(const.CONF_TIBBER_TOKEN)
        == "cannot_connect",
        str(unreachable.get("errors")),
    )

    fixed = await flow.async_step_reauth_confirm(
        {const.CONF_TIBBER_TOKEN: "brand-new-token"}
    )
    round_trip_done = (
        fixed == {"type": "abort", "reason": "reauth_successful"}
        and {**entry.data, **entry.options}[const.CONF_TIBBER_TOKEN] == "brand-new-token"
        and set(entry.data) <= __import__("heatpump_optimizer.entry_config", fromlist=["DATA_ONLY"]).DATA_ONLY
        and hass.config_entries.reloaded == ["reauth-1"]
    )
    check(
        "reauth_confirm",
        "happy",
        "a new token is written through, the entry reloads, reauth_successful",
        round_trip_done,
        f"{fixed} token={({**entry.data, **entry.options}).get(const.CONF_TIBBER_TOKEN)} "
        f"reloaded={hass.config_entries.reloaded}",
    )
    # D10-s1-01 (#1644, P2): the token is identity, so the unique id must
    # follow it -- left on the old token, a fresh setup with the new one was
    # a second entry for the same plant.
    check(
        "reauth_confirm",
        "happy",
        "the new token re-derives the entry's unique id (D10-s1-01)",
        entry.unique_id
        == config_flow.entry_identity({**entry.data, **entry.options})
        != config_flow.entry_identity(
            {**entry.data, **entry.options, const.CONF_TIBBER_TOKEN: "stale-token"}
        ),
        f"unique_id={entry.unique_id!r}",
    )
    LEDGER.rows["_reauth"] = int(round_trip_done)
    config_flow.async_get_clientsession = real


# ---------------------------------------------------------------------------
# Tranche 2 (#194): the options flow. Its entry is a real one -- walked
# through the questionnaire path above, then handed to
# ``async_get_options_flow`` the way the flow manager does. Every page is
# submitted through the handler that really runs, and every save is
# asserted against the entry's options afterwards.
# ---------------------------------------------------------------------------
BASE_ENTRY_DATA: dict = {}
BASE_UNIQUE_ID: str | None = None


async def seed_base_entry():
    """Walk the initial flow once and keep its entry (idempotent)."""
    global BASE_ENTRY_DATA, BASE_UNIQUE_ID
    if not BASE_ENTRY_DATA:
        BASE_ENTRY_DATA, BASE_UNIQUE_ID = await options_entry_data()


async def options_entry_data():
    """The entry data of an existing install, from a real walk (not a fixture)."""
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    try:
        flow = fresh_flow()
        await submit_user(flow, {**FULL_FIRST_SCREEN, const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor_a"})
        await submit(flow, "temperature", TEMPERATURE_ANSWERS)
        await submit(flow, "building_describe", QUESTIONNAIRE_ANSWERS)
        await submit(flow, "building_extras", EXTRAS_ANSWERS)
        await submit(flow, "dhw", DHW_SCREEN_ANSWERS)
        result = await submit(flow, "weather_sensitivity", WEATHER_ANSWERS)
        if result.get("type") != "create_entry":
            result = await submit(flow, "setup_overview", {})
    finally:
        config_flow.async_get_clientsession = real
    assert result.get("type") == "create_entry", str(result)[:200]
    return {**result["data"], **result.get("options", {})}, flow.unique_id


def fresh_options(pre_options=None, entry_id="opts-1"):
    """A fresh options flow over a fresh entry seeded as the walk left it."""
    hass = FakeHass()
    entry = FakeEntry(
        data=dict(BASE_ENTRY_DATA),
        options=dict(pre_options or {}),
        entry_id=entry_id,
        unique_id=BASE_UNIQUE_ID,
    )
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    return flow, entry, hass


def price_hass():
    """A hass whose price entities the setup reader reads, plus three it cannot.

    A chosen price entity is read before it is saved (#4463), so a flow
    walked with an entity price source needs one that carries a series.
    """
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    hass = FakeHass()
    start = dt_util.now().replace(minute=0, second=0, microsecond=0)
    rows = [{"start": (start + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]
    for entity_id in ("sensor.prices_ok", "sensor.nordpool", "sensor.other"):
        hass.states.set(entity_id, FakeState("0.5", attributes={"raw_today": rows}))
    hass.states.set("sensor.indoor_temp", FakeState("21.5", unit="°C"))
    hass.states.set("sensor.price_dead", FakeState("unavailable"))
    return hass


# Each unreadable price-entity answer, and the form error it must show: the
# reader setup uses (price_model.prices_from_entity_state) yields a
# PriceFailure for each, so an entry created from it never sets up (#4463).
_UNREADABLE_PRICE_ENTITIES = (
    ("sensor.not_there", "price_entity_empty"),
    ("sensor.price_dead", "price_entity_empty"),
    ("sensor.indoor_temp", "price_entity_no_series"),
)


async def price_entity_is_read_before_it_is_saved():
    """#4463: an entity price source is read before the entry is created.

    The user step tested a Tibber token but accepted any price entity, so an
    absent, unavailable or plain numeric sensor created an entry that raised
    ConfigEntryNotReady at every setup. Both seams -- the user step and the
    options entities page -- now read the entity with the setup's own reader.
    """
    R.section("config + options: an unreadable price entity is refused")
    hass = price_hass()
    base = {
        "name": "x",
        const.CONF_WEATHER_ENTITY: "weather.home",
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
    }
    for entity_id, key in _UNREADABLE_PRICE_ENTITIES:
        flow = fresh_flow(hass)
        result = await submit_user(flow, {**base, const.CONF_PRICE_ENTITY: entity_id})
        check(
            "price_sensor",
            "error",
            f"an unreadable price entity ({entity_id}) is {key}",
            shows(result, "price_sensor")
            and result.get("errors", {}).get(const.CONF_PRICE_ENTITY) == key,
            f"type={result.get('type')} step={result.get('step_id')} errors={result.get('errors')}",
        )
        await recover(flow, "price_sensor", {const.CONF_PRICE_ENTITY: "sensor.prices_ok"}, USER_FINISH)
    # Null control: the readable series moves on to the sensors page.
    result = await submit_user(fresh_flow(hass), {**base, const.CONF_PRICE_ENTITY: "sensor.prices_ok"})
    check(
        "price_sensor",
        "happy",
        "a readable price entity moves on to user_sensors",
        shows(result, "user_sensors") and not result.get("errors"),
        f"type={result.get('type')} step={result.get('step_id')} errors={result.get('errors')}",
    )

    tibber = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER, const.CONF_TIBBER_TOKEN: "tok"}
    for entity_id, key in _UNREADABLE_PRICE_ENTITIES:
        entry = FakeEntry(data={}, options=dict(tibber))
        flow = options_over(entry, hass)
        await flow.async_step_entities(None)
        result = await submit(flow, "entities", {
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: entity_id,
        })
        check(
            "opt_entities",
            "error",
            f"switching to an unreadable price entity ({entity_id}) is {key} and saves nothing",
            shows(result, "entities")
            and (result.get("errors") or {}).get(const.CONF_PRICE_ENTITY) == key
            and entry.options == tibber,
            f"type={result.get('type')} errors={result.get('errors')} stored={entry.options}",
        )
        await recover(flow, "entities", {
            const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: "sensor.prices_ok",
            **SAVE_CLOSE,
        })
    entry = FakeEntry(data={}, options=dict(tibber))
    flow = options_over(entry, hass)
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.prices_ok",
    })
    check(
        "opt_entities",
        "happy",
        "switching to a readable price entity saves it",
        not result.get("errors") and entry.options.get(const.CONF_PRICE_ENTITY) == "sensor.prices_ok",
        f"type={result.get('type')} errors={result.get('errors')} stored={entry.options}",
    )
    # A price entity left stored under a Tibber source was never accepted as
    # the feed, so switching the source to it reads it.
    leftover = {**tibber, const.CONF_PRICE_ENTITY: "sensor.price_dead"}
    entry = FakeEntry(data={}, options=dict(leftover))
    flow = options_over(entry, hass)
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {**leftover, const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY})
    check(
        "opt_entities",
        "error",
        "switching the source to a price entity stored under Tibber reads it",
        shows(result, "entities")
        and (result.get("errors") or {}).get(const.CONF_PRICE_ENTITY) == "price_entity_empty"
        and entry.options == leftover,
        f"type={result.get('type')} errors={result.get('errors')} stored={entry.options}",
    )
    await recover(flow, "entities", {
        **leftover, const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.prices_ok", **SAVE_CLOSE,
    })
    # Design choice, as a new Tibber token alone is tested: a stored entity
    # that is down for the moment does not block saving the page unchanged.
    stored = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price_dead"}
    entry = FakeEntry(data={}, options=dict(stored))
    flow = options_over(entry, hass)
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", dict(stored))
    check(
        "opt_entities",
        "happy",
        "an unchanged stored price entity is not re-read on save",
        not result.get("errors"),
        f"type={result.get('type')} errors={result.get('errors')}",
    )


async def reconfigure_keeps_a_price_entity_that_is_down():
    """#4463: reconfigure re-reads a new price entity, never the one in force."""
    R.section("reconfigure: the price entity in force is not re-read")
    for entity_id, source, step in (
        ("sensor.price_dead", const.PRICE_SOURCE_ENTITY, "user_sensors"),
        ("sensor.indoor_temp", const.PRICE_SOURCE_ENTITY, "price_sensor"),
        ("sensor.price_dead", const.PRICE_SOURCE_TIBBER, "price_sensor"),
    ):
        hass = price_hass()
        entry = FakeEntry(data={const.CONF_PRICE_SOURCE: source, const.CONF_WEATHER_ENTITY: "weather.home"},
                          options={const.CONF_PRICE_ENTITY: "sensor.price_dead"}, entry_id="R")
        hass.config_entries.entries.append(entry)
        flow = fresh_flow(hass)
        flow.context = {"source": "reconfigure", "entry_id": "R"}
        answers = {"name": "x", const.CONF_WEATHER_ENTITY: "weather.home", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY}
        result = await submit_user(flow, {**answers, const.CONF_PRICE_ENTITY: entity_id}, "reconfigure")
        R.check(f"reconfigure from {source} with {entity_id} shows {step}", result.get("step_id") == step,
                f"{result.get('step_id')} {result.get('errors')}")
        if result.get("errors"):
            await recover(flow, "price_sensor", {const.CONF_PRICE_ENTITY: "sensor.prices_ok"}, USER_FINISH)


async def options_room_list():
    """#3616 R11-OUTSIDE-ROOMS-P1: the room-thermometer page, a list of entities."""
    R.section("options: the room list page saves, clears, and stores nothing untouched")
    key = const.CONF_ROOM_TEMPERATURE_ENTITIES
    flow, entry, _ = fresh_options()
    shown = await flow.async_step_rooms(None)
    check(
        "opt_rooms",
        "happy",
        "the room page renders its one list field, a selector taking several entities",
        shows(shown, "rooms") and key in {str(k) for k in shown["data_schema"].schema}
        and next(v for k, v in shown["data_schema"].schema.items() if str(k) == key).config.get("multiple") is True,
        f"{shown.get('step_id')!r}",
    )
    result = await submit(flow, "rooms", {key: ["climate.a", "sensor.c"]})
    saved = entry.options.get(key)
    check(
        "opt_rooms",
        "happy",
        "a submitted list saves as the list",
        shows_menu(result, "menu_comfort_hot_water") and saved == ["climate.a", "sensor.c"],
        f"saved={saved!r}",
    )
    flow2, entry2, _ = fresh_options(pre_options={key: ["climate.a"]})
    await flow2.async_step_rooms(None)
    await submit(flow2, "rooms", {})
    check(
        "opt_rooms",
        "happy",
        "an emptied submit clears the stored list (null control: the list was stored)",
        key in entry2.options and entry2.options[key] is None,
        f"options={entry2.options.get(key, 'absent')!r}",
    )
    flow3, entry3, _ = fresh_options()
    await flow3.async_step_rooms(None)
    await submit(flow3, "rooms", {})
    check(
        "opt_rooms",
        "happy",
        "an untouched page on an entry with no list stores no key: the options stay empty",
        dict(entry3.options) == {},
        f"options={dict(entry3.options)!r}",
    )
    flow4, entry4, _ = fresh_options()
    await flow4.async_step_rooms(None)
    too_many = [f"climate.r{i}" for i in range(33)]
    refused = await submit(flow4, "rooms", {key: too_many})
    check(
        "opt_rooms",
        "error",
        "a list longer than 32 rooms is refused; null control, 32 saves",
        shows(refused, "rooms") and refused.get("errors", {}).get(key) == "too_many_rooms"
        and key not in entry4.options
        and shows_menu(await submit(flow4, "rooms", {key: too_many[:32]}), "menu_comfort_hot_water")
        and entry4.options.get(key) == too_many[:32],
        f"errors={refused.get('errors')!r}",
    )
    await recover(flow4, "rooms", {key: too_many[:32], **SAVE_CLOSE})
    # R11-OUTSIDE-ROOMS-P2: the page's opt-in toggle for the floor lift.
    lift = const.CONF_ROOM_LIFT_ENABLED
    lift_default = next(k for k in shown["data_schema"].schema if str(k) == lift).default()
    flow5, entry5, _ = fresh_options()
    await flow5.async_step_rooms(None)
    await submit(flow5, "rooms", {key: ["climate.a"], lift: True})
    check(
        "opt_rooms",
        "happy",
        "the room page offers the lift toggle, off by default, and saves it on beside the list; "
        "null control, the untouched page above stored no toggle",
        lift_default is False and entry5.options.get(lift) is True
        and entry5.options.get(key) == ["climate.a"] and lift not in entry3.options,
        f"default={lift_default!r} saved={entry5.options.get(lift)!r}",
    )


async def options_fault_text_list():
    """R11-OWNER-FAULT-TEXT: the fault-text list on Heat pump telemetry, capped at four."""
    R.section("options: the fault-text list saves up to four entities and refuses a fifth")
    key = const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES
    flow, entry, _ = fresh_options()
    shown = await flow.async_step_entities_pump(None)
    widget = next((v for k, v in shown["data_schema"].schema.items() if str(k) == key), None)
    check(
        "opt_fault_text",
        "happy",
        "the telemetry page renders the fault-text field, a selector taking several sensor, text or "
        "input_text entities, beside the fault alarm",
        shows(shown, "entities_pump") and widget is not None and widget.config.get("multiple") is True
        and widget.config["filter"][0]["domain"] == ["sensor", "text", "input_text"]
        and [str(k) for k in shown["data_schema"].schema].index(key)
        == [str(k) for k in shown["data_schema"].schema].index(const.CONF_HEAT_PUMP_FAULT_ENTITY) + 1,
        f"{shown.get('step_id')!r}",
    )
    members = [f"sensor.hp_alarm_bitmap_{i}" for i in range(1, 6)]
    refused = await submit(flow, "entities_pump", {key: members})
    check(
        "opt_fault_text",
        "error",
        "five fault-text entities are refused with their own error; null control, four save",
        shows(refused, "entities_pump")
        and refused.get("errors", {}).get(key) == "too_many_fault_text_entities"
        and key not in entry.options
        and shows_menu(await submit(flow, "entities_pump", {key: members[:4]}), "menu_sensors")
        and entry.options.get(key) == members[:4],
        f"errors={refused.get('errors')!r} saved={entry.options.get(key)!r}",
    )
    await recover(flow, "entities_pump", {key: members[:4], **SAVE_CLOSE})
    flow2, entry2, _ = fresh_options(pre_options={key: ["sensor.fd"]})
    await flow2.async_step_entities_pump(None)
    await submit(flow2, "entities_pump", {})
    check(
        "opt_fault_text",
        "happy",
        "an emptied submit clears the stored list (null control: the list was stored)",
        key in entry2.options and entry2.options[key] is None,
        f"options={entry2.options.get(key, 'absent')!r}",
    )


async def options_pv_forecast_list():
    """R11-OUTSIDE-SOLAR-FORECAST-SENSOR: PV forecast entities on solar_pv, capped at 8 and validated."""
    R.section("options: PV forecast sensor list saves valid/missing/unavailable and refuses >8, state-only, or no-unit")
    key = const.CONF_PV_FORECAST_ENTITIES
    flow, entry, _ = fresh_options()
    shown = await flow.async_step_solar_pv(None)
    widget = next((v for k, v in shown["data_schema"].schema.items() if str(k) == key), None)
    check(
        "opt_pv_forecast",
        "happy",
        "the solar_pv page renders the pv_forecast_entities multi-sensor selector",
        shows(shown, "solar_pv") and widget is not None and widget.config.get("multiple") is True,
        f"step={shown.get('step_id')!r} widget={widget!r}",
    )
    nine = [f"sensor.pv_day_{i}" for i in range(9)]
    refused_many = await submit(flow, "solar_pv", {key: nine})
    check(
        "opt_pv_forecast",
        "error",
        "more than 8 forecast entities are refused with too_many_pv_forecast_entities",
        shows(refused_many, "solar_pv")
        and refused_many.get("errors", {}).get(key) == "too_many_pv_forecast_entities",
        f"errors={refused_many.get('errors')!r}",
    )
    flow.hass.states.set("sensor.pv_state_only", FakeState("3.5", unit="kW"))
    refused_state = await submit(flow, "solar_pv", {key: ["sensor.pv_state_only"]})
    check(
        "opt_pv_forecast",
        "error",
        "a live state-only entity with no accepted forecast attribute is refused with pv_forecast_unreadable",
        shows(refused_state, "solar_pv")
        and refused_state.get("errors", {}).get(key) == "pv_forecast_unreadable",
        f"errors={refused_state.get('errors')!r}",
    )
    flow.hass.states.set(
        "sensor.pv_no_unit",
        FakeState("0", attributes={"forecast": [{"start": "2026-06-15T10:00:00+00:00", "end": "2026-06-15T11:00:00+00:00", "value": 2.0}]}),
    )
    refused_unit = await submit(flow, "solar_pv", {key: ["sensor.pv_no_unit"]})
    check(
        "opt_pv_forecast",
        "error",
        "a canonical forecast entity with no unit is refused with pv_forecast_no_unit",
        shows(refused_unit, "solar_pv")
        and refused_unit.get("errors", {}).get(key) == "pv_forecast_no_unit",
        f"errors={refused_unit.get('errors')!r}",
    )
    flow.hass.states.set("sensor.pv_unavail", FakeState("unavailable"))
    flow.hass.states.set(
        "sensor.pv_solcast",
        FakeState("0", attributes={"detailedForecast": [
            {"period_start": "2026-06-15T10:00:00+00:00", "pv_estimate": 2.5},
            {"period_start": "2026-06-15T10:30:00+00:00", "pv_estimate": 3.0},
        ]}),
    )
    good = ["sensor.pv_solcast", "sensor.pv_unavail", "sensor.pv_missing"]
    saved = await recover(flow, "solar_pv", {key: good, **SAVE_CLOSE})
    check(
        "opt_pv_forecast",
        "happy",
        "valid, unavailable, and missing entities save cleanly through the solar_pv page",
        (saved.get("data") or {}).get(key) == good,
        f"saved={(saved.get('data') or {}).get(key)!r} result={saved!r}"[:200],
    )
    flow2, entry2, _ = fresh_options(pre_options={key: ["sensor.pv_solcast"]})
    await flow2.async_step_solar_pv(None)
    await submit(flow2, "solar_pv", {})
    check(
        "opt_pv_forecast",
        "happy",
        "an emptied solar_pv submit clears the stored pv_forecast_entities list",
        key in entry2.options and entry2.options[key] is None,
        f"options={entry2.options.get(key, 'absent')!r}",
    )
    from heatpump_optimizer import pv_forecast as _pvf_cf  # noqa: PLC0415
    flow.hass.states.set(
        "sensor.pv_bad_unit",
        FakeState("0", attributes={"unit": "degC", "forecast": [{"start": "2026-06-15T10:00:00+00:00", "end": "2026-06-15T11:00:00+00:00", "value": 2.0}]}),
    )
    refused_degc = await submit(flow, "solar_pv", {key: ["sensor.pv_bad_unit"]})
    no_hass_errs = await _pvf_cf.save_errors(None, "sensor.pv_solcast")
    eight_ok = ["sensor.pv_solcast"] + [f"sensor.pv_missing_{i}" for i in range(7)]
    valid_errs = await _pvf_cf.save_errors(flow.hass, eight_ok)
    check(
        "opt_pv_forecast",
        "error",
        "a forecast entity with an unknown unit is refused with pv_forecast_no_unit, 8 valid/missing entities return {}, and save_errors without hass returns {}",
        shows(refused_degc, "solar_pv")
        and refused_degc.get("errors", {}).get(key) == "pv_forecast_no_unit"
        and no_hass_errs == {}
        and valid_errs == {},
        f"errors={refused_degc.get('errors')!r} no_hass={no_hass_errs!r} valid={valid_errs!r}",
    )


async def page_save_table():
    """Every options page saves through its one row of ``_SAVES``, and a page
    writes what that row returns, nothing else."""
    R.section("options: every page's save is one row of the save table")
    saves = config_flow._SAVES
    pages = {row.step for row in config_flow._OPTION_FIELDS} - {"modbus_prefill"}
    R.check("the save table holds one row per registry page but the pre-fill page's own sequence",
            set(saves) == pages, f"extra={sorted(set(saves) - pages)} missing={sorted(pages - set(saves))}")
    calls = []

    async def row(_flow, step, flat, stored, *, refuse=False):
        calls.append((step, dict(flat), dict(stored)))
        return ({"base": "probe"}, {const.CONF_PRICE_WEIGHT: 9.0}) if refuse else ({}, {**flat, const.CONF_PRICE_WEIGHT: 7.0})

    for refuse in (False, True):
        flow, entry, _ = fresh_options()
        before = dict(entry.options)
        with patch.dict(saves, {"tuning": partial(row, refuse=refuse)}):
            result = await flow.async_step_tuning({"weights": {const.CONF_PRICE_WEIGHT: 3.0}})
        step, flat, stored = calls[-1]
        R.check("the page hands its row the step, the flattened submit and the stored config",
                step == "tuning" and flat == {const.CONF_PRICE_WEIGHT: 3.0} and stored == {**entry.data, **before},
                f"{calls[-1]!r}")
        if refuse:
            R.check("a refusing row writes nothing and re-renders its own second item with its errors",
                    dict(entry.options) == before and result.get("errors") == {"base": "probe"}
                    and schema_default(result, const.CONF_PRICE_WEIGHT) == 9.0, f"{result.get('errors')!r}")
            with patch.dict(saves, {"tuning": row}):  # the same flow, recovered (the census below)
                closed = await flow.async_step_tuning({"weights": {const.CONF_PRICE_WEIGHT: 3.0},
                                                       config_flow.CONF_AFTER_SAVE: config_flow.AFTER_SAVE_CLOSE})
            R.check("the refused flow saves once its row accepts",
                    (closed.get("data") or {}).get(const.CONF_PRICE_WEIGHT) == 7.0, f"{closed!r}"[:300])
        else:
            R.check("an accepting row's output is what the page saves",
                    entry.options.get(const.CONF_PRICE_WEIGHT) == 7.0, f"{dict(entry.options)!r}")


async def options_menus():
    R.section("options: the menu tree")
    Flow = config_flow.HeatPumpOptimizerOptionsFlow
    nodes = config_flow._MENU_NODES
    submenus = [n for n in nodes if isinstance(n, settings_index.Menu)]
    flow, entry, _ = fresh_options()
    top = await flow.async_step_init(None)
    init_entries = [n.step for n in nodes if n.menu == "init"]
    check(
        "opt_init",
        "happy",
        "the first menu offers exactly the init children, at most seven entries, in registry order",
        shows_menu(top, "init")
        and list(top.get("menu_options", {})) == list(settings_index.menu_children(nodes, settings_index.INIT_STEP)) == init_entries
        and len(init_entries) <= 7,
        str(list(top.get("menu_options", {}))),
    )
    options_of = {}
    for menu in submenus:
        shown = await getattr(flow, f"async_step_{menu.step}")(None)
        options_of[menu.step] = list(shown.get("menu_options", {}))
        check(
            "opt_init",
            "happy",
            f"the {menu.step} menu lists its children in order, then Back",
            shows_menu(shown, menu.step)
            and options_of[menu.step]
            == [n.step for n in nodes if n.menu == menu.step] + ["back"],
            str(options_of[menu.step]),
        )
    # every leaf reached exactly once walking from the first menu, depth <= 3
    reached, deepest = [], 0

    def walk(menu_id, depth):
        nonlocal deepest
        deepest = max(deepest, depth)
        for step in (init_entries if menu_id == "init" else options_of[menu_id][:-1]):
            if step in options_of:
                walk(step, depth + 1)
            else:
                reached.append(step)

    walk("init", 1)
    leaves = [p.step for p in config_flow._OPTION_PAGES]
    check(
        "opt_init",
        "happy",
        "every page is reachable from the first menu exactly once, within three levels",
        sorted(reached) == sorted(leaves) and len(set(reached)) == len(reached) and deepest <= 3,
        f"reached={len(reached)} leaves={len(leaves)} depth={deepest}",
    )
    check(
        "opt_init",
        "error",
        "null control: a page dropped from a menu would be caught as unreachable",
        sorted(reached[1:]) != sorted(leaves),
    )
    for menu_id, parent in (("menu_grid", "menu_savings_energy"), ("menu_sensors", "init")):
        flow_b, _, _ = fresh_options()
        await getattr(flow_b, f"async_step_{menu_id}")(None)
        back = await flow_b.async_step_back(None)
        check(
            "opt_init",
            "happy",
            f"Back on {menu_id} shows its parent menu {parent}",
            shows_menu(back, parent),
            f"{back.get('type')}/{back.get('step_id')}",
        )
    # The owner's rename + lift (Part of #201): a Tuya device is the primary
    # pre-fill source and the Modbus package the secondary one, so the entry
    # is labelled for the device, not the transport. The internal key stays
    # ``modbus_prefill`` -- renaming it would orphan every stored entry that
    # answered the page.
    overview = await flow.async_step_menu_overview_setup(None)
    check(
        "opt_init",
        "happy",
        "the pre-fill entry is labelled for any heat pump device, not only Modbus",
        overview.get("menu_options", {}).get("modbus_prefill")
        == "Pre-fill from a heat pump device",
        f"label={overview.get('menu_options', {}).get('modbus_prefill')!r}",
    )
    check(
        "opt_init",
        "happy",
        "modbus_prefill is under menu_overview_setup",
        "modbus_prefill" in overview.get("menu_options", {})
        and "modbus_prefill" not in top.get("menu_options", {}),
        f"overview has it: {'modbus_prefill' in overview.get('menu_options', {})}, "
        f"first menu has it: {'modbus_prefill' in top.get('menu_options', {})}",
    )


async def options_walk():
    """One dialog, six top pages: show each form, submit it, stay in the dialog."""
    R.section("options walk: six top pages, every save through async_update_entry")
    flow, entry, hass = fresh_options()

    # setup_overview is read-only: a picture of the system, saving nothing.
    form = await flow.async_step_setup_overview(None)
    check(
        "opt_setup_overview",
        "happy",
        "the setup overview renders the configured system as text",
        shows(form, "setup_overview")
        and bool(form.get("description_placeholders", {}).get("setup_summary")),
        str(form.get("description_placeholders", {}))[:120],
    )
    hass.config.language = "sv"
    try:
        sv_form = await flow.async_step_setup_overview(None)
    finally:
        del hass.config.language
    sv_summary = sv_form.get("description_placeholders", {}).get("setup_summary", "")
    check(
        "opt_setup_overview",
        "happy",
        "the setup overview is written in the install's language (Swedish hass)",
        "Värmepump" in sv_summary and "Heat pump" not in sv_summary,
        sv_summary[:120],
    )
    result = await submit(flow, "setup_overview", {})
    check(
        "opt_setup_overview",
        "happy",
        "leaving the overview returns to the menu and saves nothing",
        shows_menu(result, "menu_overview_setup") and not entry.options and not hass.config_entries.updated,
        f"options={sorted(entry.options)} updated={hass.config_entries.updated}",
    )

    # comfort: a valid band, a humidity sensor, then the menu again.
    await flow.async_step_comfort(None)
    result = await submit(flow, "comfort", COMFORT_PAGE_ANSWERS)
    check(
        "opt_comfort",
        "happy",
        "a valid comfort page saves and returns to its menu",
        shows_menu(result, "menu_comfort_hot_water")
        and entry.options.get(const.CONF_TARGET_TEMP) == 21.0
        and entry.options.get(const.CONF_INDOOR_HUMIDITY_ENTITY) == "sensor.living_humidity"
        and hass.config_entries.updated == ["opts-1"],
        f"{result.get('type')}/{result.get('step_id')} "
        f"options={sorted(entry.options)[:6]}",
    )

    # hot_water: the same page the initial flow has, with its warning.
    warnings: list[str] = []

    class Capture(logging.Handler):
        def emit(self, record):
            warnings.append(record.getMessage().lower())

    logger = logging.getLogger("heatpump_optimizer.config_flow")
    logger.addHandler(Capture())
    try:
        await flow.async_step_hot_water(None)
        result = await submit(flow, "hot_water", HOT_WATER_PAGE_ANSWERS)
    finally:
        logger.removeHandler(Capture())
    check(
        "opt_hot_water",
        "happy",
        "a valid hot-water page saves and warns about the legionella pair",
        shows_menu(result, "menu_comfort_hot_water")
        and entry.options.get(const.CONF_DHW_SETPOINT) == 52.0
        and any("legionella" in w for w in warnings),
        f"{result.get('type')}/{result.get('step_id')} warned={warnings[:1]}",
    )

    # Optional DHW set-point entity (#408). Unset by default; clearing
    # writes None. Own flows so the page walk below keeps its `flow`.
    _hw_flow, _hw_entry, _ = fresh_options()
    await _hw_flow.async_step_hot_water(None)
    result = await submit(
        _hw_flow,
        "hot_water",
        {
            **HOT_WATER_PAGE_ANSWERS,
            const.CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp",
        },
    )
    check(
        "opt_hot_water",
        "happy",
        "the DHW set-point entity round-trips on the hot_water page",
        shows_menu(result, "menu_comfort_hot_water")
        and _hw_entry.options.get(const.CONF_DHW_SETPOINT_ENTITY) == "number.dhw_sp",
        f"got {_hw_entry.options.get(const.CONF_DHW_SETPOINT_ENTITY)!r}",
    )
    _hw_flow, _hw_entry, _ = fresh_options(
        pre_options={const.CONF_DHW_SETPOINT_ENTITY: "number.dhw_sp"}
    )
    await _hw_flow.async_step_hot_water(None)
    result = await submit(_hw_flow, "hot_water", dict(HOT_WATER_PAGE_ANSWERS))
    check(
        "opt_hot_water",
        "happy",
        "clearing the DHW set-point entity writes None",
        shows_menu(result, "menu_comfort_hot_water")
        and _hw_entry.options.get(const.CONF_DHW_SETPOINT_ENTITY) is None,
        f"got {_hw_entry.options.get(const.CONF_DHW_SETPOINT_ENTITY)!r}",
    )

    await flow.async_step_hot_water_tank(None)
    await submit(flow, "hot_water_tank", HOT_WATER_TANK_ANSWERS)
    await flow.async_step_hot_water_pumps(None)
    await submit(flow, "hot_water_pumps", {})
    await flow.async_step_building(None)
    await submit(flow, "building", BUILDING_PAGE_ANSWERS)
    check(
        "opt_hot_water",
        "happy",
        "cleared entity slots on split pages are written back as None",
        entry.options.get(const.CONF_DHW_INLET_ENTITY) is None
        and entry.options.get(const.CONF_VVC_PUMP_ENTITY) is None
        and entry.options.get(const.CONF_SPACE_PUMP_ENTITY) is None,
        str(
            {
                k: entry.options.get(k)
                for k in (
                    const.CONF_DHW_INLET_ENTITY,
                    const.CONF_VVC_PUMP_ENTITY,
                    const.CONF_SPACE_PUMP_ENTITY,
                )
            }
        ),
    )

    # tuning: the objective weights.
    await flow.async_step_tuning(None)
    result = await submit(flow, "tuning", TUNING_ANSWERS)
    check(
        "opt_tuning",
        "happy",
        "the tuning page saves and returns to its menu",
        shows_menu(result, "menu_savings_energy") and entry.options.get(const.CONF_PRICE_WEIGHT) == 2.0,
        f"{result.get('type')}/{result.get('step_id')} "
        f"price_weight={entry.options.get(const.CONF_PRICE_WEIGHT)}",
    )

    # grid: the fee and tariff page, with its string->int window conversion.
    await flow.async_step_grid(None)
    result = await submit(flow, "grid", GRID_PEAK_ANSWERS)
    await flow.async_step_grid_fees(None)
    await submit(flow, "grid_fees", GRID_FEES_ANSWERS)
    check(
        "opt_grid",
        "happy",
        "the grid page saves, converting the window dropdown to minutes",
        shows_menu(result, "menu_grid")
        # "60" is the default; it is not written for an entry that never
        # stored the window (_omit_unstored_defaults), and runs as 60 absent.
        and entry.options.get(const.CONF_PEAK_TARIFF_WINDOW, const.DEFAULT_PEAK_TARIFF_WINDOW) == 60
        and not isinstance(entry.options.get(const.CONF_PEAK_TARIFF_WINDOW), str)
        and entry.options.get(const.CONF_PEAK_TARIFF_MONTHS) == "nov-feb"
        and entry.options.get(const.CONF_GRID_FEE_ENTITY) is None,
        f"window={entry.options.get(const.CONF_PEAK_TARIFF_WINDOW)!r} "
        f"months={entry.options.get(const.CONF_PEAK_TARIFF_MONTHS)!r}",
    )

    # away: the last top page.
    shown_away = await flow.async_step_away(None)
    shown_away_keys = schema_keys(shown_away)
    check(
        "opt_away",
        "happy",
        "the away page no longer offers helper fields",
        "away_enabled" not in shown_away_keys
        and "away_return_entity" not in shown_away_keys,
        f"keys={sorted(shown_away_keys)}",
    )
    result = await submit(flow, "away", AWAY_ANSWERS)
    check(
        "opt_away",
        "happy",
        "the away page saves temperatures and keeps an optional person",
        shows_menu(result, "menu_comfort_hot_water")
        and entry.options.get(const.CONF_AWAY_TEMPERATURE) == 17.0
        and entry.options.get(const.CONF_AWAY_PRESENCE_ENTITY) == "person.home"
        and const.CONF_AWAY_RETURN_ENTITY not in entry.options,
        f"{result.get('type')}/{result.get('step_id')} "
        f"presence={entry.options.get(const.CONF_AWAY_PRESENCE_ENTITY)!r}",
    )

    # Six pages in, one entry: the saves must have accumulated, not replaced.
    from_every_page = [
        key
        for key in (
            const.CONF_TARGET_TEMP,
            const.CONF_DHW_SETPOINT,
            const.CONF_PRICE_WEIGHT,
            const.CONF_PEAK_TARIFF_MONTHS,
            const.CONF_AWAY_TEMPERATURE,
        )
        if key not in entry.options
    ]
    check(
        "opt_init",
        "happy",
        "five saved top pages accumulate on the entry, not replace each other",
        not from_every_page and len(hass.config_entries.updated) == 9,
        f"missing {from_every_page} updated={len(hass.config_entries.updated)}",
    )

    # The other after-save choice: close the dialog. One create_entry whose
    # data is this page merged into everything saved before it, and the
    # after-save choice itself never persists.
    result = await submit(
        flow,
        "tuning",
        {**TUNING_ANSWERS, const.CONF_PRICE_WEIGHT: 3.0, const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE},
    )
    close_data = {**result.get("data", {}), **result.get("options", {})}
    round_trip_done = (
        result.get("type") == "create_entry"
        and close_data.get(const.CONF_PRICE_WEIGHT) == 3.0
        and close_data.get(const.CONF_TARGET_TEMP) == 21.0
        and close_data.get(const.CONF_AWAY_TEMPERATURE) == 17.0
        and close_data.get(const.CONF_PEAK_TARIFF_MONTHS) == "nov-feb"
        and const.CONF_AFTER_SAVE not in close_data
    )
    check(
        "opt_tuning",
        "happy",
        "'close' merges this page into every page saved before it",
        round_trip_done,
        f"{result.get('type')} keys={len(close_data)} "
        f"after_save_persisted={const.CONF_AFTER_SAVE in close_data}",
    )
    LEDGER.rows["_options_close"] = int(round_trip_done)


async def combi_store_rule() -> None:
    """One rule on a combi store (``comfort_band.combi_store_fault``), seen from every page that can break it.

    An answer that cannot work is refused; a store maximum the hot water needs more than is refused only
    where the save makes it worse, so an upgraded house keeps its page (review of R12-BATCH-R-COMBI, findings 2 and 3).
    """
    house = {
        const.CONF_DHW_ENABLED: True, const.CONF_DHW_SETPOINT: 50.0, const.CONF_DHW_MIN_TEMP: 45.0,
        const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_MANUAL,
        const.CONF_BUFFER_TANK_VOLUME: 265.0, const.CONF_DHW_TANK_VOLUME: 265.0,
    }

    async def save(page: str, stored: dict, change: dict) -> tuple[dict, dict, dict]:
        """(result, errors, options) of one page saved as it is shown but for ``change``."""
        flow, entry, _ = fresh_options(stored)
        form = await getattr(flow, f"async_step_{page}")(None)
        shown = {}
        for marker, field in form["data_schema"].schema.items():
            inner = getattr(getattr(field, "schema", None), "schema", None)
            for key in inner if inner is not None else (marker,):
                default = getattr(key, "default", vol.UNDEFINED)
                suggested = (getattr(key, "description", None) or {}).get("suggested_value")
                if default is not vol.UNDEFINED:
                    shown[str(key)] = default()
                elif suggested is not None:
                    shown[str(key)] = suggested
        result = await submit(flow, page, {**shown, **change, **SAVE_CLOSE})
        said = result, result.get("errors") or {}, result.get("data") or dict(entry.options)
        if said[1]:
            await recover(flow, page, {**shown, **SAVE_CLOSE})
        return said

    layered = {const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED}
    unasked = {const.CONF_COMBI_STORE: const.COMBI_STORE_UNASKED}
    no_valve = {const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_NONE}
    small = {const.CONF_BUFFER_TANK_VOLUME: 35.0, const.CONF_DHW_TANK_VOLUME: 50.0}
    for name, stored, change in (
        ("no throttling valve", {**house, **no_valve}, layered),
        ("under 100 L in both parts", {**house, **small}, layered),
        ("hot water off", {**house, const.CONF_DHW_ENABLED: False}, layered),
        ("the valve removed from a layered store", {**house, **layered}, no_valve),
        ("the valve removed from an unanswered store", {**house, **unasked}, no_valve),
        ("another answer that cannot work either", {**house, **no_valve, **layered},
         {const.CONF_COMBI_STORE: const.COMBI_STORE_UNIFORM}),
    ):
        _res, errors, _opts = await save("building", stored, change)
        check("opt_building", "error", f"a combi store that cannot work is refused, with the reason: {name}",
              errors.get(const.CONF_COMBI_STORE) == "combi_needs_store", str(errors))
    _res, errors, options = await save("building", {**house, **layered}, {
        **no_valve, const.CONF_COMBI_STORE: const.COMBI_STORE_SEPARATE})
    check("opt_building", "happy", "the valve can go when the store is made two separate tanks in the same save",
          not errors and const.CONF_COMBI_STORE not in options, str(errors))
    room = {const.CONF_TANK_ROOM_TEMP: 19.0}
    _res, errors, options = await save("building", {**house, **no_valve, **layered}, room)
    check("opt_building", "happy", "a store that already stands so does not lock the page",
          not errors and options.get(const.CONF_TANK_ROOM_TEMP) == 19.0, str(errors))

    # Effectiveness 0.6, inlet 10, minimum 45: the tap takes 68.3 in the tank.
    weak = {**house, **unasked, const.CONF_COMBI_DHW_EFFECTIVENESS: 0.6}
    at55 = {const.CONF_BUFFER_MAX_TEMP: 55.0}
    _res, errors, options = await save("building", {**weak, **at55}, room)
    check("opt_building", "happy", "an upgraded store too cool for the tap still saves the rest of the page",
          not errors and options.get(const.CONF_TANK_ROOM_TEMP) == 19.0, str(errors))
    _res, errors, _opts = await save("building", {**weak, **at55}, {const.CONF_BUFFER_MAX_TEMP: 60.0})
    check("opt_building", "happy", "raising its maximum part of the way is saved", not errors, str(errors))
    for name, stored, change, needed, top in (
        ("lowered under what the tap takes", weak, at55, "69", "55"),
        ("lowered further", {**weak, **at55}, {const.CONF_BUFFER_MAX_TEMP: 50.0}, "69", "50"),
        ("too low for the type chosen in this save", {**house, **layered, **at55},
         {const.CONF_DHW_COMBI_TANK_TYPE: "external_station"}, "57", "55"),
        ("too low when the store is chosen", {**house, const.CONF_DHW_SETPOINT: 60.0, **at55}, layered, "60", "55"),
    ):
        res, errors, _opts = await save("building", stored, change)
        said = res.get("description_placeholders") or {}
        check("opt_building", "error", f"a store maximum is refused and the needed temperature named: {name}",
              errors.get(const.CONF_BUFFER_MAX_TEMP) == "combi_store_max_below_dhw"
              and (said.get("store_needed"), said.get("store_max")) == (needed, top), f"{errors} {said}")

    # The same rule from the pages of the other settings in the comparison.
    for page, name, stored, change, key, code in (
        ("hot_water", "the minimum raised", {**house, **layered, **at55, const.CONF_DHW_SETPOINT: 55.0},
         {const.CONF_DHW_MIN_TEMP: 50.0}, const.CONF_DHW_MIN_TEMP, "combi_store_max_below_dhw"),
        ("hot_water", "the limit raised", {**house, **layered, **at55},
         {const.CONF_DHW_SETPOINT: 65.0}, const.CONF_DHW_SETPOINT, "combi_store_max_below_dhw"),
        ("hot_water_tank", "colder inlet water", {**weak, const.CONF_BUFFER_MAX_TEMP: 69.0},
         {const.CONF_DHW_INLET_TEMP: 5.0}, const.CONF_DHW_INLET_TEMP, "combi_store_max_below_dhw"),
        ("hot_water_tank", "both parts under 100 L", {**house, **layered, const.CONF_BUFFER_TANK_VOLUME: 35.0},
         {const.CONF_DHW_TANK_VOLUME: 50.0}, const.CONF_DHW_TANK_VOLUME, "combi_needs_store"),
    ):
        res, errors, _opts = await save(page, stored, change)
        check(f"opt_{page}", "error", f"the combi store rule holds on this page too: {name}",
              errors.get(key) == code and "store_needed" in (res.get("description_placeholders") or {}), str(errors))
        res, errors, _opts = await save(page, {**stored, const.CONF_COMBI_STORE: None}, change)
        check(f"opt_{page}", "happy", f"and asks nothing of two separate tanks: {name}", not errors, str(errors))
        res, errors, _opts = await save(page, {**weak, **at55}, {})
        check(f"opt_{page}", "happy", f"nor of an upgraded house saving the page unchanged: {name}", not errors, str(errors))
    async def prefilled(stored: dict) -> dict:
        """The refusal of a pre-fill page's second submit, a 65 °C limit kept."""
        flow, _entry, _ = fresh_options(stored)
        flow._prefill = (None, (const.CONF_DHW_SETPOINT,), {})
        said = await flow.async_step_modbus_prefill({const.CONF_DHW_SETPOINT: 65.0})
        if said.get("errors"):
            await recover(flow, "modbus_prefill", {const.CONF_DHW_SETPOINT: 55.0, **SAVE_CLOSE})
        return said

    pre, null = await prefilled({**house, **layered, **at55}), await prefilled({**house, **at55})
    check("opt_modbus_prefill", "error", "a pre-filled limit above the combi store's maximum is refused, and the needed temperature named",
          (pre.get("errors") or {}).get("base") == "combi_store_max_below_dhw"
          and (pre.get("description_placeholders") or {}).get("store_needed") == "65" and not null.get("errors"),
          f"{pre.get('errors')} {null.get('errors')}")

    # The pump's outlet limit is a fact about the pump: a note, never a refusal (design R12-OWNER-COMBI-LAYERED, section 3).
    limited = {**weak, const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0}
    for page in sorted(config_flow.comfort_band.COMBI_STORE_PAGES):
        notes = []
        for stored in (limited, weak, {**limited, const.CONF_COMBI_STORE: None}):
            flow, _e, _ = fresh_options(stored)
            form = await getattr(flow, f"async_step_{page}")(None)
            notes.append((form.get("description_placeholders") or {}).get("combi_note"))
        check(f"opt_{page}", "happy", "a store the outlet limit holds too cool for the tap is noted, others are not",
              all(n in notes[0] for n in ("55 °C", "37 °C", "69 °C")) and notes[1:] == ["", ""], str(notes))
    _res, errors, _opts = await save("thermal_model", weak, {const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55.0})
    check("opt_thermal_model", "happy", "a true outlet limit is saved", not errors, str(errors))

    root = pathlib.Path(config_flow.__file__).parent
    for path in (root / "strings.json", *sorted((root / "translations").glob("*.json"))):
        options = json.loads(path.read_text(encoding="utf-8"))["options"]
        words = options["error"]["combi_store_max_below_dhw"]
        noted = [page for page in config_flow.comfort_band.COMBI_STORE_PAGES if "{combi_note}" in options["step"][page]["description"]]
        check("opt_building", "error", f"{path.name}: the reasons are there, name the needed temperature, and leak no share",
              options["error"].get("combi_needs_store") and "69" in words.format(store_needed="69", store_max="55")
              and len(noted) == len(config_flow.comfort_band.COMBI_STORE_PAGES)
              and (path.stem == "strings" or path.stem in config_flow.comfort_band.COMBI_STORE_NOTE)
              and not re.search(r"\(\w+ 0([.,]7)?\)", path.read_text(encoding="utf-8")), f"{words} {noted}")


async def options_advanced_pages():
    """The seven advanced pages, each on its own entry (they seed their own)."""
    R.section("options: the advanced pages")

    # entities: cleared slots stick as None, identity re-derives, and other pages survive.
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    quiet_session = FakeSession([TIBBER_VIEWER_OK])
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: quiet_session
    flow, entry, _ = fresh_options(
        pre_options={
            const.CONF_PV_PRODUCTION_ENTITY: "sensor.pv",
            const.CONF_AWAY_PRESENCE_ENTITY: "person.home",
            const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.stove",
        }
    )
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {})
    check(
        "opt_entities",
        "happy",
        "an entities save does not probe Tibber and cleared slots stick as None",
        shows_menu(result, "menu_sensors")
        and entry.options.get(const.CONF_INDOOR_TEMP_ENTITY) is None
        and entry.options.get(const.CONF_HEAT_PUMP_SWITCH_ENTITY) is None
        and quiet_session.posts == 0,
        f"indoor={entry.options.get(const.CONF_INDOOR_TEMP_ENTITY)!r} "
        f"posts={quiet_session.posts}",
    )
    # D10-s1-01: the cleared indoor sensor was part of the plant's identity.
    check(
        "opt_entities",
        "happy",
        "an identity slot edited here re-derives the unique id (D10-s1-01)",
        entry.unique_id
        == config_flow.entry_identity({**entry.data, **entry.options})
        != config_flow.entry_identity(BASE_ENTRY_DATA),
        f"unique_id={entry.unique_id!r}",
    )
    flow_close, entry_close, _ = fresh_options()
    await flow_close.async_step_entities(None)
    await submit(
        flow_close,
        "entities",
        {const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE},
    )
    check(
        "opt_entities",
        "happy",
        "and so does the same edit saved with close (D10-s1-01)",
        entry_close.unique_id
        == config_flow.entry_identity(
            {
                **entry_close.data,
                const.CONF_INDOOR_TEMP_ENTITY: None,
                const.CONF_HEAT_PUMP_SWITCH_ENTITY: None,
            }
        )
        != config_flow.entry_identity(BASE_ENTRY_DATA),
        f"unique_id={entry_close.unique_id!r}",
    )
    check(
        "opt_entities",
        "happy",
        "other pages' entities survive an entities-page save",
        entry.options.get(const.CONF_PV_PRODUCTION_ENTITY) == "sensor.pv"
        and entry.options.get(const.CONF_AWAY_PRESENCE_ENTITY) == "person.home"
        and entry.options.get(const.CONF_EXTERNAL_HEAT_ENTITY) == "binary_sensor.stove",
        str(
            {
                k: entry.options.get(k)
                for k in (
                    const.CONF_PV_PRODUCTION_ENTITY,
                    const.CONF_AWAY_PRESENCE_ENTITY,
                    const.CONF_EXTERNAL_HEAT_ENTITY,
                )
            }
        ),
    )

    # Optional space set-point entity + unit (#408). Unset by default;
    # clearing writes None; the unit is a declaration, never a recommendation.
    flow, entry, _ = fresh_options()
    await flow.async_step_entities(None)
    result = await submit(
        flow,
        "entities",
        {
            const.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
        },
    )
    check(
        "opt_entities",
        "happy",
        "the space set-point entity and unit round-trip on the entities page",
        shows_menu(result, "menu_sensors")
        and entry.options.get(const.CONF_SPACE_SETPOINT_ENTITY) == "number.space_sp"
        and entry.options.get(const.CONF_SPACE_SETPOINT_UNIT) == "flow",
        f"entity={entry.options.get(const.CONF_SPACE_SETPOINT_ENTITY)!r} "
        f"unit={entry.options.get(const.CONF_SPACE_SETPOINT_UNIT)!r}",
    )
    flow, entry, _ = fresh_options(
        pre_options={
            const.CONF_SPACE_SETPOINT_ENTITY: "number.space_sp",
            const.CONF_SPACE_SETPOINT_UNIT: "flow",
        }
    )
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {})
    check(
        "opt_entities",
        "happy",
        "clearing the space set-point entity writes None",
        shows_menu(result, "menu_sensors")
        and entry.options.get(const.CONF_SPACE_SETPOINT_ENTITY) is None,
        f"got {entry.options.get(const.CONF_SPACE_SETPOINT_ENTITY)!r}",
    )
    config_flow.async_get_clientsession = real

    # building: the plumbing page, clearable entities, and one validated
    # field (#398) -- see below.
    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(flow, "building", BUILDING_PAGE_ANSWERS)
    check(
        "opt_building",
        "happy",
        "the building page saves to its menu, clearing its entity slots",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_BUFFER_TANK_VOLUME) == 250.0
        and entry.options.get(const.CONF_MIXING_VALVE_TARGET_ENTITY) is None
        and entry.options.get(const.CONF_WOOD_TANK_TOP_ENTITY) is None
        and entry.options.get(const.CONF_VALVE_OUTLET_TEMP_ENTITY) is None,
        f"valve={entry.options.get(const.CONF_MIXING_VALVE_TARGET_ENTITY)!r} "
        f"wood_top={entry.options.get(const.CONF_WOOD_TANK_TOP_ENTITY)!r}",
    )
    check(
        "opt_building",
        "happy",
        "the 'indoor' write-target kind round-trips through the page (#398)",
        # 'indoor' is the default, so an entry that never stored the kind
        # runs with it absent rather than having it written.
        not result.get("errors")
        and entry.options.get(
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND,
            const.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND,
        )
        == config_flow.mixing_valve.WRITE_TARGET_INDOOR,
        str(entry.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)),
    )

    # 'flow' needs the two-zone model, whose absence is what the owner's
    # entry has by default here -- catch it rather than saving it silently.
    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: (
                config_flow.mixing_valve.WRITE_TARGET_FLOW
            ),
        },
    )
    check(
        "opt_building",
        "error",
        "'flow' without the two-zone model is refused, not saved (#398)",
        shows(result, "building")
        and result.get("errors", {}).get(
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND
        )
        == "flow_target_needs_two_zone"
        and not entry.options,
        f"errors={result.get('errors')} options={sorted(entry.options)}",
    )
    await recover(flow, "building", {**BUILDING_PAGE_ANSWERS, **SAVE_CLOSE})

    # With the two-zone model present, the same choice saves.
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0}
    )
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: (
                config_flow.mixing_valve.WRITE_TARGET_FLOW
            ),
        },
    )
    check(
        "opt_building",
        "happy",
        "'flow' with the two-zone model configured saves cleanly (#398)",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)
        == config_flow.mixing_valve.WRITE_TARGET_FLOW,
        f"options={entry.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)!r}",
    )

    # D12-01: the guard must derive two-zone the way the model does, not from
    # the mass-key presence. Setting two_zone_mode="off" with the (unerasable) zone
    # keys still present is single-zone to ThermalParameters.from_config, so a
    # "flow" target must be refused -- not saved and then silently no-op'd
    # every cycle by _command_valve_target's own two-zone guard.
    flow, entry, _ = fresh_options(
        pre_options={
            const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0,
            const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
            const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF,
        }
    )
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: (
                config_flow.mixing_valve.WRITE_TARGET_FLOW
            ),
        },
    )
    check(
        "opt_building",
        "error",
        "'flow' with two_zone_mode=off is refused even with zone keys present (D12-01)",
        shows(result, "building")
        and result.get("errors", {}).get(
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND
        )
        == "flow_target_needs_two_zone"
        and const.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in entry.options,
        f"errors={result.get('errors')} options={sorted(entry.options)}",
    )
    await recover(flow, "building", {**BUILDING_PAGE_ANSWERS, **SAVE_CLOSE})

    # Null control: an explicit two_zone_mode="on" is two-zone to the model
    # even without the mass keys, so "flow" saves cleanly under it -- the fix
    # tracks the model's override, it does not just refuse on key absence.
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON}
    )
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: (
                config_flow.mixing_valve.WRITE_TARGET_FLOW
            ),
        },
    )
    check(
        "opt_building",
        "happy",
        "'flow' with two_zone_mode=on saves cleanly even without zone keys (D12-01)",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)
        == config_flow.mixing_valve.WRITE_TARGET_FLOW,
        f"options={entry.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)!r}",
    )

    # R10-TWO-ZONE-HHL: on a two-zone house every reader of the whole-house
    # heat loss takes the zones' loss instead, so the thermal page does not
    # offer it as a setting there. D17-s1-03: the same holds for the
    # whole-house mass, which two zones replace with the floors' masses.
    # Null control: single zone still shows both.
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON}
    )
    two_zone_keys = schema_keys(await flow.async_step_thermal_model(None))
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF}
    )
    one_zone_keys = schema_keys(await flow.async_step_thermal_model(None))
    check(
        "opt_thermal_model",
        "happy",
        "a two-zone entry is not offered the whole-house heat loss or mass; a "
        "single-zone one is (R10-TWO-ZONE-HHL, D17-s1-03)",
        const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT not in two_zone_keys
        and const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT in one_zone_keys
        and const.CONF_HOUSE_THERMAL_MASS not in two_zone_keys
        and const.CONF_HOUSE_THERMAL_MASS in one_zone_keys
        and const.CONF_SLAB_THERMAL_MASS in two_zone_keys,
        f"two={sorted(two_zone_keys)} one={sorted(one_zone_keys)}",
    )
    # Hidden, not cleared: a two-zone save keeps the stored figure, so an
    # entry switched back to one zone finds its own value again.
    flow, entry, _ = fresh_options(pre_options={
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
        const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.31,
        const.CONF_HOUSE_THERMAL_MASS: 9.5,
    })
    await flow.async_step_thermal_model(None)
    await submit(flow, "thermal_model", {const.CONF_SLAB_THERMAL_MASS: 12.0})
    check(
        "opt_thermal_model",
        "happy",
        "a two-zone thermal-page save keeps the hidden whole-house heat loss "
        "and mass (R10-TWO-ZONE-HHL, D17-s1-03)",
        entry.options.get(const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT) == 0.31
        and entry.options.get(const.CONF_HOUSE_THERMAL_MASS) == 9.5
        and entry.options.get(const.CONF_SLAB_THERMAL_MASS) == 12.0,
        f"options={dict(entry.options)}",
    )

    # #1067: pricing the curve lift is for a direct plant. Behind a
    # throttling valve the tank temperature already is the priced flow, so
    # the page refuses the pair rather than saving a switch that does nothing.
    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_MANUAL,
            const.CONF_FLOW_CURVE_COP_ENABLED: True,
        },
    )
    check(
        "opt_building",
        "error",
        "the flow-curve lift with a throttling valve is refused, not saved (#1067)",
        shows(result, "building")
        and result.get("errors", {}).get(const.CONF_FLOW_CURVE_COP_ENABLED)
        == "flow_curve_needs_direct_plant"
        and not entry.options,
        f"errors={result.get('errors')} options={sorted(entry.options)}",
    )
    await recover(flow, "building", {**BUILDING_PAGE_ANSWERS, **SAVE_CLOSE})
    # R12-OWNER-COMBI-LAYERED: a store maximum below the hot-water set-point
    # is refused on a combi store.
    flow, entry, _ = fresh_options({const.CONF_DHW_ENABLED: True, const.CONF_DHW_SETPOINT: 55.0})
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_MANUAL,
            const.CONF_BUFFER_TANK_VOLUME: 252.0,
            const.CONF_BUFFER_MAX_TEMP: 50.0,
            const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED,
        },
    )
    check(
        "opt_building",
        "error",
        "a combi store whose buffer max is below the hot-water set-point is refused",
        shows(result, "building")
        and result.get("errors", {}).get(const.CONF_BUFFER_MAX_TEMP) == "combi_store_max_below_dhw"
        and const.CONF_COMBI_STORE not in entry.options,
        f"errors={result.get('errors')} options={sorted(entry.options)}",
    )
    await recover(flow, "building", {**BUILDING_PAGE_ANSWERS, **SAVE_CLOSE})
    await combi_store_rule()
    # Null control: a valid combi store is saved, writes share 0.7 for uniform
    # and resets to 0.0 when switched back to layered or tank_in_tank (F4b).
    flow, entry, _ = fresh_options({const.CONF_DHW_ENABLED: True})
    await flow.async_step_building(None)
    await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_MANUAL,
            const.CONF_BUFFER_TANK_VOLUME: 252.0,
            const.CONF_COMBI_STORE: const.COMBI_STORE_UNIFORM,
            const.CONF_DHW_COMBI_TANK_TYPE: "external_station",
            const.CONF_COMBI_DHW_EFFECTIVENESS: 0.85,
            const.CONF_COMBI_POTABLE_VOLUME_L: 40.0,
        },
    )
    saved = dict(entry.options)
    check(
        "opt_building",
        "happy",
        "a uniform combi store writes share 0.7 and changed type writes its preset",
        saved.get(const.CONF_COMBI_STORE) == const.COMBI_STORE_UNIFORM
        and saved.get(const.CONF_COMBI_CHARGE_BELOW) == const.COMBI_CHARGE_BELOW_UNIFORM
        and saved.get(const.CONF_COMBI_DHW_EFFECTIVENESS) == 0.75
        and saved.get(const.CONF_COMBI_POTABLE_VOLUME_L) == 0.0
        and config_flow.ThermalParameters.from_config({**BASE_ENTRY_DATA, **saved}).one_store,
        f"options={saved}",
    )
    flow, entry, _ = fresh_options(saved)
    await flow.async_step_building(None)
    await submit(flow, "building", {**BUILDING_PAGE_ANSWERS, **saved, const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED})
    _back_layered = dict(entry.options)
    flow, entry, _ = fresh_options(saved)
    await flow.async_step_building(None)
    await submit(flow, "building", {**BUILDING_PAGE_ANSWERS, **saved, const.CONF_COMBI_STORE: const.COMBI_STORE_TANK_IN_TANK})
    _back_tit = dict(entry.options)
    flow, entry, _ = fresh_options(saved)
    await flow.async_step_building(None)
    await submit(flow, "building", {**BUILDING_PAGE_ANSWERS, **saved, const.CONF_COMBI_STORE: const.COMBI_STORE_SEPARATE})
    _back_sep = dict(entry.options)
    check(
        "opt_building",
        "happy",
        "switching combi_store back to layered or tank_in_tank writes share 0.0; separate clears both (F4b)",
        _back_layered.get(const.CONF_COMBI_CHARGE_BELOW) == 0.0
        and _back_tit.get(const.CONF_COMBI_CHARGE_BELOW) == 0.0
        and const.CONF_COMBI_STORE not in _back_sep
        and const.CONF_COMBI_CHARGE_BELOW not in _back_sep,
        f"layered={_back_layered.get(const.CONF_COMBI_CHARGE_BELOW)} tit={_back_tit.get(const.CONF_COMBI_CHARGE_BELOW)} sep={_back_sep.get(const.CONF_COMBI_STORE)}",
    )
    combi_store = {
        const.CONF_DHW_ENABLED: True,
        const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_MANUAL,
        const.CONF_BUFFER_TANK_VOLUME: 252.0,
        const.CONF_COMBI_STORE: const.COMBI_STORE_LAYERED,
        const.CONF_DHW_COMBI_TANK_TYPE: "external_station",
    }
    combi_saves = {}
    for kind in ("external_station", const.DEFAULT_DHW_COMBI_TANK_TYPE):
        flow, entry, _ = fresh_options(combi_store)
        await flow.async_step_building(None)
        await submit(flow, "building", {
            **BUILDING_PAGE_ANSWERS, **combi_store, const.CONF_DHW_COMBI_TANK_TYPE: kind,
            const.CONF_COMBI_DHW_EFFECTIVENESS: 0.6, const.CONF_COMBI_POTABLE_VOLUME_L: 12.0})
        # Read as the model does: a value equal to an unstored default is omitted.
        combi_saves[kind] = (entry.options.get(const.CONF_DHW_COMBI_TANK_TYPE),
                             entry.options.get(const.CONF_COMBI_DHW_EFFECTIVENESS,
                                               const.DEFAULT_COMBI_DHW_EFFECTIVENESS),
                             entry.options.get(const.CONF_COMBI_POTABLE_VOLUME_L,
                                               const.DEFAULT_COMBI_POTABLE_VOLUME_L))
    preset = const.COMBI_TANK_PRESETS[const.DEFAULT_DHW_COMBI_TANK_TYPE]
    check(
        "opt_building",
        "happy",
        "a kept combi type keeps its edited numbers; a changed one writes its preset (#3225)",
        combi_saves == {"external_station": ("external_station", 0.6, 12.0),
                        const.DEFAULT_DHW_COMBI_TANK_TYPE: (const.DEFAULT_DHW_COMBI_TANK_TYPE,
                                                            preset.effectiveness, preset.potable_volume_l)},
        f"saved={combi_saves}",
    )

    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {**BUILDING_PAGE_ANSWERS, const.CONF_FLOW_CURVE_COP_ENABLED: True},
    )
    check(
        "opt_building",
        "happy",
        "the flow-curve lift with no valve saves cleanly (#1067)",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_FLOW_CURVE_COP_ENABLED) is True,
        f"options={entry.options.get(const.CONF_FLOW_CURVE_COP_ENABLED)!r}",
    )

    _WOOD_BLOCK = {
        const.CONF_WOOD_TANK_TOP_ENTITY,
        const.CONF_WOOD_PRICE_SEK_M3,
        const.CONF_EXTERNAL_HEAT_ENABLED,
        const.CONF_WOOD_TYPE,
        const.CONF_WOOD_PACKING,
        const.CONF_WOOD_FURNACE_EFFICIENCY,
    }
    flow, entry, _ = fresh_options()
    shown = await flow.async_step_building(None)
    empty_keys = schema_keys(shown)
    check(
        "opt_building",
        "happy",
        "empty building schema is toggle-only for wood",
        const.CONF_WOOD_FURNACE_ENABLED in empty_keys
        and not (_WOOD_BLOCK & empty_keys),
        f"keys={sorted(empty_keys)}",
    )
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}
    )
    shown = await flow.async_step_building(None)
    infer_keys = schema_keys(shown)
    check(
        "opt_building",
        "happy",
        "a stored top probe infers the wood block on",
        _WOOD_BLOCK <= infer_keys,
        f"keys={sorted(infer_keys)}",
    )
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_WOOD_TANK_VOLUME: 500.0}
    )
    shown = await flow.async_step_building(None)
    vol_keys = schema_keys(shown)
    check(
        "opt_building",
        "happy",
        "500 L volume alone stays toggle-only",
        const.CONF_WOOD_FURNACE_ENABLED in vol_keys
        and not (_WOOD_BLOCK & vol_keys),
        f"keys={sorted(vol_keys)}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {const.CONF_WOOD_FURNACE_ENABLED: True},
    )
    check(
        "opt_building",
        "happy",
        "submitting the toggle on persists it",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_WOOD_FURNACE_ENABLED) is True,
        f"{result.get('type')}/{result.get('step_id')} "
        f"enabled={entry.options.get(const.CONF_WOOD_FURNACE_ENABLED)!r}",
    )
    # The block is judged over the submit merged onto the stored config: a
    # stored probe rendered it on, so emptying that probe with no toggle in
    # the submit keeps the block on as the explicit flag, the probe cleared.
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}
    )
    await flow.async_step_building(None)
    result = await submit(flow, "building", {const.CONF_WOOD_TANK_VOLUME: 600.0})
    check(
        "opt_building",
        "happy",
        "emptying the probe that rendered the wood block saves the block on as the explicit flag",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_WOOD_FURNACE_ENABLED) is True
        and entry.options.get(const.CONF_WOOD_TANK_TOP_ENTITY) is None,
        f"options={dict(entry.options)}",
    )
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_WOOD_FURNACE_ENABLED: True}
    )
    shown = await flow.async_step_building(None)
    on_keys = schema_keys(shown)
    check(
        "opt_building",
        "happy",
        "toggle on shows probes, detection, type, packing, price, efficiency",
        _WOOD_BLOCK <= on_keys
        and const.CONF_WOOD_TANK_VOLUME in on_keys
        and const.CONF_DHW_WOOD_COIL_ENABLED in on_keys
        and const.CONF_EXTERNAL_HEAT_ENTITY in on_keys
        and const.CONF_EXTERNAL_HEAT_MIN_RISE in on_keys
        and const.CONF_EXTERNAL_HEAT_DECAY_MINUTES in on_keys,
        f"keys={sorted(on_keys)}",
    )
    # R11-OUTSIDE-HYBRID-SOURCE-P4 (design D7 / w6a): hybrid mode refuses
    # wood furnace (explicit toggle or pre-toggle wood probe) and missing valve,
    # and saves cleanly once wood is off and a throttling valve is present.
    _hy_building = {
        **BUILDING_PAGE_ANSWERS,
        const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_MANUAL,
        const.CONF_BUFFER_TANK_VOLUME: 750.0,
        const.CONF_HYBRID_SOURCE_ENABLED: True,
    }
    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {**_hy_building, const.CONF_WOOD_FURNACE_ENABLED: True},
    )
    check(
        "opt_building",
        "error",
        "hybrid source with wood furnace enabled is refused without saving",
        shows(result, "building")
        and (result.get("errors") or {}).get(const.CONF_HYBRID_SOURCE_ENABLED)
        == "hybrid_with_wood"
        and const.CONF_HYBRID_SOURCE_ENABLED not in entry.options,
        f"{result.get('errors')} opts={dict(entry.options)}",
    )
    _hy_saved = await recover(
        flow,
        "building",
        {**_hy_building, const.CONF_WOOD_FURNACE_ENABLED: False, **SAVE_CLOSE},
    )
    flow_ok, entry_ok, _ = fresh_options()
    await flow_ok.async_step_building(None)
    _hy_menu = await submit(
        flow_ok,
        "building",
        {**_hy_building, const.CONF_WOOD_FURNACE_ENABLED: False},
    )
    check(
        "opt_building",
        "happy",
        "hybrid source with wood off and mixing valve saves",
        (_hy_saved.get("data") or {}).get(const.CONF_HYBRID_SOURCE_ENABLED) is True
        and shows_menu(_hy_menu, "menu_heating_building")
        and entry_ok.options.get(const.CONF_HYBRID_SOURCE_ENABLED) is True,
        f"data={(_hy_saved.get('data') or {}).get(const.CONF_HYBRID_SOURCE_ENABLED)!r} "
        f"opts={entry_ok.options.get(const.CONF_HYBRID_SOURCE_ENABLED)!r}",
    )
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top"}
    )
    await flow.async_step_building(None)
    _hy_inferred = {
        k: v for k, v in _hy_building.items() if k != const.CONF_WOOD_FURNACE_ENABLED
    }
    _hy_inferred[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.wood_top"
    result = await submit(flow, "building", _hy_inferred)
    check(
        "opt_building",
        "error",
        "hybrid source with inferred wood (stored top probe, toggle unset) is refused",
        shows(result, "building")
        and (result.get("errors") or {}).get(const.CONF_HYBRID_SOURCE_ENABLED)
        == "hybrid_with_wood"
        and const.CONF_HYBRID_SOURCE_ENABLED not in entry.options,
        f"{result.get('errors')} opts={dict(entry.options)}",
    )
    await recover(
        flow,
        "building",
        {
            **_hy_building,
            const.CONF_WOOD_FURNACE_ENABLED: False,
            const.CONF_WOOD_TANK_TOP_ENTITY: None,
            **SAVE_CLOSE,
        },
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_building(None)
    result = await submit(
        flow,
        "building",
        {
            **BUILDING_PAGE_ANSWERS,
            const.CONF_MIXING_VALVE_MODE: config_flow.mixing_valve.MODE_NONE,
            const.CONF_HYBRID_SOURCE_ENABLED: True,
        },
    )
    check(
        "opt_building",
        "error",
        "hybrid source without mixing valve is refused as hybrid_needs_valve",
        shows(result, "building")
        and (result.get("errors") or {}).get(const.CONF_HYBRID_SOURCE_ENABLED)
        == "hybrid_needs_valve"
        and const.CONF_HYBRID_SOURCE_ENABLED not in entry.options,
        f"{result.get('errors')} opts={dict(entry.options)}",
    )
    await recover(
        flow,
        "building",
        {**_hy_building, const.CONF_WOOD_FURNACE_ENABLED: False, **SAVE_CLOSE},
    )
    flow, entry, _ = fresh_options()
    shown = await flow.async_step_learning(None)
    learn_keys = schema_keys(shown)
    check(
        "opt_learning",
        "happy",
        "learning schema has no external_heat detection keys",
        const.CONF_EXTERNAL_HEAT_ENABLED not in learn_keys
        and const.CONF_EXTERNAL_HEAT_ENTITY not in learn_keys,
        f"keys={sorted(learn_keys)}",
    )

    # thermal_model: the presence-hazard page. A no-op save keeps the
    # questionnaire armed; editing a derived number disarms it.
    stored_mass = BASE_ENTRY_DATA[const.CONF_HOUSE_THERMAL_MASS]
    flow, entry, _ = fresh_options()
    await flow.async_step_thermal_model(None)
    result = await submit(
        flow,
        "thermal_model",
        {
            const.CONF_HOUSE_THERMAL_MASS: stored_mass,
            const.CONF_HEAT_PUMP_MAX_POWER: 5.0,
            const.CONF_HEAT_PUMP_MIN_POWER: 1.0,
        },
    )
    check(
        "opt_thermal_model",
        "happy",
        "re-submitting the derived values as they are keeps the preset armed",
        shows_menu(result, "menu_thermal_model")
        and const.CONF_BUILDING_PRESET_ENABLED not in entry.options,
        f"preset={entry.options.get(const.CONF_BUILDING_PRESET_ENABLED)!r}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_thermal_model(None)
    result = await submit(
        flow, "thermal_model", {const.CONF_HOUSE_THERMAL_MASS: stored_mass + 2.0}
    )
    check(
        "opt_thermal_model",
        "happy",
        "editing a derived number disarms the questionnaire",
        shows_menu(result, "menu_thermal_model")
        and entry.options.get(const.CONF_BUILDING_PRESET_ENABLED) is False
        and entry.options.get(const.CONF_HOUSE_THERMAL_MASS) == stored_mass + 2.0,
        f"preset={entry.options.get(const.CONF_BUILDING_PRESET_ENABLED)!r}",
    )
    # The zones page saves through the thermal sequence too (its own row of
    # ``_SAVES``): a zone value the questionnaire derives, edited here,
    # disarms it, and the sequence's part-load refusal holds on this page.
    # Design choice: the refusal is judged on the submit, whichever page.
    flow, entry, _ = fresh_options({const.CONF_BUILDING_PRESET_ENABLED: True})
    await flow.async_step_thermal_model_zones(None)
    result = await submit(flow, "thermal_model_zones", {const.CONF_UPPER_FLOOR_THERMAL_MASS: 7.5})
    check(
        "opt_thermal_model_zones",
        "happy",
        "editing a derived zone value on the zones page disarms the questionnaire",
        shows_menu(result, "menu_thermal_model")
        and entry.options.get(const.CONF_BUILDING_PRESET_ENABLED) is False
        and entry.options.get(const.CONF_UPPER_FLOOR_THERMAL_MASS) == 7.5,
        f"options={dict(entry.options)}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_thermal_model_zones(None)
    result = await submit(flow, "thermal_model_zones", {const.CONF_UPPER_FLOOR_THERMAL_MASS: 7.5,
                                                        const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 1.0})
    check(
        "opt_thermal_model_zones",
        "error",
        "a part-load derate past its band's limit refuses the zones page's save",
        shows(result, "thermal_model_zones")
        and result.get("errors") == {const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: "partload_derate_above_limit"}
        and not entry.options,
        f"errors={result.get('errors')} options={dict(entry.options)}",
    )
    await recover(flow, "thermal_model_zones", {const.CONF_UPPER_FLOOR_THERMAL_MASS: 7.5, **SAVE_CLOSE})
    # The performance map (#4002, Markus8510): a malformed map is refused on
    # its field at save and nothing is stored; a valid one saves as typed.
    flow, entry, _ = fresh_options()
    await flow.async_step_thermal_model(None)
    ragged = await submit(flow, "thermal_model", {const.CONF_COP_MAP: "-7 2\n35 2 3 4\n55 1 2\n"})
    stored_after_refusal = const.CONF_COP_MAP in entry.options
    good_map = "-7 2\n35 2.0 3.0\n55 1.5 2.2\n"
    saved = await submit(flow, "thermal_model", {const.CONF_COP_MAP: good_map,
                                                 const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
    saved_map = {**entry.options, **(saved.get("data") or {})}.get(const.CONF_COP_MAP)
    check(
        "opt_thermal_model",
        "happy",
        "a malformed performance map is refused on its field and not stored; the corrected one saves",
        (ragged.get("errors") or {}).get(const.CONF_COP_MAP) == "cop_map_ragged"
        and not stored_after_refusal
        and saved.get("type") == "create_entry"
        and saved_map == good_map,
        f"errors={ragged.get('errors')!r} type={saved.get('type')!r} saved={saved_map!r}",
    )
    text_fields = {f.key: f.widget.config for f in config_flow._OPTION_FIELDS
                   if f.key in (const.CONF_COP_MAP, const.CONF_GRID_FEE_RULES)}
    check(
        "opt_thermal_model",
        "happy",
        "the performance map and the grid-fee rules are multiline text fields",
        text_fields == {const.CONF_COP_MAP: {"type": "text", "multiline": True},
                        const.CONF_GRID_FEE_RULES: {"type": "text", "multiline": True}},
        f"{text_fields!r}",
    )

    # building_preset: the questionnaire, options-side. Enabling it derives
    # physics from the answers; disabling it leaves the numbers alone.
    flow, entry, _ = fresh_options()
    await flow.async_step_building_preset(None)
    result = await submit(
        flow,
        "building_preset",
        {
            **QUESTIONNAIRE_ANSWERS,
            const.CONF_HEATED_AREA: 160.0,
            const.CONF_WINDOW_AREA: 12.0,
            const.CONF_BUILDING_PRESET_ENABLED: True,
        },
    )
    check(
        "opt_building_preset",
        "happy",
        "enabling the preset derives physics from the answers",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_BUILDING_PRESET_ENABLED) is True
        and const.CONF_HOUSE_THERMAL_MASS in entry.options
        and entry.options[const.CONF_HOUSE_THERMAL_MASS] != stored_mass,
        f"derived={entry.options.get(const.CONF_HOUSE_THERMAL_MASS)!r} "
        f"stored={stored_mass!r}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_building_preset(None)
    result = await submit(
        flow,
        "building_preset",
        {**QUESTIONNAIRE_ANSWERS, const.CONF_BUILDING_PRESET_ENABLED: False},
    )
    check(
        "opt_building_preset",
        "happy",
        "a disabled preset saves the answers without deriving physics",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_BUILDING_PRESET_ENABLED) is False
        and const.CONF_HOUSE_THERMAL_MASS not in entry.options,
        f"mass={entry.options.get(const.CONF_HOUSE_THERMAL_MASS)!r}",
    )

    # solar_pv, learning, heat_curve: plain pages, each clearing its own.
    flow, entry, _ = fresh_options()
    await flow.async_step_solar_pv(None)
    flow.hass.states.set("sensor.export_price", FakeState("0.4", attributes={"unit_of_measurement": "SEK/kWh"}))
    result = await submit(flow, "solar_pv", SOLAR_ANSWERS)
    check(
        "opt_solar_pv",
        "happy",
        "the solar page saves, clearing an absent production entity",
        shows_menu(result, "menu_savings_energy")
        and entry.options.get(const.CONF_PV_PEAK_KW) == 8.5
        and entry.options.get(const.CONF_PV_PRODUCTION_ENTITY) is None
        and entry.options.get(const.CONF_PV_EXPORT_PRICE_ENTITY) == "sensor.export_price",
        f"production={entry.options.get(const.CONF_PV_PRODUCTION_ENTITY)!r}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_learning(None)
    result = await submit(flow, "learning", LEARNING_ANSWERS)
    check(
        "opt_learning",
        "happy",
        "the learning page saves its watchdogs and does not carry detection",
        shows_menu(result, "menu_learning_system")
        and entry.options.get(const.CONF_SYSID_ENABLED) is True
        and const.CONF_EXTERNAL_HEAT_ENABLED not in entry.options,
        f"external={entry.options.get(const.CONF_EXTERNAL_HEAT_ENTITY)!r} "
        f"sysid={entry.options.get(const.CONF_SYSID_ENABLED)!r}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_heat_curve(None)
    result = await submit(flow, "heat_curve", HEAT_CURVE_ANSWERS)
    check(
        "opt_heat_curve",
        "happy",
        "the heat curve page saves its MQTT wiring",
        shows_menu(result, "menu_heating_building")
        and entry.options.get(const.CONF_ECL110_COMMAND_TOPIC) == "ecl/cmd"
        # 1.5 h is the default: unwritten for an entry that never stored it.
        and entry.options.get(
            const.CONF_ECL110_PID_TIME_CONSTANT, const.DEFAULT_ECL110_PID_TIME_CONSTANT
        ) == 1.5,
        str({k: entry.options.get(k) for k in HEAT_CURVE_ANSWERS}),
    )

    # R10-GENERIC-HEAT-CURVE: the offset entity's refusals. T2 is a
    # plausibility check over the entity's own range; the collision refusal
    # holds on whichever page saves the second half (ghc-r03).
    from harness import FakeState as _ghc_fs
    _offset = "number.heating_offset"
    for _label, _attrs, _want in (
        ("an offset whose range includes 0 saves", {"min": -20.0, "max": 20.0}, None),
        ("an entity whose own range excludes 0 is refused (T2)", {"min": 20.0, "max": 70.0},
         "heat_curve_not_offset"),
        ("an entity with no state at save time is not judged at save (ghc-r08)", None, None),
    ):
        flow, entry, hass = fresh_options()
        if _attrs is not None:
            hass.states.set(_offset, _ghc_fs("0" if _want is None else "30", unit="K", attributes=_attrs))
        await flow.async_step_heat_curve(None)
        result = await submit(flow, "heat_curve", {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _offset})
        _got = (result.get("errors") or {}).get(const.CONF_HEAT_CURVE_DISPLACE_ENTITY)
        check(
            "opt_heat_curve", "error" if _want else "happy", _label,
            _got == _want and (shows_menu(result, "menu_heating_building") == (_want is None)),
            f"errors={result.get('errors')!r} type={result.get('type')!r}",
        )
        if _want:
            hass.states.set(_offset, _ghc_fs("0", unit="K", attributes={"min": -20.0, "max": 20.0}))
            await recover(flow, "heat_curve", {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _offset, **SAVE_CLOSE})
    # The check's own return value, not the page's: the page reads a None
    # from a deleted fall-through as "no errors", so only an equality with {}
    # on the check itself tells "no error" from "no answer". The refusal row
    # is the null control: the same call does return a non-empty dict.
    for _label, _attrs, _want in (
        ("no offset entity configured: the check returns exactly {}", False, {}),
        ("an offset whose range includes 0: the check returns exactly {}",
         {"min": -20.0, "max": 20.0}, {}),
        ("null control: a range excluding 0 returns the refusal",
         {"min": 20.0, "max": 70.0},
         {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_not_offset"}),
    ):
        _, _, hass = fresh_options()
        _submit = {}
        if _attrs is not False:
            hass.states.set(_offset, _ghc_fs("0", unit="K", attributes=_attrs))
            _submit = {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _offset}
        _ret = await config_flow._heat_curve_errors(hass, _submit, {})
        check(
            "opt_heat_curve", "error" if _want else "happy", _label,
            type(_ret) is dict and _ret == _want,
            f"returned={_ret!r}",
        )
    flow, entry, hass = fresh_options({const.CONF_SPACE_SETPOINT_ENTITY: _offset})
    await flow.async_step_heat_curve(None)
    result = await submit(flow, "heat_curve", {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _offset})
    check(
        "opt_heat_curve", "error",
        "the heat-curve entity may not be an entity the optimizer already writes (ghc-r03)",
        (result.get("errors") or {}).get("base") == "heat_curve_entity_in_use",
        repr(result.get("errors")),
    )
    await recover(flow, "heat_curve", SAVE_CLOSE)
    flow, entry, hass = fresh_options({const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _offset})
    await flow.async_step_building(None)
    result = await submit(flow, "building", {const.CONF_MIXING_VALVE_WRITE_ENTITY: _offset})
    check(
        "opt_building", "error",
        "and the same refusal where the other half is saved, on the building page (ghc-r03)",
        (result.get("errors") or {}).get("base") == "heat_curve_entity_in_use",
        repr(result.get("errors")),
    )
    await recover(flow, "building", {**BUILDING_PAGE_ANSWERS, **SAVE_CLOSE})
    # R10-GENERIC-HEAT-CURVE-PERSISTENT: kind persistent, its three rows and P7.
    _persistent = {const.CONF_HEAT_CURVE_TARGET_KIND: const.HEAT_CURVE_KIND_PERSISTENT}
    _rows = (const.CONF_HEAT_CURVE_PERSISTENT_BAND_K, const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY,
             const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES)

    def _hc_keys(current):
        return {str(k) for k in config_flow._page_schema("heat_curve", current, FakeHass()).schema}

    def _hc_refused(current, values):
        try:
            config_flow._page_schema("heat_curve", current, FakeHass())(values)
        except Exception:  # noqa: BLE001 - voluptuous's Invalid
            return True
        return False

    check(
        "opt_heat_curve", "happy",
        "kind persistent is accepted, beside offset",
        not _hc_refused({}, {const.CONF_HEAT_CURVE_TARGET_KIND: "persistent"})
        and not _hc_refused({}, {const.CONF_HEAT_CURVE_TARGET_KIND: "offset"})
        and _hc_refused({}, {const.CONF_HEAT_CURVE_TARGET_KIND: "absolute"}),
        "",
    )
    check(
        "opt_heat_curve", "happy",
        "its three rows are shown only once the stored kind is persistent",
        not (set(_rows) & _hc_keys({})) and set(_rows) <= _hc_keys(_persistent),
        f"offset={sorted(set(_rows) & _hc_keys({}))} persistent={sorted(set(_rows) & _hc_keys(_persistent))}",
    )
    _hc_sel = {str(k): dict(getattr(v, "config", {})) for k, v in
               config_flow._page_schema("heat_curve", _persistent, FakeHass()).schema.items()}
    check(
        "opt_heat_curve", "happy",
        "the rows' widgets: the band a box in K, the writes a slider of whole writes, the dwell a "
        "slider in 15 min steps",
        _hc_sel.get(const.CONF_HEAT_CURVE_PERSISTENT_BAND_K)
        == {"min": 0.5, "max": 5.0, "step": "any", "mode": "box", "unit_of_measurement": "K"}
        and _hc_sel.get(const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY)
        == {"min": 0, "max": 48, "step": 1, "mode": "slider"}
        and _hc_sel.get(const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES)
        == {"min": 15, "max": 360, "step": 15, "mode": "slider", "unit_of_measurement": "min"},
        repr({k: v for k, v in _hc_sel.items() if k in _rows}),
    )
    _range_rows = {
        "band 0.4 K": {const.CONF_HEAT_CURVE_PERSISTENT_BAND_K: 0.4},
        "band 5.5 K": {const.CONF_HEAT_CURVE_PERSISTENT_BAND_K: 5.5},
        "49 writes a day": {const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: 49},
        "-1 writes a day": {const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: -1},
        "a 10 min dwell": {const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: 10},
        "a 7 h dwell": {const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: 420},
    }
    _edges = {
        "band 0.5 and 5 K": ({const.CONF_HEAT_CURVE_PERSISTENT_BAND_K: 0.5},
                             {const.CONF_HEAT_CURVE_PERSISTENT_BAND_K: 5.0}),
        "0 and 48 writes a day": ({const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: 0},
                                  {const.CONF_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY: 48}),
        "a 15 min and a 6 h dwell": ({const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: 15},
                                     {const.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES: 360}),
    }
    check(
        "opt_heat_curve", "error",
        "the ranges are enforced: 0.5-5 K, 0-48 writes a day, 15 min-6 h, each edge accepted",
        all(_hc_refused(_persistent, v) for v in _range_rows.values())
        and not any(_hc_refused(_persistent, v) for pair in _edges.values() for v in pair),
        f"accepted={[k for k, v in _range_rows.items() if not _hc_refused(_persistent, v)]} "
        f"refused={[k for k, pair in _edges.items() if any(_hc_refused(_persistent, v) for v in pair)]}",
    )
    _stored = "number.curve_parallel_shift"
    for _label, _state, _want in (
        ("kind persistent: a parameter reading 22 inside 5..35 saves, T2 not applied", ("22", 5.0, 35.0), {}),
        ("kind persistent: an entity with no state is refused (P7)", None,
         {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_unreadable"}),
        ("kind persistent: an unavailable entity is refused (P7)", ("unavailable", 5.0, 35.0),
         {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_unreadable"}),
        ("kind persistent: a reading above its own range is refused (P7)", ("40", 5.0, 35.0),
         {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_out_of_range"}),
        ("kind persistent: a reading below its own range is refused (P7)", ("4", 5.0, 35.0),
         {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "heat_curve_out_of_range"}),
        ("kind persistent: a reading on its range's upper bound saves", ("35", 5.0, 35.0), {}),
        ("kind persistent: a reading on its range's lower bound saves", ("5", 5.0, 35.0), {}),
    ):
        _, _, hass = fresh_options()
        if _state is not None:
            hass.states.set(_stored, _ghc_fs(_state[0], unit="°C", attributes={"min": _state[1], "max": _state[2]}))
        _ret = await config_flow._heat_curve_errors(
            hass, {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _stored, **_persistent}, {})
        check("opt_heat_curve", "error" if _want else "happy", _label,
              type(_ret) is dict and _ret == _want, f"returned={_ret!r}")
    flow, entry, hass = fresh_options(_persistent)
    hass.states.set(_stored, _ghc_fs("40", unit="°C", attributes={"min": 5.0, "max": 35.0}))
    await flow.async_step_heat_curve(None)
    result = await submit(flow, "heat_curve", {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _stored})
    check(
        "opt_heat_curve", "error",
        "the page refuses the save with the stored kind persistent, and stores nothing (P7)",
        (result.get("errors") or {}).get(const.CONF_HEAT_CURVE_DISPLACE_ENTITY) == "heat_curve_out_of_range"
        and const.CONF_HEAT_CURVE_DISPLACE_ENTITY not in entry.options,
        f"errors={result.get('errors')!r}",
    )
    hass.states.set(_stored, _ghc_fs("22", unit="°C", attributes={"min": 5.0, "max": 35.0}))
    await recover(flow, "heat_curve", {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: _stored, **SAVE_CLOSE})


#: Distinguishable from every value a field could legitimately default to,
#: ``None`` included.
NO_DEFAULT = object()

#: The four option pages whose stored-value arm nothing asserted (#547).
#: ``entities_pump`` was already pinned by ``tests/entities.py``; the arm on
#: ``learning`` is dead code (#542). Measured at 137b6d5: rewriting
#: ``return vol.Optional(key, default=existing)`` to ``return
#: vol.Optional(key)`` on any of these four left this driver, ``entities.py``
#: and the config-flow golden all green.
#:
#: The arm no longer reads ``default=existing`` (it now offers the stored
#: value as a ``suggested_value``, which is what lets a clear stick -- see
#: ``entity_clear_survives_the_flow_manager``). The measurement above is a
#: record of that tree, and the same mutation on the current arm is
#: ``description={"suggested_value": existing}`` -> dropped.
STORED_ARM_PAGES = ("entities", "comfort", "hot_water", "building")


def entity_field_defaults(result, kinds=("EntitySelector",)):
    """Every entity picker on a form (every field of a selector in ``kinds``),
    mapped to the value it presents.

    A picker is pre-filled either from ``default`` or from
    ``description["suggested_value"]``, and the frontend shows and posts both
    alike, so what this reads is the value the form presents, not the
    mechanism. The two differ only after the manager's schema call, which is
    where a ``default`` is refilled for a cleared (absent) key and a
    suggestion is not. ``NO_DEFAULT`` is a marker with neither, which
    ``vol.Optional(key)`` carries: its ``default`` is ``vol.UNDEFINED``, so
    reading only ``default()`` is what used to be the whole question here; the
    failed read is the fall-through to the suggestion.
    """
    schema = result.get("data_schema")
    out = {}
    for key, value in _presented_fields(schema):
        if type(value).__name__ not in kinds:
            continue
        name = str(getattr(key, "schema", key))
        try:
            out[name] = key.default()
        except Exception:
            out[name] = (getattr(key, "description", None) or {}).get(
                "suggested_value", NO_DEFAULT
            )
    return out


async def options_stored_entity_arm():
    """The arm that renders a CONFIGURED install, on the pages nothing pinned.

    Each page's entity helper has two arms -- a stored value offered as
    ``description={"suggested_value": existing}``, bare ``vol.Optional(key)``
    when nothing is -- and every other check in this file drives the empty
    one. Issue #542 is what leaving the other unasserted costs: a page that forgets
    what is configured writes a null over it on the next save.

    The fields are DERIVED per page rather than named here, so a page that
    gains an entity picker is covered without anyone remembering to add it.
    The pair of checks is what makes that honest: a helper that pre-filled a
    value unconditionally would satisfy the second one alone.
    """
    R.section("options: the stored-value arm, on the four pages that had none")
    for step in STORED_ARM_PAGES:
        flow, _entry, _ = fresh_options()
        unset = {
            key
            for key, default in entity_field_defaults(
                await getattr(flow, f"async_step_{step}")(None)
            ).items()
            if default is NO_DEFAULT
        }
        check(
            f"opt_{step}",
            "happy",
            f"an unconfigured {step} page offers its entity fields undefaulted",
            bool(unset),
            f"undefaulted entity fields={sorted(unset)}",
        )

        stored = {key: f"sensor.stored_{key}" for key in sorted(unset)}
        flow, _entry, _ = fresh_options(pre_options=stored)
        rendered = entity_field_defaults(
            await getattr(flow, f"async_step_{step}")(None)
        )
        wrong = {k: rendered.get(k) for k in stored if rendered.get(k) != stored[k]}
        check(
            f"opt_{step}",
            "happy",
            f"the {step} page re-renders every stored entity as that field's pre-fill",
            bool(stored) and not wrong,
            f"{len(stored)} field(s) seeded; mismatches={wrong}",
        )


def _nested_drop(posted, key):
    """``posted`` with ``key`` removed wherever a ``section()`` nests it."""
    return {
        name: (_nested_drop(value, key) if isinstance(value, dict) else value)
        for name, value in posted.items()
        if name != key
    }


def _nested_get(posted, key):
    """``posted[key]`` wherever a ``section()`` nests it, else ``None``."""
    if key in posted:
        return posted[key]
    for value in posted.values():
        if isinstance(value, dict):
            found = _nested_get(value, key)
            if found is not None:
                return found
    return None


async def entity_clear_survives_the_flow_manager():
    """A cleared entity picker persists through the manager's own submit.

    The reported bug -- a temperature sensor can be set on a split page and
    never cleared again -- is a property of the SUBMIT PATH every other check
    in this file skips. Home Assistant's flow manager runs each submitted
    form through the step's own ``data_schema`` before the handler sees it
    (upstream ``homeassistant/data_entry_flow.py``:
    ``user_input = data_schema(user_input)`` in ``_async_configure``), and
    ``ha_contract.py`` records that no flow manager exists in this stub. So
    every clearing check here hands ``_clear_absent`` a dict the manager
    would have rewritten first, and the one post a browser never sends is the
    only one ever tested.

    ``_field_marker`` offered a stored entity as ``vol.Optional(key,
    default=stored)``. A cleared picker is ABSENT from the post, and
    voluptuous refills a ``default`` for an absent key -- so the manager
    handed the old entity straight back, ``_clear_absent`` read it as "still
    set", and the options merge restored it. The clear below is submitted the
    way the manager submits it; the two controls are what keep it honest:

    * an UNTOUCHED post must still keep the value (a fix that cleared
      everything would pass the first check alone), and
    * the same cleared post WITHOUT the schema call must still clear -- which
      is exactly why every existing clearing check was green.
    """
    R.section("options: a cleared entity picker survives the flow manager")
    rows = [
        row for row in config_flow._OPTION_FIELDS
        if row.default is config_flow.STORED
    ]
    pages = list(dict.fromkeys(row.step for row in rows))
    check(
        "opt_advanced",
        "happy",
        "the two-armed entity slots, over more than one page, are what this drives",
        len(rows) > 1 and len(pages) > 1,
        f"{len(rows)} slot(s) over {len(pages)} page(s)",
    )

    not_presented: dict[str, list[str]] = {}
    _HOUSE_PROBES = (const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY)
    for step in pages:
        keys = [row.key for row in rows if row.step == step]
        seed = {row.key: _stored_seed(row, row.key) for row in rows if row.step == step}
        # The wood block renders only with its gate on, and the gate is a
        # field of the same page: seeding it drives the gated slots too.
        seed[config_flow.CONF_WOOD_FURNACE_ENABLED] = True
        # The set-point limit sensors render only for a water unit, a field
        # of the same page.
        seed[config_flow.CONF_SPACE_SETPOINT_UNIT] = "return"
        # A fan entity is asked of a floor listed with fan convectors.
        seed.update(FANS_SEED)
        # The hybrid source's block (#4001) is refused beside wood and without a
        # valve (D7), so its slots are driven under their own gate.
        hybrid = {row.key for row in rows if row.group == "hybrid"}
        rs_instant = {row.key for row in rows if row.group == "room_source" and "power" in row.key}
        rs_stored = {row.key for row in rows if row.group == "room_source"} - rs_instant
        hybrid_seed = {**seed, config_flow.CONF_WOOD_FURNACE_ENABLED: False,
                       config_flow.CONF_HYBRID_SOURCE_ENABLED: True, config_flow.CONF_MIXING_VALVE_MODE: "manual"}
        rs_stored_seed = {**seed, const.CONF_ROOM_SOURCE_A_KIND: "masonry", const.CONF_ROOM_SOURCE_B_KIND: "masonry"}
        rs_instant_seed = {**seed, const.CONF_ROOM_SOURCE_A_KIND: "air-to-air", const.CONF_ROOM_SOURCE_B_KIND: "air-to-air"}
        wood_seed = seed
        for key in keys:
            seed = (
                hybrid_seed if key in hybrid
                else rs_instant_seed if key in rs_instant
                else rs_stored_seed if key in rs_stored
                else wood_seed
            )
            flow, entry, _ = fresh_options(pre_options=seed)
            shown = await getattr(flow, f"async_step_{step}")(None)
            schema = shown["data_schema"]
            payload = _untouched_post(schema)
            if _nested_get(payload, key) != seed[key]:
                # A slot this page does not present under this seed: named,
                # never silently skipped, so a shrinking surface shows here.
                not_presented.setdefault(step, []).append(key)
                continue

            # The control against an over-clear: untouched, the value stays.
            await getattr(flow, f"async_step_{step}")(schema(payload))
            check(
                f"opt_{step}",
                "happy",
                f"an untouched {step} page keeps {key}",
                entry.options.get(key) == seed[key],
                f"stored {seed[key]!r}, untouched save produced "
                f"{entry.options.get(key)!r}",
            )

            if key in _HOUSE_PROBES:
                # R11-OWNER-FLOW-METER-HEAT-P2: a house probe cleared while the
                # seed keeps the house flow sensor is the save rule's refusal
                # (flow_meter.house_meter_refusal), so the stored probe stays;
                # clearing the flow sensor with it saves the clear.
                flow, entry, _ = fresh_options(pre_options=seed)
                shown = await getattr(flow, f"async_step_{step}")(None)
                schema = shown["data_schema"]
                refused = await getattr(flow, f"async_step_{step}")(schema(_nested_drop(_untouched_post(schema), key)))
                check(
                    f"opt_{step}",
                    "error",
                    f"clearing {key} while the house flow sensor stays set is refused and keeps it",
                    (refused.get("errors") or {}).get("base") == "house_flow_meter_needs_probes"
                    and entry.options.get(key) == seed[key],
                    f"errors={refused.get('errors')} stored {entry.options.get(key)!r}",
                )
                both = _nested_drop(_nested_drop(_untouched_post(schema), key), const.CONF_HOUSE_FLOW_METER_ENTITY)
                await recover(flow, step, {**both, **SAVE_CLOSE})
                flow, entry, _ = fresh_options(pre_options=seed)
                shown = await getattr(flow, f"async_step_{step}")(None)
                schema = shown["data_schema"]
                await getattr(flow, f"async_step_{step}")(schema(
                    _nested_drop(_nested_drop(_untouched_post(schema), key), const.CONF_HOUSE_FLOW_METER_ENTITY)))
                check(
                    f"opt_{step}",
                    "happy",
                    f"clearing {key} with the house flow sensor clears both",
                    entry.options.get(key) is None and entry.options.get(const.CONF_HOUSE_FLOW_METER_ENTITY) is None,
                    f"stored {entry.options.get(key)!r} flow {entry.options.get(const.CONF_HOUSE_FLOW_METER_ENTITY)!r}",
                )
                continue

            # The browser's post for the same form with THIS picker cleared,
            # then the manager's own validation of it.
            flow, entry, _ = fresh_options(pre_options=seed)
            shown = await getattr(flow, f"async_step_{step}")(None)
            schema = shown["data_schema"]
            answers = schema(_nested_drop(_untouched_post(schema), key))
            await getattr(flow, f"async_step_{step}")(answers)
            check(
                f"opt_{step}",
                "happy",
                f"clearing {key} sticks once the manager validates the post",
                entry.options.get(key) is None,
                f"manager posted {key}={_nested_get(answers, key)!r}; stored "
                f"{entry.options.get(key)!r}",
            )

            # And the path every other check takes: no schema call at all.
            flow, entry, _ = fresh_options(pre_options=seed)
            shown = await getattr(flow, f"async_step_{step}")(None)
            schema = shown["data_schema"]
            await getattr(flow, f"async_step_{step}")(
                _nested_drop(_untouched_post(schema), key)
            )
            check(
                f"opt_{step}",
                "happy",
                f"the same clear without the schema call clears {key} (the old path)",
                entry.options.get(key) is None,
                f"stored {entry.options.get(key)!r}",
            )

    check(
        "opt_advanced",
        "happy",
        "every two-armed slot is presented by its page under the seed this drives",
        not not_presented,
        f"not presented: {not_presented}",
    )


async def section_nesting_is_captured():
    """#516's surviving blocker: the golden capture walked schemas one level.

    ``section()`` is the mechanism #516 groups the wide pages with, and it
    nests the schema rather than flattening it. ``golden.py`` walked one
    level, so a grouped page recorded the section marker and nothing beneath
    it. Grouping ``comfort`` dropped all eleven of its fields, and from then
    on a field added inside that section, a field removed from it, or a
    selector's bounds rewritten there each left ``config_flow.json``
    byte-identical. "No drift" would have meant nothing on exactly the pages
    being grouped -- #553's defect in a new place, a fixture too weak to see
    what it exists to pin.

    **The removal check is the load-bearing one.** A capture that notices
    additions but not removals is the same blindness in a different hat, and
    a silently shrinking surface is what grouping a page actually produces.

    The stub is under test here as much as the capture is (#536): ``section``
    is Home Assistant API surface this now depends on, and a stub that did
    not match upstream would leave every check below pinning a fiction.
    """
    R.section("golden capture: section() nesting, added and removed fields")

    # The stub against upstream's contract -- homeassistant/data_entry_flow.py
    # ``class section`` at the declared 2025.6.0 floor (`hacs.json`). The third clause is
    # the one the capture turned on: selectors carry ``config``, a section
    # carries ``options``, and reading only the former is what made the
    # nested fields invisible.
    probe = section(vol.Schema({vol.Optional("x"): bool}), {"collapsed": True})
    check(
        "capture",
        "happy",
        "the section stub matches HA: a vol.Schema, options not config, "
        "collapsed defaulting False, validating through the inner schema",
        isinstance(probe.schema, vol.Schema)
        and dict(probe.options) == {"collapsed": True}
        and getattr(probe, "config", None) is None
        and dict(section(vol.Schema({})).options) == {"collapsed": False}
        and probe({"x": True}) == {"x": True},
        "upstream: homeassistant/data_entry_flow.py, class section",
    )

    flow, _entry, _ = fresh_options()
    # Comfort is grouped in this branch. The synthetic wrap below needs a
    # still-flat page so the inner mapping is fields, not sections.
    flat = (await flow.async_step_thermal_model(None)).get("data_schema")
    inner = dict(flat.schema)

    def grouped(fields, collapsed=True):
        """The #516 change and nothing else: the same fields, one section."""
        return vol.Schema(
            {
                vol.Required("comfort_basics"): section(
                    vol.Schema(fields), {"collapsed": collapsed}
                )
            }
        )

    full = schema_fingerprint(grouped(inner))
    nested = full["comfort_basics"].get("fields", {})
    check(
        "capture",
        "happy",
        "grouping a page into a section keeps every field in the fingerprint",
        set(nested) == {str(k) for k in inner} and len(inner) > 1,
        f"{len(inner)} field(s) grouped, {len(nested)} captured",
    )

    dropped = sorted(str(k) for k in inner)[0]
    minus = {k: v for k, v in inner.items() if str(k) != dropped}
    check(
        "capture",
        "happy",
        "removing a field from inside a section moves the fingerprint",
        len(minus) == len(inner) - 1 and schema_fingerprint(grouped(minus)) != full,
        f"removed {dropped!r} from inside the section",
    )

    added = dict(inner)
    # A bare builtin, which is how the wood-furnace toggle is declared, so the
    # addition is a shape the flow really produces rather than a synthetic one.
    added[vol.Optional("section_probe_field")] = bool
    check(
        "capture",
        "happy",
        "adding a field inside a section moves the fingerprint",
        schema_fingerprint(grouped(added)) != full,
        "added 'section_probe_field' inside the section",
    )

    numeric = next(
        (k for k, v in inner.items() if "max" in (getattr(v, "config", None) or {})),
        None,
    )
    widened = dict(inner)
    if numeric is not None:
        widened[numeric] = selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=-99, max=99, step=1, mode=selector.NumberSelectorMode.BOX
            )
        )
    check(
        "capture",
        "happy",
        "rewriting a selector's bounds inside a section moves the fingerprint",
        numeric is not None and schema_fingerprint(grouped(widened)) != full,
        f"widened {str(numeric)!r} to min=-99 max=99",
    )

    check(
        "capture",
        "happy",
        "a section that silently changes its collapsed state moves the fingerprint",
        schema_fingerprint(grouped(inner, collapsed=False)) != full,
        "collapsed True -> False, same fields",
    )

    # #547's seed derives from this walk. Sections nest the form, never the
    # option keys, so the walk must flatten or a grouped page would quietly
    # stop being seeded -- leaving ``_seeded`` present and rendering the empty
    # arm it was added to escape.
    reached = {str(k) for k, _ in _presented_fields(grouped(inner))}
    check(
        "capture",
        "happy",
        "the option seed still reaches every field nested inside a section",
        reached == {str(k) for k in inner},
        f"{len(reached)} field(s) reached through the section",
    )

    # The null control on the recursion itself. ``_nested_schema`` must fire
    # on a section and on nothing else: if it also matched ordinary selectors
    # every marker in the committed fixture would gain a nested key and the
    # whole of config_flow.json would move.
    flat_markers = schema_fingerprint(flat)
    check(
        "capture",
        "happy",
        "an ungrouped page gains nothing: no marker outside a section nests",
        bool(flat_markers)
        and all(
            set(m) == {"selector", "config", "default", "required"}
            for m in flat_markers.values()
        ),
        f"{len(flat_markers)} marker(s) on the ungrouped thermal_model page",
    )


async def options_comfort_holiday_setback():
    """R11-OWNER-COMFORT-HOLIDAY-BAND: a holiday is a setback, and a section's refusal is visible."""
    R.section("options: the holiday pair is no floor on the everyday minimum")
    holiday = {
        const.CONF_HOLIDAY_COMFORT_DAY: 19.5,
        const.CONF_HOLIDAY_COMFORT_NIGHT: 18.0,
        const.CONF_HOLIDAY_DAY_START_HOUR: 7,
        const.CONF_HOLIDAY_DAY_END_HOUR: 22,
    }
    raised = {**COMFORT_PAGE_ANSWERS, const.CONF_MIN_TEMP: 19.5, **SAVE_CLOSE}

    # The owner's repro: minimum 18 -> 19.5 over a stored 18 / 19.5 holiday pair.
    flow, entry, _ = fresh_options({**holiday, const.CONF_MIN_TEMP: 18.0})
    result = await submit(flow, "comfort", {**raised, **holiday})
    check(
        "opt_comfort",
        "happy",
        "raising the minimum above the holiday night temperature saves (R11-OWNER-COMFORT-HOLIDAY-BAND)",
        result.get("type") == "create_entry" and result["data"].get(const.CONF_MIN_TEMP) == 19.5
        and result["data"].get(const.CONF_HOLIDAY_COMFORT_NIGHT) == 18.0,
        f"{result.get('type')} {result.get('errors')}",
    )

    # Null control: no holiday configured saves the same submit, as before.
    flow, entry, _ = fresh_options()
    result = await submit(flow, "comfort", raised)
    check(
        "opt_comfort",
        "happy",
        "null control: with no holiday configured the same raise saves and stores no holiday key",
        result.get("type") == "create_entry" and result["data"].get(const.CONF_MIN_TEMP) == 19.5
        and not any(k.startswith("holiday_comfort") for k in result["data"]),
        f"{result.get('type')} {sorted(result.get('data') or {})}",
    )

    # The weekend pair is everyday comfort: its night may go to the night limit.
    flow, entry, _ = fresh_options()
    result = await submit(flow, "comfort", {
        **raised, const.CONF_COMFORT_TEMP_DAY_WEEKEND: 21.0, const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 19.0,
        const.CONF_DAY_START_HOUR_WEEKEND: 8, const.CONF_DAY_END_HOUR_WEEKEND: 23,
    })
    check(
        "opt_comfort",
        "happy",
        "a weekend night on the night limit, under the everyday minimum, saves",
        result.get("type") == "create_entry",
        f"{result.get('type')} {result.get('errors')}",
    )

    # Under the night limit, the refusal names the limit.
    flow, entry, _ = fresh_options()
    result = await submit(flow, "comfort", {
        **raised, const.CONF_COMFORT_TEMP_DAY_WEEKEND: 21.0, const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 18.0,
        const.CONF_DAY_START_HOUR_WEEKEND: 8, const.CONF_DAY_END_HOUR_WEEKEND: 23,
    })
    check(
        "opt_comfort",
        "error",
        "a weekend night below the night limit is refused as such, on the weekend night",
        shows(result, "comfort")
        and (result.get("errors") or {}).get(const.CONF_COMFORT_TEMP_NIGHT_WEEKEND) == "night_below_limit",
        str(result.get("errors")),
    )
    await recover(flow, "comfort", raised)

    # On the floor itself the weekend pair saves (the edge is inclusive).
    flow, entry, _ = fresh_options()
    result = await submit(flow, "comfort", {
        **raised, const.CONF_COMFORT_TEMP_DAY_WEEKEND: 19.5, const.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 19.5,
        const.CONF_DAY_START_HOUR_WEEKEND: 8, const.CONF_DAY_END_HOUR_WEEKEND: 23,
    })
    check(
        "opt_comfort",
        "happy",
        "a weekend day and night exactly on the everyday minimum save",
        result.get("type") == "create_entry",
        f"{result.get('type')} {result.get('errors')}",
    )

    # The holiday pair keeps its top edge and night <= day; the refusal is
    # visible: its section opens and carries the code under its own name.
    for label, pair, field, code in (
        ("above the ceiling", {const.CONF_HOLIDAY_COMFORT_DAY: 23.5}, const.CONF_HOLIDAY_COMFORT_DAY,
         "comfort_outside_band"),
        ("night above day", {const.CONF_HOLIDAY_COMFORT_NIGHT: 20.0}, const.CONF_HOLIDAY_COMFORT_NIGHT,
         "night_above_day"),
    ):
        flow, entry, _ = fresh_options()
        result = await submit(flow, "comfort", {**raised, **holiday, **pair})
        errors = result.get("errors") or {}
        sections = {
            str(k): v.options.get("collapsed")
            for k, v in (result.get("data_schema").schema.items() if result.get("data_schema") else ())
            if config_flow._section_inner(v) is not None
        }
        check(
            "opt_comfort",
            "error",
            f"a holiday {label} is refused, and its section renders expanded with the code on it",
            shows(result, "comfort") and errors.get(field) == code and errors.get("holiday") == code
            and sections.get("holiday") is False
            and all(collapsed is True for name, collapsed in sections.items() if name not in {"holiday", "band"}),
            f"{errors} {sections}",
        )
        check("opt_comfort", "error", f"and the holiday {label} stores nothing", not entry.options,
              str(sorted(entry.options)))
        await recover(flow, "comfort", {**raised, **holiday})

    # The away setback was never a band input: below the minimum it saves.
    flow, entry, _ = fresh_options({const.CONF_MIN_TEMP: 19.5})
    result = await submit(flow, "away", {const.CONF_AWAY_TEMPERATURE: 12.0, **SAVE_CLOSE})
    check(
        "opt_away",
        "happy",
        "an away temperature below the everyday minimum saves",
        result.get("type") == "create_entry" and result["data"].get(const.CONF_AWAY_TEMPERATURE) == 12.0,
        f"{result.get('type')} {result.get('errors')}",
    )


async def options_error_branches():
    """Every per-page validation error, each on a fresh flow that must not save."""
    R.section("options: every page's validation errors")

    # comfort: the comfort band, one rule at a time, exact error dicts.
    flow, entry, _ = fresh_options()
    result = await submit(
        flow,
        "comfort",
        {
            **COMFORT_PAGE_ANSWERS,
            const.CONF_MIN_TEMP: 21.5,
            const.CONF_COMFORT_TEMP_DAY: 22.0,
            const.CONF_COMFORT_TEMP_NIGHT: 21.5,
        },
    )
    check(
        "opt_comfort",
        "error",
        "an inverted comfort band re-shows the page with min_above_target",
        shows(result, "comfort")
        and result.get("errors") == {const.CONF_MIN_TEMP: "min_above_target", "band": "min_above_target"},
        str(result.get("errors")),
    )
    await recover(flow, "comfort", {**COMFORT_PAGE_ANSWERS, **SAVE_CLOSE})
    check(
        "opt_comfort",
        "error",
        "and stores nothing",
        not entry.options,
        str(sorted(entry.options)),
    )

    # hot_water: the window grammar and the deadband, through the options page.
    flow, entry, _ = fresh_options()
    result = await submit(
        flow, "hot_water", {**HOT_WATER_PAGE_ANSWERS, const.CONF_DHW_WINDOWS: "garbage"}
    )
    check(
        "opt_hot_water",
        "error",
        "an unparseable window spec is invalid_dhw_windows on this page too",
        shows(result, "hot_water")
        and result.get("errors", {}).get(const.CONF_DHW_WINDOWS) == "invalid_dhw_windows",
        str(result.get("errors")),
    )
    await recover(flow, "hot_water", {**HOT_WATER_PAGE_ANSWERS, **SAVE_CLOSE})
    flow, entry, _ = fresh_options()
    result = await submit(
        flow,
        "hot_water",
        {**HOT_WATER_PAGE_ANSWERS, const.CONF_DHW_SETPOINT: 48.0, const.CONF_DHW_MIN_TEMP: 46.0},
    )
    check(
        "opt_hot_water",
        "error",
        "a minimum with no deadband below the setpoint is dhw_min_too_close here too",
        shows(result, "hot_water")
        and result.get("errors", {}).get(const.CONF_DHW_MIN_TEMP) == "dhw_min_too_close"
        and not entry.options,
        str(result.get("errors")),
    )
    await recover(flow, "hot_water", {**HOT_WATER_PAGE_ANSWERS, **SAVE_CLOSE})

    # thermal_model: the power pair, whole and half (the effective-pair rule).
    flow, entry, _ = fresh_options()
    result = await submit(
        flow,
        "thermal_model",
        {const.CONF_HEAT_PUMP_MAX_POWER: 4.0, const.CONF_HEAT_PUMP_MIN_POWER: 8.0},
    )
    check(
        "opt_thermal_model",
        "error",
        "an inverted power pair is min_power_above_max on the thermal page",
        shows(result, "thermal_model")
        and result.get("errors") == {const.CONF_HEAT_PUMP_MIN_POWER: "min_power_above_max"},
        str(result.get("errors")),
    )
    await recover(flow, "thermal_model", {const.CONF_HEAT_PUMP_MAX_POWER: 8.0, const.CONF_HEAT_PUMP_MIN_POWER: 4.0, **SAVE_CLOSE})
    flow, entry, _ = fresh_options()
    result = await submit(flow, "thermal_model", {const.CONF_HEAT_PUMP_MIN_POWER: 6.0})
    check(
        "opt_thermal_model",
        "error",
        "a submitted floor above the STORED ceiling is caught too",
        shows(result, "thermal_model")
        and result.get("errors") == {const.CONF_HEAT_PUMP_MIN_POWER: "min_power_above_max"}
        and not entry.options,
        str(result.get("errors")),
    )
    await recover(flow, "thermal_model", {const.CONF_HEAT_PUMP_MIN_POWER: 1.0, **SAVE_CLOSE})

    # grid: three validators, each pinned on its own field.
    probes = [
        (
            "an unparseable month mask on the grid page is invalid_peak_months",
            {const.CONF_PEAK_TARIFF_MONTHS: "garbage"},
            const.CONF_PEAK_TARIFF_MONTHS,
            "invalid_peak_months",
        ),
        (
            "an unparseable hours mask on the grid page is invalid_peak_hours",
            {const.CONF_PEAK_TARIFF_HOURS: "garbage"},
            const.CONF_PEAK_TARIFF_HOURS,
            "invalid_peak_hours",
        ),
        (
            "an unparseable fee rule is invalid_grid_fee_rules",
            {const.CONF_GRID_FEE_RULES: "garbage"},
            const.CONF_GRID_FEE_RULES,
            "invalid_grid_fee_rules",
        ),
        (
            "a negative fee rate is grid_fee_rules_negative",
            {const.CONF_GRID_FEE_RULES: "06:00-08:00 = -1"},
            const.CONF_GRID_FEE_RULES,
            "grid_fee_rules_negative",
        ),
    ]
    for name, override, field, expected in probes[:2]:
        flow, entry, _ = fresh_options()
        result = await submit(flow, "grid", {**GRID_PEAK_ANSWERS, **override})
        check(
            "opt_grid",
            "error",
            name,
            shows(result, "grid")
            and result.get("errors") == {field: expected}
            and not entry.options,
            f"got {result.get('errors')}, want {{{field!r}: {expected!r}}}",
        )
        await recover(flow, "grid", {**GRID_PEAK_ANSWERS, **SAVE_CLOSE})
    for name, override, field, expected in probes[2:]:
        flow, entry, _ = fresh_options()
        result = await submit(flow, "grid_fees", {**GRID_FEES_ANSWERS, **override})
        check(
            "opt_grid_fees",
            "error",
            name,
            shows(result, "grid_fees")
            and result.get("errors") == {field: expected}
            and not entry.options,
            f"got {result.get('errors')}, want {{{field!r}: {expected!r}}}",
        )
        await recover(flow, "grid_fees", {**GRID_FEES_ANSWERS, **SAVE_CLOSE})

    # grid: the documented peak-hours form, saved through the page and then
    # READ BACK through the coordinator (#327, see the note above
    # GRID_ANSWERS). Asserting "the page showed no error" would not be
    # enough. The failure this pins is a validator that accepts a string the
    # coordinator then cannot parse, which is silent at the form and only
    # shows up as an every-hour-peak fallback hours later. So the
    # check carries all the way to the mask ``_tariff_hours`` returns.
    #
    # The coordinator is imported here rather than at module scope: this
    # driver is about the flow, and pulling the coordinator in at import
    # time would make every run pay for it.
    from heatpump_optimizer.coordinator import (  # noqa: PLC0415
        HeatPumpOptimizerCoordinator,
    )

    flow, entry, _ = fresh_options()
    result = await submit(
        flow,
        "grid",
        {**GRID_PEAK_ANSWERS, const.CONF_PEAK_TARIFF_HOURS: "07:00-19:00"},
    )
    stored = entry.options.get(const.CONF_PEAK_TARIFF_HOURS)
    coordinator = HeatPumpOptimizerCoordinator(
        FakeHass(),
        FakeEntry(data={**BASE_ENTRY_DATA, const.CONF_PEAK_TARIFF_HOURS: stored}),
    )
    mask = coordinator._tariff_hours()
    check(
        "opt_grid",
        "happy",
        "the documented peak-hours form saves and reaches the coordinator's mask",
        shows_menu(result, "menu_grid")
        and not result.get("errors")
        and stored == "07:00-19:00"
        and mask == ((7.0, 19.0),),
        f"errors={result.get('errors')} stored={stored!r} "
        f"_tariff_hours()={mask!r}, want ((7.0, 19.0),)",
    )

    # grid: the window dropdown is a SelectSelector of strings, so what
    # arrives is "60", not 60, and the page coerces it (#304). A value that
    # will not coerce falls back to the documented default rather than
    # storing the string -- the coordinator divides by this number, and a
    # str would raise there, hours later and far from the form.
    flow, entry, _ = fresh_options()
    result = await submit(
        flow,
        "grid",
        {**GRID_PEAK_ANSWERS, const.CONF_PEAK_TARIFF_WINDOW: "half an hour"},
    )
    # The fallback IS the default, so for an entry that never stored a window
    # it is not written at all (_omit_unstored_defaults): absent runs as it.
    stored_window = entry.options.get(
        const.CONF_PEAK_TARIFF_WINDOW, const.DEFAULT_PEAK_TARIFF_WINDOW
    )
    check(
        "opt_grid",
        "happy",
        "an uncoercible peak window falls back to the default, not the string",
        shows_menu(result, "menu_grid")
        and stored_window == const.DEFAULT_PEAK_TARIFF_WINDOW
        and isinstance(stored_window, int),
        f"stored={stored_window!r} want={const.DEFAULT_PEAK_TARIFF_WINDOW!r}",
    )
    # Null control: a coercible window is converted, NOT replaced by the
    # default -- without this the check above would pass on a page that
    # threw every submitted window away.
    flow, entry, _ = fresh_options()
    await submit(
        flow,
        "grid",
        {**GRID_PEAK_ANSWERS, const.CONF_PEAK_TARIFF_WINDOW: "45"},
    )
    coerced = entry.options.get(const.CONF_PEAK_TARIFF_WINDOW)
    check(
        "opt_grid",
        "happy",
        "a coercible peak window is converted to int, not defaulted",
        coerced == 45 and isinstance(coerced, int),
        f"stored={coerced!r}",
    )


# ---------------------------------------------------------------------------
# The residual statement branches (register row config-flow-test-coverage).
# Every branch below was found missed by the coverage instrument
# (tools/coverage/coverage_tree.sh) at the merge base this section
# landed against. Each block covers one named production statement through
# the handler or helper that really runs, with the assertion that dies when
# that statement is mutated beside it. One branch here is NOT covered:
# ``_page_schema``'s empty-group guard, which no input can reach (every group
# that enters the emit order holds at least the row that put it there) and
# which this branch's pull request removes instead of pragma-ing.
# ---------------------------------------------------------------------------
def suggested_value(result, key):
    """The ``suggested_value`` one rendered field carries, or ``None``.

    ``schema_default`` reads ``marker.default``; a suggested value rides in
    ``description`` instead, so a field offered only a suggestion reads as
    undefaulted there. This reader is the distinction between the two.
    """
    for marker, _value in _presented_fields(result.get("data_schema")):
        if str(getattr(marker, "schema", marker)) != key:
            continue
        return (getattr(marker, "description", None) or {}).get("suggested_value")
    return None


def options_over(entry, hass):
    """An options flow over a caller-built entry and hass (no seeding)."""
    flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = hass
    return flow


class _ConfigWithoutLocation:
    """A hass config whose location cannot be read.

    ``_default_location`` reads ``hass.config.latitude``; a config without
    one is what makes a ``_Computed`` default's recompute raise, which is
    the arm of ``_omit_unstored_computed`` that must keep the posted value.
    Everything else the options flow touches on a save stays FakeHass-shaped.
    """

    language = "en"
    longitude = 18.07
    currency = "SEK"

    @property
    def latitude(self):
        raise AttributeError("no location configured")


PULSE_POWER_ID = "sensor.tibber_pulse_power"


def pulse_power_state():
    """The live state a Pulse live-power suggestion is drawn from (#703)."""
    return FakeState(
        "1200",
        attributes={
            "device_class": "power",
            "friendly_name": "Tibber Pulse live power",
        },
    )


async def residual_statement_branches():
    """The branches the coverage instrument still found missed, each pinned."""
    R.section("residual: identity, house power, coercion, holiday windows")

    # entry_identity's price-entity arm (config_flow.py ``entry_identity``):
    # an entity price source identifies the plant by its price sensor, so two
    # entries over one account with different price sensors are two plants.
    # Drop the arm and the two identities collide: the duplicate guard would
    # refuse the second installation as already_configured.
    with_price_sensor = {
        **FIRST_SCREEN,
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.nordpool",
    }
    check(
        "user",
        "happy",
        "a different price sensor is a different plant",
        config_flow.entry_identity(with_price_sensor)
        != config_flow.entry_identity(
            {**with_price_sensor, const.CONF_PRICE_ENTITY: "sensor.awa"}
        ),
        "the two identities are equal",
    )
    check(
        "user",
        "happy",
        "the same price sensor under another name is the same plant",
        config_flow.entry_identity(with_price_sensor)
        == config_flow.entry_identity({**with_price_sensor, "name": "Annex"}),
        "the name is configuration, not identity",
    )

    # _house_power_candidates' two refusal arms: a hass with no state machine
    # at all, and an entity id whose state is gone. Neither may break the
    # page, and neither may yield a suggestion -- the suggestion may come
    # only from a state that exists and looks like Pulse live power.
    no_states = options_over(FakeEntry(data={}), FakeHass())
    no_states.hass.states = None
    form = await no_states.async_step_entities_metering(None)
    check(
        "opt_entities_metering",
        "happy",
        "a hass without a state machine renders the page and suggests nothing",
        shows(form, "entities_metering")
        and suggested_value(form, const.CONF_HOUSE_POWER_ENTITY) is None,
        f"{form.get('type')}/{form.get('step_id')} "
        f"suggested={suggested_value(form, const.CONF_HOUSE_POWER_ENTITY)!r}",
    )
    dead_state = options_over(
        FakeEntry(data={}), FakeHass(states={PULSE_POWER_ID: None})
    )
    form = await dead_state.async_step_entities_metering(None)
    check(
        "opt_entities_metering",
        "happy",
        "an entity id holding no state is skipped, suggesting nothing",
        shows(form, "entities_metering")
        and suggested_value(form, const.CONF_HOUSE_POWER_ENTITY) is None,
        f"suggested={suggested_value(form, const.CONF_HOUSE_POWER_ENTITY)!r}",
    )
    live_state = options_over(
        FakeEntry(data={}), FakeHass(states={PULSE_POWER_ID: pulse_power_state()})
    )
    form = await live_state.async_step_entities_metering(None)
    check(
        "opt_entities_metering",
        "happy",
        "a live Pulse power state is offered as the house power suggestion",
        suggested_value(form, const.CONF_HOUSE_POWER_ENTITY) == PULSE_POWER_ID,
        f"suggested={suggested_value(form, const.CONF_HOUSE_POWER_ENTITY)!r}",
    )

    # One table: the setup page's flat fields and its sections are both built
    # from _USER_SENSORS_GROUPS. A picker cannot sit in one and not the other,
    # the drift #824's flat fallback guarded against. Rebinding the table moves
    # both alike; the intact table beside it is the control.
    real_groups = config_flow._USER_SENSORS_GROUPS
    try:
        config_flow._USER_SENSORS_GROUPS = (
            (
                "temperatures",
                (const.CONF_INDOOR_TEMP_ENTITY, const.CONF_OUTDOOR_TEMP_ENTITY),
            ),
        )
        one_sections = config_flow._user_sensors_sections(FakeHass())
        one_flat = {str(getattr(k, "schema", k)) for k in config_flow._user_sensors_fields(FakeHass())}
    finally:
        config_flow._USER_SENSORS_GROUPS = real_groups
    intact = config_flow._user_sensors_sections(FakeHass())
    intact_flat = {str(getattr(k, "schema", k)) for k in config_flow._user_sensors_fields(FakeHass())}
    in_sections = {
        str(getattr(k, "schema", k))
        for value in intact.values() for k in value.schema.schema
    }
    check(
        "user_sensors",
        "happy",
        "the flat fields and the sections are one table: rebound to one group, both hold exactly its two pickers",
        set(one_sections) == {"temperatures"}
        and one_flat == {const.CONF_INDOOR_TEMP_ENTITY, const.CONF_OUTDOOR_TEMP_ENTITY},
        f"sections={sorted(one_sections)} flat={sorted(one_flat)}",
    )
    check(
        "user_sensors",
        "happy",
        "the intact grouping table hides nothing: only the three sections, holding every flat field",
        set(intact) == {"temperatures", "solar", "plant"} and in_sections == intact_flat and len(intact_flat) == 14
        and all(value.options == {"collapsed": False} for value in intact.values()),
        f"keys={sorted(intact)} missing={sorted(intact_flat - in_sections)}",
    )

    # _omit_unstored_computed's recompute-failure arm: a value whose computed
    # default cannot be reproduced is kept verbatim, not dropped. The same
    # payload runs both arms -- equal to the computable default it is dropped
    # (the standing behaviour), equal to nothing computable it survives.
    posted_home = {
        "latitude": FakeHass().config.latitude,
        "longitude": FakeHass().config.longitude,
    }
    kept_entry = FakeEntry(data={})
    broken = options_over(kept_entry, FakeHass())
    broken.hass.config = _ConfigWithoutLocation()
    result = await submit(
        broken, "entities_metering", {const.CONF_SOLAR_LOCATION: dict(posted_home)}
    )
    check(
        "opt_entities_metering",
        "happy",
        "a location whose default cannot be recomputed is kept, not dropped",
        shows_menu(result, "menu_sensors")
        and kept_entry.options.get(const.CONF_SOLAR_LOCATION) == posted_home,
        f"{result.get('type')}/{result.get('step_id')} "
        f"kept={kept_entry.options.get(const.CONF_SOLAR_LOCATION)!r}",
    )
    dropped_entry = FakeEntry(data={})
    working = options_over(dropped_entry, FakeHass())
    result = await submit(
        working, "entities_metering", {const.CONF_SOLAR_LOCATION: dict(posted_home)}
    )
    check(
        "opt_entities_metering",
        "happy",
        "the same location over a working hass is dropped as the computed default",
        shows_menu(result, "menu_sensors")
        and const.CONF_SOLAR_LOCATION not in dropped_entry.options,
        f"stored={dropped_entry.options.get(const.CONF_SOLAR_LOCATION)!r}",
    )

    # same_setting's coercion arms, str against number in both directions
    # and each way round the try: a form rewrite that changed only the
    # value's TYPE keeps the stored type. One that cannot be the stored
    # setting at all keeps the posted value.
    flow, entry, _ = fresh_options(pre_options={const.CONF_PEAK_TARIFF_WINDOW: "60"})
    await flow.async_step_grid(None)
    result = await submit(flow, "grid", GRID_PEAK_ANSWERS)
    stored_window = entry.options.get(const.CONF_PEAK_TARIFF_WINDOW)
    check(
        "opt_grid",
        "happy",
        "a window coerced over a stored string keeps the stored string type",
        shows_menu(result, "menu_grid")
        and stored_window == "60"
        and isinstance(stored_window, str),
        f"stored={stored_window!r}",
    )
    flow, entry, _ = fresh_options(
        pre_options={const.CONF_SPACE_SETPOINT_UNIT: "flow"}
    )
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {const.CONF_SPACE_SETPOINT_UNIT: 5})
    check(
        "opt_entities",
        "happy",
        "a posted number that is not the stored string's value keeps the posted value",
        shows_menu(result, "menu_sensors")
        and entry.options.get(const.CONF_SPACE_SETPOINT_UNIT) == 5,
        f"stored={entry.options.get(const.CONF_SPACE_SETPOINT_UNIT)!r}",
    )
    flow, entry, _ = fresh_options(pre_options={const.CONF_PRICE_VAT: 0.25})
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {const.CONF_PRICE_VAT: "0.25"})
    stored_vat = entry.options.get(const.CONF_PRICE_VAT)
    check(
        "opt_entities",
        "happy",
        "a posted '0.25' over a stored 0.25 keeps the stored float",
        shows_menu(result, "menu_sensors")
        and stored_vat == 0.25
        and isinstance(stored_vat, float),
        f"stored={stored_vat!r}",
    )
    flow, entry, _ = fresh_options(pre_options={const.CONF_PRICE_VAT: 0.25})
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {const.CONF_PRICE_VAT: "not-a-number"})
    check(
        "opt_entities",
        "happy",
        "a posted string the stored number cannot parse keeps the posted string",
        shows_menu(result, "menu_sensors")
        and entry.options.get(const.CONF_PRICE_VAT) == "not-a-number",
        f"stored={entry.options.get(const.CONF_PRICE_VAT)!r}",
    )

    # The options entities page's price-entity guard when price_source is entity in entry.data (#4505).
    entityless_entry = FakeEntry(
        data={const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_WEATHER_ENTITY: "weather.home"}
    )
    entityless = options_over(entityless_entry, price_hass())
    await entityless.async_step_entities(None)
    result = await submit(entityless, "entities", {})
    check(
        "opt_entities",
        "error",
        "an entity price source with no price sensor is price_entity_required",
        shows(result, "entities")
        and result.get("errors", {}).get(const.CONF_PRICE_ENTITY)
        == "price_entity_required"
        and not entityless_entry.options,
        f"errors={result.get('errors')} options={sorted(entityless_entry.options)}",
    )
    await recover(
        entityless,
        "entities",
        {const.CONF_PRICE_ENTITY: "sensor.nordpool", **SAVE_CLOSE},
    )
    stored_price_entry = FakeEntry(
        data={const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_WEATHER_ENTITY: "weather.home"},
        options={const.CONF_PRICE_ENTITY: "sensor.stored_price"},
    )
    stored_price = options_over(stored_price_entry, FakeHass())
    await stored_price.async_step_entities(None)
    result = await submit(
        stored_price,
        "entities",
        {const.CONF_PRICE_ENTITY: "sensor.stored_price"},
    )
    check(
        "opt_entities",
        "happy",
        "an untouched stored price sensor satisfies the entity source and is kept",
        shows_menu(result, "menu_sensors")
        and not result.get("errors")
        and stored_price_entry.options.get(const.CONF_PRICE_ENTITY)
        == "sensor.stored_price",
        f"errors={result.get('errors')} "
        f"stored={stored_price_entry.options.get(const.CONF_PRICE_ENTITY)!r}",
    )

    # The hot_water page's holiday-window validation: the holiday field gets
    # the same grammar as the weekday field, on its own error key, and a
    # valid holiday spec saves onto its own key.
    flow, entry, _ = fresh_options()
    await flow.async_step_hot_water(None)
    result = await submit(
        flow,
        "hot_water",
        {**HOT_WATER_PAGE_ANSWERS, const.CONF_HOLIDAY_DHW_WINDOWS: "garbage"},
    )
    check(
        "opt_hot_water",
        "error",
        "an unparseable HOLIDAY window spec is invalid_dhw_windows on its own field",
        shows(result, "hot_water")
        and result.get("errors", {}).get(const.CONF_HOLIDAY_DHW_WINDOWS)
        == "invalid_dhw_windows"
        and not entry.options,
        f"errors={result.get('errors')}",
    )
    await recover(flow, "hot_water", {**HOT_WATER_PAGE_ANSWERS, **SAVE_CLOSE})
    flow, entry, _ = fresh_options()
    await flow.async_step_hot_water(None)
    result = await submit(
        flow,
        "hot_water",
        {
            **HOT_WATER_PAGE_ANSWERS,
            const.CONF_HOLIDAY_DHW_WINDOWS: "weekends 08:00-09:00",
        },
    )
    check(
        "opt_hot_water",
        "happy",
        "a valid holiday window spec saves onto its own field",
        shows_menu(result, "menu_comfort_hot_water")
        and entry.options.get(const.CONF_HOLIDAY_DHW_WINDOWS)
        == "weekends 08:00-09:00",
        f"stored={entry.options.get(const.CONF_HOLIDAY_DHW_WINDOWS)!r}",
    )

    # #1260: the per-weekday override block. The page gains one toggle;
    # the seven day fields render only while the toggle is on (the wood
    # block's `when` mechanism), each takes the ordinary window grammar
    # without day selectors, and an untouched save stores none of it.
    flow, entry, _ = fresh_options()
    plain = await flow.async_step_hot_water(None)
    check(
        "opt_hot_water",
        "happy",
        "with the toggle off the page shows no per-day fields",
        const.CONF_DHW_WINDOWS_BY_DAY in rendered_keys(plain)
        and not any(
            key in rendered_keys(plain) for key in const.CONF_DHW_WINDOWS_DAY
        ),
        f"keys={sorted(rendered_keys(plain))}",
    )
    flow, entry, _ = fresh_options(pre_options={
        const.CONF_DHW_WINDOWS_BY_DAY: True,
    })
    opened = await flow.async_step_hot_water(None)
    check(
        "opt_hot_water",
        "happy",
        "the toggle on reveals all seven day fields",
        all(key in rendered_keys(opened) for key in const.CONF_DHW_WINDOWS_DAY),
        f"keys={sorted(rendered_keys(opened))}",
    )
    check(
        "opt_hot_water",
        "happy",
        "the day fields offer the stored spec, empty meaning inherit",
        _untouched_post(opened.get("data_schema")).get("by_day")
        == {key: "" for key in const.CONF_DHW_WINDOWS_DAY},
        f"by_day={_untouched_post(opened.get('data_schema')).get('by_day')}",
    )
    # An untouched save must not store the toggle: its default is computed
    # from the seven fields, so writing it on every walk would move stored
    # bytes for nothing (the weekend-fields rule, _omit_unstored_computed).
    flow, entry, _ = fresh_options()
    await flow.async_step_hot_water(None)
    result = await submit(flow, "hot_water", HOT_WATER_PAGE_ANSWERS)
    check(
        "opt_hot_water",
        "happy",
        "an untouched save stores neither the toggle nor any day field",
        shows_menu(result, "menu_comfort_hot_water")
        and const.CONF_DHW_WINDOWS_BY_DAY not in entry.options
        and not any(key in entry.options for key in const.CONF_DHW_WINDOWS_DAY),
        f"stored={sorted(entry.options)}",
    )
    for key, spec, want in (
        (const.CONF_DHW_WINDOWS_DAY[2], "garbage", "invalid_dhw_windows"),
        (const.CONF_DHW_WINDOWS_DAY[2], "06:05-06:10", "dhw_window_too_short"),
        (const.CONF_DHW_WINDOWS_DAY[2], "weekdays 06:00-08:30",
         "dhw_windows_day_selector"),
    ):
        flow, entry, _ = fresh_options(pre_options={
            const.CONF_DHW_WINDOWS_BY_DAY: True,
        })
        await flow.async_step_hot_water(None)
        result = await submit(flow, "hot_water", {
            **HOT_WATER_PAGE_ANSWERS,
            const.CONF_DHW_WINDOWS_BY_DAY: True,
            key: spec,
        })
        check(
            "opt_hot_water",
            "error",
            f"a day field refusing {spec!r} puts {want} on that field alone",
            shows(result, "hot_water")
            and result.get("errors", {}).get(key) == want
            and not any(
                k in entry.options for k in const.CONF_DHW_WINDOWS_DAY
            ),
            f"errors={result.get('errors')}",
        )
        await recover(
            flow,
            "hot_water",
            {**HOT_WATER_PAGE_ANSWERS, const.CONF_DHW_WINDOWS_BY_DAY: True, key: "06:00-08:30", **SAVE_CLOSE},
        )
    flow, entry, _ = fresh_options()
    await flow.async_step_hot_water(None)
    result = await submit(flow, "hot_water", {
        **HOT_WATER_PAGE_ANSWERS,
        const.CONF_DHW_WINDOWS_BY_DAY: True,
        const.CONF_DHW_WINDOWS_DAY[5]: "10:00-12:00",
        const.CONF_DHW_WINDOWS_DAY[6]: "12:00-14:00",
    })
    check(
        "opt_hot_water",
        "happy",
        "a valid per-day save stores the two specs, not seven keys, and reads per-day on from them",
        shows_menu(result, "menu_comfort_hot_water")
        # The flag equals the default the saved specs derive (D17-s1-02), so
        # it is not stored; the entry still reads as per-day on.
        and const.CONF_DHW_WINDOWS_BY_DAY not in entry.options
        and day_overrides_enabled(entry.options) is True
        and entry.options.get(const.CONF_DHW_WINDOWS_DAY[5]) == "10:00-12:00"
        and entry.options.get(const.CONF_DHW_WINDOWS_DAY[6]) == "12:00-14:00"
        and sorted(entry.options) == sorted(
            [const.CONF_DHW_WINDOWS_DAY[5],
             const.CONF_DHW_WINDOWS_DAY[6],
             *HOT_WATER_PAGE_ANSWERS]
        ),
        f"stored={sorted(entry.options)}",
    )
    # Turning the toggle off is non-destructive: the specs stay stored (the
    # fields are simply not rendered), and the flag's False is what switches
    # the overrides off in from_config.
    flow, entry, _ = fresh_options(pre_options={
        const.CONF_DHW_WINDOWS_BY_DAY: True,
        const.CONF_DHW_WINDOWS_DAY[5]: "10:00-12:00",
    })
    await flow.async_step_hot_water(None)
    result = await submit(flow, "hot_water", {
        **HOT_WATER_PAGE_ANSWERS,
        const.CONF_DHW_WINDOWS_BY_DAY: False,
    })
    check(
        "opt_hot_water",
        "happy",
        "switching the toggle off keeps the stored specs for a later re-enable",
        shows_menu(result, "menu_comfort_hot_water")
        and entry.options.get(const.CONF_DHW_WINDOWS_BY_DAY) is False
        and entry.options.get(const.CONF_DHW_WINDOWS_DAY[5]) == "10:00-12:00",
        f"stored={sorted(entry.options)}",
    )

    # #1067 W1067-G4: the grid_connection page's silent-mode window takes
    # the hot-water grammar and its two refusals, the short one on its own
    # key. A valid spec saves, while a cleared field saves as empty rather than
    # leaving the old schedule in force under the options merge.
    for spec, want in (("garbage", "invalid_dhw_windows"),
                       ("22:00-22:05", "silent_mode_window_too_short")):
        flow, entry, _ = fresh_options()
        await flow.async_step_grid_connection(None)
        result = await submit(
            flow,
            "grid_connection",
            {**GRID_CONNECTION_ANSWERS, const.CONF_SILENT_MODE_WINDOWS: spec},
        )
        check(
            "opt_grid_connection",
            "error",
            f"a silent-mode window {spec!r} is {want} on its own field (#1067)",
            shows(result, "grid_connection")
            and result.get("errors", {}).get(const.CONF_SILENT_MODE_WINDOWS) == want
            and not entry.options,
            f"errors={result.get('errors')}",
        )
        await recover(flow, "grid_connection", {**GRID_CONNECTION_ANSWERS, **SAVE_CLOSE})
    flow, entry, _ = fresh_options()
    await flow.async_step_grid_connection(None)
    result = await submit(
        flow,
        "grid_connection",
        {
            **GRID_CONNECTION_ANSWERS,
            const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00",
            const.CONF_SILENT_MODE_FRACTION: 0.7,
        },
    )
    check(
        "opt_grid_connection",
        "happy",
        "a valid silent-mode window and derate save onto their own keys (#1067)",
        not result.get("errors")
        and entry.options.get(const.CONF_SILENT_MODE_WINDOWS) == "22:00-06:00"
        and entry.options.get(const.CONF_SILENT_MODE_FRACTION) == 0.7,
        f"type={result.get('type')} errors={result.get('errors')} "
        f"stored={entry.options.get(const.CONF_SILENT_MODE_WINDOWS)!r}",
    )
    await flow.async_step_grid_connection(None)
    result = await submit(flow, "grid_connection", dict(GRID_CONNECTION_ANSWERS))
    check(
        "opt_grid_connection",
        "happy",
        "a cleared silent-mode window saves as empty, not as the old schedule (#1067)",
        not result.get("errors")
        and entry.options.get(const.CONF_SILENT_MODE_WINDOWS) == "",
        f"stored={entry.options.get(const.CONF_SILENT_MODE_WINDOWS)!r}",
    )

    # R11-D12-clamped-floor: on a declared on/off compressor a kept silent
    # schedule whose ceiling (silent_mode.ceiling_kw) is under the minimum
    # power leaves the pump no level to run at, so the window plans it off: the
    # page refuses it on the fraction. Fraction 0.6 of 3.5 kW is 2.1 kW, under
    # a 3.0 kW floor; 0.9 is 3.15 kW. Null rows: modulating, undeclared (the
    # probe decides at run time), and a floor under the ceiling all save.
    _sf_plant = {const.CONF_HEAT_PUMP_MIN_POWER: 3.0, const.CONF_HEAT_PUMP_MAX_POWER: 3.5}
    for modulation, fraction, refused in (
        (const.COMPRESSOR_MODULATION_ON_OFF, 0.6, True),
        (const.COMPRESSOR_MODULATION_ON_OFF, 0.9, False),
        (const.COMPRESSOR_MODULATION_MODULATING, 0.6, False),
        (const.COMPRESSOR_MODULATION_AUTO, 0.6, False),
    ):
        flow, entry, _ = fresh_options({**_sf_plant, const.CONF_COMPRESSOR_MODULATION: modulation})
        await flow.async_step_grid_connection(None)
        result = await submit(flow, "grid_connection", {
            **GRID_CONNECTION_ANSWERS, const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00",
            const.CONF_SILENT_MODE_FRACTION: fraction})
        errors = result.get("errors") or {}
        check(
            "opt_grid_connection", "error" if refused else "happy",
            f"a silent schedule at fraction {fraction} over a 3.0 kW floor on a {modulation} compressor is "
            f"{'refused on the fraction' if refused else 'saved'} (R11-D12-clamped-floor)",
            (errors == {const.CONF_SILENT_MODE_FRACTION: "silent_mode_under_floor"}
             and const.CONF_SILENT_MODE_FRACTION not in entry.options and shows(result, "grid_connection"))
            if refused else (not errors and entry.options.get(const.CONF_SILENT_MODE_FRACTION) == fraction),
            f"errors={errors} stored={entry.options.get(const.CONF_SILENT_MODE_FRACTION)!r}",
        )
        if refused:
            await recover(flow, "grid_connection", {**GRID_CONNECTION_ANSWERS, **SAVE_CLOSE})
    # The other half of the pair: the thermal page raising the floor, or
    # declaring on/off, under a kept 0.6 schedule is refused on the floor; the
    # same save with no schedule kept is the null row.
    for kept, refused in (("22:00-06:00", True), ("", False)):
        flow, entry, _ = fresh_options({const.CONF_HEAT_PUMP_MAX_POWER: 3.5, const.CONF_SILENT_MODE_WINDOWS: kept,
                                        const.CONF_SILENT_MODE_FRACTION: 0.6})
        await flow.async_step_thermal_model(None)
        result = await submit(flow, "thermal_model", {
            const.CONF_HEAT_PUMP_MIN_POWER: 3.0, const.CONF_HEAT_PUMP_MAX_POWER: 3.5,
            const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_ON_OFF})
        errors = result.get("errors") or {}
        check(
            "opt_thermal_model", "error" if refused else "happy",
            f"declaring on/off at a 3.0 kW floor with {'a kept 0.6 silent schedule is refused on the floor' if refused else 'no silent schedule saves'} (R11-D12-clamped-floor)",
            (errors == {const.CONF_HEAT_PUMP_MIN_POWER: "silent_mode_under_floor"}
             and const.CONF_HEAT_PUMP_MIN_POWER not in entry.options)
            if refused else (not errors and entry.options.get(const.CONF_HEAT_PUMP_MIN_POWER) == 3.0),
            f"errors={errors} stored={entry.options.get(const.CONF_HEAT_PUMP_MIN_POWER)!r}",
        )
        if refused:
            await recover(flow, "thermal_model", {const.CONF_HEAT_PUMP_MIN_POWER: 2.0, **SAVE_CLOSE})
    # The pre-fill page's rule (_prefill_errors), on a save carrying the schedule.
    _sf_onoff = {**_sf_plant, const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_ON_OFF}
    check(
        "device_prefill", "error",
        "the pre-fill save of a 0.6 silent schedule over an on/off 3.0 kW floor is refused on the fraction; "
        "at 0.9 it is not (R11-D12-clamped-floor)",
        config_flow._prefill_errors({const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 0.6}, _sf_onoff)
        == {const.CONF_SILENT_MODE_FRACTION: "silent_mode_under_floor"}
        and config_flow._prefill_errors({const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_SILENT_MODE_FRACTION: 0.9}, _sf_onoff) == {},
    )
    # The predicate's domain: the ceiling at the floor exactly is no refusal;
    # a fraction under CAPACITY_FLOOR_FRACTION reads as that floor; 1.0 is the
    # uncapped rule's, never this one's; legacy clamp_planned_levels True is a
    # declared on/off compressor.
    _sf = config_flow._silent_floor_errors
    _sf_win = {const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00"}
    _sf_rows = (
        ({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 0.6}, {**_sf_onoff, const.CONF_HEAT_PUMP_MIN_POWER: 2.1}, {}),
        ({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 0.6}, {**_sf_onoff, const.CONF_HEAT_PUMP_MIN_POWER: 2.1 + 1e-6}, {"f": "silent_mode_under_floor"}),
        ({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 0.1}, {**_sf_onoff, const.CONF_HEAT_PUMP_MIN_POWER: 2.0}, {}),
        ({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 1.0}, {**_sf_onoff, const.CONF_HEAT_PUMP_MAX_POWER: 2.0}, {}),
        ({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 0.6}, {**_sf_plant, const.CONF_CLAMP_PLANNED_LEVELS: True}, {"f": "silent_mode_under_floor"}),
        ({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 0.6}, {**_sf_plant, const.CONF_CLAMP_PLANNED_LEVELS: False}, {}),
        ({const.CONF_SILENT_MODE_FRACTION: 0.6}, {**_sf_onoff, const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00"}, {"f": "silent_mode_under_floor"}),
        ({const.CONF_SILENT_MODE_WINDOWS: ""}, {**_sf_onoff, const.CONF_SILENT_MODE_FRACTION: 0.6}, {}),
    )
    # The slack's boundary: a floor exactly 1e-9 over the ceiling (asserted, not assumed) is float
    # noise and no refusal; at any closer slack, or with <=, it would be refused.
    _sf_at = config_flow.silent_mode.ceiling_kw(0.6, 3.5) + 1e-9
    _sf_rows += (({**_sf_win, const.CONF_SILENT_MODE_FRACTION: 0.6}, {**_sf_onoff, const.CONF_HEAT_PUMP_MIN_POWER: _sf_at}, {}),)
    _sf_bad = [i for i, (saved, current, want) in enumerate(_sf_rows) if _sf(saved, current, "f") != want]
    _sf_bad += [] if _sf_at - 1e-9 == config_flow.silent_mode.ceiling_kw(0.6, 3.5) else ["the boundary row's precondition"]
    check(
        "opt_grid_connection", "happy",
        f"the silent-floor rule reads its whole domain right ({len(_sf_rows)} rows: the boundary, the "
        "fraction floor, the uncapped fraction, the legacy key both ways, either half stored, a cleared window, "
        "the slack's edge)",
        not _sf_bad, f"wrong rows {_sf_bad}",
    )

    # #1067 W1067-G5: control of the pump's disinfection switch needs the
    # switch. Control with none is refused on the mode's own field and saves
    # nothing, while control with one saves both keys. Observe with none (the
    # default) saves as before, and clearing the switch writes None rather than
    # leaving the old one in force under the options merge.
    flow, entry, _ = fresh_options()
    await flow.async_step_hot_water_tank(None)
    result = await submit(
        flow,
        "hot_water_tank",
        {
            **HOT_WATER_TANK_ANSWERS,
            const.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_CONTROL,
        },
    )
    check(
        "opt_hot_water_tank",
        "error",
        "disinfection control with no switch is refused, not saved (#1067)",
        shows(result, "hot_water_tank")
        and result.get("errors", {}).get(const.CONF_DHW_DISINFECTION_MODE)
        == "disinfection_control_needs_entity"
        and not entry.options,
        f"errors={result.get('errors')} options={sorted(entry.options)}",
    )
    await recover(
        flow,
        "hot_water_tank",
        {
            **HOT_WATER_TANK_ANSWERS,
            const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.pump_disinfection",
            const.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_CONTROL,
            **SAVE_CLOSE,
        },
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_hot_water_tank(None)
    result = await submit(
        flow,
        "hot_water_tank",
        {
            **HOT_WATER_TANK_ANSWERS,
            const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.pump_disinfection",
            const.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_CONTROL,
        },
    )
    check(
        "opt_hot_water_tank",
        "happy",
        "disinfection control with a switch saves both keys (#1067)",
        not result.get("errors")
        and entry.options.get(const.CONF_DHW_DISINFECTION_SWITCH_ENTITY)
        == "switch.pump_disinfection"
        and entry.options.get(const.CONF_DHW_DISINFECTION_MODE) == FREQ_MODE_CONTROL,
        f"errors={result.get('errors')} options={dict(entry.options)}",
    )
    # The stored mode is control now: clearing the switch without moving the
    # mode back is the same refusal, judged over what would be stored.
    await flow.async_step_hot_water_tank(None)
    result = await submit(flow, "hot_water_tank", dict(HOT_WATER_TANK_ANSWERS))
    check(
        "opt_hot_water_tank",
        "error",
        "clearing the switch under a stored control mode is refused (#1067)",
        shows(result, "hot_water_tank")
        and result.get("errors", {}).get(const.CONF_DHW_DISINFECTION_MODE)
        == "disinfection_control_needs_entity"
        and entry.options.get(const.CONF_DHW_DISINFECTION_SWITCH_ENTITY)
        == "switch.pump_disinfection",
        f"errors={result.get('errors')} options={dict(entry.options)}",
    )
    result = await submit(
        flow,
        "hot_water_tank",
        {
            **HOT_WATER_TANK_ANSWERS,
            const.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_OBSERVE,
        },
    )
    check(
        "opt_hot_water_tank",
        "happy",
        "observe with the switch cleared saves, and the switch saves as None (#1067)",
        not result.get("errors")
        and entry.options.get(const.CONF_DHW_DISINFECTION_SWITCH_ENTITY) is None
        and entry.options.get(const.CONF_DHW_DISINFECTION_MODE) == FREQ_MODE_OBSERVE,
        f"errors={result.get('errors')} options={dict(entry.options)}",
    )
    await recover(
        flow,
        "hot_water_tank",
        {**HOT_WATER_TANK_ANSWERS, const.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_OBSERVE, **SAVE_CLOSE},
    )

    # #1067 W1067-G6: a compressor-frequency SENSOR alone observes, but only
    # a number entity can be written, so choosing control without one is
    # refused on the mode field and saves nothing. A number with control,
    # and a sensor with observe and its own Hz range, both save.
    flow, entry, _ = fresh_options()
    await flow.async_step_entities_metering(None)
    result = await submit(
        flow,
        "entities_metering",
        {
            const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
            const.CONF_FREQ_CONTROL_MODE: "control",
        },
    )
    check(
        "opt_entities_metering",
        "error",
        "control without a frequency number entity is refused on the mode field (#1067)",
        shows(result, "entities_metering")
        and result.get("errors", {}).get(const.CONF_FREQ_CONTROL_MODE)
        == "freq_control_needs_number"
        and not entry.options,
        f"type={result.get('type')} errors={result.get('errors')} options={entry.options!r}",
    )
    await recover(
        flow,
        "entities_metering",
        {const.CONF_COMPRESSOR_FREQ_ENTITY: "number.freq", const.CONF_FREQ_CONTROL_MODE: "control", **SAVE_CLOSE},
    )
    # #4417: an inverted or empty compressor Hz range leaves FrequencyMap
    # nothing to learn (span <= 0), so it is refused on the min field with
    # nothing saved. A min submitted alone is judged against the stored max,
    # and an ordered range saves.
    for answers, stored in (
        ({const.CONF_COMPRESSOR_FREQ_MIN_HZ: 250, const.CONF_COMPRESSOR_FREQ_MAX_HZ: 1}, {}),
        ({const.CONF_COMPRESSOR_FREQ_MIN_HZ: 60, const.CONF_COMPRESSOR_FREQ_MAX_HZ: 60}, {}),
        ({const.CONF_COMPRESSOR_FREQ_MIN_HZ: 90}, {const.CONF_COMPRESSOR_FREQ_MAX_HZ: 80.0}),
    ):
        flow, entry, _ = fresh_options(stored)
        await flow.async_step_entities_metering(None)
        result = await submit(flow, "entities_metering", answers)
        check(
            "opt_entities_metering",
            "error",
            f"compressor Hz range {answers} over {stored} is refused on the min field (#4417)",
            shows(result, "entities_metering")
            and result.get("errors", {}).get(const.CONF_COMPRESSOR_FREQ_MIN_HZ)
            == "freq_min_not_below_max"
            and dict(entry.options) == stored,
            f"type={result.get('type')} errors={result.get('errors')} options={entry.options!r}",
        )
        await recover(
            flow,
            "entities_metering",
            {const.CONF_COMPRESSOR_FREQ_MIN_HZ: 30, const.CONF_COMPRESSOR_FREQ_MAX_HZ: 110, **SAVE_CLOSE},
        )
    # R11-OWNER-FLOW-METER-HEAT (b): a flow sensor is measured heat only with
    # both of the heat pump's water probes, so saving one without them is
    # refused (``flow_meter.needs_probes``); with both stored it saves.
    _probes = (const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
    _flow_save = {const.CONF_FLOW_METER_ENTITY: "sensor.flow", **SAVE_CLOSE}
    refused_flow, refused_entry, _ = fresh_options({_probes[0]: "sensor.sup", _probes[1]: None})
    await refused_flow.async_step_entities_metering(None)
    refused = await submit(refused_flow, "entities_metering", _flow_save)
    refused_options = dict(refused_entry.options)
    flow, _, _ = fresh_options({_probes[0]: "sensor.sup", _probes[1]: "sensor.ret"})
    await flow.async_step_entities_metering(None)
    saved = await submit(flow, "entities_metering", _flow_save)
    check(
        "opt_entities_metering",
        "error",
        "a flow sensor without both heat-pump water probes is refused and saves nothing; "
        "with both stored it saves (null control)",
        shows(refused, "entities_metering")
        and (refused.get("errors") or {}).get("base") == "flow_meter_needs_probes"
        and const.CONF_FLOW_METER_ENTITY not in refused_options
        and saved.get("type") == "create_entry"
        and (saved.get("data") or {}).get(const.CONF_FLOW_METER_ENTITY) == "sensor.flow",
        f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
    )
    await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
    # R11-OUTSIDE-COP-SOURCE part 2 (#4002, Markus8510): a COP sensor with
    # neither a power meter nor a heat counter is refused
    # (``flow_meter.cop_entity_needs_power``); saved beside a power meter it saves.
    _cop_save = {const.CONF_COP_ENTITY: "sensor.cop", **SAVE_CLOSE}
    refused_flow, refused_entry, _ = fresh_options()
    await refused_flow.async_step_entities_metering(None)
    refused = await submit(refused_flow, "entities_metering", _cop_save)
    refused_options = dict(refused_entry.options)
    flow, _, _ = fresh_options()
    await flow.async_step_entities_metering(None)
    saved = await submit(flow, "entities_metering", {const.CONF_POWER_ENTITY: "sensor.hp_power", **_cop_save})
    check(
        "opt_entities_metering",
        "error",
        "a COP sensor without a power meter or a heat counter is refused and saves nothing; "
        "saved beside a power meter it saves (null control)",
        shows(refused, "entities_metering")
        and (refused.get("errors") or {}).get("base") == "cop_entity_needs_power"
        and const.CONF_COP_ENTITY not in refused_options
        and saved.get("type") == "create_entry"
        and (saved.get("data") or {}).get(const.CONF_COP_ENTITY) == "sensor.cop",
        f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
    )
    await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
    # R11-OWNER-FLOW-METER-HEAT-P2 (f): behind a valve the house probes pre-fill
    # from the valve outlet and the floor return; the browser posts the pre-fill
    # back untouched, and without a house flow sensor neither is stored.
    _hs, _hr = const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY
    flow, entry, _ = fresh_options({const.CONF_MIXING_VALVE_MODE: "manual",
                                    const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.vout",
                                    const.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.fret"})
    shown = await flow.async_step_entities_metering(None)
    pre = (suggested_value(shown, _hs), suggested_value(shown, _hr))
    await flow.async_step_entities_metering(shown["data_schema"](_untouched_post(shown["data_schema"])))
    check(
        "opt_entities_metering",
        "happy",
        "the house probes pre-fill from the valve outlet and floor return; an untouched save stores neither",
        pre == ("sensor.vout", "sensor.fret") and _hs not in entry.options and _hr not in entry.options,
        f"pre={pre} stored={entry.options.get(_hs)!r}/{entry.options.get(_hr)!r}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_entities_metering(None)
    result = await submit(
        flow,
        "entities_metering",
        {
            const.CONF_COMPRESSOR_FREQ_ENTITY: "number.freq",
            const.CONF_FREQ_CONTROL_MODE: "control",
        },
    )
    check(
        "opt_entities_metering",
        "happy",
        "control with a frequency number entity saves (#1067)",
        not result.get("errors")
        and entry.options.get(const.CONF_FREQ_CONTROL_MODE) == "control",
        f"errors={result.get('errors')} options={entry.options!r}",
    )
    flow, entry, _ = fresh_options()
    await flow.async_step_entities_metering(None)
    result = await submit(
        flow,
        "entities_metering",
        {
            const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
            const.CONF_FREQ_CONTROL_MODE: "observe",
            const.CONF_COMPRESSOR_FREQ_MIN_HZ: 25.0,
            const.CONF_COMPRESSOR_FREQ_MAX_HZ: 95.0,
        },
    )
    check(
        "opt_entities_metering",
        "happy",
        "a sensor-only observe install saves its own Hz range (#1067)",
        not result.get("errors")
        and entry.options.get(const.CONF_COMPRESSOR_FREQ_SENSOR) == "sensor.hz"
        and entry.options.get(const.CONF_COMPRESSOR_FREQ_MIN_HZ) == 25.0
        and entry.options.get(const.CONF_COMPRESSOR_FREQ_MAX_HZ) == 95.0,
        f"errors={result.get('errors')} options={entry.options!r}",
    )

    # The grid_fees page's catalog application: choosing a DSO product
    # writes that product's rules and mode over whatever the page carried.
    dso_product = "ellevio_villa_effekt_2026"
    catalog_row = config_flow.grid_fee.SWEDEN_CATALOG[dso_product]
    flow, entry, _ = fresh_options()
    await flow.async_step_grid_fees(None)
    result = await submit(
        flow,
        "grid_fees",
        {**GRID_FEES_ANSWERS, const.CONF_DSO_PRODUCT: dso_product},
    )
    check(
        "opt_grid_fees",
        "happy",
        "a catalog DSO product writes its own rules and mode over the page",
        shows_menu(result, "menu_grid")
        and entry.options.get(const.CONF_GRID_FEE_RULES)
        == catalog_row["grid_fee_rules"]
        and entry.options.get(const.CONF_GRID_FEE_MODE)
        == config_flow.grid_fee.MODE_RULES,
        f"rules={entry.options.get(const.CONF_GRID_FEE_RULES)!r} "
        f"mode={entry.options.get(const.CONF_GRID_FEE_MODE)!r}",
    )

    # D17-s1-01: the catalog writes when the product changes, never when the
    # page is saved again with the product already in force.
    edits = {
        const.CONF_GRID_FEE_RULES: "06:00-08:00 = 0.5",
        const.CONF_GRID_FEE_MODE: config_flow.grid_fee.MODE_ENTITY,
        const.CONF_PEAK_TARIFF_PRICE: 33.0,
        const.CONF_PEAK_TARIFF_HOURS: "07:00-20:00",
    }
    products = list(config_flow.grid_fee.SWEDEN_CATALOG)
    resaves = [(p, p) for p in products] + [(p, "none") for p in products]
    changes = [(was, p) for p in products for was in (None, "none", "retired_dso_2020", *products) if was != p]
    for name, pairs, kept in (
        ("a page saved again with the product in force, or with none, keeps the user's edits", resaves, True),
        ("a newly chosen DSO product writes over the earlier edits", changes, False),
    ):
        wrong = []
        for was, now in pairs:
            stored = {**edits, const.CONF_GRID_FEE_ENTITY: "sensor.fee"}
            if was is not None:
                stored[const.CONF_DSO_PRODUCT] = was
            flow, entry, hass = fresh_options(stored)
            hass.states.set("sensor.fee", FakeState("0.2"))
            page = {k: v for k, v in stored.items() if k.startswith("grid_fee")}
            # A refused submit first: it must not make the new product the one in force.
            refused = await submit(flow, "grid_fees", {**page, const.CONF_GRID_FEE_RULES: "bad", const.CONF_DSO_PRODUCT: now})
            result = await submit(flow, "grid_fees", {**page, const.CONF_DSO_PRODUCT: now})
            same = [k for k, v in edits.items() if entry.options.get(k) == v]
            if not refused.get("errors") or not shows_menu(result, "menu_grid") or len(same) != (len(edits) if kept else 0):
                wrong.append((was, now, same, result.get("errors")))
        check("opt_grid_fees", "happy", name, pairs and not wrong, f"{wrong!r}")


# ---------------------------------------------------------------------------
# #304: the pages re-rendered over configuration that is already stored.
#
# Every options page builds its entity fields via the options registry whose two arms differ only in whether a default is attached. Every
# walk above starts from an entry with no options, so only the empty arm had
# ever run -- and the arm that never ran is the one that carries the user's
# saved sensor back onto the form. When it fails the field renders blank
# over a stored value, and because the frontend submits the whole form, the
# next save writes that blank back: the setting disappears without anyone
# touching it. That is not hypothetical here -- the entities page shipped a
# version of this wipe once already (see the module docstring).
# ---------------------------------------------------------------------------
_NO_DEFAULT = object()

# Distinct from FakeConfig's home point (59.33, 18.07), so "the stored
# location was kept" cannot be satisfied by the fallback.
SEEDED_LOCATION = {"latitude": 55.605, "longitude": 13.003}

# One stored value per entity field registered on each options page. Keyed by the page that renders it, because the assertion is
# per-page: each of these is a different closure in a different method.
SEEDED_ENTITIES = {
    "entities_metering": {
        const.CONF_SOLAR_RADIATION_ENTITY: "sensor.solar_radiation",
        const.CONF_POWER_ENTITY: "sensor.pump_power",
        const.CONF_ENERGY_ENTITY: "sensor.pump_energy",
        const.CONF_HOUSE_POWER_ENTITY: "sensor.house_power",
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.compressor_freq",
        const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.compressor_freq",
    },
    "hot_water_tank": {
        const.CONF_DHW_INLET_ENTITY: "sensor.dhw_inlet",
        const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.pump_disinfection",
    },
    "hot_water_pumps": {const.CONF_VVC_PUMP_ENTITY: "switch.vvc_pump"},
    "grid_fees": {const.CONF_GRID_FEE_ENTITY: "sensor.grid_fee"},
    "solar_pv": {
        const.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.export_price",
        const.CONF_PV_PRODUCTION_ENTITY: "sensor.pv_production",
    },
    "away": {const.CONF_AWAY_PRESENCE_ENTITY: "person.resident"},
}


def schema_default(result, key):
    """The value a rendered form's marker presents for one key.

    Read from ``default`` or, failing that, from
    ``description["suggested_value"]``: those are the two ways a form pre-fills
    a field and the frontend shows and posts them alike, so what this reads is
    the value the form presents, not the mechanism. Marker ``_NO_DEFAULT`` is
    used when the marker has neither: ``vol.Optional(key)`` parks
    voluptuous's UNDEFINED sentinel in ``default``, which is not callable.
    That is exactly the difference between the two arms of the ``_STORED``
    rule, so the sentinel has to be distinguishable from a stored ``None``.
    """
    schema = result.get("data_schema")
    for marker, _value in _presented_fields(schema):
        if str(getattr(marker, "schema", marker)) != key:
            continue
        default = getattr(marker, "default", None)
        if callable(default):
            return default()
        return (getattr(marker, "description", None) or {}).get(
            "suggested_value", _NO_DEFAULT
        )
    return _NO_DEFAULT


async def options_seeded_prefill():
    """Every page re-rendered over stored values, and over none (#304)."""
    R.section("options: pages re-rendered over configuration already stored")

    seeded = {k: v for page in SEEDED_ENTITIES.values() for k, v in page.items()}
    seeded[const.CONF_SOLAR_LOCATION] = dict(SEEDED_LOCATION)

    for page, fields in SEEDED_ENTITIES.items():
        stored_flow, _, _ = fresh_options(pre_options=dict(seeded))
        empty_flow, _, _ = fresh_options()
        stored_form = await getattr(stored_flow, f"async_step_{page}")(None)
        empty_form = await getattr(empty_flow, f"async_step_{page}")(None)
        carried = {key: schema_default(stored_form, key) for key in fields}
        # The null control, and the reason this is two renders rather than
        # one: an unseeded page must carry NO default for the same fields.
        # Without it the check would pass just as well on a page that
        # always attaches one, which would pin nothing about the stored
        # value ever reaching the form.
        unseeded = {key: schema_default(empty_form, key) for key in fields}
        check(
            f"opt_{page}",
            "happy",
            f"the {page} page re-renders its stored entities as pre-fills",
            carried == fields,
            f"carried={carried} want={fields}",
        )
        check(
            f"opt_{page}",
            "happy",
            f"the {page} page carries no entity default when nothing is stored",
            all(value is _NO_DEFAULT for value in unseeded.values()),
            f"unseeded={ {k: (v is _NO_DEFAULT) for k, v in unseeded.items()} }",
        )

    # The map field is the same hazard in a different shape: a configured
    # point must survive a re-render rather than snapping back to the HA home
    # location. That is a silently wrong answer rather than an empty one,
    # because the user cannot see that the map moved.
    stored_flow, _, _ = fresh_options(pre_options=dict(seeded))
    empty_flow, _, hass = fresh_options()
    stored_form = await stored_flow.async_step_entities_metering(None)
    empty_form = await empty_flow.async_step_entities_metering(None)
    kept = schema_default(stored_form, const.CONF_SOLAR_LOCATION)
    home = schema_default(empty_form, const.CONF_SOLAR_LOCATION)
    check(
        "opt_entities_metering",
        "happy",
        "a configured solar location is kept, not replaced by the HA home point",
        kept == SEEDED_LOCATION,
        f"kept={kept!r} want={SEEDED_LOCATION!r}",
    )
    check(
        "opt_entities_metering",
        "happy",
        "with no configured location the map falls back to the HA home point",
        home == {
            "latitude": hass.config.latitude,
            "longitude": hass.config.longitude,
        },
        f"home={home!r}",
    )


#: Entity keys configured on one page and reachable from every other, used to
#: ask whether a page's save stays inside its own schema (#542). Each is a key
#: some page's submit path cleans to ``None`` when absent, so a page that
#: cleans one it never offered destroys it.
CROSS_PAGE_SEED = {
    const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.wood_stove",
    const.CONF_AWAY_PRESENCE_ENTITY: "person.resident",
    const.CONF_GRID_FEE_ENTITY: "sensor.grid_fee",
    const.CONF_PV_PRODUCTION_ENTITY: "sensor.pv_production",
    const.CONF_DHW_INLET_ENTITY: "sensor.dhw_inlet",
    const.CONF_VVC_PUMP_ENTITY: "switch.vvc_pump",
    const.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.humidity",
    const.CONF_DHW_SETPOINT_ENTITY: "number.dhw_setpoint",
}


async def options_cross_page_save_scope():
    """A no-op save must not write keys the page never offered (#542).

    Every option page is driven, and the page list is read from
    ``_OPTION_PAGES`` rather than named here. That derivation is the point:
    #542 survived because both hand-written witnesses iterate hand-written
    page lists, so a page absent from them is a page nothing asks about, and
    ``learning`` was absent from both.

    Each page is rendered over a seeded entry, then submitted with exactly
    the values it rendered -- opening a page and pressing Save without
    editing anything. Afterwards every seeded key the page did NOT offer must
    still hold its seeded value. Pages that DO offer a key are excluded by
    derivation, so no page has to be listed here as an exception. A page that
    legitimately derives a key it does not show writes a key the seed does
    not carry, so it never trips this.

    Two controls, because the assertion is a negative one. The save must
    really have happened (a page that refused to save would preserve every
    key while proving nothing). Also, the seed must really be on disk before
    the save, or the comparison is against a value that was never there.
    """
    R.section("options: a page's save stays inside its own schema (#542)")
    for page in [p.step for p in config_flow._OPTION_PAGES]:
        flow, entry, _ = fresh_options(pre_options=dict(CROSS_PAGE_SEED))
        form = await getattr(flow, f"async_step_{page}")(None)
        if form.get("type") != "form":
            continue
        presented = list(_presented_fields(form.get("data_schema")))
        offered = {str(getattr(marker, "schema", marker)) for marker, _ in presented}
        unseeded = {
            key: entry.options.get(key)
            for key, value in CROSS_PAGE_SEED.items()
            if entry.options.get(key) != value
        }
        answers = {}
        for marker, _value in presented:
            default = getattr(marker, "default", None)
            if not callable(default):
                continue
            try:
                answers[str(getattr(marker, "schema", marker))] = default()
            except Exception:
                pass
        result = await submit(flow, page, answers)
        if result.get("type") == "form" and result.get("step_id") == page and not result.get("errors"):
            # A page whose submit opens a preview of its own step (the Modbus
            # pre-fill) saves on the preview's submit: press Save there too,
            # still editing nothing.
            result = await submit(flow, page, {})
        recovered = False
        if page == "modbus_prefill" and result.get("errors") == {"base": "prefill_nothing_suggested"}:
            # D4-s2-02: no package, so the untouched submit is refused on the
            # page. The package arrives, and its preview is saved with every
            # suggestion cleared.
            for entity_id, state in _g7_states().items():
                flow.hass.states.set(entity_id, state)
            result = await recover(flow, page, answers, rest=((page, dict(SAVE_CLOSE)),))
            recovered = result.get("type") == "create_entry"
        clobbered = {
            key: entry.options.get(key)
            for key, value in CROSS_PAGE_SEED.items()
            if key not in offered and entry.options.get(key) != value
        }
        check(
            f"opt_{page}",
            "happy",
            f"a no-op save on the {page} page leaves keys it never offered alone",
            (result.get("type") == "menu" or recovered) and not unseeded and not clobbered,
            f"saved={result.get('type')}/{result.get('step_id')} "
            f"offered={len(offered)} unseeded_before={unseeded} "
            f"clobbered={clobbered}",
        )




# ---------------------------------------------------------------------------
# #223: the settings registry, and the invariants it makes structural.
#
# Every list below is DERIVED -- pages from ``_OPTION_PAGES``, fields from the
# rendered schema -- so a page the registry gains is covered without anyone
# remembering it. That is the property the two witnesses above lack: their
# hand-written page lists are why #542 lived, and their union still does not
# reach ``entities_pump``.
#
# The walks here go through ``_presented_fields``, which recurses into a
# ``section()``. A one-level walk does not FAIL on a grouped page, it
# silently stops asserting (the same shape as a fixture that moves once and
# then goes quiet). The recursion is therefore proved below against a
# synthetically grouped page, with the null control that an ungrouped page
# gains nothing.
# ---------------------------------------------------------------------------

#: The wood block is revealed by its toggle, and the hybrid source's block
#: (#4001) by its own. Seeded so the pages below cover those rows too;
#: without it eight of the building page's fields never render and the
#: assertions pass over a smaller tree than the flow really has. The per-day
#: block (#1260) reveals on its own toggle the same way, and so do the heat
#: curve's kind persistent rows on their stored kind.
#: Two floors of fan convectors, which reveal a fan entity each.
FANS_SEED = {
    const.CONF_TWO_ZONE_MODE: "on",
    const.CONF_ZONE_EMITTERS: {floor: [{"kind": const.EMITTER_FAN_CONVECTORS}] for floor in ("upper", "lower")},
}
REGISTRY_SEED = {
    const.CONF_WOOD_FURNACE_ENABLED: True,
    const.CONF_HYBRID_SOURCE_ENABLED: True,
    const.CONF_ROOM_SOURCE_A_KIND: "masonry",
    const.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
    const.CONF_DHW_WINDOWS_BY_DAY: True,
    const.CONF_HEAT_CURVE_TARGET_KIND: const.HEAT_CURVE_KIND_PERSISTENT,
    # A water space set-point reveals its lift and ceiling.
    const.CONF_SPACE_SETPOINT_UNIT: "flow",
    # A heat-curve output is a peak-guard lever: it reveals the guard's two
    # rows (R11-D12-peak-guard-lever).
    const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl110/displace/set",
}
#: The render check's seed: a power switch also reveals the frost hold's two
#: rows, a mode select the no-cooling-circuit row, an ECL110 command topic
#: the curve learner's row, and a COP sensor its source and hot-water rows.
#: Kept apart, as the clearable roster needs the pickers offered undefaulted.
REGISTRY_RENDER_SEED = {
    **REGISTRY_SEED,
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp",
    const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode",
    const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set",
    const.CONF_COP_ENTITY: "sensor.cop",
}


def bare_options(pre_options=None):
    """An options flow over an entry with NO setup data at all.

    ``fresh_options`` seeds ``BASE_ENTRY_DATA``, which already configures
    ``indoor_temp_entity`` and ``heat_pump_switch_entity`` -- so those two
    render defaulted there, and "offered undefaulted" would classify them as
    ordinary fields. The empty arm is only observable on an entry that
    genuinely holds nothing.
    """
    flow = config_flow.HeatPumpOptimizerOptionsFlow(
        FakeEntry(data={}, options=dict(pre_options or {}))
    )
    flow.hass = FakeHass()
    return flow


def offered_entity_fields(result):
    """``{key: pre-fill}`` for every entity picker a rendered page offers.

    ``NO_DEFAULT`` where the marker presents nothing: a stored value is
    offered as a ``suggested_value`` and an unconfigured slot with no
    suggestion as nothing at all, and that is exactly the difference between
    the two arms of the registry's ``_STORED`` rule. Reads the same presented
    value ``entity_field_defaults`` does, rather than a second copy of the
    rule -- a reader re-implemented is a reader that can disagree.
    """
    return entity_field_defaults(result)


def offered_clearable_fields(result):
    """:func:`offered_entity_fields` and every number and choice too: those
    offered undefaulted (``space_setpoint_high_limit_c``, ``heater_on_power_meter``)
    are ``_STORED`` rows and clear the same way; one with a default is never ``NO_DEFAULT``."""
    return entity_field_defaults(result, ("EntitySelector", "NumberSelector", "SelectSelector"))


def rendered_keys(result):
    """Every option key a rendered page presents, section nesting included."""
    schema = result.get("data_schema")
    return {
        str(getattr(marker, "schema", marker))
        for marker, _value in _presented_fields(schema)
    } - {const.CONF_AFTER_SAVE}


async def registry_drives_every_page():
    """#223: one table decides which fields a page has and which menu shows it.

    Three declarations that used to be three hand-kept copies of one fact --
    the page's markers, its clearable keys, and its menu membership -- and one
    of them was wrong at the merge base without anything failing.
    """
    R.section("options: the settings registry drives every page (#223)")
    Flow = config_flow.HeatPumpOptimizerOptionsFlow
    pages = [p.step for p in config_flow._OPTION_PAGES]
    rows = getattr(config_flow, "_OPTION_FIELDS", ())
    dynamic_rule = config_flow.DYNAMIC

    # The table against the code. Deriving the root menu and submenus from one column made
    # "the menus partition the pages" true by construction. The invariant with
    # teeth is now this one: a page in the table with no handler, or a handler
    # no menu offers, is unreachable either way.
    handlers = {
        name[len("async_step_") :]
        for name in dir(Flow)
        if name.startswith("async_step_")
    } - {"init", "back", "zone_group", config_flow.setup_page.APPLY_STEP,
         *(f"take_over_{k}" for k in config_flow.setup_page.setup_check.SUGGESTED_KEYS),
         *(n.step for n in config_flow._MENU_NODES
                          if isinstance(n, settings_index.Menu))}
    check(
        "registry",
        "happy",
        "the page table and the step handlers describe the same pages",
        handlers == set(pages) and len(pages) > 1,
        f"listed with no handler {sorted(set(pages) - handlers)}, "
        f"handled but unlisted {sorted(handlers - set(pages))}",
    )

    # Transient controls a page renders that are NOT registry rows (including the pre-fill
    # page's device pick and factory_reset/find_setting/quick_setup): (#1067 W1067-G7b-1). It is read once, to decide where
    # that visit's suggestions come from, and never stored -- so it has no
    # ``_F`` row, no default and no entry in ``_ABSENT_FALLBACKS``. The check
    # below would otherwise refuse it. This is a design choice stated rather
    # than a hole: the allowance is keyed on the production constant so it
    # cannot drift from the field the page renders. Moreover, the two checks
    # after the loop hold it to being transient: it is not an option key, and
    # the page's own walk asserts it is never written to the entry's options.
    transient = {"modbus_prefill": {config_flow._PREFILL_DEVICE}}
    # #1258: the quick-setup questions page. Its five toggles are transient
    # questions exactly like the device pick -- named in ``quick_setup`` and
    # mapped onto option keys only by ``quick_setup.derive``. They thus join
    # the transient allowance, keyed on the module's own SHIPPED_ANSWERS (the
    # one source the fresh form's defaults and derive's fallbacks also read,
    # so the allowance cannot drift from the fields the page renders).
    transient["quick_setup"] = set(quick_setup.SHIPPED_ANSWERS)
    # R10-FACTORY-RESET: the reset's scope and its confirmation are read once
    # and never stored -- the page aborts the flow after the reset, so nothing
    # reaches the entry's options. Keyed on the production schema.
    transient["factory_reset"] = {str(key) for key in config_flow._FACTORY_RESET_SCHEMA.schema}
    # #4244: the find page's one field picks a page to open; it is flow control
    # and never saved (``options_find_setting`` asserts the entry is unchanged).
    transient["find_setting"] = {settings_index.FIND_FIELD}
    # The zone list's pick opens a zone or finishes; the groups it saves are
    # the editor's draft, never a posted field.
    transient["zone_groups"] = {"zone_pick"}
    # The rest of that page's fields are not its own declarations but the
    # building pages': the questionnaire's one field list serves two flows by
    # design (``_questionnaire_fields``), and the two wood probes are the
    # building page's own rows. Keyed on the production objects that build
    # them, never hand-listed, and held to being real registry rows below --
    # a shared field the building pages stopped declaring would fail there.
    shared = {
        "quick_setup": set(config_flow._QUESTIONNAIRE_DEFAULTS)
        | {const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY},
    }
    check(
        "registry",
        "happy",
        "the non-registry controls are transient: none is an option key anywhere",
        not {key for keys in transient.values() for key in keys}
        & {row.key for row in rows},
        f"{transient} against the registry's keys",
    )
    _bp_rendered = rendered_keys(
        await bare_options(REGISTRY_SEED).async_step_building_preset(None)
    )
    check(
        "registry",
        "happy",
        "every field the questions page shares is declared where it lives",
        shared["quick_setup"] <= _bp_rendered | {row.key for row in rows},
        f"declared nowhere: "
        f"{sorted(shared['quick_setup'] - _bp_rendered - {row.key for row in rows})}",
    )

    undeclared = {}
    unrendered = {}
    _RS_SWAP_RENDER_SEED = {**REGISTRY_RENDER_SEED, **FANS_SEED, const.CONF_ROOM_SOURCE_A_KIND: "air-to-air", const.CONF_ROOM_SOURCE_B_KIND: "masonry"}
    for page in pages:
        seeds = (REGISTRY_RENDER_SEED, _RS_SWAP_RENDER_SEED) if page == "building" else (REGISTRY_RENDER_SEED,)
        rendered = set()
        for render_seed in seeds:
            flow = bare_options(render_seed)
            form = await getattr(flow, f"async_step_{page}")(None)
            rendered |= rendered_keys(form)
        declared = {row.key for row in rows if row.step == page}
        declared |= transient.get(page, set()) | shared.get(page, set())
        declared.discard("")
        for row in rows:
            if row.step != page or row.default is not dynamic_rule:
                continue
            # A block a callable builds is still declared BY the table; its
            # keys are read from the builder, not from the page, or this
            # check would be comparing the page with itself.
            declared |= {
                str(getattr(marker, "schema", marker))
                for marker in row.widget(dict(REGISTRY_RENDER_SEED))
            }
        if rendered - declared:
            undeclared[page] = sorted(rendered - declared)
        if declared - rendered:
            unrendered[page] = sorted(declared - rendered)
    check(
        "registry",
        "happy",
        "every field every page renders is a registry row for that page",
        not undeclared and not unrendered,
        f"rendered but not declared {undeclared}, declared but not rendered {unrendered}",
    )

    # R11-D12-peak-guard-lever: the guard's rows are offered only where it has
    # a lever -- hot water in the plan or a heat-curve output -- read off the
    # rendered page, one arm per lever and the lever-less null.
    _pg_keys = {const.CONF_PEAK_GUARD_ENABLED, const.CONF_PEAK_GUARD_MARGIN_KW}
    _pg_arms = {
        "none": ({}, False),
        "dhw": ({const.CONF_DHW_TANK_VOLUME: 200.0}, True),
        "dhw_switched_off": ({const.CONF_DHW_ENABLED: False, const.CONF_DHW_TANK_VOLUME: 200.0}, False),
        "ecl110_set": ({const.CONF_ECL110_DISPLACE_SET_TOPIC: "ecl/set"}, True),
        "ecl110_legacy": ({const.CONF_ECL110_COMMAND_TOPIC: "ecl/cmd"}, True),
        "curve_entity": ({const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve"}, True),
    }
    _pg_wrong = {}
    for _arm, (_seed, _want) in _pg_arms.items():
        _shown = rendered_keys(
            await bare_options(_seed).async_step_grid_connection(None)
        )
        if (_pg_keys <= _shown) is not _want or (_pg_keys & _shown and not _want):
            _pg_wrong[_arm] = sorted(_pg_keys & _shown)
    check(
        "registry",
        "happy",
        "the peak guard's rows render only where the guard has a lever",
        not _pg_wrong,
        f"wrong arms (arm: guard rows shown): {_pg_wrong}",
    )

    # The clearable roster. At the merge base this was a hand-kept tuple that
    # named ``away_return_entity`` -- a key no option page has ever offered --
    # and nothing failed, because its only reader is a seven-key hand list
    # that does not mention it.
    # The one number on the roster (``space_setpoint_high_limit_c``) and its one
    # choice (``heater_on_power_meter``, nothing chosen until answered) are read
    # with the pickers; the other undefaulted numbers are model parameters a
    # page suggests from the learned model, not ``_STORED`` rows.
    _RS_SWAP_SEED = {**REGISTRY_SEED, **FANS_SEED, const.CONF_ROOM_SOURCE_A_KIND: "air-to-air", const.CONF_ROOM_SOURCE_B_KIND: "masonry"}
    two_armed = {}
    for seed in (REGISTRY_SEED, _RS_SWAP_SEED):
        for page in pages:
            flow = bare_options(seed)
            shown = await getattr(flow, f"async_step_{page}")(None)
            pickers = offered_entity_fields(shown)
            for key, default in offered_clearable_fields(shown).items():
                if default is NO_DEFAULT and (key in pickers or key in (const.CONF_SPACE_SETPOINT_HIGH_LIMIT_C, const.CONF_HEATER_ON_POWER_METER)):
                    two_armed.setdefault(key, [])
                    if page not in two_armed[key]:
                        two_armed[key].append(page)
    roster = {row.key for row in config_flow._OPTION_FIELDS if row.default is config_flow.STORED}
    check(
        "registry",
        "happy",
        "the clearable roster is exactly the slots some page offers undefaulted",
        roster == set(two_armed) and len(two_armed) > 1,
        f"named but never offered {sorted(roster - set(two_armed))}, "
        f"offered but not named {sorted(set(two_armed) - roster)}",
    )

    # Both arms, on every page rather than on the ten the two hand-written
    # witnesses reach between them. A registry that attached a default to
    # every field would pass the second half and fail the first.
    _rs_swap_keys = {const.CONF_ROOM_SOURCE_A_POWER_ENTITY, const.CONF_ROOM_SOURCE_B_SURFACE_ENTITY, const.CONF_UPPER_FAN_ENTITY, const.CONF_LOWER_FAN_ENTITY}
    per_page = {}
    for key, owners in two_armed.items():
        for page in owners:
            per_page.setdefault(page, {})[key] = (
                51.0 if key == const.CONF_SPACE_SETPOINT_HIGH_LIMIT_C else f"sensor.registry_{key}")
    not_carried = {}
    for page, stored in sorted(per_page.items()):
        main_stored = {k: v for k, v in stored.items() if k not in _rs_swap_keys}
        swap_stored = {k: v for k, v in stored.items() if k in _rs_swap_keys}
        for seed, part in ((REGISTRY_SEED, main_stored), (_RS_SWAP_SEED, swap_stored)):
            if not part:
                continue
            flow = bare_options({**seed, **part})
            rendered = offered_clearable_fields(await getattr(flow, f"async_step_{page}")(None))
            wrong = {k: rendered.get(k) for k, v in part.items() if rendered.get(k) != v}
            if wrong:
                not_carried[page] = wrong
    check(
        "registry",
        "happy",
        "and every one of them re-renders its stored value as that field's pre-fill",
        not not_carried and len(per_page) > 1,
        f"{len(per_page)} page(s) carry a two-armed slot; wrong: {not_carried}",
    )


async def registry_walk_recurses():
    """The registry's own walk survives a grouped page (#568's precondition).

    ``section()`` nests the form without renaming the option keys, so a
    one-level walk over a grouped page returns nothing and every assertion
    built on it passes vacuously. The wide pages are grouped in this branch;
    this check still uses a synthetic wrap of the ungrouped pump page so the
    recursion is proved against a known, named key set, not only against the
    production grouping.
    """
    R.section("options: the registry walk reaches fields inside a section()")
    flow = bare_options(REGISTRY_SEED)
    flat = (await flow.async_step_entities_pump(None)).get("data_schema")
    inner = dict(flat.schema)

    def grouped(fields):
        """The grouping and nothing else: the same fields, one section."""
        return {
            "data_schema": vol.Schema(
                {
                    vol.Required("pump_signals"): section(
                        vol.Schema(fields), {"collapsed": True}
                    )
                }
            )
        }

    flat_fields = offered_entity_fields({"data_schema": flat})
    # Named rather than counted, so the check cannot go vacuous on a page
    # that stopped rendering its pickers: an empty set equals an empty set.
    signals = {
        const.CONF_HEAT_PUMP_MODE_ENTITY,
        const.CONF_HEAT_PUMP_DEFROST_ENTITY,
        const.CONF_HEAT_PUMP_ONLINE_ENTITY,
        const.CONF_HEAT_PUMP_FAULT_ENTITY,
        # R11-OWNER-FAULT-TEXT: the fault's code text, a list beside the alarm.
        const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES,
        # #1067: the pump's own electric heat and its night mode, on the same
        # page. Named here rather than counted for the reason above -- a
        # count would go on agreeing while a picker stopped rendering.
        const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
        const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
        const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
        # #3529: the duty under way, same page.
        const.CONF_HEAT_PUMP_DUTY_ENTITY,
        # #1067 again: the pump's own supply and return water, same page.
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
        # The pump's own start hysteresis per duty.
        const.CONF_SPACE_HYSTERESIS_ENTITY,
        const.CONF_DHW_HYSTERESIS_ENTITY,
    }
    check(
        "registry",
        "happy",
        "every pump-telemetry picker is reached through a section() too",
        set(offered_entity_fields(grouped(inner))) == signals
        and set(flat_fields) == signals,
        f"flat {sorted(flat_fields)}, "
        f"grouped {sorted(offered_entity_fields(grouped(inner)))}",
    )

    # The mutation an ungrouped page catches, still caught after grouping.
    dropped = const.CONF_HEAT_PUMP_FAULT_ENTITY
    minus = {
        marker: value
        for marker, value in inner.items()
        if str(getattr(marker, "schema", marker)) != dropped
    }
    check(
        "registry",
        "happy",
        "a field removed from inside the section leaves the walk's result",
        set(offered_entity_fields(grouped(minus))) == signals - {dropped},
        f"still reached: {sorted(offered_entity_fields(grouped(minus)))}",
    )

    # The over-fire control. In #568, the first recursion matched ordinary
    # selectors as well as sections, which gave 411 markers a nested key and
    # broke the committed fixture. Here the same fault would report fields
    # that are not entity pickers, or report them twice.
    one_level = {
        str(getattr(marker, "schema", marker))
        for marker, value in flat.schema.items()
        if type(value).__name__ == "EntitySelector"
    }
    check(
        "registry",
        "happy",
        "and an ungrouped page reaches exactly what one level reaches",
        set(flat_fields) == one_level and bool(one_level),
        f"recursive {sorted(flat_fields)}, one level {sorted(one_level)}",
    )


WIDE_PAGES = (
    "building",
    "hot_water_tank",
    "entities",
    "building_preset",
    "comfort",
    "tuning",
    "learning_features",
    "hot_water",
    "entities_metering",
    "thermal_model_zones",
)


async def wide_pages_grouped():
    """#516: the ten wide pages render ``section()`` blocks, and a nested
    submit stores flat option keys.
    """
    R.section("options: the ten wide pages are sectioned (#516)")
    missing = []
    for page in WIDE_PAGES:
        flow = bare_options(REGISTRY_SEED)
        form = await getattr(flow, f"async_step_{page}")(None)
        schema = form.get("data_schema")
        sections = [
            str(getattr(key, "schema", key))
            for key, value in (schema.schema.items() if schema else [])
            if _nested_schema(value) is not None
        ]
        if not sections:
            missing.append(page)
    check(
        "e4",
        "happy",
        "each of the ten wide pages renders at least one section()",
        not missing,
        f"ungrouped: {missing}",
    )

    flow = bare_options()
    form = await flow.async_step_comfort(None)
    schema = form["data_schema"]
    nested = nest_flat(
        schema,
        {
            const.CONF_TARGET_TEMP: 21.5,
            const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE,
        },
    )
    result = await flow.async_step_comfort(nested)
    stored = result.get("data") or {}
    check(
        "e4",
        "happy",
        "a nested comfort submit stores the option key, not the section name",
        stored.get(const.CONF_TARGET_TEMP) == 21.5 and "band" not in stored,
        f"stored keys={sorted(stored)}",
    )

    # Production widening must recurse: a stored out-of-range number inside
    # a section is the same un-submittable page #304 fixed at one level.
    bounded = config_flow.selector.NumberSelector(
        config_flow.selector.NumberSelectorConfig(
            min=0, max=10, step=1, mode=config_flow.selector.NumberSelectorMode.BOX
        )
    )
    grouped = vol.Schema(
        {
            "band": section(
                vol.Schema({vol.Optional("n", default=99): bounded}),
                {"collapsed": True},
            )
        }
    )
    _fitted, widened = config_flow._fit_stored_values(grouped)
    check(
        "e4",
        "happy",
        "widening reaches a number nested inside a section()",
        widened == ["n"],
        f"widened={widened}",
    )


# ---------------------------------------------------------------------------
# #304: the widening machinery's refusals.
#
# ``_fit_stored_values`` relaxes a bounded numeric field far enough to show
# what is already on disk, because a stored value outside a field's range
# makes the whole page un-submittable in silence. Its value is therefore
# entirely in when it declines to move. Widening on a value that is not a
# number, or on an infinity, would replace a real bound with garbage or with
# no bound at all, and the page would then accept anything. Each check below
# pairs the refusal with the widening that must still happen, because a
# function that returned None unconditionally would satisfy every refusal.
# ---------------------------------------------------------------------------
def _raising_default():
    raise RuntimeError("a default that cannot be produced")


async def widening_refusals():
    R.section("schema widening: what must NOT move a field's bounds")
    selector = config_flow.selector
    bounded = selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=0, max=10, step=1, mode=selector.NumberSelectorMode.BOX
        )
    )

    # A marker whose default raises is a broken field, not a reason to fail
    # the whole page: the suggested value it also carries must still be read.
    marker = vol.Optional(
        "field",
        default=_raising_default,
        description={"suggested_value": 7},
    )
    check(
        "schema_widening",
        "error",
        "a default that raises is skipped, the suggested value still read",
        config_flow._prefilled_values(marker) == [7],
        str(config_flow._prefilled_values(marker)),
    )
    working = vol.Optional(
        "field", default=lambda: 3, description={"suggested_value": 7}
    )
    check(
        "schema_widening",
        "happy",
        "a default that works is read alongside the suggested value",
        config_flow._prefilled_values(working) == [7, 3],
        str(config_flow._prefilled_values(working)),
    )

    # An unbounded field has nothing to widen. Real Home Assistant only
    # admits this shape in box mode (helpers/selector.py validate_slider),
    # which is why the config says so.
    unbounded = selector.NumberSelector(
        selector.NumberSelectorConfig(mode=selector.NumberSelectorMode.BOX)
    )
    check(
        "schema_widening",
        "error",
        "an unbounded number field is never rewritten",
        config_flow._widen_to_fit(unbounded, [10_000]) is None,
        repr(config_flow._widen_to_fit(unbounded, [10_000])),
    )
    for label, value in (
        ("a non-numeric", "not a number"),
        ("None", None),
        ("NaN", float("nan")),
        ("+inf", float("inf")),
        ("-inf", float("-inf")),
    ):
        check(
            "schema_widening",
            "error",
            f"{label} stored value leaves a bounded field's range alone",
            config_flow._widen_to_fit(bounded, [value]) is None,
            f"{label}: {config_flow._widen_to_fit(bounded, [value])!r}",
        )
    # The null control for all six refusals above: a finite out-of-range
    # value DOES widen, and only as far as it has to. Without this, a
    # ``_widen_to_fit`` that had stopped working entirely would pass every
    # refusal check in this section.
    widened = config_flow._widen_to_fit(bounded, [42.0])
    check(
        "schema_widening",
        "happy",
        "a finite out-of-range value widens the bound to exactly itself",
        widened is not None
        and widened.config["max"] == 42.0
        and widened.config["min"] == 0,
        repr(None if widened is None else dict(widened.config)),
    )

    # D14-s1-01: a slider's grid starts at its min. A min widened to a stored
    # 14.7 on a 0.5 grid put the field's default 21.0 off the reachable set.
    # The widened bound now moves outward onto the grid. A step "any" field
    # has no grid and widens to exactly the value.
    def _on_grid(cfg, value):
        steps = (value - cfg["min"]) / cfg["step"]
        return abs(steps - round(steps)) < 1e-9

    slider = selector.NumberSelector(selector.NumberSelectorConfig(
        min=15.0, max=25.0, step=0.5, mode=selector.NumberSelectorMode.SLIDER))
    low_w = config_flow._widen_to_fit(slider, [14.7])
    high_w = config_flow._widen_to_fit(slider, [25.3])
    any_w = config_flow._widen_to_fit(selector.NumberSelector(selector.NumberSelectorConfig(
        min=15.0, max=25.0, step="any", mode=selector.NumberSelectorMode.BOX)), [14.7])
    check(
        "schema_widening",
        "happy",
        "a widened slider keeps its grid: the default and the far bound stay reachable (D14-s1-01)",
        low_w is not None and low_w.config["min"] == 14.5 and low_w.config["max"] == 25.0
        and _on_grid(low_w.config, 21.0) and _on_grid(low_w.config, 25.0)
        and high_w is not None and high_w.config["max"] == 25.5 and high_w.config["min"] == 15.0
        and any_w is not None and any_w.config["min"] == 14.7,
        f"low {None if low_w is None else dict(low_w.config)} high "
        f"{None if high_w is None else dict(high_w.config)} any "
        f"{None if any_w is None else dict(any_w.config)}",
    )
    # The grid's two edges. A step of 0 is no grid: the bound is the value, never
    # a division by it. A stored value within float noise of a grid point
    # (14.4999999998, a round-trip's residue) widens to that point, not one step past.
    try:
        zero_w = config_flow._widen_to_fit(selector.NumberSelector(selector.NumberSelectorConfig(
            min=15.0, max=25.0, step=0, mode=selector.NumberSelectorMode.BOX)), [14.7])
        zero_min = None if zero_w is None else zero_w.config["min"]
    except ZeroDivisionError as err:
        zero_min = repr(err)
    noise_w = config_flow._widen_to_fit(slider, [14.4999999998])
    check(
        "schema_widening",
        "happy",
        "a step-0 field widens to exactly the value; float noise below a grid point widens to that point (D14-s1-01)",
        zero_min == 14.7 and noise_w is not None and noise_w.config["min"] == 14.5,
        f"step 0 -> min {zero_min!r}; 14.4999999998 on 15/0.5 -> "
        f"{None if noise_w is None else noise_w.config['min']!r}",
    )
    # The service surface (D14-s1-01's twelve seams): every number selector
    # services.yaml declares reaches its own max and example, or has no grid.
    import yaml as _svc_yaml
    from pathlib import Path
    _svc = _svc_yaml.safe_load(
        (Path(config_flow.__file__).parent / "services.yaml").read_text(encoding="utf-8"))
    _svc_fields, _svc_off = 0, []
    for _svc_name, _svc_def in (_svc or {}).items():
        for _f_name, _f in ((_svc_def or {}).get("fields") or {}).items():
            _num = ((_f or {}).get("selector") or {}).get("number")
            if not isinstance(_num, dict):
                continue
            _svc_fields += 1
            if not isinstance(_num.get("step", 1), (int, float)) or _num.get("min") is None:
                continue
            _grid = {"min": float(_num["min"]), "step": float(_num.get("step", 1))}
            for _what, _v in (("max", _num.get("max")), ("example", _f.get("example"))):
                if isinstance(_v, (int, float)) and not _on_grid(_grid, float(_v)):
                    _svc_off.append(f"{_svc_name}.{_f_name} {_what} {_v}")
    check(
        "schema_widening",
        "error",
        "every services.yaml number selector reaches its own max and example (D14-s1-01)",
        _svc_fields > 20 and not _svc_off,
        f"{_svc_fields} number fields; off grid: {_svc_off}",
    )

    # The whole-schema entry point: nothing to walk is not an error. The
    # mixin overrides `async_show_form` only.
    for label, schema in (("None", None), ("a non-schema", object())):
        fitted, widened_fields = config_flow._fit_stored_values(schema)
        check(
            "schema_widening",
            "error",
            f"{label} data_schema is returned untouched, with nothing widened",
            fitted is schema and widened_fields == [],
            f"{label}: fitted={fitted!r} widened={widened_fields!r}",
        )
    real_schema = vol.Schema({vol.Optional("field", default=lambda: 42.0): bounded})
    fitted, widened_fields = config_flow._fit_stored_values(real_schema)
    check(
        "schema_widening",
        "happy",
        "a schema holding an out-of-range default is widened and named",
        fitted is not real_schema and widened_fields == ["field"],
        f"widened={widened_fields!r}",
    )


# ---------------------------------------------------------------------------
# #304: the menu labels.
#
# The menu supplies its own labels because the frontend renders an empty row
# when its own lookup comes back empty -- a menu of unreadable blank lines.
# So both arms matter: a translation that resolves must be used, and a
# lookup that fails must still leave a legible menu behind.
# ---------------------------------------------------------------------------
async def menu_label_translations():
    R.section("options: menu labels, translated and not")
    nodes = config_flow._MENU_NODES
    menus = [settings_index.INIT_STEP] + [
        n.step for n in nodes if isinstance(n, settings_index.Menu)
    ]
    real = settings_index.async_get_translations

    async def _stub(menu_id, result):
        async def _get(hass, language, category, integrations=None):
            if isinstance(result, Exception):
                raise result
            return result

        settings_index.async_get_translations = _get
        try:
            flow, _, _ = fresh_options()
            return await getattr(flow, f"async_step_{menu_id}")(None)
        finally:
            settings_index.async_get_translations = real

    for menu_id in menus:
        untranslated = settings_index.menu_children(nodes, menu_id)
        first = next(iter(untranslated))
        menu = await _stub(menu_id, RuntimeError("translations unavailable"))
        check(
            "opt_init",
            "error",
            f"a failed translation lookup still renders every label of {menu_id}",
            menu.get("menu_options") == untranslated
            and all(menu.get("menu_options", {}).values()),
            str(menu.get("menu_options")),
        )

        # The resolving arm, keyed the way Home Assistant flattens translations:
        # component.<domain>.<category>.<path>, so this is the key a real
        # install would actually return for this menu's first entry.
        prefix = f"component.{config_flow.DOMAIN}.options.step.{menu_id}.menu_options."
        menu = await _stub(menu_id, {f"{prefix}{first}": "Komfort"})
        labels = menu.get("menu_options", {})
        check(
            "opt_init",
            "happy",
            f"a resolved translation replaces that entry's label and no other on {menu_id}",
            labels.get(first) == "Komfort"
            and {k: v for k, v in labels.items() if k != first}
            == {k: v for k, v in untranslated.items() if k != first},
            str(labels),
        )
        # Two null controls for the key format. A translation filed under the
        # INITIAL flow's category must not reach the options menu, and an empty
        # string is not a translation -- taking it would blank the row this
        # whole mechanism exists to keep legible.
        wrong = f"component.{config_flow.DOMAIN}.config.step.{menu_id}.menu_options.{first}"
        menu = await _stub(menu_id, {wrong: "Wrong flow"})
        check(
            "opt_init",
            "error",
            f"a translation from the other flow's category is not used on {menu_id}",
            menu.get("menu_options", {}).get(first) == untranslated[first],
            str(menu.get("menu_options", {}).get(first)),
        )
        menu = await _stub(menu_id, {f"{prefix}{first}": ""})
        check(
            "opt_init",
            "error",
            f"an empty translation keeps the built-in label, not a blank row on {menu_id}",
            menu.get("menu_options", {}).get(first) == untranslated[first],
            str(menu.get("menu_options", {}).get(first)),
        )


# ---------------------------------------------------------------------------
# Tranche 2 (#194): the reconfigure flow, end to end through the real
# validate_tibber_token. Script tests/entities.py drives this flow with the verdict
# stubbed to accept-anything; the branches below (a refused token
# mid-reconfigure, an unreachable Tibber, the whole round trip against
# scripted HTTP) had never run against the production verdict logic.
# ---------------------------------------------------------------------------
RC_ENTRY_DATA = {
    config_flow.CONF_NAME: "Annex pump",
    const.CONF_TIBBER_TOKEN: "stale-token",
    const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_a",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.annex_indoor",
    const.CONF_TARGET_TEMP: 21.5,  # a second-screen setting the first screen never asks
}
RC_SAME = {
    config_flow.CONF_NAME: "Annex pump",
    const.CONF_TIBBER_TOKEN: "stale-token",
    const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_a",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.annex_indoor",
}
RC_OTHER_PLANT = {
    **FULL_FIRST_SCREEN,
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump_b",
}


def rc_setup():
    """A reconfigure flow as the 2024.6 manager starts one: two plants, entry A."""
    hass = FakeHass()
    entry = FakeEntry(
        data=dict(RC_ENTRY_DATA),
        entry_id="plant_a",
        unique_id=config_flow.entry_identity(RC_ENTRY_DATA),
    )
    other = FakeEntry(
        data=dict(RC_OTHER_PLANT),
        entry_id="plant_b",
        unique_id=config_flow.entry_identity(RC_OTHER_PLANT),
    )
    hass.config_entries.entries += [entry, other]
    flow = config_flow.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow.context = {"source": "reconfigure", "entry_id": "plant_a"}
    return flow, entry, other, hass


def schema_keys(result):
    """Config-key names on a form schema."""
    schema = result.get("data_schema")
    if schema is None:
        return set()
    return {
        str(getattr(key, "schema", key)) for key, _value in _presented_fields(schema)
    }


def rc_suggested(result):
    """The suggested values the reopened first screen carries, by field."""
    schema = result.get("data_schema")
    if schema is None:
        return {}
    return {
        str(getattr(key, "schema", key)): (getattr(key, "description", None) or {}).get(
            "suggested_value"
        )
        for key, _value in _presented_fields(schema)
    }


async def reconfigure_flow():
    R.section("reconfigure: the first screen reopened over the entry it changes")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))

    # The entry point: the manager calls async_step_reconfigure with the
    # entry's own data; the step reopens the first screen prefilled from it.
    flow, entry, _, _ = rc_setup()
    result = await flow.async_step_reconfigure(None)
    suggested = rc_suggested(result)
    token_form = await submit(flow, "user", {k: v for k, v in suggested.items() if v is not None})
    sensors_form = await flow.async_step_user_sensors(None)
    sensors_suggested = rc_suggested(sensors_form)
    check(
        "reconfigure",
        "happy",
        "reconfigure reopens the first screen, prefilled with this entry's answers",
        shows(result, "user")
        and suggested.get(config_flow.CONF_NAME) == "Annex pump"
        and rc_suggested(token_form) == {const.CONF_TIBBER_TOKEN: "stale-token"}
        and sensors_suggested.get(const.CONF_INDOOR_TEMP_ENTITY) == "sensor.annex_indoor",
        f"{result.get('type')}/{result.get('step_id')} suggested={suggested} "
        f"sensors={sensors_suggested}",
    )

    # 401 mid-reconfigure: the token is refused, the entry is untouched.
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession([(401, None)])
    flow, entry, _, hass = rc_setup()
    result = await submit_reconfigure(flow, RC_SAME)
    check(
        "reconfigure",
        "error",
        "a refused token mid-reconfigure shows invalid_tibber_token, changing nothing",
        shows(result, "price_tibber")
        and result.get("errors", {}).get(const.CONF_TIBBER_TOKEN) == "invalid_tibber_token"
        and entry.data == dict(RC_ENTRY_DATA)
        and not hass.config_entries.updated,
        f"{result.get('errors')} updated={hass.config_entries.updated}",
    )
    use_good_token()
    await recover_reconfigure(flow, RC_SAME)
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession(
        [OSError("router rebooting")]
    )
    flow, entry, _, hass = rc_setup()
    result = await submit_reconfigure(flow, RC_SAME)
    check(
        "reconfigure",
        "error",
        "an unreachable Tibber is cannot_connect mid-reconfigure too",
        shows(result, "price_tibber")
        and result.get("errors", {}).get(const.CONF_TIBBER_TOKEN) == "cannot_connect"
        and not hass.config_entries.updated,
        str(result.get("errors")),
    )
    use_good_token()
    await recover_reconfigure(flow, RC_SAME)

    # Re-submitting this entry's OWN identity is the case the plain duplicate
    # guard would get wrong: the registry finds THIS entry, and the guard's
    # own-identity exemption is what lets the reconfigure proceed.
    config_flow.async_get_clientsession = lambda hass, verify_ssl=True: FakeSession(
        [TIBBER_VIEWER_OK]
    )
    flow, entry, _, hass = rc_setup()
    result = await submit_reconfigure(flow, RC_SAME)
    round_trip_done = (
        result == {"type": "abort", "reason": "reconfigure_successful"}
        and {**entry.data, **entry.options}[const.CONF_TARGET_TEMP] == 21.5
        and {**entry.data, **entry.options}[const.CONF_TIBBER_TOKEN] == "stale-token"
        and set(entry.data) <= __import__("heatpump_optimizer.entry_config", fromlist=["DATA_ONLY"]).DATA_ONLY
        and hass.config_entries.reloaded == ["plant_a"]
        and entry.unique_id == config_flow.entry_identity(RC_ENTRY_DATA)
    )
    check(
        "reconfigure",
        "happy",
        "re-submitting this entry's own identity reconfigures it instead of aborting",
        round_trip_done,
        f"{result} reloaded={hass.config_entries.reloaded}",
    )

    # A rotated token: a new identity no other entry holds, written through
    # with the rest of the entry's data intact.
    flow, entry, _, hass = rc_setup()
    result = await submit_reconfigure(flow, {**RC_SAME, const.CONF_TIBBER_TOKEN: "tok-fresh"})
    check(
        "reconfigure",
        "happy",
        "a rotated token is written through and the entry keeps its other settings",
        result == {"type": "abort", "reason": "reconfigure_successful"}
        and {**entry.data, **entry.options}[const.CONF_TIBBER_TOKEN] == "tok-fresh"
        and {**entry.data, **entry.options}[const.CONF_TARGET_TEMP] == 21.5
        and set(entry.data) <= __import__("heatpump_optimizer.entry_config", fromlist=["DATA_ONLY"]).DATA_ONLY
        and hass.config_entries.reloaded == ["plant_a"]
        and entry.unique_id
        == config_flow.entry_identity({**RC_ENTRY_DATA, const.CONF_TIBBER_TOKEN: "tok-fresh"}),
        f"{result} token={({**entry.data, **entry.options}).get(const.CONF_TIBBER_TOKEN)} "
        f"reloaded={hass.config_entries.reloaded}",
    )

    # Changed identity: the picks now name the OTHER entry's plant. The
    # guard runs (this is not this entry's identity) and must refuse.
    flow, entry, _, hass = rc_setup()
    result = await submit_reconfigure(flow, RC_OTHER_PLANT)
    check(
        "reconfigure",
        "error",
        "reconfiguring into another entry's plant is refused",
        result == {"type": "abort", "reason": "already_configured"}
        and entry.data == dict(RC_ENTRY_DATA)
        and not hass.config_entries.reloaded,
        f"{result} data_unchanged={entry.data == dict(RC_ENTRY_DATA)}",
    )

    # A cleared slot: the user stopped using this sensor, and the update
    # drops it instead of silently keeping the old entity.
    flow, entry, _, _ = rc_setup()
    cleared = {k: v for k, v in RC_SAME.items() if k != const.CONF_INDOOR_TEMP_ENTITY}
    result = await submit_reconfigure(flow, cleared)
    check(
        "reconfigure",
        "happy",
        "a slot the user cleared is dropped, not silently kept",
        result == {"type": "abort", "reason": "reconfigure_successful"}
        and const.CONF_INDOOR_TEMP_ENTITY not in {**entry.data, **entry.options}
        and set(entry.data) <= __import__("heatpump_optimizer.entry_config", fromlist=["DATA_ONLY"]).DATA_ONLY,
        f"{result} indoor={({**entry.data, **entry.options}).get(const.CONF_INDOOR_TEMP_ENTITY)!r}",
    )

    LEDGER.rows["_reconfigure"] = int(round_trip_done)
    config_flow.async_get_clientsession = real


# ---------------------------------------------------------------------------
# --self-check: break production in memory, one behaviour at a time, and
# require the checks that guard each behaviour to fail. A check that cannot
# fail pins nothing (tests/README.md).
# ---------------------------------------------------------------------------
async def self_check():
    print("\n=== self-check: each mutation must break its named check ===")
    # The base-entry walk passes through the dhw warning; sink it so the
    # mutation verdicts stay readable.
    sink = logging.Handler()
    sink.emit = lambda record: None
    logging.getLogger().addHandler(sink)
    outcomes = []

    # Mutation 1: the duplicate guard is a no-op.
    real_guard = config_flow.HeatPumpOptimizerConfigFlow._abort_if_unique_id_configured
    config_flow.HeatPumpOptimizerConfigFlow._abort_if_unique_id_configured = (
        lambda self, *a, **k: None
    )
    try:
        real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
        hass = FakeHass()
        first = fresh_flow(hass)
        await submit_first_screen(first, FIRST_SCREEN)
        hass.config_entries.entries.append(
            FakeEntry(data=dict(FULL_FIRST_SCREEN), entry_id="first", unique_id=first.unique_id)
        )
        duplicate = await submit_first_screen(fresh_flow(hass), FIRST_SCREEN)
        caught = duplicate != {"type": "abort", "reason": "already_configured"}
        outcomes.append(
            (
                "duplicate guard no-op",
                caught,
                "the same answers a second time abort as already_configured",
                str(duplicate)[:120],
            )
        )
        config_flow.async_get_clientsession = real
    finally:
        config_flow.HeatPumpOptimizerConfigFlow._abort_if_unique_id_configured = real_guard

    # Mutation 6: nest is a no-op -- the nightly A8 flat payload.
    real_nest = _nightly.nest_user_sensors_input
    _nightly.nest_user_sensors_input = lambda payload, groups=None: dict(payload)
    try:
        a8_flat = {
            const.CONF_WEATHER_ENTITY: FIRST_SCREEN[const.CONF_WEATHER_ENTITY],
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            const.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            const.CONF_HEAT_PUMP_SWITCH_ENTITY: USER_SENSORS[
                const.CONF_HEAT_PUMP_SWITCH_ENTITY
            ],
        }
        sensors_schema = vol.Schema(config_flow._user_sensors_sections(FakeHass()))
        nested = _nightly.nest_user_sensors_input(
            a8_flat, config_flow._USER_SENSORS_GROUPS
        )
        nested_ok = True
        try:
            sensors_schema(nested)
        except (vol.Invalid, vol.MultipleInvalid):
            nested_ok = False
        caught = not (nested_ok and isinstance(nested.get("temperatures"), dict))
        outcomes.append(
            (
                "user_sensors nest is identity",
                caught,
                "a flat identity payload is invalid on the grouped setup schema, the nested one is valid",
                f"nested={nested!r} nested_ok={nested_ok}",
            )
        )
    finally:
        _nightly.nest_user_sensors_input = real_nest

    # Mutation 2: the token probe always says ok.
    real_validate = config_flow.validate_tibber_token

    async def always_ok(hass, token):
        return "ok"

    config_flow.validate_tibber_token = always_ok
    try:
        real = install_session(config_flow, FakeSession([(401, None)]))
        refused = fresh_flow()
        result = await submit_user(refused, FIRST_SCREEN)
        caught = result.get("errors", {}).get(const.CONF_TIBBER_TOKEN) != "invalid_tibber_token"
        outcomes.append(
            (
                "token probe always ok",
                caught,
                "a 401 re-shows the first screen with invalid_tibber_token",
                str(result.get("errors")),
            )
        )
        config_flow.async_get_clientsession = real
    finally:
        config_flow.validate_tibber_token = real_validate

    # Mutation 3: the options grid page's month-mask validation is a no-op.
    real_months = config_flow.grid_fee.valid_months_spec
    config_flow.grid_fee.valid_months_spec = lambda spec: True
    try:
        await seed_base_entry()
        flow, entry, _ = fresh_options()
        result = await submit(
            flow, "grid", {**GRID_PEAK_ANSWERS, const.CONF_PEAK_TARIFF_MONTHS: "garbage"}
        )
        caught = (
            result.get("errors", {}).get(const.CONF_PEAK_TARIFF_MONTHS)
            != "invalid_peak_months"
        )
        outcomes.append(
            (
                "grid months validation no-op",
                caught,
                "an unparseable month mask on the grid page is invalid_peak_months",
                str(result.get("errors")),
            )
        )
    finally:
        config_flow.grid_fee.valid_months_spec = real_months

    # Mutation 4: the reconfigure guard runs on the entry's OWN identity --
    # the exemption removed. The wrapper runs the REAL guard against the
    # REAL identity before delegating, which is exactly what deleting the
    # ``self._reconfigure_entry is None or ...`` condition does to the
    # reconfigure path (the production-edit proof is in the PR body).
    # The guard sits on the sensors screen since the credentials/sensors
    # split (#198): wrapping async_step_user ran it on the credentials
    # alone, whose identity is not the entry's, and the mutation survived.
    real_sensors = config_flow.HeatPumpOptimizerConfigFlow.async_step_user_sensors

    async def guard_before_exemption(self, user_input=None):
        if user_input is not None and self._reconfigure_entry is not None:
            await self.async_set_unique_id(
                config_flow.entry_identity({**self._data, **user_input})
            )
            self._abort_if_unique_id_configured()
        return await real_sensors(self, user_input)

    config_flow.HeatPumpOptimizerConfigFlow.async_step_user_sensors = guard_before_exemption
    try:
        real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
        flow, _, _, _ = rc_setup()
        result = await submit_reconfigure(flow, RC_SAME)
        caught = result != {"type": "abort", "reason": "reconfigure_successful"}
        outcomes.append(
            (
                "reconfigure guard runs on own identity",
                caught,
                "re-submitting this entry's own identity reconfigures it instead of aborting",
                str(result)[:120],
            )
        )
        config_flow.async_get_clientsession = real
    finally:
        config_flow.HeatPumpOptimizerConfigFlow.async_step_user_sensors = real_sensors

    # Mutation 5: the peak-hours field validated with the fee-RULES grammar
    # instead of the window one -- the defect #327 reported, which did not
    # reproduce (see the note above GRID_ANSWERS). Nothing in this driver
    # caught this before the documented-form check existed: the happy page
    # submits the empty default and the error probe submits "garbage", and
    # both are verdict-identical under either grammar.
    real_hours = config_flow.is_valid_spec
    config_flow.is_valid_spec = lambda spec: config_flow.grid_fee.spec_problem(spec) is None
    try:
        await seed_base_entry()
        flow, entry, _ = fresh_options()
        result = await submit(
            flow,
            "grid",
            {**GRID_PEAK_ANSWERS, const.CONF_PEAK_TARIFF_HOURS: "07:00-19:00"},
        )
        stored = entry.options.get(const.CONF_PEAK_TARIFF_HOURS)
        caught = not (shows_menu(result, "menu_grid") and stored == "07:00-19:00")
        outcomes.append(
            (
                "peak hours validated with the fee-rules grammar (#327)",
                caught,
                "the documented peak-hours form saves and reaches the coordinator's mask",
                f"errors={result.get('errors')} stored={stored!r}",
            )
        )
    finally:
        config_flow.is_valid_spec = real_hours

    ok = True
    for mutation, caught, check_name, detail in outcomes:
        print(
            f"  {'caught' if caught else 'MISSED'}  {mutation}"
            f"  ->  check {check_name!r}"
            + ("" if caught else f"  [{detail}]")
        )
        ok = ok and caught
    if not ok:
        print("\na mutation survived: a check that cannot fail pins nothing")
        return 1
    print("\nall six mutations caught by their named checks")
    return 0


# ---------------------------------------------------------------------------
# #590: `_number` always passes min/max/step/mode; no advanced schema keys.
# Lives here because this script's recorded closure includes config_flow.py.
# Do not import tests/ha_contract.py -- that would under-scope the table.
# Walker snippets also run in ha_contract.py (in-memory; it must not open
# this module). Keep the rules identical.
# ---------------------------------------------------------------------------
_NUMBER_BUILDERS = ("_number", "_widen_to_fit")
_NUMBER_KEYS = frozenset({"min", "max", "step", "mode"})
_WALKER_GOOD = """\
def _number(minimum, maximum, step, unit=None, *, slider=False):
    config = {"min": minimum, "max": maximum, "step": step, "mode": "box"}
    return NumberSelector(NumberSelectorConfig(**config))

def _widen_to_fit(number, values):
    config = dict(number.config)
    return NumberSelector(NumberSelectorConfig(**config))
"""
_WALKER_ROGUE = _WALKER_GOOD + """
def _field():
    return NumberSelector(NumberSelectorConfig(min=0, max=1, step=1))
"""
_WALKER_NO_MODE = """\
def _number(minimum, maximum, step, unit=None, *, slider=False):
    config = {"min": minimum, "max": maximum, "step": step}
    return NumberSelector(NumberSelectorConfig(**config))
"""
_WALKER_ADVANCED = _WALKER_GOOD + """
def _schema():
    vol.Optional("x", description={"advanced": True})
"""


def _call_basename(func):
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def number_convention_failures_from_source(source):
    tree = ast.parse(source)
    failures = []
    number_fn = next(
        (
            n
            for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef) and n.name == "_number"
        ),
        None,
    )
    constructs = []
    stack = []

    def visit(node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            stack.append(node)
            for child in ast.iter_child_nodes(node):
                visit(child)
            stack.pop()
            return
        if isinstance(node, ast.Call):
            name = _call_basename(node.func)
            if name in ("NumberSelector", "NumberSelectorConfig"):
                fn = next(
                    (
                        n.name
                        for n in reversed(stack)
                        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                    ),
                    None,
                )
                constructs.append((fn, node.lineno, name))
        for child in ast.iter_child_nodes(node):
            visit(child)

    visit(tree)
    if number_fn is None:
        failures.append("_number is missing")
    else:
        keys = set()
        for node in ast.walk(number_fn):
            if isinstance(node, ast.Dict):
                for key in node.keys:
                    if isinstance(key, ast.Constant) and isinstance(key.value, str):
                        keys.add(key.value)
            elif isinstance(node, ast.keyword) and node.arg:
                keys.add(node.arg)
        missing = _NUMBER_KEYS - keys
        if missing:
            failures.append(f"_number does not pass {sorted(missing)}")
        if not any(fn == "_number" for fn, _, _ in constructs):
            failures.append("_number does not construct NumberSelector")
    for fn, lineno, name in constructs:
        if fn not in _NUMBER_BUILDERS:
            failures.append(
                f"{name} at line {lineno} is in {fn or 'module'}, "
                "not _number/_widen_to_fit"
            )
    seen = set()

    def marks(node):
        if not isinstance(node, ast.Dict):
            return False
        for key, value in zip(node.keys, node.values):
            if (
                isinstance(key, ast.Constant)
                and key.value == "advanced"
                and isinstance(value, ast.Constant)
                and value.value is True
            ):
                return True
        return False

    for node in ast.walk(tree):
        hit = None
        if isinstance(node, ast.keyword) and node.arg == "description" and marks(
            node.value
        ):
            hit = (node.lineno, "description=")
        elif marks(node):
            hit = (node.lineno, "dict")
        if hit and hit[0] not in seen:
            seen.add(hit[0])
            failures.append(f"advanced: True at line {hit[0]} ({hit[1]})")
    return failures


def _token_marker(fingerprint: dict) -> dict:
    """The ``tibber_token`` marker inside a ``schema_fingerprint``.

    Rule: the key itself, else recurse into each marker's ``fields`` (a
    ``section()``). Config dicts are not walked. Missing → ``{}``.
    """
    if "tibber_token" in fingerprint:
        return fingerprint["tibber_token"]
    for marker in fingerprint.values():
        inner = marker.get("fields") if isinstance(marker, dict) else None
        if inner:
            found = _token_marker(inner)
            if found:
                return found
    return {}


def _token_mask(schema) -> tuple:
    """``(selector, config.type)`` for the rendered token field.

    Instrument: ``schema_fingerprint`` (same walker as the config-flow
    golden). ``config.type`` is ``repr``'d by that walker, so a password
    TextSelector is ``("TextSelector", "'password'")``. A bare ``str`` is
    ``("type", None)``.
    """
    marker = _token_marker(schema_fingerprint(schema))
    config = marker.get("config") or {}
    return (marker.get("selector"), config.get("type"))


async def token_surfaces_agree():
    """E1: three surfaces, one secret; disagreement is the defect."""
    R.section("E1: setup, reauth and options share one token mask")
    user = await fresh_flow().async_step_price_tibber(None)

    hass = FakeHass()
    entry = FakeEntry(
        data={
            const.CONF_TIBBER_TOKEN: "x",
            const.CONF_WEATHER_ENTITY: "weather.home",
        }
    )
    hass.config_entries.entries.append(entry)
    reauth_flow = config_flow.HeatPumpOptimizerConfigFlow()
    reauth_flow.hass = hass
    reauth_flow.context = {"entry_id": entry.entry_id}
    reauth = await reauth_flow.async_step_reauth(entry.data)

    opt_flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    opt_flow.hass = hass
    options = await opt_flow.async_step_entities(None)

    masks = {
        "price_tibber": _token_mask(user.get("data_schema")),
        "reauth_confirm": _token_mask(reauth.get("data_schema")),
    }
    password = ("TextSelector", repr(selector.TextSelectorType.PASSWORD))
    check(
        "token_surfaces",
        "happy",
        "the two tibber_token surfaces agree on the same mask and options omits it",
        len(set(masks.values())) == 1 and not _token_marker(schema_fingerprint(options.get("data_schema"))),
    )
    check(
        "token_surfaces",
        "happy",
        "that shared mask is the password TextSelector",
        set(masks.values()) == {password},
    )


def pin_number_selector_convention():
    """#590: the `_number` convention, now a check rather than a habit."""
    R.section("#590 NumberSelector / advanced convention")
    rogue = number_convention_failures_from_source(_WALKER_ROGUE)
    R.check(
        "walker refuses a NumberSelector built outside _number",
        any("not _number/_widen_to_fit" in f for f in rogue),
        "; ".join(rogue) or "walker reported no failure",
    )
    good = number_convention_failures_from_source(_WALKER_GOOD)
    R.check(
        "walker accepts _number and _widen_to_fit",
        not good,
        "; ".join(good),
    )
    no_mode = number_convention_failures_from_source(_WALKER_NO_MODE)
    R.check(
        "walker refuses _number that omits mode",
        any("does not pass" in f for f in no_mode),
        "; ".join(no_mode) or "walker reported no failure",
    )
    advanced = number_convention_failures_from_source(_WALKER_ADVANCED)
    R.check(
        "walker refuses description={advanced: True}",
        any("advanced: True" in f for f in advanced),
        "; ".join(advanced) or "walker reported no failure",
    )
    production = number_convention_failures_from_source(
        open(config_flow.__file__, encoding="utf-8").read()
    )
    R.check(
        "production config_flow.py holds the #590 convention",
        not production,
        "; ".join(production),
    )
    box = config_flow._number(0, 10, 1)
    cfg = dict(box.config)
    R.check(
        "_number runtime passes min/max and explicit BOX mode with step \"any\" (#1679: "
        "a pinned increment left off-grid defaults unselectable)",
        cfg.get("min") == 0
        and cfg.get("max") == 10
        and cfg.get("step") == "any"
        and str(cfg.get("mode")) == "box",
        repr(cfg),
    )
    slider = config_flow._number(0, 10, 1, slider=True)
    R.check(
        "_number(slider=True) passes its increment as step and explicit SLIDER mode",
        dict(slider.config).get("step") == 1
        and str(dict(slider.config).get("mode")) == "slider",
        repr(dict(slider.config)),
    )


# ---------------------------------------------------------------------------
# Untouched option pages do not reload (the no-op half of v5.1.1's #70 fix).
#
# v5.1.1 pinned one no-op shape -- a key copied from data with its own value
# (tests/features.py). An untouched page posts something else: the default
# the form SHOWS for every key the entry never stored, and None for every
# empty entity slot. That changed the options dict on 19 of 20 pages of an
# install never saved page by page, so async_update_options reloaded on each.
# Helper config_flow._omit_unstored_defaults now drops those posts, and only where
# _ABSENT_FALLBACKS says the integration already runs with that value while
# the key is absent. The first block below is the proof of that table; the
# second drives the pages.
# ---------------------------------------------------------------------------
_NOOP_BASE = {
    "name": "Home",
    const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
    const.CONF_PRICE_ENTITY: "sensor.prices",
    const.CONF_WEATHER_ENTITY: "weather.home",
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
}
# A key the plain refresh never reads is judged under a context that reaches
# its reader, with a perturbation that reader distinguishes.
_NOOP_CONTEXT = {
    const.CONF_PEAK_TARIFF_PRICE: {const.CONF_PEAK_TARIFF_ENABLED: True},
    const.CONF_PEAK_TARIFF_MONTHS: {const.CONF_PEAK_TARIFF_ENABLED: True},
    const.CONF_PEAK_TARIFF_HOURS: {const.CONF_PEAK_TARIFF_ENABLED: True},
    const.CONF_PV_PRODUCTION_ENTITY: {const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0},
    const.CONF_PV_FORECAST_ENTITIES: {const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0},
    const.CONF_AWAY_DHW_MIN_TEMP: {const.CONF_AWAY_PRESENCE_ENTITY: "input_boolean.away"},
    # The flow sensor is read only with both of the heat pump's water probes.
    const.CONF_FLOW_METER_ENTITY: {
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
    },
    # The house circuit's meter is read only with all three of its keys.
    const.CONF_HOUSE_FLOW_METER_ENTITY: {
        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply",
        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.house_return",
    },
    const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: {
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
        const.CONF_HOUSE_RETURN_TEMP_ENTITY: "sensor.house_return",
    },
    const.CONF_HOUSE_RETURN_TEMP_ENTITY: {
        const.CONF_HOUSE_FLOW_METER_ENTITY: "sensor.house_flow",
        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "sensor.house_supply",
    },
    const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: {
        const.CONF_MIXING_VALVE_MODE: "smart_write",
        const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve",
    },
}
_NOOP_ALT = {
    const.CONF_MIXING_VALVE_MODE: "manual",
    const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow",
    const.CONF_AWAY_PRESENCE_ENTITY: "input_boolean.away",
    const.CONF_PEAK_TARIFF_MONTHS: "1,2,3",
    const.CONF_PEAK_TARIFF_HOURS: "7-20",
    const.CONF_PV_PRODUCTION_ENTITY: "sensor.pv",
    const.CONF_PV_FORECAST_ENTITIES: ["sensor.pv_fc"],
    const.CONF_HOLIDAY_DHW_WINDOWS: "10:00-12:00",
    const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.heat_pump",
    const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
    const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_SCALED,
}
# diagnostics.py echoes the stored entry verbatim, so every key differs there
# by construction; config_flow.py is the writer under test; const.py names.
# device_prefill.py reads no configuration: it is handed registry records, and
# a key there is a role its tables resolve.
# The zones page's submit lives in zone_flow.py, so it is skipped as a writer too.
_NOOP_STATIC_SKIP = ("config_flow.py", "setting_ranges.py", "setting_rules.py", "const.py", "device_prefill.py", "diagnostics.py", "zone_flow.py")


def _noop_hass(now):
    from datetime import timedelta

    hass = FakeHass()
    start = now.replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (start + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
        for h in range(48)
    ]}))
    hass.states.set("sensor.indoor", FakeState("21.0", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("2.0", unit="°C"))
    hass.states.set("input_boolean.away", FakeState("on"))
    hass.states.set("sensor.pv", FakeState("1500", unit="W"))
    hass.states.set("switch.heat_pump", FakeState("on"))
    return hass


def _noop_snap(obj, seen=None, depth=0):
    """Everything the integration derived, as plain data (hass/entry excluded)."""
    import dataclasses
    import datetime as _dt
    import enum
    import math

    import numpy as np

    seen = set() if seen is None else seen
    if depth > 7:
        return "<deep>"
    if obj is None or isinstance(obj, (bool, int, str)):
        return obj
    if isinstance(obj, float):
        return "nan" if math.isnan(obj) else obj
    if isinstance(obj, (enum.Enum, _dt.date, _dt.timedelta)):
        return str(obj)
    if isinstance(obj, (np.ndarray, np.generic)):
        return _noop_snap(obj.tolist(), seen, depth + 1)
    if isinstance(obj, dict):
        return {str(k): _noop_snap(v, seen, depth + 1) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set, frozenset)):
        items = [_noop_snap(v, seen, depth + 1) for v in obj]
        return sorted(items, key=repr) if isinstance(obj, (set, frozenset)) else items
    if id(obj) in seen:
        return "<cycle>"
    seen.add(id(obj))
    if dataclasses.is_dataclass(obj):
        return {f.name: _noop_snap(getattr(obj, f.name), seen, depth + 1) for f in dataclasses.fields(obj)}
    if not type(obj).__module__.startswith("heatpump_optimizer") or callable(obj):
        return f"<{type(obj).__name__}>"
    skip = {"hass", "entry", "logger", "config_entry", "_listeners", "_background_tasks", "_refresh_task"}
    return {
        k: _noop_snap(v, seen, depth + 1)
        for k, v in vars(obj).items()
        if k not in skip and not callable(v)
    }


def _noop_diff(a, b, path="", out=None):
    out = [] if out is None else out
    if len(out) >= 3:
        return out
    if type(a) is not type(b):
        out.append(f"{path}: {a!r:.60} != {b!r:.60}")
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{path}.{k}: only one side")
            else:
                _noop_diff(a[k], b[k], f"{path}.{k}", out)
    elif isinstance(a, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _noop_diff(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append(f"{path}: {a!r:.60} != {b!r:.60}")
    return out


def _noop_drop_key(snapshot, key, base):
    """Remove ``key`` from every copy of the stored config inside a snapshot.

    A copy is a dict carrying every ``base`` entry; the key under test is the
    only thing removed from it, so the stored dict itself cannot be the diff.
    """
    import copy

    snapshot = copy.deepcopy(snapshot)

    def walk(node):
        if isinstance(node, dict):
            if all(node.get(k) == v for k, v in base.items()):
                node.pop(key, None)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(snapshot)
    return snapshot


async def _noop_run(coordinator_mod, config, canned, now):
    """Build a coordinator from ``config``, refresh once, snapshot what it derived."""
    import copy

    captured = {}

    async def solve(hass, optimizer, inputs):
        captured["solve"] = _noop_snap((optimizer, inputs))
        return copy.deepcopy(canned)

    coordinator_mod._await_optimize = solve
    coord = coordinator_mod.HeatPumpOptimizerCoordinator(
        _noop_hass(now), FakeEntry(data=dict(config))
    )
    built = _noop_snap(coord)
    try:
        data = await coord._async_update_data()
    except Exception as err:  # noqa: BLE001 - a raise is itself an observable
        data = f"raised {type(err).__name__}: {err}"
    result = {
        "built": built,
        "after": _noop_snap(coord),
        "data": _noop_snap(data),
        # The setup picture every entity slot is read into, by table rather
        # than by name (topology._SLOTS), published on the sensors.
        "setup": _noop_snap(coord.describe_setup()),
        **captured,
    }
    await coord.async_shutdown()
    return result


def _noop_candidates():
    """Every unstored key an untouched page can post, with the value it posts."""
    out = {}
    for row in config_flow._OPTION_FIELDS:
        fallback = setting_ranges.absent_value(row)
        if fallback is not config_flow.STORED:
            out[row.key] = fallback
    out.update(config_flow._QUESTIONNAIRE_DEFAULTS)
    return out


def _noop_computed(base):
    """The ``_Computed`` defaults ``_omit_unstored_computed`` drops, at ``base``."""
    return {
        row.key: config_flow._computed(row, dict(base), FakeHass())
        for row in config_flow._OPTION_FIELDS
        if isinstance(row.default, (config_flow.Computed, config_flow.Follows))
    }


def _noop_static_reads(fallbacks):
    """Judge every NAMED production read of each key: absent vs its fallback.

    A read is proven when ``.get(K, D)`` has a resolvable ``D`` equal to the
    fallback, when ``.get(K)`` meets a None fallback, or when a falsy
    fallback feeds ``or``/``not``/a truth test. It is also proven when
    ``.get(K)`` is an argument of a resolvable function whose other arguments
    are resolvable and which returns the same for None and for the fallback
    (it is called to find out). A key used as a dict-literal KEY is a write, not a read. Any other
    reference -- ``K in config``, a table row, a subscript -- is unproven.
    Only names and dotted attributes are resolved; no source is evaluated.
    A key declared on ``EntryConfig`` is read as its parsed field (#1745),
    which names no ``CONF_``: it is proven when the fallback parses to the
    field's default, and unproven otherwise.
    """
    import importlib
    from dataclasses import fields
    from pathlib import Path

    from heatpump_optimizer.entry_config import EntryConfig

    unknown = object()
    conf_values = {v for k, v in vars(const).items() if k.startswith("CONF_") and isinstance(v, str)}

    def resolve(node, mod):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            v = resolve(node.operand, mod)
            return -v if isinstance(v, (int, float)) and not isinstance(v, bool) else unknown
        if isinstance(node, ast.Name):
            return vars(mod).get(node.id, unknown)
        if isinstance(node, ast.Attribute):
            base = resolve(node.value, mod)
            return unknown if base is unknown else getattr(base, node.attr, unknown)
        return unknown

    def key_of(node, mod, literal=False):
        if isinstance(node, (ast.Name, ast.Attribute)):
            name = node.id if isinstance(node, ast.Name) else node.attr
            value = resolve(node, mod) if name.startswith("CONF_") else unknown
            return value if isinstance(value, str) and value in fallbacks else None
        if literal and isinstance(node, ast.Constant) and node.value in conf_values and node.value in fallbacks:
            return node.value
        return None

    def judge(get, parent, mod, fb):
        if len(get.args) > 1:
            d = resolve(get.args[1], mod)
            return d is not unknown and const.same_setting(fb, d)
        if fb is None:
            return True
        if isinstance(parent, ast.BoolOp) and isinstance(parent.op, ast.Or) and parent.values[0] is get:
            return not fb or (len(parent.values) == 2 and resolve(parent.values[1], mod) == fb)
        if isinstance(parent, ast.UnaryOp) and isinstance(parent.op, ast.Not):
            return not fb
        if isinstance(parent, (ast.If, ast.IfExp, ast.While)) and parent.test is get:
            return not fb
        if isinstance(parent, ast.Call) and get in parent.args and not parent.keywords:
            fn = resolve(parent.func, mod)
            args = [None if a is get else resolve(a, mod) for a in parent.args]
            if not callable(fn) or unknown in args:
                return False
            try:
                return fn(*args) == fn(*[fb if a is get else v for a, v in zip(parent.args, args)])
            except Exception:  # noqa: BLE001 - a wrapper that raises proves nothing
                return False
        return False

    absent = EntryConfig.from_mapping({})
    unproven = {
        f.name for f in fields(EntryConfig)
        if f.metadata and f.name in fallbacks and not const.same_setting(
            getattr(absent, f.name),
            getattr(EntryConfig.from_mapping({f.name: fallbacks[f.name]}), f.name))
    }
    package = Path(config_flow.__file__).parent
    for path in sorted(package.glob("*.py")):
        if path.name in _NOOP_STATIC_SKIP:
            continue
        mod = importlib.import_module(f"heatpump_optimizer.{path.stem}")
        tree = ast.parse(path.read_text(encoding="utf-8"))
        parents = {id(c): n for n in ast.walk(tree) for c in ast.iter_child_nodes(n)}
        settled = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Dict):
                settled.update(id(k) for k in node.keys if k is not None)
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr in ("get", "pop") and node.args):
                key = key_of(node.args[0], mod, literal=True)
                if key is not None:
                    settled.add(id(node.args[0]))
                    if not judge(node, parents.get(id(node)), mod, fallbacks[key]):
                        unproven.add(key)
        for node in ast.walk(tree):
            key = key_of(node, mod)
            if key is not None and id(node) not in settled:
                unproven.add(key)
    return unproven


def _noop_alt(key, fb):
    if key in _NOOP_ALT:
        return _NOOP_ALT[key]
    if fb is None:
        return "sensor.indoor"
    if isinstance(fb, bool):
        return not fb
    if isinstance(fb, (int, float)):
        return fb + 1
    return f"{fb}_x" if fb else "x"


async def absent_fallbacks_are_proven():
    """``_ABSENT_FALLBACKS`` holds exactly the keys whose absence is the default."""
    R.section("options: an absent key runs exactly as its form default")
    from heatpump_optimizer import coordinator as coordinator_mod
    from heatpump_optimizer.optimizer import optimize_in_process
    from homeassistant.util import dt as dt_util

    real_solve, real_now, real_utcnow = (
        coordinator_mod._await_optimize, dt_util.now, dt_util.utcnow)
    now = real_now().replace(minute=7, second=0, microsecond=0)
    dt_util.now = lambda *a, **k: now
    dt_util.utcnow = lambda *a, **k: now
    try:
        box = {}

        async def solve_once(hass, optimizer, inputs):
            box["plan"] = optimize_in_process(optimizer, inputs)
            return box["plan"]

        coordinator_mod._await_optimize = solve_once
        seed = coordinator_mod.HeatPumpOptimizerCoordinator(
            _noop_hass(now), FakeEntry(data=dict(_NOOP_BASE)))
        await seed._async_update_data()
        await seed.async_shutdown()
        canned = box["plan"]

        base = await _noop_run(coordinator_mod, _NOOP_BASE, canned, now)
        null = _noop_diff(base, await _noop_run(coordinator_mod, _NOOP_BASE, canned, now))
        R.check("null control: two identical configs snapshot identically", not null, "; ".join(null))

        listed = _noop_candidates()
        computed = _noop_computed(_NOOP_BASE)
        candidates = {**listed, **computed}
        static_unproven = _noop_static_reads(candidates)
        differ, unobserved, equivalent = {}, set(), set()
        for key, fb in candidates.items():
            config = {k: v for k, v in {**_NOOP_BASE, **_NOOP_CONTEXT.get(key, {})}.items() if k != key}
            ref = _noop_drop_key(await _noop_run(coordinator_mod, config, canned, now), key, config)
            stored = _noop_drop_key(
                await _noop_run(coordinator_mod, {**config, key: fb}, canned, now), key, config)
            found = _noop_diff(ref, stored)
            if found:
                differ[key] = found
                continue
            moved = _noop_drop_key(
                await _noop_run(coordinator_mod, {**config, key: _noop_alt(key, fb)}, canned, now),
                key, config)
            if not _noop_diff(ref, moved):
                unobserved.add(key)
            equivalent.add(key)
        safe = {k for k in equivalent if k not in unobserved or k not in static_unproven}

        # Positive control: the comparator sees a stored value the absence
        # does not run with. price_vat is read on every refresh.
        wrong = _noop_diff(
            _noop_drop_key(base, const.CONF_PRICE_VAT, _NOOP_BASE),
            _noop_drop_key(await _noop_run(
                coordinator_mod, {**_NOOP_BASE, const.CONF_PRICE_VAT: 2.0}, canned, now),
                const.CONF_PRICE_VAT, _NOOP_BASE))
        R.check("positive control: a non-default stored value is seen", bool(wrong), "no diff")
    finally:
        coordinator_mod._await_optimize = real_solve
        dt_util.now, dt_util.utcnow = real_now, real_utcnow

    print(f"  .. {len(candidates)} candidate key(s): {len(equivalent)} behave identically, "
          f"{len(differ)} differ, {len(unobserved)} unobserved by the refresh, "
          f"{len(static_unproven)} with a named read not proven; {len(safe)} proven safe")
    for key, found in sorted(differ.items()):
        print(f"  .. differs when stored at its default: {key}: {found[0]}")
    for key in sorted(candidates.keys() - safe - differ.keys()):
        print(f"  .. unproven (unobserved and a named read not proven): {key}")
    # _omit_unstored_computed predates this and drops a computed default the
    # posted value EQUALS; that arm is not re-judged here. What this change
    # added is its type-insensitive arm (same_setting), which only the
    # string-valued window dropdown reaches -- so that key must be proven.
    R.check(
        "the peak window a retyped post now omits runs as its absence",
        const.CONF_PEAK_TARIFF_WINDOW in safe,
        f"differs: {differ.get(const.CONF_PEAK_TARIFF_WINDOW)}",
    )
    safe -= set(computed)
    R.check(
        "_ABSENT_FALLBACKS is exactly the proven set",
        set(config_flow._ABSENT_FALLBACKS) == safe,
        f"unproven but listed: {sorted(set(config_flow._ABSENT_FALLBACKS) - safe)}; "
        f"proven but missing: {sorted(safe - set(config_flow._ABSENT_FALLBACKS))}",
    )
    R.check(
        "_ABSENT_IS_NOT_DEFAULT is exactly the rest, none of it padding",
        set(config_flow._ABSENT_IS_NOT_DEFAULT) == set(listed) - safe,
        f"listed: {sorted(config_flow._ABSENT_IS_NOT_DEFAULT)}; derived: {sorted(set(listed) - safe)}",
    )
    R.check(
        "every listed fallback is the value the form shows while the key is absent",
        all(const.same_setting(candidates[k], v) for k, v in config_flow._ABSENT_FALLBACKS.items()),
        str({k: (v, candidates.get(k)) for k, v in config_flow._ABSENT_FALLBACKS.items() if candidates.get(k) != v}),
    )


# The step every config-flow page renders from a fresh flow but these: the
# reconfigure screen needs a loaded entry (reconfigure_flow walks it).
_PAIR_CENSUS_UNRENDERED = {("config", "reconfigure")}
# The rule that enumerates the ordered pairs (#4417, D4-k2-A2): two
# NumberSelector keys on one page differing only by one of these swaps.
_PAIR_SWAPS = (
    ("_min_", "_max_"), ("_min", "_max"), ("min_", "max_"), ("start", "end"),
    ("night", "day"), ("low", "high"), ("floor", "ceiling"),
)
# Not ("lower", "upper"): it pairs the two zones' floors, not a range.


def _pair_partner(key, names):
    for low, high in _PAIR_SWAPS:
        other = key.replace(low, high)
        if low in key and other != key and other in names:
            return other
    return None


def _post_with(schema, overrides):
    """``_untouched_post`` with ``overrides`` placed wherever their key nests."""
    out = _untouched_post(schema)

    def place(node, inner):
        for marker, value in inner.schema.items():
            key = str(getattr(marker, "schema", marker))
            sub = _nested_schema(value)
            if sub is not None:
                place(node.setdefault(key, {}), sub)
            elif key in overrides:
                node[key] = overrides[key]
    place(out, schema)
    return out


async def ordered_pairs_refuse_inversion():
    """P2 census (#4417): every ordered NumberSelector pair on every page of
    both flows refuses an inverted in-range submit with an error key. The low
    member is posted at the highest value both selectors admit, the high one at
    the lowest, through the page's own schema first, so the selector cannot be
    what refuses it. Preconditions asserted: every step renders except the
    named ones, and the swap rule finds pairs on both flows."""
    seen, accepted, unrendered = set(), [], set()
    for tag, cls in (("config", config_flow.HeatPumpOptimizerConfigFlow),
                     ("options", config_flow.HeatPumpOptimizerOptionsFlow)):
        for step in sorted(n[len("async_step_"):] for n in dir(cls) if n.startswith("async_step_")):
            flow = fresh_flow() if tag == "config" else fresh_options()[0]
            try:
                shown = await getattr(flow, f"async_step_{step}")(None)
            except (AssertionError, AbortFlow, KeyError):
                unrendered.add((tag, step))
                continue
            schema = shown.get("data_schema") if isinstance(shown, dict) else None
            nums = {str(getattr(m, "schema", m)): v for m, v in _presented_fields(schema)
                    if type(v).__name__ == "NumberSelector"}
            for low, sel in nums.items():
                high = _pair_partner(low, nums)
                if high is None:
                    continue
                top = min(sel.config.get("max", 1e9), nums[high].config.get("max", 1e9))
                bottom = max(sel.config.get("min", -1e9), nums[high].config.get("min", -1e9))
                if top <= bottom:
                    continue
                seen.add((tag, step, low, high))
                flow = fresh_flow() if tag == "config" else fresh_options()[0]
                shown = await getattr(flow, f"async_step_{step}")(None)
                # A new zone has no name to suggest, so the census types one.
                posted = shown["data_schema"](_post_with(
                    shown["data_schema"], {"zone_label": "Zone", low: top, high: bottom}))
                result = await getattr(flow, f"async_step_{step}")(posted)
                if not (shows(result, step) and result.get("errors")):
                    accepted.append(f"{tag}/{step} {low}={top} {high}={bottom}")
                elif (tag, step) == ("config", "zone_group"):
                    # The wizard goes on from the zone list to hot water and the end.
                    await recover(flow, step, {"zone_label": "Zone", "zone_emitter": "direct"},
                                  (("zone_groups", {"zone_pick": "done"}), ("dhw", DHW_SCREEN_ANSWERS), *DHW_FINISH))
                elif tag == "options":
                    # One submit finishes an options page; the config pages'
                    # codes are recovered by the walks that reach them.
                    # A zone is one page of its editor: the list's "done" finishes it.
                    rest = (("zone_groups", {"zone_pick": "done", **SAVE_CLOSE}),) if step == "zone_group" else ()
                    untouched = shown["data_schema"](_post_with(shown["data_schema"], {"zone_label": "Zone"}))
                    await recover(flow, step, {**untouched, **SAVE_CLOSE}, rest)
    check(
        "_census",
        "happy",
        "ordered-pair census: its preconditions hold (every step renders but the named, pairs on both flows)",
        unrendered == _PAIR_CENSUS_UNRENDERED and {t for t, *_ in seen} == {"config", "options"},
        f"unrendered={sorted(unrendered)} pairs={sorted(seen)}",
    )
    check(
        "_census",
        "happy",
        "ordered-pair census: every name-swapped NumberSelector pair refuses an inverted in-range submit",
        not accepted,
        f"pairs={len(seen)} accepted={accepted}",
    )


def _untouched_post(schema):
    """What the frontend posts for a form nobody edited: shown defaults and suggestions."""
    out = {}
    for marker, value in schema.schema.items():
        key = str(getattr(marker, "schema", marker))
        inner = _nested_schema(value)
        if inner is not None:
            out[key] = _untouched_post(inner)
            continue
        default = getattr(marker, "default", vol.UNDEFINED)
        if default is not vol.UNDEFINED:
            out[key] = default() if callable(default) else default
            continue
        suggested = (getattr(marker, "description", None) or {}).get("suggested_value")
        if suggested is not None:
            out[key] = suggested
    return out


async def _walk_untouched(data, options, edit=None):
    """Submit every options page untouched; return the pages whose save reloaded."""
    import heatpump_optimizer as integration
    from harness import ha_setup_entry, ha_unload_entry

    from homeassistant.util import dt as dt_util

    hass = _noop_hass(dt_util.now())
    entry = FakeEntry(data=dict(data), options=dict(options))
    await ha_setup_entry(integration, hass, entry)
    reloaded = []
    for page in config_flow._OPTION_PAGES:
        if page.step == "setup_overview":
            continue
        # #1258 round 2 (#1273): Quick setup's untouched submit is a NO-OP,
        # not an answer -- the page suggests the entry's stored answers and
        # writes nothing when the submission says nothing new. The round-1
        # design (untouched submit re-derives at the questions' shipped
        # defaults) flipped two_zone_mode off on existing entries and was
        # the nightly-ha a5 red. The walk judges it like any other page now:
        # an untouched submit may not move the stored options, so it appears
        # in `reloaded` only if that contract breaks.
        if page.step == "quick_setup":
            untouched_flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(
                entry
            )
            untouched_flow.hass = hass
            shown = await untouched_flow.async_step_quick_setup(None)
            before = dict(entry.options)
            await untouched_flow.async_step_quick_setup(
                _untouched_post(shown["data_schema"])
            )
            if dict(entry.options) != before:
                reloaded.append("quick_setup")
            continue
        flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
        flow.hass = hass
        shown = await getattr(flow, f"async_step_{page.step}")(None)
        posted = shown["data_schema"](_untouched_post(shown["data_schema"]))
        if edit and page.step in edit:
            posted.update(edit[page.step])
        before = dict(entry.options)
        await getattr(flow, f"async_step_{page.step}")(posted)
        if dict(entry.options) != before:  # Home Assistant fires the listener only then
            count = len(hass.config_entries.reloaded)
            await integration.async_update_options(hass, entry)
            if len(hass.config_entries.reloaded) > count:
                reloaded.append(page.step)
            entry.options = before  # judge every page against the built config
    await ha_unload_entry(integration, hass, entry)
    return reloaded


async def untouched_option_pages_do_not_reload():
    R.section("options: an untouched page does not reload")
    minimal = dict(_NOOP_BASE)
    reloads = await _walk_untouched(minimal, {})
    # The only reload left is a page that posts a key whose absence the
    # integration does NOT run as its default (the DHW pair switches hot-water
    # planning on): that save changes behaviour, so it must reload. R9
    # D12-s1-02 (merged into D12-s3-01) drops the DHW presence pair's default
    # post over an entry with no hot water at all, so on this no-DHW base
    # those pages post nothing behaviour-changing either.
    no_dhw = (
        const.CONF_DHW_ENABLED not in minimal
        and not config_flow.dhw_enabled_from_config(minimal)
    )
    # A `_DYNAMIC` row (the building questionnaire) posts the keys its builder
    # returns, each at the default it shows, so those keys are read from the
    # builder rather than from the row's own empty key.
    def _dynamic_keys(row):
        if row.default is not config_flow.DYNAMIC:
            return []
        return [str(getattr(k, "schema", k)) for k in row.widget(minimal)]

    expected = [
        page.step for page in config_flow._OPTION_PAGES
        if any(
            row.key in config_flow._ABSENT_IS_NOT_DEFAULT and row.key not in minimal
            and setting_ranges.absent_value(row) is not config_flow.STORED
            and not (
                no_dhw
                and row.key in config_flow._DHW_PRESENCE_PAIR_DEFAULTS
            )
            or any(
                k in config_flow._ABSENT_IS_NOT_DEFAULT and k not in minimal
                for k in _dynamic_keys(row)
            )
            for row in config_flow._page_rows(page.step, minimal)
        )
    ]
    R.check(
        "never saved page by page: only the pages posting a behaviour-changing default reload",
        reloads == expected,
        f"reloaded {reloads}; expected {expected}",
    )
    # Priced from an entity rather than Tibber: the stub has no HTTP session.
    offline = {
        **BASE_ENTRY_DATA,
        const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
        const.CONF_PRICE_ENTITY: "sensor.prices",
    }
    walked = await _walk_untouched(offline, {})
    R.check(
        "an install from the full initial walk: no untouched page reloads",
        walked == [],
        f"reloaded {walked}",
    )
    seed = _nightly._seed_payload(thermometers=True)
    upgraded = {
        k: v for k, v in seed["options"].items()
        if k not in (
            const.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, const.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
            const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, const.CONF_FLOW_CURVE_COP_ENABLED,
        )
    }
    price = {k: _NOOP_BASE[k] for k in (const.CONF_PRICE_SOURCE, const.CONF_PRICE_ENTITY)}
    upgraded = {**upgraded, **price}
    upgraded_data = {**seed["data"], **price}
    shaped = await _walk_untouched(upgraded_data, upgraded)
    R.check(
        "a v6.5.1 install upgraded to 6.6.0 (six new keys absent): no untouched page reloads",
        shaped == [],
        f"reloaded {shaped}",
    )
    changed = await _walk_untouched(
        offline, {}, edit={"tuning": {const.CONF_COMFORT_WEIGHT: 7.5}})
    R.check(
        "null control: one changed value on one page reloads exactly that page",
        changed == ["tuning"],
        f"reloaded {changed}",
    )


def _a5_refusals(shown_pages, current):
    """(pages read, refusals): each shown form's schema applied to
    ``option_resubmit``'s payload, the a5 walk's own."""
    read, refused = 0, []
    for step, shown in shown_pages:
        if shown.get("type") != "form":
            continue
        read += 1
        try:
            shown["data_schema"](_nightly.option_resubmit(step, current))
        except vol.Invalid as err:
            refused.append(f"{step}: {err}")
    return read, refused


async def nightly_a5_resubmits_fit_every_page():
    """`tests/nightly_ha.py`'s a5 walk posts `option_resubmit`'s payload to
    every options page, and real Home Assistant validates it against the
    page's shown schema before the handler runs. The stub validates nothing,
    so a page whose schema refuses that payload -- the factory-reset page and
    its after-save key, #3047 -- reached only the nightly lane as
    `a5:pages_ok`'s `InvalidData`. Here the shown schema is applied to the
    same payload, through the same function, for every page in the table."""
    R.section("options: the nightly a5 walk's resubmit fits every page's schema")
    shown_pages = []
    for page in config_flow._OPTION_PAGES:
        flow, entry, _ = fresh_options()
        shown_pages.append((page.step, await getattr(flow, f"async_step_{page.step}")(None)))
    current = {**dict(entry.data), **dict(entry.options)}
    read, refused = _a5_refusals(shown_pages, current)
    forms = sum(shown.get("type") == "form" for _, shown in shown_pages)
    R.check(
        "every options page's shown schema accepts the a5 walk's untouched resubmit, every form page read",
        not refused and read == forms and read >= 20,
        f"refused {refused[:4]}; read {read} of {forms} form page(s)",
    )
    # Null control, through the same reader: a page whose schema refuses the
    # payload (a planted required field) is reported, so the sweep can refuse.
    planted = ("factory_reset", {"type": "form", "data_schema": vol.Schema({vol.Required("planted"): str})})
    p_read, p_refused = _a5_refusals([*shown_pages, planted], current)
    R.check(
        "null control: a planted page whose schema refuses the payload is read and refused by the same sweep",
        p_read == read + 1 and len(p_refused) == len(refused) + 1 and "planted" in p_refused[-1],
        f"read {p_read}, refused {p_refused[-1:]}",
    )


async def _migrated_seed_entry():
    """The nightly lane's seed entry as ``async_migrate_entry`` leaves it.

    The seed is one config-entry version behind, so real Home Assistant runs
    the migration and its ``stored_repairs`` before the a5 walk. The sweep
    above walks a fresh stub entry that no migration touched, which is how
    the 11-23 grid red reached only the nightly lane.
    """
    import heatpump_optimizer as integration

    seed = _nightly._seed_payload(thermometers=True)
    hass = FakeHass()
    entry = FakeEntry(
        data=dict(seed["data"]), options=dict(seed["options"]),
        entry_id="a5-migrated", unique_id=seed["unique_id"],
    )
    entry.version = seed["version"]
    hass.config_entries.entries.append(entry)
    before = {**seed["data"], **seed["options"]}
    migrated = await integration.async_migrate_entry(hass, entry)
    return hass, entry, before, migrated


def _options_flow_over(hass, entry):
    flow = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    flow.hass = hass
    return flow


async def nightly_a5_after_migration_fits_every_page():
    """The nightly seed after its migration: every page takes its untouched
    resubmit, and the grid page's peak-window select shows one of its options.

    ``stored_repairs`` stored the seed's text window ``'60'`` as ``60.0``,
    which the select (options ``'15'``/``'60'``) rendered as ``'60.0'`` and
    refused: the Grid page could not be saved untouched (nightly
    ``a5:pages_ok`` ``grid:InvalidData``, red from 2026-11-23, v10.1.3 on).
    """
    R.section("options: the nightly seed after migration saves every page untouched")
    window = const.CONF_PEAK_TARIFF_WINDOW
    hass, entry, before, migrated = await _migrated_seed_entry()
    current = {**dict(entry.data), **dict(entry.options)}
    R.check(
        "precondition: the seed stores the window as text and the migration rewrites it",
        migrated is True and isinstance(before.get(window), str) and current.get(window) != before.get(window),
        f"migrated={migrated}; stored {before.get(window)!r} -> {current.get(window)!r}",
    )
    R.check(
        "the migration stores the window as the whole number the grid page's save stores",
        type(current.get(window)) is int and current.get(window) == config_flow._peak_window_as_int(
            {window: before.get(window)}, {}, {})[window],
        f"stored {current.get(window)!r}",
    )
    shown_pages = []
    for page in config_flow._OPTION_PAGES:
        shown_pages.append(
            (page.step, await getattr(_options_flow_over(hass, entry), f"async_step_{page.step}")(None)))
    read, refused = _a5_refusals(shown_pages, current)
    forms = sum(shown.get("type") == "form" for _, shown in shown_pages)
    R.check(
        "every options page's shown schema accepts the a5 resubmit of the migrated entry",
        not refused and read == forms and read >= 20,
        f"refused {refused[:4]}; read {read} of {forms} form page(s)",
    )
    flow = _options_flow_over(hass, entry)
    await flow.async_step_grid(None)
    saved = await flow.async_step_grid(_nightly.option_resubmit("grid", current))
    # The save's own output, never the entry: this flow returns the options it
    # would store and leaves the write to the manager.
    after = dict(saved.get("data") or {})
    R.check(
        "the migrated entry's untouched grid save stores the window as it was, type included",
        saved.get("type") == "create_entry" and window in after
        and repr(after.get(window)) == repr(current.get(window)),
        f"result {saved.get('type')}; window {current.get(window)!r} -> {after.get(window, '<absent>')!r}",
    )
    # v10.1.3 to v10.1.9 persisted the repaired float; those installs migrate
    # no further, so the page itself must render the stored number as an option.
    # Each stored value with the option it must show, written out rather than
    # derived: a whole number offered shows as itself (a 15.0 that fell back to
    # the default would save a 15-minute window as 60); anything else, the default.
    default = "60"
    for stored, expected in (
        (60.0, "60"), (15.0, "15"), (60, "60"), ("15", "15"), ("15.0", "15"),
        (45, default), (float("nan"), default), (True, default), (None, default),
    ):
        options = {} if stored is None else {window: stored}
        flow, held, _ = fresh_options(options, entry_id="a5-window")
        shown = await flow.async_step_grid(None)
        R.check(
            f"a stored window {stored!r} shows the option {expected!r}",
            schema_default(shown, window) == expected,
            f"shown {schema_default(shown, window)!r}",
        )
        try:
            shown["data_schema"]({const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
            fits = None
        except vol.Invalid as err:
            fits = str(err)
        R.check(
            f"a stored window {stored!r} shows a grid page whose untouched submit is accepted",
            fits is None,
            f"refused: {fits}",
        )
    # Null control, through the same schema read: a window the select does
    # not offer, posted explicitly, is refused -- the read can refuse.
    flow, _, _ = fresh_options({window: 60.0}, entry_id="a5-window-null")
    shown = await flow.async_step_grid(None)
    try:
        shown["data_schema"]({window: "60.0", const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
        null_refused = False
    except vol.Invalid:
        null_refused = True
    R.check(
        "null control: the grid schema refuses a posted window that is not one of its options",
        null_refused,
        "accepted '60.0'",
    )


async def comfort_stored_weekend_survives_untouched_save():
    """A stored weekend or holiday value is what the Comfort page shows and saves.

    Each of these rows shows a value computed from its weekday key. Before this
    fix the row computed it even when its own key was stored, so an untouched
    Save replaced a stored weekend 20.5 with the weekday's 21.0.
    """
    R.section("options: a stored weekend or holiday value survives an untouched Comfort save")
    c = const
    stored = {
        c.CONF_COMFORT_TEMP_DAY_WEEKEND: 20.5, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 20.0,
        c.CONF_DAY_START_HOUR_WEEKEND: 9, c.CONF_DAY_END_HOUR_WEEKEND: 23,
        c.CONF_HOLIDAY_COMFORT_DAY: 22.0, c.CONF_HOLIDAY_COMFORT_NIGHT: 20.0,
        c.CONF_HOLIDAY_DAY_START_HOUR: 8, c.CONF_HOLIDAY_DAY_END_HOUR: 21,
    }
    weekday = {c.CONF_COMFORT_TEMP_DAY: 21.0, c.CONF_COMFORT_TEMP_NIGHT: 19.5,
               c.CONF_DAY_START_HOUR: 7, c.CONF_DAY_END_HOUR: 22}
    flow, _, _ = fresh_options({**weekday, **stored}, entry_id="comfort-weekend")
    shown = await flow.async_step_comfort(None)
    shows = {k: schema_default(shown, k) for k in stored}
    saved = await flow.async_step_comfort(
        {**_untouched_post(shown["data_schema"]), c.CONF_AFTER_SAVE: c.AFTER_SAVE_CLOSE})
    after = dict(saved.get("data") or {})
    moved = {k: (v, shows[k], after.get(k, "<absent>")) for k, v in stored.items()
             if shows[k] != v or after.get(k) != v}
    R.check(
        "the Comfort page shows each stored weekend and holiday value, and an untouched save keeps it",
        saved.get("type") == "create_entry" and not moved,
        f"result {saved.get('type')} {saved.get('errors')}; (stored, shown, saved) {moved}",
    )
    # Null control, same read: an unstored weekend row still shows the weekday
    # value and the save drops it as unstored, so the read tells the two apart.
    flow, _, _ = fresh_options(dict(weekday), entry_id="comfort-weekday-only")
    shown = await flow.async_step_comfort(None)
    saved = await flow.async_step_comfort(
        {**_untouched_post(shown["data_schema"]), c.CONF_AFTER_SAVE: c.AFTER_SAVE_CLOSE})
    after = dict(saved.get("data") or {})
    weekend_shown = schema_default(shown, c.CONF_COMFORT_TEMP_DAY_WEEKEND)
    R.check(
        "null control: an unstored weekend row shows the weekday value and the save stores none",
        saved.get("type") == "create_entry" and weekend_shown == 21.0
        and not any(k in after for k in stored),
        f"shown {weekend_shown!r}; stored {sorted(k for k in stored if k in after)}",
    )


# ---------------------------------------------------------------------------
# #1067 W1067-G7: the Modbus pre-fill page. One step answered three times:
# the prefix, then the suggestions to edit, then the save. The entity ids are
# tvofi/tuya_heat_pump fda9bed's (docs/modbus/rotenso_windmi_gchv.yaml); the
# raw registers in both spellings an install can hold. tests/features.py pins
# the inference itself; this pins what the flow writes.
# ---------------------------------------------------------------------------
_G7_ENTRY = {
    const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.garden",
}


def _g7_states(spelling="name", prefix="hp", **overrides):
    """A GCHV package's states: setpoint 52.0, economic 42.0, a DHW schedule and night mode."""
    raw = {404: ("0194h", "520"), 406: ("0196h", "420"), 518: ("0206h", str(22 * 256)),
           519: ("0207h", str(6 * 256)), 711: ("02c7h", str(0b11111110)),
           712: ("02c8h", str(5 * 256 + 30)), 713: ("02c9h", str(7 * 256)),
           714: ("02cah", str((1 << 7) | (1 << 1)))}
    states = {}
    for addr, (hexaddr, value) in raw.items():
        value = overrides.get(f"r{addr}", value)
        suffix = f"_{hexaddr}" if spelling == "name" else ""
        states[f"sensor.{prefix}_gchv_r{addr}{suffix}"] = FakeState(value)
    states[f"sensor.{prefix}_outdoor_air_temperature"] = FakeState("-3.5")
    states[f"sensor.{prefix}_dhw_tank_temperature"] = FakeState("48.0")
    return states


def _g7_flow(states=None, options=None):
    entry = FakeEntry(data=dict(_G7_ENTRY), options=dict(options or {}))
    hass = FakeHass(states=states or {})
    hass.config_entries.entries.append(entry)
    return options_over(entry, hass), entry, hass


async def options_modbus_prefill():
    R.section("options: pre-filling from a GCHV Modbus package (#1067 G7)")
    step = "modbus_prefill"
    prefix_key = const.CONF_MODBUS_PREFILL_PREFIX

    flow, entry, hass = _g7_flow()
    shown = await flow.async_step_modbus_prefill(None)
    check(
        f"opt_{step}", "happy",
        "the first form asks for a device or a prefix, the prefix defaulted to hp",
        shows(shown, step)
        and rendered_keys(shown) == {
            config_flow._PREFILL_DEVICE, prefix_key, const.CONF_PREFILL_OFFER,
        }
        and schema_default(shown, prefix_key) == "hp",
        f"{rendered_keys(shown)} default={schema_default(shown, prefix_key)!r}",
    )

    # Null control: nothing of the package in hass.
    preview = await submit(flow, step, {prefix_key: "hp"})
    check(
        f"opt_{step}", "error",
        "no Modbus entities, no suggestions: refused on the first form, nothing written (D4-s2-02)",
        shows(preview, step) and rendered_keys(preview) == rendered_keys(shown)
        and preview.get("errors") == {"base": "prefill_nothing_suggested"}
        and preview.get("description_placeholders", {}).get("found") == "0"
        and entry.options == {},
        f"offered {rendered_keys(preview)} placeholders={preview.get('description_placeholders')} "
        f"options={entry.options}",
    )
    flow, entry, hass = _g7_flow()
    await submit(flow, step, {prefix_key: "wp"})
    await submit(flow, step, {})
    check(
        f"opt_{step}", "happy",
        "and a typed prefix that found nothing is not written either",
        entry.options == {} and prefix_key not in entry.options,
        f"options={entry.options}",
    )

    # Both spellings of the raw registers reach the same suggestions.
    offered = {}
    for spelling in ("name", "unique_id"):
        flow, entry, hass = _g7_flow(_g7_states(spelling))
        await flow.async_step_modbus_prefill(None)
        preview = await submit(flow, step, {prefix_key: "hp"})
        offered[spelling] = {key: suggested_value(preview, key) for key in rendered_keys(preview)}
    check(
        f"opt_{step}", "happy",
        "both raw spellings offer the setpoints, both windows and the empty DHW sensor slot, not the set outdoor slot",
        offered["name"] == offered["unique_id"] == {
            const.CONF_DHW_SETPOINT: 52.0,
            const.CONF_DHW_MIN_TEMP: 42.0,
            const.CONF_DHW_WINDOWS: "05:30-07:00",
            const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 3.0,
            const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00",
            const.CONF_SILENT_MODE_FRACTION: 1.0,
            const.CONF_DHW_TEMP_ENTITY: "sensor.hp_dhw_tank_temperature",
        },
        f"{offered}",
    )

    # The save: what was kept is written, a cleared or blank field is not,
    # and the default prefix is not written as a setting (#1107). The blanks
    # are on keys #1107's own filter would WRITE (a hot water window, whose
    # absence is not its default, and a number whose default is not None).
    # This thus pins the pre-fill's filter rather than that one: a blank
    # silent-mode window, or a None entity slot, is dropped by
    # _omit_unstored_defaults whatever the page does.
    flow, entry, hass = _g7_flow(_g7_states())
    await flow.async_step_modbus_prefill(None)
    await submit(flow, step, {prefix_key: "hp"})
    result = await submit(flow, step, {
        const.CONF_DHW_SETPOINT: 52.0,
        const.CONF_DHW_WINDOWS: "",
        const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: None,
        const.CONF_DHW_TEMP_ENTITY: None,
        const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00",
        const.CONF_SILENT_MODE_FRACTION: 0.5,
        const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU,
    })
    check(
        f"opt_{step}", "happy",
        "the save writes what was kept, never a blank or None, and not the default prefix",
        shows_menu(result, "menu_overview_setup") and entry.options == {
            const.CONF_DHW_SETPOINT: 52.0,
            const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00",
            const.CONF_SILENT_MODE_FRACTION: 0.5,
        },
        f"{result.get('type')}/{result.get('step_id')} options={entry.options}",
    )
    reopened = await flow.async_step_modbus_prefill(None)
    check(
        f"opt_{step}", "happy", "reopening the page starts again at the first form",
        shows(reopened, step)
        and rendered_keys(reopened) == {
            config_flow._PREFILL_DEVICE, prefix_key, const.CONF_PREFILL_OFFER,
        },
        f"{rendered_keys(reopened)}",
    )

    # R12-SEAM-plant-shape (#4433): saving a hot-water window on pre-fill or
    # Hot water turns an entry stored with dhw_enabled=False on, while an
    # untouched Hot water save (with or without stored windows) leaves it off.
    for _pw_lbl, _pw_data, _pw_win, _pw_want in (
        ("prefill non-default", {const.CONF_DHW_ENABLED: False}, "05:30-07:00", True),
        ("prefill default", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_WINDOWS: const.DEFAULT_DHW_WINDOWS}, const.DEFAULT_DHW_WINDOWS, True),
        ("prefill blank", {const.CONF_DHW_ENABLED: False}, "", False),
    ):
        _pw_entry = FakeEntry(data={**_G7_ENTRY, **_pw_data})
        _pw_hass = FakeHass(states=_g7_states())
        _pw_hass.config_entries.entries.append(_pw_entry)
        _pw_flow = options_over(_pw_entry, _pw_hass)
        await _pw_flow.async_step_modbus_prefill(None)
        await submit(_pw_flow, step, {prefix_key: "hp"})
        await submit(_pw_flow, step, {const.CONF_DHW_WINDOWS: _pw_win, const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
        _pw_on = config_flow.dhw_enabled_from_config({**_pw_entry.data, **_pw_entry.options})
        check(
            f"opt_{step}", "happy", f"{_pw_lbl} -> dhw_enabled={_pw_want} (#4433)",
            _pw_on is _pw_want,
            f"options={_pw_entry.options} dhw_enabled={_pw_on}",
        )
    for _hw_lbl, _hw_data, _hw_win, _hw_want in (
        ("hot_water changed", {const.CONF_DHW_ENABLED: False}, "05:30-07:00", True),
        ("hot_water changed over default", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_WINDOWS: const.DEFAULT_DHW_WINDOWS}, "05:30-07:00", True),
        ("hot_water untouched no windows", {const.CONF_DHW_ENABLED: False}, const.DEFAULT_DHW_WINDOWS, False),
        ("hot_water untouched with default", {const.CONF_DHW_ENABLED: False, const.CONF_DHW_WINDOWS: const.DEFAULT_DHW_WINDOWS}, const.DEFAULT_DHW_WINDOWS, False),
    ):
        _hw_entry = FakeEntry(data={**_G7_ENTRY, **_hw_data})
        _hw_hass = FakeHass(states=_g7_states())
        _hw_hass.config_entries.entries.append(_hw_entry)
        _hw_flow = options_over(_hw_entry, _hw_hass)
        await _hw_flow.async_step_hot_water(None)
        await submit(_hw_flow, "hot_water", {const.CONF_DHW_WINDOWS: _hw_win, const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
        _hw_on = config_flow.dhw_enabled_from_config({**_hw_entry.data, **_hw_entry.options})
        check(
            "opt_hot_water", "happy", f"{_hw_lbl} -> dhw_enabled={_hw_want} (#4433)",
            _hw_on is _hw_want,
            f"options={_hw_entry.options} dhw_enabled={_hw_on}",
        )
    # Hot water already on by its keys: a new window is stored alone. Writing the
    # switch too would keep hot water on after the keys that enabled it are cleared.
    _hp_entry = FakeEntry(data={**{k: v for k, v in _G7_ENTRY.items() if k != const.CONF_DHW_ENABLED},
                                const.CONF_DHW_TANK_VOLUME: 200.0})
    _hp_hass = FakeHass(states=_g7_states())
    _hp_hass.config_entries.entries.append(_hp_entry)
    _hp_flow = options_over(_hp_entry, _hp_hass)
    await _hp_flow.async_step_hot_water(None)
    await submit(_hp_flow, "hot_water", {const.CONF_DHW_WINDOWS: "05:30-07:00", const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
    check(
        "opt_hot_water", "happy", "a window saved over hot water enabled by its keys writes no switch (#4433)",
        _hp_entry.options.get(const.CONF_DHW_WINDOWS) == "05:30-07:00"
        and const.CONF_DHW_ENABLED not in _hp_entry.options,
        f"options={_hp_entry.options}",
    )

    # A prefix other than the default is written with what it found, and a
    # close-save closes.
    flow, entry, hass = _g7_flow(_g7_states(prefix="wp"))
    await submit(flow, step, {prefix_key: "wp"})
    closed = await submit(flow, step, {
        const.CONF_DHW_SETPOINT: 52.0, const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE,
    })
    check(
        f"opt_{step}", "happy", "a custom prefix that found the package is kept, and close closes",
        closed.get("type") == "create_entry"
        and closed.get("data") == {prefix_key: "wp", const.CONF_DHW_SETPOINT: 52.0},
        f"{closed.get('type')} {closed.get('data')}",
    )

    # A register outside the field's own range is not offered: r406 = 60.0
    # against a hot water minimum field that stops at 55.
    flow, entry, hass = _g7_flow(_g7_states(r406="600"))
    preview = await submit(flow, step, {prefix_key: "hp"})
    check(
        f"opt_{step}", "happy", "a value outside its field's range is not offered",
        const.CONF_DHW_MIN_TEMP not in rendered_keys(preview)
        and const.CONF_DHW_SETPOINT in rendered_keys(preview),
        f"{rendered_keys(preview)}",
    )

    # The pages' own cross-field rules still bind an edited suggestion.
    flow, entry, hass = _g7_flow(_g7_states())
    await submit(flow, step, {prefix_key: "hp"})
    refused = await submit(flow, step, {
        const.CONF_DHW_SETPOINT: 45.0, const.CONF_DHW_MIN_TEMP: 42.0,
        const.CONF_SILENT_MODE_WINDOWS: "22:00-22:05",
    })
    check(
        f"opt_{step}", "error",
        "a minimum too close to the setpoint and a too-short window re-show the preview, unsaved",
        shows(refused, step)
        and refused.get("errors") == {
            "base": "dhw_min_too_close",
            const.CONF_SILENT_MODE_WINDOWS: "silent_mode_window_too_short",
        }
        and suggested_value(refused, const.CONF_DHW_SETPOINT) == 45.0
        and suggested_value(refused, const.CONF_DHW_TEMP_ENTITY) is None
        and const.CONF_DHW_TEMP_ENTITY in rendered_keys(refused)
        and entry.options == {},
        f"errors={refused.get('errors')} options={entry.options}",
    )
    unreadable = await submit(flow, step, {const.CONF_DHW_WINDOWS: "not a window"})
    check(
        f"opt_{step}", "error", "an unreadable hot water window is refused on its own field",
        shows(unreadable, step)
        and unreadable.get("errors") == {const.CONF_DHW_WINDOWS: "invalid_dhw_windows"}
        and entry.options == {},
        f"errors={unreadable.get('errors')}",
    )
    await recover(flow, step, {const.CONF_DHW_SETPOINT: 52.0, **SAVE_CLOSE})
    flow_low, entry_low, _ = _g7_flow(_g7_states(), options={const.CONF_HEAT_PUMP_MIN_POWER: 2.0})
    await submit(flow_low, step, {prefix_key: "hp"})
    power = await submit(flow_low, step, {const.CONF_HEAT_PUMP_MAX_POWER: 1.0})
    check(
        f"opt_{step}", "error", "a maximum power below the stored minimum is refused",
        shows(power, step) and power.get("errors") == {const.CONF_HEAT_PUMP_MAX_POWER: "min_power_above_max"}
        and entry_low.options == {const.CONF_HEAT_PUMP_MIN_POWER: 2.0},
        f"errors={power.get('errors')} options={entry_low.options}",
    )
    await recover(flow_low, step, {const.CONF_HEAT_PUMP_MAX_POWER: 5.0, **SAVE_CLOSE})

    # D12-01: the pre-fill save path must carry the same two-zone rule as the
    # building page. A GCHV pump under water control (register 4109 == 0)
    # offered a flow write target whatever the house, and this page's save
    # never passes through the guarded building page. R9 D14-s2-01 moved the
    # OFFER itself onto the canonical rule, so a two_zone_mode=off install
    # with the zone keys present is not offered a target its own save would
    # refuse. An explicit post of it still is, below.
    water = {"sensor.hp_gchv_r4109": FakeState("0")}
    off_opts = {
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF,
    }
    flow, entry, _ = _g7_flow(water, options=off_opts)
    preview = await submit(flow, step, {prefix_key: "hp"})
    check(
        f"opt_{step}", "happy",
        "a water-controlled pump offers the flow target only when the "
        "canonical rule says two-zone, so two_zone_mode=off is not offered it "
        "(D12-01, R9 D14-s2-01)",
        const.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in rendered_keys(preview),
        f"{rendered_keys(preview)}",
    )
    on_preview_flow, _on_entry, _ = _g7_flow(water, options={
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
    })
    on_preview = await submit(on_preview_flow, step, {prefix_key: "hp"})
    check(
        f"opt_{step}", "happy",
        "and a two_zone_mode=on install is offered it (the offer's null control)",
        const.CONF_MIXING_VALVE_WRITE_TARGET_KIND in rendered_keys(on_preview)
        and suggested_value(on_preview, const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)
        == config_flow.mixing_valve.WRITE_TARGET_FLOW,
        f"{rendered_keys(on_preview)}",
    )
    refused = await submit(flow, step, {
        const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: config_flow.mixing_valve.WRITE_TARGET_FLOW,
    })
    check(
        f"opt_{step}", "error",
        "the pre-fill save refuses the flow target on a single-zone install (D12-01)",
        shows(refused, step)
        and refused.get("errors", {}).get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)
        == "flow_target_needs_two_zone"
        and const.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in entry.options,
        f"errors={refused.get('errors')} options={sorted(entry.options)}",
    )
    await recover(flow, step, {const.CONF_DHW_SETPOINT: 52.0, **SAVE_CLOSE})

    # Null control: an explicit two_zone_mode=on is two-zone to the model, so
    # the same pre-fill save of a flow target is accepted, not refused.
    on_opts = {
        const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
        const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0,
        const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON,
    }
    flow_on, entry_on, _ = _g7_flow(water, options=on_opts)
    await submit(flow_on, step, {prefix_key: "hp"})
    saved_on = await submit(flow_on, step, {
        const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: config_flow.mixing_valve.WRITE_TARGET_FLOW,
    })
    check(
        f"opt_{step}", "happy",
        "'flow' through the pre-fill saves cleanly on two_zone_mode=on (D12-01 null control)",
        shows_menu(saved_on, "menu_overview_setup")
        and entry_on.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)
        == config_flow.mixing_valve.WRITE_TARGET_FLOW,
        f"options={entry_on.options.get(const.CONF_MIXING_VALVE_WRITE_TARGET_KIND)!r}",
    )


# ---------------------------------------------------------------------------
# #1067 W1067-G7b-1: the same page, fed by a heat-pump DEVICE instead of a
# Modbus prefix. The device's entities come from the generated fixture
# (tools/devices/gen_device_fixtures.py, tvofi/tuya_heat_pump's own model file at the
# commit the fixture records); device_prefill maps them to roles and
# modbus_prefill.infer() is unchanged. tests/features.py pins the mapping;
# this pins what the page does with it.
# ---------------------------------------------------------------------------
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tools/devices"))
import gen_device_fixtures as _g7b_gen  # noqa: E402

_G7B_FIXTURE = _g7b_gen.load("tuya_heat_pump_000004k4z6.json")
_G7B_DEVICE_ID = "dev_rotenso"
_G7B_STATES = {
    "outdoor_ambient_temperature_t4": ("sensor", "-3.5"),
    "dhw_tank_temperature": ("sensor", "48.0"),
    "outlet_water_temperature_t1": ("sensor", "35.2"),
    "heat_exchanger_inlet_water_temperature_tin": ("sensor", "30.1"),
    "night_mode_silent": ("switch", "off"),
    "dhw_setpoint": ("number", "50"),
}


def _g7b_seed(hass, *, platform="tuya_heat_pump", device_id=_G7B_DEVICE_ID, states=True):
    """Put the fixture's entities on a device in the stub registries."""
    from homeassistant.helpers import device_registry as dr
    from homeassistant.helpers import entity_registry as er

    dr.async_get(hass).add(device_id, name=_G7B_FIXTURE["device_name"])
    registry = er.async_get(hass)
    for row in _G7B_FIXTURE["records"]:
        registry.add(
            row["entity_id"],
            unique_id=row["unique_id"],
            device_id=device_id,
            platform=platform,
            original_name=row["original_name"],
            original_device_class=row["device_class"],
            unit_of_measurement=row["unit"],
        )
    if not states:
        return
    slug = _G7B_FIXTURE["device_name"].lower().replace(" ", "_")
    for name, (domain, value) in _G7B_STATES.items():
        hass.states.set(f"{domain}.{slug}_{name}", FakeState(value))


async def options_device_prefill():
    R.section("options: pre-filling from a heat-pump device (#1067 G7b-1)")
    step = "modbus_prefill"
    device_field = "prefill_device"
    slug = _G7B_FIXTURE["device_name"].lower().replace(" ", "_")

    flow, entry, hass = _g7_flow()
    shown = await flow.async_step_modbus_prefill(None)
    check(
        f"opt_{step}", "happy", "the first form offers a device pick beside the prefix row",
        shows(shown, step)
        and rendered_keys(shown) == {
            device_field, const.CONF_MODBUS_PREFILL_PREFIX, const.CONF_PREFILL_OFFER,
        },
        f"{rendered_keys(shown)}",
    )

    # Null control: the page with no device picked is the prefix route,
    # unchanged. Compared against the same states G7's own walk uses.
    flow, entry, hass = _g7_flow(_g7_states())
    await flow.async_step_modbus_prefill(None)
    without = await submit(flow, step, {const.CONF_MODBUS_PREFILL_PREFIX: "hp"})
    flow2, entry2, hass2 = _g7_flow(_g7_states())
    await flow2.async_step_modbus_prefill(None)
    blank = await submit(flow2, step, {
        device_field: None, const.CONF_MODBUS_PREFILL_PREFIX: "hp",
    })
    offered_without = {k: suggested_value(without, k) for k in rendered_keys(without)}
    offered_blank = {k: suggested_value(blank, k) for k in rendered_keys(blank)}
    check(
        f"opt_{step}", "happy",
        "null control: no device picked leaves the prefix route's suggestions exactly as they were",
        offered_without == offered_blank
        and without.get("description_placeholders") == blank.get("description_placeholders"),
        f"without={offered_without} blank={offered_blank}",
    )

    # The device route.
    flow, entry, hass = _g7_flow()
    _g7b_seed(hass)
    await flow.async_step_modbus_prefill(None)
    preview = await submit(flow, step, {device_field: _G7B_DEVICE_ID})
    offered = {k: suggested_value(preview, k) for k in rendered_keys(preview)}
    check(
        f"opt_{step}", "happy",
        "a picked device offers its set-point in degrees and its four empty sensor slots",
        shows(preview, step) and offered == {
            const.CONF_DHW_SETPOINT: 50.0,
            const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature",
            const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: f"sensor.{slug}_outlet_water_temperature_t1",
            const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: (
                f"sensor.{slug}_heat_exchanger_inlet_water_temperature_tin"),
            const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: f"switch.{slug}_night_mode_silent",
        },
        f"{offered}",
    )
    saved = await submit(flow, step, {
        const.CONF_DHW_SETPOINT: 50.0,
        const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature",
        const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU,
    })
    check(
        f"opt_{step}", "happy",
        "the save writes what was kept, and never the transient device pick or a prefix",
        shows_menu(saved, "menu_overview_setup") and entry.options == {
            const.CONF_DHW_SETPOINT: 50.0,
            const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature",
        },
        f"options={entry.options}",
    )

    # The outdoor slot is already set in _G7_ENTRY, so it is never offered.
    check(
        f"opt_{step}", "happy", "a slot already filled by setup is not offered by the device route",
        const.CONF_OUTDOOR_TEMP_ENTITY not in offered,
        f"{sorted(offered)}",
    )

    # A device from an integration with no source table: no table reaches it,
    # so the page reads its entity NAMES and says so. Every role that came
    # from a name is listed as ``role -> name (entity)`` with the friendliest
    # name the page could see (#1262; here the fixture records' own original
    # names, the states carrying no friendly_name). No source is named because
    # none was read (#1067 W1067-G7b-3).
    flow, entry, hass = _g7_flow()
    _g7b_seed(hass, platform="some_other_integration")
    await flow.async_step_modbus_prefill(None)
    named = await submit(flow, step, {device_field: _G7B_DEVICE_ID})
    notes = named.get("description_placeholders") or {}
    fixture_names = {
        row["entity_id"]: row["original_name"] for row in _G7B_FIXTURE["records"]
    }

    def _named_pair(role, entity_id):
        return f"{role} -> {fixture_names[entity_id]} ({entity_id})"

    check(
        f"opt_{step}", "happy",
        "a device from an integration with no table is read by name, and the page "
        "lists every role that came from a name and names no source",
        shows(named, step)
        and notes.get("matched_sources") == "–"
        and notes.get("name_matched")
        == "; ".join((
            _named_pair(
                const.CONF_DHW_TEMP_ENTITY, f"sensor.{slug}_dhw_tank_temperature"),
            _named_pair(
                const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,
                f"sensor.{slug}_heat_exchanger_inlet_water_temperature_tin"),
            _named_pair(
                const.CONF_OUTDOOR_TEMP_ENTITY,
                f"sensor.{slug}_outdoor_ambient_temperature_t4"),
            _named_pair("r404", f"number.{slug}_dhw_setpoint"),
        )),
        f"name_matched={notes.get('name_matched')!r} "
        f"sources={notes.get('matched_sources')!r}",
    )
    # The supply slot is the corpus's own near-tie trap: this device's T1
    # outlet and its zone-2 outlet are named the words a supply is named with.
    # The role is therefore refused rather than half-guessed, and the page says
    # so by leaving it out of the list above.
    check(
        f"opt_{step}", "happy",
        "the near-tie the fallback refuses is absent from both the form and the list",
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY not in rendered_keys(named)
        and "heat_pump_supply_temp_entity" not in (notes.get("name_matched") or ""),
        f"keys={rendered_keys(named)} name_matched={notes.get('name_matched')!r}",
    )
    saved = await submit(flow, step, {
        const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature",
        const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE,
    })
    check(
        f"opt_{step}", "happy",
        "…and what the name route suggested saves like any other suggestion",
        saved.get("data") == {const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature"},
        f"data={saved.get('data')}",
    )

    # A table's own suggestions are named by their source, and nothing on the
    # page is presented as a name match.
    flow, entry, hass = _g7_flow()
    _g7b_seed(hass)
    await flow.async_step_modbus_prefill(None)
    tabled = await submit(flow, step, {device_field: _G7B_DEVICE_ID})
    tabled_notes = tabled.get("description_placeholders") or {}
    check(
        f"opt_{step}", "happy",
        "a device a source table proves is named by that source, with no name match",
        tabled_notes.get("matched_sources") == "tuya_heat_pump"
        and tabled_notes.get("name_matched") == "–",
        f"name_matched={tabled_notes.get('name_matched')!r} "
        f"sources={tabled_notes.get('matched_sources')!r}",
    )

    # A device with no entity any table names or any name fills: the same
    # refusal as before, and the page still carries both placeholder keys.
    flow, entry, hass = _g7_flow()
    from homeassistant.helpers import device_registry as _dr
    from homeassistant.helpers import entity_registry as _er
    _dr.async_get(hass).add("dev_plug", name="Kitchen plug")
    _er.async_get(hass).add(
        "switch.kitchen_plug", unique_id="kitchen_plug_state",
        device_id="dev_plug", platform="tuya_heat_pump",
    )
    await flow.async_step_modbus_prefill(None)
    nothing = await submit(flow, step, {device_field: "dev_plug"})
    check(
        f"opt_{step}", "error", "a device with no entity the table names is refused the same way",
        shows(nothing, step)
        and nothing.get("errors") == {"base": "prefill_device_unreadable"}
        and (nothing.get("description_placeholders") or {}).get("name_matched") == "–"
        and entry.options == {},
        f"errors={nothing.get('errors')} options={entry.options}",
    )
    # The user types the package's prefix instead, and keeps one suggestion.
    for entity_id, state in _g7_states().items():
        hass.states.set(entity_id, state)
    await recover(flow, step, {const.CONF_MODBUS_PREFILL_PREFIX: "hp"}, ((step, {const.CONF_DHW_SETPOINT: 52.0, **SAVE_CLOSE}),))

    # A picked device wins over a prefix typed beside it, and the prefix is
    # not written when the device route answered.
    flow, entry, hass = _g7_flow(_g7_states())
    _g7b_seed(hass)
    await flow.async_step_modbus_prefill(None)
    both = await submit(flow, step, {
        device_field: _G7B_DEVICE_ID, const.CONF_MODBUS_PREFILL_PREFIX: "hp",
    })
    closed = await submit(flow, step, {
        const.CONF_DHW_SETPOINT: 50.0, const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE,
    })
    check(
        f"opt_{step}", "happy",
        "a picked device wins over a prefix typed beside it, and no prefix is stored",
        suggested_value(both, const.CONF_DHW_SETPOINT) == 50.0
        and const.CONF_DHW_WINDOWS not in rendered_keys(both)
        and closed.get("data") == {const.CONF_DHW_SETPOINT: 50.0},
        f"offered={sorted(rendered_keys(both))} data={closed.get('data')}",
    )


# ---------------------------------------------------------------------------
# #1067 W1067-POST1: the same pre-fill, offered while the integration is being
# set up rather than found in Options later. A device a source G7b can map
# qualifies: a source table that proves the model, or the fuzzy fallback
# filling at least the corpus's own minimum (prefill_offer.QUALIFYING_MINIMUM).
# The offer sits behind one stored global switch, off by default. With
# the switch off the wizard is the merge base's, page for page: nothing new
# renders and nothing new is written.
# ---------------------------------------------------------------------------
_POST1_SWITCH = const.CONF_PREFILL_OFFER


def _post1_hass(options=None):
    """A hass holding the G7b fixture device, its states, and one entry.

    Plus one entity belonging to NO device (a Modbus package's sensors have
    a unique id and no device, which is the install the prefix route exists
    for). A device-less entity therefore cannot make the offer fire, and the
    walk has one of those in every arm.
    """
    hass = FakeHass(states={})
    _g7b_seed(hass)
    from homeassistant.helpers import entity_registry as _er
    _er.async_get(hass).add(
        "sensor.hp_gchv_r404_0194h", unique_id="hp_gchv_r404",
        platform="template", original_name="HP GCHV R404 (0194H)",
        unit_of_measurement="°C",
    )
    if options is not None:
        hass.config_entries.entries.append(FakeEntry(data={}, options=dict(options)))
    return hass


def _post1_seed_nothing(hass):
    """A second device nothing resolves: a humidity sensor and no heat pump."""
    from homeassistant.helpers import device_registry as _dr
    from homeassistant.helpers import entity_registry as _er
    _dr.async_get(hass).add("dev_nothing", name="Utility meter cupboard")
    _er.async_get(hass).add(
        "sensor.utility_humidity", unique_id="utility_humidity",
        device_id="dev_nothing", platform="localtuya", original_name="Utility humidity",
        original_device_class="humidity", unit_of_measurement="%",
    )


async def config_flow_quick_setup():
    R.section("config: the quick-setup path — house questions, then autodetect")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))

    flow = fresh_flow()
    await submit_first_screen(flow, FIRST_SCREEN)
    opened = await flow.async_step_quick_setup(None)
    check(
        "quick_setup", "happy",
        "the quick path opens on the entity pre-fill, so a found sensor can answer",
        shows(opened, "device_prefill"),
        f"{opened.get('type')}/{opened.get('step_id')}",
    )
    form = await submit(flow, "device_prefill", {})
    check(
        "quick_setup", "happy",
        "the quick path asks the five house questions plus the building questionnaire",
        shows(form, "quick_setup")
        and rendered_keys(form)
        == {
            quick_setup.FIELD_TWO_ZONE,
            quick_setup.FIELD_BUFFER_TANK,
            quick_setup.FIELD_DHW_TANK,
            quick_setup.FIELD_WOOD_FURNACE,
            quick_setup.FIELD_WOOD_BUFFER_TANK,
            const.CONF_WOOD_TANK_TOP_ENTITY,
            const.CONF_WOOD_TANK_BOTTOM_ENTITY,
            const.CONF_BUILDING_STRUCTURE,
            const.CONF_BUILDING_ERA,
            const.CONF_BUILDING_FOUNDATION,
            const.CONF_HEATED_AREA,
            const.CONF_UPPER_EMITTER,
            const.CONF_LOWER_EMITTER,
            const.CONF_COMBI_STORE,
        },
        f"keys={sorted(rendered_keys(form))}",
    )

    answers = {
        quick_setup.FIELD_TWO_ZONE: True,
        quick_setup.FIELD_BUFFER_TANK: True,
        quick_setup.FIELD_DHW_TANK: True,
        quick_setup.FIELD_WOOD_FURNACE: True,
        quick_setup.FIELD_WOOD_BUFFER_TANK: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_tank_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_tank_bottom",
        const.CONF_BUILDING_STRUCTURE: STRUCTURE_TIMBER_SLAB,
        const.CONF_BUILDING_ERA: ERA_1980_2005,
        const.CONF_BUILDING_FOUNDATION: FOUNDATION_NONE,
        const.CONF_HEATED_AREA: 140,
        const.CONF_UPPER_EMITTER: EMITTER_RADIATORS,
        const.CONF_LOWER_EMITTER: EMITTER_FLOOR,
    }
    result = await submit(flow, "quick_setup", answers)
    check(
        "quick_setup", "happy",
        "submitting the house questions returns to the menu",
        result.get("type") == "menu" and result.get("step_id") == "finish_setup",
        f"{result.get('type')}/{result.get('step_id')}",
    )
    check(
        "quick_setup", "happy",
        "the answers are written as the model's own keys",
        flow._data.get(const.CONF_TWO_ZONE_MODE) == const.TWO_ZONE_MODE_ON
        and flow._data.get(const.CONF_DHW_ENABLED) is True
        and flow._data.get(const.CONF_WOOD_FURNACE_ENABLED) is True
        and flow._data.get(const.CONF_BUFFER_TANK_VOLUME) == 500.0
        and flow._data.get(const.CONF_WOOD_TANK_VOLUME) == 500.0
        and flow._data.get(const.CONF_WOOD_TANK_TOP_ENTITY) == "sensor.wood_tank_top"
        and flow._data.get(const.CONF_WOOD_TANK_BOTTOM_ENTITY) == "sensor.wood_tank_bottom"
        and flow._data.get(const.CONF_BUILDING_PRESET_ENABLED) is True
        and const.CONF_UPPER_FLOOR_THERMAL_MASS in flow._data,
        f"data={sorted(flow._data)}",
    )

    # A single-zone, no-tank answer writes the off override and never the
    # two-zone presence keys — the trap the options flow exists to avoid.
    flow2 = fresh_flow()
    await submit_first_screen(flow2, FIRST_SCREEN)
    one_zone = {
        quick_setup.FIELD_TWO_ZONE: False,
        quick_setup.FIELD_BUFFER_TANK: False,
        quick_setup.FIELD_DHW_TANK: False,
        quick_setup.FIELD_WOOD_FURNACE: False,
        quick_setup.FIELD_WOOD_BUFFER_TANK: False,
        const.CONF_BUILDING_STRUCTURE: STRUCTURE_TIMBER_SLAB,
        const.CONF_BUILDING_ERA: ERA_1980_2005,
        const.CONF_BUILDING_FOUNDATION: FOUNDATION_NONE,
        const.CONF_HEATED_AREA: 140,
        const.CONF_UPPER_EMITTER: EMITTER_RADIATORS,
        const.CONF_LOWER_EMITTER: EMITTER_FLOOR,
    }
    await submit(flow2, "quick_setup", one_zone)
    check(
        "quick_setup", "happy",
        "a 1-zone answer writes the off override and never the two-zone presence keys",
        flow2._data.get(const.CONF_TWO_ZONE_MODE) == const.TWO_ZONE_MODE_OFF
        and flow2._data.get(const.CONF_DHW_ENABLED) is False
        and const.CONF_UPPER_FLOOR_THERMAL_MASS not in flow2._data,
        f"data={sorted(flow2._data)}",
    )

    config_flow.async_get_clientsession = real


#: The house questions, at the shape both quick-setup paths ask them (#1258).
QUICK_SETUP_ANSWERS = {
    quick_setup.FIELD_TWO_ZONE: True,
    quick_setup.FIELD_BUFFER_TANK: True,
    quick_setup.FIELD_DHW_TANK: True,
    quick_setup.FIELD_WOOD_FURNACE: True,
    quick_setup.FIELD_WOOD_BUFFER_TANK: True,
    const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_tank_top",
    const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_tank_bottom",
    const.CONF_BUILDING_STRUCTURE: STRUCTURE_TIMBER_SLAB,
    const.CONF_BUILDING_ERA: ERA_1980_2005,
    const.CONF_BUILDING_FOUNDATION: FOUNDATION_NONE,
    const.CONF_HEATED_AREA: 140,
    const.CONF_UPPER_EMITTER: EMITTER_RADIATORS,
    const.CONF_LOWER_EMITTER: EMITTER_FLOOR,
}


async def options_quick_setup():
    """#1258: the Configure dialog reaches the quick-setup questions too.

    Quick setup used to be initial-flow-only: the finish menu is not
    reachable from an existing entry, and reconfigure routes through the
    first screen and saves. An install that missed it at the start thus had
    no one-page way to answer the house questions. The fix is a page on the
    options top menu: the same questions, written through
    ``quick_setup.derive`` onto the entry's existing options.
    """
    R.section("options: Quick setup from Configure (#1258)")
    flow, entry, hass = fresh_options()
    top = await flow.async_step_init(None)
    check(
        "opt_quick_setup", "happy",
        "Configure offers Quick setup under System overview & setup, not on the top menu",
        shows_menu(top, "init") and "quick_setup" not in top.get("menu_options", {})
        and "quick_setup" in (await flow.async_step_menu_overview_setup(None)).get("menu_options", {}),
        str(list(top.get("menu_options", {}))),
    )

    # The same questions the initial flow asks, over the entry's own answers,
    # with the options flow's after-save choice appended like every page.
    # (Looked up by name so the whole section reports on a tree without the
    # step, rather than stopping at the first AttributeError.)
    initial = fresh_flow()
    await initial.async_step_quick_setup(None)
    initial_form = await initial.async_step_device_prefill({})
    quick = getattr(flow, "async_step_quick_setup", None)
    form = await quick(None) if quick else {}
    after_save_offered = any(
        str(getattr(marker, "schema", marker)) == const.CONF_AFTER_SAVE
        for marker, _value in ((form.get("data_schema") or vol.Schema({})).schema or {}).items()
    )
    check(
        "opt_quick_setup", "happy",
        "the page asks the initial flow's quick-setup questions, less the combi store its own page holds",
        shows(form, "quick_setup")
        and rendered_keys(form) | {const.CONF_COMBI_STORE} == rendered_keys(initial_form)
        and after_save_offered,
        f"keys={sorted(rendered_keys(form))} after_save={after_save_offered}",
    )
    # …and the questionnaire defaults come from the entry as configured, not
    # from a fresh install's: an existing entry's stored answers are the
    # starting point the user edits.
    configured, _, _ = fresh_options(
        pre_options={const.CONF_HEATED_AREA: 175, const.CONF_BUILDING_ERA: "pre_1960"}
    )
    configured = getattr(configured, "async_step_quick_setup", None)
    configured_form = await configured(None) if configured else {}
    check(
        "opt_quick_setup", "happy",
        "the questionnaire pre-fills from the entry's stored answers",
        schema_default(configured_form, const.CONF_HEATED_AREA) == 175
        and schema_default(configured_form, const.CONF_BUILDING_ERA) == "pre_1960",
        f"area={schema_default(configured_form, const.CONF_HEATED_AREA)!r} "
        f"era={schema_default(configured_form, const.CONF_BUILDING_ERA)!r}",
    )

    # Null control: opening Configure and looking at the page writes nothing.
    # The questions are rendered, not answered, so the entry's whole stored
    # configuration must come back byte-identical.
    data_before = dict(entry.data)
    options_before = dict(entry.options)
    if quick:
        await quick(None)
    check(
        "opt_quick_setup", "happy",
        "null control: an entry that does not run Quick setup changes nothing",
        entry.options == options_before and entry.data == data_before,
        f"options={entry.options} data={sorted(entry.data)}",
    )

    # #1273, the nightly-ha red this branch shipped with: an UNTOUCHED
    # submit used to be treated as an answer, derive filled the questions'
    # shipped defaults, and a real entry was re-derived underneath the user
    # (two_zone_mode flipping off). The page must pre-fill the STORED answers
    # -- suggested, never defaulted, so voluptuous cannot refill a bare post
    # with the shipped defaults -- and a submit that answers nothing the page
    # did not already say writes NOTHING.
    qflow, qentry, _ = fresh_options()
    quick2 = getattr(qflow, "async_step_quick_setup", None)
    form2 = await quick2(None) if quick2 else {}
    schema2 = form2.get("data_schema") or vol.Schema({})
    question_markers = {
        str(getattr(marker, "schema", marker)): marker
        for marker, _value in schema2.schema.items()
        if str(getattr(marker, "schema", marker))
        in set(getattr(quick_setup, "FIELD_QUESTIONS", ()))
    }
    check(
        "opt_quick_setup", "happy",
        "the five questions suggest the stored answers and never default them "
        "(a default is refilled by voluptuous for a key a bare post left out)",
        question_markers
        and all(
            getattr(marker, "default", vol.UNDEFINED) is vol.UNDEFINED
            and (getattr(marker, "description", None) or {}).get("suggested_value")
            is not None
            for marker in question_markers.values()
        ),
        f"markers={ {k: (getattr(m, 'default', vol.UNDEFINED) is not vol.UNDEFINED, (getattr(m, 'description', None) or {}).get('suggested_value')) for k, m in question_markers.items()} }",
    )

    # An entry the quick path configured: the suggestions are its own answers
    # back, so an untouched submit re-derives the entry byte-identically --
    # and byte-identically here means NOTHING is written at all.
    configured, config_entry, config_hass = fresh_options(
        pre_options=dict(quick_setup.derive(dict(QUICK_SETUP_ANSWERS)))
    )
    configured_form = await getattr(configured, "async_step_quick_setup", lambda _u: {})(
        None
    )
    configured_form = configured_form if configured_form.get("data_schema") else {}
    # The five questions suggest the entry's own answers; the questionnaire
    # (already pinned above) defaults from the entry as everywhere else.
    _configured_markers = {
        str(getattr(m, "schema", m)): m
        for m, _v in (configured_form.get("data_schema").schema or {}).items()
    }
    check(
        "opt_quick_setup", "happy",
        "an entry the quick path configured is suggested its own answers back",
        all(
            (getattr(_configured_markers.get(question), "description", None) or {}).get(
                "suggested_value"
            )
            == QUICK_SETUP_ANSWERS[question]
            for question in getattr(quick_setup, "FIELD_QUESTIONS", ())
        ),
        f"suggestions={ {q: (getattr(_configured_markers.get(q), 'description', None) or {}).get('suggested_value') for q in getattr(quick_setup, 'FIELD_QUESTIONS', ())} }",
    )
    before = dict(config_entry.options)
    untouched_menu = await submit(
        configured, "quick_setup", _untouched_post(configured_form["data_schema"])
    )
    # "Writes nothing" is judged on the WRITE, not on the values: a
    # re-derive of a derive-shaped entry reproduces its values byte for
    # byte (features.py pins that round-trip), so value equality alone
    # cannot tell a no-op from a same-valued rewrite. No async_update_entry
    # at all is the contract.
    check(
        "opt_quick_setup", "happy",
        "an untouched submit writes nothing and returns to the menu",
        shows_menu(untouched_menu, "menu_overview_setup")
        and config_entry.options == before
        and not config_hass.config_entries.updated,
        f"options={sorted(config_entry.options)} "
        f"updated={len(config_hass.config_entries.updated)}",
    )
    # The close arm, judged on an entry that NEVER answered the questions:
    # the create-entry result's data is what the manager stores, so it must
    # come back with no options at all -- not with a derive nobody asked
    # for. (On a derive-shaped entry this arm is value-indistinguishable
    # from a rewrite, which is exactly why the plain entry judges it.)
    plain, plain_entry, _ = fresh_options()
    plain_form = await getattr(plain, "async_step_quick_setup", lambda _u: {})(None)
    plain_form = plain_form if plain_form.get("data_schema") else {}
    untouched_close = await submit(plain, "quick_setup", {
        **_untouched_post(plain_form["data_schema"]),
        const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE,
    })
    check(
        "opt_quick_setup", "happy",
        "the untouched close choice stores no options at all",
        untouched_close.get("type") == "create_entry"
        and untouched_close.get("data") == {}
        and plain_entry.options == {},
        f"{untouched_close.get('type')} data={sorted(untouched_close.get('data') or {})}",
    )
    # The nightly walk's own shape: a bare {after_save: close} post, the five
    # questions absent entirely (voluptuous refills defaults, not
    # suggestions), on the same never-answered entry -- a5's exact arm.
    bare = await submit(plain, "quick_setup", {const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
    check(
        "opt_quick_setup", "happy",
        "a bare close post -- no question keys at all -- writes nothing "
        "(nightly-ha a5's untouched walk)",
        bare.get("type") == "create_entry"
        and plain_entry.options == {}
        and shows(plain_form, "quick_setup"),
        f"{bare.get('type')} options={plain_entry.options}",
    )

    # Saving: the answers map through quick_setup.derive onto the entry's
    # EXISTING option keys -- never the transient question names, never the
    # setup data -- and the dialog returns to the menu it came from.
    derived = quick_setup.derive(dict(QUICK_SETUP_ANSWERS))
    saved = (
        await submit(flow, "quick_setup", dict(QUICK_SETUP_ANSWERS)) if quick else {}
    )
    check(
        "opt_quick_setup", "happy",
        "submitting writes quick_setup.derive's keys onto the entry's options "
        "and returns to the menu",
        shows_menu(saved, "menu_overview_setup")
        and hass.config_entries.updated
        and set(entry.options) <= set(derived) | set(options_before)
        and not any(
            field in entry.options
            for field in (
                quick_setup.FIELD_TWO_ZONE, quick_setup.FIELD_BUFFER_TANK,
                quick_setup.FIELD_DHW_TANK, quick_setup.FIELD_WOOD_FURNACE,
                quick_setup.FIELD_WOOD_BUFFER_TANK,
            )
        )
        and entry.data == data_before,
        f"options={sorted(entry.options)} data_unchanged={entry.data == data_before}",
    )
    # …and every key it wrote is a key derive returned, with derive's value:
    # the page maps answers, it never invents a setting of its own. The
    # initial path, given the same answers, must end up with the same physics
    # -- this page is the second caller of one mapping, not a second mapping.
    real2 = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    initial2 = fresh_flow()
    await submit_first_screen(initial2, FIRST_SCREEN)
    await submit(initial2, "quick_setup", dict(QUICK_SETUP_ANSWERS))
    config_flow.async_get_clientsession = real2
    written = {k: v for k, v in entry.options.items() if k in derived}
    check(
        "opt_quick_setup", "happy",
        "the Configure path derives what the initial path derives from the same answers",
        set(written) <= set(initial2._data)
        and all(initial2._data[k] == v for k, v in written.items())
        and written,
        f"options-only={sorted(set(written) - set(initial2._data))} "
        f"diverging={sorted(k for k, v in written.items() if initial2._data.get(k) != v)}",
    )

    # The close arm: the same page saves and closes in one submit (#100).
    flow, entry, hass_close = fresh_options()
    quick_close = getattr(flow, "async_step_quick_setup", None)
    closed = (
        await submit(
            flow, "quick_setup",
            {**QUICK_SETUP_ANSWERS, const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE},
        )
        if quick_close
        else {}
    )
    check(
        "opt_quick_setup", "happy",
        "the after-save close choice creates the entry result with the same keys",
        closed.get("type") == "create_entry"
        and not hass_close.config_entries.updated
        and set(closed.get("data", {})) <= set(derived)
        and const.CONF_AFTER_SAVE not in closed.get("data", {}),
        f"{closed.get('type')} data={sorted(closed.get('data') or {})}",
    )

    # The device pre-fill does NOT run from Configure: an existing entry's
    # entity slots are already answered, and the pre-fill stays one
    # deliberate click away on its own page on the first menu. The submit
    # returns to the menu, never to a device pick.
    check(
        "opt_quick_setup", "happy",
        "the Configure quick path ends at the menu, with no device pre-fill page",
        not shows(saved, "device_prefill") and not shows(saved, "modbus_prefill"),
        f"{saved.get('type')}/{saved.get('step_id')}",
    )


async def config_flow_device_prefill_offer():
    R.section("config: the pre-fill offered when a heat-pump device is added (#1067 POST1)")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    slug = _G7B_FIXTURE["device_name"].lower().replace(" ", "_")
    # What the fixture's own six resolved roles are worth on a fresh setup,
    # where none of these slots is filled yet: tests/features.py pins the
    # mapping, and the options walk above pins what the same device suggests
    # to a stored configuration.
    suggestions = {
        const.CONF_OUTDOOR_TEMP_ENTITY: f"sensor.{slug}_outdoor_ambient_temperature_t4",
        const.CONF_DHW_SETPOINT: 50.0,
        const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature",
        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: f"sensor.{slug}_outlet_water_temperature_t1",
        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: (
            f"sensor.{slug}_heat_exchanger_inlet_water_temperature_tin"),
        const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: f"switch.{slug}_night_mode_silent",
    }

    # Null control: the switch is off (nothing stores it) with a qualifying
    # device right there in the registry, and the wizard walks exactly as it
    # did before this group -- the finish-setup menu, no pre-fill page.
    flow = fresh_flow(_post1_hass())
    result = await submit_first_screen(flow, FIRST_SCREEN)
    check(
        "device_prefill", "happy",
        "null control: with the switch off the device pre-fill is never offered",
        offers_finish_setup(result) and not shows(result, "device_prefill"),
        f"{result.get('type')}/{result.get('step_id')}",
    )
    # …and the switch's own default is what makes that the shipped behaviour.
    check(
        "device_prefill", "happy",
        "the switch is stored, its default is off, and an install with no entry reads it as off",
        _post1_hass().config_entries.async_entries(const.DOMAIN) == []
        and const.DEFAULT_PREFILL_OFFER is False
        and config_flow._prefill_offer_stored(_post1_hass()) is False,
        f"default={const.DEFAULT_PREFILL_OFFER!r}",
    )

    # The switch on: the same walk is offered the page before it continues.
    flow = fresh_flow(_post1_hass({_POST1_SWITCH: True}))
    offered = await submit_first_screen(flow, FIRST_SCREEN)
    check(
        "device_prefill", "happy",
        "with the switch on the wizard offers the pre-fill, asking which device to read",
        shows(offered, "device_prefill")
        and rendered_keys(offered) == {config_flow._PREFILL_DEVICE}
        and (offered.get("description_placeholders") or {}).get("name_matched") == "–"
        and (offered.get("description_placeholders") or {}).get("matched_sources") == "–",
        f"{offered.get('type')}/{offered.get('step_id')} keys={sorted(rendered_keys(offered))} "
        f"placeholders={offered.get('description_placeholders')}",
    )

    # Declining: an empty pick writes nothing and the wizard continues.
    declined = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: None})
    check(
        "device_prefill", "happy",
        "an empty pick declines the offer: nothing is written and the wizard continues",
        offers_finish_setup(declined)
        and not set(flow._data) & set(suggestions)
        and flow._data == {**FIRST_SCREEN, **USER_SENSORS},
        f"{declined.get('step_id')} data={sorted(flow._data)}",
    )

    # The device route: the fixture's entities are suggested, and the G7b-3
    # disclaimer travels with them -- which roles came from a name, and which
    # source's table answered for the rest.
    flow = fresh_flow(_post1_hass({_POST1_SWITCH: True}))
    await submit_first_screen(flow, FIRST_SCREEN)
    preview = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: _G7B_DEVICE_ID})
    shown = {k: suggested_value(preview, k) for k in rendered_keys(preview)}
    notes = preview.get("description_placeholders") or {}
    check(
        "device_prefill", "happy",
        "the offered device's entities are suggested, with the disclaimer naming the source",
        shows(preview, "device_prefill")
        and shown == suggestions
        and notes.get("matched_sources") == "tuya_heat_pump"
        and notes.get("name_matched") == "–"
        and notes.get("found") == str(len(suggestions)),
        f"offered={shown} sources={notes.get('matched_sources')!r} "
        f"named={notes.get('name_matched')!r} found={notes.get('found')!r}",
    )
    # The page is the pre-fill page's own: the names it suggests through are
    # copied from the suggested keys' home pages, so it carries the same keys
    # the options page does for the same device.
    check(
        "device_prefill", "happy",
        "the offered page presents the same keys the options flow does for that device",
        set(shown) == set(suggestions),
        f"{sorted(shown)}",
    )
    # bb5336e8: the wizard's page posts no after-save choice, its navigation
    # being always finish_setup, so the second submit's ``self._data.update``
    # cannot store one. The schema is the null control on the rendered set:
    # it refuses the key outright, so a stale form posting it is refused
    # before the step runs.
    try:
        preview["data_schema"]({const.CONF_AFTER_SAVE: const.AFTER_SAVE_CLOSE})
        refused_after_save = False
    except vol.Invalid:
        refused_after_save = True
    check(
        "device_prefill", "happy",
        "the wizard's pre-fill page renders no after-save choice and its schema refuses one",
        const.CONF_AFTER_SAVE not in rendered_keys(preview) and refused_after_save,
        f"keys={sorted(rendered_keys(preview))} refused={refused_after_save}",
    )

    # What the user keeps lands in the entry's own setup data, and the wizard
    # continues to the menu it would have reached without the offer.
    kept = await submit(flow, "device_prefill", {
        const.CONF_DHW_SETPOINT: 50.0,
        const.CONF_DHW_TEMP_ENTITY: f"sensor.{slug}_dhw_tank_temperature",
    })
    check(
        "device_prefill", "happy",
        "submitting the page writes what was kept into the entry's data and continues the wizard",
        offers_finish_setup(kept)
        and flow._data[const.CONF_DHW_SETPOINT] == 50.0
        and flow._data[const.CONF_DHW_TEMP_ENTITY] == f"sensor.{slug}_dhw_tank_temperature"
        and const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY not in flow._data,
        f"{kept.get('step_id')} data={sorted(flow._data)}",
    )
    # …and the entry the wizard then creates carries them, which is the only
    # thing "written" means on a flow with no entry yet.
    created = await submit(flow, "finish_now", {})
    created = await submit(flow, "setup_overview", {})
    check(
        "device_prefill", "happy",
        "the entry the wizard creates carries what the offer filled",
        created.get("type") == "create_entry"
        and {**created.get("data", {}), **created.get("options", {})}.get(const.CONF_DHW_SETPOINT) == 50.0
        and {**created.get("data", {}), **created.get("options", {})}.get(const.CONF_DHW_TEMP_ENTITY)
        == f"sensor.{slug}_dhw_tank_temperature",
        f"{created.get('type')} data={sorted(created.get('data') or {})} options={sorted(created.get('options') or {})}",
    )

    # #1107: the wizard's own data is what the omission rules read, so a
    # suggestion equal to a setting's default is posted and dropped, and an
    # unchanged submit stores nothing of the pre-fill.
    flow = fresh_flow(_post1_hass({_POST1_SWITCH: True}))
    await submit_first_screen(flow, FIRST_SCREEN)
    await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: _G7B_DEVICE_ID})
    empty = await submit(flow, "device_prefill", {})
    check(
        "device_prefill", "happy",
        "…and a submit that kept nothing writes nothing at all",
        offers_finish_setup(empty)
        and flow._data == {**FIRST_SCREEN, **USER_SENSORS},
        f"data={sorted(flow._data)}",
    )

    # A suggested value the pages the keys live on would refuse is refused
    # here too, before anything is written. For instance, a pump whose own
    # hot water set-point leaves no deadband above the minimum in force is a
    # real reading (the fixture's register says 46 when the probe says so) and
    # an impossible configuration to store.
    hass = _post1_hass({_POST1_SWITCH: True})
    hass.states.set(f"number.{slug}_dhw_setpoint", FakeState("46"))
    flow = fresh_flow(hass)
    await submit_first_screen(flow, FIRST_SCREEN)
    tight = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: _G7B_DEVICE_ID})
    refused_pair = await submit(flow, "device_prefill", {const.CONF_DHW_SETPOINT: 46.0})
    check(
        "device_prefill", "error",
        "a set-point too close to the minimum in force is refused, and nothing is written",
        suggested_value(tight, const.CONF_DHW_SETPOINT) == 46.0
        and shows(refused_pair, "device_prefill")
        and refused_pair.get("errors") == {"base": "dhw_min_too_close"}
        and flow._data == {**FIRST_SCREEN, **USER_SENSORS},
        f"errors={refused_pair.get('errors')} data={sorted(flow._data)}",
    )
    await recover(flow, "device_prefill", {}, (("finish_now", {}), ("setup_overview", {})))

    # A device that fills too few roles is refused on the page rather than
    # opened empty -- the offer is a prompt, not an empty form.
    hass = _post1_hass({_POST1_SWITCH: True})
    _post1_seed_nothing(hass)
    flow = fresh_flow(hass)
    await submit_first_screen(flow, FIRST_SCREEN)
    refused = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: "dev_nothing"})
    check(
        "device_prefill", "error",
        "a device that fills too few roles is refused rather than opened empty",
        shows(refused, "device_prefill")
        and refused.get("errors") == {"base": "prefill_device_unreadable"}
        and (refused.get("description_placeholders") or {}).get("name_matched") == "–"
        and flow._data == {**FIRST_SCREEN, **USER_SENSORS},
        f"errors={refused.get('errors')} data={sorted(flow._data)}",
    )
    await recover(flow, "device_prefill", {}, (("finish_now", {}), ("setup_overview", {})))
    # …and an install whose devices all resolve nothing is never offered the
    # page in the first place, whatever it has in the registry.
    hass = FakeHass(states={})
    _post1_seed_nothing(hass)
    hass.config_entries.entries.append(FakeEntry(data={}, options={_POST1_SWITCH: True}))
    flow = fresh_flow(hass)
    silent = await submit_first_screen(flow, FIRST_SCREEN)
    check(
        "device_prefill", "happy",
        "an install with no qualifying device is offered nothing, switch or no switch",
        offers_finish_setup(silent) and not shows(silent, "device_prefill"),
        f"{silent.get('type')}/{silent.get('step_id')}",
    )

    # The switch's home is the pre-fill page, and turning it on there is what
    # makes the offer fire: the options flow stores it, the wizard reads it.
    flow, entry, hass = _g7_flow()
    _g7b_seed(hass)
    await flow.async_step_modbus_prefill(None)
    turned_on = await submit(flow, "modbus_prefill", {
        const.CONF_MODBUS_PREFILL_PREFIX: "hp",
        config_flow._PREFILL_DEVICE: None,
        _POST1_SWITCH: True,
    })
    check(
        "opt_modbus_prefill", "happy",
        "the pre-fill page offers the switch, and turning it on stores it",
        shows_menu(turned_on, "menu_overview_setup")
        and entry.options == {_POST1_SWITCH: True}
        and config_flow._prefill_offer_stored(hass) is True,
        f"options={entry.options}",
    )
    flow, entry, hass = _g7_flow()
    _g7b_seed(hass)
    await flow.async_step_modbus_prefill(None)
    untouched = await submit(flow, "modbus_prefill", {
        const.CONF_MODBUS_PREFILL_PREFIX: "hp",
        config_flow._PREFILL_DEVICE: None,
        _POST1_SWITCH: False,
    })
    check(
        "opt_modbus_prefill", "error",
        "#1107: an untouched switch at its default is not stored by the pre-fill page",
        untouched.get("errors") == {"base": "prefill_nothing_suggested"}
        and entry.options == {}
        and config_flow._prefill_offer_stored(hass) is False,
        f"options={entry.options}",
    )
    config_flow.async_get_clientsession = real


async def prefill_source_without_a_suggestion():
    """D4-s2-02: the pre-fill page refuses a source that suggests nothing, in
    each way that happens, and the offer switch on the same form is not lost."""
    R.section("options: a pre-fill source with nothing to suggest is refused (D4-s2-02)")
    step, prefix_key = "modbus_prefill", const.CONF_MODBUS_PREFILL_PREFIX
    device = config_flow._PREFILL_DEVICE
    # The package is there and every value it holds is already set here.
    flow, _entry, _hass = _g7_flow(_g7_states())
    offered = await submit(flow, step, {prefix_key: "hp"})
    settled = {key: suggested_value(offered, key) for key in rendered_keys(offered)}
    cases = {
        "nothing under the prefix": ({}, {}, {prefix_key: "wp"}, "prefill_nothing_suggested"),
        "every value already set": (_g7_states(), settled, {prefix_key: "hp"}, "prefill_nothing_suggested"),
        "a device that cannot be read": ({}, {}, {device: "dev_unknown"}, "prefill_device_unreadable"),
        "a typed prefix beside a changed switch": (
            {}, {}, {prefix_key: "wp", _POST1_SWITCH: True}, "prefill_nothing_suggested"),
        "a device beside a changed switch": (
            {}, {}, {device: "dev_unknown", _POST1_SWITCH: True}, "prefill_device_unreadable"),
    }
    for name, (states, options, answers, error) in cases.items():
        flow, entry, _hass = _g7_flow(states, options)
        refused = await submit(flow, step, answers)
        check(
            f"opt_{step}", "error", f"{name}: refused on the first form, the switch kept as posted",
            shows(refused, step) and refused.get("errors") == {"base": error}
            and device in rendered_keys(refused)
            and schema_default(refused, _POST1_SWITCH) is answers.get(_POST1_SWITCH, False)
            and entry.options == options,
            f"errors={refused.get('errors')} keys={rendered_keys(refused)} options={entry.options}",
        )
    # Null control: the same page with something to suggest opens the preview.
    check(
        f"opt_{step}", "happy", "null control: a source with suggestions opens their preview, no error",
        not offered.get("errors") and device not in rendered_keys(offered) and len(settled) == 7,
        f"errors={offered.get('errors')} offered={settled}",
    )
    # The switch alone is a save, whichever way it is turned.
    for before, after in ((False, True), (True, False)):
        flow, entry, _hass = _g7_flow({}, {_POST1_SWITCH: before})
        saved = await submit(flow, step, {prefix_key: "hp", _POST1_SWITCH: after, **SAVE_CLOSE})
        check(
            f"opt_{step}", "happy", f"the switch alone, turned to {after}, is stored",
            saved.get("type") == "create_entry" and saved.get("data") == {_POST1_SWITCH: after},
            f"{saved.get('type')} {saved.get('data')}",
        )


async def device_prefill_windows_switch_hot_water_on():
    """D17-s2-02: a hot water window kept in the wizard's device pre-fill plans
    hot water, as the same field on the options page does (#4433)."""
    R.section("config: a kept hot water window switches the planning on (D17-s2-02)")
    windows = {const.CONF_DHW_WINDOWS: "05:30-07:00"}
    default = {const.CONF_DHW_WINDOWS: const.DEFAULT_DHW_WINDOWS}
    other = {const.CONF_DHW_SETPOINT: 50.0}
    off = {const.CONF_DHW_ENABLED: False}
    got = {}
    for name, data, kept in (
        ("off, a window kept", off, windows),
        ("off, the default window kept", off, default),
        ("off, the window already answered kept", {**off, **windows}, windows),
        ("off, only a set-point kept", off, other),
        ("never answered, a window kept", {}, windows),
    ):
        flow = fresh_flow(_post1_hass())
        flow._data = {**FIRST_SCREEN, **data}
        flow._device_prefill = ((*kept,), {})
        await submit(flow, "device_prefill", dict(kept))
        got[name] = (flow._data.get(const.CONF_DHW_ENABLED), config_flow.dhw_enabled_from_config(flow._data))
    check(
        "device_prefill", "happy",
        "a kept window switches hot water on; null controls, a set-point alone leaves it off and an unanswered "
        "install stores no flag",
        got == {
            "off, a window kept": (True, True),
            "off, the default window kept": (True, True),
            "off, the window already answered kept": (True, True),
            "off, only a set-point kept": (False, False),
            "never answered, a window kept": (None, True),
        },
        f"{got}",
    )


async def quick_setup_tank_answers_are_kept():
    """D17-s1-04: a tank answer that differs from the entry's is stored either
    way, and one that does not leaves a refined volume alone."""
    R.section("quick setup: a changed tank answer is stored (D17-s1-04)")
    qs = config_flow.quick_setup
    buffer, wood = const.CONF_BUFFER_TANK_VOLUME, const.CONF_WOOD_TANK_VOLUME
    top, bottom = const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY
    cases = {
        "wood tank yes, no probe": ({}, {qs.FIELD_WOOD_BUFFER_TANK: True}, {wood: 500.0}),
        "wood tank no": ({wood: 750.0, top: "sensor.t", bottom: "sensor.b"}, {qs.FIELD_WOOD_BUFFER_TANK: False},
                         {wood: None, top: None, bottom: None}),
        "wood tank no, a probe alone": ({top: "sensor.t"}, {qs.FIELD_WOOD_BUFFER_TANK: False}, {top: None}),
        "wood tank yes again": ({wood: None}, {qs.FIELD_WOOD_BUFFER_TANK: True}, {wood: 500.0}),
        "buffer no": ({buffer: 750.0}, {qs.FIELD_BUFFER_TANK: False}, {buffer: const.DEFAULT_BUFFER_TANK_VOLUME}),
        "buffer yes": ({buffer: 35.0}, {qs.FIELD_BUFFER_TANK: True}, {buffer: 500.0}),
        "null control, another answer": (
            {buffer: 750.0, wood: 900.0}, {const.CONF_HEATED_AREA: 190.0}, {}),
        "null control, a small buffer kept": ({buffer: 50.0}, {const.CONF_HEATED_AREA: 190.0}, {}),
    }
    tanks = (buffer, wood, top, bottom)
    for name, (stored, answer, moved) in cases.items():
        for close in (const.AFTER_SAVE_CLOSE, const.AFTER_SAVE_MENU):
            flow, entry, _hass = fresh_options(pre_options=dict(stored))
            saved = await submit(flow, "quick_setup", {**answer, const.CONF_AFTER_SAVE: close})
            now = saved.get("data") if close == const.AFTER_SAVE_CLOSE else entry.options
            field, said = next(iter(answer.items()))
            check(
                "opt_quick_setup", "happy", f"{name}, {close}: stored, and read back as answered",
                {k: now.get(k) for k in tanks} == {**dict.fromkeys(tanks), **stored, **moved}
                and (field not in qs.FIELD_QUESTIONS or qs.suggested_answers(now)[field] is said),
                f"{ {k: now.get(k) for k in tanks} }",
            )
    # The cleared volume is a page's absent one: the building page still
    # renders its default, saves, and records no tank for it.
    flow, entry, _hass = fresh_options(pre_options={const.CONF_WOOD_FURNACE_ENABLED: True, wood: None})
    page = await flow.async_step_building(None)
    shown = schema_default(page, wood)
    page["data_schema"]({})
    await submit(flow, "building", {"wood": {const.CONF_WOOD_FURNACE_ENABLED: True, wood: shown}})
    check(
        "opt_building", "happy", "a cleared wood tank volume shows the default, and an untouched page keeps it cleared",
        shown == const.DEFAULT_WOOD_TANK_VOLUME and entry.options.get(wood) is None,
        f"shown={shown!r} options={entry.options}",
    )
    # The wizard asks twice when the user goes back: the second answer holds.
    flow = fresh_flow()
    await submit(flow, "quick_setup", {qs.FIELD_BUFFER_TANK: True, qs.FIELD_WOOD_BUFFER_TANK: True})
    first = (flow._data.get(buffer), flow._data.get(wood))
    await submit(flow, "quick_setup", {qs.FIELD_BUFFER_TANK: False, qs.FIELD_WOOD_BUFFER_TANK: False})
    check(
        "quick_setup", "happy", "the wizard's second answer replaces its first",
        first == (500.0, 500.0)
        and (flow._data.get(buffer), flow._data.get(wood)) == (const.DEFAULT_BUFFER_TANK_VOLUME, None),
        f"first={first} then={(flow._data.get(buffer), flow._data.get(wood))}",
    )


def _picker_keys():
    """Every option field a user fills by picking an entity."""
    from homeassistant.helpers import selector as sel

    return {r.key for r in config_flow._OPTION_FIELDS + config_flow._SETUP_FIELDS
            if isinstance(r.widget, (sel.EntitySelector, config_flow._EntityByHass))}


#: What judges each picked entity. A price that cannot be read makes the cycle
#: fall back, so each of the four is read before it is stored, whether or not
#: the input monitor names it afterwards. #4463's claim is these four.
_READ_BEFORE_SAVED = {
    const.CONF_PRICE_ENTITY, const.CONF_GRID_FEE_ENTITY, const.CONF_PV_EXPORT_PRICE_ENTITY, const.CONF_SCENARIO_ENTITY,
}
_NOT_A_PRICE = {
    const.CONF_WEATHER_ENTITY: "a down forecast is held and named by weather_forecast_available, stale hours and a warning",
    **dict.fromkeys((
        const.CONF_HEAT_PUMP_SWITCH_ENTITY, const.CONF_SPACE_SETPOINT_ENTITY, const.CONF_DHW_SETPOINT_ENTITY,
        const.CONF_DHW_DISINFECTION_SWITCH_ENTITY, const.CONF_VVC_PUMP_ENTITY, "space_circulation_pump_entity",
        const.CONF_MIXING_VALVE_WRITE_ENTITY, const.CONF_HEAT_CURVE_DISPLACE_ENTITY,
    ), "a written entity"),
    **dict.fromkeys((
        "away_presence_entity", "holiday_calendar_entity", const.CONF_COMPRESSOR_FREQ_SENSOR, "space_hysteresis_entity",
        "dhw_hysteresis_entity", "heat_pump_fault_text_entities", "mixing_valve_target_entity",
        const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, "room_source_a_flag_entity", "room_source_b_flag_entity",
        const.CONF_UPPER_FAN_ENTITY, const.CONF_LOWER_FAN_ENTITY,
        "room_temperature_entities", const.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, const.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
    ), "an observed value that is no price"),
}


async def every_price_source_is_read_before_it_is_saved():
    """#4463: a price entity the cycle could not read is refused on every page
    that takes one, and one already in force does not block its page."""
    R.section("every price source a flow accepts is read before it is stored (#4463)")
    monitored = set(const.INPUT_MAX_AGE_MINUTES)  # InputReader reads these; input_problem names one that fails
    unjudged = _picker_keys() - monitored
    check(
        "_sources", "happy",
        "every picked entity is monitored each cycle, read before it is stored, or named as no price",
        unjudged - _READ_BEFORE_SAVED == _NOT_A_PRICE.keys() and _READ_BEFORE_SAVED <= _picker_keys(),
        f"unnamed={sorted(unjudged - _READ_BEFORE_SAVED - _NOT_A_PRICE.keys())} "
        f"monitored now={sorted(_NOT_A_PRICE.keys() - unjudged)}",
    )
    series = {"today": [{"start": "2026-12-01T00:00:00+00:00", "value": 1.0}], "unit_of_measurement": "SEK/kWh"}
    number = {"unit_of_measurement": "SEK/kWh"}
    pages = {
        const.CONF_PRICE_ENTITY: ("entities", {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY}, series),
        const.CONF_GRID_FEE_ENTITY: ("grid_fees", {const.CONF_GRID_FEE_MODE: "entity"}, number),
        const.CONF_PV_EXPORT_PRICE_ENTITY: ("solar_pv", {const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0}, number),
        const.CONF_SCENARIO_ENTITY: ("scenario_savings", {
            const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE,
            const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_ENTITY, const.CONF_SCENARIO_CURRENCY_FACTOR: 1.0}, series),
    }
    states = {"missing": None, "unavailable": FakeState("unavailable"), "text": FakeState("n/a", attributes={"friendly_name": "x"})}
    check("_sources", "happy", "every source read before it is stored is driven below",
          pages.keys() == _READ_BEFORE_SAVED, f"{sorted(pages)}")
    for key, (page, rest, attributes) in pages.items():
        def dialog(state, options=None):
            flow, _entry, hass = fresh_options(pre_options=dict(options or {}))
            if state is not None:
                hass.states.set("sensor.chosen", state)
            return flow, hass

        for name, state in states.items():
            flow, hass = dialog(state)
            refused = await submit(flow, page, {**rest, key: "sensor.chosen", **SAVE_CLOSE})
            check(
                f"opt_{page}", "error", f"{key}, {name}: refused on its field",
                (refused.get("errors") or {}).get(key) in ("price_entity_empty", "price_entity_no_series"),
                f"{refused.get('type')} errors={refused.get('errors')}",
            )
            hass.states.set("sensor.chosen", FakeState("1.0", attributes=dict(attributes)))
            await recover(flow, page, {**rest, key: "sensor.chosen", **SAVE_CLOSE})
        flow, _hass = dialog(None, {**rest, key: "sensor.chosen"})
        kept = await submit(flow, page, {**rest, key: "sensor.chosen", **SAVE_CLOSE})
        check(
            f"opt_{page}", "happy", f"{key}: one already in force that is down does not block its page",
            kept.get("type") == "create_entry", f"{kept.get('type')} errors={kept.get('errors')}",
        )
    # Stored while nothing read it: the save that starts reading it is the one that reads it first.
    for key, off in ((const.CONF_GRID_FEE_ENTITY, {const.CONF_GRID_FEE_MODE: "none"}),
                     (const.CONF_PV_EXPORT_PRICE_ENTITY, {const.CONF_PV_ENABLED: False}),
                     (const.CONF_SCENARIO_ENTITY, {const.CONF_SCENARIO_SAVINGS_ENABLED: False})):
        page, rest, attributes = pages[key]
        flow, _entry, hass = fresh_options(pre_options={**off, key: "sensor.chosen"})
        result = await submit(flow, page, {**rest, key: "sensor.chosen", **SAVE_CLOSE})
        check(
            f"opt_{page}", "error", f"{key}: a stored entity is read by the save that puts it to use",
            (result.get("errors") or {}).get(key) == "price_entity_empty", f"errors={result.get('errors')}",
        )
        hass.states.set("sensor.chosen", FakeState("1.0", attributes=dict(attributes)))
        await recover(flow, page, {**rest, key: "sensor.chosen", **SAVE_CLOSE})
    flow = fresh_flow()
    flow._data = dict(FIRST_SCREEN)
    rest = pages[const.CONF_SCENARIO_ENTITY][1]
    refused = await submit(flow, "scenario_savings", {**rest, const.CONF_SCENARIO_ENTITY: "sensor.chosen"})
    check(
        "scenario_savings", "error", "the setup wizard's scenario entity is read too",
        (refused.get("errors") or {}) == {const.CONF_SCENARIO_ENTITY: "price_entity_empty"}, f"{refused.get('errors')}",
    )
    flow.hass.states.set("sensor.chosen", FakeState("1.0", attributes=dict(series)))
    await recover(flow, "scenario_savings", {**rest, const.CONF_SCENARIO_ENTITY: "sensor.chosen"}, USER_FINISH)


async def frequency_control_on_an_on_off_compressor_is_refused():
    """D12-s3-05: either page that completes the pair refuses it."""
    R.section("options: frequency control needs a compressor that modulates (D12-s3-05)")
    mode, modulation = const.CONF_FREQ_CONTROL_MODE, const.CONF_COMPRESSOR_MODULATION
    number = {const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz"}
    control, on_off = {mode: "control"}, {modulation: const.COMPRESSOR_MODULATION_ON_OFF}
    modulating = {modulation: const.COMPRESSOR_MODULATION_MODULATING}
    needs = "freq_control_needs_modulating"
    for page, stored, answer, errors in (
        ("entities_metering", on_off, {**number, **control}, {mode: needs}),
        ("entities_metering", {const.CONF_CLAMP_PLANNED_LEVELS: True}, {**number, **control}, {mode: needs}),
        ("entities_metering", on_off, control, {mode: "freq_control_needs_number"}),
        ("entities_metering", on_off, {**number, mode: "observe"}, {}),
        ("entities_metering", modulating, {**number, **control}, {}),
        ("entities_metering", {}, {**number, **control}, {}),
        ("thermal_model", {**number, **control}, on_off, {"base": needs}),
        ("thermal_model", {**number, **control}, modulating, {}),
        ("thermal_model", {**number, mode: "observe"}, on_off, {}),
        # Stored by an earlier release: it observes, and blocks no other edit here.
        ("thermal_model", {**number, **control, **on_off}, on_off, {}),
    ):
        flow, _entry, _hass = fresh_options(pre_options=dict(stored))
        result = await submit(flow, page, {**answer, **SAVE_CLOSE})
        check(
            f"opt_{page}", "error" if errors else "happy",
            f"{answer} over {stored}: {'refused' if errors else 'saved'}",
            (result.get("errors") or {}).items() >= errors.items()
            and (result.get("type") == "create_entry") is not bool(errors),
            f"{result.get('type')} errors={result.get('errors')}",
        )
        if errors:
            await recover(flow, page, {**answer, mode: "observe", **SAVE_CLOSE} if page == "entities_metering"
                          else {**modulating, **SAVE_CLOSE})


async def refused_fields_are_named():
    """D4-s2-04: an error about a number names its field and declared range."""
    R.section("errors: a refused number names its field and range (D4-s2-04)")
    si = config_flow.settings_index
    label = {
        "component.heatpump_optimizer.options.step.thermal_model.data.heat_pump_max_power": "Max power",
    }
    real = si.async_get_cached_translations
    asked = []

    def cached(_hass, language, category, integration=None):
        asked.append((language, category, integration))
        return label

    si.async_get_cached_translations = cached
    try:
        flow, _entry, hass = fresh_options(pre_options={const.CONF_HEAT_PUMP_MAX_POWER: 990.0})
        form = await flow.async_step_thermal_model(None)
    finally:
        si.async_get_cached_translations = real
    low, high = setting_ranges.option_range(const.CONF_HEAT_PUMP_MAX_POWER)
    named = (form.get("description_placeholders") or {}).get("refused_fields")
    check(
        "opt_thermal_model", "error", "a stored value out of range is named by label and by the range declared, not widened",
        form.get("errors") == {const.CONF_HEAT_PUMP_MAX_POWER: "stored_value_out_of_range"}
        and named == f"Max power ({low:g} – {high:g} kW)"
        and (hass.config.language, "options", "heatpump_optimizer") in asked,
        f"errors={form.get('errors')} named={named!r} asked={asked[:1]}",
    )
    await recover(flow, "thermal_model", {const.CONF_HEAT_PUMP_MAX_POWER: 6.0, **SAVE_CLOSE})
    flow, _entry, _hass = fresh_options()
    form = await flow.async_step_thermal_model(None)
    check(
        "opt_thermal_model", "happy", "null control: a page that refuses nothing carries no placeholder for it",
        "refused_fields" not in (form.get("description_placeholders") or {}) and not form.get("errors"),
        f"{form.get('description_placeholders')}",
    )
    scenario = {
        const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE,
        const.CONF_SCENARIO_TEMPLATE: const.SCENARIO_TEMPLATE_FLAT, const.CONF_SCENARIO_FLAT_PRICE: float("nan"),
    }
    for name, flow in (("options", fresh_options()[0]), ("config", fresh_flow())):
        form = await submit(flow, "scenario_savings", dict(scenario))
        named = (form.get("description_placeholders") or {}).get("refused_fields") or ""
        check(
            "opt_scenario_savings" if name == "options" else "scenario_savings", "error",
            f"{name}: a refused scenario number is named, its key where no label is loaded, beside the page's currency",
            form.get("errors", {}).get(const.CONF_SCENARIO_FLAT_PRICE) == "scenario_invalid_number"
            and named.startswith(const.CONF_SCENARIO_FLAT_PRICE + " (")
            and "currency" in form["description_placeholders"],
            f"errors={form.get('errors')} named={named!r}",
        )
        flow.__dict__.setdefault("_data", {}).update(FIRST_SCREEN if name == "config" else {})
        await recover(flow, "scenario_savings", {
            **scenario, const.CONF_SCENARIO_FLAT_PRICE: 1.5, **(SAVE_CLOSE if name == "options" else {}),
        }, USER_FINISH if name == "config" else ())
    check(
        "opt_thermal_model", "happy", "a range is written as both ends, one end, options, or not at all",
        [si.named_range("A", 0.5, 20.0, "kW"), si.named_range("A", low=0.0), si.named_range("A", high=3.0, unit="h"),
         si.named_range("A", options=("x", "y")), si.named_range("A")]
        == ["A (0.5 – 20 kW)", "A (≥ 0)", "A (≤ 3 h)", "A (x, y)", "A"],
        "",
    )
    texts = {}
    for path in ("strings.json", *(f"translations/{lang}.json" for lang in ("en", *TRANSLATED_LANGS))):
        doc = json.loads((pathlib.Path(config_flow.__file__).parent / path).read_text(encoding="utf-8"))
        texts[path] = [key for flow_type in ("config", "options") for key in (
            "stored_value_out_of_range", "scenario_invalid_number")
            if key in doc[flow_type]["error"] and "{refused_fields}" not in doc[flow_type]["error"][key]]
    check("_translations", "happy", "every catalogue's two errors read the placeholder", not any(texts.values()), f"{texts}")


async def device_prefill_preview_texts():
    """#1262: the preview page's own labels, and friendly entity names.

    The preview renders six suggested fields plus the after-save choice, and
    its strings live under ``config.step.device_prefill`` -- which translated
    only the device pick, so the frontend fell back to the raw keys. And the
    page's account of what it read named entities by their raw ids. Both are
    checked the way the frontend resolves them, in every shipped catalogue.
    """
    R.section("config: the pre-fill preview's labels and entity names (#1262)")
    root = pathlib.Path(__file__).resolve().parent.parent / "custom_components" / "heatpump_optimizer"
    catalogues = {
        name: json.loads((root / rel).read_text())
        for name, rel in (
            ("strings.json", "strings.json"),
            ("en.json", "translations/en.json"),
            *((f"{l}.json", f"translations/{l}.json") for l in TRANSLATED_LANGS),
        )
    }

    # (a) The label walk: every key the preview renders has a label where the
    # frontend looks -- config.step.device_prefill.data, the config flow's own
    # path, not the options page the six keys' labels live under.
    hass = _post1_hass({_POST1_SWITCH: True})
    flow = fresh_flow(hass)
    await submit_first_screen(flow, FIRST_SCREEN)
    preview = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: _G7B_DEVICE_ID})
    preview_keys = [
        str(getattr(marker, "schema", marker))
        for marker, _value in (preview.get("data_schema").schema or {}).items()
    ]
    for name, catalog in catalogues.items():
        data = catalog["config"]["step"]["device_prefill"].get("data", {})
        raw = [key for key in preview_keys if (data.get(key) or key) == key]
        check(
            "device_prefill", "happy",
            f"every previewed field has a label where the frontend looks, in {name}",
            not raw and len(preview_keys) >= 6,
            f"{len(raw)} of {len(preview_keys)} render the raw key: {raw}",
        )
        # The labels are copies: the options pre-fill page translates the same
        # keys for the same device, and one setting may not be named two ways.
        copies = {
            key: (data.get(key), catalog["options"]["step"]["modbus_prefill"]["data"].get(key))
            for key in preview_keys
        }
        check(
            "device_prefill", "happy",
            f"and each preview label is a copy of the options pre-fill page's, in {name}",
            all(have == mine for have, mine in copies.values()),
            f"diverging={sorted(k for k, (h, m) in copies.items() if h != m)}",
        )

    # (b) Friendly names: a device no source table knows is read by entity
    # name, and the page's account of those roles names the entity the way the
    # rest of Home Assistant does. It uses the state's friendly_name when
    # the state carries one, else the registry record's original name.
    hass = _post1_hass({_POST1_SWITCH: True})
    _g7b_seed(hass, platform="untabled_brand")
    slug = _G7B_FIXTURE["device_name"].lower().replace(" ", "_")
    hass.states.set(
        f"sensor.{slug}_dhw_tank_temperature",
        FakeState("48.0", attributes={"friendly_name": "Varmvatten lagret"}),
    )
    flow = fresh_flow(hass)
    await submit_first_screen(flow, FIRST_SCREEN)
    preview = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: _G7B_DEVICE_ID})
    notes = preview.get("description_placeholders") or {}
    check(
        "device_prefill", "happy",
        "a name-matched role is named by its friendly name, the state's "
        "friendly_name winning over the registry's original name",
        shows(preview, "device_prefill")
        and notes.get("matched_sources") == "–"
        and f"dhw_temp_entity -> Varmvatten lagret (sensor.{slug}_dhw_tank_temperature)"
        in (notes.get("name_matched") or ""),
        f"named={notes.get('name_matched')!r}",
    )
    check(
        "device_prefill", "happy",
        "and an entity with no friendly_name in its state is named by its "
        "registry original_name",
        f"outdoor_temp_entity -> Outdoor Ambient Temperature (T4) "
        f"(sensor.{slug}_outdoor_ambient_temperature_t4)"
        in (notes.get("name_matched") or ""),
        f"named={notes.get('name_matched')!r}",
    )

    # Null control: a device whose entities carry no name anywhere (no state
    # friendly_name, no registry original_name) still resolves by the words
    # of its entity ids. The page then degrades to the bare id rather than
    # dropping the role it read.
    hass = _post1_hass({_POST1_SWITCH: True})
    from homeassistant.helpers import device_registry as _dr2
    from homeassistant.helpers import entity_registry as _er2
    _dr2.async_get(hass).add("dev_plain", name="Plain Pump")
    for eid in (
        "sensor.plain_outdoor_temperature",
        "sensor.plain_hot_water_tank_temperature",
        "sensor.plain_outlet_water_temperature",
    ):
        # original_device_class and unit only: the matcher's hard filter
        # needs the type, while the page's display names -- state
        # friendly_name and registry original_name -- are exactly what this
        # arm leaves out, so the roles resolve on their entity-id words.
        _er2.async_get(hass).add(
            eid, unique_id=eid, device_id="dev_plain", platform="brand_x",
            original_device_class="temperature", unit_of_measurement="°C",
        )
        hass.states.set(eid, FakeState("21.0"))
    flow = fresh_flow(hass)
    await submit_first_screen(flow, FIRST_SCREEN)
    preview = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: "dev_plain"})
    plain = preview.get("description_placeholders") or {}
    named_pairs = [p.strip() for p in (plain.get("name_matched") or "").split(";")]
    check(
        "device_prefill", "happy",
        "null control: with no friendly names anywhere the page degrades to the bare entity id",
        shows(preview, "device_prefill")
        and len(named_pairs) >= 2
        and all(" -> " in p and "(" not in p for p in named_pairs)
        and any(p.endswith("sensor.plain_outdoor_temperature") for p in named_pairs),
        f"named={plain.get('name_matched')!r}",
    )


def _shipped_catalogues():
    """The shipped string catalogues, keyed as the harnesses name them."""
    root = pathlib.Path(__file__).resolve().parent.parent / "custom_components" / "heatpump_optimizer"
    return {
        name: json.loads((root / rel).read_text())
        for name, rel in (
            ("strings.json", "strings.json"),
            ("en.json", "translations/en.json"),
            *((f"{l}.json", f"translations/{l}.json") for l in TRANSLATED_LANGS),
        )
    }


def _form_defaults(result):
    """Every field's form default, the way the page would post it."""
    out = {}
    for marker, _value in (result.get("data_schema").schema or {}).items():
        try:
            out[str(getattr(marker, "schema", marker))] = marker.default()
        except Exception:
            pass
    return out


async def r9_f5_text_and_menu_findings():
    """The round-9 F5.2 findings, pinned where the frontend resolves them.

    D4-s2-01 -- the initial pre-fill page renders its nine fields and its
    three error codes as raw keys; the options twin of the same page ships
    all twelve texts (#1651 P6, arms F and E). D4-s2-05 -- a box-mode
    NumberSelector pins ``step`` to its increment, so a default or derived
    value off that increment is not selectable (#1679 N-step-grid).
    D4-s2-06 -- the two-zone thermal page computes the derivation-overwrite
    warning and passes it, but its description never shows it (#1644 P2).
    D4-s2-07 -- finishing "Quick setup (recommended)" lands on the menu that
    offers it again (#1685 N-menu). D10-s2-01 -- the climate entity offers
    presets no catalogue translates and no icon translation covers.
    """
    from heatpump_optimizer import device_prefill, modbus_prefill, name_match  # noqa: PLC0415

    catalogues = _shipped_catalogues()
    icons = json.loads(
        (
            pathlib.Path(__file__).resolve().parent.parent
            / "custom_components" / "heatpump_optimizer" / "icons.json"
        ).read_text()
    )

    # ------------------------------------------------------------------
    # D4-s2-01: the pre-fill page's own texts, in every catalogue (P6).
    # ------------------------------------------------------------------
    R.section("config: the pre-fill page's field texts and error texts (#1651 P6)")
    universe = (
        set(modbus_prefill._hot_water({}))
        | set(modbus_prefill._plant({}, {}))
        | (set(modbus_prefill._NAMED) - {"unit_capacity"})
    )
    # What setup can reach: it reads a device, and no source gives a device the
    # package's register roles, so those fields are the options page's alone (#4448).
    roles = {role for table, *_ in device_prefill._SOURCES.values() for role, _scale in table.values()}
    reachable = {
        field
        for role in roles | set(name_match.ROLE_FILTERS)
        for field in modbus_prefill.infer({role: ("sensor.x", "5", 1.0)}, {})
    }
    check("device_prefill", "happy", "setup's pre-fill reaches some of the options page's fields, not all (its own reach)",
          bool(reachable) and bool(universe - reachable), f"{sorted(reachable)}")
    error_codes = (
        "prefill_device_unreadable",
        "flow_target_needs_two_zone",
        "silent_mode_window_too_short",
        "silent_mode_under_floor",
    )
    for name, catalog in catalogues.items():
        config_step = catalog["config"]["step"]["device_prefill"]
        options_step = catalog["options"]["step"]["modbus_prefill"]
        missing_labels = sorted(k for k in reachable if not (config_step.get("data") or {}).get(k))
        check(
            "device_prefill", "happy",
            f"every field the pre-fill can render is labelled where the frontend looks, in {name}",
            not missing_labels,
            f"{len(missing_labels)} unlabelled: {missing_labels}",
        )
        missing_descs = sorted(
            k for k in reachable if not (config_step.get("data_description") or {}).get(k)
        )
        check(
            "device_prefill", "happy",
            f"and every field carries a description where the frontend looks, in {name}",
            not missing_descs,
            f"{len(missing_descs)} undescribed: {missing_descs}",
        )
        # The labels are copies: the options pre-fill page names the same
        # fields for the same device, and one setting may not be named two
        # ways. (Descriptions are the one deliberate divergence -- the device
        # route says "the heat pump's sensor" where the package route says
        # "the package's" -- so they are pinned for presence, not equality.)
        divergent = sorted(
            k for k in universe
            if k in (config_step.get("data") or {})
            and config_step["data"][k] != (options_step.get("data") or {}).get(k)
        )
        check(
            "device_prefill", "happy",
            f"and the labels are the reachable fields' alone, copies of the options pre-fill page's, in {name}",
            set(config_step.get("data") or {}) == {*reachable, config_flow._PREFILL_DEVICE} and not divergent,
            f"differs={sorted(set(config_step.get('data') or {}) ^ {*reachable, config_flow._PREFILL_DEVICE})}, divergent={divergent}",
        )
        # Null control: the same walk over the options twin, which ships the
        # nine texts, shows the walk goes green on a complete page.
        options_missing = sorted(
            k for k in universe if not (options_step.get("data") or {}).get(k)
        )
        check(
            "device_prefill", "happy",
            f"null control: the options twin of the same page passes the same walk, in {name}",
            not options_missing,
            f"{len(options_missing)} unlabelled: {options_missing}",
        )
        missing_errors = sorted(
            c for c in error_codes if c not in (catalog["config"].get("error") or {})
        )
        check(
            "device_prefill", "error",
            f"every error code the flow can raise is translated, in {name}",
            not missing_errors,
            f"{len(missing_errors)} untranslated: {missing_errors}",
        )

    # ------------------------------------------------------------------
    # D4-s2-05: a box-mode number field accepts any value (#1679).
    # ------------------------------------------------------------------
    R.section("config: a box-mode number field must accept any value (#1679)")
    box = config_flow._number(0.1, 60, 0.5)
    slider = config_flow._number(0.1, 60, 0.5, slider=True)
    check(
        "thermal", "happy",
        "a box-mode field's step is \"any\": every real value renders selectable",
        dict(box.config).get("step") == "any" and str(dict(box.config).get("mode")) == "box",
        repr(dict(box.config)),
    )
    check(
        "thermal", "happy",
        "and a slider keeps its increment as its step (the arm this check distinguishes)",
        dict(slider.config).get("step") == 0.5
        and str(dict(slider.config).get("mode")) == "slider",
        repr(dict(slider.config)),
    )
    flow = fresh_flow()
    await submit_first_screen(flow, FIRST_SCREEN)
    config_pages = (
        ("thermal", await flow.async_step_thermal(None)),
        ("zones", await flow.async_step_zones(None)),
    )
    options_flow, _entry, _hass = fresh_options()
    options_pages = (
        ("opt_thermal_model", await options_flow.async_step_thermal_model(None)),
        ("opt_thermal_model_zones", await options_flow.async_step_thermal_model_zones(None)),
    )
    for page, result in (*config_pages, *options_pages):
        off_grid = []
        for marker, _value in (result.get("data_schema").schema or {}).items():
            if isinstance(marker, selector.NumberSelector):
                cfg = dict(marker.config)
                if str(cfg.get("mode")) == "box" and cfg.get("step") != "any":
                    off_grid.append(f"{cfg.get('min')}..{cfg.get('max')} step {cfg.get('step')!r}")
        check(
            page, "happy",
            f"every box-mode number field on {page} renders any value selectable",
            not off_grid,
            f"{len(off_grid)} pinned to an increment: {off_grid}",
        )

    # ------------------------------------------------------------------
    # D4-s2-06: the two-zone page shows its derivation warning (#1644 P2).
    # ------------------------------------------------------------------
    R.section("options: the two-zone page shows the derivation-overwrite warning (#1644 P2)")
    zones_result = await options_flow.async_step_thermal_model_zones(None)
    for name, catalog in catalogues.items():
        zones_desc = (
            (catalog["options"]["step"].get("thermal_model_zones") or {}).get("description") or ""
        )
        model_desc = (
            (catalog["options"]["step"].get("thermal_model") or {}).get("description") or ""
        )
        check(
            "opt_thermal_model_zones", "happy",
            f"the zones description carries the warning its step computes, in {name}",
            "{preset_warning}" in zones_desc,
            repr(zones_desc[:140]),
        )
        # Null control: the page above it ships the placeholder already.
        check(
            "opt_thermal_model", "happy",
            "null control: the single-zone page above it ships the placeholder",
            "{preset_warning}" in model_desc,
            repr(model_desc[:140]),
        )
    check(
        "opt_thermal_model_zones", "happy",
        "the step hands the warning text to the frontend as a placeholder",
        "preset_warning" in (zones_result.get("description_placeholders") or {}),
        repr(sorted(zones_result.get("description_placeholders") or {})),
    )

    # ------------------------------------------------------------------
    # D4-s2-07: finishing quick setup lands on the menu that offers it
    # again (#1685 N-menu).
    # ------------------------------------------------------------------
    R.section("config: the finished quick path is not offered again (#1685)")
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    flow = fresh_flow()
    first = await submit_first_screen(flow, FIRST_SCREEN)
    check(
        "finish_setup", "happy",
        "null control: from the first menu the quick path is a path not yet taken",
        offers_finish_setup(first) and const.CONF_BUILDING_STRUCTURE not in flow._data,
        f"menu={list(first.get('menu_options') or {})} "
        f"structure={const.CONF_BUILDING_STRUCTURE in flow._data}",
    )
    flow2 = fresh_flow()
    await submit_first_screen(flow2, FIRST_SCREEN)
    expert_menu = await flow2.async_step_finish_setup(None)
    check(
        "finish_setup", "happy",
        "an expert start that never answered the questionnaire still sees the offer",
        offers_finish_setup(expert_menu),
        f"menu={list(expert_menu.get('menu_options') or {})}",
    )
    form = await flow.async_step_quick_setup(None)
    result = await submit(flow, "quick_setup", _form_defaults(form))
    if shows(result, "device_prefill"):
        result = await submit(flow, "device_prefill", {config_flow._PREFILL_DEVICE: None})
    check(
        "finish_setup", "happy",
        "walking the quick path to its end lands on a menu without it",
        shows_menu(result, "finish_setup")
        and "quick_setup" not in (result.get("menu_options") or {})
        and const.CONF_BUILDING_STRUCTURE in flow._data,
        f"menu={list(result.get('menu_options') or {})} "
        f"structure={const.CONF_BUILDING_STRUCTURE in flow._data}",
    )
    config_flow.async_get_clientsession = real

    # ------------------------------------------------------------------
    # D10-s2-01: the climate entity's own presets, named and iconned.
    # ------------------------------------------------------------------
    R.section("entity: the climate entity's own presets, translated and iconned")
    from heatpump_optimizer import climate  # noqa: PLC0415

    entity_cls = climate.HeatPumpOptimizerClimate
    tkey = getattr(entity_cls, "_attr_translation_key", None)
    offered = list(getattr(entity_cls, "_attr_preset_modes") or [])
    ha_standard = {"none", "eco", "away", "boost", "comfort", "home", "sleep", "activity"}
    own = sorted(p for p in offered if p not in ha_standard)
    check(
        "_climate", "happy",
        "the entity names itself where the frontend's catalogue looks",
        tkey == "heat_pump_optimizer",
        f"translation_key={tkey!r}",
    )
    check(
        "_climate", "happy",
        "its own presets are exactly auto and economy (the rest are Home Assistant's)",
        own == ["auto", "economy"],
        f"offered={offered}",
    )
    for name, catalog in catalogues.items():
        node = ((catalog.get("entity") or {}).get("climate") or {}).get(tkey or "") or {}
        states = ((node.get("state_attributes") or {}).get("preset_mode") or {}).get("state") or {}
        missing = sorted(p for p in own if p not in states)
        check(
            "_climate", "happy",
            f"both own presets have a display name where the frontend looks, in {name}",
            bool(node.get("name")) and not missing,
            f"name={node.get('name')!r} missing={missing}",
        )
    icon_node = ((icons.get("entity") or {}).get("climate") or {}).get(tkey or "") or {}
    icon_states = (
        (icon_node.get("state_attributes") or {}).get("preset_mode") or {}
    ).get("state") or {}
    missing_icons = sorted(
        p for p in own if not (icon_states.get(p) or "").startswith("mdi:")
    )
    check(
        "_climate", "happy",
        "and both own presets have an icon translation",
        not missing_icons,
        f"{len(missing_icons)} uniconned: {missing_icons}",
    )


# ---------------------------------------------------------------------------
# R10-CONFIGFLOW-PAGES arm C/C2 (ARCH2-s5-F1, #2238): one setting, one widget.
# Every setup-flow field whose key has an ``_OPTION_FIELDS`` row renders that
# row's widget OBJECT, so the two flows cannot offer two ranges for one setting.
# ---------------------------------------------------------------------------
#: The flow's steps that render no form when entered bare: two menus, and
#: ``reconfigure``, which needs a sourced entry and then hands its form to
#: ``user`` (covered there). Every other ``async_step_*`` is driven, so a new
#: step joins the census without being listed (reauth was once outside a list).
NON_FORM_SETUP_STEPS = frozenset({"building", "finish_setup", "reconfigure"})


def _schema_leaves(schema):
    """(marker, widget) for every field, a ``section()``'s fields included."""
    for marker, value in schema.schema.items():
        inner = getattr(value, "schema", None)
        if isinstance(inner, vol.Schema):
            yield from _schema_leaves(inner)
        else:
            yield marker, value


async def setup_widgets_are_the_registry_rows():
    """Each setup field with a registry row delivers that row's widget (``is``)."""
    R.section("setup flow: every field with an options row renders that row's widget")
    steps = sorted(
        name[len("async_step_"):]
        for name in dir(config_flow.HeatPumpOptimizerConfigFlow)
        if name.startswith("async_step_")
    )
    in_registry, twice, unrendered = 0, [], []
    registry = (*config_flow._OPTION_FIELDS, *getattr(config_flow, "_SETUP_FIELDS", ()))
    pickers, loose = set(), set()
    for step in steps:
        flow = config_flow.HeatPumpOptimizerConfigFlow()
        flow.hass = FakeHass()
        try:
            schema = (await getattr(flow, f"async_step_{step}")()).get("data_schema")
        except Exception as err:  # noqa: BLE001 -- a step that cannot render is reported
            schema = None
            if step not in NON_FORM_SETUP_STEPS:
                unrendered.append(f"{step}:{type(err).__name__}")
        if schema is None:
            if step not in NON_FORM_SETUP_STEPS and not any(
                u.startswith(f"{step}:") for u in unrendered
            ):
                unrendered.append(f"{step}:no form")
            continue
        for marker, widget in _schema_leaves(schema):
            key = str(marker)
            rows = [row for row in registry if row.key == key]
            if isinstance(widget, config_flow.selector.EntitySelector):
                (pickers if rows else loose).add(key)
            if not rows:
                continue
            in_registry += 1
            if not any(
                (
                    isinstance(row.widget, (config_flow._ByHass, config_flow._EntityByHass))
                    and type(widget) is type(built := row.widget.of(flow.hass, {}))
                    and getattr(widget, "config", None) == getattr(built, "config", None)
                )
                or widget is row.widget
                for row in rows
            ):
                twice.append(f"{step}:{key}")
    # The census asserts its own reach: a page that stopped rendering would
    # pass the identity check vacuously.
    check(
        "temperature",
        "happy",
        "the setup-widget census renders every step but the declared non-form ones",
        not unrendered and NON_FORM_SETUP_STEPS <= set(steps),
        f"unrendered={unrendered} steps={len(steps)}",
    )
    check(
        "temperature",
        "happy",
        "the setup-widget census reaches every registry-backed setup field",
        in_registry >= 66,
        f"registry-backed setup fields={in_registry}",
    )
    check(
        "temperature",
        "happy",
        "no setup field spells a second widget for a setting the options registry declares",
        not twice,
        f"{len(twice)} spelled twice: {twice[:12]}",
    )
    check(
        "user",
        "happy",
        "every entity picker the setup flow renders is a registry row's, the weather one a weather picker",
        not loose and const.CONF_WEATHER_ENTITY in pickers
        and [row.widget.config["filter"] for row in registry if row.key == const.CONF_WEATHER_ENTITY]
        == [[{"domain": ["weather"]}]],
        f"loose={sorted(loose)} pickers={len(pickers)}",
    )
    doubled = {r.key for r in getattr(config_flow, "_SETUP_FIELDS", ())} & {r.key for r in config_flow._OPTION_FIELDS}
    check(
        "user",
        "happy",
        "no key is both a setup-only field and an options field",
        not doubled,
        f"{sorted(doubled)}",
    )


# ---------------------------------------------------------------------------
# R10-CONFIGFLOW-PAGES (D7-s2-56, #2238): every validating options page runs
# ``_page``'s one sequence. A REJECTED submit re-renders over the cleaned
# submit, so a stored entity the user cleared shows empty -- not the stored
# entity the user was removing, which the next submit would silently keep.
# ---------------------------------------------------------------------------
#: page -> (stored config opening the page's ``when`` gates, the fields that
#: make the page refuse). No rejection here reaches the network.
PAGE_REJECTIONS = {
    "entities": (
        {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_PRICE_ENTITY: "sensor.price"},
        {},
    ),
    "entities_metering": ({}, {const.CONF_FREQ_CONTROL_MODE: FREQ_MODE_CONTROL}),
    "comfort": ({}, {const.CONF_MIN_TEMP: 25.0, const.CONF_MAX_TEMP: 18.0}),
    "hot_water": ({const.CONF_DHW_ENABLED: True}, {const.CONF_DHW_WINDOWS: "nonsense"}),
    "hot_water_tank": ({}, {const.CONF_DHW_DISINFECTION_MODE: FREQ_MODE_CONTROL}),
    "building": (
        {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_HYBRID_SOURCE_ENABLED: True},
        {
            const.CONF_WOOD_FURNACE_ENABLED: True,
            const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow",
        },
    ),
    "grid": ({}, {const.CONF_PEAK_TARIFF_MONTHS: "13-14"}),
    "grid_connection": ({}, {const.CONF_SILENT_MODE_WINDOWS: "nonsense"}),
    "grid_fees": ({}, {const.CONF_GRID_FEE_RULES: "nonsense"}),
}
#: page -> the answers that clear that page's rejection above.
PAGE_FIXES = {
    "entities": {const.CONF_PRICE_ENTITY: "sensor.prices_ok"},
    "entities_metering": {const.CONF_FREQ_CONTROL_MODE: "observe"},
    "comfort": COMFORT_PAGE_ANSWERS,
    "hot_water": HOT_WATER_PAGE_ANSWERS,
    "hot_water_tank": {const.CONF_DHW_DISINFECTION_MODE: "observe"},
    "building": {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_HYBRID_SOURCE_ENABLED: False},
    "grid": GRID_PEAK_ANSWERS,
    "grid_connection": {const.CONF_SILENT_MODE_WINDOWS: ""},
    "grid_fees": GRID_FEES_ANSWERS,
}


def _page_stored_entities(step, base):
    """The page's ``_STORED`` rows with every ``when`` gate open, each given
    a distinct stored entity."""
    rows = [
        row
        for row in config_flow._page_rows(
            step, {**base, const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_HYBRID_SOURCE_ENABLED: True}
        )
        if row.default is config_flow.STORED
    ]
    return {row.key: _stored_seed(row, i) for i, row in enumerate(rows)}


def _stored_seed(row, tag):
    """A distinct stored value for a ``_STORED`` row: an entity id for a
    picker (a one-element list for a list slot), an in-range number for the
    one optional number (``space_setpoint_high_limit_c``), which clears the
    same way."""
    widget = (
        row.widget.of(FakeHass(), {})
        if isinstance(row.widget, (config_flow._ByHass, config_flow._EntityByHass))
        else row.widget
    )
    if isinstance(widget, selector.NumberSelector):
        return float(widget.config["min"]) + 1.0
    if isinstance(widget, selector.SelectSelector):
        first = widget.config["options"][0]
        return first["value"] if isinstance(first, dict) else first
    # A list slot (a selector taking several entities) stores a list: a
    # string seeded there is a value no save writes, and the page's own
    # cap check refuses every submit carrying it.
    if widget.config.get("multiple"):
        return [f"sensor.stored_{tag}"]
    return f"sensor.stored_{tag}"


async def options_rejected_page_rerenders_the_clear():
    """A rejected page shows a cleared stored entity as cleared (D7-s2-56)."""
    R.section("options: a rejected page re-renders what was cleared, not what was stored")
    total_rows = 0
    for step, (base, bad) in PAGE_REJECTIONS.items():
        stored = _page_stored_entities(step, base)
        total_rows += len(stored)
        flow = options_over(FakeEntry(data={**base, **stored}), price_hass())
        result = await submit(flow, step, bad)
        stale = sorted(k for k in stored if suggested_value(result, k) is not None)
        check(
            f"opt_{step}",
            "error",
            f"a rejected {step} submit re-renders each cleared stored entity empty",
            shows(result, step) and bool(result.get("errors")) and not stale,
            f"errors={result.get('errors')} rows={len(stored)} still_stored={stale}",
        )
        use_good_token()
        await recover(flow, step, {**PAGE_FIXES[step], **SAVE_CLOSE})
        # Null control: the same rejection with nothing cleared shows every
        # stored entity as stored, so the empty fields above are the clear's.
        flow = options_over(FakeEntry(data={**base, **stored}), price_hass())
        result = await submit(flow, step, {**stored, **bad})
        if result.get("type") == "form" and result.get("errors"):
            kept = sorted(k for k in stored if suggested_value(result, k) == stored[k])
            check(
                f"opt_{step}",
                "error",
                f"a rejected {step} submit that cleared nothing re-renders every stored entity",
                kept == sorted(stored),
                f"shown_stored={len(kept)}/{len(stored)}",
            )
            use_good_token()
            await recover(flow, step, {**stored, **PAGE_FIXES[step], **SAVE_CLOSE})
    # The census asserts its own reach: a page whose _STORED rows vanished
    # would pass the loop above vacuously.
    check(
        "opt_entities",
        "happy",
        "the rejected-page census reaches every stored entity row of the nine pages",
        total_rows >= 30,
        f"stored rows driven={total_rows}",
    )

    # A2: a rejected page keeps its description placeholders.
    hass = FakeHass()
    # A Tibber entry has no price entity: the figures are in the instance currency.
    from heatpump_optimizer.currency import resolve_currency

    currency = resolve_currency(hass)
    fee = {"currency": currency, "fee_bound": f"{config_flow.grid_fee.fee_bound(currency):g}"}
    for step, want in (
        ("grid", fee),
        ("grid_fees", fee),
        ("hot_water", config_flow._WINDOW_PLACEHOLDERS),
        ("grid_connection", config_flow._WINDOW_PLACEHOLDERS),
    ):
        base, bad = PAGE_REJECTIONS[step]
        flow = options_over(FakeEntry(data=dict(base)), FakeHass())
        result = await submit(flow, step, bad)
        combi = ("store_needed", "store_max", "combi_note") if step == "hot_water" else ()
        check(
            f"opt_{step}",
            "error",
            f"a rejected {step} form keeps its description placeholders",
            shows(result, step)
            and bool(result.get("errors"))
            and {k: v for k, v in (result.get("description_placeholders") or {}).items() if k not in combi} == dict(want),
            f"placeholders={result.get('description_placeholders')}",
        )

    # Turning the wood block off keeps its entities: the form held them, so the
    # browser posts them beside the switch. One it leaves out was emptied
    # (switched_slots_keep_what_the_form_did_not_show).
    wood = {
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wood_bottom",
    }
    entry = FakeEntry(data=dict(wood))
    flow = options_over(entry, FakeHass())
    await flow.async_step_building(None)
    result = await submit(flow, "building", {**wood, const.CONF_WOOD_FURNACE_ENABLED: False})
    check(
        "opt_building",
        "happy",
        "turning the wood block off keeps its hidden entities instead of nulling them",
        shows(result, "building") is False
        and result.get("type") == "menu"
        and entry.options.get(const.CONF_WOOD_FURNACE_ENABLED) is False
        and all({**entry.data, **entry.options}.get(key) == wood[key]
                for key in (const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY)),
        f"type={result.get('type')} options={entry.options}",
    )

    # grid_connection: a cleared silent-mode window is absent from the
    # submit and saves as "" (no window), never the stored window. The page
    # writes that default before ``_page`` lifts any section, so the check
    # asserts the precondition it relies on: no grid_connection row is grouped.
    grouped = [
        row.key
        for row in config_flow._OPTION_FIELDS
        if row.step == "grid_connection" and row.group
    ]
    entry = FakeEntry(data={const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00"})
    flow = options_over(entry, FakeHass())
    await flow.async_step_grid_connection(None)
    result = await submit(flow, "grid_connection", {const.CONF_MAIN_FUSE_A: 25})
    check(
        "opt_grid_connection",
        "happy",
        "a cleared silent-mode window saves as no window, on an ungrouped page",
        not grouped
        and shows_menu(result, "menu_grid")
        and entry.options.get(const.CONF_SILENT_MODE_WINDOWS) == "",
        f"grouped={grouped} type={result.get('type')} "
        f"stored={entry.options.get(const.CONF_SILENT_MODE_WINDOWS)!r}",
    )


async def options_cleared_price_entity_is_refused():
    """A3': clearing the price entity under an entity source is refused.

    The entities page judged ``price_entity_required`` over the submit OR the
    stored entity, while ``_clear_absent`` nulled the cleared one: the check
    passed on the entity being removed, and the page saved an entity price
    source with no price sensor. It now judges what would be stored.
    """
    R.section("options: a cleared price entity under an entity source is refused")
    stored_data = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_WEATHER_ENTITY: "weather.home"}
    stored = {const.CONF_PRICE_ENTITY: "sensor.price"}
    entry = FakeEntry(data=dict(stored_data), options=dict(stored))
    result = await submit(options_over(entry, FakeHass()), "entities", {})
    check(
        "opt_entities",
        "error",
        "clearing the stored price entity under an entity source is price_entity_required",
        shows(result, "entities")
        and result.get("errors") == {const.CONF_PRICE_ENTITY: "price_entity_required", "pricing": "price_entity_required"}
        and entry.options == stored,
        f"type={result.get('type')} errors={result.get('errors')} "
        f"stored={entry.options.get(const.CONF_PRICE_ENTITY)!r}",
    )
    # Null control: a replacement entity saves, with no error.
    entry = FakeEntry(data=dict(stored_data), options=dict(stored))
    flow = options_over(entry, price_hass())
    await flow.async_step_entities(None)
    result = await submit(flow, "entities", {const.CONF_PRICE_ENTITY: "sensor.other"})
    check(
        "opt_entities",
        "happy",
        "replacing the stored price entity saves the new one",
        shows_menu(result, "menu_sensors")
        and not result.get("errors")
        and entry.options.get(const.CONF_PRICE_ENTITY) == "sensor.other",
        f"type={result.get('type')} errors={result.get('errors')} "
        f"stored={entry.options.get(const.CONF_PRICE_ENTITY)!r}",
    )


# r11-service-schema: option_range answers a number field's own selector range, and refuses a key whose row is no
# number field or that has no row, rather than answering another row's range or None (simulate_plan reads it).
_or_weight = next(r.widget.config for r in config_flow._OPTION_FIELDS if r.key == const.CONF_COMFORT_WEIGHT)
R.check("option_range reads the options table's own number selector for its key",
        setting_ranges.option_range(const.CONF_COMFORT_WEIGHT) == (_or_weight["min"], _or_weight["max"])
        and setting_ranges.option_range(const.CONF_MIN_TEMP) != setting_ranges.option_range(const.CONF_MAX_TEMP))
for _or_key in (const.CONF_PREFILL_OFFER, "no_such_option_key"):
    try:
        setting_ranges.option_range(_or_key)
        _or_raised = False
    except KeyError:
        _or_raised = True
    R.check(f"option_range refuses {_or_key!r}, which has no number field", _or_raised)



async def seam_config_one_place():
    """R11-SEAM-config: each key in one place, so every writer agrees with the reader."""
    R.section("one place per key: reconfigure, setup, pre-fill and computed defaults agree (R11-SEAM-config)")
    from heatpump_optimizer import entry_config  # noqa: PLC0415

    # The data-only set is derived from the forms, never carried: a new options
    # row for a first-screen key moves that key to options.
    first = {
        str(getattr(marker, "schema", marker))
        for marker in config_flow._first_screen_schema(FakeHass()).schema
    }
    derived = first - {row.key for row in config_flow._OPTION_FIELDS}
    check("reconfigure", "happy",
          "entry.data stores exactly the first-screen keys no options page edits",
          entry_config.DATA_ONLY == derived,
          f"DATA_ONLY={sorted(entry_config.DATA_ONLY)} derived={sorted(derived)}")

    # D10-s2-01: a reconfigure after an Entities save prefills the running value
    # and its save takes effect; the arm with no options save is the null.
    creds = {k: v for k, v in RC_ENTRY_DATA.items() if k in FIRST_SCREEN}
    for saved_options in (True, False):
        real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
        try:
            flow, entry, _, _ = rc_setup()
            if saved_options:
                entry.options = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.running_indoor"}
            running = {**entry.data, **entry.options}[const.CONF_INDOOR_TEMP_ENTITY]
            sensors_form = await submit_user(flow, creds, "reconfigure")
            prefilled = rc_suggested(sensors_form).get(const.CONF_INDOOR_TEMP_ENTITY)
            sensors = {
                k: v for k, v in RC_ENTRY_DATA.items()
                if k not in FIRST_SCREEN and k in schema_keys(sensors_form)
            }
            done = await submit(flow, "user_sensors",
                                {**sensors, const.CONF_INDOOR_TEMP_ENTITY: "sensor.new_indoor"})
        finally:
            config_flow.async_get_clientsession = real
        effective = {**entry.data, **entry.options}
        check("reconfigure", "happy",
              f"reconfigure {'after' if saved_options else 'with no'} options save: the page "
              "prefills the value in force, the save takes effect, data holds DATA_ONLY alone",
              done.get("reason") == "reconfigure_successful"
              and prefilled == running
              and effective[const.CONF_INDOOR_TEMP_ENTITY] == "sensor.new_indoor"
              and effective[const.CONF_TARGET_TEMP] == RC_ENTRY_DATA[const.CONF_TARGET_TEMP]
              and set(entry.data) <= entry_config.DATA_ONLY,
              f"done={done} prefilled={prefilled!r} running={running!r} data={entry.data} "
              f"options={entry.options}")

    # D10-s1-03: the created entry stores its settings in options.
    answers = {config_flow.CONF_NAME: "Annex pump", const.CONF_TIBBER_TOKEN: "t",
               const.CONF_TARGET_TEMP: 21.0}
    created = fresh_flow(data=answers)._create_setup_entry()
    check("setup_overview", "happy",
          "the created entry stores DATA_ONLY in data and every setting in options, the "
          "effective mapping unchanged",
          set(created["data"]) <= entry_config.DATA_ONLY
          and {**created["data"], **created["options"]} == answers,
          f"data={created.get('data')} options={created.get('options')}")

    # D17-s1-02: a computed default is judged over the save, not the stored
    # configuration: the holiday start shown and kept survives a changed
    # weekday start; resubmitting it unchanged is the null and stays unstored.
    hass = FakeHass()
    stored = {"day_start_hour": 8}
    kept = config_flow._omit_unstored_computed(
        {"day_start_hour": 7, "holiday_day_start_hour": 8}, stored, hass)
    same = config_flow._omit_unstored_computed(
        {"day_start_hour": 8, "holiday_day_start_hour": 8}, stored, hass)
    check("comfort", "happy",
          "a computed value kept while its source changes is stored; kept with its "
          "source unchanged it stays unstored",
          kept.get("holiday_day_start_hour") == 8 and "holiday_day_start_hour" not in same,
          f"kept={kept} same={same}")

    # D4-s2-01, D6-s3-01, D17-s2-05, D17-s2-04: the setup pre-fill page.
    strings = json.loads(
        (pathlib.Path(config_flow.__file__).parent / "strings.json").read_text())
    step_text = strings["config"]["step"]["device_prefill"]
    flow = fresh_flow(data=answers)
    notes = {"found": "6", "backup_heater_type": "7"}
    flow._device_prefill = ((const.CONF_SILENT_MODE_WINDOWS,), notes)
    refused = await submit(flow, "device_prefill", {const.CONF_SILENT_MODE_WINDOWS: "06:00-10:00"})
    placeholders = refused.get("description_placeholders") or {}
    texts = [step_text["description"], *step_text.get("data_description", {}).values(),
             *(strings["config"]["error"][e] for e in (refused.get("errors") or {}).values())]
    needed = {name for text in texts for name in re.findall(r"{(\w+)}", text)}
    check("device_prefill", "error",
          "a kept schedule at fraction 1.0 is refused on the fraction, which the page "
          "shows beside it, with every placeholder its strings read and the preview's notes",
          shows(refused, "device_prefill")
          and refused.get("errors") == {
              const.CONF_SILENT_MODE_FRACTION: "silent_mode_fraction_uncapped"}
          and const.CONF_SILENT_MODE_FRACTION in schema_keys(refused)
          and needed <= placeholders.keys()
          and all(placeholders.get(k) == v for k, v in notes.items()),
          f"errors={refused.get('errors')} missing={sorted(needed - placeholders.keys())} "
          f"placeholders={placeholders} fields={sorted(schema_keys(refused))}")
    # A window refusal reads the page's window placeholder (D4-s2-01).
    short = await submit(flow, "device_prefill", {
        const.CONF_SILENT_MODE_WINDOWS: "06:00-06:05", const.CONF_SILENT_MODE_FRACTION: 0.6})
    short_ph = short.get("description_placeholders") or {}
    short_needed = {
        name for e in (short.get("errors") or {}).values()
        for name in re.findall(r"{(\w+)}", strings["config"]["error"][e])
    }
    check("device_prefill", "error",
          "a too-short window refusal on the setup pre-fill page renders its placeholders",
          shows(short, "device_prefill") and short_needed and short_needed <= short_ph.keys(),
          f"errors={short.get('errors')} needed={sorted(short_needed)} placeholders={sorted(short_ph)}")
    # A previewed field the user cleared stays cleared on the refused page's
    # re-render, though the stored configuration holds a value for it: the
    # value in force is suggested only for a companion the preview did not list.
    cleared_flow = fresh_flow(data={**answers, const.CONF_SILENT_MODE_FRACTION: 0.6})
    cleared_flow._device_prefill = (
        (const.CONF_SILENT_MODE_WINDOWS, const.CONF_SILENT_MODE_FRACTION), notes)
    cleared = await submit(cleared_flow, "device_prefill",
                           {const.CONF_SILENT_MODE_WINDOWS: "06:00-06:05"})
    check("device_prefill", "error",
          "a listed field cleared on the setup pre-fill page re-renders empty, not "
          "with the stored value",
          shows(cleared, "device_prefill") and cleared.get("errors")
          and const.CONF_SILENT_MODE_FRACTION in schema_keys(cleared)
          and suggested_value(cleared, const.CONF_SILENT_MODE_FRACTION) is None
          and suggested_value(cleared, const.CONF_SILENT_MODE_WINDOWS) == "06:00-06:05",
          f"errors={cleared.get('errors')} "
          f"fraction={suggested_value(cleared, const.CONF_SILENT_MODE_FRACTION)!r} "
          f"windows={suggested_value(cleared, const.CONF_SILENT_MODE_WINDOWS)!r}")
    await recover(cleared_flow, "device_prefill", {
        const.CONF_SILENT_MODE_WINDOWS: "06:00-10:00", const.CONF_SILENT_MODE_FRACTION: 0.6},
        (("finish_now", {}), ("setup_overview", {})))
    check("device_prefill", "happy",
          "the setup pre-fill page posts no after_save: its navigation is always finish_setup",
          const.CONF_AFTER_SAVE not in schema_keys(refused),
          f"fields={sorted(schema_keys(refused))}")
    accepted = await submit(flow, "device_prefill", {
        const.CONF_SILENT_MODE_WINDOWS: "06:00-10:00", const.CONF_SILENT_MODE_FRACTION: 0.6})
    check("device_prefill", "happy",
          "the schedule kept with a fraction below 1.0 is stored with it",
          shows_menu(accepted, "finish_setup")
          and flow._data.get(const.CONF_SILENT_MODE_WINDOWS) == "06:00-10:00"
          and flow._data.get(const.CONF_SILENT_MODE_FRACTION) == 0.6
          and const.CONF_AFTER_SAVE not in flow._data,
          f"result={accepted.get('type')}/{accepted.get('step_id')} data={flow._data}")
    await recover(flow, "finish_now", {}, (("setup_overview", {}),))


def stored_options_of_the_wrong_type() -> None:
    """R11-LATE-P1-OPTIONS: a stored option of the wrong type reads as its default.

    The migration repairs a non-number stored under a declared numeric option
    (``entry_config.stored_repairs``) only when it stamps the version, so a value
    written past it -- a hand edit, a restored backup -- still reaches the raw
    readers. Each reader below is driven through its own production symbol with
    non-number spellings (including ones ``float()`` accepts like ``True``/``nan``); each must return what it returns for the
    absent key, and a well-typed value (the null control) must still be read.
    """
    from heatpump_optimizer import quiet_windows

    bad = ("abc", None, {"x": 1}, [1.0], True, float("nan"))

    def same(call, absent, label):
        ok, got = True, []
        for value in bad:
            try:
                result = call(value)
            except (TypeError, ValueError) as err:
                ok, result = False, f"raised {type(err).__name__}"
            if result != absent:
                ok = False
                got.append(f"{value!r}->{result!r}")
        R.check(f"R11-LATE-P1-OPTIONS: {label} reads a wrong-typed stored option as its default",
                ok, "; ".join(got))

    # The options flow's effective-value reader, through its three cross-field checks.
    # Each row is a check and a key it reads: _power_errors never reads the derate.
    for name, key in (
        ("_power_errors", const.CONF_HEAT_PUMP_MIN_POWER),
        ("_power_errors", const.CONF_HEAT_PUMP_MAX_POWER),
        ("_partload_errors", const.CONF_HEAT_PUMP_MIN_POWER),
        ("_partload_errors", const.CONF_HEAT_PUMP_MAX_POWER),
        ("_partload_errors", const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE),
        ("_freq_range_errors", const.CONF_COMPRESSOR_FREQ_MIN_HZ),
        ("_freq_range_errors", const.CONF_COMPRESSOR_FREQ_MAX_HZ),
    ):
        check_fn = getattr(config_flow, name)
        same(lambda v: check_fn({}, {key: v}), check_fn({}, {}),
             f"config_flow.{name} on stored {key}")
    R.check("R11-LATE-P1-OPTIONS: null -- a well-typed stored floor above the ceiling is still refused",
            config_flow._power_errors({}, {const.CONF_HEAT_PUMP_MIN_POWER: 99.0,
                                           const.CONF_HEAT_PUMP_MAX_POWER: 1.0})
            == {const.CONF_HEAT_PUMP_MIN_POWER: "min_power_above_max"})
    # The bound is strict, a design choice: a floor equal to the ceiling is a
    # fixed-output pump, which the solver's bounds admit.
    R.check("R11-LATE-P1-OPTIONS: a stored floor equal to the ceiling is not refused",
            config_flow._power_errors({}, {const.CONF_HEAT_PUMP_MIN_POWER: 5.0,
                                           const.CONF_HEAT_PUMP_MAX_POWER: 5.0}) == {})

    # The setup description's wood-tank volume.
    def volume(v):
        return topology.describe_setup({const.CONF_WOOD_TANK_VOLUME: v})["wood"]["volume_l"]
    same(volume, topology.describe_setup({})["wood"]["volume_l"], "topology.describe_setup")
    R.check("R11-LATE-P1-OPTIONS: null -- describe_setup reads a well-typed tank volume",
            volume(321.0) == 321.0, f"{volume(321.0)!r}")

    # The mixing-valve slot's manual setpoint.
    def setpoint(v):
        return topology._slot_extras(const.CONF_MIXING_VALVE_TARGET_ENTITY,
                                     {const.CONF_MIXING_VALVE_TARGET: v})
    same(setpoint, topology._slot_extras(const.CONF_MIXING_VALVE_TARGET_ENTITY, {}),
         "topology._slot_extras")
    R.check("R11-LATE-P1-OPTIONS: null -- _slot_extras reads a well-typed setpoint",
            setpoint(21.5) == {"manual_setpoint": 21.5}, f"{setpoint(21.5)!r}")
    R.check("R11-LATE-P1-OPTIONS: an unset mixing-valve target publishes a 0.0 setpoint",
            topology._slot_extras(const.CONF_MIXING_VALVE_TARGET_ENTITY, {})
            == {"manual_setpoint": 0.0},
            f"{topology._slot_extras(const.CONF_MIXING_VALVE_TARGET_ENTITY, {})!r}")

    # The measured quiet-window ceiling, off a compressor-frequency reading.
    def states(entity_id):
        return {"sensor.hz": FakeState("60"), "switch.silent": FakeState("on")}.get(entity_id)
    silent = {const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.silent", const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}
    for key in (const.CONF_COMPRESSOR_FREQ_MIN_HZ, const.CONF_COMPRESSOR_FREQ_MAX_HZ):
        def ceiling(v, key=key):
            return quiet_windows.measured_ceiling_kw(
                {key: v, **silent}, states, 9.0)
        same(ceiling, quiet_windows.measured_ceiling_kw(
            silent, states, 9.0),
             f"quiet_windows.measured_ceiling_kw on stored {key}")
    hz = quiet_windows.measured_ceiling_kw(
        {const.CONF_COMPRESSOR_FREQ_MAX_HZ: 120.0, **silent},
        states, 9.0)
    R.check("R11-LATE-P1-OPTIONS: null -- a well-typed stored max Hz scales the ceiling",
            hz is not None and abs(hz - 4.5) < 1e-9, f"{hz!r}")

    # The thermal table's two raw reads (D1-s2-05's judged sites, past the migration).
    from heatpump_optimizer import thermal_model

    def tank(v):
        return thermal_model.ThermalParameters.from_config(
            {const.CONF_WOOD_FURNACE_ENABLED: True, const.CONF_WOOD_TANK_VOLUME: v}).wood_tank_volume
    same(tank, thermal_model.ThermalParameters.from_config(
        {const.CONF_WOOD_FURNACE_ENABLED: True}).wood_tank_volume,
         "thermal_model.ThermalParameters.from_config")
    R.check("R11-LATE-P1-OPTIONS: null -- from_config reads a well-typed tank volume",
            tank(321.0) == 321.0, f"{tank(321.0)!r}")

    def indoor(v):
        return thermal_model._flow_curve_values({const.CONF_TARGET_TEMP: v}, False)
    same(indoor, thermal_model._flow_curve_values({}, False), "thermal_model._flow_curve_values")
    R.check("R11-LATE-P1-OPTIONS: null -- _flow_curve_values reads a well-typed target",
            indoor(19.5)["flow_curve_indoor_target"] == 19.5, f"{indoor(19.5)!r}")

    # The thermal table's other raw reads.
    for key, field in ((const.CONF_MIXING_VALVE_TARGET, "mixing_valve_target"),
                       (const.CONF_BUFFER_MAX_TEMP, "buffer_max_temp"),
                       (const.CONF_MAX_TEMP, "comfort_ceiling")):
        def param(v, key=key, field=field):
            return getattr(thermal_model.ThermalParameters.from_config({key: v}), field)
        same(param, getattr(thermal_model.ThermalParameters.from_config({}), field),
             f"thermal_model.ThermalParameters.from_config on stored {key}")
        R.check(f"R11-LATE-P1-OPTIONS: null -- from_config reads a well-typed {key}",
                param(31.5) == 31.5, f"{param(31.5)!r}")

    # The questionnaire's stored upper-floor share.
    from heatpump_optimizer import modbus_prefill, presets

    def ratio(v):
        return presets.preset_from_config({}, {const.CONF_UPPER_FLOOR_AREA_RATIO: v}).upper_area_ratio
    same(ratio, presets.preset_from_config({}, {}).upper_area_ratio, "presets.preset_from_config")
    R.check("R11-LATE-P1-OPTIONS: null -- preset_from_config reads a well-typed ratio",
            ratio(0.3) == 0.3, f"{ratio(0.3)!r}")

    # The heated area: presets.grade passes the stored configuration as the answers.
    def area(v):
        return presets.preset_from_config({const.CONF_HEATED_AREA: v}, {}).heated_area_m2
    same(area, presets.preset_from_config({}, {}).heated_area_m2,
         "presets.preset_from_config on stored heated_area")
    R.check("R11-LATE-P1-OPTIONS: null -- preset_from_config reads a well-typed area",
            area(140.0) == 140.0, f"{area(140.0)!r}")

    # The quick-setup derive: the options page's baseline copies the stored
    # questionnaire keys, so a bare post hands it the stored heated area.
    def derived(v):
        return quick_setup.derive({const.CONF_HEATED_AREA: v})
    same(derived, quick_setup.derive({}), "quick_setup.derive on stored heated_area")
    # The quick-setup page's stored answers: a stored buffer volume.
    def buffer_answer(v):
        return quick_setup.suggested_answers({const.CONF_BUFFER_TANK_VOLUME: v})
    same(buffer_answer, quick_setup.suggested_answers({}), "quick_setup.suggested_answers")
    R.check("R11-LATE-P1-OPTIONS: null -- suggested_answers reads a well-typed volume",
            buffer_answer(300.0)[quick_setup.FIELD_BUFFER_TANK] is True, f"{buffer_answer(300.0)!r}")

    # The hot-water page's deadband rule, on the stored half of its pair.
    for key in (const.CONF_DHW_SETPOINT, const.CONF_DHW_MIN_TEMP):
        same(lambda v, key=key: config_flow._dhw_min_too_close({}, {key: v}),
             config_flow._dhw_min_too_close({}, {}), f"config_flow._dhw_min_too_close on stored {key}")
    R.check("R11-LATE-P1-OPTIONS: null -- a well-typed stored setpoint still closes the deadband",
            config_flow._dhw_min_too_close({}, {const.CONF_DHW_SETPOINT: 46.0}) is True)

    # The pre-fill page's uncapped-schedule rule, on the stored fraction.
    windows = {const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00"}
    same(lambda v: setting_rules.refusals(windows, {const.CONF_SILENT_MODE_FRACTION: v}),
         setting_rules.refusals(windows, {}), "setting_rules.refusals on the silent schedule")
    R.check("R11-LATE-P1-OPTIONS: null -- a well-typed stored fraction of 1.0 is still refused",
            setting_rules.refusals(windows, {const.CONF_SILENT_MODE_FRACTION: 1.0})
            == {const.CONF_SILENT_MODE_FRACTION: "silent_mode_fraction_uncapped"})

    R.check("R11-LATE-P1-OPTIONS: null -- derive reads a well-typed area",
            derived(95.0)[const.CONF_HEATED_AREA] == 95.0, f"{derived(95.0).get(const.CONF_HEATED_AREA)!r}")

    # The Modbus prefill's ceiling, scaled by the stored nominal COP.
    snap = {"unit_capacity": ("sensor.capacity", "7.0", 1.0)}

    def ceiling_kw(v):
        return modbus_prefill._plant(snap, {const.CONF_HEAT_PUMP_COP_NOMINAL: v})[
            const.CONF_HEAT_PUMP_MAX_POWER]
    same(ceiling_kw, modbus_prefill._plant(snap, {})[const.CONF_HEAT_PUMP_MAX_POWER],
         "modbus_prefill._plant")
    R.check("R11-LATE-P1-OPTIONS: null -- _plant scales by a well-typed nominal COP",
            ceiling_kw(2.0) == 3.5, f"{ceiling_kw(2.0)!r}")


class _RacingStates:
    """A state machine whose key list still names an entity that is gone."""

    def __init__(self, states):
        self._states = states

    def keys(self):
        return ["sensor.removed_meanwhile", *self._states]

    def get(self, entity_id):
        return self._states.get(entity_id)


async def helper_boundaries():
    """The edge each config_flow helper decides, pinned at the edge itself.

    Each check sits on an input where the helper's own predicate alone
    separates two answers, with a control beside it.
    """
    R.section("config_flow helpers: the boundary each one decides")
    from heatpump_optimizer import device_prefill

    # A Tibber answer that is neither 200 nor 401/403 is a connectivity
    # answer: the user must not be sent to retype a correct token.
    real = install_session(config_flow, FakeSession([(503, None)]))
    try:
        verdict = await config_flow.validate_tibber_token(FakeHass(), "tok")
    finally:
        config_flow.async_get_clientsession = real
    check("_helpers", "error", "a Tibber 503 reads as cannot_connect, not as a bad token",
          verdict == "cannot_connect", repr(verdict))

    # Half-bounded number fields still widen on the bound they have.
    box = selector.NumberSelectorMode.BOX
    min_only = selector.NumberSelector(selector.NumberSelectorConfig(min=0, step=1, mode=box))
    max_only = selector.NumberSelector(selector.NumberSelectorConfig(max=10, step=1, mode=box))
    low = config_flow._widen_to_fit(min_only, [-5])
    high = config_flow._widen_to_fit(max_only, [25])
    check("_helpers", "happy", "a min-only field widens its min to a stored -5",
          low is not None and low.config["min"] <= -5, repr(low and low.config))
    check("_helpers", "happy", "a max-only field widens its max to a stored 25",
          high is not None and high.config["max"] >= 25, repr(high and high.config))
    # An unbounded field returns before converting any value: this stored
    # integer overflows float(), so converting it would raise.
    unbounded = selector.NumberSelector(selector.NumberSelectorConfig(mode=box))
    try:
        outcome = repr(config_flow._widen_to_fit(unbounded, [10**400]))
    except OverflowError as err:
        outcome = f"OverflowError: {err}"
    check("_helpers", "error", "an unbounded field never converts a stored value",
          outcome == "None", outcome)

    # A value exactly on one bound leaves that bound as declared, type
    # included, while the other bound widens: the golden fingerprint
    # records the config verbatim, so 0 turning into 0.0 is a change.
    bounded = selector.NumberSelector(selector.NumberSelectorConfig(min=0, max=10, step=1, mode=box))
    on_min = config_flow._widen_to_fit(bounded, [0, 20]).config
    on_max = config_flow._widen_to_fit(bounded, [-5, 10]).config
    check("_helpers", "error", "a stored value on a bound leaves that bound exactly as declared",
          repr(on_min["min"]) == "0" and repr(on_max["max"]) == "10", f"{on_min} {on_max}")

    # A page with nothing to widen keeps the very schema object it declared.
    untouched = vol.Schema({vol.Optional("n", default=5): bounded})
    fitted, widened = config_flow._fit_stored_values(untouched)
    check("_helpers", "happy", "an in-range page keeps its own schema object",
          fitted is untouched and widened == [], f"same={fitted is untouched} widened={widened}")

    # A disinfection cycle that is switched off warns about nothing, even
    # when its temperature sits above the charge limit.
    temps = {const.CONF_DHW_SETPOINT: 52, const.CONF_DHW_LEGIONELLA_TEMP: 60}
    off = config_flow._dhw_legionella_warning({**temps, const.CONF_DHW_LEGIONELLA_ENABLED: False}, {})
    on = config_flow._dhw_legionella_warning({**temps, const.CONF_DHW_LEGIONELLA_ENABLED: True}, {})
    check("_helpers", "error", "a disabled legionella cycle above the limit gives no warning",
          off is None and on is not None, f"off={off!r} on={on!r}")

    # An id the state machine lists but no longer holds is not a candidate.
    racing = FakeHass()
    racing.states = _RacingStates({"sensor.house_power": FakeState("120", attributes={"friendly_name": "House"})})
    ids = [c["entity_id"] for c in config_flow._house_power_candidates(racing)]
    check("_helpers", "error", "a listed entity with no state is not a house-power candidate",
          ids == ["sensor.house_power"], repr(ids))

    # A suggestion exactly on its field's bound fits the field.
    widget = config_flow._prefill_row(const.CONF_DHW_MIN_TEMP).widget
    lo, hi = widget.config["min"], widget.config["max"]
    fits = [config_flow._prefill_fits(const.CONF_DHW_MIN_TEMP, v) for v in (lo - 1, lo, hi, hi + 1)]
    check("_helpers", "error", "a prefill on its field's min or max fits; one past either does not",
          fits == [False, True, True, False], f"{lo}-1,{lo},{hi},{hi}+1 -> {fits}")

    # A record with no name of its own, or only its id for a name, is
    # absent from the map, so the page prints the bare id once.
    hass = FakeHass({"sensor.named": FakeState("1", attributes={"friendly_name": "Flow temperature"})})
    records = [
        device_prefill.EntityRecord(platform="p", unique_id="a", entity_id="sensor.named"),
        device_prefill.EntityRecord(platform="p", unique_id="b", entity_id="sensor.bare"),
        device_prefill.EntityRecord(platform="p", unique_id="c", entity_id="sensor.echo",
                                    original_name="sensor.echo"),
    ]
    names = config_flow._display_names(hass, records)
    check("_helpers", "error", "only a real friendly name enters the display map",
          names == {"sensor.named": "Flow temperature"}, repr(names))

    # A number posted over a number of the other type is a change unless
    # the two are equal: int(1.5) == 1 must not read as "only its type".
    same = [const.same_setting(s, p) for s, p in ((1.5, 1), (1, 1.5), (1, 1.0), (None, "sensor.x"))]
    check("_helpers", "error", "1.5 vs 1 differ both ways, 1 vs 1.0 is the same, the miss is False",
          same[:3] == [False, False, True] and same[3] is False, repr(same))

    mixed = [const.same_setting(s, p) for s, p in ((True, "1"), ("1", True), (1, True), (True, 1.0))]
    alike = [const.same_setting(s, p) for s, p in (("5", 5), (5, 5.0), (True, True))]
    check("_helpers", "error", "a boolean is never a number's other type; null: 5 as text or a float, and True twice, are",
          mixed == [False] * 4 and alike == [True] * 3, f"{mixed} {alike}")
    # The widened bound, 1.5 from a declared 0: only a real number is a grid, and its base too.
    grid = [config_flow._on_grid(0.0, 1.5, 0.0, step, math.floor)
            for step in (True, float("nan"), "1", np.float32(1), np.int64(1), 0, "any", 1, 1.0)]
    base = [config_flow._on_grid(low, 1.5, 0.0, 1.0, math.floor) for low in (None, True, float("nan"), 0.25)]
    check("_helpers", "error", "a boolean or NaN step or base snaps nothing; null: text and numpy scalars never did, a number does",
          grid == [1.5] * 7 + [1.0, 1.0] and base == [1.5, 1.5, 1.5, 1.25], f"{grid} {base}")

    # A sourced flow changes the entry its context names, not the first
    # one; with no id to go by, the first entry is the fallback.
    hass = FakeHass()
    first, second = FakeEntry(entry_id="first"), FakeEntry(entry_id="second")
    hass.config_entries.entries.extend([first, second])
    flow = fresh_flow(hass)
    flow.context = {"entry_id": "second"}
    named = flow._entry_from_context()
    flow.context = {}
    unnamed = flow._entry_from_context()
    check("_helpers", "error", "the context's entry id picks its entry; no id falls back to the first",
          named is second and unnamed is first,
          f"named={getattr(named, 'entry_id', named)} unnamed={getattr(unnamed, 'entry_id', unnamed)}")

    # The building page's wood flag: a furnace on in the merged config is
    # written as True even when this page did not post it; a posted falsy
    # value that is not a bool is saved as the bool False.
    wood = const.CONF_WOOD_FURNACE_ENABLED
    flag = config_flow.HeatPumpOptimizerOptionsFlow._building_wood_flag
    kept_on = flag({}, {wood: True})
    cleared = flag({wood: None}, {wood: None})
    check("_helpers", "error", "a furnace on stays True unposted; a posted None saves as False",
          kept_on.get(wood) is True and cleared.get(wood) is False, f"on={kept_on} cleared={cleared}")


# ---------------------------------------------------------------------------
# #4244 (joonas141): find a setting without knowing its page, and every
# setting as text. ``settings_index`` owns both; these drive it through the
# options flow and through its own ``index``, never a copy of either.
# ---------------------------------------------------------------------------
def options_catalogue(lang):
    """A shipped catalogue's ``options`` tree, flattened the way Home
    Assistant's ``async_get_translations`` returns it."""
    pkg = pathlib.Path(config_flow.__file__).parent
    path = pkg / ("strings.json" if lang is None else f"translations/{lang}.json")
    flat = {}

    def walk(node, prefix):
        for key, value in node.items():
            if isinstance(value, dict):
                walk(value, f"{prefix}{key}.")
            else:
                flat[f"{prefix}{key}"] = value

    walk(json.loads(path.read_text(encoding="utf-8"))["options"], f"component.{const.DOMAIN}.options.")
    return flat


def index_of(flow, translations=None):
    """``settings_index.index`` over this flow's entry, as the two steps call it."""
    entry = flow._entry
    return settings_index.index(
        config_flow._OPTION_PAGES, config_flow._page_schema,
        options_catalogue("en") if translations is None else translations,
        flow._current, flow.hass, [dict(entry.data), dict(entry.options)])


async def with_catalogue(catalogue, run):
    """``run()`` with the flow's translation load answering ``catalogue``."""
    real = settings_index.async_get_translations

    async def _get(hass, language, category, integrations=None):
        if isinstance(catalogue, Exception):
            raise catalogue
        return catalogue

    settings_index.async_get_translations = _get
    try:
        return await run()
    finally:
        settings_index.async_get_translations = real


def text_lines(result):
    """The ``label [key]: value`` lines of the text page, keyed by key."""
    text = result["description_placeholders"][settings_index.TEXT_PLACEHOLDER]
    return text, {m.group(1): m.group(0) for m in re.finditer(r"^.* \[([a-z0-9_]+)\]: .*$", text, re.M)}


def d12_installs():
    """The golden coordinator scenarios and every install of
    ``tools/audit/enumerate.py d12-installs --installs``, by name."""
    import importlib.util

    import golden

    root = pathlib.Path(__file__).resolve().parent.parent
    spec = importlib.util.spec_from_file_location("_hpo_enumerate", root / "tools/audit/enumerate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    installs = {name: dict(cfg) for name, cfg in golden.coordinator_scenarios().items()}
    installs.update({f"d12 {i['name']}": i["config"] for i in module.si_installs(str(root))})
    two_zone = {const.CONF_TWO_ZONE_MODE: "on", "upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 6.0}
    installs["two-zone, lower-floor sensor absent"] = {**two_zone, const.CONF_LOWER_FLOOR_TEMP_ENTITY: None}
    installs["two-zone, lower-floor sensor mapped"] = {**two_zone, const.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}
    return installs


async def options_settings_index_generic():
    """Every install x every page: the index lists exactly what the page shows."""
    R.section("options: the settings index lists every field each page shows, per install (#4244)")
    installs = d12_installs()
    indexed = [p.step for p in config_flow._OPTION_PAGES
               if any(r.step == p.step for r in config_flow._OPTION_FIELDS)]
    pages_without_rows = sorted({p.step for p in config_flow._OPTION_PAGES} - set(indexed))
    check("opt_all_settings", "happy",
          "the pages with no registry row are the overview, the set-up check, Quick setup, reset, find and all_settings",
          pages_without_rows == sorted(["setup_overview", "setup_check", "quick_setup", "factory_reset",
                                        "find_setting", "all_settings", "zone_groups"]), str(pages_without_rows))
    transient = {"modbus_prefill": {config_flow._PREFILL_DEVICE}}
    mismatched, raised, text_off, find_off = {}, [], [], []
    for name, cfg in [*installs.items(), ("bare_options", None)]:
        flow = bare_options() if cfg is None else fresh_options(pre_options=cfg)[0]
        try:
            settings = index_of(flow)
            for page in indexed:
                shown = rendered_keys(await getattr(flow, f"async_step_{page}")(None)) - transient.get(page, set())
                listed = {s.key for s in settings if s.step == page}
                if shown != listed:
                    mismatched[f"{name}/{page}"] = sorted(shown ^ listed)
            text, lines = text_lines(await flow.async_step_all_settings(None))
            if len(lines) != len(settings) or text.count("\n[") or len(re.findall(r" \[[a-z0-9_]+\]: ", text)) != len(settings):
                text_off.append(name)
            form = await flow.async_step_find_setting(None)
            values = [o["value"] for o in form["data_schema"].schema[settings_index.FIND_FIELD].config["options"]]
            if values != [f"{s.step}/{s.key}" for s in settings]:
                find_off.append(name)
        except Exception as err:  # noqa: BLE001 - the row under test is "no install raises"
            raised.append(f"{name}: {err!r}")
    check("opt_all_settings", "happy",
          f"each of {len(installs) + 1} installs: every registry page's index keys equal the keys the driven page renders",
          not mismatched and not raised and len(installs) > 20, f"{mismatched} {raised}")
    check("opt_all_settings", "happy", "each install's text page carries one line per index entry",
          not text_off and not raised, str(text_off))
    check("opt_find_setting", "happy", "each install's find options are the index entries, in order",
          not find_off and not raised, str(find_off))


#: Install pairs flipping every ``when`` predicate of ``_OPTION_FIELDS``: (on, off).
_PREDICATE_PAIRS = {
    "wood": ({const.CONF_WOOD_FURNACE_ENABLED: True}, {const.CONF_WOOD_FURNACE_ENABLED: False}),
    "zones": ({const.CONF_TWO_ZONE_MODE: "off"},
              {const.CONF_TWO_ZONE_MODE: "on", "upper_floor_thermal_mass": 4.0, "lower_floor_thermal_mass": 6.0}),
    "power switch": ({const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}, {const.CONF_HEAT_PUMP_SWITCH_ENTITY: None}),
    "water set-point": ({const.CONF_SPACE_SETPOINT_UNIT: "flow"}, {const.CONF_SPACE_SETPOINT_UNIT: "indoor"}),
    "mode entity": ({const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode"}, {const.CONF_HEAT_PUMP_MODE_ENTITY: None}),
    "heat curve": ({const.CONF_HEAT_CURVE_TARGET_KIND: const.HEAT_CURVE_KIND_PERSISTENT},
                   {const.CONF_HEAT_CURVE_TARGET_KIND: "offset"}),
    "day windows": ({const.CONF_DHW_WINDOWS_BY_DAY: True}, {const.CONF_DHW_WINDOWS_BY_DAY: False}),
    "curve sink": ({const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve_displace"},
                   {const.CONF_HEAT_CURVE_DISPLACE_ENTITY: None, const.CONF_ECL110_DISPLACE_SET_TOPIC: "",
                    const.CONF_ECL110_COMMAND_TOPIC: ""}),
    "hybrid source": ({const.CONF_HYBRID_SOURCE_ENABLED: True}, {const.CONF_HYBRID_SOURCE_ENABLED: False}),
    "COP sensor": ({const.CONF_COP_ENTITY: "sensor.hp_cop"}, {const.CONF_COP_ENTITY: None}),
    "guard lever": ({const.CONF_DHW_ENABLED: True},
                    {const.CONF_DHW_ENABLED: False, const.CONF_HEAT_CURVE_DISPLACE_ENTITY: None,
                     const.CONF_ECL110_DISPLACE_SET_TOPIC: "", const.CONF_ECL110_COMMAND_TOPIC: ""}),
    "room source A stored": ({const.CONF_ROOM_SOURCE_A_KIND: "masonry"}, {const.CONF_ROOM_SOURCE_A_KIND: "none"}),
    "room source A instant": ({const.CONF_ROOM_SOURCE_A_KIND: "air-to-air"}, {const.CONF_ROOM_SOURCE_A_KIND: "none"}),
    "room source B stored": ({const.CONF_ROOM_SOURCE_B_KIND: "stove"}, {const.CONF_ROOM_SOURCE_B_KIND: "none"}),
    "room source B instant": ({const.CONF_ROOM_SOURCE_B_KIND: "electric-panel"}, {const.CONF_ROOM_SOURCE_B_KIND: "none"}),
    "upper fan convectors": (FANS_SEED, {const.CONF_TWO_ZONE_MODE: "on"}),
    "lower fan convectors": (FANS_SEED, {const.CONF_TWO_ZONE_MODE: "on"}),
    "valve without wood": ({const.CONF_MIXING_VALVE_MODE: "manual"}, {const.CONF_MIXING_VALVE_MODE: "none"}),
}


async def options_settings_index_predicates():
    """Each ``when`` predicate flipped: its rows enter and leave the index, the
    find options and the text together. The census asserts its preconditions:
    every predicate of the registry is flipped by exactly the pairs here."""
    R.section("options: a when-row is listed exactly while its page shows it (#4244, D12)")
    rows = config_flow._OPTION_FIELDS
    predicates = {row.when for row in rows if row.when is not None}
    flipped, wrong = set(), {}
    for axis, (on, off) in _PREDICATE_PAIRS.items():
        flow_on, flow_off = fresh_options(pre_options=on)[0], fresh_options(pre_options=off)[0]
        moved = {p for p in predicates if p(flow_on._current) and not p(flow_off._current)}
        flipped |= moved
        keys = {row.key for row in rows if row.when in moved}
        views = []
        for flow in (flow_on, flow_off):
            _text, lines = text_lines(await flow.async_step_all_settings(None))
            form = await flow.async_step_find_setting(None)
            found = {o["value"].split("/", 1)[1]
                     for o in form["data_schema"].schema[settings_index.FIND_FIELD].config["options"]}
            views.append(({s.key for s in index_of(flow)}, set(lines), found))
        if not moved or not all(keys <= v for v in views[0]) or any(keys & v for v in views[1]):
            wrong[axis] = sorted(keys)
    check("opt_all_settings", "happy",
          f"each of the {len(_PREDICATE_PAIRS)} predicate pairs moves its rows in the index, the text and the find options alike",
          not wrong, str(wrong))
    check("opt_all_settings", "happy", "the pairs flip every when-predicate the registry carries (none unflipped)",
          flipped == predicates, f"unflipped {len(predicates - flipped)} of {len(predicates)}")


async def options_valve_outlet_field():
    """A throttling valve without wood can store the outlet reading, on the building page."""
    R.section("options: the valve outlet field on a house without wood")
    key, outlet = const.CONF_VALVE_OUTLET_TEMP_ENTITY, "sensor.valve_outlet"
    valve = {const.CONF_MIXING_VALVE_MODE: "manual"}

    async def page(options):
        flow, entry, _ = fresh_options(pre_options=options)
        form = await flow.async_step_building(None)
        groups = {str(marker): {str(k) for k, _ in _schema_leaves(value.schema)}
                  for marker, value in form["data_schema"].schema.items()
                  if isinstance(getattr(value, "schema", None), vol.Schema)}
        return flow, entry, form, [name for name, keys in groups.items() if key in keys]

    async def save(options, answers):
        flow, entry, _form, _ = await page(options)
        result = await submit(flow, "building", answers)
        return result, dict(entry.options)

    _flow, _entry, _form, shown = await page(valve)
    result, saved = await save(valve, {key: outlet})
    _flow, _entry, form, _ = await page(saved)
    check("opt_building", "happy", "valve, no wood: the outlet shows under the valve, saves and reads back",
          shown == ["valve"] and result.get("type") == "menu" and not result.get("errors") and saved.get(key) == outlet
          and offered_entity_fields(form).get(key) == outlet,
          f"{shown} {result.get('type')} {result.get('errors')} {saved.get(key)!r}")
    result, cleared = await save(saved, {})
    check("opt_building", "happy", "valve, no wood: the emptied outlet is cleared",
          result.get("type") == "menu" and not result.get("errors") and key in cleared and cleared[key] is None,
          f"{result.get('type')} {cleared.get(key, 'absent')!r}")
    plain = {const.CONF_MIXING_VALVE_MODE: "none", key: outlet}
    _flow, _entry, _form, shown = await page(plain)
    result, saved = await save(plain, {})
    check("opt_building", "happy", "no valve, no wood: not shown, and a stored outlet is left alone",
          shown == [] and saved.get(key) == outlet, f"{shown} {saved.get(key)!r}")
    for name, wood in (("with a valve", {**valve, const.CONF_WOOD_FURNACE_ENABLED: True}),
                       ("without one", {const.CONF_WOOD_FURNACE_ENABLED: True})):
        _flow, _entry, _form, shown = await page(wood)
        result, saved = await save(wood, {key: outlet})
        _result, cleared = await save(saved, {})
        check("opt_building", "happy", f"wood {name}: shown under wood only, saved and cleared there",
              shown == ["wood"] and saved.get(key) == outlet and key in cleared and cleared[key] is None,
              f"{shown} {saved.get(key)!r} {cleared.get(key, 'absent')!r}")
    _flow, _entry, _form, before = await page({})
    _result, chosen = await save({}, valve)
    _flow, _entry, _form, after = await page(chosen)
    check("opt_building", "happy", "a valve chosen for the first time shows the field on the next open",
          before == [] and after == ["valve"] and not chosen.get(key), f"{before} {after} {chosen.get(key)!r}")

    async def overview():
        out = []
        for options in ({**valve, key: outlet}, {**valve, key: outlet, const.CONF_WOOD_FURNACE_ENABLED: True}):
            flow, _entry, _ = fresh_options(pre_options=options)
            out.append((await flow.async_step_setup_overview(None))["description_placeholders"]["setup_summary"])
        return out

    plain_text, wood_text = await with_catalogue(options_catalogue("en"), overview)
    check("opt_building", "happy", "the setup overview names the outlet under the label of the row the house shows",
          "Temperature after the mixing valve (optional)" in plain_text
          and "Valve outlet temperature" in wood_text,
          f"{[l for t in (plain_text, wood_text) for l in t.splitlines() if 'valve_outlet' in l or outlet in l]}")


async def options_emitters_of_each_floor():
    """Each floor's kinds and sizes, and its fan's entity: saved, read back, cleared."""
    R.section("options: several kinds of emitter on a floor, their sizes and their fan")
    fan = const.EMITTER_FAN_CONVECTORS
    two = {const.CONF_TWO_ZONE_MODE: "on", const.CONF_UPPER_EMITTER: "radiators", const.CONF_LOWER_EMITTER: "floor"}
    one = {const.CONF_TWO_ZONE_MODE: "off", const.CONF_LOWER_EMITTER: "radiators"}

    async def fields(options, step="building_preset"):
        flow, _entry, _ = fresh_options(pre_options=options)
        form = await getattr(flow, f"async_step_{step}")(None)
        return {str(k): (getattr(k, "description", None) or {}).get("suggested_value") for k, _ in _schema_leaves(form["data_schema"])}

    async def save(options, answers, step="building_preset"):
        flow, entry, _ = fresh_options(pre_options=options)
        result = await submit(flow, step, answers)
        return result, dict(entry.options)

    shown = await fields(two)
    mine = [k for k in shown if "emitter_kinds" in k or k.endswith("_size")]
    check("opt_building_preset", "happy", "two floors are each asked their kinds and one size per kind, one zone the lower floor's fields, all empty",
          len(mine) == 8 and not any(shown[k] for k in mine) and [k for k in mine if k.startswith("lower")] == [
              k for k in await fields(one) if "emitter_kinds" in k or k.endswith("_size")], f"{mine}")
    result, untouched = await save(two, {})
    check("opt_building_preset", "happy", "an untouched page stores no emitters", result.get("type") == "menu" and const.CONF_ZONE_EMITTERS not in untouched)

    asked = {"upper_emitter_kinds": [fan], "lower_emitter_kinds": ["floor", "radiators"], "lower_radiators_size": 4.5, "lower_floor_size": 60.0}
    want = {"upper": [{"kind": fan}], "lower": [{"kind": "radiators", "size": 4.5}, {"kind": "floor", "size": 60.0}]}
    result, saved = await save(two, {**asked, const.CONF_UPPER_EMITTER: "radiators", const.CONF_LOWER_EMITTER: "floor"})
    back = await fields(saved)
    check("opt_building_preset", "happy", "kinds and sizes save as one key, and the reopened page shows them",
          result.get("type") == "menu" and saved.get(const.CONF_ZONE_EMITTERS) == want and not any(k in saved for k in asked)
          and back["upper_emitter_kinds"] == [fan] and sorted(back["lower_emitter_kinds"]) == ["floor", "radiators"]
          and (back["lower_radiators_size"], back["lower_floor_size"], back["upper_fan_convectors_size"]) == (4.5, 60.0, None),
          f"{result.get('errors')} {saved.get(const.CONF_ZONE_EMITTERS)} {back}")
    params = config_flow.ThermalParameters.from_config(saved)
    check("opt_building_preset", "happy", "the model reads what the page saved",
          [[tuple(e) for e in zone] for _id, zone in params.zone_emitters] == [[(fan, None)], [("radiators", 4.5), ("floor", 60.0)]])
    result, cleared = await save(saved, {const.CONF_UPPER_EMITTER: "radiators", const.CONF_LOWER_EMITTER: "floor", "upper_emitter_kinds": [], "lower_emitter_kinds": []})
    check("opt_building_preset", "happy", "emptied kinds leave the answers alone in force, as before",
          cleared.get(const.CONF_ZONE_EMITTERS) == {} and config_flow.ThermalParameters.from_config(cleared) == config_flow.ThermalParameters.from_config(two)
          and not any(v for k, v in (await fields(cleared)).items() if k in mine), f"{cleared.get(const.CONF_ZONE_EMITTERS)}")
    result, saved_one = await save(one, {const.CONF_LOWER_EMITTER: "radiators", "lower_emitter_kinds": [fan]})
    check("opt_building_preset", "happy", "one zone is stored under its own name", saved_one.get(const.CONF_ZONE_EMITTERS) == {"house": [{"kind": fan}]},
          f"{saved_one.get(const.CONF_ZONE_EMITTERS)}")

    _result, requick = await save(saved, {const.CONF_LOWER_EMITTER: "radiators"}, "quick_setup")
    _result, kept = await save(saved, {const.CONF_UPPER_EMITTER: "radiators"}, "quick_setup")
    check("opt_quick_setup", "happy", "an answer changed in the quick setup takes the place of the list it contradicts, and of no other",
          requick.get(const.CONF_ZONE_EMITTERS) == {"upper": want["upper"]} and requick.get(const.CONF_LOWER_EMITTER) == "radiators"
          and kept.get(const.CONF_ZONE_EMITTERS) == want, f"{requick.get(const.CONF_ZONE_EMITTERS)} {kept.get(const.CONF_ZONE_EMITTERS)}")

    for name, answers, errors in (
        ("floor heating listed under an answer of radiators", {"upper_emitter_kinds": ["floor"]}, {"upper_emitter_kinds": "emitter_kinds_against_answer"}),
        ("a list without the floor heating answered", {"lower_emitter_kinds": ["radiators"]}, {"lower_emitter_kinds": "emitter_kinds_against_answer"}),
        ("a size without its kind", {"upper_radiators_size": 3.0}, {"upper_radiators_size": "emitter_size_without_kind"}),
    ):
        flow, entry, _ = fresh_options(pre_options=two)
        result = await submit(flow, "building_preset", answers)
        check("opt_building_preset", "error", f"{name} is refused on its field, and the page keeps what was typed",
              errors.items() <= (result.get("errors") or {}).items() and const.CONF_ZONE_EMITTERS not in entry.options
              and {str(k): (getattr(k, "description", None) or {}).get("suggested_value") for k, _ in _schema_leaves(result["data_schema"])}[next(iter(answers))]
              == next(iter(answers.values())), f"{result.get('errors')}")
        await recover(flow, "building_preset", SAVE_CLOSE)

    entity = "binary_sensor.fan"
    check("opt_building", "happy", "a floor's fan is asked for once that floor lists fan convectors, one zone's as the lower floor's",
          [[k in await fields(o, "building") for k in (const.CONF_UPPER_FAN_ENTITY, const.CONF_LOWER_FAN_ENTITY)] for o in (two, saved, saved_one)]
          == [[False, False], [True, False], [False, True]])
    _result, fanned = await save(saved, {const.CONF_UPPER_FAN_ENTITY: entity}, "building")
    _result, emptied = await save(fanned, {}, "building")
    check("opt_building", "happy", "the fan's entity saves, reads back and clears",
          fanned.get(const.CONF_UPPER_FAN_ENTITY) == entity and (await fields(fanned, "building"))[const.CONF_UPPER_FAN_ENTITY] == entity
          and emptied.get(const.CONF_UPPER_FAN_ENTITY, entity) is None, f"{fanned.get(const.CONF_UPPER_FAN_ENTITY)} {emptied.get(const.CONF_UPPER_FAN_ENTITY)}")


async def options_find_setting():
    R.section("options: the find page opens a setting's own page (#4244)")
    await with_catalogue(options_catalogue("en"), _find_setting_walk)


async def _find_setting_walk():
    flow, entry, hass = fresh_options()
    before = (dict(entry.data), dict(entry.options))
    settings = index_of(flow)
    shown = await flow.async_step_find_setting(None)
    check("opt_find_setting", "happy", "the find page is a form whose one field is a select taking free text",
          shows(shown, "find_setting")
          and shown["data_schema"].schema[settings_index.FIND_FIELD].config.get("custom_value") is True)
    target = next(s for s in settings if s.step == "hot_water_tank")
    picked = await submit(flow, "find_setting", {settings_index.FIND_FIELD: f"{target.step}/{target.key}"})
    # A menu row is routed by the flow manager to the step it names, called with no input.
    opened = await getattr(flow, f"async_step_{next(iter(picked.get('menu_options', {'none': ''})))}")(None)
    direct = await flow.async_step_hot_water_tank(None)
    check("opt_find_setting", "happy",
          "a picked setting lists its one page, naming it, and that row opens the form its menu opens",
          shows_menu(picked, "find_setting") and list(picked["menu_options"]) == ["hot_water_tank"]
          and target.label in picked["menu_options"]["hot_water_tank"]
          and shows(opened, "hot_water_tank") and rendered_keys(opened) == rendered_keys(direct),
          str(picked.get("menu_options")))
    one = next(s for s in settings if len({t.step for t in settings_index.matches(settings, s.label)}) == 1)
    found = await submit(flow, "find_setting", {settings_index.FIND_FIELD: one.label.upper()})
    check("opt_find_setting", "happy", "free text matching one page lists that page alone, case-folded",
          shows_menu(found, "find_setting") and list(found.get("menu_options", {})) == [one.step],
          f"{one.label!r} -> {found.get('menu_options')}")
    word = "temperature"
    pages = list(dict.fromkeys(s.step for s in settings_index.matches(settings, word)))
    several = await submit(flow, "find_setting", {settings_index.FIND_FIELD: word})
    check("opt_find_setting", "happy", "free text matching several pages lists exactly those pages",
          shows_menu(several, "find_setting") and list(several.get("menu_options", {})) == pages and len(pages) > 1,
          f"{list(several.get('menu_options', {}))} want {pages}")
    none = await submit(flow, "find_setting", {settings_index.FIND_FIELD: "qqzzxx"})
    check("opt_find_setting", "error", "text matching nothing re-shows the form with the no-match error",
          shows(none, "find_setting") and none.get("errors") == {"base": "no_setting_found"})
    back = await submit(flow, "find_setting", {settings_index.FIND_FIELD: "  "})
    check("opt_find_setting", "happy", "an empty submit returns to the first menu", shows_menu(back, "init"))
    check("opt_find_setting", "happy", "finding, opening and leaving writes nothing to the entry",
          (dict(entry.data), dict(entry.options)) == before and not hass.config_entries.updated)
    description = next(s for s in settings if s.description and s.description.casefold() not in s.label.casefold())
    probe = description.description.split(".")[0][:40]
    check("opt_find_setting", "happy", "free text is matched against descriptions and keys too",
          description in settings_index.matches(settings, probe)
          and any(s.key == "dhw_setpoint" for s in settings_index.matches(settings, "DHW_SETPOINT")))
    # The no-match error recovered on the same flow: a picked setting, saved.
    await recover(flow, "find_setting", {settings_index.FIND_FIELD: "tuning/price_weight"},
                  (("tuning", SAVE_CLOSE),))


async def options_all_settings():
    R.section("options: every setting as text, redacted (#4244)")
    flow, entry, hass = fresh_options(pre_options={const.CONF_INDOOR_TEMP_ENTITY: None})
    before = (dict(entry.data), dict(entry.options))
    page = await flow.async_step_all_settings(None)
    text, lines = text_lines(page)
    check("opt_all_settings", "happy", "the text page is a form with no field, its text in a fenced block",
          shows(page, "all_settings") and not page["data_schema"].schema and text.startswith("```text\n")
          and text.endswith("\n```"))
    check("opt_all_settings", "happy", "an unmapped optional slot reads empty, not dropped",
          lines.get(const.CONF_INDOOR_TEMP_ENTITY, "").endswith(f"[{const.CONF_INDOOR_TEMP_ENTITY}]: "),
          lines.get(const.CONF_INDOOR_TEMP_ENTITY, "absent"))
    mapped, *_ = fresh_options(pre_options={const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"})
    _t, mapped_lines = text_lines(await mapped.async_step_all_settings(None))
    check("opt_all_settings", "happy", "a mapped slot reads its entity id",
          mapped_lines.get(const.CONF_INDOOR_TEMP_ENTITY, "").endswith(": sensor.indoor"))
    left = await submit(flow, "all_settings", {})
    check("opt_all_settings", "happy", "a submit returns to its menu and writes nothing",
          shows_menu(left, "menu_overview_setup") and (dict(entry.data), dict(entry.options)) == before
          and not hass.config_entries.updated)
    # A probe suggestion is shown in an empty slot, never taken as its value.
    buffered = fresh_options(pre_options={const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer_probe"})[0]
    suggested = {key for page in [p.step for p in config_flow._OPTION_PAGES]
                 if any(r.step == page for r in config_flow._OPTION_FIELDS)
                 for marker, _w in _presented_fields((await getattr(buffered, f"async_step_{page}")(None))["data_schema"])
                 if (getattr(marker, "description", None) or {}).get("suggested_value") == "sensor.buffer_probe"
                 for key in [str(marker)] if key != const.CONF_BUFFER_TANK_TEMP_ENTITY}
    values = {s.key: s.value for s in index_of(buffered)}
    check("opt_all_settings", "happy", "a slot showing a probe suggestion reads empty (the suggestion is shown on its page)",
          suggested and all(values.get(k) == "" for k in suggested), f"{suggested} -> {[values.get(k) for k in suggested]}")
    # A text or choice nobody saved prints what its row falls back to; a time the
    # user emptied prints empty, so the two read apart in a support request.
    rows = [r for r in config_flow._OPTION_FIELDS if isinstance(r.default, setting_ranges.Suggested)]
    fallback = {r.key: r.default.fallback for r in rows if r.default.fallback not in (None, "")}
    unsaved = FakeEntry(data={k: v for k, v in BASE_ENTRY_DATA.items() if k not in fallback})
    fresh = {s.key: s.value for s in index_of(options_over(unsaved, FakeHass()))}
    check("opt_all_settings", "happy", "a setting nobody saved prints the value its page pre-fills",
          fallback.get(const.CONF_DHW_WINDOWS) == const.DEFAULT_DHW_WINDOWS
          and all(fresh.get(k) == settings_index._text(v) for k, v in fallback.items()),
          f"{ {k: (v, fresh.get(k)) for k, v in fallback.items()} }")
    cleared = {s.key: s.value for s in index_of(fresh_options(pre_options={const.CONF_DHW_WINDOWS: ""})[0])}
    check("opt_all_settings", "happy", "hot water times the user emptied print empty, not the default times",
          cleared.get(const.CONF_DHW_WINDOWS) == "", f"{cleared.get(const.CONF_DHW_WINDOWS)!r}")
    # A stored empty value is no setting: its line reads what the page
    # pre-fills, as an unset key does (settings_index._raw's empty branch).
    unset = {s.key: s.value for s in index_of(fresh_options()[0])}[const.CONF_PEAK_TARIFF_WINDOW]
    emptied = {repr(empty): {s.key: s.value for s in index_of(
        fresh_options(pre_options={const.CONF_PEAK_TARIFF_WINDOW: empty})[0])}[const.CONF_PEAK_TARIFF_WINDOW]
        for empty in ("", [], {})}
    check("opt_all_settings", "happy", "a stored empty value reads the pre-filled default, as an unset key does",
          unset != "" and set(emptied.values()) == {unset}, f"unset {unset!r} -> {emptied}")


async def options_settings_index_languages():
    R.section("options: labels, page titles and sections in each shipped language (#4244)")
    flow, *_ = fresh_options()
    off = {}
    for lang in ("en", *TRANSLATED_LANGS):
        catalogue = options_catalogue(lang)
        settings = index_of(flow, catalogue)
        base = f"component.{const.DOMAIN}.options.step."
        bad = [s.key for s in settings
               if s.page != catalogue.get(f"{base}{s.step}.title")
               or s.label != catalogue.get(f"{base}{s.step}.sections.{s.section and next(k for k, v in catalogue.items() if k.startswith(f'{base}{s.step}.sections.') and k.endswith('.name') and v == s.section).split('.')[-2]}.data.{s.key}"
                                           if s.section else f"{base}{s.step}.data.{s.key}")]
        if bad:
            off[lang] = bad[:5]
        page = await with_catalogue(catalogue, lambda: flow.async_step_all_settings(None))
        menu = await with_catalogue(catalogue, lambda: flow.async_step_menu_overview_setup(None))
        if catalogue[f"{base}all_settings.title"] not in menu["menu_options"].values() or settings[0].page not in page[
                "description_placeholders"][settings_index.TEXT_PLACEHOLDER]:
            off.setdefault(lang, []).append("menu or text")
    check("opt_all_settings", "happy", "in every shipped language each label and page title is that catalogue's",
          not off, str(off))
    catalogue = options_catalogue("fi")
    first = index_of(flow, catalogue)[0]
    dropped = {k: v for k, v in catalogue.items() if not k.endswith(f".data.{first.key}")}
    fallen = index_of(flow, dropped)[0]
    check("opt_all_settings", "happy", "a missing label falls back to the key, never raising",
          fallen.label == first.key and first.label != first.key)
    failing = await with_catalogue(RuntimeError("no catalogue"), lambda: flow.async_step_all_settings(None))
    check("opt_all_settings", "error", "a failed translation load still renders the text, in the registry's own labels",
          shows(failing, "all_settings"), str(failing.get("type")))


async def options_settings_index_private():
    """The token, the entry name, the location, person ids and the home
    coordinates a default pre-fills appear nowhere: not in the text, not in a
    find option label, not in any index value."""
    R.section("options: what the text and the find page print is redacted (#4244)")
    token, name, person = "tok-SECRET-4244-abcdef", "Villa Kallioniemi", "person.anna_secret"
    stored = {"latitude": 61.234567, "longitude": 23.765432}
    leaks = {}

    async def printed(flow):
        text = text_lines(await flow.async_step_all_settings(None))[0]
        form = await flow.async_step_find_setting(None)
        labels = " ".join(o["label"] for o in form["data_schema"].schema[settings_index.FIND_FIELD].config["options"])
        return text, labels, " ".join(s.value for s in index_of(flow))

    flow, entry, _ = fresh_options(pre_options={
        const.CONF_TIBBER_TOKEN: token, const.CONF_AWAY_PRESENCE_ENTITY: person,
        const.CONF_SOLAR_LOCATION: stored})
    entry.data = {**entry.data, "name": name}
    for where, blob in zip(("text", "labels", "values"), await printed(flow)):
        found = [secret for secret in (token, name, person, "61.234567", "23.765432") if secret in blob]
        if found:
            leaks[f"stored/{where}"] = found
    for coordinates in ((60.987654, 24.123456), (60.5, 24.1)):
        flow, entry, hass = fresh_options(pre_options={
            const.CONF_SOLAR_LOCATION: None,
            # A second line carrying the home latitude: removed by the value pass.
            const.CONF_MODBUS_PREFILL_PREFIX: f"hp{coordinates[0]}"})
        hass.config.latitude, hass.config.longitude = coordinates
        text, labels, values = await printed(flow)
        line = text_lines(await flow.async_step_all_settings(None))[1].get(const.CONF_SOLAR_LOCATION, "absent")
        # The key pass: the solar line is redacted whatever the length of its numbers.
        if not line.endswith(": **REDACTED**") or any(str(c) in line or str(c) in labels for c in coordinates):
            leaks[f"home {coordinates}/solar line"] = line
        # The value pass, at or above LEAK_MIN_CHARS: no other line keeps them either.
        if len(str(coordinates[0])) >= 6 and any(str(c) in blob for c in coordinates for blob in (text, values)):
            leaks[f"home {coordinates}/other lines"] = [str(c) for c in coordinates if str(c) in text + values]
    check("opt_all_settings", "happy",
          "no token, entry name, person id, stored location or home coordinate is printed, short or long",
          not leaks, str(leaks))
    # The value pass renames a key holding a private value: an entry name that
    # is part of an option key, or of the payload's own key, still opens both
    # pages, each value read back unchanged. The name above, part of no key,
    # is the null control.
    plain = {s.key: s.value for s in index_of(fresh_options()[0])}
    misread = {}
    for part in ("comfort", "pump_power", "heat_pump", "settings"):
        flow, entry, _ = fresh_options()
        entry.data = {**entry.data, "name": part}
        try:
            await flow.async_step_all_settings(None)
            await flow.async_step_find_setting(None)
            values = {s.key: s.value for s in index_of(flow)}
        except KeyError as err:
            misread[part] = repr(err)
            continue
        renamed = [key for key in plain if part in key]
        if not renamed and part != "settings" or any(values[key] != plain[key] for key in renamed):
            misread[part] = {key: (plain[key], values[key]) for key in renamed}
    check("opt_all_settings", "happy",
          "an entry name inside a key opens both pages and reads every value back by position",
          not misread, str(misread))
    # Decision 7's "next source": a default computed from hass or from a
    # redacted key, printed under an ordinary key on another line. With the
    # solar row removed, the home coordinates reach the private set only as
    # themselves, and a planted redacted default only through the printed map.
    real = config_flow._OPTION_FIELDS
    text_widget = selector.TextSelector(selector.TextSelectorConfig())
    planted = "zz-planted-4244"
    computed, drawn = config_flow._WORKED_OUT, {
        "home_echo": lambda cur, hass: f"near {hass.config.latitude}",
        "latitude": lambda cur, hass: planted,
        "planted_echo": lambda cur, hass: f"copy {planted}"}
    config_flow._WORKED_OUT = {**computed, **drawn}
    config_flow._OPTION_FIELDS = (*(r for r in real if r.key != const.CONF_SOLAR_LOCATION), *(
        config_flow._F("solar_pv", key, config_flow.Computed(key), text_widget) for key in drawn))
    try:
        flow, _entry, hass = fresh_options()
        hass.config.latitude = 60.987654
        text = text_lines(await flow.async_step_all_settings(None))[0]
    finally:
        config_flow._OPTION_FIELDS, config_flow._WORKED_OUT = real, computed
    check("opt_all_settings", "happy",
          "a default drawn from the home coordinates or from a redacted key is removed from every line",
          "[home_echo]: near **REDACTED**" in text and "[planted_echo]: copy **REDACTED**" in text
          and "60.987654" not in text and planted not in text and "[latitude]: **REDACTED**" in text,
          " | ".join(line for line in text.splitlines() if "echo" in line or "[latitude]" in line))


async def options_settings_index_perturbed():
    """The harness moves under its perturbations: a dropped registry row
    leaves the index and the text; one changed value changes one line."""
    R.section("options: the settings index follows the registry and the stored values (#4244)")
    flow, *_ = fresh_options()
    base_text = text_lines(await flow.async_step_all_settings(None))[0]
    real = config_flow._OPTION_FIELDS
    dropped = next(r for r in real if r.step == "comfort" and r.when is None and r.default is not config_flow.DYNAMIC)
    config_flow._OPTION_FIELDS = tuple(r for r in real if r is not dropped)
    try:
        cut_text, cut_lines = text_lines(await flow.async_step_all_settings(None))
        cut_keys = {s.key for s in index_of(flow) if s.step == "comfort"}
    finally:
        config_flow._OPTION_FIELDS = real
    check("opt_all_settings", "happy", "a row dropped from the registry leaves the index and the text",
          dropped.key not in cut_keys and f"[{dropped.key}]" not in cut_text and f"[{dropped.key}]" in base_text)
    changed, *_ = fresh_options(pre_options={const.CONF_DHW_SETPOINT: 52.5})
    new_text = text_lines(await changed.async_step_all_settings(None))[0]
    diff = [(a, b) for a, b in zip(base_text.splitlines(), new_text.splitlines(), strict=True) if a != b]
    check("opt_all_settings", "happy", "one changed option changes its own line and no other",
          len(diff) == 1 and diff[0][1].endswith(f"[{const.CONF_DHW_SETPOINT}]: 52.5"), str(diff))


async def options_settings_text_layout():
    """The text page's headings, a non-ASCII value, and a failed load's log."""
    R.section("options: the text page's page and section headings (#4244)")
    room = "sensor.kök_värme"
    flow, *_ = fresh_options(pre_options={const.CONF_ROOM_TEMPERATURE_ENTITIES: [room]})
    catalogue = options_catalogue("en")
    text, lines = text_lines(await with_catalogue(catalogue, lambda: flow.async_step_all_settings(None)))
    base = f"component.{const.DOMAIN}.options.step."
    nodes = config_flow._MENU_NODES

    def trail(step):
        out = []
        while (parent := settings_index.parent_of(nodes, step)) != "init":
            out.append(catalogue[f"{base}{parent}.menu_options.{step}"])
            step = parent
        out.append(catalogue[f"{base}init.menu_options.{step}"])
        return out[:0:-1]

    want, page, section = [], None, None
    for s in index_of(flow, catalogue):
        if s.step != page:
            page, section = s.step, None
            title = catalogue[f"{base}{s.step}.title"]
            want.append("# " + " > ".join([*trail(s.step), title]))
        if s.section and s.section != section:
            section = s.section
            want.append(f"## {s.section}")
    got = [line for line in text.splitlines() if line.startswith("#")]
    check("opt_all_settings", "happy",
          "one heading per page, behind its menu path, and one per section, in order",
          got == want
          and "# Savings, grid & solar > Grid tariffs & fuse protection > Grid peak tariff" in got
          and "# Comfort & hot water > Comfort and temperatures" in got
          and any(line.startswith("## ") for line in got), f"{len(got)} vs {len(want)}: {got[:4]}")
    check("opt_all_settings", "happy", "a non-ASCII value prints as written, not escaped",
          lines.get(const.CONF_ROOM_TEMPERATURE_ENTITIES, "").endswith(f'["{room}"]'),
          lines.get(const.CONF_ROOM_TEMPERATURE_ENTITIES, "absent"))
    records = []
    handler = logging.Handler(logging.DEBUG)
    handler.emit = records.append
    logger = logging.getLogger(settings_index.__name__)
    logger.addHandler(handler)
    level = logger.level
    logger.setLevel(logging.DEBUG)
    try:
        await with_catalogue(RuntimeError("no catalogue"), lambda: flow.async_step_all_settings(None))
    finally:
        logger.removeHandler(handler)
        logger.setLevel(level)
    check("opt_all_settings", "error", "a failed translation load is logged with its traceback",
          any(r.exc_info and isinstance(r.exc_info[1], RuntimeError) for r in records), str(len(records)))


async def options_settings_index_optional_slots():
    """Every optional entity slot, absent and mapped, on the base install:
    a slot its page shows is listed both ways (empty / its entity id), one
    its page hides is listed neither way; none is dropped or invented. An away
    option's entity prints redacted, as Download diagnostics prints it."""
    from heatpump_optimizer.diagnostics import AWAY_ENTITY_KEYS, REDACTED

    R.section("options: every optional entity slot, absent and mapped (#4244, D12)")
    slots = tuple(dict.fromkeys(row.key for row in config_flow._OPTION_FIELDS if row.default is config_flow.STORED))
    wrong = {}
    for key in slots:
        absent = fresh_options(pre_options={key: None})[0]
        mapped = fresh_options(pre_options={key: f"sensor.probe_{key}"})[0]
        rows = {}
        for arm, flow in (("absent", absent), ("mapped", mapped)):
            shown = set()
            for page in {r.step for r in config_flow._OPTION_FIELDS if r.key == key}:
                shown |= rendered_keys(await getattr(flow, f"async_step_{page}")(None))
            _t, lines = text_lines(await flow.async_step_all_settings(None))
            values = [s.value for s in index_of(flow) if s.key == key]
            rows[arm] = (key in shown, key in lines, values)
        want_absent = (rows["absent"][0], rows["absent"][0], [""] if rows["absent"][0] else [])
        printed = REDACTED if key in AWAY_ENTITY_KEYS else f"sensor.probe_{key}"
        want_mapped = (rows["mapped"][0], rows["mapped"][0], [printed] if rows["mapped"][0] else [])
        if rows["absent"] != want_absent or rows["mapped"] != want_mapped:
            wrong[key] = rows
    check("opt_all_settings", "happy",
          f"each of the {len(slots)} optional entity slots: listed exactly when its page shows it, "
          "empty when absent and its entity id when mapped",
          not wrong and len(slots) > 20, str(wrong)[:600])


async def scenario_savings_flow_checks():
    """R11-OWNER-SCENARIO-SAVINGS setup, options (N10), selector (N15), decline & EntryConfig (N13/N17)."""
    import json
    from homeassistant.helpers import entity_registry as er, storage as ha_storage
    from heatpump_optimizer import entry_config, scenario_offer

    R.section("scenario savings: setup, options, selector, validation & decline")
    # 1. Unticked user step strips scenario_* keys, writes zero store files, preserves FIRST_SCREEN + USER_SENSORS
    ha_storage._DISK.clear()
    hass = FakeHass()
    flow = fresh_flow(hass)
    r_user = await submit_user(flow, {**FIRST_SCREEN, const.CONF_SCENARIO_SAVINGS_ENABLED: False})
    r_sens = await submit(flow, "user_sensors", USER_SENSORS)
    check(
        "scenario_setup",
        "happy",
        "unticked user step skips scenario_savings, matches FULL_FIRST_SCREEN and writes no store",
        shows_menu(r_sens, "finish_setup")
        and flow._data == FULL_FIRST_SCREEN
        and f"{const.DOMAIN}_scenario_offer" not in ha_storage._DISK,
        f"data={flow._data!r} disk={list(ha_storage._DISK)!r}",
    )

    # Direct async_step_scenario_savings(None) on empty _data resolves currency & defaults False (N7)
    dflt_flow = fresh_flow(FakeHass())
    r_direct = await dflt_flow.async_step_scenario_savings(None)
    check(
        "scenario_setup",
        "happy",
        "async_step_scenario_savings(None) renders on empty _data with enabled=False",
        shows(r_direct, "scenario_savings")
        and r_direct.get("description_placeholders", {}).get("currency") == "SEK",
        repr(r_direct.get("description_placeholders")),
    )
    # The setup form saves through its own menu, so it carries no options-page after-save field; the
    # options page built by the same _page_schema does (the null control).
    setup_keys = {str(k) for k in r_direct["data_schema"].schema}
    options_keys = {str(k) for k in config_flow._page_schema("scenario_savings", {}, FakeHass()).schema}
    check(
        "scenario_setup",
        "happy",
        "the setup scenario_savings form omits the after-save field the options page appends",
        const.CONF_AFTER_SAVE not in setup_keys and const.CONF_AFTER_SAVE in options_keys,
        f"setup={sorted(setup_keys)!r} options={sorted(options_keys)!r}",
    )

    # D17-s2-01: the first setup judges a scenario entity against the price entity the first page
    # chose, which the entry does not hold yet, never against the instance's own currency (SEK).
    judged, recovered = {}, []
    for feed, declared, factor in (("EUR", "EUR", 1.0), ("EUR", "SEK", 1.0), ("NOK", "NOK", 1.0), ("NOK", "SEK", 1.0),
                                   ("SEK", "SEK", 1.0), ("SEK", "EUR", 1.0), ("EUR", "SEK", 0.09)):
        hass_c = FakeHass()
        rows = price_hass().states.get("sensor.prices_ok").attributes["raw_today"]  # both pages read the series (#4463)
        hass_c.states.set("sensor.feed", FakeState("0.5", attributes={"unit_of_measurement": f"{feed}/kWh", "raw_today": rows}))
        hass_c.states.set("sensor.scen", FakeState("0.4", attributes={"unit_of_measurement": f"{declared}/kWh", "raw_today": rows}))
        flow_c = fresh_flow(hass_c)
        r_c = await submit_user(flow_c, {
            "name": "Heat Pump Optimizer", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
            const.CONF_PRICE_ENTITY: "sensor.feed", const.CONF_WEATHER_ENTITY: "weather.home",
            const.CONF_SCENARIO_SAVINGS_ENABLED: True})
        shown = r_c.get("description_placeholders", {}).get("currency")
        r_c = await submit(flow_c, "scenario_savings", {
            const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
            const.CONF_SCENARIO_ENTITY: "sensor.scen", const.CONF_SCENARIO_CURRENCY_FACTOR: factor})
        judged[feed, declared, factor] = (shown, shows(r_c, "user_sensors"), (r_c.get("errors") or {}).get(
            const.CONF_SCENARIO_CURRENCY_FACTOR))
        if r_c.get("errors"):  # the entity stands once its factor is given
            r_c = await recover(flow_c, "scenario_savings", {
                const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
                const.CONF_SCENARIO_ENTITY: "sensor.scen", const.CONF_SCENARIO_CURRENCY_FACTOR: 0.09}, USER_FINISH)
            recovered.append(r_c.get("type") == "create_entry")
    check(
        "scenario_setup",
        "happy",
        "the setup step judges a scenario entity's currency against the first page's price entity (D17-s2-01)",
        judged == {k: (k[0], *((True, None) if k[0] == k[1] or k[2] != 1.0 else (False, "scenario_currency_mismatch")))
                   for k in judged} and recovered == [True] * 3,
        f"{judged!r} recovered={recovered}",
    )

    # 2. Ticked user step reaches scenario_savings; submitting False declines both and skips field validation (N15)
    ha_storage._DISK.clear()
    hass2 = FakeHass()
    flow2 = fresh_flow(hass2)
    r2_u = await submit_user(flow2, {**FIRST_SCREEN, const.CONF_SCENARIO_SAVINGS_ENABLED: True})
    check("scenario_setup", "happy", "ticked user step opens scenario_savings", shows(r2_u, "scenario_savings"), str(r2_u.get("step_id")))
    r2_s = await submit(
        flow2,
        "scenario_savings",
        {
            const.CONF_SCENARIO_SAVINGS_ENABLED: False,
            const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
            const.CONF_SCENARIO_CURRENCY_FACTOR: 1.0,
        },
    )
    offer2 = json.loads(ha_storage._DISK.get(f"{const.DOMAIN}_scenario_offer", "{}"))
    offer2_data = offer2.get("data", offer2)
    check(
        "scenario_setup",
        "happy",
        "declining in setup skips scenario validation, strips keys, writes install+connect declined",
        shows(r2_s, "user_sensors")
        and const.CONF_SCENARIO_SAVINGS_ENABLED not in flow2._data
        and offer2_data.get("install_declined") is True
        and offer2_data.get("connect_declined") is True,
        f"step={r2_s.get('step_id')} offer={offer2!r}",
    )

    # 3. OptionsFlow explicit async_step_scenario_savings (N10) & template/external selector rules (N15)
    ha_storage._DISK.clear()
    hass3 = FakeHass()
    er3 = er.async_get(hass3)
    er3.add("sensor.nw_status", unique_id="nw1_status", config_entry_id="nw1", platform="nuclear_whatif")
    er3.add("sensor.nw_actual", unique_id="nw1_se3_actual", config_entry_id="nw1", platform="nuclear_whatif")
    er3.add("sensor.nw_se3", unique_id="nw1_se3_nuclear", config_entry_id="nw1", platform="nuclear_whatif")
    hass3.states.set("sensor.nw_actual", FakeState("10", attributes={"unit_of_measurement": "EUR/MWh", "hypothetical": False}))
    hass3.states.set("sensor.nw_se3", FakeState("25", attributes={
        "unit_of_measurement": "EUR/MWh", "hypothetical": True, "today": [{"start": "2026-12-01T00:00:00+00:00", "value": 25.0}]}))

    entry_tpl = FakeEntry(data={}, options={const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_TEMPLATE})
    opt_tpl = options_over(entry_tpl, hass3)
    r_open_tpl = await opt_tpl.async_step_scenario_savings(None)
    ent_sel = {str(k): v for k, v in r_open_tpl["data_schema"].schema.items()}[const.CONF_SCENARIO_ENTITY]
    # N15: initial/saved template keeps unrestricted sensor filter so one-submit switch works
    check(
        "opt_scenario_savings",
        "happy",
        "saved template source keeps scenario_entity selector at sensor filter without integration restriction",
        ent_sel.config.get("filter") == [{"domain": ["sensor"]}],
        repr(ent_sel.config),
    )

    # Untouched False -> False save writes NO scenario_offer file (A5 parity)
    r_untouched = await submit(opt_tpl, "scenario_savings", {const.CONF_SCENARIO_SAVINGS_ENABLED: False})
    check(
        "opt_scenario_savings",
        "happy",
        "untouched False -> False options submit writes no scenario_offer store",
        shows_menu(r_untouched, "menu_savings_energy") and f"{const.DOMAIN}_scenario_offer" not in ha_storage._DISK,
        repr(list(ha_storage._DISK)),
    )

    # Error + recovery checks (each error triple recovered on the same flow!)
    entry_err = FakeEntry(data={}, options={const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL})
    opt_err = options_over(entry_err, hass3)
    r_ext_open = await opt_err.async_step_scenario_savings(None)
    ext_sel = {str(k): v for k, v in r_ext_open["data_schema"].schema.items()}[const.CONF_SCENARIO_ENTITY]
    check(
        "opt_scenario_savings",
        "happy",
        "saved external_integration restricts scenario_entity selector to nuclear_whatif excluding _status/_actual",
        ext_sel.config.get("filter") == [{"domain": ["sensor"], "integration": "nuclear_whatif"}]
        and set(ext_sel.config.get("exclude_entities", [])) >= {"sensor.nw_status", "sensor.nw_actual"},
        repr(ext_sel.config),
    )

    # Refuses StatusSensor / actual
    r_bad_ent = await submit(opt_err, "scenario_savings", {
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
        const.CONF_SCENARIO_ENTITY: "sensor.nw_actual",
        const.CONF_SCENARIO_CURRENCY_FACTOR: 11.0,
    })
    check(
        "opt_scenario_savings",
        "error",
        "submitting non-hypothetical actual sensor fails with scenario_entity_not_price",
        shows(r_bad_ent, "scenario_savings")
        and r_bad_ent.get("errors", {}).get(const.CONF_SCENARIO_ENTITY) == "scenario_entity_not_price",
        repr(r_bad_ent.get("errors")),
    )
    # Refuses currency mismatch at factor == 1.0
    r_bad_cur = await submit(opt_err, "scenario_savings", {
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
        const.CONF_SCENARIO_ENTITY: "sensor.nw_se3",
        const.CONF_SCENARIO_CURRENCY_FACTOR: 1.0,
    })
    check(
        "opt_scenario_savings",
        "error",
        "submitting EUR sensor on SEK feed with factor 1.0 fails with scenario_currency_mismatch",
        shows(r_bad_cur, "scenario_savings")
        and r_bad_cur.get("errors", {}).get(const.CONF_SCENARIO_CURRENCY_FACTOR) == "scenario_currency_mismatch",
        repr(r_bad_cur.get("errors")),
    )
    # Recover on the SAME flow
    r_rec_ok = await submit(opt_err, "scenario_savings", {
        const.CONF_SCENARIO_SAVINGS_ENABLED: True,
        const.CONF_SCENARIO_SOURCE: const.SCENARIO_SOURCE_EXTERNAL,
        const.CONF_SCENARIO_ENTITY: "sensor.nw_se3",
        const.CONF_SCENARIO_CURRENCY_FACTOR: 11.4,
        **SAVE_CLOSE,
    })
    check(
        "opt_scenario_savings",
        "happy",
        "valid nuclear_whatif entity and currency factor recover and save cleanly",
        r_rec_ok.get("type") == "create_entry" and r_rec_ok.get("data", {}).get(const.CONF_SCENARIO_ENTITY) == "sensor.nw_se3",
        repr(r_rec_ok),
    )
    if isinstance(r_rec_ok.get("data"), dict):
        entry_err.options.update(r_rec_ok["data"])

    # Switching True -> False in options persists decline & clears offer placeholder
    turn_off_flow = options_over(entry_err, hass3)
    await turn_off_flow.async_step_scenario_savings(None)
    r_turn_off = await submit(turn_off_flow, "scenario_savings", {const.CONF_SCENARIO_SAVINGS_ENABLED: False})
    offer_after = json.loads(ha_storage._DISK.get(f"{const.DOMAIN}_scenario_offer", "{}"))
    offer_after_d = offer_after.get("data", offer_after)
    check(
        "opt_scenario_savings",
        "happy",
        "True -> False in options stores install_declined & connect_declined",
        shows_menu(r_turn_off, "menu_savings_energy")
        and offer_after_d.get("install_declined") is True
        and offer_after_d.get("connect_declined") is True,
        f"offer={offer_after!r}",
    )

    # Reconfigure leaves scenario options untouched (N7)
    entry_rc = FakeEntry(
        data={**FULL_FIRST_SCREEN},
        options={const.CONF_SCENARIO_SAVINGS_ENABLED: True, const.CONF_SCENARIO_FLAT_PRICE: 1.75},
        unique_id="hpo_rc",
    )
    rc_flow = config_flow.HeatPumpOptimizerConfigFlow()
    rc_flow.hass = FakeHass()
    rc_flow._reconfigure_entry = entry_rc
    rc_u = await submit_user(rc_flow, {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_TIBBER, const.CONF_TIBBER_TOKEN: "tok", const.CONF_WEATHER_ENTITY: "weather.home"})
    check("scenario_setup", "happy", "reconfigure skips user scenario checkbox cleanly", shows(rc_u, "user_sensors"), repr(rc_u))

    # EntryConfig N13 & N17
    ec = entry_config.EntryConfig.from_mapping({
        const.CONF_ENERGY_ENTITY: "sensor.hp_kwh",
        const.CONF_SCENARIO_CURRENCY_FACTOR: 0.0,
        const.CONF_SCENARIO_FLAT_PRICE: float("nan"),
        const.CONF_SCENARIO_SCALE: float("inf"),
        const.CONF_SCENARIO_OFFSET: -0.25,
    })
    check(
        "scenario_setup",
        "happy",
        "EntryConfig parses heat_pump_energy_entity (N17) and repairs scenario numbers (N13)",
        ec.heat_pump_energy_entity == "sensor.hp_kwh"
        and ec.scenario_currency_factor == 1.0
        and ec.scenario_flat_price == 1.0
        and ec.scenario_scale == 1.0
        and ec.scenario_offset == -0.25,
        repr(ec),
    )


#: The setups the topology describes (R11-OWNER-ROLE-SLOT-PICKERS D12 rows),
#: driven beside every install of ``d12_installs``.
_SLOT_PICKER_SETUPS = {
    "single source, no tanks, valve off": {},
    "hybrid source": {const.CONF_HYBRID_SOURCE_ENABLED: True},
    "wood heater": {const.CONF_WOOD_FURNACE_ENABLED: True},
    "two tanks (buffer and hot water)": {const.CONF_DHW_ENABLED: True,
                                         const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer"},
    "mixing valve on": {const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve"},
    # The room-source roles render only for the kind that reads them
    # (R11-ROOM-SOURCE-ROLE-SLOTS): each slot once stored, once instant.
    "room sources, A stored and B instant": {const.CONF_ROOM_SOURCE_A_KIND: "masonry",
                                             const.CONF_ROOM_SOURCE_B_KIND: "air-to-air"},
    "room sources, A instant and B stored": {const.CONF_ROOM_SOURCE_A_KIND: "electric-panel",
                                             const.CONF_ROOM_SOURCE_B_KIND: "stove"},
}


def _picker_domains(widget):
    """(every domain the picker offers, the domains a device-class filter
    narrows, the filters that offer nothing or narrow to no device class)."""
    filters = (getattr(widget, "config", None) or {}).get("filter") or []
    offered = {d for f in filters for d in f.get("domain", [])}
    narrowed = {d for f in filters if f.get("device_class") for d in f.get("domain", [])}
    malformed = [f for f in filters if not f.get("domain") or None in (f.get("device_class") or [])]
    return offered, narrowed, malformed


async def options_slot_pickers_offer_slot_domains():
    """A role slot's options picker offers exactly the domains the diagram may
    assign it (``setup_slots.ASSIGNABLE_KEYS``), on every page of every install,
    and a device class never hides a domain that cannot carry one. The census
    asserts its precondition: every slot was rendered somewhere."""
    R.section("options: each role slot's picker offers the slot's domains (R11-OWNER-ROLE-SLOT-PICKERS, D12)")
    installs = {**d12_installs(), **{f"setup {k}": v for k, v in _SLOT_PICKER_SETUPS.items()}}
    pages = sorted({r.step for r in config_flow._OPTION_FIELDS if r.key in setup_slots.ASSIGNABLE_KEYS})
    seen, wrong, hidden, broken, raised = set(), {}, {}, {}, []
    for name, cfg in [*installs.items(), ("bare_options", None)]:
        flow = bare_options() if cfg is None else fresh_options(pre_options=cfg)[0]
        for page in pages:
            try:
                result = await getattr(flow, f"async_step_{page}")(None)
            except Exception as err:  # noqa: BLE001 - the row under test is "no install raises"
                raised.append(f"{name}/{page}: {err!r}")
                continue
            for marker, widget in _presented_fields(result.get("data_schema")):
                key = str(getattr(marker, "schema", marker))
                if key not in setup_slots.ASSIGNABLE_KEYS:
                    continue
                seen.add(key)
                offered, narrowed, malformed = _picker_domains(widget)
                if malformed:
                    broken[key] = malformed
                if offered != set(setup_slots.ASSIGNABLE_KEYS[key]):
                    wrong[key] = (sorted(offered), sorted(setup_slots.ASSIGNABLE_KEYS[key]))
                if narrowed - config_flow._DEVICE_CLASS_DOMAINS:
                    hidden[key] = sorted(narrowed - config_flow._DEVICE_CLASS_DOMAINS)
    check("opt_slot_pickers", "happy", "every role slot is rendered on some options page of some install",
          seen == set(setup_slots.ASSIGNABLE_KEYS) and not raised,
          f"unrendered={sorted(set(setup_slots.ASSIGNABLE_KEYS) - seen)} {raised}")
    check("opt_slot_pickers", "happy",
          f"over {len(installs) + 1} installs, every slot picker offers exactly the slot's domains",
          not wrong and bool(seen), str(wrong))
    check("opt_slot_pickers", "happy", "no device-class filter covers a domain that cannot carry a device class",
          not hidden and bool(seen), str(hidden))

    check("opt_slot_pickers", "happy", "no slot picker filter is empty or narrows to a missing device class",
          not broken and bool(seen), str(broken))

    # The split itself, by literal: the class stays on the domains that can
    # carry one, and a domain list with none of them is offered unnarrowed.
    split = {
        ("sensor", "number", "input_number"): [{"domain": ["sensor", "number"], "device_class": ["temperature"]},
                                               {"domain": ["input_number"]}],
        ("sensor",): [{"domain": ["sensor"], "device_class": ["temperature"]}],
        ("input_number",): [{"domain": ["input_number"]}],
    }
    off = {d: config_flow._entity_of(list(d), "temperature").config["filter"] for d in split}
    check("opt_slot_pickers", "happy", "a device class narrows exactly the domains that can carry one",
          all(off[d] == split[d] for d in split), str(off))

    # Null control: an entry holding every slot, each in its slot's last
    # domain, reads back unchanged after each page is saved untouched.
    stored = {key: f"{domains[-1]}.slot_{i}" for i, (key, domains) in enumerate(sorted(setup_slots.ASSIGNABLE_KEYS.items()))}
    base = {const.CONF_WOOD_FURNACE_ENABLED: True, **stored}
    moved = {}
    for page in pages:
        flow, entry, _hass = fresh_options(pre_options=base)
        form = await getattr(flow, f"async_step_{page}")(None)
        answers = {str(getattr(m, "schema", m)): (getattr(m, "description", None) or {}).get("suggested_value")
                   for m, _w in _presented_fields(form.get("data_schema"))}
        answers = {k: v for k, v in answers.items() if v is not None}
        result = await submit(flow, page, {**answers, **SAVE_CLOSE})
        after = {**base, **entry.options}
        moved.update({f"{page}/{k}": after.get(k) for k in stored if after.get(k) != stored[k]})
        if result.get("errors"):
            moved[f"{page}/errors"] = result.get("errors")
    check("opt_slot_pickers", "happy", "every stored slot reads back unchanged after each slot page saves untouched",
          not moved, str(moved))


async def a_plant_another_entry_holds_is_refused():
    """#4465: every save of an identity another entry holds stores nothing.

    Setup aborted ``already_configured``; the options pages (both after-save
    choices), reauth and the assign_entity service kept the old unique id and
    wrote the copy.
    """
    from heatpump_optimizer import services
    from homeassistant.data_entry_flow import AbortFlow
    from homeassistant.exceptions import ServiceValidationError

    R.section("config + options: a plant another entry holds is refused")
    common = {const.CONF_TIBBER_TOKEN: "tok-a", const.CONF_WEATHER_ENTITY: "weather.home"}

    def two(**other):
        hass = FakeHass()
        first = {**common, const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a"}
        second = {**first, **other}
        made = [
            FakeEntry(data={const.CONF_TIBBER_TOKEN: cfg[const.CONF_TIBBER_TOKEN]},
                      options={k: v for k, v in cfg.items() if k != const.CONF_TIBBER_TOKEN},
                      entry_id=entry_id, unique_id=config_flow.entry_identity(cfg))
            for entry_id, cfg in (("A", first), ("B", second))
        ]
        hass.config_entries.entries += made
        return hass, made[1]

    async def refused(call):
        try:
            return await call
        except AbortFlow as err:
            return {"type": "abort", "reason": err.reason}

    def stored(entry):
        return dict(entry.data), dict(entry.options), entry.unique_id

    for label, after in (("menu", {}), ("close", SAVE_CLOSE)):
        for switch, held in (("switch.a", True), ("switch.c", False)):
            hass, entry = two(**{const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.b"})
            before = stored(entry)
            flow = options_over(entry, hass)
            await flow.async_step_entities(None)
            result = await refused(flow.async_step_entities(
                {**entry.options, const.CONF_HEAT_PUMP_SWITCH_ENTITY: switch, **after}))
            R.check(
                f"options save ({label}) onto {'another entry' if held else 'a free'} switch "
                f"{'aborts already_configured and stores nothing' if held else 'is stored (null control)'}",
                (result == {"type": "abort", "reason": "already_configured"} and stored(entry) == before) if held
                else (result.get("type") != "abort" and entry.unique_id != before[2]),
                f"{result.get('type')}/{result.get('reason')} {stored(entry)}",
            )

    hass, entry = two(**{const.CONF_TIBBER_TOKEN: "tok-b"})
    before = stored(entry)
    use_good_token()
    flow = fresh_flow(hass)
    flow.context = {"source": "reauth", "entry_id": "B"}
    await flow.async_step_reauth({})
    result = await refused(flow.async_step_reauth_confirm({const.CONF_TIBBER_TOKEN: "tok-a"}))
    R.check("reauth onto another entry's token and plant aborts already_configured and stores nothing",
            result == {"type": "abort", "reason": "already_configured"} and stored(entry) == before, repr(result))

    # The two differ by the switch alone: one shared value makes them one plant,
    # whether one entry already has it or both would get it in this call.
    from homeassistant.config_entries import ConfigEntryState
    from types import SimpleNamespace

    for switch, target, key in (
        ("switch.a", "B", "assign_entity_duplicate"),
        ("switch.c", None, "assign_entity_duplicate"),
        ("switch.c", "B", None),
    ):
        hass, entry = two(**{const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.b"})
        hass.states.set(switch, "on")
        for each in hass.config_entries.entries:
            each.state, each.runtime_data = ConfigEntryState.LOADED, object()
        before = [stored(each) for each in hass.config_entries.entries]
        data = {"key": const.CONF_HEAT_PUMP_SWITCH_ENTITY, "entity_id": switch, **({"entry_id": target} if target else {})}
        try:
            await services.handle_assign_entity(hass, SimpleNamespace(data=data))
            got = None
        except ServiceValidationError as err:
            got = err.translation_key
        after = [stored(each) for each in hass.config_entries.entries]
        R.check(f"assign_entity {switch} on {target or 'every entry'}: {key or 'stored (null control)'}",
                got == key and (after == before) is (key is not None), f"{got} {after}")


# Every writer of a config entry, by enclosing function: how a write that can
# change the plant's identity is judged, or why this one cannot change it.
_ENTRY_WRITERS = {
    ("config_flow.py", "_async_save_reconfigure"): "judged: async_step_user_sensors aborts on a held id first",
    ("config_flow.py", "async_step_reauth_confirm"): "identity_update",
    ("config_flow.py", "_save"): "identity_update",
    ("config_flow.py", "_save_or_menu"): "identity_update",
    ("services.py", "handle_assign_entity"): "identity_update",
    ("__init__.py", "async_migrate_entry"): "the effective mapping keeps its entity slots",
    ("coordinator.py", "_async_rewrite_entry"): "a factory reset keeps the entity slots and the price source",
    ("coordinator.py", "_async_restate_comfort"): "writes the comfort weight and drops its mark",
    ("coordinator.py", "async_set_target_temperature"): "writes the target temperature alone",
    ("coordinator.py", "async_update_thermal_params"): "writes thermal numbers and quiet windows",
    ("debugger.py", "async_command"): "writes the debug-collection switch alone",
    ("repairs.py", "_save_and_reload"): "shared helper for scenario keys and combi_store repair answer",
    ("services.py", "handle_apply_topology"): "writes the layout, plumbing and tank switches",
    ("services.py", "handle_apply_schedule"): "writes schedule keys",
    ("setup_page.py", "_confirm_apply"): "writes one of four thermal/loss numbers and preset disarm; never an entity",
}


def every_entry_writer_is_judged():
    """#4465's class: a new writer of an entry is refused here until it is judged."""
    found = {}
    for path in sorted(pathlib.Path(config_flow.__file__).parent.glob("*.py")):
        for fn in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                names = {getattr(n.func, "attr", getattr(n.func, "id", None)) for n in ast.walk(fn) if isinstance(n, ast.Call)}
                if "async_update_entry" in names:
                    found[(path.name, fn.name)] = "identity_update" in names
    judged = {site for site, how in _ENTRY_WRITERS.items() if how == "identity_update"}
    R.check("entry-writer census: every writer of a config entry judges the plant's identity or says why it cannot change it",
            set(found) == set(_ENTRY_WRITERS) and {site for site, uses in found.items() if uses} == judged,
            f"new={sorted(set(found) - set(_ENTRY_WRITERS))} gone={sorted(set(_ENTRY_WRITERS) - set(found))} "
            f"judged={sorted(site for site, uses in found.items() if uses)}")


    # The factory reset's row above, measured: a plant with every slot set is the same plant after it.
    from heatpump_optimizer import entry_config

    full = {const.CONF_TIBBER_TOKEN: "tok", const.CONF_PRICE_ENTITY: "sensor.p",
            **{key: f"sensor.{key}" for key in config_flow._IDENTITY_ENTITY_KEYS}}
    data, options = entry_config.factory_settings({}, full, two_zone=False, dhw=False, wood=False)
    R.check("a factory reset leaves the plant's identity as it was",
            config_flow.entry_identity({**data, **options}) == config_flow.entry_identity(full), f"{sorted(set(full) - set({**data, **options}))}")


async def tibber_check_failures_are_logged():
    """#4504: a token check that could not be made leaves its kind in the log, never the token."""
    R.section("config: a Tibber token check that fails says why in the log")

    class _Reply:
        def __init__(self, status, body):
            self.status, self._body = status, body

        async def json(self):
            if isinstance(self._body, Exception):
                raise self._body
            return self._body

        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

    class _Session:
        def __init__(self, reply):
            self._reply = reply

        def post(self, *_a, **_k):
            if isinstance(self._reply, Exception):
                raise self._reply
            return self._reply

    class _Sink(logging.Handler):
        def __init__(self):
            super().__init__(logging.DEBUG)
            self.lines = []

        def emit(self, record):
            self.lines.append(record.getMessage() + (record.exc_text or "") + str(record.exc_info or ""))

    secret = "tok-secret-4504"
    logger = logging.getLogger(config_flow.__name__)
    level = logger.level
    for label, reply, verdict, said in (
        ("a network failure", OSError(f"cannot reach {secret}"), "cannot_connect", "OSError"),
        ("a timeout", TimeoutError(), "cannot_connect", "TimeoutError"),
        ("a body that is not JSON", _Reply(200, ValueError(secret)), "cannot_connect", "ValueError"),
        ("a null body", _Reply(200, None), "cannot_connect", "TypeError"),
        ("a server error", _Reply(503, {}), "cannot_connect", "503"),
        ("null control, a good token", _Reply(200, {"data": {}}), "ok", None),
        ("null control, a refused token", _Reply(401, {}), "invalid_auth", None),
    ):
        sink = _Sink()
        logger.addHandler(sink)
        logger.setLevel(logging.DEBUG)
        try:
            with patch.object(config_flow, "async_get_clientsession", lambda *_a, reply=reply, **_k: _Session(reply)):
                got = await config_flow.validate_tibber_token(FakeHass(), secret)
        finally:
            logger.removeHandler(sink)
            logger.setLevel(level)
        R.check(f"token check, {label}: {verdict}, {f'one line naming {said}' if said else 'nothing logged'}, no token",
                got == verdict and len(sink.lines) == (said is not None)
                and all(said in line and secret not in line for line in sink.lines), f"{got} {sink.lines}")


async def page_texts_get_their_values():
    """The gaps in an options page's text: filled by the page's own function, and none for a page without one."""
    async def opened(page):
        entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"})
        try:
            form = await getattr(_options_flow_over(FakeHass(), entry), f"async_step_{page}")()
        except TypeError as err:
            return repr(err)
        return form.get("description_placeholders")

    got = {page: await opened(page) for page in ("hot_water", "comfort")}
    combi = ("store_needed", "store_max", "combi_note")
    R.check("the hot water page's text gets the shortest window from the function the page registers",
            {k: v for k, v in got["hot_water"].items() if k not in combi} == dict(config_flow._WINDOW_PLACEHOLDERS), repr(got))
    R.check("null control: a page registered without values opens, and its text gets none", not got["comfort"], repr(got))


def _shown_values(result):
    """What a form posts untouched: each field's default, else its suggestion."""
    return {
        str(getattr(marker, "schema", marker)): schema_default(result, str(getattr(marker, "schema", marker)))
        for marker, _widget in _presented_fields(result["data_schema"])
        if schema_default(result, str(getattr(marker, "schema", marker))) not in (_NO_DEFAULT, None)
    }


def _another_value(key, shown, widget):
    """A value ``widget`` accepts that is not the ``shown`` one."""
    if isinstance(widget, selector.NumberSelector):
        step, top = widget.config["step"], widget.config["max"]
        step = 0.01 if step == "any" else step
        return shown + step if shown + step <= top else shown - step
    return not shown if isinstance(shown, bool) else "05:30-07:00"


#: The wizard pages ``_wizard_fields`` renders past the first screens.
_HELD_PAGES = ("temperature", "building_extras", "thermal", "zones", "dhw", "weather_sensitivity")


async def wizard_pages_keep_held_answers():
    """#4447, class R12-N12-flow-discards-input: a wizard page presents what the
    wizard holds, so submitting it untouched keeps every earlier answer."""
    R.section("config: every wizard page keeps the answers already given (#4447)")
    seen = {}
    for step in _HELD_PAGES:
        empty = await getattr(fresh_flow(), f"async_step_{step}")(None)
        widgets = {str(getattr(m, "schema", m)): w for m, w in _presented_fields(empty["data_schema"])}
        shipped = {k: v for k, v in _shown_values(empty).items() if k not in ("two_zone", "zone_editor", const.CONF_DHW_ENABLED)}
        held = {k: _another_value(k, v, widgets[k]) for k, v in shipped.items()}
        flow = fresh_flow(data=held)
        page = await getattr(flow, f"async_step_{step}")(None)
        shown = _shown_values(page)
        await submit(flow, step, shown)
        lost = {k: (v, flow._data.get(k)) for k, v in held.items() if flow._data.get(k) != v}
        check(step, "happy", f"{step}: an untouched submit keeps every held answer", held and not lost, f"lost {lost}")
        check(step, "happy", f"null control, {step}: with nothing held the page shows the shipped values",
              all(held[k] != v for k, v in shipped.items()), f"{shipped}")
        order = [r.key for r in (*config_flow._SETUP_FIELDS, *config_flow._OPTION_FIELDS)]
        keys = [k for k in widgets if k in shipped]
        check(step, "happy", f"{step}: fields come in the options pages' order (#4422)",
              keys == sorted(keys, key=order.index), f"{keys}")
        seen[step] = set(widgets)
    asked = await fresh_flow().async_step_dhw(None)
    check("dhw", "happy", "never answered, the hot water question suggests no",
          schema_default(asked, const.CONF_DHW_ENABLED) is False, str(schema_default(asked, const.CONF_DHW_ENABLED)))
    check("thermal", "happy", "the buffer tank is asked beside the heating system, not on the zones page (#4422)",
          const.CONF_BUFFER_TANK_VOLUME in seen["thermal"] - seen["zones"], str(sorted(seen["zones"])))
    for step, bad, code in (
        ("temperature", {**TEMPERATURE_ANSWERS, const.CONF_MIN_TEMP: 22.0, const.CONF_DAY_START_HOUR: 5}, const.CONF_DAY_START_HOUR),
        ("dhw", {**DHW_SCREEN_ANSWERS, const.CONF_DHW_ENABLED: True, const.CONF_DHW_WINDOWS: "nonsense",
                 const.CONF_DHW_TANK_VOLUME: 210.0}, const.CONF_DHW_TANK_VOLUME),
    ):
        flow = fresh_flow()
        refused = await submit(flow, step, bad)
        shown = _shown_values(refused)
        check(step, "error", f"{step}: a refused page shows the submit as typed",
              refused.get("errors") and shown[code] == bad[code]
              and shown.get(const.CONF_DHW_ENABLED) == bad.get(const.CONF_DHW_ENABLED), f"{shown}")
        rest = ((*DHW_FINISH,) if step == "dhw" else (
            ("building_describe", QUESTIONNAIRE_ANSWERS), ("building_extras", EXTRAS_ANSWERS), ("dhw", DHW_SCREEN_ANSWERS), *DHW_FINISH))
        await recover(flow, step, TEMPERATURE_ANSWERS if step == "temperature" else DHW_SCREEN_ANSWERS, rest)
    rows = [r for r in config_flow._OPTION_FIELDS if r.step == "entities_metering"]
    freq = [i for i, r in enumerate(rows) if "freq" in r.key]
    check("opt_entities_metering", "happy", "the compressor frequency fields sit together (#4422)",
          len(freq) == 5 and freq == list(range(freq[0], freq[0] + 5)), str([r.key for r in rows]))


async def _to_hot_water_step(tank_sensor):
    """A real setup walk to the Hot water page, each page before it submitted
    as shown; ``tank_sensor`` picks a tank thermometer on the sensors page."""
    flow = fresh_flow()
    picked = {const.CONF_DHW_TEMP_ENTITY: "sensor.tank"} if tank_sensor else {}
    await submit_first_screen(flow, FIRST_SCREEN, {**USER_SENSORS, **picked})
    result = await flow.async_step_temperature(None)
    for _ in range(8):
        if result.get("type") == "menu":
            result = await flow.async_step_thermal(None)
        elif result.get("step_id") != "dhw":
            result = await submit(flow, result["step_id"], _shown_values(result))
    return flow, result


async def hot_water_step_suggests_what_the_model_runs():
    """The wizard's Hot water page suggests hot water on where the answers held
    already plan it (a tank sensor), so an untouched submit keeps it; the
    page's own defaulted fields still switch nothing on (R9 D12-s3-01)."""
    R.section("config: the hot water page suggests what the answers held already plan")
    from heatpump_optimizer.thermal_model import ThermalParameters

    key = const.CONF_DHW_ENABLED
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    try:
        for label, sensor, typed, want in (
            ("tank sensor, untouched", True, {}, True),
            ("no sensor, untouched", False, {}, False),
            ("tank sensor, unticked", True, {key: False}, False),
        ):
            flow, page = await _to_hot_water_step(sensor)
            await submit(flow, "dhw", {**_shown_values(page), **typed})
            got = (flow._data.get(key), ThermalParameters.from_config(flow._data).dhw_enabled)
            check("dhw", "happy", f"{label}: stored and planned hot water is {want}",
                  page.get("step_id") == "dhw" and got == (want, want), f"{page.get('step_id')} {got}")

        flow, _page = await _to_hot_water_step(True)
        flow._data[key] = False
        again = await flow.async_step_dhw(None)
        check("dhw", "happy", "a stored no beside a tank sensor is suggested back",
              schema_default(again, key) is False, str(schema_default(again, key)))

        flow, page = await _to_hot_water_step(False)
        refused = await submit(flow, "dhw", {**_shown_values(page), key: True, const.CONF_DHW_WINDOWS: "nonsense"})
        check("dhw", "error", "a refused hot water page keeps the typed True",
              bool(refused.get("errors")) and schema_default(refused, key) is True,
              f"{refused.get('errors')} {schema_default(refused, key)}")
        # D17-s2-73: hot water answered off leaves its other fields unread.
        for name, bad in ((const.CONF_DHW_WINDOWS, {const.CONF_DHW_WINDOWS: "nonsense"}),
                          (const.CONF_DHW_MIN_TEMP, {const.CONF_DHW_MIN_TEMP: 50.0, const.CONF_DHW_SETPOINT: 52.0})):
            flow, page = await _to_hot_water_step(True)
            went_on = await submit(flow, "dhw", {**_shown_values(page), key: False, **bad})
            check("dhw", "happy", f"without hot water a faulty {name} neither stops the page nor is stored",
                  not went_on.get("errors") and went_on.get("step_id") == "weather_sensitivity"
                  and flow._data.get(key) is False and name not in flow._data,
                  f"{went_on.get('step_id')} {went_on.get('errors')} {flow._data.get(name)}")
    finally:
        config_flow.async_get_clientsession = real


async def _quick_setup_edit(stored, change, close, clear=()):
    """The Quick setup page over ``stored``, submitted as shown but for ``change``
    and the ``clear``-ed fields: what it suggested, and the config left in force."""
    hass = FakeHass()
    entry = FakeEntry(data={const.CONF_WEATHER_ENTITY: "weather.home"}, options=dict(stored), entry_id="qs")
    hass.config_entries.entries.append(entry)
    flow = options_over(entry, hass)
    shown = _shown_values(await flow.async_step_quick_setup(None))
    posted = {k: v for k, v in {**shown, **change, const.CONF_AFTER_SAVE: close}.items() if k not in clear}
    result = await submit(flow, "quick_setup", posted)
    options = result.get("data") if close == const.AFTER_SAVE_CLOSE else entry.options
    return shown, {**entry.data, **options}


async def quick_setup_takes_every_answer():
    """#4442: Configure's Quick setup suggests what the model runs, stores a
    changed answer in either direction, and writes nothing for the others."""
    R.section("quick setup on Configure: every answer is taken, no unasked one stored (#4442)")
    from heatpump_optimizer import wood_fuel  # noqa: PLC0415

    qs, dhw = config_flow.quick_setup, const.CONF_DHW_ENABLED
    top, bottom, wood = const.CONF_WOOD_TANK_TOP_ENTITY, const.CONF_WOOD_TANK_BOTTOM_ENTITY, const.CONF_WOOD_TANK_VOLUME
    area, furnace = {const.CONF_HEATED_AREA: 200.0}, {qs.FIELD_WOOD_FURNACE: True}
    zones = {const.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, const.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0}
    tank = {const.CONF_DHW_TANK_VOLUME: 200.0}
    probes, zoned = {top: "sensor.t", bottom: "sensor.b"}, const.CONF_TWO_ZONE_MODE
    # name: stored, changed answers, cleared fields, suggestion expected, keys expected after
    cases = {
        "never answered, no hot water, area": ({}, area, (), {qs.FIELD_DHW_TANK: False}, {dhw: None}),
        "never answered, no hot water, wood furnace alone": (
            {}, furnace, (), {qs.FIELD_DHW_TANK: False}, {dhw: None, const.CONF_WOOD_FURNACE_ENABLED: True, wood: None}),
        "a furnace running on its tank probe, never answered, area": (
            {top: "sensor.t"}, area, (), {qs.FIELD_WOOD_FURNACE: True}, {const.CONF_WOOD_FURNACE_ENABLED: None, top: "sensor.t"}),
        "a furnace running on its tank probe, no": (
            {top: "sensor.t"}, {qs.FIELD_WOOD_FURNACE: False}, (), {}, {const.CONF_WOOD_FURNACE_ENABLED: False}),
        "a furnace stored off beside a probe, area": (
            {top: "sensor.t", const.CONF_WOOD_FURNACE_ENABLED: False}, area, (), {qs.FIELD_WOOD_FURNACE: False},
            {const.CONF_WOOD_FURNACE_ENABLED: False}),
        "never answered, hot water yes": ({}, {qs.FIELD_DHW_TANK: True}, (), {}, {dhw: True}),
        "hot water by its tank, area": (tank, area, (), {qs.FIELD_DHW_TANK: True}, {dhw: None}),
        "hot water by its tank, no": (tank, {qs.FIELD_DHW_TANK: False}, (), {}, {dhw: False}),
        "hot water stored off, area": ({dhw: False}, area, (), {qs.FIELD_DHW_TANK: False}, {dhw: False}),
        "auto on two zones, hot water": (
            zones, {qs.FIELD_DHW_TANK: True}, (), {qs.FIELD_TWO_ZONE: True}, {zoned: const.TWO_ZONE_MODE_ON}),
        "auto on one zone, hot water": (
            {}, {qs.FIELD_DHW_TANK: True}, (), {qs.FIELD_TWO_ZONE: False}, {zoned: const.TWO_ZONE_MODE_OFF}),
        "one probe cleared": ({**probes, wood: 800.0}, {}, (top,), {}, {top: None, bottom: "sensor.b", wood: 800.0}),
        "both probes cleared, volume held": ({**probes, wood: 800.0}, {}, (top, bottom), {}, {top: None, bottom: None, wood: 800.0}),
        "both probes cleared, no volume": (
            probes, {}, (top, bottom), {qs.FIELD_WOOD_BUFFER_TANK: True}, {top: None, bottom: None, wood: const.DEFAULT_WOOD_TANK_VOLUME}),
        "null control, untouched": (
            {**tank, **zones, **probes, wood: 800.0}, {}, (), {}, {dhw: None, zoned: None, wood: 800.0, top: "sensor.t",
                                                                  const.CONF_WOOD_FURNACE_ENABLED: None}),
    }
    for name, (stored, change, clear, suggested, after) in cases.items():
        for close in (const.AFTER_SAVE_CLOSE, const.AFTER_SAVE_MENU):
            shown, now = await _quick_setup_edit(stored, change, close, clear)
            runs = config_flow.dhw_enabled_from_config(now)
            wants = {**stored, **change}.get(qs.FIELD_DHW_TANK, config_flow.dhw_enabled_from_config(stored))
            check("opt_quick_setup", "happy", f"{name}, {close}",
                  all(shown[k] is v for k, v in suggested.items())
                  and {k: now.get(k) for k in after} == after and runs is wants
                  and wood_fuel.wood_furnace_on(now) is change.get(qs.FIELD_WOOD_FURNACE, shown[qs.FIELD_WOOD_FURNACE])
                  and qs.suggested_answers(now) == {**{f: shown[f] for f in qs.FIELD_QUESTIONS}, **{
                      f: v for f, v in change.items() if f in qs.FIELD_QUESTIONS}},
                  f"shown={shown} after={ {k: now.get(k) for k in after} } hot water={runs}")
    # A bare post answers no question, so a probe it leaves out is not cleared (#1273).
    flow, entry, _hass = fresh_options(pre_options={**probes, wood: 800.0})
    before = dict(entry.options)
    await submit(flow, "quick_setup", {const.CONF_AFTER_SAVE: const.AFTER_SAVE_MENU})
    check("opt_quick_setup", "happy", "a bare post clears no probe", entry.options == before, f"{entry.options}")


async def price_pages_ask_their_own_field():
    """#4424: the source's own field is required where it is asked, and on
    Reconfigure the other source's stored value can be kept or removed."""
    R.section("config: each price source asks its own field on its own page (#4424)")
    token, sensor, source = const.CONF_TIBBER_TOKEN, const.CONF_PRICE_ENTITY, const.CONF_PRICE_SOURCE
    first = {"name": "x", const.CONF_WEATHER_ENTITY: "weather.home"}
    pages = {const.PRICE_SOURCE_TIBBER: ("price_tibber", token), const.PRICE_SOURCE_ENTITY: ("price_sensor", sensor)}
    held = {token: "tok", sensor: "sensor.prices_ok"}
    real = install_session(config_flow, FakeSession([TIBBER_VIEWER_OK]))
    try:
        user = await fresh_flow().async_step_user(None)
        check("user", "happy", "the first page asks neither source's field",
              not {token, sensor} & schema_keys(user), str(sorted(schema_keys(user))))
        for chosen, (step, own) in pages.items():
            page = await submit(fresh_flow(price_hass()), "user", {**first, source: chosen})
            markers = {str(getattr(m, "schema", m)): type(m) for m in page["data_schema"].schema}
            check(step, "happy", f"a fresh {chosen} setup asks {own} alone, marked required",
                  shows(page, step) and markers == {own: vol.Required} and not page.get("errors"), f"{markers}")
        arms = [(old, new) for old in pages for new in pages if (old, new) != (const.PRICE_SOURCE_TIBBER,) * 2]
        for old, new in arms:
            step, own = pages[new]
            other = sensor if own == token else token
            for clear in (False, True):
                use_good_token()
                hass = price_hass()
                stored = {**first, source: old, **held}
                entry = FakeEntry(data=stored, entry_id="R", unique_id=config_flow.entry_identity(stored))
                hass.config_entries.entries.append(entry)
                flow = fresh_flow(hass)
                flow.context = {"source": "reconfigure", "entry_id": "R"}
                page = await submit(flow, "reconfigure", {**first, source: new})
                shown = rc_suggested(page)
                kept = {own: held[own], **({} if clear else {other: held[other]})}
                done = await submit(flow, step, kept)
                if shows(done, "user_sensors"):
                    done = await submit(flow, "user_sensors", {})
                now = {**entry.data, **entry.options}
                fresh = config_flow.entry_identity({**first, source: new, own: held[own]})
                check(step, "happy", f"{old} to {new}, the other source's {other} {'cleared' if clear else 'left'}",
                      shown == held and done.get("reason") == "reconfigure_successful"
                      and {k: now.get(k) for k in held} == {**dict.fromkeys(held), **kept}
                      and (entry.unique_id == fresh) is clear,
                      f"shown={shown} done={done} now={now}")
        hass = price_hass()
        entry = FakeEntry(data={**first, source: const.PRICE_SOURCE_ENTITY, **held}, entry_id="R")
        hass.config_entries.entries.append(entry)
        flow = fresh_flow(hass)
        flow.context = {"source": "reconfigure", "entry_id": "R"}
        await submit(flow, "reconfigure", {**first, source: const.PRICE_SOURCE_ENTITY})
        refused = await submit(flow, "price_sensor", {sensor: "sensor.indoor_temp"})
        check("price_sensor", "error", "a refused page shows the submit as typed, a cleared token blank",
              refused.get("errors") == {sensor: "price_entity_no_series"}
              and rc_suggested(refused) == {sensor: "sensor.indoor_temp", token: None}, f"{rc_suggested(refused)}")
        await recover(flow, "price_sensor", {sensor: "sensor.prices_ok"}, USER_FINISH)
    finally:
        config_flow.async_get_clientsession = real


async def saved_choices_rewrite_nothing():
    """#4440 and #4435: a DSO product writes its row when it is chosen, not on
    every save, and the pre-fill's first form asks no choice it drops."""
    R.section("options: a stored DSO product keeps later edits; the pre-fill asks no dropped choice (#4440, #4435)")
    product = "ellevio_villa_effekt_2026"
    row = config_flow.grid_fee.apply_catalog(product)
    edited = {k: v for k, v in row.items() if k != const.CONF_DSO_PRODUCT}
    edited[const.CONF_GRID_FEE_RULES] = "= 0.11"
    base = {**GRID_FEES_ANSWERS, const.CONF_DSO_PRODUCT: product}
    flow, entry, _hass = fresh_options(pre_options={**row, const.CONF_DSO_PRODUCT: product})
    await submit(flow, "grid_fees", {**base, const.CONF_GRID_FEE_RULES: edited[const.CONF_GRID_FEE_RULES]})
    check("opt_grid_fees", "happy", "an edit under an unchanged product is kept",
          entry.options.get(const.CONF_GRID_FEE_RULES) == edited[const.CONF_GRID_FEE_RULES], f"{entry.options}")
    flow, entry, _hass = fresh_options()
    await submit(flow, "grid_fees", {**base, const.CONF_GRID_FEE_RULES: edited[const.CONF_GRID_FEE_RULES]})
    check("opt_grid_fees", "happy", "null control: a newly chosen product writes its row over a typed rule",
          entry.options.get(const.CONF_GRID_FEE_RULES) == row[const.CONF_GRID_FEE_RULES] != "= 0.11", f"{entry.options}")
    # The way to a newer row of the same product, as the field's help says.
    flow, entry, _hass = fresh_options(pre_options={**edited, const.CONF_DSO_PRODUCT: product})
    await submit(flow, "grid_fees", {**base, const.CONF_GRID_FEE_RULES: "= 0.11", const.CONF_DSO_PRODUCT: const.DEFAULT_DSO_PRODUCT})
    between = entry.options.get(const.CONF_GRID_FEE_RULES)
    await submit(flow, "grid_fees", {**base, const.CONF_GRID_FEE_RULES: "= 0.11"})
    check("opt_grid_fees", "happy", "none, saved, then the product again writes the product's row anew",
          between == "= 0.11" and entry.options.get(const.CONF_GRID_FEE_RULES) == row[const.CONF_GRID_FEE_RULES],
          f"between={between!r} {entry.options}")
    flow, entry, _hass = fresh_options()
    page = await flow.async_step_modbus_prefill(None)
    after = {str(getattr(m, "schema", m)) for m in page["data_schema"].schema}
    check("opt_modbus_prefill", "happy", "the pre-fill's first form asks no after-saving choice",
          const.CONF_AFTER_SAVE not in after and const.CONF_PREFILL_OFFER in after, f"{sorted(after)}")


async def overview_lists_every_assigned_entity():
    """#4449, class N12-incomplete-enumeration: the review names every entity
    an options page can assign, drawn as a slot or listed after the drawing."""
    R.section("overview: every assigned entity is on the review (#4449)")
    pickers = {}
    for row in config_flow._OPTION_FIELDS:
        if isinstance(row.widget, (selector.EntitySelector, config_flow._EntityByHass)):
            pickers.setdefault(row.key, isinstance(row.widget, selector.EntitySelector) and bool(row.widget.config.get("multiple")))
    assigned = {key: [f"sensor.zz_{key}"] if many else f"sensor.zz_{key}" for key, many in pickers.items()}
    flow, _entry, hass = fresh_options(pre_options={**assigned, const.CONF_WOOD_FURNACE_ENABLED: True})
    text = (await flow.async_step_setup_overview(None))["description_placeholders"]["setup_summary"]
    missing = [key for key in assigned if f"sensor.zz_{key}" not in text]
    check("opt_setup_overview", "happy", "every entity picker's value is on the review",
          len(assigned) > 40 and not missing, f"{len(assigned)} assigned, missing {missing}")
    review = await fresh_flow(data=dict(BASE_ENTRY_DATA)).async_step_setup_overview(None)
    check("setup_overview", "happy", "setup's review is the wizard's last step", review.get("last_step") is True, f"{review}")
    fault = const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES
    labels = {"component.heatpump_optimizer.options.step.entities_pump.data." + fault: "Fault text label"}
    real = config_flow.settings_index.async_get_translations

    async def _labels(_hass, _lang, _category, _domains):
        return labels

    config_flow.settings_index.async_get_translations = _labels
    try:
        for lang, heading in (("en", "Also assigned"), *((code, config_flow.topology._TRANSLATIONS[code]["Also assigned"])
                                                         for code in config_flow.topology._TRANSLATIONS)):
            flow, _entry, hass = fresh_options(pre_options={fault: ["sensor.text_a", "sensor.text_b"]})
            hass.config.language = lang
            text = (await flow.async_step_setup_overview(None))["description_placeholders"]["setup_summary"]
            check("opt_setup_overview", "happy", f"the fault texts are listed under their label, in {lang}",
                  f"{heading}\n  * Fault text label: sensor.text_a, sensor.text_b" in text, text)
    finally:
        config_flow.settings_index.async_get_translations = real
    flow, entry, hass = fresh_options()
    text = (await flow.async_step_setup_overview(None))["description_placeholders"]["setup_summary"]
    drawn = config_flow.topology.render_text_summary(
        config_flow.topology.describe_setup({**entry.data, **entry.options}, hass.config.language))
    check("opt_setup_overview", "happy", "null control: with nothing undrawn the review is the drawing alone",
          text == drawn and "Also assigned" not in text, text)


async def money_fields_take_the_currency():
    """#4416: a money field carries its currency, and a maximum in its scale."""
    R.section("options: every money field is in the instance's currency (#4416)")
    fields = {
        const.CONF_PRICE_SURCHARGE: ("entities", 2, "/kWh"), const.CONF_PV_EXPORT_PRICE: ("solar_pv", 10, "/kWh"),
        const.CONF_PEAK_TARIFF_PRICE: ("grid", 500, "/kW"), const.CONF_CYCLING_COST: ("tuning", 10, ""),
    }
    for currency in ("SEK", "EUR", "HUF"):
        for key, (step, top, per) in fields.items():
            flow, _entry, hass = fresh_options()
            hass.config.currency = currency
            page = await getattr(flow, f"async_step_{step}")(None)
            config = next(w.config for m, w in _presented_fields(page["data_schema"]) if str(getattr(m, "schema", m)) == key)
            scale = config_flow.money_scale(currency)
            check(f"opt_{step}", "happy", f"{key} in {currency}: its unit and a maximum of {top} x {scale:g}",
                  config["max"] == top * scale and config["unit_of_measurement"] == f"{currency}{per}"
                  and (scale > 1) is (currency == "HUF"), f"{config}")


def _browser_post(schema, change):
    """The post of a form with ``change`` typed over what it shows; ``None`` empties a field.

    A browser leaves an empty box out, so what comes back for one is the
    schema's doing: run the result through the form's own schema.
    """
    def fill(level):
        out = {}
        for marker, value in level.schema.items():
            key = str(marker)
            inner = _nested_schema(value)
            if inner is not None:
                out[key] = fill(inner)
                continue
            shown = marker.default() if marker.default is not vol.UNDEFINED else (
                marker.description or {}).get("suggested_value")
            typed = change.get(key, shown)
            if typed is not None and typed != "":
                out[key] = typed
        return out
    return schema(fill(schema))


async def _page_walk(step, stored, *changes):
    """The settings in force after the page's form took each of ``changes`` in turn, or its errors."""
    flow, entry, _ = fresh_options(pre_options=stored)
    form = await getattr(flow, f"async_step_{step}")(None)
    for change in changes:
        form = await submit(flow, step, _browser_post(form["data_schema"], change))
    return {**entry.data, **entry.options} if form.get("type") == "menu" else {"errors": form.get("errors")}


def _number_config(row):
    widget = row.widget.of(FakeHass(), {}) if isinstance(row.widget, config_flow._ByHass) else row.widget
    return widget.config if isinstance(widget, selector.NumberSelector) else None


def _is_text_row(row):
    return row.widget is str or isinstance(row.widget, selector.TextSelector)


def _room_kind(slot, kind):
    return {f"room_source_{slot}_kind": kind, f"room_source_{slot}_surface_entity": f"sensor.surface_{slot}",
            f"room_source_{slot}_power_entity": f"sensor.power_{slot}",
            f"room_source_{slot}_flag_entity": f"binary_sensor.flag_{slot}"}


_HYBRID_ON = {const.CONF_HYBRID_SOURCE_ENABLED: True, const.CONF_MIXING_VALVE_MODE: "manual",
              const.CONF_HYBRID_SOURCE_CAPACITY_KW: 10.0}
_COP_MAP_TEXT = "-7 7\n35 2.5 4.5\n50 2.0 3.5"
_TEXT_VALUES = {
    const.CONF_DHW_WINDOWS: "05:00-07:00", const.CONF_HOLIDAY_DHW_WINDOWS: "08:00-10:00",
    **dict.fromkeys(const.CONF_DHW_WINDOWS_DAY, "06:00-08:00"), const.CONF_COP_MAP: _COP_MAP_TEXT,
    const.CONF_PEAK_TARIFF_MONTHS: "nov-mar", const.CONF_PEAK_TARIFF_HOURS: "07:00-19:00",
    const.CONF_SILENT_MODE_WINDOWS: "22:00-06:00", const.CONF_GRID_FEE_RULES: "06:00-22:00 = 0.5",
    const.CONF_ECL110_DISPLACE_SET_TOPIC: "topic/set", const.CONF_ECL110_COMMAND_TOPIC: "topic/command",
    const.CONF_ECL110_STATE_TOPIC: "topic/state",
}


async def emptied_fields_store_what_their_row_declares():
    """D17-s1-05: an emptied text is stored empty and an emptied number of the building page is unset; the
    two thermal pages keep their numbers, and a field left alone is not touched."""
    section_of = "opt_emptied"
    def number_only_suggested(row):
        return _number_config(row) is not None and (
            row.default is setting_ranges.SUGGESTED or isinstance(row.default, setting_ranges.Suggested))
    texts_ = [r for r in config_flow._OPTION_FIELDS if _is_text_row(r) and r.step != "modbus_prefill"]
    numbers = [r for r in config_flow._OPTION_FIELDS if number_only_suggested(r)]
    seeds = [{}, {const.CONF_WOOD_FURNACE_ENABLED: True}, _HYBRID_ON,
             {**_room_kind("a", "masonry"), **_room_kind("b", "masonry")},
             {**_room_kind("a", "air-to-air"), **_room_kind("b", "air-to-air")}]
    stuck, moved, unseen = {"text": [], "number": [], "thermal": []}, [], []
    driven = dict.fromkeys(stuck, 0)
    for row in texts_ + numbers:
        number = _number_config(row)
        value = _TEXT_VALUES[row.key] if number is None else (number["min"] + number["max"]) / 2
        kind = "text" if number is None else "thermal" if row.step.startswith("thermal_model") else "number"
        stored = next((s for s in ({**seed, row.key: value} for seed in seeds)
                       if row in config_flow._page_rows(row.step, s)), None)
        if stored is None:
            unseen.append(row.key)
            continue
        driven[kind] += 1
        got = await _page_walk(row.step, stored, {row.key: None})
        if "errors" in got or got.get(row.key) != {"text": "", "number": None, "thermal": value}[kind]:
            stuck[kind].append((row.key, got.get("errors", got.get(row.key))))
        after = await _page_walk(row.step, stored, {})
        if any(after.get(k) != v for k, v in stored.items()):
            moved.append(row.key)
    check(section_of, "happy", "every text row and every suggested number row is driven, of all three kinds",
          not unseen and all(driven.values()), f"driven={driven} unseen={unseen}")
    check(section_of, "happy", "an emptied text field is stored empty", not stuck["text"], f"{stuck['text']}")
    check(section_of, "happy", "an emptied number of the building page is unset", not stuck["number"], f"{stuck['number']}")
    check(section_of, "happy", "an emptied number of the thermal pages keeps its value", not stuck["thermal"], f"{stuck['thermal']}")
    check(section_of, "happy", "the same pages submitted untouched keep every stored value", not moved, f"{moved}")

    # No hot water: an emptied window text must not read as a hot-water house.
    hass = FakeHass()
    entry = FakeEntry(data={k: v for k, v in BASE_ENTRY_DATA.items() if "dhw" not in k}, options={})
    hass.config_entries.entries.append(entry)
    flow = options_over(entry, hass)
    before = config_flow.dhw_enabled_from_config({**entry.data})
    form = await flow.async_step_hot_water(None)
    await submit(flow, "hot_water", _browser_post(form["data_schema"], {const.CONF_DHW_WINDOWS: None}))
    check(section_of, "happy", "emptying the times on a house without hot water stores nothing and leaves it off",
          before is False and const.CONF_DHW_WINDOWS not in entry.options
          and config_flow.dhw_enabled_from_config({**entry.data, **entry.options}) is False,
          f"before={before} options={dict(entry.options)}")

    # What counts as emptied is the last form, not the stored settings.
    windows, by_day, holiday = const.CONF_DHW_WINDOWS, const.CONF_DHW_WINDOWS_BY_DAY, const.CONF_HOLIDAY_DHW_WINDOWS
    days = const.CONF_DHW_WINDOWS_DAY
    texts = {k: _TEXT_VALUES[k] for k in (windows, holiday, *days)}
    got = await _page_walk("hot_water", {**texts, by_day: True},
                           {by_day: False, windows: "junk"}, {by_day: True, windows: "05:00-07:00"})
    check(section_of, "happy", "day times survive a refused submit that hid them and a second that shows them again",
          all(got.get(k) == texts[k] for k in days), f"{got.get('errors') or [got.get(k) for k in days]}")
    got = await _page_walk("hot_water", {**texts, by_day: False}, {by_day: True, windows: "junk"},
                           {windows: "05:00-07:00", days[0]: None})
    check(section_of, "happy", "a day field that a refused submit revealed can be emptied, and it alone",
          got.get(days[0]) == "" and got.get(days[1]) == texts[days[1]], f"{got.get('errors') or got.get(days[0])!r}")
    got = await _page_walk("hot_water", {**texts, by_day: True}, {windows: None, holiday: "junk"},
                           {holiday: "08:00-10:00"})
    check(section_of, "happy", "an emptied text stays emptied when another field was refused",
          got.get(windows) == "", f"{got.get('errors') or got.get(windows)!r}")
    got = await _page_walk("hot_water", {**texts, by_day: True}, {by_day: False, days[0]: None})
    check(section_of, "happy", "a day text emptied while its switch goes off keeps its value: the save no longer shows it",
          got.get(days[0]) == texts[days[0]], f"{got.get(days[0])!r}")


async def switched_slots_keep_what_the_form_did_not_show():
    """Turning a switch on never empties a stored sensor the page did not show (tvofi's ruling
    on R12-MOVE-M4-OPTIONS-SCHEMA); one it showed, emptied while its switch goes off, is cleared."""
    switches = [({**_HYBRID_ON, const.CONF_HYBRID_SOURCE_COST: 1.0}, const.CONF_HYBRID_SOURCE_ENABLED, False, True),
                ({}, const.CONF_WOOD_FURNACE_ENABLED, False, True),
                ({const.CONF_SPACE_SETPOINT_ENTITY: "number.setpoint"}, const.CONF_SPACE_SETPOINT_UNIT, "indoor", "flow"),
                *((_room_kind(s, "none"), f"room_source_{s}_kind", "none", kind)
                  for s in "ab" for kind in ("masonry", "air-to-air"))]
    slots = [r for r in config_flow._OPTION_FIELDS if r.default is config_flow.STORED and r.when is not None]
    kinds = {const.CONF_HYBRID_SOURCE_ENABLED: "the hybrid source", const.CONF_WOOD_FURNACE_ENABLED: "the wood furnace",
             const.CONF_SPACE_SETPOINT_UNIT: "a water set-point"}
    cross_page = [
        (const.CONF_ZONE_EMITTERS, {}, {"upper": [{"kind": const.EMITTER_FAN_CONVECTORS}]}),
        (const.CONF_ZONE_EMITTERS, {}, {"lower": [{"kind": const.EMITTER_FAN_CONVECTORS}]}),
    ]
    wrong = {(kind, case): [] for kind in (*kinds.values(), "a room heat source", "fan convectors on another page") for case in ("on", "emptied", "off")}
    driven = {}
    for row in slots:
        value = 45.0 if _number_config(row) else "sensor.stored"
        for base, switch, off, on in switches:
            hidden, shown = {**base, row.key: value, switch: off}, {**base, row.key: value, switch: on}
            if row.when(hidden) or not row.when(shown):
                continue
            kind = driven[row.key] = kinds.get(switch, "a room heat source")
            for case, start, change, want in (("on", hidden, {switch: on}, value),
                                              ("emptied", shown, {switch: off, row.key: None}, None),
                                              ("off", shown, {switch: off}, value)):
                got = await _page_walk(row.step, start, change)
                if "errors" in got or got.get(row.key) != want:
                    wrong[kind, case].append((row.key, got.get("errors", got.get(row.key))))
        if row.key not in driven:
            for switch, off, on in cross_page:
                hidden, shown = {row.key: value, switch: off}, {row.key: value, switch: on}
                if row.when(hidden) or not row.when(shown):
                    continue
                kind = driven[row.key] = "fan convectors on another page"
                for case, start, change, want in (("on", hidden, {}, value),
                                                  ("emptied", shown, {row.key: None}, None),
                                                  ("off", shown, {}, value)):
                    got = await _page_walk(row.step, start, change)
                    if "errors" in got or got.get(row.key) != want:
                        wrong[kind, case].append((row.key, got.get("errors", got.get(row.key))))
    check("opt_slots", "happy", "every entity slot under a switch is driven, and every kind of switch",
          {r.key for r in slots} == set(driven) and {k for k, _ in wrong} == set(driven.values()),
          f"undriven={sorted({r.key for r in slots} - set(driven))}")
    for (kind, case), bad in wrong.items():
        check("opt_slots", "happy", {
            "on": f"turning {kind} on keeps the stored slots its form did not show",
            "emptied": f"a slot emptied while {kind} is turned off is cleared",
            "off": f"turning {kind} off keeps the slots left alone",
        }[case], not bad, f"{bad}")
    # A slot emptied on a refused form stays emptied, though the next form no longer held it.
    wood, top = const.CONF_WOOD_FURNACE_ENABLED, const.CONF_WOOD_TANK_TOP_ENTITY
    flow, entry, _ = fresh_options(pre_options={wood: True, top: "sensor.stored"})
    form = await flow.async_step_building(None)
    first = _browser_post(form["data_schema"], {wood: False, top: None, **_room_kind("a", "masonry"),
                                                "room_source_a_surface_entity": None, "room_source_a_flag_entity": None})
    form = await submit(flow, "building", first)
    refused = bool(form.get("errors"))
    form = await submit(flow, "building", _browser_post(form["data_schema"], {wood: True, "room_source_a_kind": "none"}))
    check("opt_slots", "happy", "a slot emptied on a refused form stays emptied when its switch comes back on",
          refused and form.get("type") == "menu" and entry.options.get(top) is None,
          f"refused={refused} type={form.get('type')} top={entry.options.get(top)!r}")
    # The same refusal when the switch stays off: the cleared slot is absent from both
    # held and shown on the second submit, so _store_emptied must keep slot=None from rendered.
    off_cases = (
        ("wood", {wood: True, top: "sensor.stored"}, wood, False, top, "sensor.stored",
         {**_room_kind("a", "masonry"), "room_source_a_surface_entity": None, "room_source_a_flag_entity": None},
         {"room_source_a_kind": "none"}),
        ("hybrid", {**_HYBRID_ON, const.CONF_HYBRID_SOURCE_COST: 1.0,
                    const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.hy"},
         const.CONF_HYBRID_SOURCE_ENABLED, False, const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY, "binary_sensor.hy",
         {**_room_kind("a", "masonry"), "room_source_a_surface_entity": None, "room_source_a_flag_entity": None},
         {"room_source_a_kind": "none"}),
        ("room_source_a", {**_room_kind("a", "masonry"), "room_source_a_surface_entity": "sensor.surf"},
         "room_source_a_kind", "none", "room_source_a_surface_entity", "sensor.surf",
         {**_room_kind("b", "masonry"), "room_source_b_surface_entity": None, "room_source_b_flag_entity": None},
         {"room_source_b_kind": "none"}),
    )
    for label, pre, switch, off_val, slot, orig, bad, fix in off_cases:
        flow, entry, _ = fresh_options(pre_options=pre)
        form = await flow.async_step_building(None)
        first = _browser_post(form["data_schema"], {switch: off_val, slot: None, **bad})
        form = await submit(flow, "building", first)
        refused = bool(form.get("errors"))
        form = await submit(flow, "building", _browser_post(form["data_schema"], {switch: off_val, **fix}))
        check("opt_slots", "happy", f"{label}: a slot emptied on a refused form stays emptied when its switch stays off",
              refused and form.get("type") == "menu" and slot in entry.options and entry.options[slot] is None,
              f"refused={refused} type={form.get('type')} {slot}={entry.options.get(slot)!r}")
        # Null control: leaving the slot untouched on the refused form preserves it.
        flow, entry, _ = fresh_options(pre_options=pre)
        form = await flow.async_step_building(None)
        first = _browser_post(form["data_schema"], {switch: off_val, **bad})
        form = await submit(flow, "building", first)
        refused = bool(form.get("errors"))
        form = await submit(flow, "building", _browser_post(form["data_schema"], {switch: off_val, **fix}))
        check("opt_slots", "happy", f"{label}: a slot left alone on a refused form keeps its value when its switch stays off",
              refused and form.get("type") == "menu" and entry.options.get(slot) == orig,
              f"refused={refused} type={form.get('type')} {slot}={entry.options.get(slot)!r}")


#: The number rows that are fractions, counts, hours of the day, weights or factors, so show no unit.
_UNITLESS_NUMBERS = frozenset((
    "price_vat", "day_start_hour", "day_end_hour", "day_start_hour_weekend", "day_end_hour_weekend",
    "holiday_day_start_hour", "holiday_day_end_hour", "thermal_bridge_frsi", "greywater_recovery_effectiveness",
    "combi_dhw_effectiveness", "room_source_a_factor", "room_source_b_factor", "heat_pump_cop_nominal",
    "heat_pump_cop_partload_derate", "radiator_power_fraction", "upper_floor_area_ratio", "solar_orientation_factor",
    "price_weight", "comfort_weight", "price_risk_lambda", "compressor_rated_starts", "ecl110_mqtt_qos",
    "heat_curve_persistent_writes_per_day", "solar_heat_gain_coefficient", "wind_sensitivity_factor",
    "rain_heat_loss_multiplier", "peak_tariff_peaks_averaged", "peak_tariff_offpeak_factor", "main_fuse_phases",
    "silent_mode_power_fraction", "scenario_scale", "scenario_currency_factor", "pv_system_efficiency",
    "staleness_max_age_scale",
))


def options_rows_declare_unit_and_clearing():
    """D4-s2-01 and D17-s1-05, on the table: a number states its unit, a text what emptying it stores."""
    rows = config_flow._OPTION_FIELDS

    def undeclared(table):
        return [r.key for r in table if _is_text_row(r) and r.step != "modbus_prefill"
                and getattr(r.default, "emptied", None) != ""]

    def unitless(table):
        return {r.key for r in table if (n := _number_config(r)) and not n.get("unit_of_measurement")}

    text = next(r for r in rows if r.key == const.CONF_HOLIDAY_DHW_WINDOWS)
    check("opt_registry", "happy", "every text row declares what emptying it stores", undeclared(rows) == [], f"{undeclared(rows)}")
    check("opt_registry", "error", "a text row with a plain default is refused by that check",
          undeclared([text._replace(default="")]) == [text.key], "planted")
    check("opt_registry", "happy", "every number row states a unit or is listed as dimensionless, and no listed one is stale",
          unitless(rows) == _UNITLESS_NUMBERS, f"{sorted(unitless(rows) ^ _UNITLESS_NUMBERS)}")
    fee = next(r for r in rows if r.key == const.CONF_PRICE_SURCHARGE)
    planted = [fee._replace(widget=config_flow._number(0.0, 2.0, 0.01)) if r is fee else r for r in rows]
    check("opt_registry", "error", "a price without a unit is refused by that check",
          unitless(planted) - _UNITLESS_NUMBERS == {fee.key}, "planted")
    # The accepted range of each room-source number, as docs/configuration.md's room-source table gives it.
    want = {"surface_coeff": (0, 2), "firing_kwh": (0.5, 200), "burn_hours": (0.1, 12), "decay_hours": (0.1, 48),
            "factor": (0.1, 10), "rated_kw": (0, 50)}
    ranges = {r.key: (n["min"], n["max"]) for r in rows if r.key.startswith("room_source_") and (n := _number_config(r))}
    check("opt_registry", "happy", "both room heat sources accept the documented range of each number",
          ranges == {f"room_source_{slot}_{key}": pair for slot in "ab" for key, pair in want.items()}, f"{ranges}")
    offset = _number_config(next(r for r in rows if r.key == const.CONF_SCENARIO_OFFSET))
    fixed = _number_config(next(r for r in rows if r.key == const.CONF_CONTRACT_FIXED_PRICE))
    check("opt_registry", "happy", "the scenario offset alone reaches below zero, by as much as above it",
          offset["min"] == -offset["max"] < 0 == fixed["min"], f"offset={offset} fixed={fixed}")


async def moved_fields_render_under_their_own_heading():
    """D4-s2-05: frost hold, the flow meters and the heavy-day switch, each in a section named for it."""
    wanted = {
        ("entities", "frost"): {const.CONF_FROST_HOLD, const.CONF_FROST_HOLD_BELOW_C},
        ("entities_metering", "flow"): {const.CONF_FLOW_METER_ENTITY, const.CONF_HOUSE_FLOW_METER_ENTITY,
                                        const.CONF_HOUSE_SUPPLY_TEMP_ENTITY, const.CONF_HOUSE_RETURN_TEMP_ENTITY},
        ("hot_water_tank", "heavy_days"): {const.CONF_DHW_QUANTILE_TARGETS_ENABLED},
    }
    texts = {p.name: json.loads(p.read_text(encoding="utf-8"))["options"]["step"]
             for base in [pathlib.Path(config_flow.__file__).parent]
             for p in (base / "strings.json", *sorted((base / "translations").glob("*.json")))}
    for (step, group), keys in wanted.items():
        flow, _entry, _ = fresh_options(pre_options={const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.pump"})
        form = await getattr(flow, f"async_step_{step}")(None)
        sections = {str(m): {str(k) for k in inner.schema} for m, v in form["data_schema"].schema.items()
                    if (inner := _nested_schema(v)) is not None}
        elsewhere = {g for g, held in sections.items() if g != group and held & keys}
        check("opt_registry", "happy", f"{step} renders the {group} fields in a section of their own",
              sections.get(group) == keys and not elsewhere, f"{group}={sections.get(group)} elsewhere={elsewhere}")
        unnamed = [name for name, steps in texts.items()
                   if not (s := steps[step]["sections"].get(group, {})).get("name")
                   or set(s.get("data", {})) != keys
                   or any(set(o.get("data", {})) & keys for g, o in steps[step]["sections"].items() if g != group)]
        check("opt_registry", "happy", f"the {group} section and its labels are in every language",
              len(texts) > 2 and not unnamed, f"{unnamed}")
    flow, _entry, _ = fresh_options(pre_options={const.CONF_HEAT_PUMP_SWITCH_ENTITY: None})
    form = await flow.async_step_entities(None)
    check("opt_registry", "happy", "without a power switch the frost section is not drawn",
          "frost" not in {str(m) for m in form["data_schema"].schema}, "")


async def r13_input_ranking_checks():
    """R13-INPUT-RANKING: order, stars (including zone editor), cross-page sentence parity, executor job."""
    R.section("R13-INPUT-RANKING: user_sensors order, stars, cross-page sentences, executor job")
    from heatpump_optimizer import input_rank, topology, zone_flow
    from heatpump_optimizer.thermal_model import ThermalParameters
    import voluptuous as vol

    # 1. user_sensors best_first lists page rows in INPUTS order and mentions no-switch
    flow = fresh_flow()
    form = await flow.async_step_user_sensors(None)
    bf = form["description_placeholders"]["best_first"]
    page_rows = topology.missing_inputs({}, "en", config_flow._USER_SENSORS_KEYS)
    want_order = [r["label"] for r in page_rows]
    positions = [bf.find(label) for label in want_order]
    check("user_sensors", "happy", "best_first lists user_sensors ranked rows in INPUTS order",
          all(p >= 0 for p in positions) and positions == sorted(positions)
          and [r["key"] for r in page_rows] == [
              r.key for r in input_rank.missing({}, ThermalParameters.from_config({}), config_flow._USER_SENSORS_KEYS)
          ],
          repr((want_order, positions)))

    # 2. Same sentence for every key appearing on both user_sensors and setup_overview across setup end states
    us_by_key = {r["key"]: r["loses"] for r in page_rows}
    mismatches = []
    for cfg in (
        {},
        {const.CONF_DHW_ENABLED: True},
        {const.CONF_DHW_ENABLED: False},
        {const.CONF_TWO_ZONE_MODE: "on"},
        {const.CONF_BUFFER_TANK_VOLUME: 750, const.CONF_MIXING_VALVE_MODE: "manual"},
        {const.CONF_UPPER_EMITTER: "floor"},
        {const.CONF_DHW_ENABLED: True, const.CONF_TWO_ZONE_MODE: "on", const.CONF_UPPER_EMITTER: "floor",
         const.CONF_BUFFER_TANK_VOLUME: 750, const.CONF_MIXING_VALVE_MODE: "manual"},
    ):
        ov = topology.missing_inputs(cfg, "en")
        for row in ov:
            if row["key"] in us_by_key and us_by_key[row["key"]] != row["loses"]:
                mismatches.append((cfg, row["key"], us_by_key[row["key"]], row["loses"]))
    check("setup_overview", "happy", "keys on both user_sensors and setup_overview share the exact same sentence",
          not mismatches, repr(mismatches[:3]))

    # 3. Star rule: every vol.Required in config_flow and zone_flow forms has NO default value
    def bad_stars(schema):
        found = []
        for marker, val in schema.schema.items():
            if isinstance(marker, vol.Required) and marker.default is not vol.UNDEFINED:
                found.append(str(marker.schema))
            if hasattr(val, "schema") and hasattr(val.schema, "schema"):
                found.extend(bad_stars(val.schema))
        return found

    starred = {}
    cf = fresh_flow()
    cf._data = {const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY, const.CONF_WEATHER_ENTITY: "weather.home"}
    for name, step_fn in (
        ("user", lambda: cf.async_step_user(None)),
        ("user_sensors", lambda: cf.async_step_user_sensors(None)),
        ("temperature", lambda: cf.async_step_temperature(None)),
        ("building_extras", lambda: cf.async_step_building_extras(None)),
        ("thermal", lambda: cf.async_step_thermal(None)),
        ("zones", lambda: cf.async_step_zones(None)),
        ("dhw", lambda: cf.async_step_dhw(None)),
        ("weather_sensitivity", lambda: cf.async_step_weather_sensitivity(None)),
    ):
        res = await step_fn()
        hits = bad_stars(res["data_schema"])
        if hits:
            starred[name] = hits
    fr_hits = [k for k in bad_stars(config_flow._FACTORY_RESET_SCHEMA) if k != "confirm"]
    if fr_hits:
        starred["factory_reset"] = fr_hits
    zf_flow, _e, _ = fresh_options()
    zf_ov = await zf_flow.async_step_zone_groups(None)
    if bad_stars(zf_ov["data_schema"]):
        starred["zone_groups"] = bad_stars(zf_ov["data_schema"])
    zf_ed = zone_flow._OptionsEditor(zf_flow)
    zf_one = zf_ed.group(None)
    if bad_stars(zf_one["data_schema"]):
        starred["zone_group"] = bad_stars(zf_one["data_schema"])
    zone_label_req = any(isinstance(k, vol.Required) and str(k.schema) == zone_flow.FIELD_LABEL
                         for k in zf_one["data_schema"].schema)
    check("setup_overview", "happy", "no defaulted field carries a required star across setup, factory reset, and zone editor",
          not starred and zone_label_req, f"starred={starred} zone_label_req={zone_label_req}")

    # 4. #5506: user_sensors invokes prefill_offer.offered via hass.async_add_executor_job
    ef = fresh_flow()
    eh = ef.hass
    eh.config_entries.entries.append(
        FakeEntry(data={}, options={const.CONF_PREFILL_OFFER: True}, entry_id="pf-on", unique_id="pf-on")
    )
    ef._data = {config_flow.CONF_NAME: "H", const.CONF_PRICE_SOURCE: const.PRICE_SOURCE_ENTITY,
                const.CONF_PRICE_ENTITY: "sensor.p", const.CONF_WEATHER_ENTITY: "weather.home"}
    exec_calls = []
    real_exec = eh.async_add_executor_job

    async def _rec_exec(fn, *args):
        exec_calls.append(fn)
        return await real_exec(fn, *args)

    eh.async_add_executor_job = _rec_exec
    await ef.async_step_user_sensors({})
    check("user_sensors", "happy", "#5506: prefill_offer.offered runs via async_add_executor_job",
          config_flow.prefill_offer.offered in exec_calls, repr(exec_calls))


async def main() -> int:
    if "--self-check" in sys.argv:
        return await self_check()

    # A sink for the one WARNING the dhw branch provokes, so the ledger's
    # output stays readable.
    sink = logging.Handler()
    sink.emit = lambda record: None
    logging.getLogger().addHandler(sink)

    await page_texts_get_their_values()
    LEDGER.install_tracker()
    pin_number_selector_convention()
    await token_surfaces_agree()
    await seed_base_entry()
    await duplicate_and_null_control()
    await user_error_branches()
    await walk_finish_now()
    await walk_questionnaire()
    await walk_expert()
    await temperature_error_branches()
    comfort_band_edges()
    await night_min_offset_field()
    await reauth_round_trip()
    await seam_config_one_place()
    await page_save_table()
    await options_menus()
    await options_walk()
    await options_advanced_pages()
    await options_stored_entity_arm()
    await entity_clear_survives_the_flow_manager()
    await section_nesting_is_captured()
    await options_comfort_holiday_setback()
    await options_error_branches()
    await residual_statement_branches()
    await options_seeded_prefill()
    await options_cross_page_save_scope()
    await registry_drives_every_page()
    await registry_walk_recurses()
    await wide_pages_grouped()
    await widening_refusals()
    await menu_label_translations()
    await reconfigure_flow()
    await absent_fallbacks_are_proven()
    await untouched_option_pages_do_not_reload()
    await ordered_pairs_refuse_inversion()
    await nightly_a5_resubmits_fit_every_page()
    await nightly_a5_after_migration_fits_every_page()
    await comfort_stored_weekend_survives_untouched_save()
    await options_modbus_prefill()
    await options_device_prefill()
    await config_flow_quick_setup()
    await options_quick_setup()
    await config_flow_device_prefill_offer()
    await prefill_source_without_a_suggestion()
    await device_prefill_windows_switch_hot_water_on()
    await quick_setup_tank_answers_are_kept()
    await wizard_pages_keep_held_answers()
    await hot_water_step_suggests_what_the_model_runs()
    await quick_setup_takes_every_answer()
    await price_pages_ask_their_own_field()
    await saved_choices_rewrite_nothing()
    await overview_lists_every_assigned_entity()
    await money_fields_take_the_currency()
    await every_price_source_is_read_before_it_is_saved()
    await frequency_control_on_an_on_off_compressor_is_refused()
    await refused_fields_are_named()
    await device_prefill_preview_texts()
    await r9_f5_text_and_menu_findings()
    await setup_widgets_are_the_registry_rows()
    await options_rejected_page_rerenders_the_clear()
    await options_cleared_price_entity_is_refused()
    await price_entity_is_read_before_it_is_saved()
    await reconfigure_keeps_a_price_entity_that_is_down()
    await a_plant_another_entry_holds_is_refused()
    every_entry_writer_is_judged()
    await tibber_check_failures_are_logged()
    await options_room_list()
    await options_fault_text_list()
    await options_pv_forecast_list()
    await options_settings_index_generic()
    await options_settings_index_predicates()
    await options_find_setting()
    await options_valve_outlet_field()
    await options_emitters_of_each_floor()
    await options_all_settings()
    await options_settings_index_languages()
    await options_settings_index_private()
    await options_settings_index_perturbed()
    await options_settings_text_layout()
    await options_settings_index_optional_slots()
    await options_slot_pickers_offer_slot_domains()
    await scenario_savings_flow_checks()
    stored_options_of_the_wrong_type()
    await helper_boundaries()
    await options_room_source_steps()
    await emptied_fields_store_what_their_row_declares()
    await switched_slots_keep_what_the_form_did_not_show()
    options_rows_declare_unit_and_clearing()
    await moved_fields_render_under_their_own_heading()
    await r13_input_ranking_checks()

    rendered, recovered = LEDGER.error_triples()
    residual = sorted(f"{k}/{s}/{c}" for k, s, c in rendered - recovered)
    check("_recovery", "error", "every rendered flow error is recovered on the flow that rendered it",
          not residual, "; ".join(residual))
    print(f"RESULT flow_error_triples={len(rendered)}")
    print(f"RESULT unrecovered_flow_error_triples={len(residual)}")
    for triple in residual:
        print(f"UNRECOVERED {triple}")

    print()
    LEDGER.print_result_lines()
    return R.close("checks")


async def options_room_source_steps():
    """R11-OUTSIDE-WOOD-MASONRY-HEATER (#4244): room-source options, presets, refusals & coexistence."""
    R.section("options: room heat source refusals, presets & coexistence (#4244)")
    # Active kind with neither input -> room_source_needs_input (and recovery with an entity + preset fill)
    flow, entry, _ = fresh_options()
    res = await submit(flow, "building", {const.CONF_ROOM_SOURCE_A_KIND: "masonry"})
    check("opt_building", "error", "active room source with neither probe nor flag returns room_source_needs_input",
          shows(res, "building") and res.get("errors") == {const.CONF_ROOM_SOURCE_A_KIND: "room_source_needs_input",
                                                           "room_source": "room_source_needs_input"}
          and res["data_schema"].schema[next(k for k in res["data_schema"].schema if str(k) == "room_source")]
          .options.get("collapsed") is False,
          str(res.get("errors")))
    res_rec = await recover(flow, "building", {
        const.CONF_ROOM_SOURCE_A_KIND: "masonry",
        const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.masonry_surf",
        **SAVE_CLOSE,
    })
    rec_data = res_rec.get("data") or {}
    check("opt_building", "happy", "picking masonry fills preset defaults on save",
          rec_data.get(const.CONF_ROOM_SOURCE_A_DECAY_HOURS) == 10.0
          and rec_data.get(const.CONF_ROOM_SOURCE_A_FIRING_KWH) == 30.0,
          str(rec_data))

    # Shared entity with external_heat / hybrid / duplicate slot -> room_source_entity_shared (with recovery)
    flow2, _e2, _ = fresh_options(pre_options={
        const.CONF_WOOD_FURNACE_ENABLED: True,
        const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.stove",
        const.CONF_HYBRID_SOURCE_ENABLED: True,
        const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.boiler_avail",
    })
    res2 = await submit(flow2, "building", {
        const.CONF_WOOD_FURNACE_ENABLED: False,
        const.CONF_EXTERNAL_HEAT_ENTITY: "binary_sensor.stove",
        const.CONF_HYBRID_SOURCE_ENABLED: False,
        const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.boiler_avail",
        const.CONF_ROOM_SOURCE_A_KIND: "stove",
        const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.stove",
        const.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
        const.CONF_ROOM_SOURCE_B_FLAG_ENTITY: "binary_sensor.boiler_avail",
    })
    check("opt_building", "error", "sharing entity with furnace or hybrid refuses room_source_entity_shared",
          shows(res2, "building")
          and res2.get("errors", {}).get(const.CONF_ROOM_SOURCE_A_FLAG_ENTITY) == "room_source_entity_shared"
          and res2.get("errors", {}).get(const.CONF_ROOM_SOURCE_B_FLAG_ENTITY) == "room_source_entity_shared",
          str(res2.get("errors")))
    await recover(flow2, "building", {
        const.CONF_WOOD_FURNACE_ENABLED: False,
        const.CONF_HYBRID_SOURCE_ENABLED: False,
        const.CONF_ROOM_SOURCE_A_KIND: "stove",
        const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.stove_ok",
        const.CONF_ROOM_SOURCE_B_KIND: "air-to-air",
        const.CONF_ROOM_SOURCE_B_POWER_ENTITY: "sensor.hp_air_w",
        **SAVE_CLOSE,
    })

    # Coexistence with hybrid on single_tank_valve using distinct entities succeeds
    flow3, entry3, _ = fresh_options(pre_options={
        const.CONF_MIXING_VALVE_MODE: "manual",
        const.CONF_BUFFER_TANK_VOLUME: 300.0,
    })
    res3 = await submit(flow3, "building", {
        const.CONF_MIXING_VALVE_MODE: "manual",
        const.CONF_BUFFER_TANK_VOLUME: 300.0,
        const.CONF_HYBRID_SOURCE_ENABLED: True,
        const.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.hybrid_ok",
        const.CONF_ROOM_SOURCE_A_KIND: "electric-panel",
        const.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.panel_w",
        **SAVE_CLOSE,
    })
    d3 = res3.get("data") or {}
    check("opt_building", "happy", "room source coexists with hybrid source when entities differ",
          res3.get("type") == "create_entry"
          and d3.get(const.CONF_HYBRID_SOURCE_ENABLED) is True
          and d3.get(const.CONF_ROOM_SOURCE_A_KIND) == "electric-panel",
          str(res3))

    # An unchanged active kind keeps the user's edited preset value (#4301)
    keep = {const.CONF_ROOM_SOURCE_A_KIND: "masonry", const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.masonry_surf"}
    flow4, _e4, _ = fresh_options(pre_options=keep)
    res4 = await submit(flow4, "building", {**keep, const.CONF_ROOM_SOURCE_A_DECAY_HOURS: 25.0, **SAVE_CLOSE})
    check("opt_building", "happy", "an unchanged room-source kind keeps the decay the user edited, not the preset",
          (res4.get("data") or {}).get(const.CONF_ROOM_SOURCE_A_DECAY_HOURS) == 25.0, str(res4.get("data")))

    # The kind's preset against a value typed in the same save, as
    # docs/configuration.md's room-source paragraph states it. A first pick
    # keeps the typed value. A change of an active slot's kind writes the new
    # preset over every preset number, the typed one included.
    stove = room_source.preset_defaults("stove")
    flow5, _e5, _ = fresh_options()
    res5 = await submit(flow5, "building", {**keep, const.CONF_ROOM_SOURCE_A_DECAY_HOURS: 25.0, **SAVE_CLOSE})
    check("opt_building", "happy", "a first pick of a room-source kind keeps a decay typed in the same save",
          (res5.get("data") or {}).get(const.CONF_ROOM_SOURCE_A_DECAY_HOURS) == 25.0, str(res5.get("data")))
    flow6, _e6, _ = fresh_options(pre_options=keep)
    res6 = await submit(flow6, "building", {**keep, const.CONF_ROOM_SOURCE_A_KIND: "stove",
                                            const.CONF_ROOM_SOURCE_A_DECAY_HOURS: 25.0, **SAVE_CLOSE})
    data6 = res6.get("data") or {}
    check("opt_building", "happy", "changing an active room-source kind writes the new preset over a typed decay",
          data6.get(const.CONF_ROOM_SOURCE_A_DECAY_HOURS) == stove["decay_hours"] != 25.0
          and data6.get(const.CONF_ROOM_SOURCE_A_FIRING_KWH) == stove["firing_kwh"], str(data6))



def _brc_cf_pins() -> None:
    from heatpump_optimizer import config_flow as cf_mod, const as C
    assert cf_mod._combi_store_shown({C.CONF_COMBI_STORE: C.COMBI_STORE_UNASKED}) is None
    # B2: saving another field on Building keeps combi_store unasked and does not write combi_charge_below
    _b2_entry = FakeEntry(data={
        C.CONF_DHW_ENABLED: True, C.CONF_MIXING_VALVE_MODE: "smart_write",
        C.CONF_BUFFER_TANK_VOLUME: 260.0, C.CONF_COMBI_STORE: C.COMBI_STORE_UNASKED,
    })
    _b2_flow = cf_mod.HeatPumpOptimizerOptionsFlow(_b2_entry)
    _b2_flow.hass = FakeHass()
    _b2_form = asyncio.run(_b2_flow.async_step_building(None))
    def _b2_fill(schema):
        out = {}
        for _k, _v in schema.schema.items():
            if hasattr(_v, "schema") and hasattr(_v.schema, "schema"):
                out[str(_k)] = _b2_fill(_v.schema)
            else:
                _d = getattr(_k, "default", vol.UNDEFINED)
                if _d is not vol.UNDEFINED:
                    out[str(_k)] = _d()
        return out
    def _b2_set(d, key, val):
        if key in d:
            d[key] = val
            return True
        return any(isinstance(v, dict) and _b2_set(v, key, val) for v in d.values())
    _b2_post = _b2_fill(_b2_form["data_schema"])
    assert _b2_set(_b2_post, C.CONF_TANK_ROOM_TEMP, 19.0), _b2_post
    _b2_post[C.CONF_AFTER_SAVE] = cf_mod.AFTER_SAVE_CLOSE
    _b2_res = asyncio.run(_b2_flow.async_step_building(_b2_post))
    _b2_after = {**_b2_entry.data, **(_b2_res.get("data") or {})}
    assert _b2_after.get(C.CONF_COMBI_STORE) == C.COMBI_STORE_UNASKED and C.CONF_COMBI_CHARGE_BELOW not in _b2_after, _b2_after
    # N3: combi store max below what exchanger needs to serve dhw_min_temp is refused
    def _combi_errs(submit, stored):
        return cf_mod.comfort_band.combi_store_errors("building", {**stored, **submit}, stored)
    _n3_errs = _combi_errs(
        {C.CONF_DHW_ENABLED: True, C.CONF_DHW_SETPOINT: 50.0, C.CONF_DHW_MIN_TEMP: 45.0,
         C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_MIXING_VALVE_MODE: "manual"},
        {C.CONF_COMBI_STORE: C.COMBI_STORE_LAYERED, C.CONF_COMBI_DHW_EFFECTIVENESS: 0.6, C.CONF_BUFFER_MAX_TEMP: 55.0},
    )
    assert _n3_errs.get(C.CONF_BUFFER_MAX_TEMP) == "combi_store_max_below_dhw", _n3_errs
    errs_cf = _combi_errs({C.CONF_DHW_ENABLED: True, C.CONF_COMBI_STORE: C.COMBI_STORE_LAYERED, C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 300.0, C.CONF_DHW_TANK_VOLUME: 100.0, C.CONF_BUFFER_MAX_TEMP: 55.0, C.CONF_DHW_SETPOINT: 50.0}, {})
    assert C.CONF_BUFFER_MAX_TEMP not in errs_cf, str(errs_cf)

_brc_cf_pins()
sys.exit(asyncio.run(main()))
