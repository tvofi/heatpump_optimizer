"""The mixing valve: what actually lets a buffer tank store anything.

Backlog item 29. Kept free of Home Assistant imports so it can be unit-tested
directly, the same way `manual_plan` and `external_heat` are.

**Why this module exists.** Without a valve, the thermal model hard-wires the
heat drawn from the buffer tank to equal pump output (`rad_fraction * P` plus
`(1 - rad_fraction) * P`), so the tank can only cool. With a throttling valve,
the model draws by temperature instead.

A mixing valve is precisely the component that breaks it. The valve throttles
delivery to what the house is asking for, and the surplus has nowhere to go but
the tank.

Measured, this distinction is the whole feature. With the draw merely decoupled
from supply but no valve, emitter demand at a 40 C tank and 21 C rooms is around
23 kW against roughly 15 kW of pump output, so the tank drains no matter what the
optimizer does: in a spike it used 0.00 K of 30 K of available headroom and
produced a plan byte-identical to one that could not store at all.
"""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from .const import finite_float

if TYPE_CHECKING:
    from .inputs import SetpointGrid
    from .payload import MixingValveView

# --- Modes -----------------------------------------------------------------
#
# Four, not three. A "dumb" valve the user sets by hand behaves differently from
# one the integration can read, which behaves differently again from one it can
# command -- and the difference matters, because it decides whether the plan can
# rely on the valve position or merely observe it.
MODE_NONE = "none"
MODE_MANUAL = "manual"
MODE_SMART_READ = "smart_read"
MODE_SMART_WRITE = "smart_write"

MODES: tuple[str, ...] = (
    MODE_NONE,
    MODE_MANUAL,
    MODE_SMART_READ,
    MODE_SMART_WRITE,
)

#: All four modes are selectable. `smart_write` was withheld until its
#: actuation path existed -- a mode that cannot do what its name says is worse
#: than one that is absent -- and now commands the valve's own controller
#: through a configured number/input_number/climate entity: the coordinator
#: writes the recommended target after each optimization cycle.
SELECTABLE_MODES: tuple[str, ...] = (
    MODE_NONE,
    MODE_MANUAL,
    MODE_SMART_READ,
    MODE_SMART_WRITE,
)

#: Modes in which a valve exists at all, and delivery is therefore throttled.
THROTTLING_MODES: frozenset[str] = frozenset(
    {MODE_MANUAL, MODE_SMART_READ, MODE_SMART_WRITE}
)

# --- What kind of set-point `smart_write` commands (#398) -------------------
#
# The same commanded number, aimed at two different kinds of entity. An
# "indoor" set-point is a room-temperature target -- what has always been
# written. A "flow" set-point is a water temperature, unit-correct only after
# `flow_setpoint` below, the same conversion the two-zone model already
# applies to bound a dumb valve's delivery.
WRITE_TARGET_INDOOR = "indoor"
WRITE_TARGET_FLOW = "flow"
WRITE_TARGET_KINDS: tuple[str, ...] = (WRITE_TARGET_INDOOR, WRITE_TARGET_FLOW)


def flow_needs_two_zone(kind: str | None, two_zone: bool) -> bool:
    """A flow target on one zone, which nobody writes: the coordinator's refusal and the model's field alike."""
    return kind == WRITE_TARGET_FLOW and not two_zone

def is_throttling(mode: str | None) -> bool:
    """Whether this mode has a valve that limits delivery."""
    return (mode or MODE_NONE) in THROTTLING_MODES


def buffer_modelled(two_zone: bool, mode: str | None) -> bool:
    """Whether the thermal model advances the buffer tank (two-zone or valved single-zone)."""
    return bool(two_zone) or is_throttling(mode)


def flow_setpoint(
    *,
    target_temp: float,
    outdoor_temp: float,
    heat_loss_coefficient: float,
    emitter_ua: float,
    free_heat_kw: float = 0.0,
) -> float:
    """The flow temperature the valve regulates to, in °C.

    A real mixing valve does not regulate room temperature -- it regulates the
    *flow* temperature, following a weather-compensation curve. The curve here
    is derived rather than configured: the flow temperature that, in steady
    state, holds the house exactly at ``target_temp`` is the target plus the
    house's standing loss, less ``free_heat_kw`` the house gains without the
    emitters, spread over ``emitter_ua``: the conductance from the flow to the
    room, in kW/K, which a caller whose emitters heat the room through a slab
    passes in series with it.

    This is what bounds discharge. The valve mixes return water into the flow,
    so the emitters never see raw tank water while the tank runs above the
    curve -- stored heat leaves the tank at the rate the house actually needs,
    not at the 22-26 kW an open valve would dump. Below the curve the valve
    saturates wide open and delivery follows the tank temperature itself.

    The old model got both halves of this wrong: it computed emitter delivery
    from the raw tank temperature, capped by a controller demand whose
    gap-closing term divided by the step length -- so delivery changed with
    ``time_step_minutes`` and a charged tank drained within a step or two of
    the pump stopping. Every plan then relaxed to the same empty tank, the
    terminal credit had no gradient, and the optimizer correctly concluded
    that storage buys nothing. Delivery is now a pure function of
    temperatures; the effective proportional gain is the emitter UA itself,
    in kW/K, which no step length can distort.
    """
    dt = target_temp - outdoor_temp
    q_hold = heat_loss_coefficient * (dt if dt > 0.0 else 0.0) - free_heat_kw
    return target_temp + (q_hold if q_hold > 0.0 else 0.0) / (emitter_ua if emitter_ua > 1e-6 else 1e-6)


def target_above_comfort(target: float, comfort_ceiling: float) -> bool:
    """Whether a configured valve target sits above the top of the comfort band.

    The target is the ROOM temperature the mixing circuit holds, and 0 means
    "use the ceiling". A value above the ceiling can be deliberate (slab
    charging), so this is a notice and never a refusal; its usual cause is a
    flow temperature typed where a room temperature belongs (pull request
    3529). The solve reads the target unchanged either way.
    """
    return target > comfort_ceiling


def audit_target(notices: Any, hass: Any, params: Any) -> None:
    """Raise or clear the repair for a valve target above the comfort ceiling."""
    target, ceiling = params.mixing_valve_target, params.comfort_ceiling
    high = target_above_comfort(target, ceiling)
    notices.report(hass, "valve_target_above_comfort", (target, ceiling) if high else None,
                   {"target": f"{target:g}", "ceiling": f"{ceiling:g}"} if high else None)


@dataclass(frozen=True)
class TargetRecommendation:
    """A suggested valve target, and why."""

    target: float
    reason: str


def recommend_target(
    *,
    comfort_min: float,
    comfort_max: float,
    price_ratio: float | None = None,
) -> TargetRecommendation:
    """What to set a dumb valve to.

    For most houses the answer is **high**, and the reasoning is worth stating
    because it is not obvious. A high target keeps the valve open until the house
    reaches its comfort ceiling, so the slab charges first -- roughly 15 kWh
    across a 3 K band, stored at room temperature with *no COP penalty at all*.
    Only then does the valve throttle and the tank take the overflow, and tank
    heat is stored hot and therefore costs COP. Slab first, tank second, is the
    cheap order; setting the target low inverts it.

    A narrow comfort band is the case where that reasoning weakens: there is
    little slab to charge, so the tank is doing most of the work either way.

    Note what a high target gives up. The valve was the thing preventing
    overshoot, and at the ceiling it is no longer doing that -- what stands
    between a solver mistake and an overheated house is the optimizer's comfort
    handling, which is a *soft penalty* and prices violations rather than
    refusing them. Hence the recommendation stays at the comfort ceiling and
    never above it.
    """
    band = max(comfort_max - comfort_min, 0.0)
    if band < 1.0:
        return TargetRecommendation(
            target=comfort_max,
            reason=(
                "Your comfort band is too narrow to store much in the building "
                "itself, so the tank does most of the work. The target still "
                "goes to the top of the band."
            ),
        )
    if price_ratio is not None and price_ratio > 0.9:
        return TargetRecommendation(
            target=comfort_max,
            reason=(
                "Prices are nearly flat, so there is little to gain from storing "
                "heat at all. The target is at the top of the band, which costs "
                "nothing and leaves the building free to coast."
            ),
        )
    return TargetRecommendation(
        target=comfort_max,
        reason=(
            "Set to the top of your comfort band. The building charges first, "
            "which is free, and the tank takes only the surplus, which is not. "
            "Note that the valve is then no longer limiting indoor temperature, "
            "so the optimizer's comfort limits are what hold the house down."
        ),
    )


def published_view(params: Any, band: Any, prices: Sequence[Mapping[str, Any]]) -> MixingValveView:
    """The valve mode in force, and what a dumb valve should be set to.

    The price ratio is cheapest over dearest of the currently published
    ``prices``, so the reason can say when storing is not worth much today.
    """
    mode = params.mixing_valve_mode
    if not is_throttling(mode):
        # No keys at all without a valve, so every existing capture of the
        # coordinator's data stays byte-for-byte identical.
        return {}
    totals = [finite_float(entry.get("total"), 0.0) for entry in prices]
    positives = [t for t in totals if t > 0.0]
    ratio = min(positives) / max(positives) if len(positives) >= 2 else None
    rec = recommend_target(comfort_min=band.min_temp, comfort_max=band.max_temp, price_ratio=ratio)
    return {
        "mixing_valve_mode": mode,
        "valve_target_recommendation": {
            "target": rec.target,
            "reason": rec.reason,
            "configured_target": params.mixing_valve_target or None,
            "price_ratio": round(ratio, 3) if ratio is not None else None,
        },
    }


@dataclass
class ValveTarget:
    """The valve target's write record, with the tail of its write (ADR-004).

    ``commanded_c`` is the target last written, degC, ``None`` before any
    write and after a restore handed the valve back; ``problem`` is why the
    last attempt was not written, ``None`` when it was.
    """

    #: A target closer than this to the last write is not written again, K.
    epsilon_k: float
    commanded_c: float | None = None
    problem: str | None = None

    async def command(
        self, target_c: float, arm: Callable[[], Awaitable[bool]],
        send: Callable[[float], Awaitable[str | None]], grid: SetpointGrid | None = None,
    ) -> bool:
        """Dedupe against the last write, arm, send, record; True when a write was attempted.

        On ``grid``, the entity's step and range, before the dedup, so the record is the
        value sent (D16-s1-02); down, as the target caps what the valve delivers.
        Skipped when ``target_c`` moved by less than ``epsilon_k``
        (flash wear on every cycle) or when
        ``arm``, which arms the entity's restore, refuses. ``send`` answers
        ``None`` when written, else why not, kept as ``problem``.
        """
        if grid is not None:
            target_c = grid.bounded(target_c, rounding="down")
        if self.commanded_c is not None and abs(target_c - self.commanded_c) < self.epsilon_k:
            return False
        if not await arm():
            return False
        self.problem = await send(target_c)
        if self.problem is None:
            self.commanded_c = target_c
        return True

    def handed_back(self) -> None:
        """A restore wrote the entity's baseline: no target stands."""
        self.commanded_c = None


def can_schedule_store(params: Any) -> bool:
    """Whether a hold schedule can be written to a real buffer store (#4586)."""
    return bool(
        params.mixing_valve_mode == MODE_SMART_WRITE
        and params.valve_write_configured
        and params.buffer_is_store
    )
