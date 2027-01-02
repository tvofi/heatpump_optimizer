"""Stand-in for the two calls of ``homeassistant.components.recorder.history`` made here.

``get_significant_states`` over states a test records with ``record(hass,
entity_id, states)``: each a ``State``-shaped object (``state``,
``attributes``, ``last_updated``, ``last_reported``), oldest first. Upstream
reads the database. What is kept is its window rule, read at the 2025.2.0
floor (``history/modern.py``): every state updated after ``start_time`` and
before ``end_time``, and, with ``include_start_time_state``, the last one
updated before ``start_time``, which upstream returns stamped AT
``start_time``. Its start-state query selects ``literal(0)`` as
``last_updated_ts`` and ``LazyState`` falls back to ``start_time_ts``, as
``last_reported`` then falls back to that. Every other state's ``last_reported``
is its ``last_updated`` too: the call selects no such column (``_stmt_and_join_
attributes(..., include_last_reported=False)``, at the floor and in 2026.12).
``significant_changes_only`` is ignored: every recorded state is a change.

``state_changes_during_period`` is the call that does select it. It returns the
rows that changed the state, never one that changed attributes alone.

Neither gives an attribute its domain lists as unrecorded (``UNRECORDED``, each
domain's ``_entity_component_unrecorded_attributes``, read at 2025.6.0 and 2026.12.4).
"""
from __future__ import annotations

import copy
from datetime import datetime
from typing import Any

_RECORDED = "_stub_recorder_history"
_NUMBER = frozenset({"min", "max", "step", "mode"})
UNRECORDED = {
    "number": _NUMBER, "input_number": _NUMBER | {"editable"},
    "select": frozenset({"options"}), "sensor": frozenset({"options"}),
    "climate": frozenset({"hvac_modes", "fan_modes", "swing_modes", "preset_modes", "min_temp", "max_temp",
                          "min_humidity", "max_humidity", "target_temp_step"}),
    "water_heater": frozenset({"operation_list", "min_temp", "max_temp", "target_temp_step"}),
}


def record(hass: Any, entity_id: str, states: list[Any]) -> None:
    hass.data.setdefault(_RECORDED, {})[entity_id] = [_stored(entity_id, state) for state in states]


def _stored(entity_id: str, state: Any) -> Any:
    row, left_out = copy.copy(state), UNRECORDED.get(entity_id.split(".", 1)[0], frozenset())
    row.attributes = {key: value for key, value in state.attributes.items() if key not in left_out}
    return row


def get_significant_states(
    hass: Any,
    start_time: datetime,
    end_time: datetime | None = None,
    entity_ids: list[str] | None = None,
    filters: Any = None,
    include_start_time_state: bool = True,
    significant_changes_only: bool = True,
    minimal_response: bool = False,
    no_attributes: bool = False,
    compressed_state_format: bool = False,
) -> dict[str, list[Any]]:
    out: dict[str, list[Any]] = {}
    for entity_id in entity_ids or ():
        states = hass.data.get(_RECORDED, {}).get(entity_id, [])
        rows = [_as_written(s) for s in states if s.last_updated > start_time
                and (end_time is None or s.last_updated < end_time)]
        before = [s for s in states if s.last_updated < start_time]
        if include_start_time_state and before:
            first = copy.copy(before[-1])
            first.last_updated = first.last_reported = start_time
            rows.insert(0, first)
        if rows:
            out[entity_id] = rows
    return out


def _as_written(state: Any) -> Any:
    row = copy.copy(state)
    row.last_reported = row.last_updated
    return row


def state_changes_during_period(
    hass: Any,
    start_time: datetime,
    end_time: datetime | None = None,
    entity_id: str | None = None,
    no_attributes: bool = False,
    descending: bool = False,
    limit: int | None = None,
    include_start_time_state: bool = True,
) -> dict[str, list[Any]]:
    if descending or limit is not None or include_start_time_state:
        raise NotImplementedError("the stub answers the one form setup_history asks")
    if not entity_id:
        raise ValueError("entity_id must be provided")
    rows, before = [], None
    for state in hass.data.get(_RECORDED, {}).get(entity_id, []):
        if state.state != before and state.last_updated > start_time and (
                end_time is None or state.last_updated < end_time):
            rows.append(copy.copy(state))
        before = state.state
    return {entity_id: rows} if rows else {}
