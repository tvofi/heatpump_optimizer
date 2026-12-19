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

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field as _field
from typing import Any

from .const import (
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
    CONF_TARGET_TEMP,
    DEFAULT_COMFORT_TEMP_DAY,
    DEFAULT_COMFORT_TEMP_NIGHT,
    DEFAULT_DAY_END_HOUR,
    DEFAULT_DAY_START_HOUR,
    DEFAULT_MAX_TEMP,
    DEFAULT_MIN_TEMP,
    DEFAULT_TARGET_TEMP,
    finite_float,
    CONF_DHW_MIN_TEMP,
    CONF_DHW_SETPOINT,
    DEFAULT_DHW_MIN_TEMP,
    DEFAULT_DHW_SETPOINT,
    DHW_MIN_TEMP_SETPOINT_MARGIN,
)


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


def _band(value: float, minimum: float, maximum: float) -> dict[str, str]:
    return {"value": f"{value:g}", "minimum": f"{minimum:g}", "maximum": f"{maximum:g}"}


def _pair_violations(
    found: list[BandViolation],
    eff: Callable[[str, Any], float],
    candidate: dict[str, Any],
    current: dict[str, Any],
    minimum: float,
    maximum: float,
    day_key: str,
    night_key: str,
    start_key: str,
    end_key: str,
    day_default: float,
    night_default: float,
    start_default: float,
    end_default: float,
    *,
    floored: bool = True,
) -> None:
    if not any(
        key in candidate or key in current
        for key in (day_key, night_key, start_key, end_key)
    ):
        return
    pair_day = eff(day_key, day_default)
    pair_night = eff(night_key, night_default)
    pair_start = int(eff(start_key, start_default))
    pair_end = int(eff(end_key, end_default))
    if pair_night > pair_day:
        found.append(
            BandViolation(
                night_key,
                "night_above_day",
                f"A night-time comfort temperature of {pair_night:g} °C "
                f"is above the {pair_day:g} °C daytime one",
                {"night": f"{pair_night:g}", "day": f"{pair_day:g}"},
            )
        )
    if pair_start >= pair_end:
        found.append(
            BandViolation(
                end_key,
                "day_window_empty",
                f"The heating day would start at {pair_start}:00 and end "
                f"at {pair_end}:00, leaving no daytime period at all",
                {"start": str(pair_start), "end": str(pair_end)},
            )
        )
    # A setback pair (``floored`` false) is bounded by the band's top edge
    # alone; the message still quotes the everyday band.
    if (floored and pair_day < minimum) or pair_day > maximum:
        found.append(
            BandViolation(
                day_key,
                "comfort_outside_band",
                f"A daytime comfort temperature of {pair_day:g} °C is "
                f"outside the {minimum:g}-{maximum:g} °C comfort band",
                _band(pair_day, minimum, maximum),
            )
        )
    pair_night_low = (
        floored and pair_night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX
    )
    if pair_night_low or pair_night > maximum:
        found.append(
            BandViolation(
                night_key,
                "comfort_outside_band",
                f"A night-time comfort temperature of {pair_night:g} °C "
                f"is outside the {minimum:g}-{maximum:g} °C comfort band",
                _band(pair_night, minimum, maximum),
            )
        )


def violations(
    candidate: dict[str, Any], current: dict[str, Any]
) -> list[BandViolation]:
    """Every comfort-band contradiction the stored result would carry."""
    found: list[BandViolation] = []

    def eff(key: str, default: Any) -> float:
        return effective(candidate, current, key, default)

    target = eff(CONF_TARGET_TEMP, DEFAULT_TARGET_TEMP)
    minimum = eff(CONF_MIN_TEMP, DEFAULT_MIN_TEMP)
    maximum = eff(CONF_MAX_TEMP, DEFAULT_MAX_TEMP)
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
    if night > day:
        found.append(
            BandViolation(
                CONF_COMFORT_TEMP_NIGHT,
                "night_above_day",
                f"A night-time comfort temperature of {night:g} °C is above "
                f"the {day:g} °C daytime one",
                {"night": f"{night:g}", "day": f"{day:g}"},
            )
        )
    # get_comfort_temp only returns the day value for start <= hour < end, so
    # start >= end leaves the house on the night temperature around the clock.
    if start >= end:
        found.append(
            BandViolation(
                CONF_DAY_END_HOUR,
                "day_window_empty",
                f"The heating day would start at {start}:00 and end at "
                f"{end}:00, leaving no daytime period at all",
                {"start": str(start), "end": str(end)},
            )
        )
    # Day and night comfort must sit inside the band itself: the reported
    # savings are computed against the comfort reference in force, so an
    # out-of-band day or night leaves the plan essentially unchanged while
    # the savings figure is measured against a comfort the user cannot
    # actually experience (issue #92). The night lower edge is demanded
    # only while the night selector can express it: `minimum` reaches 25
    # on its own slider while night stops at 24, and demanding the
    # impossible would dead-end every form that pair reaches -- the trap
    # the first attempt at this rule fell into. The joint satisfiability
    # sweep in tests/entities.py pins the whole rule set against exactly
    # that, at every slider extreme.
    if day < minimum or day > maximum:
        found.append(
            BandViolation(
                CONF_COMFORT_TEMP_DAY,
                "comfort_outside_band",
                f"A daytime comfort temperature of {day:g} °C is outside "
                f"the {minimum:g}-{maximum:g} °C comfort band",
                _band(day, minimum, maximum),
            )
        )
    night_below_band = night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX
    if night_below_band or night > maximum:
        found.append(
            BandViolation(
                CONF_COMFORT_TEMP_NIGHT,
                "comfort_outside_band",
                f"A night-time comfort temperature of {night:g} °C is "
                f"outside the {minimum:g}-{maximum:g} °C comfort band",
                _band(night, minimum, maximum),
            )
        )

    _pair_violations(
        found,
        eff,
        candidate,
        current,
        minimum,
        maximum,
        CONF_COMFORT_TEMP_DAY_WEEKEND,
        CONF_COMFORT_TEMP_NIGHT_WEEKEND,
        CONF_DAY_START_HOUR_WEEKEND,
        CONF_DAY_END_HOUR_WEEKEND,
        day,
        night,
        start,
        end,
    )
    _pair_violations(
        found,
        eff,
        candidate,
        current,
        minimum,
        maximum,
        CONF_HOLIDAY_COMFORT_DAY,
        CONF_HOLIDAY_COMFORT_NIGHT,
        CONF_HOLIDAY_DAY_START_HOUR,
        CONF_HOLIDAY_DAY_END_HOUR,
        day,
        night,
        start,
        end,
        # A holiday is a deliberate setback: the everyday minimum, the floor
        # of a lived-in house, does not bound it from below.
        floored=False,
    )
    return found


def errors(candidate: dict[str, Any], current: dict[str, Any]) -> dict[str, str]:
    """The config flow's view: field to error key."""
    return {v.field: v.code for v in violations(candidate, current)}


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
