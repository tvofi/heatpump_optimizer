"""Pump set-point consistency: configured disinfection/min vs live entity (#408).

Consistency only — not an optimality advisory. The scoping judge refused
Fix-to-argmin: the argmin moves 50→65 °C under a price roll and the cost
surface's deterministic non-convexities (4.2080 SEK/day) exceed the median
gain (2.72). The space set-point is only checked for readability here: under
Control the pump-duty arbiter writes the plan's own value to it each step
(``pump_arbiter``), so there is no configured space value to compare.

A check takes readings and settings and answers with a :class:`Finding`;
``issues.sync_findings`` raises or clears the notice.
"""
from __future__ import annotations

from typing import Any, Callable, NamedTuple

from .const import MIXING_VALVE_WRITE_EPSILON
from .entry_config import EntryConfig
from .inputs import SetpointReadings, temperature_from_c
from .quiet_windows import silent_unenforceable
from .thermal_model import dhw_start_below_c, dhw_step_target_c

ISSUE_DHW = "dhw_setpoint_below_disinfection"
#: The set-point entity's own maximum is under the disinfection or minimum
#: temperature, so no write can reach it (D6-s6-07).
ISSUE_DHW_MAX = "dhw_setpoint_maximum_too_low"
ISSUE_SPACE = "space_setpoint_unreadable"
#: #1910 (SW-1): silent rows configured with no control that can hold
#: them. A warning, not a fix -- the remedy is an assignment only the
#: setup diagram (or SW-4's Modbus schedule) can make.
ISSUE_QUIET = "quiet_silent_not_enforced"
ISSUE_DHW_START = "dhw_minimum_above_start"


class Finding(NamedTuple):
    """One check's answer: the notice it owns, and whether it stands."""

    issue_id: str
    stands: bool
    placeholders: dict[str, str]
    fixable: bool = False
    data: dict[str, Any] | None = None


def evaluate(
    read: SetpointReadings, config: dict[str, Any], params: Any, gated: Callable[[float], bool] | None = None,
) -> list[Finding]:
    """What the optional set-point entities say of the configuration.

    ``gated`` is whether a reading is the pump-duty arbiter's own hot-water
    write (wired by the coordinator, which owns both sides of the seam,
    #1739): that is a step decision, not a mis-set point.
    """
    return [
        _dhw(read, config, params, gated), _dhw_maximum(read, config, params), _dhw_start(read, params),
        _space(read, config), _quiet(read, config),
    ]


def _dhw_start(read: SetpointReadings, params: Any) -> Finding:
    """One warning when this pump cannot hold the hot-water minimum.

    A pump with a start hysteresis (``dhw_hysteresis_entity``) starts a charge
    only below its target less that (``thermal_model.dhw_start_below_c``, on
    the everyday target as written, ``thermal_model.dhw_step_target_c`` on the
    set-point entity's grid), and the plan places no charge it will not start.
    A minimum above that start temperature is therefore one the tank must fall
    through before any charge can begin: the plan shows the tank under it,
    and this says why. Cleared with no hysteresis read, and with hot water
    disabled (``dhw_enabled``): no charge is planned then and no minimum held.
    """
    hysteresis = read.dhw_hysteresis_k
    target = dhw_step_target_c(params, False, read.dhw_grid)
    start = dhw_start_below_c(target, hysteresis)
    floor = float(params.dhw_min_temp)
    return Finding(
        ISSUE_DHW_START,
        bool(params.dhw_enabled) and start is not None and floor > start,
        placeholders={
            "floor": f"{floor:.1f}",
            "start": "" if start is None else f"{start:.1f}",
            "target": f"{target:.1f}",
            "hysteresis": "" if hysteresis is None else f"{hysteresis:.1f}",
        },
    )


def _quiet(read: SetpointReadings, config: dict[str, Any]) -> Finding:
    """#1910: one warning when silent rows cannot be enforced.

    tvofi's chosen fallback (2026-09-30): normal operation with a warning.
    The plan is not capped for silent rows the optimizer cannot hold --
    planning for silence the pump will not deliver would buy the wrong
    hours. A switch is decided from the entity ID's domain alone, so one
    that has not reported yet (state ``unknown``) does not raise it:
    unknown is not off. A GCHV night-mode schedule that is only partly
    holdable (two windows, or days that differ) raises it too (#1913).
    """
    entity_id = EntryConfig.from_mapping(config).heat_pump_capacity_limited_entity
    return Finding(ISSUE_QUIET, silent_unenforceable(config, read.state_of), {"entity": entity_id or ""})


def _dhw_floor(params: Any) -> float:
    disinfection = params.dhw_disinfection_temp
    floor = float(params.dhw_min_temp)
    return floor if disinfection is None else max(floor, float(disinfection))


def _dhw(read: SetpointReadings, config: dict[str, Any], params: Any, gated: Any = None) -> Finding:
    # "" for an unconfigured entity, which every reader below treats as unset.
    entity_id = EntryConfig.from_mapping(config).dhw_setpoint_entity or ""
    pump, unit = read.dhw or (None, None)
    floor = _dhw_floor(params)
    # The floor on the entity's step, in its own unit (#1513): rounded UP
    # (#2805), as a floor written below itself is snapped down by the entity
    # and re-raises this notice, and never above the tank's hard maximum
    # (``dhw_hard_max_temp``, rounded down), the ceiling the arbiter bounds
    # its own write by: a Fix above it would be written back below the floor
    # at the arbiter's next step and the notice stand for good.
    # The entity's own grid bounds it too, the one the arbiter writes by, so a
    # tank capped under the floor is asked for its maximum (D12-s3-02).
    grid = read.dhw_grid
    on_step_c = floor if grid is None else grid.bounded(floor, rounding="up", hi=params.dhw_hard_max_temp)
    # A reading that is the pump-duty arbiter's own write is a step decision,
    # not a set-point below the disinfection floor: the arbiter writes the
    # cycle's temperature itself on a cycle step (``pump_arbiter.dhw_gated``).
    # Without hot water nothing is held or disinfected, so no write is offered.
    active = (
        bool(params.dhw_enabled)
        and bool(entity_id)
        and pump is not None
        and pump < on_step_c - MIXING_VALVE_WRITE_EPSILON
        and not (gated and gated(pump))
    )
    # ``value`` is what Fix writes, the floor on the step inside the entity's
    # range; ``target`` is the same in degC, so the text states the write.
    data = None
    if active:
        value = round(temperature_from_c(on_step_c, unit), 6)
        data = {"entity_id": entity_id, "target": on_step_c, "value": value}
    placeholders = {
        "pump": f"{pump:.1f}" if pump is not None else "",
        "target": f"{on_step_c:.4g}",
        "entity": entity_id,
    }
    return Finding(ISSUE_DHW, active, placeholders, fixable=True, data=data)


def _dhw_maximum(read: SetpointReadings, config: dict[str, Any], params: Any) -> Finding:
    """One warning while the set-point entity cannot reach the configured temperature.

    Not fixable: a write at the maximum clears :data:`ISSUE_DHW` and still
    leaves the tank short. A gap between two steps is ``dhw_legionella_off_step``'s.
    """
    floor, grid = _dhw_floor(params), read.dhw_grid
    top_c = None if grid is None or grid.high_c is None else grid.on_step(grid.high_c, rounding="down")
    return Finding(
        ISSUE_DHW_MAX,
        bool(params.dhw_enabled) and top_c is not None and top_c < floor - MIXING_VALVE_WRITE_EPSILON,
        placeholders={
            "entity": EntryConfig.from_mapping(config).dhw_setpoint_entity or "",
            "maximum": "" if top_c is None else f"{top_c:.4g}",
            "target": f"{floor:.4g}",
        },
    )


def _space(read: SetpointReadings, config: dict[str, Any]) -> Finding:
    entity_id = EntryConfig.from_mapping(config).space_setpoint_entity
    return Finding(ISSUE_SPACE, bool(entity_id) and read.space_c is None, {"entity": entity_id or ""})
