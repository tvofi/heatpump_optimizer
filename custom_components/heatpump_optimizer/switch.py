"""Switch entities for Heat Pump Cost Optimizer.

Seven switches (nine with the hybrid source), all plain toggles over coordinator state. Each reads the live
state rather than the published payload, and publishes it as soon as the
action has changed it, before the refresh that runs the solve (30 to 70 s on
a Pi). Home Assistant's toggle falls back to the old state after about two
seconds without a state change, so a switch turned off flipped back on in
front of the user (v6.6.12).

* "Optimizer Active" — the master on/off switch for the optimizer. When off,
  the heat pump is left in its default state; when on, the optimizer actively
  controls the heat pump.
* "Away" — the plan page's away override.
* "DHW Boost" and "Boost Space Heating" — maximum boosts of the hot water
  and the space heating, released when their window ends: two hours from the
  switch, the length chosen on the card through ``set_boost``.
* "Block DHW" and "Block Space Heating" — the opposite, for two hours from
  the switch, the length chosen on the card's block panel through
  ``set_boost`` (``block: true``). A safety floor holds a block off while it
  acts and the switch says why; the block then resumes.
* "External heat block override" — while on, a detected fire (inferred or
  from the stove entity) no longer holds the plan back; detection and the
  learning freeze are unchanged. Persisted, no timeout, inert with detection
  off (#3862).
* "Second Heat Source" and its "Manual Control" — the hybrid source's two
  flags (#4001): off is a definite "not available"; manual suspends the mode.
  Only with the mode configured; state held in ``hybrid_source``.
"""
from __future__ import annotations

from functools import partial
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import away as away_mode, boost, hybrid_source, pause, pump_arbiter
from .const import MODE_OFF
from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
from .entity import DHWEntityMixin
from .entity import HeatPumpOptimizerEntity, live_mode, off_the_action, publish_then_refresh

# Turning the optimizer on or off lands on the coordinator, which commands
# one heat pump; two toggles racing is two commands to one machine, so
# actions on this platform run one at a time (parallel-updates, Silver).
PARALLEL_UPDATES = 1


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Heat Pump Optimizer switch from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        [
            OptimizerEnableSwitch(coordinator, entry),
            AwaySwitch(coordinator, entry),
            PauseSwitch(coordinator, entry),
            BoostDhwSwitch(coordinator, entry),
            BoostSpaceSwitch(coordinator, entry),
            BlockDhwSwitch(coordinator, entry),
            BlockSpaceSwitch(coordinator, entry),
            ExternalHeatIgnoreBlockSwitch(coordinator, entry),
            *((HybridSourceSwitch(coordinator, entry), HybridManualSwitch(coordinator, entry))
              if hybrid_source.configured(coordinator.effective_config) else ()),
        ]
    )


class OptimizerEnableSwitch(HeatPumpOptimizerEntity, SwitchEntity):
    """Switch to enable/disable the optimizer."""

    _attr_translation_key = "optimizer_active"
    _platform_domain = "switch"
    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
    ) -> None:
        """Initialize the switch."""
        super().__init__(coordinator)
        self._pin_identity(entry, "optimizer_switch")

    @property
    def is_on(self) -> bool:
        """Return true if the optimizer is active."""
        return live_mode(self.coordinator) != MODE_OFF

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes."""
        if self.coordinator.data:
            return {
                "mode": live_mode(self.coordinator),
                "optimization_status": self.coordinator.data.get("optimization_status"),
            }
        return {}

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn on the optimizer.

        Only from *off*. Turning on a switch that is already on used to force
        `auto`, which silently threw away a live economy or comfort selection --
        easy to trigger from a dashboard toggle or a scene.
        """
        if self.is_on:
            self.async_write_ha_state()
            return
        await self.coordinator.async_set_mode(pause.turned_on(self.coordinator), refresh=False)
        publish_then_refresh(self)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn off the optimizer."""
        await self.coordinator.async_set_mode(MODE_OFF, refresh=False)
        publish_then_refresh(self)


class _KeyedSwitch(HeatPumpOptimizerEntity, SwitchEntity):
    """A switch whose registry identity is its class's ``_unique_key``."""

    _platform_domain = "switch"
    _unique_key = ""

    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
    ) -> None:
        super().__init__(coordinator)
        self._pin_identity(entry, self._unique_key)


class AwaySwitch(_KeyedSwitch):
    """Plan-page away override on/off. ``is_on`` is the override, not resolve()."""

    _attr_translation_key = "away"
    _unique_key = "away"

    @property
    def is_on(self) -> bool:
        return away_mode.wish_of(self.coordinator) is not None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_away(active=True, refresh=False)
        publish_then_refresh(self)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_away(active=False, refresh=False)
        publish_then_refresh(self)


class PauseSwitch(_KeyedSwitch):
    """The optimizer Off for two hours, then back in the mode chosen; "Pause until" gives it another end (``pause``)."""

    _attr_translation_key = "pause"
    _unique_key = "pause"

    @property
    def is_on(self) -> bool:
        return pause.wish_of(self.coordinator) is not None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        wish = pause.wish_of(self.coordinator)
        return None if wish is None or wish.until is None else {"finishes_at": dt_util.as_utc(wish.until).isoformat()}

    async def async_turn_on(self, **kwargs: Any) -> None:
        """A running pause keeps its end: a scene does not cut one set until the evening to two hours."""
        if self.is_on:
            self.async_write_ha_state()
            return
        await self.coordinator.async_set_mode(None, refresh=False, after=pause.for_length(dt_util.now()))
        publish_then_refresh(self)

    async def async_turn_off(self, **kwargs: Any) -> None:
        if self.is_on:
            await self.coordinator.async_set_mode(None, refresh=False)
        publish_then_refresh(self)


class TimedDutySwitch(_KeyedSwitch):
    """A boost or a block of one duty. The four switches share this.

    Subclasses set the channel, the polarity and the registry key. Hot-water
    switches also mix in ``DHWEntityMixin``. State stays in ``boost``'s weak
    map; the coordinator grows no attribute.
    """

    _channel = ""
    _block = False

    @property
    def is_on(self) -> bool:
        held = boost.held_for(self.coordinator)
        now = dt_util.now()
        if self._block:
            return held.block_active(self._channel, now)
        return held.active(self._channel, now)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        held = boost.held_for(self.coordinator)
        if not self._block:
            return _boost_window(held, self._channel)
        window = _boost_window(held, self._channel, block=True)
        if window is None:
            # Off: why a press would be held off now, as before the panel.
            why = boost.block_release_reason(self.coordinator, self._channel)
            return None if why is None else {"block_release": why}
        held_off = held.held_off.get(self._channel)
        if held_off is not None:
            window["block_release"] = held_off[0]
        if self._channel == boost.CHANNEL_SPACE and _cooling_unswitched(self.coordinator.arbiter_inputs()):
            window["cooling_not_blocked"] = True
        return window

    async def _press(self, active: bool) -> None:
        setter = boost.set_block if self._block else boost.set_channel
        await boost.press(
            self.coordinator, setter(self.coordinator, self._channel, active, refresh=False),
            publish=self.async_write_ha_state, spawn=partial(off_the_action, self),
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._press(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._press(False)


def _boost_window(held: boost.BoostState, channel: str, *, block: bool = False) -> dict[str, Any] | None:
    """The running boost's (or block's) window for the card's countdown; ``None`` while off."""
    wish = held.wish(channel, block=block)
    if wish is None or wish.start is None or wish.until is None or wish.ended(dt_util.now()):
        return None
    return {"started_at": dt_util.as_utc(wish.start).isoformat(), "finishes_at": dt_util.as_utc(wish.until).isoformat(),
            "duration": str(wish.length)}


def _cooling_unswitched(inp: Any) -> bool:
    """The pump reads cooling and no supply switch is readable: no write of
    this integration's stops cooling, so a block cannot (``boost.supply_link``)."""
    return inp is not None and pump_arbiter.cooling_mode(inp) is not None and pump_arbiter.supply_switch(inp) is None


class BoostDhwSwitch(DHWEntityMixin, TimedDutySwitch):
    """Maximum hot-water heat; gated like every hot-water entity (#1527).

    The unique id keeps the pre-#1334 key: an existing install's registry
    entry (and its history) is identified by this string, so the rename
    moves the suggested object id for NEW installs only, exactly as #1227
    and #1333 moved the sensors'.
    """

    _attr_translation_key = "dhw_boost"
    _channel = "dhw"
    _unique_key = "boost_dhw"


class BoostSpaceSwitch(TimedDutySwitch):
    """Maximum space heat."""

    _attr_translation_key = "boost_space"
    _channel = "space"
    _unique_key = "boost_space"


class BlockDhwSwitch(DHWEntityMixin, TimedDutySwitch):
    """Two-hour hot-water block; gated like every hot-water entity."""

    _attr_translation_key = "block_dhw"
    _channel = "dhw"
    _block = True
    _unique_key = "block_dhw"


class BlockSpaceSwitch(TimedDutySwitch):
    """Two-hour space-heat block."""

    _attr_translation_key = "block_space"
    _channel = "space"
    _block = True
    _unique_key = "block_space"


class ExternalHeatIgnoreBlockSwitch(_KeyedSwitch):
    """Lift the external-heat block on the plan (#3862); state held in ``boost``."""

    _attr_translation_key = "external_heat_ignore_block"
    _unique_key = "external_heat_ignore_block"

    @property
    def is_on(self) -> bool:
        return boost.extheat_block_ignored(self.coordinator)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Whether the switch is effective: False while detection is off."""
        published = (self.coordinator.data or {}).get("external_heat") or {}
        return {"block_ignored": bool(published.get("block_ignored"))}

    async def async_turn_on(self, **kwargs: Any) -> None:
        await boost.set_extheat_block_ignored(self.coordinator, True)
        publish_then_refresh(self)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await boost.set_extheat_block_ignored(self.coordinator, False)
        publish_then_refresh(self)


class HybridSourceSwitch(_KeyedSwitch):
    """The hybrid source available or off (#4001); the flag is held in ``hybrid_source``."""

    _attr_translation_key = "hybrid_source"
    _unique_key = "hybrid_source"
    _flag = "enabled"

    @property
    def is_on(self) -> bool:
        return hybrid_source.flags_of(self.coordinator).enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_hybrid_source(**{self._flag: True}, refresh=False)
        publish_then_refresh(self)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_set_hybrid_source(**{self._flag: False}, refresh=False)
        publish_then_refresh(self)


class HybridManualSwitch(HybridSourceSwitch):
    """Manual control of the hybrid source: on suspends the mode; nothing actuates the boiler."""

    _attr_translation_key = "hybrid_manual"
    _unique_key = "hybrid_manual"
    _flag = "manual"

    @property
    def is_on(self) -> bool:
        return hybrid_source.flags_of(self.coordinator).manual
