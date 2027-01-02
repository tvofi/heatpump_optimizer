"""The comfort band's cross-field rules, in one place.

A comfort band is four numbers that only mean anything together: a minimum, a
target, a maximum and a day/night pair. No single selector can catch a minimum
above the target or a night temperature above the day one, and the optimizer
will not catch them either — the bounds are priced, not fenced, so a
contradictory band produces a plan that simply sits in permanent violation.
That is close to undiagnosable from the outside, which is why the config flow
has always refused to store one.

The config flow was the only path that checked. Two others write the same
fields and skipped it entirely:

* the ``apply_schedule`` service writes ``comfort_temp_day`` straight into the
  entry options behind a range check alone;
* the climate entity's temperature slider writes ``target_temperature`` through
  the coordinator, with the slider's own maximum sitting one degree *above* the
  configured ceiling.

So the rules live here, and all three call the same function. ``errors`` keeps
the config flow's shape — field to error key, landing on the field a user would
naturally correct — and ``violations`` carries the same findings as sentences,
for the service and entity paths that raise rather than re-render a form.

Deliberately free of Home Assistant imports so it stays unit-testable and can
be imported from anywhere in the integration without dragging the config flow
(and its selectors and HTTP session) into a runtime path.
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field as _field
from typing import Any, Final

from .const import (
    CONF_HEAT_PUMP_MIN_POWER,
    CONF_HEAT_PUMP_MAX_POWER,
    CONF_COMPRESSOR_FREQ_MIN_HZ,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    DEFAULT_HEAT_PUMP_MIN_POWER,
    DEFAULT_HEAT_PUMP_MAX_POWER,
    DEFAULT_COMPRESSOR_FREQ_MIN_HZ,
    DEFAULT_COMPRESSOR_FREQ_MAX_HZ,
    COMBI_CHARGE_BELOW_UNIFORM,
    COMBI_STORE_MODES,
    COMBI_STORE_UNIFORM,
    COMBI_STORE_VALUES,
    CONF_BUFFER_MAX_TEMP,
    CONF_COMBI_CHARGE_BELOW,
    CONF_COMBI_STORE,
    CONF_DHW_INLET_TEMP,
    CONF_DHW_TANK_VOLUME,
    COMFORT_TEMP_NIGHT_SELECTOR_MAX,
    CONF_COMFORT_TEMP_DAY,
    CONF_COMFORT_TEMP_DAY_WEEKEND,
    CONF_COMFORT_TEMP_NIGHT,
    CONF_COMFORT_TEMP_NIGHT_WEEKEND,
    CONF_DAY_END_HOUR,
    CONF_DAY_END_HOUR_WEEKEND,
    CONF_DAY_START_HOUR,
    CONF_DAY_START_HOUR_WEEKEND,
    CONF_HOLIDAY_COMFORT_DAY,
    CONF_HOLIDAY_COMFORT_NIGHT,
    CONF_HOLIDAY_DAY_END_HOUR,
    CONF_HOLIDAY_DAY_START_HOUR,
    CONF_MAX_TEMP,
    CONF_MIN_TEMP,
    CONF_NIGHT_MIN_OFFSET,
    CONF_TARGET_TEMP,
    DEFAULT_COMFORT_TEMP_DAY,
    DEFAULT_COMFORT_TEMP_NIGHT,
    DEFAULT_DAY_END_HOUR,
    DEFAULT_DAY_START_HOUR,
    DEFAULT_MAX_TEMP,
    DEFAULT_MIN_TEMP,
    DEFAULT_NIGHT_MIN_OFFSET,
    DEFAULT_TARGET_TEMP,
    finite_float,
    CONF_DHW_MIN_TEMP,
    CONF_DHW_SETPOINT,
    DEFAULT_DHW_MIN_TEMP,
    DEFAULT_DHW_SETPOINT,
    DHW_MIN_TEMP_SETPOINT_MARGIN,
)
from .entry_config import EntryConfig
from .thermal_model import ThermalParameters, store_short_of_tap


@dataclass(frozen=True)
class BandViolation:
    """One contradiction, addressed to the field that should change."""

    #: The config key a user would naturally correct.
    field: str
    #: The config flow's error key, translated in ``strings.json``.
    code: str
    #: The same finding as a sentence, for callers that raise.
    message: str
    #: The numbers ``message`` formats, as text, for a translated template
    #: that holds the sentence in each language (#3798).
    numbers: dict[str, str] = _field(default_factory=dict, compare=False)

    @property
    def variant(self) -> str:
        """``code``, with an out-of-band comfort split into day and night."""
        if self.code != "comfort_outside_band":
            return self.code
        return "day_outside_band" if self.field in _DAY_FIELDS else "night_outside_band"


#: The daytime comfort keys, whose out-of-band variant reads "daytime".
_DAY_FIELDS = frozenset(
    {CONF_COMFORT_TEMP_DAY, CONF_COMFORT_TEMP_DAY_WEEKEND, CONF_HOLIDAY_COMFORT_DAY}
)


def effective(
    candidate: Mapping[str, Any], current: Mapping[str, Any], key: str, default: Any
) -> float:
    """The value a save would leave in force for one field.

    Cross-field rules must judge the *pair that would be stored*, not just the
    submitted values: every write path here is partial — an options page saves
    one page over existing data, a service call carries one field, the climate
    slider carries one number — so a write that only touches one half of a pair
    can still create a contradiction with the stored other half.

    A value that is not a finite number reads as ``default``, through the
    entry's own numeric parse (``finite_float``): the migration repairs such a
    stored value only when it stamps the version, so one written past it
    (R11-LATE-P1-OPTIONS) would otherwise raise out of the rule judging it.
    """
    return finite_float(candidate.get(key, current.get(key, default)), float(default))


def range_errors(candidate: Mapping[str, Any], current: Mapping[str, Any], fields: tuple[tuple[str, float], ...],
                 code: str, *, strict: bool = False) -> dict[str, str]:
    """``{floor key: code}`` when the ``((floor key, default), (ceiling key,
    default))`` range a save would leave in force has its floor above its
    ceiling, or at it when ``strict``; else ``{}``."""
    floor, ceiling = (effective(candidate, current, *field) for field in fields)
    return {fields[0][0]: code} if floor > ceiling or (strict and floor == ceiling) else {}


#: The Hz range and the power range, each ``((floor key, default), (ceiling key, default))``: an inverted power floor
#: inverts the solver's bounds (min == max: fixed speed); an empty Hz range leaves ``FrequencyMap.observe`` nothing to
#: learn (#4417).
POWER_RANGE: Final = ((CONF_HEAT_PUMP_MIN_POWER, DEFAULT_HEAT_PUMP_MIN_POWER), (CONF_HEAT_PUMP_MAX_POWER, DEFAULT_HEAT_PUMP_MAX_POWER))
FREQ_RANGE: Final = ((CONF_COMPRESSOR_FREQ_MIN_HZ, DEFAULT_COMPRESSOR_FREQ_MIN_HZ), (CONF_COMPRESSOR_FREQ_MAX_HZ, DEFAULT_COMPRESSOR_FREQ_MAX_HZ))


def dhw_deadband(
    candidate: Mapping[str, Any], current: Mapping[str, Any]
) -> tuple[float, float, float]:
    """``(minimum, setpoint, ceiling)`` of the hot-water pair a save would leave in force.

    The minimum must stay at or below ``ceiling``, the setpoint less
    ``DHW_MIN_TEMP_SETPOINT_MARGIN``: the tank limits are soft penalties, so a
    minimum above it is not refused downstream and the plan sits in permanent
    violation. The options page and ``apply_schedule`` judge the pair here.
    """
    setpoint = effective(candidate, current, CONF_DHW_SETPOINT, DEFAULT_DHW_SETPOINT)
    minimum = effective(candidate, current, CONF_DHW_MIN_TEMP, DEFAULT_DHW_MIN_TEMP)
    return minimum, setpoint, setpoint - DHW_MIN_TEMP_SETPOINT_MARGIN


#: The note on the pages that can cause it: a combi store held cooler than its hot-water minimum takes, whichever
#: limit holds it. A placeholder for the reason ``presets.PRESET_WARNING`` is one.
COMBI_STORE_NOTE: Final = {
    "en": "The combi store is held at {held} °C at most, by Maximum buffer tank temperature or by Heat pump maximum outlet temperature. That gives about {tap} °C at the tap; Hot water temperature you need, {minimum} °C, takes {needed} °C in the tank. Raise the limit that holds it, if your equipment allows, or lower the hot water temperature.",
    "sv": "Kombitanken hålls vid högst {held} °C, av Högsta temperatur i ackumulatortanken eller av Värmepumpens maximala framledningstemperatur. Det ger ungefär {tap} °C i kranen; Varmvattentemperatur du behöver, {minimum} °C, kräver {needed} °C i tanken. Höj gränsen som håller den, om din utrustning tillåter det, eller sänk varmvattentemperaturen.",
    "nb": "Kombitanken holdes på høyst {held} °C, av Maksimal temperatur i buffertanken eller av Varmepumpens maksimale turtemperatur. Det gir omtrent {tap} °C i kranen; Varmtvannstemperatur du trenger, {minimum} °C, krever {needed} °C i tanken. Hev grensen som holder den, hvis utstyret ditt tillater det, eller senk varmtvannstemperaturen.",
    "da": "Kombitanken holdes på højst {held} °C, af Maksimal temperatur i buffertanken eller af Varmepumpens maksimale fremløbstemperatur. Det giver omkring {tap} °C i hanen; Temperatur på varmt vand, du har brug for, {minimum} °C, kræver {needed} °C i tanken. Hæv den grænse, der holder den, hvis dit udstyr tillader det, eller sænk temperaturen på det varme vand.",
    "de": "Der Kombispeicher wird auf höchstens {held} °C gehalten, begrenzt durch „Maximale Pufferspeichertemperatur“ oder „Maximale Vorlauftemperatur der Wärmepumpe“. Das ergibt etwa {tap} °C am Hahn; „Benötigte Warmwassertemperatur“, {minimum} °C, erfordert {needed} °C im Speicher. Erhöhe die Grenze, die ihn hält, wenn deine Anlage das zulässt, oder senke die Warmwassertemperatur.",
    "fi": "Yhdistelmävaraaja pidetään enintään {held} °C:ssa; rajana on Puskurivaraajan enimmäislämpötila tai Lämpöpumpun suurin menoveden lämpötila. Se antaa hanaan noin {tap} °C; Tarvitsemasi lämpimän veden lämpötila, {minimum} °C, vaatii varaajaan {needed} °C. Nosta rajaa, joka sitä pitää, jos laitteistosi sallii, tai laske lämpimän veden lämpötilaa.",
}


def combi_store_keys(choice: Any) -> dict[str, Any]:
    """What an answer on the combi store stores: the kind, and the level a hot-water charge starts below (F4b)."""
    if choice not in COMBI_STORE_MODES:
        return {}
    return {CONF_COMBI_STORE: choice, CONF_COMBI_CHARGE_BELOW: COMBI_CHARGE_BELOW_UNIFORM if choice == COMBI_STORE_UNIFORM else 0.0}


def combi_store_needs(params: ThermalParameters) -> float:
    """°C a combi store has to reach for the hot-water settings: the set-point, or more where the tap minimum takes it."""
    return max(params.dhw_setpoint, params.dhw_store.store_temp_for_tap(params.dhw_min_temp))


def combi_store_fault(merged: Mapping[str, Any], current: Mapping[str, Any]) -> str | None:
    """The one rule on a combi store, for every page that can break it: why ``merged`` may not replace ``current``, else ``None``.

    Judged by the model's own predicate over what would be stored, and only for what the save makes worse: a house
    that already stands so, an upgraded one above all, can still save the rest of the page.
    """
    before, after = ThermalParameters.from_config(current), ThermalParameters.from_config(merged)
    if not after.one_store:
        was, answer = (EntryConfig.from_mapping(config).combi_store for config in (current, merged))
        broken = answer in COMBI_STORE_VALUES and (before.one_store or answer != was)
        return "combi_needs_store" if broken else None
    short = [max(0.0, combi_store_needs(p) - p.buffer_max_temp) if p.one_store else 0.0 for p in (before, after)]
    return "combi_store_max_below_dhw" if short[1] > short[0] else None


#: The options pages that can break a combi store, and the field each of ``combi_store_fault``'s two reasons is shown on.
#: ``thermal_model`` holds the pump's outlet limit: a fact about the pump, so it is noted there and never refused.
COMBI_STORE_PAGES: Final[Mapping[str, tuple[str, str]]] = {
    "building": (CONF_COMBI_STORE, CONF_BUFFER_MAX_TEMP),
    "hot_water": (CONF_DHW_SETPOINT, CONF_DHW_MIN_TEMP),
    "hot_water_tank": (CONF_DHW_TANK_VOLUME, CONF_DHW_INLET_TEMP),
    "thermal_model": ("base", "base"),
}


def combi_store_errors(step: str, merged: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, str]:
    """``combi_store_fault`` as the refusal of the options page ``step``."""
    if (fault := combi_store_fault(merged, current)) is None:
        return {}
    broken, short = COMBI_STORE_PAGES.get(step, ("base", "base"))
    if step == "hot_water" and combi_store_needs(after := ThermalParameters.from_config(merged)) == after.dhw_setpoint:
        short = CONF_DHW_SETPOINT
    return {broken if fault == "combi_needs_store" else short: fault}


def combi_store_text(lang: str, config: Mapping[str, Any]) -> dict[str, str]:
    """The figures ``combi_store_max_below_dhw`` names, and the note on a store held too cool for the tap."""
    params = ThermalParameters.from_config(config)
    held, note = params.dhw_tank_setpoint, ""
    if params.one_store and store_short_of_tap(params, held):
        store = params.dhw_store
        note = COMBI_STORE_NOTE.get(lang, COMBI_STORE_NOTE["en"]).format(
            held=f"{held:g}", minimum=f"{params.dhw_min_temp:g}", tap=f"{store.tap_temp_for_store(held):.0f}",
            needed=math.ceil(store.store_temp_for_tap(params.dhw_min_temp) - 1e-6))
    needed = math.ceil(combi_store_needs(params) - 1e-6)
    return {"store_needed": str(needed), "store_max": f"{params.buffer_max_temp:g}", "combi_note": note}


def _band(value: float, minimum: float, maximum: float) -> dict[str, str]:
    return {"value": f"{value:g}", "minimum": f"{minimum:g}", "maximum": f"{maximum:g}"}


def _pair_violations(
    minimum: float,
    maximum: float,
    day_key: str,
    night_key: str,
    end_key: str,
    day: float,
    night: float,
    start: int,
    end: int,
    *,
    night_limit: float | None,
) -> list[BandViolation]:
    """One comfort pair's contradictions: everyday, weekend or holiday.

    Each is addressed to the pair's own keys; ``night_limit`` None (a setback
    pair) bounds it by the band's top edge alone, and the message still
    quotes the everyday band.
    """
    found: list[BandViolation] = []
    if night > day:
        found.append(
            BandViolation(
                night_key,
                "night_above_day",
                f"A night-time comfort temperature of {night:g} °C "
                f"is above the {day:g} °C daytime one",
                {"night": f"{night:g}", "day": f"{day:g}"},
            )
        )
    # get_comfort_temp only returns the day value for start <= hour < end, so
    # start >= end leaves the house on the night temperature around the clock.
    if start >= end:
        found.append(
            BandViolation(
                end_key,
                "day_window_empty",
                f"The heating day would start at {start}:00 and end "
                f"at {end}:00, leaving no daytime period at all",
                {"start": str(start), "end": str(end)},
            )
        )
    # Day and night comfort must sit inside the band itself: the reported
    # savings are computed against the comfort reference in force, so an
    # out-of-band day or night leaves the plan essentially unchanged while
    # the savings figure is measured against a comfort the user cannot
    # actually experience (issue #92). The night's lower edge is the night
    # limit, the lowest the plan's night floor goes. It is demanded only
    # while the night selector can express it: `minimum` reaches 25 on its
    # own slider while night stops at 24, and demanding the impossible
    # would dead-end every form that pair reaches -- the trap
    # the first attempt at this rule fell into. The joint satisfiability
    # sweep in tests/entities.py pins the whole rule set against exactly
    # that, at every slider extreme.
    if (night_limit is not None and day < minimum) or day > maximum:
        found.append(
            BandViolation(
                day_key,
                "comfort_outside_band",
                f"A daytime comfort temperature of {day:g} °C is "
                f"outside the {minimum:g}-{maximum:g} °C comfort band",
                _band(day, minimum, maximum),
            )
        )
    # Under the night limit the plan can never aim there: say that.
    if night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX:
        found.append(
            BandViolation(
                night_key,
                "night_below_limit",
                f"A night-time comfort temperature of {night:g} °C is below "
                f"the {night_limit:g} °C the house may fall to at night",
                {"night": f"{night:g}", "limit": f"{night_limit:g}"},
            )
        )
    elif night > maximum:
        found.append(
            BandViolation(
                night_key,
                "comfort_outside_band",
                f"A night-time comfort temperature of {night:g} °C "
                f"is outside the {minimum:g}-{maximum:g} °C comfort band",
                _band(night, minimum, maximum),
            )
        )
    return found


#: The schedule pairs judged against the everyday one, each ``(day, night,
#: start, end)`` key quartet with whether the band's floor bounds it. A
#: holiday is a deliberate setback: the everyday minimum, the floor of a
#: lived-in house, does not bound it from below.
_SCHEDULE_PAIRS = (
    ((CONF_COMFORT_TEMP_DAY_WEEKEND, CONF_COMFORT_TEMP_NIGHT_WEEKEND,
      CONF_DAY_START_HOUR_WEEKEND, CONF_DAY_END_HOUR_WEEKEND), True),
    ((CONF_HOLIDAY_COMFORT_DAY, CONF_HOLIDAY_COMFORT_NIGHT,
      CONF_HOLIDAY_DAY_START_HOUR, CONF_HOLIDAY_DAY_END_HOUR), False),
)


def violations(
    candidate: Mapping[str, Any], current: Mapping[str, Any]
) -> list[BandViolation]:
    """Every comfort-band contradiction the stored result would carry."""
    found: list[BandViolation] = []

    def eff(key: str, default: Any) -> float:
        return effective(candidate, current, key, default)

    target = eff(CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP)
    minimum = eff(CONF_MIN_TEMP, DEFAULT_MIN_TEMP)
    maximum = eff(CONF_MAX_TEMP, DEFAULT_MAX_TEMP)
    night_limit = round(minimum - eff(CONF_NIGHT_MIN_OFFSET, DEFAULT_NIGHT_MIN_OFFSET), 2)
    day = eff(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY)
    night = eff(CONF_COMFORT_TEMP_NIGHT, DEFAULT_COMFORT_TEMP_NIGHT)
    start = int(eff(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR))
    end = int(eff(CONF_DAY_END_HOUR, DEFAULT_DAY_END_HOUR))

    if minimum > target:
        found.append(
            BandViolation(
                CONF_MIN_TEMP,
                "min_above_target",
                f"A coldest acceptable temperature of {minimum:g} °C is above "
                f"the {target:g} °C target",
                {"minimum": f"{minimum:g}", "target": f"{target:g}"},
            )
        )
    if target > maximum:
        found.append(
            BandViolation(
                CONF_MAX_TEMP,
                "max_below_target",
                f"A warmest acceptable temperature of {maximum:g} °C is below "
                f"the {target:g} °C target",
                {"maximum": f"{maximum:g}", "target": f"{target:g}"},
            )
        )
    found += _pair_violations(
        minimum, maximum, CONF_COMFORT_TEMP_DAY, CONF_COMFORT_TEMP_NIGHT,
        CONF_DAY_END_HOUR, day, night, start, end, night_limit=night_limit,
    )
    # A schedule pair is judged once any of its keys is set; its unset
    # members fall back to the everyday pair's values.
    for (day_key, night_key, start_key, end_key), floored in _SCHEDULE_PAIRS:
        if any(key in candidate or key in current for key in (day_key, night_key, start_key, end_key)):
            found += _pair_violations(
                minimum, maximum, day_key, night_key, end_key,
                eff(day_key, day), eff(night_key, night),
                int(eff(start_key, start)), int(eff(end_key, end)),
                night_limit=night_limit if floored else None,
            )
    return found


def errors(candidate: dict[str, Any], current: dict[str, Any]) -> dict[str, str]:
    """The config flow's view: field to error key."""
    return {v.field: v.code for v in violations(candidate, current)}


def accepted(config: Mapping[str, Any]) -> dict[str, tuple[float | None, float | None]]:
    """What each field of a pair takes while the others stay as ``config`` has them: ``{key: (low, high)}``, ``None`` unbounded.

    For the error beside a refused field (#4423). A field's own range is the form's to add.
    """
    def eff(key: str, default: Any) -> float:
        return effective(config, {}, key, default)

    target = eff(CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP)
    minimum, maximum = eff(CONF_MIN_TEMP, DEFAULT_MIN_TEMP), eff(CONF_MAX_TEMP, DEFAULT_MAX_TEMP)
    night_limit = round(minimum - eff(CONF_NIGHT_MIN_OFFSET, DEFAULT_NIGHT_MIN_OFFSET), 2)
    ranges: dict[str, tuple[float | None, float | None]] = {CONF_MIN_TEMP: (None, target), CONF_MAX_TEMP: (target, None)}
    every_day = (eff(CONF_COMFORT_TEMP_DAY, DEFAULT_COMFORT_TEMP_DAY), eff(CONF_DAY_START_HOUR, DEFAULT_DAY_START_HOUR))
    for (day_key, night_key, start_key, end_key), floored in (
        ((CONF_COMFORT_TEMP_DAY, CONF_COMFORT_TEMP_NIGHT, CONF_DAY_START_HOUR, CONF_DAY_END_HOUR), True), *_SCHEDULE_PAIRS,
    ):
        warmest = min(eff(day_key, every_day[0]), maximum)
        ranges[day_key] = (minimum if floored else None, maximum)
        ranges[night_key] = (night_limit if floored and night_limit <= warmest else None, warmest)
        ranges[end_key] = (eff(start_key, every_day[1]) + 1, None)
    for (floor, ceiling), apart in ((POWER_RANGE, 0), (FREQ_RANGE, 1)):
        ranges[floor[0]], ranges[ceiling[0]] = (None, eff(*ceiling) - apart), (eff(*floor) + apart, None)
    return ranges


def describe(found: list[BandViolation]) -> str:
    """The findings as one sentence, for a caller that raises."""
    return "; ".join(v.message for v in found)


def numbers(found: list[BandViolation]) -> dict[str, str] | None:
    """The first finding's numbers plus ``count``, for its variant's template.

    Each variant's template (``comfort_band_<variant>``, and the repair's
    ``comfort_band_contradiction_<variant>``) holds its sentence in every
    language, so no English prose reaches a translated message (#3798);
    ``describe`` stays the message, the log and the trace, which keep every
    finding. No finding, no numbers.
    """
    return {**found[0].numbers, "count": str(len(found))} if found else None


def variant_key(found: list[BandViolation], family: str) -> str | None:
    """``family``'s key for the first finding's variant, or ``None`` with none."""
    return f"{family}_{found[0].variant}" if found else None
