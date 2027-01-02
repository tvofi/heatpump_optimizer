"""The shared entity base for Heat Pump Cost Optimizer (common-modules, Bronze).

Each platform file used to declare its own ``CoordinatorEntity`` base class,
and the five of them re-declared the same two members -- the
``_attr_has_entity_name`` flag and the ``device_info`` property that lands
every entity on the coordinator's device. Those live here once now (issue
#298); each platform's base classes build on ``HeatPumpOptimizerEntity``
instead of re-declaring them. The rule that derives an entity's three ids
lives here too (#1742), and the platform file keeps only the values it feeds
that rule: the unique-id key, the translation key and the platform. The
plain-and-finite publication scrub lives here as well, so it covers all seven
platforms rather than the sensor platform alone (#1541).

Nothing here imports from the package, so the core never imports the surface
layer; the coordinator is read through its public names only (#1739).
"""
from __future__ import annotations

import math
from collections.abc import Awaitable, Coroutine, Iterable, Mapping
from typing import TYPE_CHECKING, Any, Callable, NamedTuple, cast
from weakref import WeakKeyDictionary

import numpy as np

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_ECL110_STATE_TOPIC,
    DEFAULT_DEVICE_NAME,
    DOMAIN,
    ENTITY_FAMILY_OVERRIDES,
    SOLVING_MODES,
)
from . import heat_curve
from .payload import REASON_BLOCK, Payload
from .thermal_model import channel_heating_steps

if TYPE_CHECKING:  # coordinator imports this module
    from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator


def device_naming(title: str | None) -> dict[str, Any]:
    """The device's name fields: the entry's title, as the user typed it.

    A title left at the default follows the language instead. Home Assistant
    lets ``translation_key`` win over ``name``, so a chosen title carries none.
    Plain fields: unpacking a ``DeviceInfo`` ends in 2027.12, and until then costs each entity a search of the stack.
    """
    if title and title != DEFAULT_DEVICE_NAME:
        return {"name": title}
    return {"name": DEFAULT_DEVICE_NAME, "translation_key": "heat_pump_optimizer"}


def commanded_power_kw(action: Any) -> float | None:
    """The current plan step's whole electrical ask, space plus DHW, in kW.

    ``action["power"]`` is the SPACE allocation alone, so publishing it as the
    step's power read 0 kW on a step heating only the tank (#1499). Every
    entity that publishes the step's commanded power -- Heat Pump Action's
    ``power_kw``, Recommended Power, the climate's ``recommended_power_kw``
    and Measured Power's ``recommended_power`` -- reads it here, so they
    cannot disagree. None when the action carries no power at all.

    Zero when the SAME action declares the pump off (``heat_pump_on`` is
    False): an ask the pump is not switched on for is not a draw, and four
    entities publishing 0.4 kW beside a state of "off" is the contradiction a
    user reads as a broken sensor (R9 D8-s1-03, #1644 P2). The gate is here
    rather than in the plan's on decision because the two are different facts:
    the plan decides what the pump must do (``planned_draw_runs``), this
    reports what the step asks of a pump it has already declared off. Only an
    explicit False gates -- an action that carries no ``heat_pump_on`` at all
    is a caller's partial dict, not a declaration, and publishes its ask.

    A part that is not a number (``payload_number``: a bool or text) leaves
    the ask unknown, ``None``; a missing DHW part is no DHW draw.
    """
    action = action or {}
    space = payload_number(action.get("power"))
    raw_dhw = action.get("dhw_power")
    dhw = 0.0 if raw_dhw is None else payload_number(raw_dhw)
    if space is None or dhw is None:
        return None
    if action.get("heat_pump_on") is False:
        return 0.0
    return round(float(space) + float(dhw), 2)


def action_heating(action: Mapping[str, Any] | None) -> bool:
    """Whether the running action heats: its switch, or a power fraction over 0.1.

    Under a block the switch alone is no evidence: a single-channel block
    leaves ``heat_pump_on`` as planned, because the supply command reads it
    (``boost._zero_blocked``), so a channel must still draw.
    """
    if _under_block(action):
        return any(action_heating_channels(action))
    return _switched_on(action or {})


def _switched_on(action: Mapping[str, Any]) -> bool:
    """The action's own switch, or a power fraction over 0.1."""
    return float(action.get("power_normalized") or 0.0) > 0.1 or bool(action.get("heat_pump_on"))


def _under_block(action: Mapping[str, Any] | None) -> bool:
    """Whether the block overlay holds a channel of this action at zero."""
    action = action or {}
    return REASON_BLOCK in (action.get("space_reason"), action.get("dhw_reason"))


def action_mode(action: Mapping[str, Any] | None) -> Any:
    """The mode the running action delivers: the climate's ``optimizer_mode``, Heat Pump Action.

    The action's own mode, unless a block stopped a channel after the plan
    named it: then what still draws decides, as it does for ``action_heating``.
    ``None`` when the action names no mode.
    """
    if not _under_block(action):
        return (action or {}).get("mode")
    space, dhw = action_heating_channels(action)
    if space:
        mode = (action or {}).get("mode")
        # The plan names a space draw under the running floor by its hot water;
        # with that blocked, "eco" is the plan's own word for the least one.
        return "eco" if mode == "hot_water" else mode
    return "hot_water" if dhw else "idle"


def action_heating_channels(action: Mapping[str, Any] | None) -> tuple[bool, bool]:
    """Which channels (space, hot water) the running action heats.

    The action's switch (``_switched_on``), as the pump's
    switch to ``channel_heating_steps`` over the action's own draws: the plan
    views' ``active_now`` reads this, so the card's status pill and the
    climate cannot disagree. The live action, never the plan's step 0, which
    boost, the fixed modes and each step re-cut leave behind
    (R11-OWNER-STATUS-PILL).
    """
    action = action or {}
    space, dhw = (float(action.get(key) or 0.0) for key in ("power", "dhw_power"))
    runs = [_switched_on(action)]
    return channel_heating_steps([space], runs=runs)[0], channel_heating_steps([dhw], runs=runs)[0]


def effective_outdoor(data: Any) -> tuple[float | None, str | None]:
    """The best outdoor temperature available, and where it came from.

    Three answers, in the order a user would want them:

    * the outdoor thermometer, while it reads;
    * otherwise the **forecast's current step** -- the number the plan beside
      it was actually solved on. `ThermalState.outdoor_temperature`'s 5.0
      constructor default is never overwritten without a thermometer, so an
      install with a -5 °C forecast published "5.0 °C outdoors" with a
      `TEMPERATURE` device class and long-term statistics behind it, and the
      Estimated COP that reads it followed (3.32 against a real 2.62);
    * ``None`` when there is neither, which is the one branch where the
      default also reaches the optimizer's horizon.

    Both readers -- the Outdoor Temperature and Estimated COP sensors, and
    the climate entity's ``outdoor_temperature`` attribute -- take it here;
    the climate entity kept its own copy, unguarded, which answered ``None``
    where a thermometer flagged OK published no number and the sensor fell
    back to the forecast.

    Deliberately not an availability gate: an outdoor temperature the
    integration is planning against is a real answer, and unavailability
    would hide it. What changes is that the number is the forecast's rather
    than a dataclass's, and the sensor says which.
    """
    data = data or {}
    if (data.get("reading_ok") or {}).get("outdoor_temperature"):
        value = payload_number(data.get("outdoor_temperature"))
        if value is not None:
            return float(value), "outdoor_temp_entity"
    forecast = payload_number(data.get("outdoor_forecast_temperature"))
    if forecast is not None:
        return float(forecast), "weather_forecast"
    return None, None


def zone_setpoint_attributes(action: Any) -> dict[str, Any]:
    """The current plan step's two-zone setpoints, under their published names.

    The plan step names them ``upper_setpoint`` / ``lower_setpoint``; the
    climate entity, Current Setpoint and Heat Pump Action publish them as
    ``upper_floor_setpoint`` / ``lower_floor_setpoint``, and only when the
    step carries them (a single-zone plan publishes neither). The renaming
    was written three times (D7-s2-54); it lives here so they cannot drift.
    """
    action = action or {}
    return {
        published: action[planned]
        for planned, published in (
            ("upper_setpoint", "upper_floor_setpoint"),
            ("lower_setpoint", "lower_floor_setpoint"),
        )
        if planned in action
    }


def payload_number(
    value: Any, types: tuple[type[int | float], ...] = (int, float)
) -> int | float | None:
    """A payload value as the number a state publishes, or ``None``.

    The value itself when it is one of ``types``; ``None`` for anything else.
    A bool is not a number (the round-10 bool policy): ``True`` is an ``int``
    to Python, and published as a temperature of 1 it is a reading nothing
    made. Text is not a number either: a numeric string is its producer's bug,
    which no entity parses on the producer's behalf. Each sensor's own guard
    had drifted from this four ways (D7-s2-60), so every entity that publishes
    a payload number reads it here. A numpy scalar is read as the Python
    value it holds, the order ``_finite`` takes for the same reason: a
    ``numpy.bool_`` is then a bool, and a ``numpy.int64`` an ``int``. NaN and
    infinity are not numbers a state publishes (``_finite`` makes them unknown
    at the boundary anyway), so they are ``None`` here, where a guard reading
    the value decides on it (round-11 D7-s3-04). The domain differs from
    ``const.finite_float`` only in text: a stored or configured number may be
    spelled, a payload number may not.
    """
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, bool) or not isinstance(value, types):
        return None
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


#: Types ``_finite`` returns unchanged, matched exactly: none is a float, a
#: container or a numpy type, so the ``isinstance`` chain returns each as is.
_FINITE_LEAVES = frozenset({int, str, bool, type(None)})


def _finite(value: Any) -> Any:
    """Plain, finite Python for everything an entity publishes, recursively.

    ``inf`` and ``nan`` are not JSON. orjson -- the serializer Home Assistant
    uses for the websocket and the recorder -- writes them as ``null``, so the
    frontend and the database already see "unknown" while a Jinja template
    reading the same attribute in-process sees Python's ``inf`` and compares
    ``> 100`` as true. One published number, two different meanings depending
    on who reads it.

    The values are not accidents. ``PeakTracker.threshold_kw`` returns ``inf``
    on purpose, as a sentinel meaning "the capacity term has no reference yet,
    do not let it distort the plan" -- which is a decision variable, and
    ``None`` ("unknown") is what it means once it becomes a published
    attribute. It is +inf on the 1st of every month, for every install with a
    capacity tariff.

    Applied at the publication boundary rather than at the two sites that
    produce it today, because the interesting case is the one nobody
    predicted: the next attribute that divides by a zero sample count is
    covered without anyone remembering to ask. It was a sensor-only scrub
    until #1541 found climate, switch and binary-sensor attributes publishing
    the raw value; the entity base installs it on every platform now.

    The same boundary plains numpy (#173). The optimizer hands the
    coordinator numpy scalars -- the solar-gain trajectory is one
    ``numpy.float64`` per step -- and the coordinator converts the fields
    it remembers to (``predictive_info`` goes through ``plain_types``) and
    forgets the rest (``schedule`` did not). Converting here, once, covers
    every entity, and the order matters: ``np.float64`` *subclasses*
    ``float``, so it has to be unwrapped before the finite test or it walks
    through that test unchanged.

    The exact built-in types come first, read by ``type`` alone: this walk
    runs over every published attribute on every write, on the event loop,
    and was the largest share of a replay cycle's loop-thread CPU. A subclass
    (``np.float64`` among them) is not its base's exact type, so it falls
    through to ``_finite_foreign``, and every value maps as before.
    """
    kind = type(value)
    if kind is float:
        return value if math.isfinite(value) else None
    if kind in _FINITE_LEAVES:
        return value
    if kind is dict:  # a leaf is passed here, not by a call of its own: nearly all of the walk is leaves
        return {key: item if (leaf := type(item)) in _FINITE_LEAVES or leaf is float and math.isfinite(item) else _finite(item) for key, item in value.items()}
    if kind is list:
        return [item if (leaf := type(item)) in _FINITE_LEAVES or leaf is float and math.isfinite(item) else _finite(item) for item in value]
    return _finite_foreign(value)


def _finite_foreign(value: Any) -> Any:
    """``_finite`` for a value of no exact built-in type it matches: numpy
    arrays and scalars unwrapped, subclasses of float, dict and list, and
    tuples, by ``isinstance`` in that order; anything else unchanged."""
    if isinstance(value, np.ndarray):
        return _finite(value.tolist())
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {key: _finite(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_finite(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_finite(item) for item in value)
    return value


#: The properties Home Assistant reads to build a state write, on every
#: platform this integration has. Every number it publishes leaves through
#: one of them, which is why the plain-and-finite scrub is installed here
#: rather than repeated per entity -- and why an entity added next year
#: gets it without anyone remembering to ask for it.
_PUBLISHED = (
    "native_value",
    "extra_state_attributes",
    "native_current_temperature",
    "native_target_temperature",
)

#: The pre-native spelling of each native member a platform base gained
#: late. Home Assistant 2026.11 serves the climate temperatures under the
#: native names and logs every class still defining the old ones; the
#: supported floor reads only the old ones. Where no Home Assistant base
#: of the class carries the native member, the old name is installed as
#: the same member object, after the scrub, so the scrub covers whichever
#: name the running core reads.
_PRE_NATIVE = {
    "native_current_temperature": "current_temperature",
    "native_target_temperature": "target_temperature",
    "_attr_native_temperature_unit": "_attr_temperature_unit",
}


def _first_shut(entity: HeatPumpOptimizerEntity) -> str | None:
    """The first shut gate's code; ``None`` while every gate is open. A plain loop: each entity asks it twice a cycle."""
    for gate in entity._gates:
        if (code := gate.missing(entity)) is not None:
            return code
    return None


def _with_reason(entity: HeatPumpOptimizerEntity, attributes: dict[str, Any] | None) -> dict[str, Any] | None:
    """The entity's attributes, and what it waits for while one of its gates is shut."""
    missing = entity._missing()
    return attributes if missing is None else {"waiting_for": missing, **(attributes or {})}


class Gate(NamedTuple):
    """One thing an entity needs before it answers, declared once (ADR-R13-011).

    ``missing`` gives a stable code for what is not there, ``None`` while it is.
    Availability and ``waiting_for`` follow every gate of an entity; its registry
    default follows those marked ``configured``, which the configuration alone
    answers, because the registry asks before the first refresh. ``reads`` names
    the config slots, or the payload path, a gate asks.
    """

    missing: Callable[[Any], str | None]
    configured: bool = False
    reads: tuple[str, ...] = ()


#: The entities Home Assistant runs, by the coordinator they read.
_RUNNING: WeakKeyDictionary[Any, list[HeatPumpOptimizerEntity]] = WeakKeyDictionary()


def waiting(beside: HeatPumpOptimizerEntity) -> dict[str, str]:
    """Each running entity with a shut gate, by entity id, and what it waits for; ``beside`` is one of them.

    Home Assistant publishes no attribute of an unavailable entity, so the reason
    it names itself is read here, by one that is always available.
    """
    return {e.entity_id: code for e in _RUNNING.get(beside.coordinator, ()) if (code := e._missing()) is not None}


class HeatPumpOptimizerEntity(CoordinatorEntity["HeatPumpOptimizerCoordinator"]):
    """What every Heat Pump Optimizer entity has in common.

    Display names come from the translation files (``strings.json`` /
    ``translations/*.json``) via ``translation_key``, so the UI follows the
    Home Assistant language while ``unique_id`` — and therefore history and
    statistics — never moves.
    """

    _attr_has_entity_name = True

    #: The platform the pinned ``entity_id`` is registered under.
    _platform_domain: str = ""

    def __init_subclass__(cls, **kwargs: Any) -> None:
        """Wrap every subclass's published properties in the finite scrub.

        The property scrubbed is the one Home Assistant reads: resolved
        through the MRO, so a mixin whose runtime base is ``object`` (the
        sensor platform's) is scrubbed on each entity that inherits it, where
        keying on the class's own ``__dict__`` let its value through (D7-s2-51).
        Only Home Assistant's own defaults are left as they are: they read
        the ``_attr_*`` the integration set, and belong to its state machinery.
        """
        super().__init_subclass__(**kwargs)
        for name in _PUBLISHED:
            prop = getattr(cls, name, None)
            if not isinstance(prop, property) or prop.fget is None:
                continue
            if getattr(prop.fget, "_finite_scrubbed", False):
                continue
            owner = next(k for k in cls.__mro__ if name in vars(k))
            if owner.__module__.partition(".")[0] == "homeassistant":
                continue

            def scrubbed(
                self: HeatPumpOptimizerEntity,
                _fget: Callable[[Any], Any] = prop.fget,
                _named: bool = name == "extra_state_attributes",
            ) -> Any:
                return _with_reason(self, _finite(_fget(self))) if _named else _finite(_fget(self))

            scrubbed.__name__ = name
            scrubbed.__doc__ = prop.fget.__doc__
            setattr(scrubbed, "_finite_scrubbed", True)
            setattr(cls, name, property(scrubbed, prop.fset, prop.fdel))
        for name, old in _PRE_NATIVE.items():
            if not hasattr(cls, name):
                continue
            # Detected on the base, never on a version: a core whose platform
            # base carries the native member reads it, and an old name here
            # would be reported as deprecated.
            member = name.removeprefix("_attr_")
            if any(
                member in vars(k)
                for k in cls.__mro__
                if k.__module__.partition(".")[0] == "homeassistant"
            ):
                continue
            setattr(cls, old, getattr(cls, name))

    #: What must hold for this entity to answer, in the order it is asked.
    _gates: tuple[Gate, ...] = ()

    async def async_added_to_hass(self) -> None:
        """Join the running entities until Home Assistant removes this one."""
        await super().async_added_to_hass()
        running = _RUNNING.setdefault(self.coordinator, [])
        running.append(self)
        self.async_on_remove(lambda: running.remove(self))

    _missing = _first_shut

    @property
    def available(self) -> bool:
        """Available while the coordinator updates and every gate is open."""
        return bool(super().available and self._missing() is None)

    @property
    def entity_registry_enabled_default(self) -> bool:
        """The class's own default, and every gate the configuration answers open."""
        return bool(getattr(self, "_attr_entity_registry_enabled_default", True)) and all(
            gate.missing(self) is None for gate in self._gates if gate.configured
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """None of its own; the scrub adds ``waiting_for`` while a gate is shut."""
        return None

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info."""
        info: DeviceInfo = self.coordinator.device_info
        return info

    def _pin_identity(
        self,
        entry: HeatPumpOptimizerConfigEntry,
        key: str,
        translation_key: str | None = None,
        object_id: str | None = None,
    ) -> None:
        """Pin the unique id, the translation key and today's object id.

        ``unique_id`` is what the registry, history and statistics key on, so
        ``key`` is the stable one and never follows a rename. A translation
        key left out is the class's own ``_attr_translation_key``.

        Assigning ``entity_id`` before the entity is added is Home Assistant's
        integration-suggested-object-id mechanism: it is used verbatim at first
        registration and ignored for entities that already exist. Without it,
        a Home Assistant running in a language with native entity ids (Swedish
        is one) would derive *translated* object ids from the translation-keyed
        name, breaking the dashboard card's id-suffix contract on fresh
        installs. The object id is ``heat_pump_optimizer_`` plus the
        translation key. Where ``const.ENTITY_FAMILY_OVERRIDES`` homes a key
        outside its own lead token, the declared family leads, so the id sort
        keeps the family in one run as the name sort does (D8-s2-02). New
        installs only: the registry keeps an existing entity's id by
        ``unique_id``. ``object_id`` replaces the rule only for the climate
        entity, whose id predates the scheme.
        """
        self._entry = entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        if translation_key is not None:
            self._attr_translation_key = translation_key
        if object_id is None:
            translation_key = self._attr_translation_key or ""
            family = ENTITY_FAMILY_OVERRIDES.get(translation_key)
            lead = f"{family}_" if family and not translation_key.startswith(f"{family}_") else ""
            object_id = f"heat_pump_optimizer_{lead}{translation_key}"
        self.entity_id = f"{self._platform_domain}.{object_id}"

    def _data(self) -> Payload:
        """The published payload as ``in_force`` leaves it, empty before the first refresh."""
        return _judged[1] if _judged[0] is self.coordinator.data else _hold(self.coordinator.data or Payload())


class KeyedHeatPumpOptimizerEntity(HeatPumpOptimizerEntity):
    """A device entity whose identity is its key, for the platform bases."""

    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
        key: str,
        translation_key: str,
    ) -> None:
        super().__init__(coordinator)
        self._key = key
        self._pin_identity(entry, key, translation_key)


def publish_then_refresh(
    entity: Any, then: Callable[[], Awaitable[None]] | None = None
) -> None:
    """Publish an action's result, then ask for the refresh off the action.

    The payload changes only when that refresh has run its solve, 30 to 70 s
    on a Pi, and outside the debouncer's cooldown the refresh runs the solve
    inline: awaited in the action, the state write -- and, under
    PARALLEL_UPDATES, the next action -- waited for it, so a toggle fell back
    to its old state in the frontend (v6.6.12). As an entry background task
    the refresh starts at once and is cancelled at unload; ``then`` runs
    after it, where the action used to run it. The coordinator logs a failed
    refresh itself, and Home Assistant logs anything a task raises.
    """
    entity.async_write_ha_state()

    async def _refresh() -> None:
        await entity.coordinator.async_request_refresh()
        if then is not None:
            await then()

    off_the_action(entity, _refresh())


def off_the_action(entity: Any, work: Coroutine[Any, Any, Any]) -> None:
    """Run an action's slow part as an entry background task, so it returns.

    A button has published already (upstream writes the press time before
    ``async_press``), but under the button platform's PARALLEL_UPDATES a press
    awaiting a solve held the slot, and a reset pressed behind it was cancelled
    at a restart before its setter ran (RC2, round 9).
    """
    entity._entry.async_create_background_task(
        entity.hass, work, name="heatpump_optimizer_action_refresh"
    )


def live_mode(coordinator: HeatPumpOptimizerCoordinator) -> str:
    """The operating mode now: the payload's copy catches up only once a refresh has solved (D8-s2-03)."""
    return coordinator.mode


def has_hot_water(coordinator: Any) -> bool:
    """Whether this install has hot water: the one answer every reader takes.

    The configured flag via ``thermal_params``, because the registry asks
    before the first refresh; the payload's copy where a test double has
    only that. The boost overlay asks here too (#1527), so a no-DHW install
    cannot be handed hot-water power by a switch it should never have used.
    """
    params = getattr(coordinator, "thermal_params", None)
    if params is not None:
        return bool(params.dhw_enabled)
    return bool((getattr(coordinator, "data", None) or {}).get("dhw_enabled"))


def first_configured(config: Mapping[str, Any], slots: tuple[str, ...]) -> str | None:
    """The first of these input slots the user configured, or ``None``. A plain loop: the entities ask many times a cycle."""
    for slot in slots:
        if config.get(slot):
            return slot
    return None


#: Any stored heat-curve topic or entity (R10-GENERIC-HEAT-CURVE); the state topic only reads.
ECL110_TOPIC_SLOTS = (*heat_curve.COMMAND_SLOTS, CONF_ECL110_STATE_TOPIC)


def published_displace(
    data: Mapping[str, Any], config: Mapping[str, Any]
) -> float | None:
    """The commanded heat-curve displacement every entity shows.

    The payload falls back to the last displacement known where the action
    names none. Without a command output no displacement leaves the
    integration, so none is in force and none is shown (#4589).
    """
    value: float | None = data.get("ecl110_displace") if heat_curve.commanded(config) else None
    return value


def published_effective_displace(data: Mapping[str, Any], config: Mapping[str, Any]) -> float | None:
    """The displacement the controller has reached, as every entity shows it.

    Modelled from the command, or reported over the state topic: a controller that
    only reports has one to show too, unlike the command beside it.
    """
    known = first_configured(config, ECL110_TOPIC_SLOTS) is not None
    value: float | None = data.get("ecl110_effective_displace") if known else None
    return value


def dhw_setpoint(data: Mapping[str, Any]) -> float | None:
    """The hot-water set-point, or ``None`` without hot water, where it is only a default."""
    value: float | None = data.get("dhw_setpoint") if data.get("dhw_enabled") else None
    return value


def input_gate(*slots: str) -> Gate:
    """Open where any of the optional inputs ``slots`` is configured; its code is the first slot."""
    # Read from the config, because the registry asks before the first refresh builds a payload.
    return Gate(
        lambda entity: slots[0] if first_configured(getattr(entity.coordinator, "effective_config", {}), slots) is None else None,
        configured=True, reads=slots,
    )


def payload_gate(code: str, *path: str) -> Gate:
    """Open while the payload's own flag at ``path`` is set; a missing block or flag is ``code``."""

    def missing(entity: Any) -> str | None:
        node: Any = entity._data()
        for key in path:
            node = (node or {}).get(key)
        return None if node else code

    return Gate(missing, reads=path)


def reading_gate(key: str, code: str | None = None) -> Gate:
    """Open while the input behind a published temperature reads OK.

    ``ThermalState`` starts from constructor defaults (55, 40, 22 and 21 °C), and
    the coordinator overwrites a field only when its input gave a usable value, so
    a figure without its reading is a default nothing measured. A key the
    ``reading_ok`` map does not carry is no reading.
    """
    return payload_gate(code or f"{key}_reading", "reading_ok", key)


#: The indoor thermometer, which the payload names the upper floor in both layouts.
INDOOR_READING = reading_gate("upper_floor_temperature", "indoor_temperature_reading")

#: Shut while there is no plan to speak for now: none made since the start, or the last
#: one past its limit, whether the solves fail or the mode makes none.
PLAN_IN_FORCE = Gate(lambda entity: None if has_plan(entity._data()) else "new_plan")

#: Shut while no step runs, for what states the running one.
STEP_IN_FORCE = Gate(lambda entity: "new_plan" if step_let_go(entity._data()) else None)

#: A hot-water entity: on, and answering, only where the install has hot water.
HOT_WATER = (
    Gate(lambda entity: None if has_hot_water(entity.coordinator) else "hot_water", configured=True),
    Gate(lambda entity: None if entity.coordinator.data else "first_refresh"),
)


#: The wood furnace is configured and its fuel model answers.
WOOD_FURNACE = payload_gate("wood_furnace", "wood_fuel", "ready")


def plan_too_old(data: Mapping[str, Any]) -> bool:
    """Whether the payload's plan is past its limit, as the coordinator judged it."""
    return bool(data.get("plan_stale"))


def has_plan(data: Mapping[str, Any]) -> bool:
    """Whether the payload holds a plan that speaks for now: one was solved and is not too old."""
    return data.get("optimization_status") != "not_run" and not plan_too_old(data)


def step_let_go(data: Mapping[str, Any]) -> bool:
    """Whether the pump was given back: a plan mode whose plan is too old (the coordinator's ``_plan_let_go``).

    The action in the payload is then a step nothing runs. In the other modes it is the live one.
    """
    return plan_too_old(data) and data.get("mode") in SOLVING_MODES


#: What the payload says of the plan beside the two plans themselves, and the parts
#: of its mixed blocks that only the plan can tell.
_PLAN_KEYS = (
    "horizon", "predictive_info", "why_now", "predicted_savings", "savings_percentage", "dhw_heating_cost",
    "projected_peak_kw", "projected_peak_cost", "pv_self_consumed_kwh",
)
_PLAN_PARTS = {
    "power_headroom": {"horizon_headroom_kw"},
    "wood_fuel": {
        "cheaper", "cheaper_hour_count", "cheaper_windows", "lighting_start", "lighting_end", "night_advice", "slots"},
    "hybrid_source": {
        "cheaper", "cheaper_hour_count", "cheaper_steps", "step_cheaper", "pump_heat_cost", "planned_source_kwh",
        "planned_pump_heat_kwh", "fuel_cost", "source_alone_cost"},
}


def in_force(data: Payload) -> Payload:
    """The payload, without its plan's facts where no plan speaks for now."""
    if has_plan(data):
        return data
    blocks: Mapping[str, Any] = data
    kept = {
        block: {k: v for k, v in (blocks.get(block) or {}).items() if k not in parts}
        for block, parts in _PLAN_PARTS.items() if block in blocks
    }
    # The second source is active because the plan gives it heat; the rest of its status is the house's.
    if (source := kept.get("hybrid_source", {})).get("status") == "active":
        source["status"] = "standby"
    step = {"current_action": None} if step_let_go(data) else {}
    return cast("Payload", {**data, **dict.fromkeys(_PLAN_KEYS), **kept, **step})


#: The payload read last and what ``in_force`` leaves of it: every entity reads one payload, many times over.
_judged: tuple[Payload, Payload] = (Payload(), Payload())


def _hold(data: Payload) -> Payload:
    """Judge ``data`` once for all its readers. A payload's verdict never changes: a later one comes with a new payload."""
    global _judged
    _judged = (data, in_force(data))
    return _judged[1]


def enable_opened(hass: HomeAssistant, entities: Iterable[HeatPumpOptimizerEntity]) -> None:
    """Enable the registry entries whose gate the configuration has opened since.

    Home Assistant reads the registry default once, at first registration, so an
    entity whose input came later in Options stayed off. Only an entry this
    integration disabled is enabled, never one the user did, and none while the
    user keeps newly added entities off for the entry: Home Assistant writes the
    same ``integration`` on those. Called before the platform adds its entities,
    so they are added in the same set-up.
    """
    registry = er.async_get(hass)
    for entity in entities:
        if entity._entry.pref_disable_new_entities or not (
            any(gate.configured for gate in entity._gates) and entity.entity_registry_enabled_default
        ):
            continue
        entity_id = registry.async_get_entity_id(entity._platform_domain, DOMAIN, entity._attr_unique_id or "")
        entry = registry.entities.get(entity_id) if entity_id else None
        # The registry's own word for "the integration's default", beside "user" for a person's choice.
        if entry is not None and entry.disabled_by == "integration":
            registry.async_update_entity(entry.entity_id, disabled_by=None)
