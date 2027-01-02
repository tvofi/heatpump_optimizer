"""What the heat pump's operating mode says it can currently deliver.

One table, five modes, two questions: can this unit heat the house right now,
and can it make hot water right now. Everything downstream — slot suppression
in the planner, the comfort floors the plan is allowed to promise, and a
future path that *writes* the mode — reads its answer from here. So there is
exactly one place where "DHW means no space heating" is written down.

**Written by ``pump_arbiter``, per plan step, when opted in, and by
``supply_hold.return_heating``**, which returns a cooling mode to heating on
an install declared to have no cooling circuit. Both resolve ``key`` (the
device's enum) to what the ``select`` offers through :func:`option_for`, so
the vocabulary is encoded once. A mode the arbiter wrote is marked owned on
the signals and blocks nothing (``PumpSignals.mode_owned``); anything else
writing the mode, the return included, is read as a person's.

**The state is the label, not the enum.** This matters and is easy to get
wrong. The reference integration builds its ``select`` from a mapping of
device enum value to human label — ``{"HEATDHW": "Heating + DHW", ...}`` —
sets ``_attr_options`` to the *labels*, and returns a label from
``current_option``. So the Home Assistant state of the mode entity reads
``Heating + DHW``, never ``HEATDHW``. A vocabulary that matched only the
device enum would recognise nothing at all on a real install, and — because
an unrecognised mode falls back to full capability — would silently do
nothing forever rather than fail loudly. Both spellings are accepted, plus
the obvious near-misses, and matching is on an alphanumeric-only fold so
punctuation, case and spacing cannot break it.

**Two duties at once.** ``HEATDHW`` and ``COOLDHW`` are not "either/or"
modes: the unit runs both duties concurrently. That contradicts the comment
in ``_commanded_power`` that "the compressor serves them one at a time",
which is true of the single-duty modes and of most single-circuit units, and
false for this hardware in these two modes. It is recorded here as
``concurrent`` so that a future mode-writing path, or any capacity reasoning
that needs it, inherits the correct premise rather than the convenient one.

**Unknown means full capability, never "suppress everything".** An
unrecognised word, a pump from a different vendor, a mode this table has not
learned yet: all of them fall back to "this pump can do everything". The
asymmetry is deliberate. Wrongly believing the pump is capable costs a plan
that over-promises for one interval; wrongly believing it is incapable
suppresses heating on the strength of a word nobody recognised, which in
January is a cold house.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from .write_door import send_command

#: The device's own enum values (Tuya DP 2 on the reference unit).
MODE_COOL = "cool"
MODE_HEAT = "heat"
MODE_DHW = "DHW"
MODE_COOL_DHW = "COOLDHW"
MODE_HEAT_DHW = "HEATDHW"


def _fold(raw: object) -> str:
    """Lowercase, alphanumerics only — the form aliases are matched in."""
    return re.sub(r"[^a-z0-9]+", "", str(raw).strip().lower())


@dataclass(frozen=True)
class ModeCapability:
    """What one operating mode allows the pump to do."""

    #: The device's enum value, or ``None`` for the unknown fallback. What a
    #: future writer would put on the wire.
    key: str | None
    #: Human name, for logs and explanations.
    label: str
    #: Whether space heating can be delivered in this mode.
    space_heat: bool
    #: Whether hot water can be made in this mode.
    dhw: bool
    #: Whether the mode is actively cooling. Not the negation of
    #: ``space_heat``: a hot-water-only mode heats nothing and cools nothing.
    cooling: bool = False
    #: Whether the unit serves both of its duties at the same time in this
    #: mode, rather than one after the other.
    concurrent: bool = False
    #: Whether this is a mode the table actually recognises.
    known: bool = True
    #: The Home Assistant ``select`` options that mean this mode. The first
    #: entry is what the reference integration displays, which is also what
    #: ``select.select_option`` would have to be given to write it.
    options: tuple[str, ...] = field(default_factory=tuple)

    @property
    def text_key(self) -> str:
        """This mode's suffix in a catalogue key. ``label`` is English, so a
        user-facing text naming the mode is one translated text per mode."""
        return (self.key or "unknown").lower()


#: What an absent, unusable or unrecognised mode reading resolves to: a pump
#: that can do everything. Fails safe toward "plan normally".
FULL_CAPABILITY = ModeCapability(
    key=None,
    label="Unknown",
    space_heat=True,
    dhw=True,
    cooling=False,
    # The pre-v5.3.0 assumption, kept for anything unrecognised: without
    # evidence that this unit runs two duties at once, do not assume it can.
    concurrent=False,
    known=False,
)


#: The duty each single-duty mode serves, the one reading of a landed mode
#: as a duty (the duty-switch learner's directions, the mode legs).
SINGLE_DUTY: dict[str, str] = {MODE_HEAT: "space", MODE_DHW: "dhw"}


#: The mode slot's writable domains; its third, ``sensor``, is read-only.
WRITABLE_DOMAINS = frozenset(("select", "input_select"))

#: The heating modes a cooling mode returns to, in order of preference: its
#: counterpart, else the other heating mode the select offers.
HEATING_FOR: dict[str, tuple[str, str]] = {
    MODE_COOL: (MODE_HEAT, MODE_HEAT_DHW),
    MODE_COOL_DHW: (MODE_HEAT_DHW, MODE_HEAT),
}


#: Every mode the reference unit exposes, keyed by its device enum value.
#: Every entry is built with a MODE_* constant, so the `is not None` guard
#: closing this comprehension drops nothing: `key` is `str | None` for the
#: sake of FULL_CAPABILITY alone, which is not in it.
MODES: dict[str, ModeCapability] = {
    mode.key: mode
    for mode in (
        ModeCapability(
            key=MODE_COOL,
            label="Cooling",
            space_heat=False,
            dhw=False,
            cooling=True,
            options=("Cooling",),
        ),
        ModeCapability(
            key=MODE_HEAT,
            label="Heating",
            space_heat=True,
            dhw=False,
            options=("Heating",),
        ),
        ModeCapability(
            key=MODE_DHW,
            label="Hot water only",
            space_heat=False,
            dhw=True,
            options=("DHW (Hot Water)",),
        ),
        ModeCapability(
            key=MODE_COOL_DHW,
            label="Cooling and hot water",
            space_heat=False,
            dhw=True,
            cooling=True,
            concurrent=True,
            options=("Cooling + DHW",),
        ),
        ModeCapability(
            key=MODE_HEAT_DHW,
            label="Heating and hot water",
            space_heat=True,
            dhw=True,
            concurrent=True,
            options=("Heating + DHW",),
        ),
    )
    if mode.key is not None
}


def _build_aliases() -> dict[str, str]:
    """Folded spelling -> device enum value.

    Seeded from the enum values and the select's own option labels — the two
    spellings that actually occur — and then widened with the near-misses a
    differently-configured integration might publish.
    """
    aliases: dict[str, str] = {}
    for key, mode in MODES.items():
        aliases[_fold(key)] = key
        aliases[_fold(mode.label)] = key
        for option in mode.options:
            aliases[_fold(option)] = key
    aliases.update(
        {
            _fold(spelling): key
            for spelling, key in (
                ("cooling", MODE_COOL),
                ("cool only", MODE_COOL),
                ("heating", MODE_HEAT),
                ("heat only", MODE_HEAT),
                ("space heating", MODE_HEAT),
                ("hot water", MODE_DHW),
                ("hotwater", MODE_DHW),
                ("dhw only", MODE_DHW),
                ("water heating", MODE_DHW),
                ("cool dhw", MODE_COOL_DHW),
                ("cool + dhw", MODE_COOL_DHW),
                ("cooling and dhw", MODE_COOL_DHW),
                ("cooling + hot water", MODE_COOL_DHW),
                ("heat dhw", MODE_HEAT_DHW),
                ("heat + dhw", MODE_HEAT_DHW),
                ("heating and dhw", MODE_HEAT_DHW),
                ("heating + hot water", MODE_HEAT_DHW),
            )
        }
    )
    return aliases


_ALIASES: dict[str, str] = _build_aliases()


def cooling_spellings() -> list[str]:
    """The folded spellings (:func:`_fold`) of the modes that cool, for a reader outside Python."""
    return sorted(spelling for spelling, key in _ALIASES.items() if MODES[key].cooling)


#: Spellings a heat-pump *status* sensor is at least as likely to be using for
#: what the unit is doing this minute as for the mode it is configured in.
#:
#: This is the one place the vocabulary is genuinely dangerous. A generic
#: status sensor cycling ``heating`` / ``cooling`` / ``defrosting`` / ``idle``
#: is exactly what a user drops into a field labelled "Heat pump operating
#: mode". There ``heating`` means "the compressor is making heat right
#: now", NOT "this unit cannot make hot water". Reading it as the single-duty
#: ``heat`` mode suppresses the hot-water channel on a misreading, which is
#: the failure this module's own docstring calls out as the expensive one.
#:
#: A ``select`` cannot make that mistake: its state is one of a fixed list the
#: source integration declared, so ``Heating`` there really is the mode. So
#: these spellings are accepted from a ``select``/``input_select`` and refused
#: from anything else, where refusing means falling back to full capability —
#: the documented safe direction — with the word visible in the diagnostics.
#:
#: The multi-duty spellings are not listed: no status sensor reports
#: "Heating + DHW" as a momentary activity, so those stay readable from any
#: domain.
_STATUS_AMBIGUOUS: frozenset[str] = frozenset(
    _fold(spelling)
    for spelling in (
        "heat",
        "heating",
        "space heating",
        "heat only",
        "cool",
        "cooling",
        "cool only",
        "DHW",
        "hot water",
        "hotwater",
        "water heating",
        "dhw only",
    )
)


#: The actual-duty role's vocabulary (#3529): an operating-state sensor's word
#: for what the pump serves this minute, folded by :func:`_fold`. A status
#: sensor, never a mode: ``heating`` here is the duty under way.
_DUTY_WORDS: dict[str, str] = {
    _fold(word): duty
    for duty, words in (
        ("dhw", ("hot_water", "dhw", "domestic hot water", "water heating")),
        ("space", ("heating", "space heating", "heat")),
        ("defrost", ("defrost", "defrosting")),
        ("idle", ("idle", "no_request", "standby")),
    )
    for word in words
}


def served_duty(raw: object) -> str | None:
    """The duty a status reading names: ``dhw``, ``space``, ``defrost``, ``idle``, or ``None`` for any other word."""
    return None if raw is None else _DUTY_WORDS.get(_fold(raw))


def resolve(raw: object, *, strict: bool = False) -> str | None:
    """The device enum value a reported state means, or ``None``.

    ``strict`` refuses the spellings in :data:`_STATUS_AMBIGUOUS`, for a
    source whose state is free text rather than one of a declared list.
    """
    if raw is None:
        return None
    folded = _fold(raw)
    if strict and folded in _STATUS_AMBIGUOUS:
        return None
    return _ALIASES.get(folded)


def capability(raw: object, *, strict: bool = False) -> ModeCapability:
    """What the pump can do in the mode this state describes.

    Tolerant by design: unknown in, full capability out. ``known`` on the
    result is how a caller tells "the pump told us it can do everything" from
    "we have no idea, so we are assuming it can".
    """
    key = resolve(raw, strict=strict)
    if key is None:
        return FULL_CAPABILITY
    return MODES[key]


def shown(state: Any, signals: Any, *, strict: bool = False) -> ModeCapability:
    """The mode the entity ``state`` shows, else that of ``signals``: the cycle's last good reading across a dropout.

    ``strict`` takes an ambiguous word only from an entity that declares it (:func:`validator_for`).
    """
    live = capability(getattr(state, "state", None), strict=strict and not declares_current_option(state))
    return live if live.known else getattr(signals, "mode", live)


def is_known(raw: object, *, strict: bool = False) -> bool:
    """Whether this state names a mode the table recognises.

    Written to be passed straight to ``InputReader.read_state(valid=...)``,
    for a caller that would rather see an unrecognised mode reported as a
    problem — visible in the diagnostics, with the entity named — than folded
    silently into full capability. Both are safe; only one is legible.
    """
    return resolve(raw, strict=strict) is not None


def declares_current_option(state: Any) -> bool:
    """Whether this entity declares its own state as one of a fixed list.

    The test that decides whether a mode word may be taken at face value, and
    it is a question about the ENTITY rather than about its domain. A
    ``select`` publishes ``options`` and its state is always one of them, so
    "Heating" there is a mode somebody declared. An ``input_select`` does the
    same, and its options being user-typed is the point. A person who builds
    a helper listing the pump's modes and sets it to one is telling us the
    mode, which is exactly the input this slot wants.

    A plain ``sensor`` declares nothing, so the same word could equally be
    this minute's activity — see :data:`_STATUS_AMBIGUOUS`. Asking about
    declared options rather than about the domain also fails in the right
    direction for anything new: an entity type nobody thought of gets the
    careful vocabulary until it proves it has a fixed list.
    """
    attributes = getattr(state, "attributes", None)
    if not isinstance(attributes, dict):
        return False
    options = attributes.get("options")
    if not isinstance(options, (list, tuple)):
        return False
    current = _fold(getattr(state, "state", ""))
    return any(_fold(option) == current for option in options)


def validator_for(state: Any) -> Any:
    """The ``read_state(valid=...)`` predicate to use for this mode entity.

    An entity that declares its state among its own options gets the full
    vocabulary; anything else gets the strict one.
    """
    return is_known if declares_current_option(state) else _is_known_strict


def _is_known_strict(raw: object) -> bool:
    return is_known(raw, strict=True)


def option_for(state: Any, key: str) -> str | None:
    """The option ``state``'s select offers for the device mode ``key``, or ``None``."""
    options = (getattr(state, "attributes", None) or {}).get("options") or ()
    return next((o for o in options if resolve(o) == key), None)


def offered(state: Any) -> frozenset[str]:
    """The device modes ``state``'s select offers, none for no select."""
    options = (getattr(state, "attributes", None) or {}).get("options") or ()
    return frozenset(key for key in map(resolve, options) if key is not None)


def standing(state: Any) -> str | None:
    """The mode that leaves the pump to its own thermostats as ``state``'s select offers it: Heating + DHW, else Heating, which
    keeps a house from standing in hot water only (#5236); or ``None``."""
    return next((key for key in (MODE_HEAT_DHW, MODE_HEAT) if option_for(state, key)), None)


def heating_for(state: Any, key: str | None) -> str | None:
    """The heating mode the cooling mode ``key`` returns to, as ``state``'s select offers it, or ``None``."""
    return next((h for h in HEATING_FOR.get(key or "", ()) if option_for(state, h)), None)


async def write_mode(hass: Any, entity_id: str, key: str) -> bool:
    """Select the device mode ``key`` on ``entity_id``; False where it is not offered, the entity is away or the call is refused."""
    option = option_for(hass.states.get(entity_id), key)
    if option is None:
        return False
    return bool(await send_command(hass, entity_id.split(".", 1)[0], "select_option", {"entity_id": entity_id, "option": option},
                           owner=hass, key=f"pump_mode_write:{entity_id}", text="Writing %s to %s failed: %s",
                           args=(option, entity_id)))
