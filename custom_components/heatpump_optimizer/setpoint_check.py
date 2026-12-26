"""Pump set-point consistency: configured disinfection/min vs live entity (#408).

Consistency only — not an optimality advisory. The scoping judge refused
Fix-to-argmin: the argmin moves 50→65 °C under a price roll and the cost
surface's deterministic non-convexities (4.2080 SEK/day) exceed the median
gain (2.72). The space set-point is only checked for readability here: under
Control the pump-duty arbiter writes the plan's own value to it each step
(``pump_arbiter``), so there is no configured space value to compare.
"""
from __future__ import annotations

import logging
from typing import Any, Callable

from . import mixing_valve
from .const import BUFFER_STORE_MIN_VOLUME, MIXING_VALVE_WRITE_EPSILON
from .entry_config import EntryConfig
from .issues import clear_issue, set_issue
from .inputs import (
    SetpointGrid,
    read_temperature_delta_k,
    read_setpoint,
    setpoint_and_unit,
    setpoint_grid,
    temperature_from_c,
)
from .quiet_windows import silent_unenforceable
from .thermal_model import dhw_start_below_c, dhw_step_target_c

_LOGGER = logging.getLogger(__name__)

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
#: The pump's return and the floor loop's return name one sensor on a plant
#: where the two waters differ.
ISSUE_RETURN_SHARED = "return_sensor_shared"


class ConfigNotices:
    """The standing warnings about stored configuration, one rule for all of them.

    Each is a persistent WARNING whose translation key is its issue id: the
    configuration survives a restart unchanged, so the notice must too.

    * Raised once per offending value. Re-raising every cycle refreshes the
      issue's timestamp and buries when the bad value first appeared, so
      ``report`` creates only when the value it is told about changes.
    * Cleared UNCONDITIONALLY. Correcting the configuration writes options,
      which reloads the entry and builds a new instance whose memory starts
      empty -- a delete gated on that memory can never run, and a persistent
      notice saying "this clears when you fix it" would stay up forever (the
      fee audit had exactly that defect until v5.1.7). The memory only ever
      suppresses a repeated create; deleting an absent issue is a no-op.
    """

    def __init__(self, entry_id: str | None = None) -> None:
        self._entry_id = entry_id
        self._raised: dict[str, object] = {}

    def report(
        self,
        hass: Any,
        issue_id: str,
        offending: object | None,
        placeholders: dict[str, str] | None = None,
        translation_key: str | None = None,
    ) -> None:
        """``offending`` is what is wrong now, or ``None`` when nothing is.

        ``translation_key`` names a variant of the issue's text (default: the
        issue id); the issue, and so its clearing, stays keyed by the id.
        """
        if offending is None:
            clear_issue(hass, issue_id, self._entry_id)
            self._raised.pop(issue_id, None)
            return
        if self._raised.get(issue_id) == offending:
            return
        set_issue(
            hass, issue_id, True, persistent=True, placeholders=placeholders,
            translation_key=translation_key, entry_id=self._entry_id,
        )
        self._raised[issue_id] = offending


def evaluate(coord: Any, gated: Callable[[float], bool] | None = None) -> None:
    """Read optional set-point entities and raise or clear the two issues.

    Stateless and idempotent: no coordinator attribute. A second call with
    the same inputs leaves ``hass.issues`` at one entry per issue id.
    Never raises into the caller — a balky entity must not break a solve.
    ``gated`` is whether a reading is the pump-duty arbiter's own hot-water
    write (wired by the coordinator, which owns both sides of the seam,
    #1739): that is a step decision, not a mis-set point.
    """
    try:
        _evaluate(coord, gated)
    except Exception as err:  # noqa: BLE001 - never break a solve
        _LOGGER.debug("Set-point consistency check skipped: %s", err)


def _evaluate(coord: Any, gated: Callable[[float], bool] | None) -> None:
    hass = coord.hass
    config = coord.effective_config
    params = coord.thermal_params
    entry_id = coord.entry.entry_id
    _dhw(hass, config, params, gated, entry_id)
    _dhw_start(hass, config, params, entry_id)
    _space(hass, config, entry_id)
    _quiet(hass, config, entry_id)
    _return_shared(hass, config, params, entry_id)


def _return_shared(hass: Any, config: dict[str, Any], params: Any, entry_id: str | None = None) -> None:
    """One warning when one sensor is both returns across a store or a valve.

    Either puts water between the pump and the floor loops, so one sensor
    cannot read both. A pump feeding the floor loops directly is right to use
    one sensor and is not told, with hot water too: that takes the pump's water
    in turns, and ``slab_seed`` refuses the reading in a hot-water-only run.
    """
    cfg = EntryConfig.from_mapping(config)
    entity_id = cfg.floor_return_temp_entity
    separated = (mixing_valve.is_throttling(params.mixing_valve_mode)
                 or params.buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME)
    set_issue(
        hass,
        ISSUE_RETURN_SHARED,
        bool(separated and entity_id and entity_id == cfg.heat_pump_return_temp_entity),
        placeholders={"entity": entity_id or ""},
        entry_id=entry_id,
    )


def _dhw_start(hass: Any, config: dict[str, Any], params: Any, entry_id: str | None = None) -> None:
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
    cfg = EntryConfig.from_mapping(config)
    hysteresis = read_temperature_delta_k(hass, cfg.dhw_hysteresis_entity)
    target = dhw_step_target_c(params, False, setpoint_grid(hass, cfg.dhw_setpoint_entity))
    start = dhw_start_below_c(target, hysteresis)
    floor = float(params.dhw_min_temp)
    set_issue(
        hass,
        ISSUE_DHW_START,
        bool(params.dhw_enabled) and start is not None and floor > start,
        placeholders={
            "floor": f"{floor:.1f}",
            "start": "" if start is None else f"{start:.1f}",
            "target": f"{target:.1f}",
            "hysteresis": "" if hysteresis is None else f"{hysteresis:.1f}",
        },
        entry_id=entry_id,
    )


def _quiet(hass: Any, config: dict[str, Any], entry_id: str | None = None) -> None:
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
    set_issue(
        hass,
        ISSUE_QUIET,
        silent_unenforceable(config, hass.states.get),
        placeholders={"entity": entity_id or ""},
        entry_id=entry_id,
    )


def _dhw_floor(params: Any) -> float:
    disinfection = params.dhw_disinfection_temp
    floor = float(params.dhw_min_temp)
    return floor if disinfection is None else max(floor, float(disinfection))


def _dhw(hass: Any, config: dict[str, Any], params: Any, gated: Any = None, entry_id: str | None = None) -> None:
    # "" for an unconfigured entity, which every reader below treats as unset.
    entity_id = EntryConfig.from_mapping(config).dhw_setpoint_entity or ""
    pump, unit = setpoint_and_unit(hass, entity_id) or (None, None)
    floor = _dhw_floor(params)
    # The floor on the entity's step, in its own unit (#1513): rounded UP
    # (#2805), as a floor written below itself is snapped down by the entity
    # and re-raises this notice, and never above the tank's hard maximum
    # (``dhw_hard_max_temp``, rounded down), the ceiling the arbiter bounds
    # its own write by: a Fix above it would be written back below the floor
    # at the arbiter's next step and the notice stand for good.
    # The entity's own grid bounds it too, the one the arbiter writes by, so a
    # tank capped under the floor is asked for its maximum (D12-s3-02).
    grid = setpoint_grid(hass, entity_id)
    on_step_c = floor if grid is None else grid.bounded(floor, rounding="up", hi=params.dhw_hard_max_temp)
    # A reading that is the pump-duty arbiter's own write is a step decision,
    # not a set-point below the disinfection floor: the arbiter writes the
    # cycle's temperature itself on a cycle step (``pump_arbiter.dhw_gated``).
    active = (
        bool(entity_id)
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
    set_issue(
        hass, ISSUE_DHW, active, fixable=True, placeholders=placeholders, data=data, entry_id=entry_id
    )
    _dhw_maximum(hass, params, entity_id, grid, entry_id)


def _dhw_maximum(
    hass: Any, params: Any, entity_id: str, grid: SetpointGrid | None, entry_id: str | None = None,
) -> None:
    """One warning while the set-point entity cannot reach the configured temperature.

    Not fixable: a write at the maximum clears :data:`ISSUE_DHW` and still
    leaves the tank short. A gap between two steps is ``dhw_legionella_off_step``'s.
    """
    floor = _dhw_floor(params)
    top_c = None if grid is None or grid.high_c is None else grid.on_step(grid.high_c, rounding="down")
    set_issue(
        hass,
        ISSUE_DHW_MAX,
        bool(params.dhw_enabled) and top_c is not None and top_c < floor - MIXING_VALVE_WRITE_EPSILON,
        placeholders={
            "entity": entity_id,
            "maximum": "" if top_c is None else f"{top_c:.4g}",
            "target": f"{floor:.4g}",
        },
        entry_id=entry_id,
    )


def _space(hass: Any, config: dict[str, Any], entry_id: str | None = None) -> None:
    entity_id = EntryConfig.from_mapping(config).space_setpoint_entity
    if not entity_id:
        set_issue(hass, ISSUE_SPACE, False, entry_id=entry_id)
        return
    readable = read_setpoint(hass, entity_id) is not None
    set_issue(
        hass,
        ISSUE_SPACE,
        not readable,
        placeholders={"entity": entity_id},
        entry_id=entry_id,
    )
