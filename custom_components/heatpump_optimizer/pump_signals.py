"""One cycle's reading of the heat-pump's own signals, resolved to decisions.

The four optional slots added in v5.3.0 — operating mode, defrosting, online
status and fault alarm — are read here, together, once per update cycle, and
turned into the three answers the rest of the integration actually asks:

* what the pump can deliver right now (:attr:`PumpSignals.mode`),
* whether the learners must stand down (:attr:`PumpSignals.freeze_reason`),
* whether this interval contains a defrost (:attr:`PumpSignals.defrosting`).

Keeping the resolution in one module rather than spread across the coordinator
is what makes the rules below checkable at a glance, because they are subtle
and their failure modes are silent.

The two rules
-------------

**A value acts. Its absence never does.** Every one of the four slots is
optional and most installs will have none of them. An unconfigured slot, a
word the mode table does not recognise, or a reading past its horizon resolves
to *no evidence* — full capability, no freeze, no defrost. One exception: an
unreadable mode entity (unavailable, missing, stale, or not configured) keeps
its last good capability with ``mode_observed=True`` while its age is unknown
or within :data:`const.MODE_LAST_GOOD_MAX_AGE_MINUTES` (180 min). Otherwise,
only a present, fresh and legible reading changes anything.

**Staleness demotes a signal to silence — it never promotes it to bad news.**
This is the rule that is easy to get wrong, and getting it wrong would break
the very installs this release is for. The reference integration runs in three
modes: LAN polling, cloud polling every three minutes, and MQTT push. Under
MQTT push it sets ``update_interval = None`` and writes entity state *only
when a datapoint changes* — so a healthy pump idling overnight can leave every
one of these four entities untouched for hours. Reading "the online flag has
not been written for 40 minutes" as "the pump is gone" would freeze the
learners of every MQTT user, every night. It is not evidence of anything.

That leaves the horizons in :data:`const.INPUT_MAX_AGE_MINUTES` doing the job
they are actually for: bounding how long a *value* may keep acting. A "cooling"
mode read six hours ago must not still be freezing the learners, and a defrost
flag that latched on yesterday must not still be excluding COP samples. The
horizon expires the evidence; it never manufactures any.

Three more slots, and why they are not a fourth freeze reason
-------------------------------------------------------------

#1067 adds the pump's own electric heat -- a space backup heater, a hot-water
tank booster -- and its night (silent) mode, resolved in
:func:`read_electric_heat` into :class:`PumpElectricHeat`. They obey the two
rules above unchanged. What they deliberately do NOT do is set a freeze
reason: that is plant-wide, and a backup heater runs for hours in exactly the
cold snaps that carry the most heat-loss information. The heat is real heat
into the house; only the electrical attribution is wrong, which is the
immersion latch's contract rather than a freeze's.

What closes the cloud gap
-------------------------

The hazard this release exists for is specific. In cloud mode, Tuya may
answer 200/success with stale property timestamps. That coordinator sets
``is_online = False`` and **returns the stale data anyway**. Unlike the
HTTP-error branches either side of it, it does not raise ``UpdateFailed``.
Its online binary sensor hardcodes ``available`` to ``True``. So every pump
entity stays available, Home Assistant bumps ``last_reported`` on each write,
and a pump that has physically dropped off the network looks perfectly fresh
to :class:`~.inputs.InputReader` — which prefers ``last_reported``,
deliberately. Neither ``unavailable`` nor ``stale`` fires.

Nothing about *freshness* can see that. What closes it is the online signal's
**value**: the same poll that returns stale data writes ``off``. In LAN mode
the offline paths do raise ``UpdateFailed``, entities go unavailable, and
v5.1.3's rule already freezes the learners — so the value-based freeze here is
additive there, not a second mechanism fighting the first.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from . import pump_mode
from .heat_energy import observed_duty as observed_duty_of
from .inputs import is_flag_domain, parse_bool
from .const import (
    CONF_EXTERNAL_HEAT_ENTITY,
    CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_HEAT_PUMP_DEFROST_ENTITY,
    CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY,
    CONF_HEAT_PUMP_DUTY_ENTITY,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    CONF_HEAT_PUMP_MODE_ENTITY,
    CONF_HEAT_PUMP_ONLINE_ENTITY,
    MODE_LAST_GOOD_MAX_AGE_MINUTES,
)
from .entry_config import EntryConfig
from .learning_freeze import REASON_COOLING, REASON_OFFLINE, REASON_DEFROSTING, REASON_EXTERNAL_HEAT, Stood
from .payload import (
    LINE_BACKUP_HEATER,
    LINE_DHW_BOOSTER,
    LINE_IMMERSION,
    ElectricHeatSignals,
    HeatPumpSignals,
)
from .pump_mode import FULL_CAPABILITY, ModeCapability

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry

_LOGGER = logging.getLogger(__name__)

#: Freeze reasons this module can return, in the order they are tested.
#: Reported through ``_learning_frozen`` and published in the diagnostics, so
#: a starved learner names its cause instead of just going quiet.
FREEZE_OFFLINE = REASON_OFFLINE
FREEZE_FAULT = "pump_fault"
FREEZE_COOLING = REASON_COOLING
FREEZE_REASONS = (FREEZE_OFFLINE, FREEZE_FAULT, FREEZE_COOLING)

#: Where :attr:`PumpSignals.mode` came from. ``absent`` covers both "no entity
#: configured" and "configured but never yet readable, with no last good
#: value"; the two are indistinguishable in their effect and reporting them
#: separately would suggest a difference that does not exist.
MODE_SOURCE_LIVE = "live"
MODE_SOURCE_LAST_GOOD = "last_good"
MODE_SOURCE_ABSENT = "absent"
#: The entity is readable and fresh, and reported a word the table does not
#: recognise. Distinct from ``absent`` so the diagnostics can say "your mode
#: entity works, we just do not know what it is telling us" — the one case a
#: user can actually act on, by picking a different entity.
MODE_SOURCE_UNKNOWN = "unrecognised"
#: The last recognised mode has outlived :data:`MODE_LAST_GOOD_MAX_AGE_MINUTES`
#: and stopped counting as evidence. Reported distinctly because "your mode
#: entity has gone quiet and we have stopped acting on what it last said" is a
#: different thing to tell a user from "you never configured one".
MODE_SOURCE_EXPIRED = "expired"

#: Read problems that mean "the sensor stopped telling us", as opposed to
#: "the sensor told us something we do not understand". Only these fall back
#: to the last good mode: the pump did not change mode because its sensor
#: went quiet, so continuing to believe the last reading is right.
#:
#: ``unknown_value`` is deliberately NOT here, and that is the whole point.
#: An unrecognised word is a *live* reading. ``pump_mode``'s contract is
#: explicit: "Unknown means full capability, never suppress everything".
#: Wrongly believing the pump is incapable suppresses a channel on the strength
#: of a word nobody recognised. Routing it to ``last_good`` instead latched
#: that suppression permanently with no recovery path: a status sensor that says
#: ``Heating`` once and then ``idle`` forever would hold hot water blocked for
#: the life of the install.
_UNREADABLE_PROBLEMS = frozenset(
    {"unavailable", "missing_entity", "stale", "not_configured"}
)


@dataclass(frozen=True)
class PumpElectricHeat:
    """What the pump's own electric heat and its night mode say this cycle.

    Three optional flags, read under the same two rules as the rest of this
    module: a value acts and its absence never does. ``None`` means "no
    evidence" (what an unconfigured install gets for all three). Staleness
    demotes a reading to ``None`` rather than assuming "the heater is on".

    Why these are NOT a :attr:`PumpSignals.freeze_reason`. A freeze reason is
    plant-wide -- ``_learning_frozen`` gates every learner, the house
    heat-loss learner included -- and a backup heater runs for hours in
    exactly the cold snaps that carry the most heat-loss information. The
    heat it delivers is real heat into the house; only the electrical
    attribution is wrong, and that is the immersion latch's contract, not a
    freeze's. So these flags extend that latch's reach and nothing else.
    """

    #: The space-heating circuit's resistive element (Tuya dp 15 on the pump
    #: this was built against). ``None`` when there is no evidence.
    backup_heater: bool | None = None
    #: The hot-water tank's resistive element (dp 7).
    dhw_booster: bool | None = None
    #: Night/silent mode: the unit is running at a reduced compressor
    #: frequency (dp 110), so what it draws is not what it would draw
    #: unconstrained.
    capacity_limited: bool | None = None
    #: True on the cycle :attr:`dhw_booster` went from a legible False to
    #: True. A rising edge, not a level: a booster left on all day books one
    #: event, which is what the meter-driven detector does per latch.
    dhw_booster_started: bool = False

    @property
    def resistive_heat(self) -> bool:
        """Whether either element is putting resistive kilowatts on the meter.

        True only on evidence: two ``None`` flags are False, which is the
        pre-existing behaviour of every install that configures neither slot.
        """
        return self.backup_heater is True or self.dhw_booster is True

    @property
    def compressor_draw_distorted(self) -> bool:
        """Whether this interval's draw misdescribes the compressor.

        True on resistive heat (another appliance's kilowatts on the meter)
        and on night mode. There the compressor is held below its normal speed,
        so efficiency and capacity reflect the cap rather than the machine. Both
        learners that read the meter AS a compressor measurement (the COP
        scale with everything hanging off its tail, and the kW-per-Hz map)
        consult this one property, so the two can never drift apart.

        Note what it is NOT for: energy and cost accounting, where a capped
        compressor still drew exactly what the meter says.
        """
        return self.resistive_heat or self.capacity_limited is True

    def split_draw(self, actual_kw: float, asked_kw: float) -> tuple[float, float] | None:
        """``(compressor, space element)`` kW of a metered draw, or ``None`` (D17-s1-02).

        With an element on, the draw over the plan's ask is the element's.
        The backup heater's reaches the rooms; the booster's goes into the
        tank and is no space heat. Both at once cannot be apportioned.
        """
        if not self.resistive_heat:
            return actual_kw, 0.0
        if self.backup_heater is True and self.dhw_booster is True:
            return None
        compressor_kw = min(actual_kw, asked_kw)
        return compressor_kw, actual_kw - compressor_kw if self.backup_heater is True else 0.0

    def as_dict(self) -> ElectricHeatSignals:
        """The diagnostics view, so a user can see what was read."""
        return {
            "backup_heater": self.backup_heater,
            "dhw_booster": self.dhw_booster,
            "capacity_limited": self.capacity_limited,
            "dhw_booster_started": self.dhw_booster_started,
            "resistive_heat": self.resistive_heat,
            "compressor_draw_distorted": self.compressor_draw_distorted,
        }


def resistive_carve_out(
    heat: PumpElectricHeat,
    *,
    latched: bool,
    immersion_element: bool,
    actual_kw: float | None,
    threshold_kw: float,
    hours: float,
) -> tuple[str, float] | None:
    """``(ledger line, kWh)`` of one interval's resistive draw, or ``None``.

    The one place the line is chosen, so its three conditions cannot drift
    apart:

    * the immersion LATCH holds -- the meter's evidence that something beyond
      the compressor's nameplate is running;
    * the draw is over the threshold that tripped that latch
      (``nameplate x IMMERSION_FACTOR``), never over the plan's ask. The plan
      reads a pump's own compressor low (1.28x on the install this was found
      on), so the excess over the ask is mostly ordinary compressor draw.
      Carving it out booked running heat as resistive for every interval of
      the latch (#2729);
    * the SOURCE is known -- the pump heater flag that is on, else an install
      that has declared an immersion element. Neither, or both heater flags
      on at once (the kilowatts cannot be apportioned), refuses the line.

    ``None`` and ``False`` are different pieces of evidence but reach the same
    answer here: a configured heater reading ``False`` while the meter tops
    the threshold is the compressor over its configured nameplate, not either
    element.
    """
    if not latched or hours <= 0.0 or threshold_kw <= 0.0:
        return None
    if actual_kw is None or actual_kw <= threshold_kw:
        return None
    if heat.dhw_booster is True:
        if heat.backup_heater is True:
            return None
        line = LINE_DHW_BOOSTER
    elif heat.backup_heater is True:
        line = LINE_BACKUP_HEATER
    elif immersion_element:
        line = LINE_IMMERSION
    else:
        return None
    return line, (actual_kw - threshold_kw) * hours


@dataclass(frozen=True)
class PumpSignals:
    """What the pump's slots say this cycle, already resolved to decisions.

    The four v5.3.0 signals are fields here; the three #1067 electric-heat
    slots are grouped on :attr:`electric_heat` rather than flattened, so the
    rules that apply to them can be read in one place.
    """

    #: What the pump can deliver. Never ``None``: an absent or unusable mode
    #: resolves to :data:`pump_mode.FULL_CAPABILITY`, which fails safe toward
    #: "plan normally".
    mode: ModeCapability = FULL_CAPABILITY
    #: Whether :attr:`mode` rests on evidence at all — a mode entity that is
    #: configured, fresh and reporting a word the table recognises, or the
    #: last such reading. False means "we are assuming, not observing", and
    #: every correction in the coordinator that *changes* a measurement is
    #: gated on this rather than on the capability flags, so an install
    #: without a mode entity is bit-identical to v5.1.5.
    mode_observed: bool = False
    #: :data:`MODE_SOURCE_LIVE`, :data:`MODE_SOURCE_LAST_GOOD`,
    #: :data:`MODE_SOURCE_ABSENT`, :data:`MODE_SOURCE_UNKNOWN` or
    #: :data:`MODE_SOURCE_EXPIRED`. Used in diagnostics and by the coordinator
    #: to cache last-good mode (live) and manage the unreadable issue (expired).
    mode_source: str = MODE_SOURCE_ABSENT
    #: Whether :attr:`mode` is one the pump-duty arbiter wrote itself
    #: (``pump_arbiter.own``). An owned mode is a step decision, not a pump
    #: limit, so it blocks nothing. Read as a block, a hot-water-only step
    #: would zero space heat for the whole next horizon, and nothing would
    #: write the combined mode back. Capability and learners still read it.
    mode_owned: bool = False
    #: The raw state string the mode came from, for the diagnostics. The
    #: reference integration publishes the select's *label* ("Heating + DHW"),
    #: not the device enum, so seeing the literal word matters when a mode is
    #: not being recognised.
    mode_text: str | None = None
    #: The live mode state's ``last_changed``: when the pump entered it, which
    #: ``heat_energy.ModeDwell`` splits an interval at. ``None`` off a live read.
    mode_changed_at: datetime | None = None
    #: ``True``/``False`` when the flag was readable this cycle, ``None`` when
    #: there is no evidence either way.
    defrosting: bool | None = None
    online: bool | None = None
    fault: bool | None = None
    #: The duty the actual-duty role reports under way (:func:`read_duty`),
    #: and when the role entered it; ``None`` is no reading.
    duty: str | None = None
    duty_since: datetime | None = None
    #: What the pump's own electric heat and its night mode say. A field
    #: with a default factory, so an unconfigured install gets all-``None``
    #: and :attr:`PumpElectricHeat.resistive_heat` reads False.
    electric_heat: PumpElectricHeat = field(default_factory=PumpElectricHeat)
    #: Why the learners must stand down, or ``None``. Plant-wide: it does not
    #: name a configuration key, because it is not about one sensor being
    #: unreadable — it is about the machine being in a state where every
    #: thermal measurement it produces is misleading.
    freeze_reason: str | None = None

    @property
    def mode_live(self) -> bool:
        """Whether this cycle's mode was read live (not a last-good fallback or absent)."""
        return self.mode_source == MODE_SOURCE_LIVE

    @property
    def space_heat(self) -> bool:
        """Whether :attr:`mode` has space-heating capability (for planning, read :attr:`space_blocked`)."""
        return self.mode.space_heat

    @property
    def space_blocked(self) -> bool:
        """Whether the plan must not promise space heat.

        Gated on ``mode_observed`` as well as on the capability so that the
        unknown-mode fallback can never suppress: ``FULL_CAPABILITY`` already
        says the pump can do everything, and this is the belt to that braces.
        """
        return self.mode_observed and not self.mode_owned and not self.mode.space_heat

    @property
    def dhw_blocked(self) -> bool:
        """Whether the plan must not promise hot water."""
        return self.mode_observed and not self.mode_owned and not self.mode.dhw

    @property
    def makes_no_dhw(self) -> bool:
        """Whether the pump's live mode makes no hot water, whoever wrote it.

        ``dhw_blocked`` stays the planner's limit, which an owned mode is not.
        """
        return self.mode_observed and not self.mode.dhw

    def as_dict(self) -> HeatPumpSignals:
        """The diagnostics view."""
        return {
            "mode": self.mode.label,
            "mode_key": self.mode.key,
            "mode_state": self.mode_text,
            "mode_source": self.mode_source,
            "space_heat_available": self.mode.space_heat,
            "dhw_available": self.mode.dhw,
            "cooling": self.mode.cooling,
            "concurrent_duties": self.mode.concurrent,
            "space_blocked": self.space_blocked,
            "dhw_blocked": self.dhw_blocked,
            "defrosting": self.defrosting,
            "online": self.online,
            "fault": self.fault,
            "freeze_reason": self.freeze_reason,
            **self.electric_heat.as_dict(),
            # Only a reading shows: an install without the role reads as before.
            **({"duty": self.duty, "duty_since": self.duty_since.isoformat() if self.duty_since else None}
               if self.duty is not None else {}),
        }


def with_dhw_under_way(state: Any, signals: PumpSignals, running: bool, action: Any,
                       duty: str | None = None) -> Any:
    """``state`` with ``dhw_charge_under_way`` set: whether a hot-water charge runs now.

    The compressor runs (``running``, ``duty_switch.running_now``) and the
    observed mode serves hot water: hot water only, or a combined mode while
    the executing step (``action``) plans hot water. A combined mode is what
    the arbiter writes for a hot-water duty on a select with no hot-water
    only option. With no mode observed a running compressor keeps the first
    step's charge as before. ``running`` is ``duty_switch.solve_fields``'s
    newest reading. A pump heating, or stopped, has no charge under way.

    An observed ``duty`` (:func:`observed_duty`) decides alone (#3529): a
    restart's charge runs before any plan step plans one. A defrost, or no
    reading, leaves the inference above.
    """
    if duty in ("dhw", "space", "idle"):
        return replace(state, dhw_charge_under_way=duty == "dhw")
    mode = signals.mode
    dhw = mode.dhw and (not mode.space_heat or float(action.get("dhw_power", 0.0)) > 0.0)
    return replace(state, dhw_charge_under_way=running and (not signals.mode_observed or dhw))


def observed_duty(duty: str | None, since: datetime | None, dhw_enabled: bool) -> tuple[str, datetime | None] | None:
    """The actual-duty role's duty and start (:func:`read_duty`) as the minimum legs and the charge flag take them.

    ``None`` with no reading, and where the install plans no hot water
    (``dhw_enabled`` False). Note that ``pump_arbiter`` still switches a
    space-only step to ``both`` while :func:`own_charge` sees a pump-run
    hot-water charge.
    """
    return (duty, since) if dhw_enabled and duty is not None else None


def own_charge(reader: Any, dhw_enabled: bool) -> bool:
    """Whether the pump runs a hot-water charge of its own on an install that plans none (#4243).

    ``dhw_enabled`` False, and only then the actual-duty role read
    (:func:`read_duty`) through ``reader``: ``dhw``, a charge the integration
    never asked for.
    """
    return dhw_enabled is False and read_duty(reader)[0] == "dhw"


def read_duty(reader: Any) -> tuple[str | None, datetime | None]:
    """The actual-duty role's duty (:func:`pump_mode.served_duty`) and its state's ``last_changed``.

    Unmapped, unreadable, stale, or a word the vocabulary does not hold
    (visible in the input health as ``unknown_value``) is ``(None, None)``.
    """
    reading = reader.read_state(CONF_HEAT_PUMP_DUTY_ENTITY, valid=lambda raw: pump_mode.served_duty(raw) is not None)
    if not (reading.ok and reading.text):
        return None, None
    state = reader.hass.states.get(reading.entity_id)
    return pump_mode.served_duty(reading.text), getattr(state, "last_changed", None)


def read_electric_heat(
    reader: Any, previous: PumpSignals | None = None
) -> PumpElectricHeat:
    """Read the three electric-heat slots and resolve the rising edge.

    Kept out of :func:`read` because ``read`` carries the mode decision tree
    and ``functions_cc_over_25`` has zero headroom. Putting this branching in
    its own helper lets it grow without pricing the mode ladder.

    Each flag is read with :meth:`~.inputs.InputReader.read_bool`, exactly as
    the four v5.3.0 signals are, so an unconfigured, unavailable or stale
    slot lands in this cycle's :class:`~.inputs.InputHealth` with its entity
    id and problem and resolves to ``None``. ``None`` acts on nothing.

    ``previous`` is last cycle's :class:`PumpSignals`, which is all the
    rising edge needs: the edge fires when the booster reads True now and
    read a legible False last cycle. ``None`` last cycle (unconfigured, restart,
    unreadable or stale) is not a falling edge and cannot manufacture a rising
    one. A booster already on before Home Assistant started books nothing,
    matching the meter-driven detector until two samples agree.
    """
    backup_reading = reader.read_bool(CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY)
    booster_reading = reader.read_bool(CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY)
    limited_reading = reader.read_bool(CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY)

    backup = backup_reading.flag if backup_reading.ok else None
    booster = booster_reading.flag if booster_reading.ok else None
    limited = limited_reading.flag if limited_reading.ok else None

    was = previous.electric_heat.dhw_booster if previous is not None else None
    started = booster is True and was is False
    if started:
        _LOGGER.debug(
            "DHW tank booster started (%s); booking one immersion event",
            booster_reading.entity_id,
        )
    return PumpElectricHeat(
        backup_heater=backup,
        dhw_booster=booster,
        capacity_limited=limited,
        dhw_booster_started=started,
    )


def read(
    reader: Any,
    *,
    last_good: ModeCapability | None = None,
    last_good_age_minutes: float | None = None,
    previous: PumpSignals | None = None,
) -> PumpSignals:
    """Read every pump slot through ``reader`` and resolve them.

    ``reader`` is the cycle's :class:`~.inputs.InputReader`, so every slot
    lands in :class:`~.inputs.InputHealth` and diagnostics with its entity id
    and problem. An unreadable mode entity stays *visible*; it just does not
    act. The three electric-heat slots go through :func:`read_electric_heat`;
    the rest resolve below.

    ``last_good`` is the last recognised mode, if one has ever been seen. An
    unreadable configured mode entity falls back to it rather than full
    capability, because a quiet sensor does not mean the pump changed mode.
    Quietly re-enabling a channel the pump cannot serve would break this
    feature's promise. Only when nothing was ever seen does it fall back to
    full capability.

    **That fallback is bounded, and the bound is what makes the horizon
    real.** ``last_good_age_minutes`` is how long ago that mode was actually
    read. Past :data:`~.const.MODE_LAST_GOOD_MAX_AGE_MINUTES` it stops being
    evidence and the mode resolves to full capability. Without the bound, the
    fallback silently undid the freshness guard: an unreadable reading kept
    ``mode_observed`` true forever. A mode entity that died while cooling then
    left space heating suppressed and learners frozen with no user recovery
    path. ``None`` means "not known", which is treated as unbounded for callers
    that do not track it. A negative age (the read is stamped ahead of the
    clock) is unknowable, so expired.

    ``previous`` is last cycle's result, and only the electric-heat rising
    edge uses it -- see :func:`read_electric_heat`. Keyword-only and
    defaulting to ``None`` so every existing caller and every test fixture
    keeps its current meaning: no previous cycle, so no edge.
    """
    # An entity that declares its own state among its options -- a select, or
    # an input_select somebody built to list the pump's modes -- can be taken
    # at face value. A plain sensor cannot: see ``pump_mode._STATUS_AMBIGUOUS``.
    mode_entity = EntryConfig.from_mapping(reader.config).heat_pump_mode_entity
    mode_state = reader.hass.states.get(mode_entity) if mode_entity else None
    mode_validator = pump_mode.validator_for(mode_state)
    strict = mode_validator is not pump_mode.is_known
    mode_reading = reader.read_state(
        CONF_HEAT_PUMP_MODE_ENTITY, valid=mode_validator
    )
    if mode_reading.ok and mode_reading.text:
        capability = pump_mode.capability(mode_reading.text, strict=strict)
        source = MODE_SOURCE_LIVE
        observed = True
    elif mode_reading.problem == "unknown_value":
        # Live, fresh and unrecognised. Full capability, never last_good:
        # see ``_UNREADABLE_PROBLEMS``.
        capability = FULL_CAPABILITY
        source = MODE_SOURCE_UNKNOWN
        observed = False
        _LOGGER.debug(
            "Heat pump mode entity %s reports %r, which names no mode this "
            "release recognises; assuming full capability",
            mode_reading.entity_id,
            mode_reading.text,
        )
    elif (
        last_good is not None
        and mode_reading.entity_id
        and mode_reading.problem in _UNREADABLE_PROBLEMS
        and (
            last_good_age_minutes is None
            or 0.0 <= last_good_age_minutes <= MODE_LAST_GOOD_MAX_AGE_MINUTES
        )
    ):
        capability = last_good
        source = MODE_SOURCE_LAST_GOOD
        observed = True
    elif (
        last_good is not None
        and mode_reading.entity_id
        and mode_reading.problem in _UNREADABLE_PROBLEMS
    ):
        # Read, once, but too long ago to still be describing the pump.
        capability = FULL_CAPABILITY
        source = MODE_SOURCE_EXPIRED
        observed = False
        _LOGGER.debug(
            "Heat pump mode entity %s has been unreadable for %.0f min "
            "(limit %.0f); the mode it last reported has stopped acting",
            mode_reading.entity_id,
            last_good_age_minutes if last_good_age_minutes is not None else -1.0,
            MODE_LAST_GOOD_MAX_AGE_MINUTES,
        )
    else:
        capability = FULL_CAPABILITY
        source = MODE_SOURCE_ABSENT
        observed = False

    defrost_reading = reader.read_bool(CONF_HEAT_PUMP_DEFROST_ENTITY)
    online_reading = reader.read_bool(CONF_HEAT_PUMP_ONLINE_ENTITY)
    fault_reading = reader.read_bool(CONF_HEAT_PUMP_FAULT_ENTITY)

    defrosting = defrost_reading.flag if defrost_reading.ok else None
    online = online_reading.flag if online_reading.ok else None
    fault = fault_reading.flag if fault_reading.ok else None

    # Ordered by what explains the most. A pump that is not reachable makes
    # every other reading about it doubtful, so it is named first; a fault
    # likewise explains an odd mode. Only one reason is reported because
    # ``_learning_frozen`` returns one, and the first is the root cause.
    freeze: str | None = None
    if online is False:
        freeze = FREEZE_OFFLINE
    elif fault is True:
        freeze = FREEZE_FAULT
    elif observed and capability.cooling:
        # The whole thermal model assumes heating. An interval that drew power
        # while the house got *colder* is sign-inverted, not a noisy heating
        # sample. Heat-loss learning would read the fall as huge heat loss, and
        # COP learning would pair electricity with negative output. Both
        # persist what they conclude.
        freeze = FREEZE_COOLING

    duty, duty_since = read_duty(reader)
    signals = PumpSignals(
        electric_heat=read_electric_heat(reader, previous),
        duty=duty,
        duty_since=duty_since,
        mode=capability,
        mode_observed=observed,
        mode_source=source,
        mode_text=mode_reading.text,
        mode_changed_at=getattr(mode_state, "last_changed", None) if source == MODE_SOURCE_LIVE else None,
        defrosting=defrosting,
        online=online,
        fault=fault,
        freeze_reason=freeze,
    )
    if freeze is not None:
        _LOGGER.debug(
            "Heat pump signals freeze learning: %s (mode %s from %s, "
            "online=%s, fault=%s)",
            freeze,
            capability.label,
            source,
            online,
            fault,
        )
    return signals


def standing_now(signals: PumpSignals, external_heat: bool) -> tuple[str, ...]:
    """The plant states this cycle's read found standing, for ``learning_freeze.Stood``."""
    found = ((signals.freeze_reason, True), (REASON_EXTERNAL_HEAT, external_heat), (REASON_DEFROSTING, signals.defrosting))
    return tuple(why for why, stands in found if why and stands)


def _flag_of(entity: str, state: Any) -> bool | None:
    """``state`` as a flag by the cycle's own rule (``InputReader.read_bool``): a status sensor's "heating" is none."""
    return parse_bool(getattr(state, "state", None), strict=not is_flag_domain(entity))


def _mode_of(state: Any) -> ModeCapability | None:
    """The mode ``state`` names by the cycle's own rule (:func:`read`), or ``None``."""
    valid, raw = pump_mode.validator_for(state), getattr(state, "state", None)
    return pump_mode.capability(raw, strict=valid is not pump_mode.is_known) if valid(raw) else None


def _stood_since(state: Any) -> datetime | None:
    """Since when ``state`` stands, or stood, or ``None`` where it does not say."""
    return getattr(state, "last_changed", None)


def _duty_of(key: str, state: Any) -> str | None:
    """The duty ``state`` names: by the duty role's word, or the mode's key."""
    if key == CONF_HEAT_PUMP_DUTY_ENTITY:
        return observed_duty_of(None, False, pump_mode.served_duty(getattr(state, "state", None)))
    return None if (mode := _mode_of(state)) is None else observed_duty_of(mode.key, True)


def _left(key: str, entity: str, data: Any, detecting: Any) -> str | None:
    """The plant state a change's ``data`` ends, or ``None``; a stove's only while ``detecting``."""
    was, now = (standing(key, entity, data.get(state)) for state in ("old_state", "new_state"))
    return None if was == now or was == REASON_EXTERNAL_HEAT and not detecting() else was


def standing(key: str, entity: str, state: Any) -> str | None:
    """The plant state the slot ``key``'s ``state`` names as standing, in the freeze's words, or ``None``."""
    if key == CONF_HEAT_PUMP_MODE_ENTITY:
        return FREEZE_COOLING if (mode := _mode_of(state)) is not None and mode.cooling else None
    if key == CONF_HEAT_PUMP_DUTY_ENTITY:
        return None
    if key == CONF_EXTERNAL_HEAT_ENTITY and not is_flag_domain(entity):
        return None  # a flue probe or a stove's own words: the detector's reading
    flag = _flag_of(entity, state)
    if key == CONF_HEAT_PUMP_ONLINE_ENTITY:
        return FREEZE_OFFLINE if flag is False else None
    return _STANDING_FLAGS[key] if flag else None


_STANDING_FLAGS = {
    CONF_HEAT_PUMP_DEFROST_ENTITY: REASON_DEFROSTING,
    CONF_HEAT_PUMP_FAULT_ENTITY: FREEZE_FAULT,
    CONF_EXTERNAL_HEAT_ENTITY: REASON_EXTERNAL_HEAT,
}
#: Who names the pump's duty, the first that is configured.
_DUTY_SLOTS = (CONF_HEAT_PUMP_DUTY_ENTITY, CONF_HEAT_PUMP_MODE_ENTITY)
_PLANT_SLOTS = (*_DUTY_SLOTS, CONF_HEAT_PUMP_ONLINE_ENTITY, *_STANDING_FLAGS)
_PLANT_UNSUBS: WeakKeyDictionary[Any, Any] = WeakKeyDictionary()


def watch_plant(
    entry: HeatPumpOptimizerConfigEntry, stood: Stood, hass: Any, config: Any, track: Any, now: Any,
    defrost: Any, detecting: Any, duty: Any,
) -> None:
    """Hear the changes of the slots that freeze a learner or name the pump's duty, when any is configured.

    The per-cycle read supplies a signal's *level*: Home Assistant fires no
    event when a value is rewritten unchanged. These events supply what came
    and went between two reads, a defrost's minutes inside an interval of
    thirty above all. Each change that ends a state marks how long it stood
    (``learning_freeze.Stood``); a defrost's also feeds the duty window
    (``defrost``, ``DefrostWindow.observe``), and every word of the slot that
    names the pump's duty goes to ``duty`` (``ModeDwell.hear``):
    a rest, a defrost or a charge between two reads is then seen, and no gap.
    ``detecting``: whether the household lets the stove's flag count. Not
    freshness-guarded: a change that has just arrived is current.
    """
    slots = [(key, entity) for key in _PLANT_SLOTS if (entity := config.get(key))]
    names_duty = next((key for key, _ in slots if key in _DUTY_SLOTS), None)
    if not slots or entry in _PLANT_UNSUBS:
        return

    def _on_event(event: Any) -> None:
        data, at = event.data, now()
        for key, entity in (slot for slot in slots if slot[1] == data.get("entity_id")):
            if key == names_duty:
                duty(at, _duty_of(key, new := data.get("new_state")), _stood_since(new) or at)
            if (why := _left(key, entity, data, detecting)) is not None:
                stood.saw(why, _stood_since(data.get("old_state")), at)
            if key == CONF_HEAT_PUMP_DEFROST_ENTITY:
                defrost(at, _flag_of(entity, data.get("new_state")))

    _PLANT_UNSUBS[entry] = track(hass, sorted({entity for _, entity in slots}), _on_event)


def detach_plant(entry: HeatPumpOptimizerConfigEntry) -> None:
    """Drop the plant listener for ``entry``; idempotent."""
    if (unsub := _PLANT_UNSUBS.pop(entry, None)) is not None:
        unsub()


_BOOSTER_UNSUBS: WeakKeyDictionary[Any, list[Any]] = WeakKeyDictionary()


def record_immersion(events: list[str], now: datetime) -> None:
    """Append one immersion/booster rescue timestamp, keeping the last 20 (#4434)."""
    events.append(now.isoformat())
    del events[:-20]


def booster_rising_edge(old_raw: Any, new_raw: Any) -> bool:
    """Whether a booster state-change event is a legible False -> True rising edge (#4434)."""
    return parse_bool(old_raw) is False and parse_bool(new_raw) is True


def watch_booster(
    entry: HeatPumpOptimizerConfigEntry, hass: Any, entity_id: str | None, track: Any, now: Any, record: Any,
) -> None:
    """Subscribe to booster state changes via ``track`` so short runs book rescues (#4434)."""
    if not entity_id or entry in _BOOSTER_UNSUBS:
        return
    slot: list[Any] = [None, False]  # [unsub, booked_by_listener]

    def _on_event(event: Any) -> None:
        data = getattr(event, "data", {})
        old_raw = getattr(data.get("old_state"), "state", None)
        new_raw = getattr(data.get("new_state"), "state", None)
        if booster_rising_edge(old_raw, new_raw):
            slot[1] = True
            record(now())
        elif parse_bool(new_raw) is False:
            slot[1] = False

    slot[0] = track(hass, [entity_id], _on_event)
    _BOOSTER_UNSUBS[entry] = slot


def detach_booster(entry: HeatPumpOptimizerConfigEntry) -> None:
    """Drop the booster state-change listener for ``entry``; idempotent (#4434)."""
    slot = _BOOSTER_UNSUBS.pop(entry, None)
    if slot is not None and slot[0] is not None:
        slot[0]()


def claim_cycle_booster_edge(entry: HeatPumpOptimizerConfigEntry, dhw_booster: bool | None, started: bool) -> bool:
    """Whether the cycle's rising edge still needs booking (not already booked by listener) (#4434)."""
    slot = _BOOSTER_UNSUBS.get(entry)
    if slot is None:
        return started
    if dhw_booster is False:
        slot[1] = False
    return started and not slot[1]
