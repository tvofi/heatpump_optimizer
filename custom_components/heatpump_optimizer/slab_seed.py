"""Whether a floor-return reading may seed the slab estimate (#3616).

The floor-return field seeds the slab every cycle
(``ThermalModel.update_slab_from_return_temp``), and a seed far above the
room tells the planner that heat is already stored, so it plans none. That is
what a heat-pump return on a buffer plant does when it is configured in that
field: the plan held 0 kWh of space heating with the rooms below target.

A refused reading is not replaced by a guess: the slab keeps the model's own
estimate, which the coordinator advances exactly as it does with no sensor.
Pure: no Home Assistant import; the coordinator passes the readings in.
"""
from __future__ import annotations

import math
from datetime import datetime
from typing import TYPE_CHECKING, Any, Final

from .const import CONF_SPACE_PUMP_ENTITY, finite_float
from .drift import stored_instant, utc_elapsed_seconds
from .emitters import Slab, slabs
from .freq_control import defrost_interval

if TYPE_CHECKING:
    from .thermal_model import ThermalParameters

#: The warmest a floor-loop return may read above the room air it heats, K.
#: Floor-loop water runs 3-9 K above that air (the repository's working band,
#: see the ``lower_floor_modelled`` repair text). EN 1264's surface limits,
#: 29 C in an occupied zone and 33 C in a bathroom over 20 and 24 C design
#: rooms, both put the floor 9 K above its room. The 3 K over that is margin
#: for a sensor on the manifold and a peripheral zone. A buffer or heat-pump
#: return, which runs at the heating curve's flow temperature, clears it.
SLAB_SEED_MAX_ABOVE_ROOM_K: Final = 12.0

#: The issue raised while a reading is refused for its level, naming the sensor.
ISSUE_FLOOR_RETURN_IMPLAUSIBLE: Final = "floor_return_implausible"

#: The oldest kept estimate restored (#4239), in slab time constants. While
#: Home Assistant is down the pump's own controller still heats, unmodelled.
#: Within one ``tau`` the modelled relaxation still holds most of the saved
#: excess over the zone. Past it, that unmodelled heat has had the slab's whole
#: response time to move it, so the record bounds nothing the seed does not.
KEPT_MAX_AGE_TAU: Final = 1.0

REFUSED_ABOVE_ROOM: Final = "above_room"
REFUSED_HOT_WATER: Final = "hot_water_run"
REFUSED_DEFROST: Final = "defrost"
REFUSED_NO_FLOW: Final = "no_flow"


def above_room(return_c: float, room_c: float) -> bool:
    """Whether ``return_c`` is too far above ``room_c`` to be a floor loop."""
    return return_c - room_c > SLAB_SEED_MAX_ABOVE_ROOM_K


def hot_water_run(signals: Any) -> bool:
    """Whether the pump's observed mode is hot water alone.

    A return probe then reads tank water. Only an observed mode counts: the
    unknown-mode fallback can do everything and so says nothing either way.
    """
    mode = signals.mode
    return bool(signals.mode_observed and mode.dhw and not mode.space_heat)


def loop_stopped(reader: Any) -> bool:
    """Whether the space circulation pump reads off now (#4239, note 2).

    Behind a hydraulic separator that pump stops while the heat pump idles,
    and the return probe then reads standing pipe water. Only a usable ``off``
    counts: no pump mapped, or no usable state, says nothing.
    """
    pump = reader.read_bool(CONF_SPACE_PUMP_ENTITY)
    return bool(pump.ok and pump.flag is False)


def refusal(return_c: float, room_c: float, signals: Any, stopped: bool = False) -> str | None:
    """Why ``return_c`` may not seed the slab now, or ``None`` when it may.

    ``stopped`` is :func:`loop_stopped`'s answer for this cycle.
    """
    if above_room(return_c, room_c):
        return REFUSED_ABOVE_ROOM
    if hot_water_run(signals):
        return REFUSED_HOT_WATER
    if defrost_interval(signals.defrosting):
        return REFUSED_DEFROST
    if stopped:
        return REFUSED_NO_FLOW
    return None


def seed(model: Any, state: Any, return_c: float | None, signals: Any, stopped: bool = False) -> None:
    """Advance ``state``'s slab from ``return_c`` unless the reading is refused.

    Called before this cycle's pump signals are read, so ``signals`` are last
    cycle's; :func:`judge` re-decides on this cycle's before the state publishes.
    """
    if return_c is not None and refusal(return_c, state.room_temperature, signals, stopped) is None:
        model.update_slab_from_return_temp(state, return_c)


def judge(notices: Any, hass: Any, reading: Any, room_c: float, signals: Any, stopped: bool = False) -> bool:
    """Whether this cycle's floor-return ``reading`` seeds the slab.

    A refused reading leaves the slab to the model, as no sensor does. The
    repair naming the sensor is raised while its level is refused and cleared
    otherwise. It is judged on the level alone, since a hot-water run or a defrost
    refuses a reading for that cycle only, which is the plant working, not a
    wrong sensor.
    """
    value = reading.value if reading.ok else None
    high = value is not None and above_room(value, room_c)
    notices.report(
        hass, ISSUE_FLOOR_RETURN_IMPLAUSIBLE, reading.entity_id if high else None,
        {
            "entity": str(reading.entity_id),
            "reading": f"{value:.1f}",
            "room": f"{room_c:.1f}",
            "bound": f"{SLAB_SEED_MAX_ABOVE_ROOM_K:g}",
        } if high else None,
    )
    return value is not None and refusal(value, room_c, signals, stopped) is None


def recorded(params: ThermalParameters) -> tuple[tuple[str, Slab], ...]:
    """Each slab of the house with its key in the record. ``slab_c`` is the lower floor's, or the only one's,
    as it was before a house could have two."""
    held = slabs(params)
    return tuple(zip(("upper_slab_c", "slab_c")[-len(held):], held))


def _slab_circuit(state: Any, params: Any, slab: Slab) -> tuple[float, float, float]:
    """``slab`` as one store: its mass, its transfer and the temperature of the zone it heats.
    With zone groups, all their slabs and the mean of those groups' air; without a slab among them, ``slab``."""
    held = [k for k, group in enumerate(params.zone_groups) if group.emitter_kind == "slab"]
    if held and state.zone_temperatures is not None:
        return (
            sum(params.zone_groups[k].slab_mass_kwh_per_k for k in held),
            sum(params.zone_groups[k].slab_transfer_kw_per_k for k in held),
            sum(state.zone_temperatures[k] for k in held) / len(held),
        )
    floors = params.two_zone_enabled and not params.nzone_active
    air = (state.upper_floor_temperature, state.lower_floor_temperature)[slab.zone] if floors else state.room_temperature
    return slab.mass, slab.transfer, air


def kept(saved: Any, key: str, slab: Slab, ahead: bool, now: datetime, state: Any, params: Any) -> float | None:
    """``slab``'s estimate in ``saved`` (``slab_keep``) under ``key``, advanced to ``now``, or None where it may not seed.

    The offline interval is priced by the model's own slab balance with no heat
    delivered: the slab relaxes toward the zone it heats, its floor on a
    two-zone model and the room otherwise, with its mass over its transfer as
    ``tau``. Refused past :data:`KEPT_MAX_AGE_TAU` time constants
    and for a stamp ahead of the clock, raw or bounded by the store
    (``ahead``): its age is unknowable, never 0 (#775).
    """
    if ahead or not isinstance(saved, dict) or (slab_c := finite_float(saved.get(key))) is None:
        return None
    raw_at = saved.get("at")
    if not isinstance(raw_at, str) or (at := stored_instant(raw_at)) is None:
        return None
    slab_mass, slab_transfer, zone_c = _slab_circuit(state, params, slab)
    tau_h = slab_mass / slab_transfer
    age_h = utc_elapsed_seconds(now, at) / 3600.0
    if not (math.isfinite(tau_h) and tau_h > 0.0 and 0.0 <= age_h <= KEPT_MAX_AGE_TAU * tau_h):
        return None
    return zone_c + (slab_c - zone_c) * math.exp(-age_h / tau_h)
