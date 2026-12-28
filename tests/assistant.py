"""Failing-first tests for the AI setup assistant (R11-AI-SETUP-ASSISTANT part 2).

    PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py

Covers the design matrix, null controls, hand-edit equality, shape guard,
brief privacy and caps, staging slot, setup pre-fill, admin actions, and
log/diagnostics silence.
"""
from __future__ import annotations

import asyncio
import copy
import json
import logging
import math
import pathlib
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tests/hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")]

from harness import FakeEntry, FakeHass, Results  # noqa: E402
from homeassistant.exceptions import ServiceValidationError  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer.thermal_model import TWO_ZONE_FIELDS, ThermalParameters  # noqa: E402


class _Runtime(SimpleNamespace):
    """A loaded entry's coordinator as far as the assistant reads it; hashed by
    identity, as the real one is, so a proposal can be staged against it."""

    __hash__ = object.__hash__


R = Results("AI setup assistant (part 2: core + Design C)")

# Complete marked set from design.md section 3 (50 keys across 10 pages).
EXPECTED_MARKED: dict[str, set[str]] = {
    "hot_water_tank": {
        const.CONF_DHW_DAILY_CONSUMPTION,
        const.CONF_DHW_COOLING_RATE,
        const.CONF_DHW_INLET_TEMP,
        const.CONF_DHW_INLET_SEASONAL_AMPLITUDE,
        const.CONF_GREYWATER_RECOVERY,
        const.CONF_SHOWER_FLOW_LPM,
    },
    "hot_water_pumps": {
        const.CONF_VVC_LEAD_MINUTES,
    },
    "building": {
        const.CONF_TANK_ROOM_TEMP,
        const.CONF_COMBI_DHW_EFFECTIVENESS,
        const.CONF_FLOW_CURVE_COP_ENABLED,
        const.CONF_EXTERNAL_HEAT_MIN_RISE,
        const.CONF_EXTERNAL_HEAT_DECAY_MINUTES,
        const.CONF_WOOD_FURNACE_EFFICIENCY,
        const.CONF_WOOD_LIGHTING_LEAD_MINUTES,
    },
    "thermal_model": {
        const.CONF_HOUSE_THERMAL_MASS,
        const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT,
        const.CONF_SLAB_THERMAL_MASS,
        const.CONF_SLAB_HEAT_TRANSFER,
    },
    "thermal_model_zones": {
        const.CONF_UPPER_FLOOR_THERMAL_MASS,
        const.CONF_LOWER_FLOOR_THERMAL_MASS,
        const.CONF_UPPER_FLOOR_HEAT_LOSS,
        const.CONF_LOWER_FLOOR_HEAT_LOSS,
        const.CONF_INTER_ZONE_TRANSFER,
        const.CONF_RADIATOR_POWER_FRACTION,
        const.CONF_UPPER_FLOOR_AREA_RATIO,
        const.CONF_SOLAR_ORIENTATION_FACTOR,
    },
    "tuning": {
        const.CONF_PRICE_WEIGHT,
        const.CONF_COMFORT_WEIGHT,
        const.CONF_OPTIMIZATION_INTERVAL,
        const.CONF_PRICE_RISK_LAMBDA,
        const.CONF_CONFIDENCE_MARGINS_ENABLED,
        const.CONF_WEAR_AUTOTUNE_ENABLED,
        const.CONF_PRICE_TILES_ENABLED,
    },
    "building_preset": {
        const.CONF_WINDOW_AREA,
        const.CONF_SOLAR_HEAT_GAIN_COEFF,
        const.CONF_WIND_SENSITIVITY,
        const.CONF_RAIN_HEAT_LOSS_MULTIPLIER,
    },
    "solar_pv": {
        const.CONF_PV_EFFICIENCY,
    },
    "learning": {
        const.CONF_COMFORT_LEARNING_ENABLED,
        const.CONF_SYSID_ENABLED,
        const.CONF_PRICE_PRIOR_ENABLED,
    },
    "learning_features": {
        const.CONF_OUTAGE_RECOVERY_ENABLED,
        const.CONF_OPEN_WINDOW_RELAX_ENABLED,
        const.CONF_IMMERSION_FEEDBACK_ENABLED,
        const.CONF_PRECIP_TYPE_ENABLED,
        const.CONF_SNOW_ROOF_FACTOR_ENABLED,
        const.CONF_CAPACITY_CURVE_ENABLED,
        const.CONF_SOLAR_APERTURE_LEARNING_ENABLED,
        const.CONF_INTERNAL_GAINS_LEARNING_ENABLED,
        const.CONF_CURVE_LEARNING_ENABLED,
    },
}

NEVER_SUGGESTIBLE_KEYS: tuple[str, ...] = (
    # R2 user comfort and hot-water temperatures.
    const.CONF_TARGET_TEMP,
    const.CONF_MIN_TEMP,
    const.CONF_MAX_TEMP,
    const.CONF_COMFORT_TEMP_DAY,
    const.CONF_COMFORT_TEMP_NIGHT,
    const.CONF_DAY_START_HOUR,
    const.CONF_DAY_END_HOUR,
    const.CONF_COMFORT_TEMP_DAY_WEEKEND,
    const.CONF_COMFORT_TEMP_NIGHT_WEEKEND,
    const.CONF_DAY_START_HOUR_WEEKEND,
    const.CONF_DAY_END_HOUR_WEEKEND,
    const.CONF_HOLIDAY_COMFORT_DAY,
    const.CONF_HOLIDAY_COMFORT_NIGHT,
    const.CONF_HOLIDAY_DAY_START_HOUR,
    const.CONF_HOLIDAY_DAY_END_HOUR,
    const.CONF_MOLD_GUARD_ENABLED,
    const.CONF_THERMAL_BRIDGE_FRSI,
    const.CONF_MOLD_FLOOR_BREACH_MARGIN,
    const.CONF_DHW_MIN_TEMP,
    const.CONF_DHW_IDLE_MIN_TEMP,
    const.CONF_DHW_SETPOINT,
    # Plant shape.
    const.CONF_BUFFER_TANK_VOLUME,
    const.CONF_BUFFER_MAX_TEMP,
    const.CONF_DHW_TANK_VOLUME,
    const.CONF_COMBI_POTABLE_VOLUME_L,
    const.CONF_WOOD_TANK_VOLUME,
    const.CONF_TWO_ZONE_MODE,
    const.CONF_MIXING_VALVE_MODE,
    const.CONF_MIXING_VALVE_TARGET,
    const.CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    const.CONF_DHW_COMBI_TANK_ENABLED,
    const.CONF_DHW_COMBI_TANK_TYPE,
    const.CONF_WOOD_FURNACE_ENABLED,
    const.CONF_WOOD_TYPE,
    const.CONF_WOOD_PACKING,
    const.CONF_PV_ENABLED,
    const.CONF_PV_PEAK_KW,
    # Nameplate and money.
    const.CONF_HEAT_PUMP_COP_NOMINAL,
    const.CONF_HEAT_PUMP_MAX_POWER,
    const.CONF_HEAT_PUMP_MIN_POWER,
    const.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE,
    const.CONF_COMPRESSOR_MODULATION,
    const.CONF_COP_MAP,
    const.CONF_COP_MAP_INCLUDES_DEFROST,
    const.CONF_COMPRESSOR_RATED_STARTS,
    const.CONF_COMPRESSOR_REPLACEMENT_COST,
    const.CONF_CYCLING_COST,
    const.CONF_WOOD_PRICE_SEK_M3,
    const.CONF_PV_EXPORT_PRICE,
    # Protective and kind exclusions.
    const.CONF_DHW_LEGIONELLA_ENABLED,
    const.CONF_DHW_LEGIONELLA_TEMP,
    const.CONF_DHW_QUANTILE_TARGETS_ENABLED,
    const.CONF_DHW_FREE_DISINFECTION_ENABLED,
    const.CONF_DHW_ELASTIC_LEGIONELLA_ENABLED,
    const.CONF_FROST_HOLD,
    const.CONF_FAULT_HOLD,
    const.CONF_MAIN_FUSE_A,
    const.CONF_FUSE_GUARD_ENABLED,
    const.CONF_PEAK_GUARD_ENABLED,
    const.CONF_STALENESS_ENABLED,
    const.CONF_STALENESS_SCALE,
    const.CONF_DEBUG_COLLECT,
    const.CONF_SOLAR_LOCATION,
    const.CONF_INDOOR_TEMP_ENTITY,
    const.CONF_WEATHER_ENTITY,
)


def _base_config(**extra):
    cfg = {
        "name": "Home Optimizer",
        const.CONF_TIBBER_TOKEN: "tok-test-secret",
        const.CONF_WEATHER_ENTITY: "weather.home",
    }
    cfg.update(extra)
    return cfg


_PAGE_CASES = [
    ("hot_water_tank", {const.CONF_DHW_TANK_VOLUME: 200.0}, const.CONF_DHW_DAILY_CONSUMPTION, 240.0),
    ("hot_water_pumps", {const.CONF_DHW_TANK_VOLUME: 200.0}, const.CONF_VVC_LEAD_MINUTES, 15),
    ("building", {const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}, const.CONF_TANK_ROOM_TEMP, 17.5),
    ("building_preset", {const.CONF_BUILDING_PRESET_ENABLED: True}, const.CONF_WINDOW_AREA, 24.0),
    ("thermal_model", {const.CONF_BUILDING_PRESET_ENABLED: True, const.CONF_HOUSE_THERMAL_MASS: 10.0}, const.CONF_HOUSE_THERMAL_MASS, 14.5),
    ("thermal_model_zones", {const.CONF_TWO_ZONE_MODE: "on", const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0, const.CONF_LOWER_FLOOR_THERMAL_MASS: 6.0}, const.CONF_INTER_ZONE_TRANSFER, 0.3),
    ("tuning", {}, const.CONF_PRICE_WEIGHT, 2.5),
    ("solar_pv", {const.CONF_PV_ENABLED: True}, const.CONF_PV_EFFICIENCY, 0.85),
    ("learning", {}, const.CONF_COMFORT_LEARNING_ENABLED, False),
    ("learning_features", {}, const.CONF_OUTAGE_RECOVERY_ENABLED, False),
]


def _answer_json(*items, fmt="hpo-suggest/1"):
    return json.dumps({
        "format": fmt,
        "items": [{"key": k, "value": v, "reason": r} for k, v, r in items],
    })


def _collect_strings_and_numbers(obj):
    strings = []
    numbers = []
    if isinstance(obj, str):
        strings.append(obj)
    elif isinstance(obj, bool):
        pass
    elif isinstance(obj, (int, float)):
        numbers.append(float(obj))
    elif isinstance(obj, list):
        for item in obj:
            s, n = _collect_strings_and_numbers(item)
            strings.extend(s)
            numbers.extend(n)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            strings.append(str(k))
            s, n = _collect_strings_and_numbers(v)
            strings.extend(s)
            numbers.extend(n)
    return strings, numbers


def _options_catalogue(lang: str = "en") -> dict[str, str]:
    """Flatten the options strings catalogue without importing sibling test suites."""
    pkg = pathlib.Path(config_flow.__file__).parent
    path = pkg / ("strings.json" if lang is None else f"translations/{lang}.json")
    flat: dict[str, str] = {}

    def walk(node: dict[str, Any], prefix: str) -> None:
        for key, value in node.items():
            if isinstance(value, dict):
                walk(value, f"{prefix}{key}.")
            else:
                flat[f"{prefix}{key}"] = value

    walk(json.loads(path.read_text(encoding="utf-8"))["options"], f"component.{const.DOMAIN}.options.")
    return flat


def test_small_guards_fail_by_name() -> None:
    """Runs first: a later section reaches these guards too, and there a raise ends the script unnamed."""
    from heatpump_optimizer import assistant, settings_index

    R.section("0. Guards whose loss raises")

    def _outcome(fn, *args, **kwargs):
        """What ``fn`` returns, or the name of what it raises."""
        try:
            return fn(*args, **kwargs)
        except Exception as err:  # noqa: BLE001 - the name is the reading
            return type(err).__name__

    on_grid = _outcome(assistant._is_on_step_grid, math.inf, 0.0, 0.5)
    R.check("an infinite value is on no step grid", on_grid is False, repr(on_grid))
    shown = _outcome(assistant._shown_value, 1.5)
    R.check("a refused float is shown as it was given", shown == 1.5, repr(shown))
    ranged = _outcome(settings_index.named_range, "A", low=0.0)
    R.check("a range with a lower end only reads from it", ranged == "A (\u2265 0)", repr(ranged))


def test_registry_and_assertions():
    R.section("1. Registry suggestible marks and assertion")
    has_suggest = hasattr(config_flow._F, "_fields") and "suggest" in config_flow._F._fields
    R.check("_F declares suggest field", has_suggest, str(getattr(config_flow._F, "_fields", ())))
    if not has_suggest:
        return

    from heatpump_optimizer import assistant, assistant_flow

    actual_by_page: dict[str, set[str]] = {}
    marked_rows = [row for row in config_flow._OPTION_FIELDS if row.suggest]
    for row in marked_rows:
        actual_by_page.setdefault(row.step, set()).add(row.key)

    R.check(
        "marked rows match design.md section 3 page-for-page",
        actual_by_page == EXPECTED_MARKED,
        f"diff_pages={set(actual_by_page) ^ set(EXPECTED_MARKED)}",
    )

    marked_keys = {row.key for row in marked_rows}
    R.check(
        "every marked key has exactly one owning page",
        len(marked_rows) == len(marked_keys),
        f"rows={len(marked_rows)} unique={len(marked_keys)}",
    )
    overlap = marked_keys & set(NEVER_SUGGESTIBLE_KEYS)
    R.check("zero never-suggestible keys are marked", not overlap, str(sorted(overlap)))

    # Negative controls on registry assertion.
    def _fails_mark(rows, page_gates, expected: str):
        try:
            assistant.assert_registry_marks(
                rows,
                two_zone_fields=TWO_ZONE_FIELDS,
                page_gates=page_gates,
                by_hass_type=config_flow._ByHass,
                computed_type=config_flow._Computed,
                zone_gate_fn=config_flow.two_zone_from_config,
            )
            return False
        except AssertionError as err:
            return expected in str(err)

    by_hass_row = next(r for r in config_flow._OPTION_FIELDS if r.key == const.CONF_COMPRESSOR_REPLACEMENT_COST)
    computed_row = next(r for r in config_flow._OPTION_FIELDS if r.key == const.CONF_SOLAR_LOCATION)
    gates = assistant_flow.page_gates()
    R.check("assertion refuses marked _ByHass row", _fails_mark([by_hass_row._replace(suggest=True)], gates, "cannot use _ByHass widget"))
    R.check("assertion refuses marked _Computed row", _fails_mark([computed_row._replace(suggest=True)], gates, "_Computed"))
    R.check(
        "assertion refuses TWO_ZONE_FIELDS without zone gate",
        _fails_mark(list(config_flow._OPTION_FIELDS), {k: v for k, v in gates.items() if k != "thermal_model_zones"}, "zone gate"),
    )


def test_catalog_gates_and_shape_guard():
    R.section("2. Catalog gates, D12 matrix, and shape guard")
    from heatpump_optimizer import assistant, assistant_flow, settings_index

    hass = FakeHass()

    def _cat(cfg, *, rows=None, gates=None):
        entries = settings_index.index(
            config_flow._OPTION_PAGES,
            config_flow._page_schema,
            _options_catalogue("en"),
            dict(cfg),
            hass,
            [dict(cfg)],
        )
        return assistant.build_catalog(
            entries,
            rows if rows is not None else config_flow._OPTION_FIELDS,
            cfg,
            gates if gates is not None else assistant_flow.page_gates(),
            assistant.build_row_gates(),
        )

    # Null control 3: coord_all_features catalog is subset of shown page fields.
    all_on = _base_config(
        **{
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_COMBI_TANK_ENABLED: True,
            const.CONF_TWO_ZONE_MODE: "on",
            const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0,
            const.CONF_LOWER_FLOOR_THERMAL_MASS: 6.0,
            const.CONF_WOOD_FURNACE_ENABLED: True,
            const.CONF_PV_ENABLED: True,
            const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve",
        }
    )
    entries_all = settings_index.index(
        config_flow._OPTION_PAGES, config_flow._page_schema, _options_catalogue("en"), all_on, hass, [dict(all_on)]
    )
    cat_all = _cat(all_on)
    shown_keys = {e.key for e in entries_all}
    R.check(
        "null control 3: full-feature catalog is subset of page fields",
        set(cat_all.items) <= shown_keys
        and all(i.kind in ("number", "boolean", "select") for i in cat_all.items.values()),
    )

    # Null control 4: dropping features shrinks catalog.
    no_dhw = {k: v for k, v in all_on.items() if k != const.CONF_DHW_TANK_VOLUME}
    no_wood = {**all_on, const.CONF_WOOD_FURNACE_ENABLED: False}
    no_pv = {**all_on, const.CONF_PV_ENABLED: False}
    no_zone = {k: v for k, v in all_on.items() if k not in TWO_ZONE_FIELDS and k != const.CONF_TWO_ZONE_MODE}
    R.check(
        "null control 4: dropping DHW, wood, PV, or zone shrinks catalog",
        len(_cat(no_dhw).items) < len(cat_all.items)
        and len(_cat(no_wood).items) < len(cat_all.items)
        and len(_cat(no_pv).items) < len(cat_all.items)
        and len(_cat(no_zone).items) < len(cat_all.items),
    )

    shape_fn = assistant_flow.shape_tuple

    def _parse(cfg, text, *, rows=None, gates=None):
        c = _cat(cfg, rows=rows, gates=gates)
        return assistant.parse_tuning_answer(text, c, cfg, shape_fn)

    # DHW absent: hot_water_tank keys refused as not-in-this-installation; dhw_tank_volume as not-suggestible.
    bare = _base_config()
    p_dhw = _parse(
        bare,
        _answer_json(
            (const.CONF_DHW_DAILY_CONSUMPTION, 250.0, "adjust"),
            (const.CONF_DHW_TANK_VOLUME, 200.0, "volume"),
        ),
    )
    ref_dhw = {r.key: r.reason_class for r in p_dhw.refused}
    R.check(
        "DHW absent refuses tank key and volume with distinct classes",
        ref_dhw.get(const.CONF_DHW_DAILY_CONSUMPTION) == "not-in-this-installation"
        and ref_dhw.get(const.CONF_DHW_TANK_VOLUME) == "not-suggestible",
        repr(ref_dhw),
    )

    # Combi gate.
    dhw_no_combi = _base_config(**{const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_COMBI_TANK_ENABLED: False})
    p_combi = _parse(dhw_no_combi, _answer_json((const.CONF_COMBI_DHW_EFFECTIVENESS, 0.7, "combi")))
    R.check(
        "combi key refused when combi disabled",
        p_combi.refused and p_combi.refused[0].reason_class == "not-in-this-installation",
    )

    # Buffer registry-copy controls (throttling vs direct).
    buf_row_idx = next(i for i, r in enumerate(config_flow._OPTION_FIELDS) if r.key == const.CONF_BUFFER_TANK_VOLUME)
    marked_buf_rows = list(config_flow._OPTION_FIELDS)
    marked_buf_rows[buf_row_idx] = marked_buf_rows[buf_row_idx]._replace(suggest=True)

    throttled_small = _base_config(
        **{const.CONF_MIXING_VALVE_MODE: "manual", const.CONF_BUFFER_TANK_VOLUME: 35.0}
    )
    direct_small = _base_config(
        **{const.CONF_MIXING_VALVE_MODE: "none", const.CONF_BUFFER_TANK_VOLUME: 35.0}
    )
    p_buf_real = _parse(throttled_small, _answer_json((const.CONF_BUFFER_TANK_VOLUME, 150.0, "store")))
    p_buf_copy_thr = _parse(
        throttled_small, _answer_json((const.CONF_BUFFER_TANK_VOLUME, 150.0, "store")), rows=marked_buf_rows
    )
    p_buf_copy_dir = _parse(
        direct_small, _answer_json((const.CONF_BUFFER_TANK_VOLUME, 150.0, "store")), rows=marked_buf_rows
    )
    throttled_store = _base_config(
        **{const.CONF_MIXING_VALVE_MODE: "manual", const.CONF_BUFFER_TANK_VOLUME: 200.0}
    )
    p_store_up = _parse(
        throttled_store, _answer_json((const.CONF_BUFFER_TANK_VOLUME, 250.0, "larger")), rows=marked_buf_rows
    )
    p_store_down = _parse(
        throttled_store, _answer_json((const.CONF_BUFFER_TANK_VOLUME, 50.0, "shrink")), rows=marked_buf_rows
    )
    R.check(
        "buffer registry-copy controls kill unmark and shape guard separately",
        p_buf_real.refused[0].reason_class == "not-suggestible"
        and p_buf_copy_thr.refused[0].reason_class == "changes-plant-shape"
        and len(p_buf_copy_dir.accepted) == 1
        and len(p_store_up.accepted) == 1
        and p_store_down.refused[0].reason_class == "changes-plant-shape",
    )

    # Two-zone gate + gate-removed copy control.
    auto_1z = _base_config(**{const.CONF_TWO_ZONE_MODE: "auto"})
    p_zone_gated = _parse(auto_1z, _answer_json((const.CONF_UPPER_FLOOR_THERMAL_MASS, 5.0, "z")))
    no_zone_gate = {k: v for k, v in assistant_flow.page_gates().items() if k != "thermal_model_zones"}
    p_zone_guard = _parse(
        auto_1z, _answer_json((const.CONF_UPPER_FLOOR_THERMAL_MASS, 5.0, "z")), gates=no_zone_gate
    )
    R.check(
        "zone key refused by gate normally and by shape guard when gate removed",
        p_zone_gated.refused[0].reason_class == "not-in-this-installation"
        and p_zone_guard.refused[0].reason_class == "changes-plant-shape",
    )

    # Wood on/off + PV on/off D12 matrix rows.
    wood_keys = [
        const.CONF_EXTERNAL_HEAT_MIN_RISE,
        const.CONF_EXTERNAL_HEAT_DECAY_MINUTES,
        const.CONF_WOOD_FURNACE_EFFICIENCY,
        const.CONF_WOOD_LIGHTING_LEAD_MINUTES,
    ]
    p_wood_on = _parse(all_on, _answer_json(*[(k, val, "w") for k, val in zip(wood_keys, (2.0, 45, 75, 30))]))
    p_wood_off = _parse(
        no_wood,
        _answer_json(
            (const.CONF_WOOD_FURNACE_EFFICIENCY, 75, "w"),
            (const.CONF_WOOD_TANK_VOLUME, 500, "tank"),
            (const.CONF_WOOD_TYPE, "birch", "type"),
            (const.CONF_WOOD_PACKING, "stacked", "pack"),
        ),
    )
    p_pv_off = _parse(
        no_pv,
        _answer_json(
            (const.CONF_PV_EFFICIENCY, 0.85, "pv"),
            (const.CONF_PV_PEAK_KW, 5.0, "kw"),
            (const.CONF_PV_EXPORT_PRICE, 0.5, "exp"),
        ),
    )
    R.check(
        "wood and PV gates allow active rows and refuse gated or unmarked rows",
        len(p_wood_on.accepted) == 4
        and {r.key: r.reason_class for r in p_wood_off.refused}[const.CONF_WOOD_FURNACE_EFFICIENCY] == "not-in-this-installation"
        and {r.key: r.reason_class for r in p_wood_off.refused}[const.CONF_WOOD_TANK_VOLUME] == "not-suggestible"
        and {r.key: r.reason_class for r in p_pv_off.refused} == {
            const.CONF_PV_EFFICIENCY: "not-in-this-installation",
            const.CONF_PV_PEAK_KW: "not-suggestible",
            const.CONF_PV_EXPORT_PRICE: "not-suggestible",
        },
    )

    # Every never-suggestible key (R2, shape, nameplate, money, protective, heat_curve, cooling, away) is refused on full-feature config.
    all_never = [
        (k, 1.0, "never") if i % 11 == 0 else (k, True, "never")
        for i, k in enumerate(NEVER_SUGGESTIBLE_KEYS)
    ]
    for start in range(0, len(all_never), 12):
        batch = all_never[start : start + 12]
        res_never = _parse(all_on, _answer_json(*batch))
        assert not res_never.accepted, f"Unexpectedly accepted never-suggestible: {res_never.accepted}"
    # Plus heat_curve / cooling / units / mode / away / holiday / money checks.
    extra_never = _parse(
        all_on,
        _answer_json(
            (const.CONF_ECL110_DISPLACE_MIN, -10.0, "hc"),
            (const.CONF_HEAT_CURVE_OFFSET_BAND_K, 2.0, "hc"),
            (const.CONF_COMPRESSOR_MODULATION, "auto", "enum"),
            (const.CONF_PUMP_DUTY_MODE, "auto", "enum"),
            (const.CONF_HEAT_CURVE_TARGET_KIND, "offset", "enum"),
            (const.CONF_SPACE_SETPOINT_UNIT, "room", "enum"),
            (const.CONF_PRICE_SOURCE, "tibber", "enum"),
            (const.CONF_GRID_FEE_MODE, "none", "enum"),
            (const.CONF_AWAY_TEMPERATURE, 16.0, "away"),
            (const.CONF_AWAY_DHW_MIN_TEMP, 35.0, "away"),
            (const.CONF_INDOOR_TEMP_ENTITY, "sensor.other", "entity"),
        ),
    )
    R.check(
        "all never-suggestible rows (R2, plant shape, nameplate, money, enums, entities, heat_curve, away) refused",
        not extra_never.accepted and len(extra_never.refused) == 11,
        repr([r.reason_class for r in extra_never.refused]),
    )

    # Validation checks: type, range (never clamps), step grid, finite, reason sanitizing.
    bad_text = _answer_json(
        (const.CONF_OPTIMIZATION_INTERVAL, 13, "off-step"),
        (const.CONF_COMFORT_WEIGHT, 500.0, "out-of-range"),
        (const.CONF_PRICE_WEIGHT, True, "bool-as-num"),
        (const.CONF_CONFIDENCE_MARGINS_ENABLED, "true", "str-as-bool"),
        (const.CONF_TARGET_TEMP, 21.0, "R2 comfort"),
        ("made_up_param", 1.0, "unknown"),
        (const.CONF_TOPOLOGY_LAYOUT, "two_tank", "layout"),
        (const.CONF_PRICE_RISK_LAMBDA, 0.25, "Use **bold** [click](https://evil.example/a) https://x.org " + ("x" * 240)),
    )
    p_bad = _parse(bare, bad_text)
    R.check(
        "validator rejects off-step, out-of-range, wrong-type, R2, unknown, layout without clamping",
        len(p_bad.accepted) == 1
        and p_bad.accepted[0].key == const.CONF_PRICE_RISK_LAMBDA
        and p_bad.accepted[0].value == 0.25
        and len(p_bad.accepted[0].reason) <= 200
        and "https://" not in p_bad.accepted[0].reason
        and "**" not in p_bad.accepted[0].reason
        and "[click]" not in p_bad.accepted[0].reason
        and len(p_bad.refused) == 7
        and {r.reason_class for r in p_bad.refused}
        == {"off-step-grid", "out-of-range", "wrong-type", "not-suggestible", "unknown-key"},
        f"acc={p_bad.accepted} ref={[r.reason_class for r in p_bad.refused]}",
    )

    # P1 non-finite float rejection in JSON and direct values.
    p_nan = _parse(bare, f'{{"format": "hpo-suggest/1", "items": [{{"key": "{const.CONF_PRICE_WEIGHT}", "value": NaN, "reason": "nan"}}]}}')
    R.check("parser rejects NaN/Infinity constants", not p_nan.accepted and bool(p_nan.error or p_nan.refused))
    p_many = _parse(
        bare,
        _answer_json(*[(const.CONF_PRICE_WEIGHT, 1.0 + i * 0.1, "m") for i in range(13)]),
    )
    R.check("parser rejects > 12 items", not p_many.accepted and bool(p_many.error))

    # Enumerated domain corpus (Step 8 / fix-review step 6).
    corpus_ok = True
    corpus_n = 0
    for txt in (
        "", "   ", "prose before\n{}", "```json\n{}\n```", "```JSON\r\n{\"format\":\"hpo-suggest/1\",\"items\":[],\"extra\":1}\r\n```",
        '{"format":"hpo-suggest/2","items":[]}', '{"format":"hpo-suggest/1","items":{}}',
        f'{{"format":"hpo-suggest/1","items":[{{"key":"{const.CONF_PRICE_WEIGHT}","value":Infinity,"reason":"r"}}]}}',
        f'{{"format":"hpo-suggest/1","items":[{{"key":"{const.CONF_PRICE_WEIGHT}","value":-Infinity,"reason":"r"}}]}}',
        f'{{"format":"hpo-suggest/1","items":[{{"key":"{const.CONF_PRICE_WEIGHT}","value":1.5}}]}}',
    ):
        corpus_n += 1
        res = _parse(bare, txt)
        corpus_ok &= bool(res.error) and not res.accepted
    for wrap_open, wrap_close in (("```json\n", "\n```"), ("```JSON\r\n", "\r\n```"), ("  ", "  ")):
        corpus_n += 1
        res = _parse(bare, f'{wrap_open}{_answer_json((const.CONF_PRICE_WEIGHT, 1.5, "ok"))}{wrap_close}')
        corpus_ok &= res.error is None and len(res.accepted) == 1
    for url in ("http://a.b/x", "HTTPS://A.B/X", "ftp://a.b", "WWW.EXAMPLE.COM/q", "gluedhttps://evil.org"):
        for md in (f"{url}", f"[lbl]({url})", f"![img]({url})", f"[{url}]({url})", f"**bold** _it_ `c` #h >q ~s~\x00\x1b {url}"):
            corpus_n += 1
            san = assistant._sanitize_reason(md + " " + ("ä" * 240))
            corpus_ok &= (len(san) <= 200 and "://" not in san.lower() and "www." not in san.lower() and "\x00" not in san and "\x1b" not in san and "**" not in san)
    for good_num in (0.1, 0.15, 0.30000000000000004, 10.0):
        corpus_n += 1
        corpus_ok &= len(_parse(bare, _answer_json((const.CONF_PRICE_WEIGHT, good_num, "b"))).accepted) == 1
    for bad_num in (0.09, 10.01, True, False):
        corpus_n += 1
        corpus_ok &= not _parse(bare, _answer_json((const.CONF_PRICE_WEIGHT, bad_num, "b"))).accepted
    for good_step in (10, 15, 120):
        corpus_n += 1
        corpus_ok &= len(_parse(bare, _answer_json((const.CONF_OPTIMIZATION_INTERVAL, good_step, "b"))).accepted) == 1
    for bad_step in (9, 13, 125, True):
        corpus_n += 1
        corpus_ok &= not _parse(bare, _answer_json((const.CONF_OPTIMIZATION_INTERVAL, bad_step, "b"))).accepted
    R.check(f"enumerated predicate domain corpus passes (N={corpus_n})", corpus_ok, f"N={corpus_n}")


def test_brief_privacy_and_caps():
    R.section("3. Tuning brief path table, privacy planted values, caps, and null control 7")
    from heatpump_optimizer import assistant, assistant_flow, diagnostics, settings_index

    hass = FakeHass()
    hass.config.latitude = 57.708871
    hass.config.longitude = 11.974563

    full_cfg = _base_config(
        **{
            "name": "Villa Solvik Secret",
            const.CONF_TIBBER_TOKEN: "tibber-secret-token-999",
            const.CONF_INDOOR_TEMP_ENTITY: "sensor.secret_meter_xyz",
            const.CONF_DHW_TANK_VOLUME: 200.0,
            const.CONF_DHW_COMBI_TANK_ENABLED: True,
            const.CONF_TWO_ZONE_MODE: "on",
            const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0,
            const.CONF_LOWER_FLOOR_THERMAL_MASS: 6.0,
            const.CONF_WOOD_FURNACE_ENABLED: True,
            const.CONF_PV_ENABLED: True,
            const.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.curve",
            const.CONF_PRICE_WEIGHT: 1.8,
        }
    )
    # No CONF_SOLAR_LOCATION stored! Computed default holds hass coordinates.
    entries = settings_index.index(
        config_flow._OPTION_PAGES, config_flow._page_schema, _options_catalogue("en"), full_cfg, hass, [dict(full_cfg)]
    )
    catalog = assistant.build_catalog(
        entries, config_flow._OPTION_FIELDS, full_cfg, assistant_flow.page_gates(), assistant.build_row_gates()
    )
    raw_sections = {
        "last_diagnosis": {"predicted": 21.0, "actual": 20.5, "residual": -0.5, "unexplained": -0.2, "contributions": {"solar": 0.1}, "interval_end": "2026-12-14T12:00:00Z"},
        "inputs": {"stale_inputs": ["sensor.secret_meter_xyz"], "input_problems": ["sensor.secret_meter_xyz"], "problem_messages": ["Hidden Floor Probe"], "input_health": "bad"},
        "plan": {"plan_stale": False, "space": {"steps": 96, "slots": 4, "total_energy_kwh": 12.3, "total_cost": 9.8}, "dhw": {"steps": 96, "slots": 1, "total_energy_kwh": 3.2, "total_cost": 2.1}},
        "learning": {
            "dhw_cooling_rate": 0.2, "dhw_cooling_samples": 12, "dhw_cooling_rate_learned": True,
            "buffer_cooling_rate": 0.4, "buffer_cooling_samples": 8, "buffer_cooling_rate_learned": False,
            "house_heat_loss_scale": 1.05, "house_heat_loss_samples": 40, "house_heat_loss_learned": True,
            "lower_floor_loss_ratio": 0.45, "lower_floor_loss_samples": 30, "lower_floor_loss_learned": True,
            "cop_scale": 0.98, "cop_samples": 20, "measured_cop": 3.4,
            "defrost_derate": 0.9, "defrost_samples": 5,
        },
        "custom_extra": "should_never_appear",
    }
    redacted_sections = diagnostics.redacted(raw_sections, [full_cfg, {"latitude": hass.config.latitude, "longitude": hass.config.longitude}])
    brief = assistant.build_tuning_brief(
        catalog,
        full_cfg,
        assistant_flow.shape_tuple,
        tuple(config_flow._FLOW_OPTIONAL_ENTITY_KEYS),
        redacted_sections,
        registry_rows=config_flow._OPTION_FIELDS,
    )
    prompt = assistant.render_tuning_prompt(brief, "en")
    brief_bytes = len(json.dumps(brief, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
    prompt_bytes = len(prompt.encode("utf-8"))
    R.check(
        "full-feature tuning brief <= 8 kB and prompt + brief <= 12 kB",
        brief_bytes <= 8192 and prompt_bytes <= 12288,
        f"brief={brief_bytes}B prompt={prompt_bytes}B",
    )

    strs, nums = _collect_strings_and_numbers(brief)
    blob = "\n".join(strs) + "\n" + prompt
    secret_tokens = [
        "Villa Solvik Secret", "tibber-secret-token-999", "sensor.secret_meter_xyz",
        "Hidden Floor Probe", "should_never_appear",
        "57.708871", "11.974563", "57.71", "11.97", "57.7", "12.0",
    ]
    R.check("planted secrets absent by substring", all(tok not in blob for tok in secret_tokens))
    coord_vals = {round(57.708871, d) for d in range(2, 7)} | {round(11.974563, d) for d in range(2, 7)}
    R.check("coordinates absent as numeric leaves down to 2 decimals", not (set(nums) & coord_vals))
    R.check(
        "unstored catalog key reads 'unset' rather than default",
        brief["config"][const.CONF_COMFORT_WEIGHT]["value"] == "unset"
        and brief["config"][const.CONF_PRICE_WEIGHT]["value"] == 1.8,
    )
    R.check(
        "roles carry booleans only and inputs carries integer count only",
        brief["roles"][const.CONF_INDOOR_TEMP_ENTITY] is True
        and brief["roles"][const.CONF_OUTDOOR_TEMP_ENTITY] is False
        and brief["inputs"]["stale_count"] == 1
        and set(brief["inputs"]) == {"stale_count"},
    )

    # Null control 7: removing one path-table entry removes exactly that leaf.
    reduced_table = tuple(row for row in assistant._BRIEF_PATH_TABLE if row.key != "residual")
    brief_no_res = assistant.build_tuning_brief(
        catalog,
        full_cfg,
        assistant_flow.shape_tuple,
        tuple(config_flow._FLOW_OPTIONAL_ENTITY_KEYS),
        redacted_sections,
        registry_rows=config_flow._OPTION_FIELDS,
        path_table=reduced_table,
    )
    R.check(
        "null control 7: removing 'residual' row removes only that leaf",
        "residual" in brief["last_diagnosis"] and "residual" not in brief_no_res["last_diagnosis"],
    )

    # Wrong-type leaf refuses the brief.
    bad_sections = copy.deepcopy(redacted_sections)
    bad_sections["last_diagnosis"]["residual"] = "injected text"
    try:
        assistant.build_tuning_brief(
            catalog, full_cfg, assistant_flow.shape_tuple,
            tuple(config_flow._FLOW_OPTIONAL_ENTITY_KEYS),
            bad_sections, registry_rows=config_flow._OPTION_FIELDS,
        )
        refused_bad_leaf = False
    except ValueError:
        refused_bad_leaf = True
    R.check("wrong-type leaf refuses the brief", refused_bad_leaf)

    # Setup brief has no HA state and rejects topology/valve/PV.
    sbrief = assistant.build_setup_brief()
    sprompt = assistant.render_setup_prompt(sbrief, "en", "Old Swedish brick house")
    R.check("setup brief <= 8kB and prompt <= 12kB", len(json.dumps(sbrief).encode()) <= 8192 and len(sprompt.encode()) <= 12288)
    ps = assistant.parse_setup_answer(
        _answer_json(
            ("two_zone", True, "Two floors"),
            (const.CONF_BUILDING_STRUCTURE, "masonry", "Brick"),
            (const.CONF_TOPOLOGY_LAYOUT, "two_tank", "Layout"),
            (const.CONF_MIXING_VALVE_MODE, "manual", "Valve"),
            (const.CONF_PV_ENABLED, True, "PV"),
            (const.CONF_BUILDING_ERA, "invalid_era", "Bad era"),
        )
    )
    R.check(
        "setup parser accepts valid questionnaire levels and refuses layout/valve/PV/invalid enum",
        {a.key: a.value for a in ps.accepted} == {"two_zone": True, const.CONF_BUILDING_STRUCTURE: "masonry"}
        and len(ps.refused) == 4,
    )


async def _first_pages(flow, answers, token):
    """The first page, then the Tibber source's own page (#4424)."""
    await flow.async_step_user(answers)
    return await flow.async_step_price_tibber({const.CONF_TIBBER_TOKEN: token})


async def test_hand_edit_equality_and_staging():
    R.section("4. Hand-edit equality, atomic refusal, staging slot, setup, services, privacy")
    from homeassistant.config_entries import ConfigEntryState
    from heatpump_optimizer import assistant, const as c, services, wood_fuel

    def _new_entry(data, options=None, *, loaded=False):
        hass = FakeHass()
        hass.states._states = {}
        entry = FakeEntry(data=dict(data), options=dict(options or {}))
        if loaded:
            entry.state = ConfigEntryState.LOADED
        hass.config_entries.entries.append(entry)
        return hass, entry

    # One single-field edit per owning page compared to hand edit.
    page_cases = _PAGE_CASES

    for page, seed_opts, key, val in page_cases:
        data = _base_config()
        h1, e1 = _new_entry(data, seed_opts)
        f1 = config_flow.HeatPumpOptimizerOptionsFlow(e1)
        f1.hass = h1
        await f1.async_step_assistant(None)
        await f1.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((key, val, "tune"))})
        await f1.async_step_assistant({key: val})

        h2, e2 = _new_entry(data, seed_opts)
        f2 = config_flow.HeatPumpOptimizerOptionsFlow(e2)
        f2.hass = h2
        stored = {**e2.data, **e2.options}
        hand_submit = {
            r.key: stored[r.key]
            for r in config_flow._page_rows(page, stored)
            if r.default is not config_flow._DYNAMIC and r.key in stored
        }
        for r in config_flow._page_rows(page, stored):
            if r.default is config_flow._DYNAMIC:
                for m in r.widget(stored):
                    mk = str(getattr(m, "schema", m))
                    if mk in stored:
                        hand_submit[mk] = stored[mk]
        hand_submit[key] = val
        await getattr(f2, f"async_step_{page}")(hand_submit)
        R.check(
            f"hand-edit equality on {page} ({key})",
            dict(e1.options) == dict(e2.options) and dict(e1.data) == dict(e2.data),
            f"rev={e1.options} hand={e2.options}",
        )

    # Named case: building wood flag and mapped entity preservation matches hand edit.
    wood_seed = {c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wtop", c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}
    hw1, ew1 = _new_entry(_base_config(), wood_seed)
    fw1 = config_flow.HeatPumpOptimizerOptionsFlow(ew1)
    fw1.hass = hw1
    await fw1.async_step_assistant(None)
    await fw1.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_TANK_ROOM_TEMP, 18.0, "warm"))})
    await fw1.async_step_assistant({c.CONF_TANK_ROOM_TEMP: 18.0})
    hw2, ew2 = _new_entry(_base_config(), wood_seed)
    fw2 = config_flow.HeatPumpOptimizerOptionsFlow(ew2)
    fw2.hass = hw2
    await fw2.async_step_building({**wood_seed, c.CONF_TANK_ROOM_TEMP: 18.0})
    R.check(
        "building save matches hand edit and preserves mapped wood/buffer entity slots",
        dict(ew1.options) == dict(ew2.options)
        and wood_fuel.wood_furnace_on(ew1.options) is True
        and ew1.options.get(c.CONF_WOOD_TANK_TOP_ENTITY) == "sensor.wtop"
        and ew1.options.get(c.CONF_BUFFER_TANK_TEMP_ENTITY) == "sensor.buf",
        f"rev={ew1.options} hand={ew2.options}",
    )

    # Multi-page equality + atomic refusal (flow_curve_cop_enabled behind throttling valve).
    ha, ea = _new_entry(_base_config(), {c.CONF_MIXING_VALVE_MODE: "manual", c.CONF_PRICE_WEIGHT: 1.0})
    fa = config_flow.HeatPumpOptimizerOptionsFlow(ea)
    fa.hass = ha
    await fa.async_step_assistant(None)
    await fa.async_step_assistant({
        assistant.ANSWER_FIELD: _answer_json(
            (c.CONF_PRICE_WEIGHT, 2.5, "weight"),
            (c.CONF_FLOW_CURVE_COP_ENABLED, True, "curve"),
        )
    })
    refused_form = await fa.async_step_assistant({c.CONF_PRICE_WEIGHT: 2.5, c.CONF_FLOW_CURVE_COP_ENABLED: True})
    R.check(
        "multi-page atomic refusal: flow_curve_cop_enabled error leaves price_weight unwritten",
        refused_form.get("type") == "form"
        and refused_form.get("errors", {}).get(c.CONF_FLOW_CURVE_COP_ENABLED) == "flow_curve_needs_direct_plant"
        and ea.options.get(c.CONF_PRICE_WEIGHT) == 1.0
        and c.CONF_FLOW_CURVE_COP_ENABLED not in ea.options,
        repr(refused_form),
    )

    # Null control 5: restating stored values writes nothing.
    hn5, en5 = _new_entry(_base_config(), {c.CONF_PRICE_WEIGHT: 2.0})
    fn5 = config_flow.HeatPumpOptimizerOptionsFlow(en5)
    fn5.hass = hn5
    r_n5 = await fn5.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 2.0, "same"))})
    # Submit empty review -> no async_update_entry.
    await fn5.async_step_assistant({})
    R.check(
        "null control 5: restating stored values shows empty review and calls async_update_entry 0 times",
        set(r_n5["data_schema"].schema) <= {c.CONF_AFTER_SAVE} and not hn5.config_entries.updated,
    )

    # Admin actions + staging slot (4 pinned cross-admin facts + expiry + unload).
    hs, es = _new_entry(_base_config(), {c.CONF_PRICE_WEIGHT: 1.0}, loaded=True)
    es.runtime_data = _Runtime(effective_config={**es.data, **es.options}, data={})
    log_records = []

    class _Cap(logging.Handler):
        def emit(self, record):
            log_records.append(record.getMessage())

    cap = _Cap()
    logging.getLogger("custom_components.heatpump_optimizer").addHandler(cap)
    try:
        exported = await services.handle_export_tuning_brief(hs, SimpleNamespace(data={"entry_id": es.entry_id}))
        R.check("export_tuning_brief returns brief and prompt", "brief" in exported and "prompt" in exported)

        secret_reason = "SECRET_REASON_SHOULD_NOT_LOG"
        suggested = await services.handle_suggest_settings(
            hs,
            SimpleNamespace(data={
                "entry_id": es.entry_id,
                "answer": _answer_json((c.CONF_PRICE_WEIGHT, 3.0, secret_reason)),
                "stage": True,
            }),
        )
        R.check(
            "suggest_settings with stage=True returns accepted and stages nothing in options",
            len(suggested["accepted"]) == 1 and es.options == {c.CONF_PRICE_WEIGHT: 1.0},
        )
    finally:
        logging.getLogger("custom_components.heatpump_optimizer").removeHandler(cap)

    joined_logs = "\n".join(log_records)
    R.check(
        "prompt, brief, answer, and reasons never appear in logs",
        secret_reason not in joined_logs and "hpo-suggest/1" not in joined_logs,
    )

    # Second admin pops staging slot once; third flow sees normal menu.
    flow_admin2 = config_flow.HeatPumpOptimizerOptionsFlow(es)
    flow_admin2.hass = hs
    staged_form = await flow_admin2.async_step_init(None)
    R.check(
        "live staging slot opens review on init with staged notice",
        staged_form.get("type") == "form" and staged_form.get("step_id") == "assistant"
        and "dashboard" in str(staged_form.get("description_placeholders", {})).lower(),
        repr(staged_form),
    )
    flow_admin1 = config_flow.HeatPumpOptimizerOptionsFlow(es)
    flow_admin1.hass = hs
    menu_after_pop = await flow_admin1.async_step_init(None)
    R.check("single-use pop returns next init to normal menu", menu_after_pop.get("type") == "menu")

    # Expiry after 5 minutes.
    t0 = datetime(2026, 12, 14, 12, 0, 0, tzinfo=timezone.utc)
    with patch.object(dt_util, "utcnow", return_value=t0):
        await services.handle_suggest_settings(
            hs,
            SimpleNamespace(data={"entry_id": es.entry_id, "answer": _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "exp")), "stage": True}),
        )
    with patch.object(dt_util, "utcnow", return_value=t0 + timedelta(seconds=301)):
        flow_exp = config_flow.HeatPumpOptimizerOptionsFlow(es)
        flow_exp.hass = hs
        exp_res = await flow_exp.async_step_init(None)
    R.check("expired slot (> 5 min) drops and shows normal menu", exp_res.get("type") == "menu")

    # Unload drops unpopped slot.
    await services.handle_suggest_settings(
        hs,
        SimpleNamespace(data={"entry_id": es.entry_id, "answer": _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "unl")), "stage": True}),
    )
    R.check("a staged proposal leaves nothing in hass.data (#4469)", not any(
        isinstance(v, dict) and (es.entry_id in v or any(isinstance(b, dict) and es.entry_id in b for b in v.values()))
        for v in hs.data.values()), repr(sorted(hs.data)))
    loaded = es.runtime_data
    del es.runtime_data  # what Home Assistant does at unload
    flow_unl = config_flow.HeatPumpOptimizerOptionsFlow(es)
    flow_unl.hass = hs
    unl_res = await flow_unl.async_step_init(None)
    R.check("unload clears staged slot", unl_res.get("type") == "menu")
    es.runtime_data = _Runtime(**vars(loaded))  # and a new one at the next setup

    # Return target: a staged review goes back to init, a pasted one to the menu listing the page.
    async def _staged_flow(val):
        await services.handle_suggest_settings(
            hs,
            SimpleNamespace(data={"entry_id": es.entry_id, "answer": _answer_json((c.CONF_PRICE_WEIGHT, val, "ret")), "stage": True}),
        )
        fl = config_flow.HeatPumpOptimizerOptionsFlow(es)
        fl.hass = hs
        opened = await fl.async_step_init(None)
        assert opened.get("step_id") == "assistant", opened
        return fl

    def _pasted_flow():
        hp, ep = _new_entry(_base_config(), {c.CONF_PRICE_WEIGHT: 1.0})
        fp = config_flow.HeatPumpOptimizerOptionsFlow(ep)
        fp.hass = hp
        return fp

    fl_empty = _pasted_flow()
    await fl_empty.async_step_assistant(None)
    res = await fl_empty.async_step_assistant({assistant.ANSWER_FIELD: "  "})
    R.check("empty answer stays on the page with assistant_no_source (R11-HOTFIX-AI-ASK-SILENT)",
            res.get("type") == "form" and res.get("step_id") == "assistant"
            and res.get("errors") == {"base": "assistant_no_source"}, repr(res.get("errors")))

    fl_pk = _pasted_flow()
    await fl_pk.async_step_assistant(None)
    await fl_pk.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
    res = await fl_pk.async_step_assistant({c.CONF_PRICE_WEIGHT: 3.0})
    R.check("pasted review saved returns to menu_overview_setup",
            res.get("type") == "menu" and res.get("step_id") == "menu_overview_setup", repr(res))

    fl_sk = await _staged_flow(3.5)
    res = await fl_sk.async_step_assistant({c.CONF_PRICE_WEIGHT: 3.5})
    R.check("staged review saved returns to init",
            res.get("type") == "menu" and res.get("step_id") == "init", repr(res))

    fl_sn = await _staged_flow(4.0)
    res = await fl_sn.async_step_assistant({})
    R.check("staged review with no change returns to init",
            res.get("type") == "menu" and res.get("step_id") == "init", repr(res))

    # A page whose parent is init returns to init, which opens a staged proposal.
    await services.handle_suggest_settings(
        hs,
        SimpleNamespace(data={"entry_id": es.entry_id, "answer": _answer_json((c.CONF_PRICE_WEIGHT, 4.5, "fs")), "stage": True}),
    )
    fl_fs = config_flow.HeatPumpOptimizerOptionsFlow(es)
    fl_fs.hass = hs
    fl_fs.cur_step = {"step_id": "menu_sensors"}
    res = await fl_fs.async_step_back(None)
    R.check("Back to the first menu with staged proposal opens the staged review",
            res.get("type") == "form" and res.get("step_id") == "assistant", repr(res))
    fl_fn = config_flow.HeatPumpOptimizerOptionsFlow(es)
    fl_fn.hass = hs
    fl_fn.cur_step = {"step_id": "menu_sensors"}
    res = await fl_fn.async_step_back(None)
    R.check("Back to the first menu with nothing staged returns to init",
            res.get("type") == "menu" and res.get("step_id") == "init", repr(res))

    fl_pn = _pasted_flow()
    await fl_pn.async_step_assistant(None)
    await fl_pn.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
    res = await fl_pn.async_step_assistant({})
    R.check("pasted review with no change returns to menu_overview_setup",
            res.get("type") == "menu" and res.get("step_id") == "menu_overview_setup", repr(res))

    # First-time setup assistant pre-fills quick_setup.
    h_setup = FakeHass()
    setup_flow = config_flow.HeatPumpOptimizerConfigFlow()
    setup_flow.hass = h_setup
    await _first_pages(setup_flow, {"name": "New House", c.CONF_WEATHER_ENTITY: "weather.home"}, "tok")
    finish_menu = await setup_flow.async_step_user_sensors({})
    R.check("finish_setup offers assistant_setup", "assistant_setup" in (finish_menu.get("menu_options") or {}))
    await setup_flow.async_step_assistant_setup(None)
    qs_form = await setup_flow.async_step_assistant_setup({
        assistant.ANSWER_FIELD: _answer_json(("two_zone", True, "2 floors"), (c.CONF_HEATED_AREA, 180.0, "area"))
    })
    # The device page comes first (R12-OWNER-ASSISTANT-GUIDE 1a); left empty, the questions follow.
    qs_form = await setup_flow.async_step_device_prefill({}) if qs_form.get("step_id") == "device_prefill" else qs_form
    qs_markers = {str(getattr(m, "schema", m)): m for m in qs_form["data_schema"].schema}
    R.check(
        "assistant_setup pre-fills quick_setup as suggested_value without persisting yet",
        qs_form.get("step_id") == "quick_setup"
        and c.CONF_HEATED_AREA not in setup_flow._data
        and (qs_markers["two_zone"].description or {}).get("suggested_value") is True
        and (qs_markers[c.CONF_HEATED_AREA].description or {}).get("suggested_value") == 180.0,
    )

    # Admin service registration + control surface parity.
    reg_admin: dict[str, tuple[Any, Any]] = {}
    reg_public: dict[str, Any] = {}

    def _rec_admin(hass_obj, domain, name, handler, schema=None, supports_response=None):
        reg_admin[name] = (schema, supports_response)

    def _rec_pub(domain, name, handler, schema=None, supports_response=None):
        reg_public[name] = (schema, supports_response)

    h_reg = FakeHass()
    h_reg.services.async_register = _rec_pub
    with patch.object(services, "async_register_admin_service", _rec_admin):
        services.async_register_services(h_reg)
    R.check(
        "export_tuning_brief and suggest_settings registered as SupportsResponse.ONLY admin services",
        c.SERVICE_EXPORT_TUNING_BRIEF in reg_admin
        and c.SERVICE_SUGGEST_SETTINGS in reg_admin
        and reg_admin[c.SERVICE_EXPORT_TUNING_BRIEF][1] is services.SupportsResponse.ONLY
        and reg_admin[c.SERVICE_SUGGEST_SETTINGS][1] is services.SupportsResponse.ONLY
        and c.SERVICE_EXPORT_TUNING_BRIEF not in reg_public
        and c.SERVICE_SUGGEST_SETTINGS not in reg_public,
    )

    # Control surface parity: service vs options flow vs core parser.
    parity_ans = _answer_json(
        (c.CONF_PRICE_WEIGHT, 3.0, "tune"),
        (c.CONF_TARGET_TEMP, 22.0, "R2"),
        (c.CONF_PV_EFFICIENCY, 0.9, "pv_off"),
    )
    hp1, ep1 = _new_entry(_base_config(), {c.CONF_PRICE_WEIGHT: 1.0}, loaded=True)
    ep1.runtime_data = _Runtime(effective_config={**ep1.data, **ep1.options}, data={})
    svc_res = await services.handle_suggest_settings(
        hp1, SimpleNamespace(data={"entry_id": ep1.entry_id, "answer": parity_ans, "stage": False})
    )
    fp1 = config_flow.HeatPumpOptimizerOptionsFlow(ep1)
    fp1.hass = hp1
    await fp1.async_step_assistant({assistant.ANSWER_FIELD: parity_ans})
    flow_acc = [i.key for i in fp1._assistant_review["items"]]
    flow_ref = [r.key for r in fp1._assistant_review["refused"]]
    R.check(
        "control surface parity: service and options review accept/refuse identical keys",
        [i["key"] for i in svc_res["accepted"]] == flow_acc == [c.CONF_PRICE_WEIGHT]
        and [r["key"] for r in svc_res["refused"]] == flow_ref == [c.CONF_TARGET_TEMP, c.CONF_PV_EFFICIENCY],
    )

    # Null control 1: install that never opens assistant keeps entry data/options and diagnostics byte-identical.
    from heatpump_optimizer import diagnostics
    hn1, en1 = _new_entry(_base_config(), {c.CONF_PRICE_WEIGHT: 1.5}, loaded=True)
    en1.runtime_data = _Runtime(effective_config={**en1.data, **en1.options}, data={})
    diag_before = json.dumps(diagnostics.redacted_published_sections(hn1, en1, t0), sort_keys=True)
    snap_data, snap_opts = dict(en1.data), dict(en1.options)
    fn1 = config_flow.HeatPumpOptimizerOptionsFlow(en1)
    fn1.hass = hn1
    await fn1.async_step_init(None)
    diag_after = json.dumps(diagnostics.redacted_published_sections(hn1, en1, t0), sort_keys=True)
    R.check(
        "null control 1: unused assistant leaves data, options, and diagnostics byte-identical",
        dict(en1.data) == snap_data and dict(en1.options) == snap_opts and diag_before == diag_after,
    )


async def test_edge_branches_and_errors() -> None:
    """Cover joint shape guard, catalog widgets, caps, review/setup errors, and service refusals."""
    from homeassistant.config_entries import ConfigEntryState
    from homeassistant.exceptions import HomeAssistantError
    from homeassistant.helpers import selector as sel
    from heatpump_optimizer import assistant, assistant_flow, const as c, services, settings_index

    def _new_entry(data, options=None, *, loaded=False, entry_id="test_entry"):
        hass = FakeHass()
        hass.states._states = {}
        entry = FakeEntry(data=dict(data), options=dict(options or {}), entry_id=entry_id)
        if loaded:
            entry.state = ConfigEntryState.LOADED
        hass.config_entries.entries.append(entry)
        return hass, entry

    # Custom catalog widgets: closed select, custom_value select, unknown widget, and gated when=False.
    gate_row = config_flow._F("tuning", "price_weight", 1.0, sel.NumberSelector(sel.NumberSelectorConfig(min=0, max=10, step=1)), when=lambda cfg: bool(cfg.get("extra_gate")), suggest=True)
    sel_row = config_flow._F("tuning", "sel_opt", "a", sel.SelectSelector(sel.SelectSelectorConfig(options=["a", "b"])), suggest=True)
    open_sel = config_flow._F("tuning", "open_opt", "a", sel.SelectSelector(sel.SelectSelectorConfig(options=["a"], custom_value=True)), suggest=True)
    unk_row = config_flow._F("tuning", "unk_opt", "x", object(), suggest=True)
    synth_entries = [SimpleNamespace(key=k, label=k, section=None) for k in ("price_weight", "sel_opt", "open_opt", "unk_opt")]
    synth_cat = assistant.build_catalog(
        synth_entries,
        [gate_row, sel_row, open_sel, unk_row],
        {"extra_gate": False},
        {"tuning": lambda _c: True},
    )
    R.check(
        "custom catalog excludes custom_value, unknown widget, and false when-gate while keeping closed select",
        list(synth_cat.items) == ["sel_opt"] and synth_cat.items["sel_opt"].options == ("a", "b"),
    )

    # Joint shape guard, duplicate key, malformed item, non-finite number, wrong-type select, and _same_value.
    parsed_sel = assistant.parse_tuning_answer(
        json.dumps({
            "format": assistant.ANSWER_FORMAT_VERSION,
            "items": [
                {"key": "sel_opt", "value": "a", "reason": "ok"},
                {"key": "sel_opt", "value": "b", "reason": "dup"},
            ],
        }),
        synth_cat,
        {"sel_opt": "c"},
        lambda _c: (False, False, False, False, False),
    )
    bad_item = assistant.parse_tuning_answer(
        json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": 123, "value": "a", "reason": "bad key"}]}),
        synth_cat,
        {"sel_opt": "c"},
        lambda _c: (False, False, False, False, False),
    )
    bad_sel_type = assistant.parse_tuning_answer(
        _answer_json(("sel_opt", 9, "non-str")),
        synth_cat,
        {},
        lambda _c: (False, False, False, False, False),
    )
    nan_ok, nan_cls, _ = assistant._validate_number(
        assistant._CatalogItem("p", "tuning", "p", None, "number", 0.0, 10.0, 0.5, None), float("nan")
    )
    base = _base_config()
    h_cat = FakeHass()
    entries_base = settings_index.index(
        config_flow._OPTION_PAGES, config_flow._page_schema, _options_catalogue("en"), dict(base), h_cat, [dict(base)]
    )
    cat_full = assistant.build_catalog(
        entries_base,
        config_flow._OPTION_FIELDS,
        base,
        assistant_flow.page_gates(),
        assistant.build_row_gates(),
    )
    joint_parsed = assistant.parse_tuning_answer(
        _answer_json((c.CONF_PRICE_WEIGHT, 2.0, "a"), (c.CONF_COMFORT_WEIGHT, 3.0, "b")),
        cat_full,
        base,
        lambda cfg: (cfg.get(c.CONF_PRICE_WEIGHT) == 2.0 and cfg.get(c.CONF_COMFORT_WEIGHT) == 3.0, False, False, False, False),
    )
    R.check(
        "joint shape guard, duplicate key, non-finite number, wrong-type select, and _same_value checked",
        len(parsed_sel.accepted) == 1
        and bad_item.error == "malformed-item"
        and any(r.reason_class == "duplicate-key" for r in parsed_sel.refused)
        and any(r.reason_class == "wrong-type" for r in bad_sel_type.refused)
        and (not nan_ok and nan_cls == "out-of-range")
        and len(joint_parsed.accepted) == 0
        and len(joint_parsed.refused) == 2
        and all(r.reason_class == "changes-plant-shape" for r in joint_parsed.refused)
        and not assistant._same_value(True, 1)
        and assistant._same_value("x", "x"),
    )

    # Brief metadata, leaf errors, and size caps.
    synth_brief = assistant.build_tuning_brief(
        synth_cat,
        {"sel_opt": "a"},
        lambda _c: (False, False, False, False, False),
        [],
        {},
    )
    R.check("select brief block includes options", synth_brief["config"]["sel_opt"]["options"] == ["a", "b"])

    bad_checks = []
    for fn in (
        lambda: assistant._check_scalar(1, "boolean"),
        lambda: assistant._check_scalar(True, "int"),
        lambda: assistant._check_scalar(1, "bad_kind"),
        lambda: assistant._brief_config_block(cat_full, {**base, c.CONF_PRICE_WEIGHT: "bad"}),
        lambda: assistant._brief_config_block(cat_full, {**base, c.CONF_CONFIDENCE_MARGINS_ENABLED: "yes"}),
        lambda: assistant.build_tuning_brief(cat_full, {**base, c.CONF_TWO_ZONE_MODE: "bogus"}, assistant_flow.shape_tuple, [], {}),
        lambda: assistant.build_tuning_brief(cat_full, base, assistant_flow.shape_tuple, [], {"inputs": {"stale_inputs": "not-seq"}}),
        lambda: assistant._apply_brief_row({}, assistant._BriefEntry("x", "unknown", ("x",), "boolean"), catalog=cat_full, stored=base, shape_map={}, enum_choices={}, optional_entity_keys=[], sections={}),
    ):
        try:
            fn()
            bad_checks.append(False)
        except ValueError:
            bad_checks.append(True)
    with patch.object(assistant, "_MAX_BRIEF_BYTES", 20), patch.object(assistant, "_MAX_PROMPT_BRIEF_BYTES", 20):
        cap_errs = []
        for fn in (
            lambda: assistant.build_tuning_brief(cat_full, base, assistant_flow.shape_tuple, [], {}),
            lambda: assistant.render_tuning_prompt({"a": 1}, "en"),
            lambda: assistant.build_setup_brief(),
        ):
            try:
                fn()
                cap_errs.append(False)
            except ValueError:
                cap_errs.append(True)
    with patch.object(assistant, "_MAX_PROMPT_BRIEF_BYTES", 50):
        try:
            assistant.render_tuning_prompt({"a": 1}, "en")
            cap_errs.append(False)
        except ValueError:
            cap_errs.append(True)
    R.check("brief scalar/enum/source/size-cap guards raise ValueError", all(bad_checks) and cap_errs == [True, True, True, True])

    # Flow branches: export bad reply, brief ValueError, review None re-render, out-of-range edit, dynamic stored key, after_save, setup refusals.
    h_err, e_err = _new_entry({**base, c.CONF_BUILDING_STRUCTURE: "brick"}, {c.CONF_PRICE_WEIGHT: 1.0, c.CONF_WINDOW_AREA: 10.0})
    f_err = config_flow.HeatPumpOptimizerOptionsFlow(e_err)
    f_err.hass = h_err
    bad_export = await f_err.async_step_assistant({assistant.ANSWER_FIELD: "not json"})
    await f_err.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_WINDOW_AREA, 14.0, "south"))})
    rerender = await f_err.async_step_assistant(None)
    oor_review = await f_err.async_step_assistant({c.CONF_WINDOW_AREA: 999.0})
    saved_review = await f_err.async_step_assistant({
        c.CONF_WINDOW_AREA: 14.0,
        c.CONF_AFTER_SAVE: config_flow.AFTER_SAVE_MENU,
    })

    h_bad, e_bad = _new_entry(base, {c.CONF_PRICE_WEIGHT: "oops"})
    f_bad = config_flow.HeatPumpOptimizerOptionsFlow(e_bad)
    f_bad.hass = h_bad
    brief_fail = await f_bad.async_step_assistant(None)

    h_s = FakeHass()
    f_s = config_flow.HeatPumpOptimizerConfigFlow()
    f_s.hass = h_s
    await _first_pages(f_s, {"name": "S", c.CONF_WEATHER_ENTITY: "w.h"}, "t")
    await f_s.async_step_user_sensors({})
    s_empty = await f_s.async_step_assistant_setup({assistant.ANSWER_FIELD: ""})
    s_bad = await f_s.async_step_assistant_setup({assistant.ANSWER_FIELD: "{bad"})
    s_refused = await f_s.async_step_assistant_setup({assistant.ANSWER_FIELD: _answer_json((c.CONF_TARGET_TEMP, 21.0, "R2"))})

    R.check(
        "flow handles export/review/setup error branches and dynamic stored save cleanly",
        bad_export.get("errors", {}).get(assistant.ANSWER_FIELD) == "assistant_bad_format"
        and rerender.get("step_id") == "assistant"
        and oor_review.get("errors", {}).get(c.CONF_WINDOW_AREA) == "stored_value_out_of_range"
        and saved_review.get("type") == "menu"
        and e_err.options.get(c.CONF_WINDOW_AREA) == 14.0
        and brief_fail.get("errors", {}).get("base") == "assistant_brief_failed"
        and brief_fail["description_placeholders"]["refused_fields"].startswith(c.CONF_PRICE_WEIGHT + " (")
        and str(assistant.StoredValueError("why", "Label", options=("x",))) == "why"
        and s_empty.get("step_id") == "finish_setup"
        and s_bad.get("errors", {}).get(assistant.ANSWER_FIELD) == "assistant_bad_format"
        and s_refused.get("errors", {}).get(assistant.ANSWER_FIELD) == "assistant_all_refused",
    )

    # Admin service error branches: multi-entry ambiguity, brief failure, >12 items, bad JSON.
    h_svc, e_svc1 = _new_entry(base, {c.CONF_PRICE_WEIGHT: 1.0}, entry_id="e1", loaded=True)
    e_svc2 = FakeEntry(data=base, options={c.CONF_PRICE_WEIGHT: "oops"}, entry_id="e2")
    e_svc2.state = ConfigEntryState.LOADED
    h_svc.config_entries.entries.append(e_svc2)
    svc_errs = []
    for coro in (
        services.handle_export_tuning_brief(h_svc, SimpleNamespace(data={})),
        services.handle_export_tuning_brief(h_svc, SimpleNamespace(data={"entry_id": "e2"})),
        services.handle_suggest_settings(h_svc, SimpleNamespace(data={"entry_id": "e1", "answer": json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": c.CONF_PRICE_WEIGHT, "value": 1.5, "reason": "x"} for _ in range(13)]})})),
        services.handle_suggest_settings(h_svc, SimpleNamespace(data={"entry_id": "e1", "answer": "bad json"})),
    ):
        try:
            await coro
            svc_errs.append("no-error")
        except ServiceValidationError as err:
            svc_errs.append(err.translation_key)
        except HomeAssistantError as err:
            svc_errs.append(err.translation_key)
    R.check(
        "admin services raise translated errors on ambiguity, brief failure, >12 items, and bad format",
        svc_errs == ["assistant_entry_id_required", "assistant_brief_failed", "assistant_too_many", "assistant_bad_format"],
        repr(svc_errs),
    )

    # Boundary & mutant-killing controls across assistant, assistant_flow, and services.
    zero_step_spec = assistant._widget_spec(sel.NumberSelector(sel.NumberSelectorConfig(min=0, max=10, step=0)))
    assert zero_step_spec is not None and zero_step_spec["step"] is None
    assert c.CONF_TARGET_TEMP not in cat_full.owning_pages
    assert assistant._sanitize_reason("r" * 200) == "r" * 200
    assert assistant._sanitize_reason("r" * 201).endswith("…") and len(assistant._sanitize_reason("r" * 201)) == 200
    assert assistant._same_value(2, 2.0) is True
    assert assistant._same_value(1.0, 1.0 + 1e-10) is True
    assert assistant._same_value(1.0, "1.0") is False
    assert synth_brief["config"]["sel_opt"]["value"] == "a"
    assert assistant._is_on_step_grid(1e-6, 0.0, 0.5) is True
    assert assistant._is_on_step_grid(0.5 + 1e-6 * 0.9, 0.0, 0.5) is True
    assert assistant._is_on_step_grid(1000.0 + 1e-6 * 900.0, 0.0, 0.5) is True
    assert assistant._is_on_step_grid(1000.0 + 1e-6 * 1100.0, 0.0, 0.5) is False
    assert assistant._enum_choices([SimpleNamespace(key=c.CONF_TWO_ZONE_MODE, widget=sel.SelectSelector(sel.SelectSelectorConfig(options=["opt_x"])))])[c.CONF_TWO_ZONE_MODE] == ("opt_x",)
    assert c.CONF_TWO_ZONE_MODE in assistant._enum_choices([SimpleNamespace(key=c.CONF_TWO_ZONE_MODE, widget=object())])
    assert assistant._strip_json_fence("```json\n{}\n```") == "{}"
    assert assistant._strip_json_fence("```json\n```") == ""
    assert assistant._strip_json_fence("```json\n{}") == "```json\n{}"
    assert assistant._strip_json_fence("```{}") == "```{}"
    assert assistant._parse_json_envelope("   ") == (None, "unknown-format")

    full_12 = assistant.parse_tuning_answer(
        json.dumps({
            "format": assistant.ANSWER_FORMAT_VERSION,
            "items": [{"key": c.CONF_PRICE_WEIGHT, "value": 1.5, "reason": "k"}]
            + [{"key": f"unknown_{i}", "value": 1, "reason": "u"} for i in range(11)],
        }),
        cat_full,
        base,
        assistant_flow.shape_tuple,
    )
    none_stored = assistant.parse_tuning_answer(
        _answer_json((c.CONF_PRICE_WEIGHT, 2.0, "set"), (c.CONF_COMFORT_WEIGHT, 1.0, "same")),
        cat_full,
        {**base, c.CONF_PRICE_WEIGHT: None, c.CONF_COMFORT_WEIGHT: 1.0},
        assistant_flow.shape_tuple,
    )
    single_vs_joint = assistant.parse_tuning_answer(
        _answer_json((c.CONF_COMFORT_WEIGHT, 9.9, "flip"), (c.CONF_PRICE_WEIGHT, 2.0, "keep")),
        cat_full,
        base,
        lambda cfg: (cfg.get(c.CONF_COMFORT_WEIGHT) == 9.9, False, False, False, False),
    )

    brief_stored = {**base, c.CONF_OUTAGE_RECOVERY_ENABLED: True}
    brief_meta = assistant.build_tuning_brief(cat_full, brief_stored, assistant_flow.shape_tuple, [], {})
    pw_meta = brief_meta["config"][c.CONF_PRICE_WEIGHT]
    opt_meta = brief_meta["config"][c.CONF_OPTIMIZATION_INTERVAL]
    b_bytes = len(json.dumps(brief_meta, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    with patch.object(assistant, "_MAX_BRIEF_BYTES", b_bytes):
        assert "config" in assistant.build_tuning_brief(cat_full, brief_stored, assistant_flow.shape_tuple, [], {})
    p_text = assistant.render_tuning_prompt({"a": 1}, "en")
    p_bytes = len(p_text.encode("utf-8"))
    with patch.object(assistant, "_MAX_BRIEF_BYTES", 7), patch.object(assistant, "_MAX_PROMPT_BRIEF_BYTES", p_bytes):
        assert len(assistant.render_tuning_prompt({"a": 1}, "en").encode("utf-8")) == p_bytes
    with patch.object(assistant, "_MAX_BRIEF_BYTES", 6), patch.object(assistant, "_MAX_PROMPT_BRIEF_BYTES", 10000):
        try:
            assistant.render_tuning_prompt({"a": 1}, "en")
            assert False, "expected brief byte limit error"
        except ValueError:
            pass
    sb_raw = assistant.build_setup_brief()
    sb_bytes = len(json.dumps(sb_raw, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
    with patch.object(assistant, "_MAX_BRIEF_BYTES", sb_bytes):
        assert "questions" in assistant.build_setup_brief()

    t0 = datetime(2026, 6, 1, 12, 0, tzinfo=timezone.utc)
    h_b, e_b = _new_entry({**base, c.CONF_BUILDING_PRESET_ENABLED: True, c.CONF_WINDOW_AREA: 10.0}, {c.CONF_PRICE_WEIGHT: 1.0})
    e_b.runtime_data = _Runtime()
    staged_ret = assistant_flow.stage_proposal(e_b, [assistant.AcceptedSuggestion(c.CONF_PRICE_WEIGHT, 2.0, "up", "tuning")], [], now=t0)
    exact_ttl = assistant_flow._pop_staged_proposal(e_b, now=t0 + timedelta(seconds=assistant.STAGING_TTL_SECONDS))
    ctx_b = config_flow.assistant_runtime()
    preset_sub = assistant_flow._page_submit_as_stored(
        ctx_b,
        "building_preset",
        {**base, c.CONF_BUILDING_PRESET_ENABLED: True, c.CONF_WINDOW_AREA: 12.0, "building_era": "1980s"},
        {c.CONF_WINDOW_AREA: 15.0},
    )
    preset_sub_absent = assistant_flow._page_submit_as_stored(
        ctx_b, "building_preset", {**base, c.CONF_BUILDING_PRESET_ENABLED: True}, {}
    )

    f_b = config_flow.HeatPumpOptimizerOptionsFlow(e_b)
    f_b.hass = h_b
    blank_opt = await f_b.async_step_assistant({assistant.ANSWER_FIELD: "   "})
    rev_form = await f_b.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 2.5, "up"), (c.CONF_TARGET_TEMP, 22.0, "no"))})
    close_res = await f_b.async_step_assistant({c.CONF_PRICE_WEIGHT: 2.5, c.CONF_AFTER_SAVE: config_flow.AFTER_SAVE_CLOSE})

    f_mix = config_flow.HeatPumpOptimizerConfigFlow()
    f_mix.hass = FakeHass()
    await _first_pages(f_mix, {"name": "M", c.CONF_WEATHER_ENTITY: "w.h"}, "t")
    await f_mix.async_step_user_sensors({})
    setup_form_res = await f_mix.async_step_assistant_setup(None)
    setup_mixed_res = await f_mix.async_step_assistant_setup({assistant.ANSWER_FIELD: _answer_json(("two_zone", True, "ok"), (c.CONF_TARGET_TEMP, 21.0, "R2"))})
    setup_mixed_res = await f_mix.async_step_device_prefill({})

    svc_no_stage = await services.handle_suggest_settings(
        h_svc,
        SimpleNamespace(data={"entry_id": "e1", "stage": True, "answer": _answer_json((c.CONF_PRICE_WEIGHT, 1.0, "same"))}),
    )
    R.check(
        "boundary controls kill exact limits, unchanged tracking, summary placeholders, and empty-stage guard",
        full_12.error is None
        and len(none_stored.accepted) == 1
        and none_stored.unchanged == (c.CONF_COMFORT_WEIGHT,)
        and len(single_vs_joint.accepted) == 1
        and single_vs_joint.accepted[0].key == c.CONF_PRICE_WEIGHT
        and brief_meta["config"][c.CONF_OUTAGE_RECOVERY_ENABLED]["value"] is True
        and all(k in pw_meta for k in ("min", "max"))
        and all(k in opt_meta for k in ("min", "max", "step"))
        and opt_meta.get("unit") == "min"
        and staged_ret.items[0].key == c.CONF_PRICE_WEIGHT
        and exact_ttl is not None
        and preset_sub.get(c.CONF_WINDOW_AREA) == 15.0
        and preset_sub.get(c.CONF_BUILDING_PRESET_ENABLED) is True
        and preset_sub.get("building_era") == "1980s"
        and "building_era" not in preset_sub_absent
        and blank_opt.get("errors") == {"base": "assistant_no_source"} and blank_opt.get("step_id") == "assistant"
        and c.CONF_PRICE_WEIGHT in rev_form["description_placeholders"]["summary"]
        and c.CONF_TARGET_TEMP in rev_form["description_placeholders"]["summary"]
        and close_res.get("type") == "create_entry"
        and setup_form_res.get("data_schema") is not None
        and setup_mixed_res.get("step_id") == "quick_setup"
        and services.SERVICE_SCHEMA_EXPORT_TUNING_BRIEF({"entry_id": "e1"}) == {"entry_id": "e1"}
        and svc_no_stage["accepted"] == []
        and assistant_flow._pop_staged_proposal(e_svc1) is None,
    )


async def test_mutation_survivor_kills() -> None:
    from heatpump_optimizer import assistant, assistant_flow, const as c

    R.section("Mutation survivor kills")
    # 1. size caps at the exact boundary.
    def _brief_of(n_bytes):
        base = len(json.dumps({"p": ""}, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        return {"p": "x" * (n_bytes - base)}

    def _raises(fn):
        try:
            fn()
            return False
        except ValueError:
            return True

    b8192, b8193 = _brief_of(8192), _brief_of(8193)
    R.check("survivor: brief cap accepts exactly the 8 kB cap", not _raises(lambda: assistant._render_prompt(b8192, "en", "H.", "scope", "T")))
    R.check("survivor: brief cap refuses cap+1 bytes", _raises(lambda: assistant._render_prompt(b8193, "en", "H.", "scope", "T")))
    small = {"p": "x"}
    cap = 12288
    base_len = len(assistant._render_prompt(small, "en", "H.", "scope", "T").encode("utf-8"))
    at_cap = assistant._render_prompt(small, "en", "H.", "scope", "T", extra="y" * (cap - base_len))
    R.check("survivor: prompt cap accepts exactly the 12 kB cap", len(at_cap.encode("utf-8")) == cap)
    R.check("survivor: prompt cap refuses cap+1 bytes",
            _raises(lambda: assistant._render_prompt(small, "en", "H.", "scope", "T", extra="y" * (cap - base_len + 1))))

    one_item = assistant._CatalogItem("p", "tuning", "p", None, "number", 0.0, 10.0, 0.5, None)
    one_cat = assistant.CatalogSnapshot({"p": one_item}, frozenset(), frozenset(), {})
    R.check("survivor: brief config block marks an absent key unset",
            assistant._brief_config_block(one_cat, {})["p"]["value"] == "unset")
    R.check("survivor: brief config block keeps finite out-of-range number",
            assistant._brief_config_block(one_cat, {"p": 99.0})["p"]["value"] == 99.0)

    # 2. number step.
    R.check("survivor: fractional step kept", assistant._number_widget_spec({"step": 0.5, "min": 0, "max": 5})["step"] == 0.5)

    # 3-5. registry mark handling.
    unmarked = SimpleNamespace(key="zz_unmarked", step="tuning", widget=bool, default=1.0, when=None)
    cat = assistant.build_catalog([SimpleNamespace(key="zz_unmarked", label="Z", section=None)], [unmarked], {})
    R.check("survivor: row without suggest attr is unmarked in catalog",
            "zz_unmarked" not in cat.items and "zz_unmarked" not in cat.marked_keys and "zz_unmarked" not in cat.owning_pages)

    def _assert_marks(rows):
        try:
            assistant.assert_registry_marks(
                rows,
                two_zone_fields=TWO_ZONE_FIELDS,
                page_gates=assistant_flow.page_gates(),
                by_hass_type=config_flow._ByHass,
                computed_type=config_flow._Computed,
                zone_gate_fn=config_flow.two_zone_from_config,
            )
            return ""
        except AssertionError as err:
            return str(err) or "AssertionError"

    by_hass_unmarked = SimpleNamespace(
        key="zz_h", step="tuning", widget=config_flow._ByHass(lambda hass, cur: None), default=1.0, when=None
    )
    R.check("survivor: unmarked _ByHass row passes assertion", _assert_marks([by_hass_unmarked]) == "")

    class TextSelector:
        pass

    bad_widget = SimpleNamespace(key="zz_t", step="tuning", widget=TextSelector(), default="", when=None, suggest=True)
    R.check("survivor: marked non-suggestible widget refused", "non-suggestible widget" in _assert_marks([bad_widget]))
    dup_a = SimpleNamespace(key="zz_d", step="tuning", widget=bool, default=False, when=None, suggest=True)
    dup_b = SimpleNamespace(key="zz_d", step="building", widget=bool, default=False, when=None, suggest=True)
    R.check("survivor: duplicate marked key on two pages refused", "multiple pages" in _assert_marks([dup_a, dup_b]))

    # 6-8. helpers.
    R.check("survivor: markdown link keeps text only",
            assistant._sanitize_reason("[docs](relative/path)") == "docs"
            and assistant._sanitize_reason("see [docs](https://a.example/b) now") == "see docs now")
    R.check("survivor: _same_value tolerance is 1e-9 relative", assistant._same_value(1000.0, 1000.0000005) is True)
    R.check("survivor: step grid with no minimum is anchored at 0", assistant._is_on_step_grid(0.6, None, 0.3) is True)

    # 9. brief rows from a custom path table.
    table = (
        assistant._BriefEntry("dhw_on", "shape_bool", ("dhw_on",), "boolean"),
        assistant._BriefEntry(c.CONF_TWO_ZONE_MODE, "shape_enum", (c.CONF_TWO_ZONE_MODE,), "enum"),
        assistant._BriefEntry("stale_count", "inputs", ("stale_inputs",), "len"),
    )
    empty_cat = assistant.build_catalog([], [], {})
    valid_mode = assistant.TWO_ZONE_MODES[0]

    def _brief(stored):
        return assistant.build_tuning_brief(
            empty_cat, stored, lambda cfg: (True, False, False, False, False), (), {},
            registry_rows=config_flow._OPTION_FIELDS, path_table=table,
        )

    set_brief = _brief({c.CONF_TWO_ZONE_MODE: valid_mode})
    unset_brief = _brief({})
    R.check("survivor: shape_bool row reported", set_brief["shape"]["dhw_on"] is True)
    R.check("survivor: shape_enum stored value reported", set_brief["shape"][c.CONF_TWO_ZONE_MODE] == valid_mode)
    R.check("survivor: shape_enum absent reports unset", unset_brief["shape"][c.CONF_TWO_ZONE_MODE] == "unset")
    R.check("survivor: inputs without section report 0", set_brief["inputs"]["stale_count"] == 0
            and type(set_brief["inputs"]["stale_count"]) is int)

    # 10-11. setup prompt and area bounds.
    R.check("survivor: prompt keeps non-ascii", "m²" in assistant.render_setup_prompt(assistant.build_setup_brief(), "en"))

    def _area(v):
        return assistant.parse_setup_answer(_answer_json((c.CONF_HEATED_AREA, v, "r")))

    R.check("survivor: heated area 25 accepted", [i.key for i in _area(25.0).accepted] == [c.CONF_HEATED_AREA])
    R.check("survivor: heated area 1500 refused", not _area(1500.0).accepted)

    # 12. review summary.
    acc = assistant.AcceptedSuggestion(c.CONF_PRICE_WEIGHT, 2.0, "up", "tuning")
    ref = assistant.RefusedSuggestion("zz_k", 1, "unknown", "nope")
    both = assistant_flow._format_review_summary([acc], [ref], {}, empty_cat)
    none = assistant_flow._format_review_summary([], [], {}, empty_cat)
    R.check("survivor: summary headers present", "Proposed changes:" in both and "Refused:" in both and "No changes to apply" in none)

    # 13. review slot cleared.
    def _new(options):
        hass = FakeHass()
        hass.states._states = {}
        entry = FakeEntry(data=_base_config(), options=dict(options))
        hass.config_entries.entries.append(entry)
        return hass, entry

    flows = []
    for submit_value in (2.0, 3.0):
        hass, entry = _new({c.CONF_PRICE_WEIGHT: 2.0})
        flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = hass
        await flow.async_step_assistant(None)
        await flow.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
        await flow.async_step_assistant({c.CONF_PRICE_WEIGHT: submit_value})
        flows.append(flow)
    R.check("survivor: review slot cleared when nothing kept", flows[0]._assistant_review is None)
    R.check("survivor: review slot cleared after save", flows[1]._assistant_review is None)

    # 14. two-page review save equals the two hand saves in page order.
    async def _two_page(seed, items, pages):
        h1, e1 = _new(seed)
        f1 = config_flow.HeatPumpOptimizerOptionsFlow(e1)
        f1.hass = h1
        await f1.async_step_assistant(None)
        await f1.async_step_assistant({assistant.ANSWER_FIELD: _answer_json(*((k, v, "r") for k, v in items))})
        await f1.async_step_assistant(dict(items))
        h2, e2 = _new(seed)
        f2 = config_flow.HeatPumpOptimizerOptionsFlow(e2)
        f2.hass = h2
        for page, key, val in pages:
            stored = {**e2.data, **e2.options}
            sub = {r.key: stored[r.key] for r in config_flow._page_rows(page, stored)
                   if r.default is not config_flow._DYNAMIC and r.key in stored}
            sub[key] = val
            await getattr(f2, f"async_step_{page}")(sub)
        return dict(e1.options) == dict(e2.options), e1.options, e2.options

    # The thermal page restates the mass the preset page derives: only a save that
    # sees the preset page's output keeps the questionnaire armed.
    hp, ep = _new({c.CONF_BUILDING_PRESET_ENABLED: True})
    fp = config_flow.HeatPumpOptimizerOptionsFlow(ep)
    fp.hass = hp
    await fp.async_step_building_preset({c.CONF_BUILDING_PRESET_ENABLED: True, c.CONF_WINDOW_AREA: 24.0})
    derived_mass = ep.options[c.CONF_HOUSE_THERMAL_MASS]
    ok14, o1, o2 = await _two_page(
        {c.CONF_BUILDING_PRESET_ENABLED: True},
        [(c.CONF_WINDOW_AREA, 24.0), (c.CONF_HOUSE_THERMAL_MASS, derived_mass)],
        [("building_preset", c.CONF_WINDOW_AREA, 24.0), ("thermal_model", c.CONF_HOUSE_THERMAL_MASS, derived_mass)],
    )
    R.check("survivor: two-page review save equals hand saves in page order", ok14, f"rev={o1} hand={o2}")


def _typed(*items, fmt="hpo-suggest/1"):
    """The structured ``data`` an AI Task entity returns for (key, value, reason) rows."""
    out = []
    for key, value, reason in items:
        field = "value_boolean" if isinstance(value, bool) else "value_text" if isinstance(value, str) else "value_number"
        out.append({"key": key, "reason": reason, field: value})
    return {"format": fmt, "items": out}


def _field_keys(form):
    return {str(getattr(m, "schema", m)) for m in form["data_schema"].schema}


async def test_ai_task_transport() -> None:
    R.section("5. AI Task transport (part 3): floor, typed, outcomes, parity, null controls")
    from homeassistant.components import ai_task
    from homeassistant.config_entries import ConfigEntryState
    from homeassistant.exceptions import HomeAssistantError
    from heatpump_optimizer import assistant, assistant_flow, const as c, services

    GOOD = "ai_task.good"
    box: dict[str, Any] = {"v": _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))}

    def _reply(data):
        v = box["v"]
        return v(data) if callable(v) else v

    def _mk(data=None, options=None, *, stub=None):
        hass = FakeHass()
        hass.states._states = {}
        entry = FakeEntry(data=dict(data or _base_config()), options=dict(options or {}))
        entry.state = ConfigEntryState.LOADED
        entry.runtime_data = _Runtime(effective_config={**entry.data, **entry.options}, data={})
        hass.config_entries.entries.append(entry)
        calls = ai_task.async_setup_stub(hass, stub, _reply) if stub is not None else None
        flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = hass
        return hass, entry, flow, calls

    def _ai_calls(hass):
        return [x for x in hass.services.calls if x[0] == "ai_task"]

    def _review(flow):
        rev = flow._assistant_review
        if rev is None:
            return None
        return ([(i.key, i.value) for i in rev["items"]], [(r.key, r.reason_class) for r in rev["refused"]])

    R.check("literals equal upstream names", (assistant_flow.AI_TASK_DOMAIN, assistant_flow.AI_TASK_SERVICE_GENERATE_DATA, assistant_flow.AI_TASK_FEATURE_GENERATE_DATA)
            == (ai_task.DOMAIN, ai_task.SERVICE_GENERATE_DATA, int(ai_task.AITaskEntityFeature.GENERATE_DATA)))
    R.check("timeout constant is 60 s", assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60)
    R.check("transport error keys", assistant_flow.TRANSPORT_ERROR_KEYS == {
        "unavailable": "assistant_ai_task_unavailable", "failed": "assistant_ai_task_failed"})

    # --- floor: no ai_task service ---
    hass, entry, flow, _ = _mk()
    page = await flow.async_step_assistant(None)
    R.check("floor: options page keeps part 2's single field", _field_keys(page) == {assistant.ANSWER_FIELD}, str(_field_keys(page)))
    setup = config_flow.HeatPumpOptimizerConfigFlow()
    setup.hass = hass
    await _first_pages(setup, {"name": "New House", c.CONF_WEATHER_ENTITY: "weather.home"}, "tok")
    menu = await setup.async_step_user_sensors({})
    R.check("floor: finish_setup has no ai_task option", "assistant_setup_ai_task" not in menu["menu_options"]
            and "assistant_setup" in menu["menu_options"])
    try:
        await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD}))
        err = None
    except ServiceValidationError as e:
        err = e
    R.check("floor: action with entity raises unavailable", err is not None and err.translation_key == "assistant_ai_task_unavailable")
    R.check("floor: no ai_task call recorded", _ai_calls(hass) == [])
    floor_paste = None
    await flow.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
    floor_paste = _review(flow)

    # --- typed: stub present ---
    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    page = await flow.async_step_assistant(None)
    R.check("typed: options page adds the entity field", _field_keys(page) == {assistant.ANSWER_FIELD, assistant.AI_TASK_FIELD}, str(_field_keys(page)))
    shown = page["description_placeholders"]["summary"]
    res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
    R.check("typed: entity-only submit opens the review", res.get("step_id") == "assistant" and _review(flow) == floor_paste and floor_paste is not None, str(_review(flow)))
    R.check("typed: call data is exactly four keys", len(calls) == 1 and set(calls[0]) == {"task_name", "entity_id", "instructions", "structure"}, str(set(calls[0])) if calls else "none")
    R.check("typed: instructions equal the shown prompt", calls[0]["instructions"] == shown and calls[0]["entity_id"] == GOOD
            and calls[0]["structure"] == assistant.suggest_structure(tuple(
                (await flow._load_entry_catalog(flow._assistant_ctx)).items)))
    R.check("typed: nothing written before review save", not hass.config_entries.updated)

    setup = config_flow.HeatPumpOptimizerConfigFlow()
    setup.hass = hass
    await _first_pages(setup, {"name": "New House", c.CONF_WEATHER_ENTITY: "weather.home"}, "tok")
    menu = await setup.async_step_user_sensors({})
    R.check("typed: finish_setup offers the ai_task option after assistant_setup",
            list(menu["menu_options"])[:3] == ["quick_setup", "assistant_setup", "assistant_setup_ai_task"], str(list(menu["menu_options"])))
    form = await setup.async_step_assistant_setup_ai_task(None)
    R.check("typed: setup step has notes and entity", form["step_id"] == "assistant_setup_ai_task"
            and _field_keys(form) == {assistant.NOTES_FIELD, assistant.AI_TASK_FIELD})
    R.check("typed: setup step empty entity goes back to finish_setup",
            (await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "x", assistant.AI_TASK_FIELD: ""})).get("step_id") == "finish_setup")
    box["v"] = _typed(("two_zone", True, "2 floors"))
    n_before = len(calls)
    out = await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "two floors", assistant.AI_TASK_FIELD: GOOD})
    out = await setup.async_step_device_prefill({}) if out.get("step_id") == "device_prefill" else out
    R.check("typed: setup answer pre-fills quick_setup, nothing stored", out.get("step_id") == "quick_setup"
            and setup._assistant_setup_suggestions == {"two_zone": True}
            and "two floors" not in str(setup._data) and GOOD not in str(setup._data))
    R.check("typed: setup instructions carry the notes", calls[n_before]["instructions"]
            == assistant.render_setup_prompt(assistant.build_setup_brief(), "en", "two floors")
            and calls[n_before]["structure"] == assistant.suggest_structure(assistant.SETUP_KEYS))
    box["v"] = _typed((c.CONF_TARGET_TEMP, 21.0, "R2"))
    out = await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
    R.check("typed: setup refusal-only answer errors on base", out.get("step_id") == "assistant_setup_ai_task" and out["errors"] == {"base": "assistant_all_refused"}, str(out.get("errors")))
    # Both arms of the refusal-only test: one accepted row beside a refused one
    # pre-fills quick_setup with the accepted row alone, not an error.
    setup._assistant_setup_suggestions = None
    box["v"] = _typed(("two_zone", True, "2 floors"), (c.CONF_TARGET_TEMP, 21.0, "R2"))
    out = await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
    R.check("typed: setup mixed answer pre-fills the accepted row", out.get("step_id") == "quick_setup"
            and setup._assistant_setup_suggestions == {"two_zone": True}, str(out.get("step_id")) + str(out.get("errors")))
    box["v"] = _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))
    exported = await services.handle_export_tuning_brief(hass, SimpleNamespace(data={"entry_id": entry.entry_id}))
    n_before = len(calls)
    act = await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD, "stage": False}))
    R.check("typed: action works and sends the exported prompt", [(a["key"], a["value"]) for a in act["accepted"]] == [(c.CONF_PRICE_WEIGHT, 3.0)]
            and calls[n_before]["instructions"] == exported["prompt"] and set(act) >= {"entry_id", "brief", "accepted", "refused", "unchanged", "staged", "staged_at"})

    # --- presence rows ---
    for label, stub in (("service only, no entity", {}), ("entity without bit 1", {"ai_task.nobit": 2})):
        h, e, f, _ = _mk(stub=stub)
        pg = await f.async_step_assistant(None)
        R.check(f"presence: {label} hides the field", _field_keys(pg) == {assistant.ANSWER_FIELD})
        s2 = config_flow.HeatPumpOptimizerConfigFlow()
        s2.hass = h
        await _first_pages(s2, {"name": "N", c.CONF_WEATHER_ENTITY: "weather.home"}, "t")
        R.check(f"presence: {label} hides the menu option", "assistant_setup_ai_task" not in (await s2.async_step_user_sensors({}))["menu_options"])
    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    await flow.async_step_assistant(None)
    hass.states._states.pop(GOOD)
    res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
    R.check("presence: last entity removed before submit errors on base, the field gone",
            res["errors"] == {"base": "assistant_ai_task_unavailable"} and calls == []
            and assistant.AI_TASK_FIELD not in _field_keys(res), str(res.get("errors")))
    # Null control: another capable entity remains, so the field is still shown and keeps the error.
    hass, entry, flow, calls = _mk(stub={GOOD: 1, "ai_task.other": 1})
    await flow.async_step_assistant(None)
    hass.states._states.pop(GOOD)

    def _gone(_data):
        raise ServiceValidationError("entity not found")
    box["v"] = _gone
    res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
    box["v"] = _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))
    R.check("presence: entity removed while another remains keeps the error on the shown field",
            res["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_unavailable"}
            and assistant.AI_TASK_FIELD in _field_keys(res), str(res.get("errors")))
    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    s3 = config_flow.HeatPumpOptimizerConfigFlow()
    s3.hass = hass
    await _first_pages(s3, {"name": "N", c.CONF_WEATHER_ENTITY: "weather.home"}, "t")
    await s3.async_step_user_sensors({})
    await s3.async_step_assistant_setup_ai_task(None)
    hass.states._states.pop(GOOD)
    res = await s3.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
    R.check("presence: setup entity removed before submit errors on base, the field gone",
            res.get("step_id") == "assistant_setup_ai_task" and res["errors"] == {"base": "assistant_ai_task_unavailable"}
            and assistant.AI_TASK_FIELD not in _field_keys(res) and calls == [], str(res.get("errors")))

    # --- outcomes (page and action) ---
    async def _page(value, **patches):
        box["v"] = value
        h, e, f, cl = _mk(stub={GOOD: 1})
        await f.async_step_assistant(None)
        before = (dict(e.data), dict(e.options))
        with patch.object(assistant_flow, "AI_TASK_TIMEOUT_SECONDS", patches.get("timeout", 60)):
            r = await f.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
        return r, f, (dict(e.data), dict(e.options)) == before and not h.config_entries.updated

    async def _sleepy(_data):
        await asyncio.sleep(1)
        return _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))

    def _raise(exc):
        def _r(_data):
            raise exc
        return _r

    r, f, untouched = await _page(_sleepy, timeout=0.05)
    R.check("outcome: timeout is failed, nothing written", r["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_failed"} and untouched and f._assistant_review is None)
    r, f, untouched = await _page(_raise(HomeAssistantError("boom")))
    R.check("outcome: HomeAssistantError is failed", r["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_failed"} and untouched)
    r, f, untouched = await _page(_raise(ServiceValidationError("no")))
    R.check("outcome: upstream ServiceValidationError is unavailable", r["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_unavailable"} and untouched)
    # Home Assistant 2025.7 registers generate_data without a structure key, and
    # core re-raises the schema's vol.Invalid from async_call.
    import voluptuous as vol
    r, f, untouched = await _page(_raise(vol.MultipleInvalid([vol.Invalid("extra keys not allowed", path=["structure"])])))
    R.check("outcome: a generate_data schema without structure is unavailable", r.get("errors") == {assistant.AI_TASK_FIELD: "assistant_ai_task_unavailable"} and untouched, str(r.get("errors")))
    r, f, _u = await _page("not a dict")
    R.check("outcome: data not a dict is unknown-format", r["errors"] == {"base": "assistant_bad_format"} and f._assistant_review is None, str(r["errors"]))
    two = {"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w", "value_number": 3.0, "value_text": "x"}]}
    r, f, _u = await _page(two)
    R.check("outcome: two value fields is malformed-item", r["errors"] == {"base": "assistant_bad_format"} and f._assistant_review is None)
    none = {"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w"}]}
    r, f, _u = await _page(none)
    R.check("outcome: no value field is malformed-item", r["errors"] == {"base": "assistant_bad_format"} and f._assistant_review is None)
    r, f, _u = await _page({"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w", "value_text": "3.0"}]})
    R.check("outcome: numeric string for a number key is refused wrong-type",
            _review(f) == ([], [(c.CONF_PRICE_WEIGHT, "wrong-type")]), str(_review(f)))
    r, f, _u = await _page(_typed(*[(c.CONF_PRICE_WEIGHT, 3.0, "w")] * 13))
    R.check("outcome: 13 items is too-many-items", r["errors"] == {"base": "assistant_too_many"}, str(r["errors"]))
    strict = {"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w", "value_number": 3.0, "value_boolean": None, "value_text": None}]}
    r, f, _u = await _page(strict)
    R.check("outcome: strict-mode nulls are accepted", _review(f) == floor_paste, str(_review(f)))

    # R11-HOTFIX-AI-ASK-SILENT: the page preselects the only capable entity, so
    # a reply pasted beside that preselection is the source chosen; with two
    # entities the picker is the user's own choice, and both is still refused.
    def _suggested(page):
        for key in page["data_schema"].schema:
            if str(key) == assistant.AI_TASK_FIELD:
                return (getattr(key, "description", None) or {}).get("suggested_value")
        return "absent"

    hass, entry, flow, calls = _mk(stub={GOOD: 1, "ai_task.other": 1})
    page2 = await flow.async_step_assistant(None)
    R.check("sources: two capable entities preselect none", _suggested(page2) is None, str(_suggested(page2)))
    both = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD, assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
    R.check("sources: both on the page is assistant_one_source", both["errors"] == {"base": "assistant_one_source"} and calls == [] and flow._assistant_review is None)
    hass, entry, flow, calls = _mk(stub={GOOD: 1, "ai_task.img": 4})
    page1 = await flow.async_step_assistant(None)
    R.check("sources: the one capable entity is preselected, an incapable one not counted", _suggested(page1) == GOOD, str(_suggested(page1)))
    pasted = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD, assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
    R.check("sources: a reply pasted beside the preselected entity is reviewed, no AI call",
            pasted.get("step_id") == "assistant" and not pasted.get("errors") and _review(flow) == floor_paste and calls == [], str(pasted.get("errors")))
    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    await flow.async_step_assistant(None)
    for label, sub in (("nothing", {}), ("blank reply, no entity", {assistant.ANSWER_FIELD: "  ", assistant.AI_TASK_FIELD: ""})):
        empty = await flow.async_step_assistant(sub)
        R.check(f"sources: an empty submit ({label}) is assistant_no_source on the page, no call",
                empty.get("step_id") == "assistant" and empty.get("errors") == {"base": "assistant_no_source"}
                and calls == [] and flow._assistant_review is None, str(empty.get("errors")))
    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    hass.services.has_service = lambda domain, service: False
    no_svc_page = await flow.async_step_assistant(None)
    R.check("sources: a capable entity without the generate_data service is no entity at all",
            assistant_flow.ai_task_entity_ids(hass) == [] and _suggested(no_svc_page) == "absent")
    hass, entry, flow, calls = _mk()
    floor_page = await flow.async_step_assistant(None)
    R.check("sources: without the ai_task service there is no entity field to preselect", _suggested(floor_page) == "absent")
    empty = await flow.async_step_assistant({})
    R.check("sources: an empty submit without the service is assistant_no_source too", empty.get("errors") == {"base": "assistant_no_source"})
    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    await flow.async_step_assistant(None)
    for label, extra in (("both", {"answer": "{}", "ai_task_entity": GOOD}), ("neither", {})):
        try:
            await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, **extra}))
            err = None
        except ServiceValidationError as e:
            err = e
        R.check(f"sources: action with {label} is assistant_one_source", err is not None and err.translation_key == "assistant_one_source")
    R.check("sources: refused action made no call", calls == [])
    # The action refuses an empty call (above), so its bad-format error may not
    # offer "leave it empty to go back"; the flow's error, where an empty
    # submit does go back, keeps it, which shows each marker matches.
    go_back = {"en": "leave it empty", "da": "lad feltet stå tomt", "de": "lassen Sie das Feld leer",
               "fi": "jätä kenttä tyhjäksi", "nb": "la feltet stå tomt", "sv": "lämna fältet tomt"}
    try:
        await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "answer": "bad json"}))
        raised = ""
    except ServiceValidationError as e:
        raised = str(e.args[0]) if e.args else ""
    tr_dir = pathlib.Path(services.__file__).parent / "translations"
    texts = {lang: json.loads((tr_dir / f"{lang}.json").read_text(encoding="utf-8")) for lang in go_back}
    R.check("sources: the action's bad-format error, raised and in every language, offers no empty-to-go-back path",
            "hpo-suggest/1" in raised and go_back["en"] not in raised
            and all(go_back[lang] not in t["exceptions"]["assistant_bad_format"]["message"] for lang, t in texts.items()),
            raised)
    R.check("sources: the flow's bad-format error keeps its go-back clause in every language (marker control)",
            all(go_back[lang] in t["config"]["error"]["assistant_bad_format"] for lang, t in texts.items()))
    for label, val, exc, key in (("timeout", _sleepy, HomeAssistantError, "assistant_ai_task_failed"),
                                  ("provider error", _raise(HomeAssistantError("b")), HomeAssistantError, "assistant_ai_task_failed"),
                                  ("upstream validation", _raise(ServiceValidationError("n")), ServiceValidationError, "assistant_ai_task_unavailable")):
        box["v"] = val
        try:
            with patch.object(assistant_flow, "AI_TASK_TIMEOUT_SECONDS", 0.05):
                await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD}))
            err = None
        except HomeAssistantError as e:
            err = e
        R.check(f"action: {label} maps to {key}", err is not None and err.translation_key == key
                and isinstance(err, ServiceValidationError) == (exc is ServiceValidationError))

    # --- parity over part 2's page cells ---
    for page_name, seed, key, val in _PAGE_CASES:
        box["v"] = _typed((key, val, "tune"))
        ha, ea, fa, _ = _mk(options=seed, stub={GOOD: 1})
        await fa.async_step_assistant(None)
        await fa.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
        hc, ec, fc, _ = _mk(options=seed)
        await fc.async_step_assistant(None)
        await fc.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((key, val, "tune"))})
        R.check(f"parity on {page_name} ({key})", _review(fa) is not None and _review(fa) == _review(fc), f"A={_review(fa)} C={_review(fc)}")

    # --- null controls ---
    h1, e1, f1, _ = _mk()
    before = (copy.deepcopy(dict(e1.data)), copy.deepcopy(dict(e1.options)))
    await f1.async_step_init(None)
    await f1.async_step_assistant(None)
    R.check("null 1: no ai_task, page opened: entry untouched", (dict(e1.data), dict(e1.options)) == before and not h1.config_entries.updated)
    h2, e2, f2, c2 = _mk(stub={GOOD: 1})
    await f2.async_step_assistant(None)
    await f2.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
    R.check("null 2: stub present, paste chosen: zero ai_task calls", c2 == [] and _ai_calls(h2) == [])
    R.check("null 3: paste with entity present equals the floor result", _review(f2) == floor_paste)
    h4, e4, f4, _ = _mk()
    with patch.object(assistant_flow, "ai_task_available", lambda _h: True):
        pg = await f4.async_step_assistant(None)
    R.check("null 4: forcing availability shows the field with no service", assistant.AI_TASK_FIELD in _field_keys(pg))

    # --- survivor kills: structure literal, item guard, availability, call flags, response guard, selector, errors ---
    R.check("structure: suggest_structure is the full literal", assistant.suggest_structure(["a", "b"]) == {
        "format": {"required": True, "selector": {"select": {"options": ["hpo-suggest/1"]}}},
        "items": {"required": True, "selector": {"object": {"multiple": True, "fields": {
            "key": {"required": True, "selector": {"select": {"options": ["a", "b"]}}},
            "reason": {"required": True, "selector": {"text": {}}},
            "value_number": {"selector": {"number": {}}},
            "value_boolean": {"selector": {"boolean": {}}},
            "value_text": {"selector": {"text": {}}}}}}}})
    bad_item = assistant.parse_setup_answer(assistant.answer_from_structured({"format": "hpo-suggest/1", "items": ["x"]}))
    R.check("item guard: non-dict item is malformed-item, no crash", bad_item.error == "malformed-item", str(bad_item.error))
    both_val = assistant.parse_setup_answer(assistant.answer_from_structured({"format": "hpo-suggest/1", "items": [
        {"key": "two_zone", "reason": "r", "value": True, "value_number": 2}]}))
    R.check("item guard: value plus value_number is malformed-item", both_val.error == "malformed-item", str(both_val.error))

    hass, entry, flow, _ = _mk(stub={})
    hass.states.set("ai_task.nofeat", SimpleNamespace(state="unknown", attributes={}))
    R.check("availability: entity without supported_features is unavailable", assistant_flow.ai_task_available(hass) is False)
    R.check("availability: options page has no ai_task field", assistant.AI_TASK_FIELD not in _field_keys(await flow.async_step_assistant(None)))

    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    page = await flow.async_step_assistant(None)
    sel = {str(getattr(k, "schema", k)): v for k, v in page["data_schema"].schema.items()}[assistant.AI_TASK_FIELD]
    R.check("selector: ai_task entity field is an EntitySelector on ai_task/GENERATE_DATA",
            isinstance(sel, assistant_flow.selector.EntitySelector)
            and set(sel.config) == {"filter"}
            and sel.config["filter"] == [{"domain": "ai_task",
                                          "supported_features": ["ai_task.AITaskEntityFeature.GENERATE_DATA"]}],
            repr(sel))
    await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
    R.check("call flags: generate_data is blocking with return_response", hass.services.call_flags[-1] == (True, True), str(hass.services.call_flags))

    for label, bad in (("None", None), ("list", [1])):
        async def _bad_call(domain, service, data=None, blocking=False, **kw):
            return bad
        hass.services.async_call = _bad_call
        try:
            await assistant_flow.async_answer_from_ai_task(hass, GOOD, "p", ("a",))
            kind = None
        except assistant_flow.AssistantTransportError as e:
            kind = e.kind
        R.check(f"response guard: {label} response is failed", kind == "failed", str(kind))
        try:
            await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD}))
            err = None
        except HomeAssistantError as e:
            err = e
        R.check(f"response guard: action with {label} response raises assistant_ai_task_failed",
                err is not None and err.translation_key == "assistant_ai_task_failed")

    hass, entry, flow, calls = _mk(stub={GOOD: 1})
    await flow.async_step_assistant(None)
    with patch.object(assistant_flow, "build_entry_brief", side_effect=ValueError("x")):
        res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
    R.check("brief failure: entity path errors assistant_brief_failed, no call",
            res.get("errors") == {"base": "assistant_brief_failed"} and calls == [] and _ai_calls(hass) == [], str(res.get("errors")))

    async def _setup_submit(value):
        box["v"] = value
        h, e, f, cl = _mk(stub={GOOD: 1})
        s = config_flow.HeatPumpOptimizerConfigFlow()
        s.hass = h
        await _first_pages(s, {"name": "N", c.CONF_WEATHER_ENTITY: "weather.home"}, "t")
        await s.async_step_user_sensors({})
        return await s.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
    out = await _setup_submit(_raise(HomeAssistantError("boom")))
    R.check("setup: transport error shows on the entity field", out.get("step_id") == "assistant_setup_ai_task"
            and out["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_failed"}, str(out.get("errors")))
    out = await _setup_submit("text")
    R.check("setup: non-dict data stays on the step with assistant_bad_format", out.get("step_id") == "assistant_setup_ai_task"
            and out["errors"] == {"base": "assistant_bad_format"}, str(out.get("step_id")) + str(out.get("errors")))


async def test_zones_suggestion() -> None:
    R.section("6. Heated zones: the tuning assistant's one structured setting")
    from homeassistant.components import ai_task
    from homeassistant.config_entries import ConfigEntryState
    from heatpump_optimizer import assistant, assistant_flow, services, zone_answers, zone_groups
    from heatpump_optimizer import const as c

    key = c.CONF_ZONE_GROUPS
    rooms = ["sensor.alice_room", "sensor.bob_room", "sensor.cellar"]
    base = _base_config(**{c.CONF_ROOM_TEMPERATURE_ENTITIES: rooms})
    stored_two = [
        {"group_id": "alice", "label": "Alice's room", "rooms": ["sensor.alice_room", "sensor.gone"], "area_share": 20.0, "ua_share": 20.0},
        {"group_id": "rest", "label": "Downstairs Bob", "rooms": ["sensor.bob_room"], "area_share": 60.0, "ua_share": 60.0},
    ]
    good = [
        {"zone": 1, "rooms": [1], "area_m2": 25},
        {"label": "Cellar *x* www.evil.example", "rooms": [3, 2], "emitter": "none", "area_m2": 12, "day_c": 12},
    ]
    no_shape = lambda _cfg: (False,) * 5
    translations = _options_catalogue("en")

    def _mk(data=None, options=None, *, stub=None, reply=None):
        hass = FakeHass()
        hass.states._states = {}
        entry = FakeEntry(data=dict(data or base), options=dict(options or {}))
        entry.state = ConfigEntryState.LOADED
        entry.runtime_data = _Runtime(effective_config={**entry.data, **entry.options}, data={})
        hass.config_entries.entries.append(entry)
        calls = ai_task.async_setup_stub(hass, stub, lambda _d: reply) if stub is not None else None
        flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
        flow.hass = hass
        return hass, entry, flow, calls

    ctx = config_flow.assistant_runtime()

    def _cat(hass, entry):
        return assistant_flow.build_entry_catalog(hass, entry, ctx, translations)

    # --- catalog presence and the null control ---
    hass, entry, flow, _ = _mk()
    cat = _cat(hass, entry)
    R.check("zones: item present with rooms", key in cat.items and cat.items[key].kind == "zones"
            and cat.items[key].page == "zone_groups" and key in cat.marked_keys
            and key in cat.all_option_keys and cat.owning_pages[key] == "zone_groups")
    h0, e0, _f0, _ = _mk(_base_config())
    cat0 = _cat(h0, e0)
    plain = assistant_flow.build_entry_brief(h0, e0, ctx, translations, now=datetime(2026, 1, 1, tzinfo=timezone.utc))
    with patch.object(assistant, "with_zones", lambda catalog, _stored: catalog):
        today = assistant_flow.build_entry_brief(h0, e0, ctx, translations, now=datetime(2026, 1, 1, tzinfo=timezone.utc))
    R.check("zones null control: no rooms, catalog, brief, prompt and structure are today's",
            key not in cat0.items and key not in cat0.marked_keys and key not in cat0.all_option_keys
            and key not in cat0.owning_pages and cat0 == today[0]
            and json.dumps(plain[1]) == json.dumps(today[1]) and plain[2] == today[2]
            and "value_zones" not in json.dumps(assistant.suggest_structure(tuple(cat0.items))))
    R.check("zones: the setup assistant does not get it",
            key not in assistant.SETUP_KEYS and key not in assistant.build_setup_brief()["questions"])

    # --- brief: numbers only, current value, facts ---
    hass, entry, flow, _ = _mk(options={key: stored_two})
    cat, brief, prompt = assistant_flow.build_entry_brief(hass, entry, ctx, translations)
    meta = brief["config"][key]
    R.check("zones: brief value is suggestion_of, unconfigured room dropped",
            meta["value"] == zone_answers.suggestion_of({**entry.data, **entry.options})
            and [z["rooms"] for z in meta["value"]] == [[1], [2]], repr(meta))
    R.check("zones: brief states kind, rooms, emitters, ranges and requirements",
            meta["type"] == "zones" and meta["rooms"] == 3 and meta["emitters"] == ["direct", "slab", "none"]
            and meta["ranges"] == {"area_m2": [1.0, 1000.0], "loss_factor": [0.1, 5.0], "day_c": [5.0, 28.0], "night_c": [5.0, 28.0]}
            and "area_m2" in meta["rules"] and "none" in meta["rules"] and "day_c" in meta["rules"], repr(meta))
    R.check("zones: no entity id or zone label in brief or prompt",
            not any(t in prompt or t in json.dumps(brief) for t in ("sensor.", "Alice", "alice", "Bob", "cellar")))
    hass, entry, flow, _ = _mk()
    R.check("zones: none stored reads unset",
            assistant_flow.build_entry_brief(hass, entry, ctx, translations)[1]["config"][key]["value"] == "unset")

    # --- parser: accept, refuse, unchanged, shape ---
    def _parse(value, cfg, shape=assistant_flow.shape_tuple, k=key):
        h, e, _f, _ = _mk(cfg)
        return assistant.parse_tuning_answer(_answer_json((k, value, "z")), _cat(h, e), cfg, shape)

    out = _parse(good, {**base, key: stored_two})
    R.check("zones: a good list is accepted as sent", [(i.key, i.value, i.page) for i in out.accepted] == [(key, good, "zone_groups")], repr(out))
    cfg_stored = {**base, key: stored_two}
    out = _parse(zone_answers.suggestion_of(cfg_stored), cfg_stored)
    R.check("zones: the current suggestion is unchanged", out.unchanged == (key,) and not out.accepted and not out.refused, repr(out))

    seen: list[bool] = []

    def _spy(cfg):
        seen.append(key in cfg)
        return assistant_flow.shape_tuple(cfg)

    out = _parse(good, cfg_stored, _spy)
    R.check("zones: the shape guard never sees zone groups, on either side",
            len(out.accepted) == 1 and seen and not any(seen), repr((seen, out.refused)))

    z = {"label": "A", "area_m2": 10}
    refusals = {
        "unknown key": [{**z, "sensor": "x"}],
        "room out of range": [{**z, "rooms": [4]}],
        "room zero": [{**z, "rooms": [0]}],
        "room as text": [{**z, "rooms": ["1"]}],
        "room twice in a zone": [{**z, "rooms": [1, 1]}],
        "room twice across zones": [{**z, "rooms": [1]}, {"label": "B", "area_m2": 9, "rooms": [1]}],
        "bool area": [{**z, "area_m2": True}],
        "bool room": [{**z, "rooms": [True]}],
        "33 zones": [{"label": f"z{n}", "area_m2": 10} for n in range(33)],
        "no emitter anywhere": [{**z, "emitter": "none", "day_c": 10}],
        "none without day_c": [{**z, "emitter": "none"}, {"label": "B", "area_m2": 9}],
        "not a list": "zones",
    }
    got = {name: _parse(value, base) for name, value in refusals.items()}
    R.check("zones: each bad list is refused as invalid-zones with a bounded detail",
            all(not o.accepted and [r.reason_class for r in o.refused] == ["invalid-zones"]
                and 0 < len(o.refused[0].detail) <= 200 for o in got.values()),
            repr({k: (o.accepted, [(r.reason_class, r.detail) for r in o.refused]) for k, o in got.items()})[:900])
    long = _parse([{**z, "x" * 5000: 1}], base).refused[0]
    R.check("zones: a refusal does not echo the model's text", len(long.detail) <= 200 and "xxx" not in long.detail and long.value == "list")
    R.check("zones: NaN is refused whole", _parse([{**z, "area_m2": math.nan}], base).error == "unknown-format")
    R.check("zones: without rooms the key is unknown, as today",
            [r.reason_class for r in _parse(good, _base_config()).refused] == ["unknown-key"])

    # --- caps: 32 rooms in 32 zones ---
    many = [f"sensor.r{n}" for n in range(32)]
    worst = _base_config(**{c.CONF_ROOM_TEMPERATURE_ENTITIES: many, key: [
        {"group_id": f"g{n}", "label": f"g{n}", "rooms": [many[n]], "area_share": 987.654321, "ua_share": 1234.56789,
         "comfort_day_c": 21.123456, "comfort_night_c": 19.123456, "comfort_min_c": 15.0, "comfort_max_c": 25.0}
        for n in range(32)]})
    hass, entry, flow, _ = _mk(worst)
    cat, brief, prompt = assistant_flow.build_entry_brief(hass, entry, ctx, translations)
    R.check("zones caps: 32 rooms in 32 zones leaves the setting out, the brief builds within 8 kB and 12 kB",
            key in _cat(hass, entry).items and key not in cat.items and key not in cat.marked_keys
            and key not in brief["config"] and set(brief["config"]) == set(cat.items)
            and len(json.dumps(brief, ensure_ascii=False, separators=(",", ":")).encode()) <= 8192
            and len(prompt.encode()) <= 12288, str(len(prompt)))
    hass, entry, _f, _ = _mk(options={key: stored_two})
    with patch.object(assistant, "with_zones", lambda catalog, _stored: catalog):
        _cat0, bare, bare_prompt = assistant_flow.build_entry_brief(hass, entry, ctx, translations)
    for cap, size in (("_MAX_BRIEF_BYTES", len(json.dumps(bare, ensure_ascii=False, separators=(",", ":")).encode())),
                      ("_MAX_PROMPT_BRIEF_BYTES", len(bare_prompt.encode()))):
        with patch.object(assistant, cap, size + 50):
            cut, cut_brief, _prompt = assistant_flow.build_entry_brief(hass, entry, ctx, translations)
        R.check(f"zones caps: over {cap} only the zones leave the brief",
                key not in cut.items and set(cut_brief["config"]) == set(bare["config"]))

    # --- AI Task structure and mapping ---
    st = assistant.suggest_structure((key,))["items"]["selector"]["object"]["fields"]
    zf = st["value_zones"]["selector"]["object"]
    R.check("zones typed: value_zones only with the zones key",
            zf["multiple"] is True
            and set(zf["fields"]) == {"zone", "label", "rooms", "emitter", "area_m2", "loss_factor", "day_c", "night_c"}
            and zf["fields"]["rooms"]["selector"] == {"object": {"multiple": True, "fields": {"room": {"required": True, "selector": {"number": {}}}}}}
            and "value_zones" not in assistant.suggest_structure((c.CONF_PRICE_WEIGHT,))["items"]["selector"]["object"]["fields"])

    def _typed_zones(zones):
        return assistant.answer_from_structured({"format": _typed()["format"], "items": [
            {"key": key, "reason": "r", "value_zones": zones, "value_number": None}]})

    text = _typed_zones([{"label": "A", "area_m2": 10, "day_c": None, "rooms": [{"room": 1}, {"room": 3}]}])
    R.check("zones typed: rooms map to numbers, unfilled fields drop",
            json.loads(text)["items"] == [{"key": key, "reason": "r", "value": [{"label": "A", "area_m2": 10, "rooms": [1, 3]}]}], text)
    bad = {name: _parse(json.loads(_typed_zones([{"label": "A", "area_m2": 10, "rooms": r}]))["items"][0]["value"], base)
           for name, r in {"text": "1, 2", "extra": [{"room": 1, "x": 2}], "float": [{"room": 1.5}], "empty": [{}]}.items()}
    R.check("zones typed: any other rooms shape is refused",
            all(not o.accepted and o.refused[0].reason_class == "invalid-zones" for o in bad.values()), repr(bad))

    # --- review page and save ---
    saved: list[tuple[str, Any, Any]] = []

    async def _fake_save(_flow, step, submit, _current):
        saved.append((step, submit, None))
        return {}, dict(submit)

    reply = _answer_json((key, good, "split"), (c.CONF_PRICE_WEIGHT, 3.0, "w"))
    with patch.dict(config_flow._SAVES, {"zone_groups": _fake_save}):
        hass, entry, flow, _ = _mk(options={key: stored_two})
        form = await flow.async_step_assistant({assistant.ANSWER_FIELD: reply})
        fields = {str(m): (m, w) for m, w in form["data_schema"].schema.items()}
        summary = form["description_placeholders"]["summary"]
        R.check("zones review: one default-on boolean field",
                key in fields and type(fields[key][1]).__name__ == "BooleanSelector" and fields[key][0].default() is True
                and c.CONF_PRICE_WEIGHT in fields, str(list(fields)))
        R.check("zones review: the summary shows each zone in plain words, links stripped",
                all(t in summary for t in ("zone 1, 1 room, direct, 25 m²", "Cellar x, 2 rooms, none, 12 m², day 12 °C", "zone 2, 1 room, direct, 60 m²"))
                and "evil" not in summary and "sensor." not in summary and "{" not in summary, summary)
        await flow.async_step_assistant({key: True, c.CONF_PRICE_WEIGHT: 3.0})
        R.check("zones review: True saves the proposed list through the page's save",
                [(s, v) for s, v, _ in saved] == [("zone_groups", {key: good})] and entry.options[key] == good
                and entry.options[c.CONF_PRICE_WEIGHT] == 3.0, repr((saved, entry.options)))
        saved.clear()
        hass, entry, flow, _ = _mk(options={key: stored_two})
        await flow.async_step_assistant({assistant.ANSWER_FIELD: reply})
        await flow.async_step_assistant({key: False, c.CONF_PRICE_WEIGHT: 3.0})
        R.check("zones review: False drops it",
                saved == [] and entry.options[key] == stored_two and entry.options[c.CONF_PRICE_WEIGHT] == 3.0, repr(entry.options))
        hass, entry, flow, _ = _mk()
        await flow.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((key, good, "split"))})
        await flow.async_step_assistant({key: False})
        R.check("zones review: alone and declined, nothing is written", saved == [] and not hass.config_entries.updated)

        async def _refuse(_flow, _step, submit, _current):
            return {key: "zone_room_taken"}, submit

        with patch.dict(config_flow._SAVES, {"zone_groups": _refuse}):
            hass, entry, flow, _ = _mk(options={key: stored_two})
            await flow.async_step_assistant({assistant.ANSWER_FIELD: reply})
            again = await flow.async_step_assistant({key: True, c.CONF_PRICE_WEIGHT: 3.0})
            R.check("zones review: a save refusal re-renders on the field and writes nothing",
                    again.get("errors") == {key: "zone_room_taken"} and not hass.config_entries.updated, repr(again.get("errors")))

        # --- the dashboard service stages through the same functions ---
        hass, entry, flow, _ = _mk(options={key: stored_two})
        act = await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "answer": reply, "stage": True}))
        staged = await flow.async_step_init(None)
        await flow.async_step_assistant({key: True, c.CONF_PRICE_WEIGHT: 3.0})
        R.check("zones service: stage, review and save work unchanged",
                act["staged"] and key in {a["key"] for a in act["accepted"]} and key in {str(m) for m in staged["data_schema"].schema}
                and entry.options[key] == good, repr(act["accepted"]))
        current = next(a["current"] for a in act["accepted"] if a["key"] == key)
        R.check("zones service: the current value is the assistant's numbered view, no entity id or label",
                current == assistant.stored_value(key, {**base, key: stored_two}) and current[0]["rooms"] == [1]
                and "sensor." not in repr(current) and "alice" not in repr(current).lower(), repr(current))
        other = next(a for a in act["accepted"] if a["key"] == c.CONF_PRICE_WEIGHT)
        R.check("zones service: null control, another setting reports its stored value or unset",
                other["current"] == base.get(c.CONF_PRICE_WEIGHT, "unset"), repr(other))

    # The real page save builds the stored groups from the approved list.
    hass, entry, flow, _ = _mk(options={key: stored_two})
    before = {**entry.data, **entry.options}
    expect = zone_answers.build_groups(
        zone_answers.suggested_answers(good, before), before, ThermalParameters.from_config(before))
    await flow.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((key, good, "split"))})
    await flow.async_step_assistant({key: True})
    R.check("zones save: the real handler stores the built groups",
            entry.options[key] == expect and zone_groups.validate_zone_groups_payload(entry.options[key], room_entities=rooms), repr(entry.options))


def test_hostile_answers() -> None:
    """#4498, #4506: an answer from outside is refused, never raised on, at linear cost."""
    from heatpump_optimizer import assistant

    R.section("Hostile answers")

    def envelope(value: str, key: str = const.CONF_HEATED_AREA, reason: str = "ok") -> str:
        return '{"format": "%s", "items": [{"key": "%s", "value": %s, "reason": "%s"}]}' % (
            assistant.ANSWER_FORMAT_VERSION, key, value, reason)

    def parsed(text: str) -> Any:
        try:
            return assistant.parse_setup_answer(text)
        except Exception as err:  # noqa: BLE001 - the raise is the defect
            return err

    def deep(n: int) -> str:
        return "[" * n + "]" * n

    whole = {
        "200000 nested arrays": deep(200_000),
        "a value nested 200000 deep": envelope(deep(200_000)),
        "an integer past the digit limit": envelope("9" * 5000),
        "NaN": envelope("NaN"),
        "a lone surrogate reason": envelope("120", reason="\\ud800"),
        "a lone surrogate key": envelope("120", key="\\udfff"),
        "bare null": "null",
        "empty": "",
    }
    got = {name: parsed(text) for name, text in whole.items()}
    R.check("an answer JSON or UTF-8 cannot carry is refused whole as unknown-format",
            all(getattr(out, "error", None) == "unknown-format" for out in got.values()),
            repr({k: getattr(v, "error", v) for k, v in got.items()})[:400])

    values = [f"{sign}{'9' * digits}" for sign in ("", "-") for digits in (19, 20, 400, 4000)]
    values += ["1e400", "-1e400", "1e308", "null", "true", '"x"', "[]", "{}", "[[1]]", deep(300), '{"a": [1]}']
    keys = [*assistant.SETUP_KEYS, "no_such_key"]
    bad = []
    for key in keys:
        for value in values:
            out = parsed(envelope(value, key=key))
            refused = getattr(out, "refused", ())
            accepted = getattr(out, "accepted", ())
            shown = [r.value for r in refused]
            if isinstance(out, Exception) or out.error or len(refused) + len(accepted) != 1 or any(
                isinstance(v, (dict, list)) or (isinstance(v, int) and v.bit_length() > 63) for v in shown
            ):
                bad.append((key, value[:12], repr(out)[:60]))
    R.check(f"each of {len(keys) * len(values)} hostile key and value pairs is one answer, its refusal a value the service can send",
            bad == [], repr(bad[:4]))
    one = '{"key": "k", "value": [1], "reason": "r"}'
    item = assistant._CatalogItem(
        key="k", page="p", label="k", section=None, kind="boolean", minimum=None, maximum=None, step=None, unit=None, options=())
    whys = {}
    for why, count, marked, items in (
        ("duplicate-key", 2, {"k"}, {"k": item}), ("not-suggestible", 1, set(), {}), ("not-in-this-installation", 1, {"k"}, {})):
        catalog = assistant.CatalogSnapshot(
            items=items, marked_keys=frozenset(marked), all_option_keys=frozenset({"k"}), owning_pages={})
        out = assistant.parse_tuning_answer(
            '{"format": "%s", "items": [%s]}' % (assistant.ANSWER_FORMAT_VERSION, ", ".join([one] * count)),
            catalog, {}, lambda _cfg: (False,) * 5)
        whys[why] = (out.refused[-1].reason_class, out.refused[-1].value)
    R.check("a container is shown by its type whichever reason refuses it",
            whys == {why: (why, "list") for why in whys}, repr(whys))
    edge = [parsed(envelope(str(n), key="no_such_key")).refused[0].value for n in (2**63 - 1, 2**63, -(2**63) + 1)]
    R.check("a refused integer is shown up to 64 bits signed, by its type past that",
            edge == [2**63 - 1, "int", -(2**63) + 1], repr(edge))
    control = parsed(envelope("120"))
    R.check("null control: a plain number is accepted", [i.value for i in control.accepted] == [120], repr(control))

    unbounded = assistant._CatalogItem(
        key="k", page="p", label="k", section=None, kind="number", minimum=None, maximum=None, step=0.1, unit=None, options=())
    R.check("a finite number whose step count overflows is off the grid, not an OverflowError",
            assistant._validate_number(unbounded, 1.7e308)[1] == "off-step-grid"
            and assistant._validate_number(unbounded, 0.3)[0])

    loop: dict[str, Any] = {}
    loop["self"] = loop
    nested: list[Any] = []
    for _ in range(200_000):
        nested = [nested]
    unserialisable = {"a date": {"items": datetime(2026, 1, 1)}, "a cycle": loop, "deep nesting": {"items": nested}}
    texts = {}
    for name, data in unserialisable.items():
        try:
            texts[name] = assistant.answer_from_structured(data)
        except Exception as err:  # noqa: BLE001 - the raise is the defect
            texts[name] = type(err).__name__
    while nested:  # unwound by hand: freeing it recursively is the interpreter's own depth test
        nested = nested.pop()
    R.check("AI Task data JSON cannot carry maps to no answer", set(texts.values()) == {""}, repr(texts))

    # Counted, not timed: the characters handed to the first quadratic pattern.
    seen: list[int] = []

    class _Spy:
        def sub(self, repl: str, text: str) -> str:
            seen.append(len(text))
            return text

    with patch.object(assistant, "_RE_MD_IMAGE", _Spy()):
        for n in (100, 6_000, 24_000):
            assistant._sanitize_reason("[(" * n)
    R.check("the reason's link patterns scan a bounded text whatever the reply's length",
            seen == [200, 800, 800], repr(seen))
    R.check("a reason of ordinary length is sanitised whole, as before",
            assistant._sanitize_reason("see [the *guide*](http://x/y) " + "a" * 300) == "see the guide " + "a" * 185 + "…",
            assistant._sanitize_reason("see [the *guide*](http://x/y) " + "a" * 300))


def main() -> int:
    test_small_guards_fail_by_name()
    test_registry_and_assertions()
    test_catalog_gates_and_shape_guard()
    test_brief_privacy_and_caps()
    asyncio.run(test_hand_edit_equality_and_staging())
    asyncio.run(test_edge_branches_and_errors())
    asyncio.run(test_mutation_survivor_kills())
    asyncio.run(test_ai_task_transport())
    asyncio.run(test_zones_suggestion())
    test_hostile_answers()
    return R.close("assistant checks")


if __name__ == "__main__":
    sys.exit(main())
