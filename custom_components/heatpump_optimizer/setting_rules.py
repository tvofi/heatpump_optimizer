"""Which settings contradict each other, or leave one another without effect: one judge for every door.

Each rule looks at the configuration a save would leave, never at the form that made it, so the options pages, the
set-up wizard, the pre-fill pages and the card's actions give the same answer. A save answers only for what it changes
(``Rule.asks``): a pair stored long ago does not stop an unrelated save. The pairs that do harm while they stand are
named at every start instead (:func:`standing`).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, Final, NamedTuple

from . import const as c, freq_control, grid_fee, tariff
from .dhw_schedule import hour_in_windows
from .entry_config import EntryConfig
from .mixing_valve import MODE_SMART_WRITE
from .setting_ranges import OPTION_ROWS, STORED, absent_value
from .slab_seed import tank_read_as_loop

#: The lowest VAT multiplier that can be one: a rate typed for it (0.25 for 25 %) is under it, a partly exempt price (0.8) over.
PRICE_VAT_LOWEST: Final = 0.5


class Rule(NamedTuple):
    """One relation between settings. ``field`` is where a form shows ``code``; ``asks`` the settings whose change puts the
    question; ``broken`` the answer over a whole configuration; ``stands`` whether it does harm while it stays stored."""

    code: str
    field: str
    asks: tuple[str, ...]
    broken: Callable[[EntryConfig], bool]
    stands: Callable[[EntryConfig], bool] | None = None


def _off_peak_unused(config: EntryConfig) -> bool:
    """Peak hours or free weekends that cut nothing: the hours outside them count in full. Hours around the clock leave none outside."""
    peak = list(tariff.peak_tariff_hours(config.peak_tariff_hours))
    limited = config.peak_tariff_weekdays_only or bool(peak) and not all(hour_in_windows(minute / 60, peak) for minute in range(24 * 60))
    return config.peak_tariff_enabled and limited and config.peak_tariff_offpeak_factor >= 1.0


def _vat_is_a_rate(config: EntryConfig) -> bool:
    vat = c.finite_float(config.get(c.CONF_PRICE_VAT, c.DEFAULT_PRICE_VAT))
    return vat is not None and vat < PRICE_VAT_LOWEST


def _vat_cuts_prices(config: EntryConfig) -> bool:
    """Only a price entity's rows are multiplied, and an unreadable or zero multiplier reads as the default."""
    return config.price_vat == c.finite_float(config.get(c.CONF_PRICE_VAT, c.DEFAULT_PRICE_VAT)) and (
        config.get(c.CONF_PRICE_SOURCE, c.DEFAULT_PRICE_SOURCE) == c.PRICE_SOURCE_ENTITY)


def _silent_uncapped(config: EntryConfig) -> bool:
    fraction = config.silent_mode_power_fraction
    return bool(config.get(c.CONF_SILENT_MODE_WINDOWS)) and (fraction is None or fraction >= 1.0)


def _always(_config: EntryConfig) -> bool:
    return True


#: The setting that, switched off, leaves the others of its kind unread, so nothing typed there is judged.
SWITCHES: Final[Mapping[str, str]] = {"dhw_": c.CONF_DHW_ENABLED}

RULES: Final[tuple[Rule, ...]] = (
    # A mode that reads or writes an entity nobody named.
    Rule("grid_fee_needs_entity", c.CONF_GRID_FEE_ENTITY, (c.CONF_GRID_FEE_MODE, c.CONF_GRID_FEE_ENTITY),
         lambda config: grid_fee.reads_entity(config) and not config.get(c.CONF_GRID_FEE_ENTITY), _always),
    Rule("disinfection_control_needs_entity", c.CONF_DHW_DISINFECTION_MODE,
         (c.CONF_DHW_DISINFECTION_MODE, c.CONF_DHW_DISINFECTION_SWITCH_ENTITY),
         lambda config: config.get(c.CONF_DHW_DISINFECTION_MODE) == c.FREQ_MODE_CONTROL
         and not config.get(c.CONF_DHW_DISINFECTION_SWITCH_ENTITY)),
    Rule("valve_control_needs_entity", c.CONF_MIXING_VALVE_WRITE_ENTITY, (c.CONF_MIXING_VALVE_MODE, c.CONF_MIXING_VALVE_WRITE_ENTITY),
         lambda config: config.get(c.CONF_MIXING_VALVE_MODE) == MODE_SMART_WRITE and not config.get(c.CONF_MIXING_VALVE_WRITE_ENTITY), _always),
    Rule("freq_control_needs_number", c.CONF_FREQ_CONTROL_MODE, (c.CONF_FREQ_CONTROL_MODE, c.CONF_COMPRESSOR_FREQ_ENTITY),
         lambda config: config.freq_control_mode == c.FREQ_MODE_CONTROL and not config.compressor_freq_entity),
    Rule("freq_control_needs_modulating", c.CONF_FREQ_CONTROL_MODE,
         (c.CONF_FREQ_CONTROL_MODE, c.CONF_COMPRESSOR_MODULATION, c.CONF_CLAMP_PLANNED_LEVELS), freq_control.stands_down_on_off),
    # One sensor named for two waters.
    Rule("tank_read_as_loop", c.CONF_FLOOR_RETURN_TEMP_ENTITY,
         (c.CONF_FLOOR_RETURN_TEMP_ENTITY, c.CONF_BUFFER_TANK_TEMP_ENTITY, c.CONF_BUFFER_TANK_VOLUME, c.CONF_MIXING_VALVE_MODE),
         tank_read_as_loop, _always),
    # A number of another kind than the field asks for.
    Rule("price_vat_is_a_rate", c.CONF_PRICE_VAT, (c.CONF_PRICE_VAT,), _vat_is_a_rate, _vat_cuts_prices),
    # A setting its neighbour's value leaves without effect.
    Rule("silent_mode_fraction_uncapped", c.CONF_SILENT_MODE_FRACTION, (c.CONF_SILENT_MODE_WINDOWS, c.CONF_SILENT_MODE_FRACTION),
         _silent_uncapped),
    Rule("fuse_guard_needs_fuse", c.CONF_MAIN_FUSE_A, (c.CONF_FUSE_GUARD_ENABLED, c.CONF_MAIN_FUSE_A),
         lambda config: config.fuse_guard_enabled and config.main_fuse_amperes <= 0),
    Rule("pv_needs_peak_power", c.CONF_PV_PEAK_KW, (c.CONF_PV_ENABLED, c.CONF_PV_PEAK_KW, c.CONF_PV_FORECAST_ENTITIES),
         lambda config: config.pv_enabled and config.pv_peak_kw <= 0 and not config.get(c.CONF_PV_FORECAST_ENTITIES)),
    Rule("grid_fee_rules_unused", c.CONF_GRID_FEE_MODE, (c.CONF_GRID_FEE_RULES,),
         lambda config: bool(config.get(c.CONF_GRID_FEE_RULES)) and config.get(c.CONF_GRID_FEE_MODE, c.DEFAULT_GRID_FEE_MODE) == grid_fee.MODE_NONE),
    Rule("peak_offpeak_unused", c.CONF_PEAK_TARIFF_OFFPEAK_FACTOR,
         (c.CONF_PEAK_TARIFF_ENABLED, c.CONF_PEAK_TARIFF_HOURS, c.CONF_PEAK_TARIFF_WEEKDAYS_ONLY, c.CONF_PEAK_TARIFF_OFFPEAK_FACTOR),
         _off_peak_unused),
)


#: What an unstored setting runs with: a page posts it back untouched.
_ABSENT: Final[Mapping[str, Any]] = {row.key: value for row in OPTION_ROWS if (value := absent_value(row)) is not STORED}


def _changed(key: str, saved: Mapping[str, Any], current: Mapping[str, Any]) -> bool:
    """Whether the save gives ``key`` another value than the one it runs with; an emptied field and an absent one are the same."""
    before, after = (_ABSENT.get(key) if (value := config.get(key)) is None else value for config in (current, {**current, **saved}))
    return not c.same_setting(before, after) and (before, after) not in (("", None), (None, ""))


def refusals(saved: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, str]:
    """What a save would leave broken, by the field that shows it: ``{field: code}``, empty to save."""
    after = EntryConfig.from_mapping({**current, **saved})
    return {
        rule.field: rule.code
        for rule in reversed(RULES)  # the first rule on a field is the one shown
        if any(_changed(key, saved, current) for key in rule.asks) and rule.broken(after) and not unread(rule.field, after)
    }


def standing(config: Mapping[str, Any]) -> dict[str, bool]:
    """Each fault that does harm while it stays stored, by code, with whether ``config`` holds it."""
    entry = EntryConfig.from_mapping(config)
    return {rule.code: rule.broken(entry) and rule.stands(entry) for rule in RULES if rule.stands is not None}


def unread(key: str, config: Mapping[str, Any]) -> bool:
    """Whether the switch ``key`` depends on is answered off in ``config``."""
    return any(key.startswith(prefix) and key != switch and config.get(switch) is False for prefix, switch in SWITCHES.items())
