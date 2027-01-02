"""Climate entity for Heat Pump Cost Optimizer.

Provides a virtual climate entity that represents the optimizer's control
over the heat pump. Users can use this to:
- Set target temperature
- Switch between optimization modes (auto, comfort, economy, off, boost)
- View current state and optimizer recommendations
- See both zone temperatures in attributes (two-zone mode)
"""
from __future__ import annotations

import logging
from datetime import datetime
from functools import partial
from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import (
    MODE_AUTO,
    MODE_COMFORT,
    MODE_ECONOMY,
    MODE_OFF,
    MODE_BOOST,
)
from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
from .entity import HeatPumpOptimizerEntity, action_heating, action_mode, commanded_power_kw, publish_then_refresh
from .entity import dhw_setpoint, effective_outdoor, live_mode, payload_number, published_displace, zone_setpoint_attributes
from .entity import PayloadFlagMixin
from .entry_config import EntryConfig
from . import thermostat

_LOGGER = logging.getLogger(__name__)

# A setpoint or mode change lands on the coordinator, which commands one heat
# pump (and publishes an ECL110 displacement); two of them racing is two
# commands to one machine, so actions on this platform run one at a time
# (parallel-updates, Silver).
PARALLEL_UPDATES = 1

# The attributes the climate entity copies from the payload under their own
# name: those published as they stand, with what an absent one reads, the
# temperatures shown only where something measured them, and the plan's own.
_PUBLISHED_AS_IS: dict[str, Any] = {
    "current_price": None,
    "predicted_savings": None,
    "savings_percentage": None,
    "optimization_status": None,
    "ecl110_command_topic": None,
    "two_zone_enabled": False,
    "dhw_enabled": False,
    "dhw_heating_active": False,
    "dhw_heating_cost": 0.0,
}
_MEASURED_TEMPERATURES = (
    "slab_temperature", "upper_floor_temperature", "lower_floor_temperature",
    "floor_return_temperature", "dhw_temperature",
)
_PREDICTIVE_INSIGHTS = ("solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency")

# Map our modes to HVAC modes
MODE_TO_HVAC = {
    MODE_AUTO: HVACMode.AUTO,
    MODE_COMFORT: HVACMode.HEAT,
    MODE_ECONOMY: HVACMode.HEAT,
    MODE_OFF: HVACMode.OFF,
    MODE_BOOST: HVACMode.HEAT,
}

# Map our modes to HVAC presets
PRESET_AUTO = "auto"
PRESET_COMFORT = "comfort"
PRESET_ECONOMY = "economy"
PRESET_BOOST = "boost"


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Heat Pump Optimizer climate entity."""
    coordinator = entry.runtime_data
    async_add_entities([HeatPumpOptimizerClimate(coordinator, entry)])


class HeatPumpOptimizerClimate(PayloadFlagMixin, HeatPumpOptimizerEntity, ClimateEntity):
    """Climate entity for the Heat Pump Optimizer."""

    # The device's main feature: a device-named entity (name None) takes the
    # device's own name: the entry's title, or by default a name that follows
    # the language (``device_info``). A name of its own would show twice.
    # The translation key gives the frontend a place to translate the preset
    # states (#1651 P6): auto and economy are this integration's own words;
    # comfort and boost are Home Assistant's and need no entry.
    _attr_name = None
    _attr_translation_key = "heat_pump_optimizer"
    _platform_domain = "climate"
    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT, HVACMode.AUTO]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.PRESET_MODE
        | ClimateEntityFeature.TURN_OFF
        | ClimateEntityFeature.TURN_ON
    )
    _attr_preset_modes = [PRESET_AUTO, PRESET_COMFORT, PRESET_ECONOMY, PRESET_BOOST]
    _attr_target_temperature_step = 0.5

    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
    ) -> None:
        """Initialize the climate entity."""
        super().__init__(coordinator)
        # The object id predates the ``heat_pump_optimizer_<key>`` scheme.
        self._pin_identity(entry, "climate", object_id="heat_pump_optimizer")
        # The slider offers exactly the band, and nothing outside it.
        #
        # It used to run a degree past the ceiling AND a degree below the
        # floor, and wrote whatever it was given without a check. v5.1.7 added
        # the check, which made the overshoot on both ends worse than useless:
        # the band's rules refuse `min > target` and `target > max`
        # unconditionally, so every value in those two outer degrees was
        # advertised as settable and then refused. A control must not offer a
        # position it will reject — that is a worse bug than the one being
        # fixed, and it is what the earlier `- 1` here produced. If a user
        # wants a target outside the band, the band is what they need to
        # change, and the options page is where that is done.
        config = EntryConfig.from_mapping(coordinator.effective_config)
        self._attr_min_temp = config.min_temperature
        self._attr_max_temp = config.max_temperature
        self._shown: float | None = None
        self._moved: datetime | None = None

    # Unavailable while the indoor thermometer has not read.
    # ``native_current_temperature`` used to return ``ThermalState.room_temperature``
    # (21.0 °C) on a default install with no indoor entity, and the climate
    # entity stayed available, so the thermostat card published that
    # constructor default as a measurement (A3(e)).
    _available_flag = ("reading_ok", "upper_floor_temperature")

    @property
    def native_current_temperature(self) -> float | None:
        """Return the current indoor temperature, or None if nothing measured it."""
        if not self.coordinator.data:
            return None
        measured = payload_number(self._measured("upper_floor_temperature"))
        if measured is not None:
            return float(measured)
        flags = self.coordinator.data.get("reading_ok") or {}
        if flags.get("upper_floor_temperature"):
            indoor = payload_number(self.coordinator.data.get("indoor_temperature"))
            if indoor is not None:
                return float(indoor)
        return None

    @property
    def native_target_temperature(self) -> float | None:
        """What a person asked for while that lasts, else the schedule's: theirs either way, never a solve's set-back.

        The optimizer's own per-step setpoint is deliberately not reported
        here: it moves every 15 minutes, so showing it made the thermostat
        card drift away from whatever the user had just dialled in. It stays
        available as the "Optimal Setpoint" sensor and the attribute below.
        """
        return thermostat.shown_c(self.coordinator.comfort_now(), dt_util.now(), self.coordinator.plan_mode)

    async def async_added_to_hass(self) -> None:
        """Note each move the target makes by itself: a thermostat that mirrors this one answers it (``thermostat.ECHO``)."""
        await super().async_added_to_hass()
        self._note_move()
        self.async_on_remove(self.coordinator.async_add_listener(self._note_move))

    @callback
    def _note_move(self) -> None:
        if (shown := self.native_target_temperature) != self._shown:
            self._shown, self._moved = shown, dt_util.utcnow()

    @property
    def hvac_mode(self) -> HVACMode:
        return MODE_TO_HVAC.get(live_mode(self.coordinator), HVACMode.AUTO)

    @property
    def hvac_action(self) -> HVACAction | None:
        if self.coordinator.data:
            action = self.coordinator.data.get("current_action", {})

            # The running action first, not the mode alone: a boost overlay
            # (boost.overlay) sets heat_pump_on/power_normalized on the action
            # without touching self._mode, so a boost during optimizer mode
            # "off" used to report hvac_action=OFF while the pump ran (#1683
            # class P2, D8-s2-02).
            if action_heating(action):
                return HVACAction.HEATING
            if live_mode(self.coordinator) == MODE_OFF:
                return HVACAction.OFF
            return HVACAction.IDLE
        return None

    @property
    def preset_mode(self) -> str | None:
        # "off" is a mode but not a preset, and reporting a preset outside
        # _attr_preset_modes leaves the frontend selector in an invalid state.
        mode = live_mode(self.coordinator)
        return mode if mode in self._attr_preset_modes else None

    def _measured(self, key: str) -> Any:
        """A published temperature, or ``None`` where nothing measured it.

        The sensor platform gates six temperature sensors on the
        coordinator's ``reading_ok`` map, because ``ThermalState`` carries
        constructor defaults (55/40/22/21 °C) and overwrites a field only
        when its entity read OK. The identical numbers were left ungated
        here: an install with no tank probe had DHW Temperature correctly
        unavailable and ``climate.heat_pump_optimizer``'s ``dhw_temperature``
        attribute reading 55.0 two rows away in the same dashboard — the same
        fiction with the gate taken off.

        ``None`` rather than a dropped key: an attribute that disappears
        breaks every template that reads it, while ``None`` is what Home
        Assistant renders as unknown and what a template already handles.
        """
        data = self._data()
        flags = data.get("reading_ok") or {}
        return data.get(key) if flags.get(key) else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return extra state attributes including two-zone info."""
        data = self.coordinator.data
        if not data:
            return {}
        action = data.get("current_action", {})
        config = self.coordinator.effective_config
        attrs = {
            "optimizer_mode": action_mode(action) or "unknown",
            "optimizer_setpoint": action.get("setpoint"),
            "recommended_power_kw": commanded_power_kw(action),
            "heat_pump_on": action.get("heat_pump_on"),
            "ecl110_displace": published_displace(data, config),
            "ecl110_effective_displace": published_displace(data, config, "ecl110_effective_displace"),
            "outdoor_temperature": effective_outdoor(data)[0],
            "solar_heat_gain_kw": data.get("solar_heat_gain"),
            "solar_radiation_wm2": data.get("solar_radiation"),
            "dhw_setpoint": dhw_setpoint(data),
            **zone_setpoint_attributes(action),
            **thermostat.view(self.coordinator),
        }
        for key, absent in _PUBLISHED_AS_IS.items():
            attrs[key] = data.get(key, absent)
        for key in _MEASURED_TEMPERATURES:
            attrs[key] = self._measured(key)
        predictive = data.get("predictive_info", {})
        if predictive:
            for key in _PREDICTIVE_INSIGHTS:
                attrs[key] = predictive.get(key)
        return attrs

    async def _async_publish_displace_from_current_action(self, reason: str) -> None:
        """Publish current displace command over MQTT through the coordinator (integer output)."""
        try:
            await self.coordinator.async_publish_current_action(reason=reason)
        except Exception as err:
            _LOGGER.warning("Failed to publish ECL110 displace command: %s", err)

    async def _async_set_mode(self, mode: str, reason: str) -> None:
        """Set the mode, show it at once, then refresh and publish displace.

        The displace publish stays after the refresh, where it was: it sends
        the action the new mode's solve produced.
        """
        await self.coordinator.async_set_mode(mode, refresh=False)
        publish_then_refresh(
            self, partial(self._async_publish_displace_from_current_action, reason)
        )

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        if hvac_mode == HVACMode.OFF:
            await self._async_set_mode(MODE_OFF, "manual_hvac_mode")
        elif hvac_mode == HVACMode.AUTO:
            await self._async_set_mode(MODE_AUTO, "manual_hvac_mode")
        elif hvac_mode == HVACMode.HEAT:
            await self._async_set_mode(MODE_COMFORT, "manual_hvac_mode")

    async def async_set_temperature(self, **kwargs: Any) -> None:
        temp = kwargs.get(ATTR_TEMPERATURE)
        if temp is not None:
            if thermostat.is_echo(float(temp), self._shown, self._moved, dt_util.utcnow()):
                _LOGGER.info("%.0f °C is what another thermostat made of this one's %.1f °C: not a new target", temp, self._shown)
                self.async_write_ha_state()
                return
            thermostat.refuse_outside(float(temp), self.coordinator.comfort_now())
            _LOGGER.info("Target temperature set to %.1f°C", temp)
            if await thermostat.turn(self.coordinator, float(temp), dial=True) is not None:
                self._shown, self._moved = self.native_target_temperature, None  # this move is a person's
                publish_then_refresh(self)
            else:  # what the app drew goes back to what is shown
                self.async_write_ha_state()

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        mode_map = {
            PRESET_AUTO: MODE_AUTO,
            PRESET_COMFORT: MODE_COMFORT,
            PRESET_ECONOMY: MODE_ECONOMY,
            PRESET_BOOST: MODE_BOOST,
        }
        mode = mode_map.get(preset_mode, MODE_AUTO)
        await self._async_set_mode(mode, "manual_preset")

    async def async_turn_on(self) -> None:
        await self._async_set_mode(MODE_AUTO, "manual_turn_on")

    async def async_turn_off(self) -> None:
        await self._async_set_mode(MODE_OFF, "manual_turn_off")
