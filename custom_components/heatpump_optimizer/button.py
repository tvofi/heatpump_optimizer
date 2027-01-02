"""Button entities for Heat Pump Cost Optimizer.

Seven momentary actions with no lasting state, which is exactly what a
``ButtonEntity`` is for. A switch would have to bounce itself back off, and
until it did, the UI would imply a state that does not exist:

* "Optimize Now" — run an optimization without waiting for the next interval,
* "Learning Run System Identification" — arm the commissioning step test,
* "Learning Measure Power Response" — arm the power-response sweep,
* "Learning Reset Comfort Weight" — undo the revealed-preference comfort
  tuning,
* "Learning Reset Heat Loss" — return the learned heat-loss scale and
  lower-floor ratio to the configuration,
* "Prediction Accuracy Diagnose Last Interval" — attribute the last
  interval's temperature residual,

and a seventh, "Finalize Debug Collection", which ends the week's collection
now and is unavailable unless that option is on.

The runs take real time — an optimization fetches prices and weather and then
solves — so they report ``available`` as False while busy, giving the user
feedback that the press landed rather than inviting a second one.
"""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import debugger, sysid
from .const import DOMAIN
from .coordinator import (
    HeatPumpOptimizerConfigEntry,
    HeatPumpOptimizerCoordinator,
    ProcessWorkerUnavailable,
    async_arm_sysid,
)
from .services import not_run_error
from .solve_gate import async_optimize_now
from .entity import KeyedHeatPumpOptimizerEntity, off_the_action, publish_then_refresh
from . import thermostat
from .wishes import HOUSE
from .zone_groups import zone_place

_LOGGER = logging.getLogger(__name__)

# The coordinator is the serialization point, not this semaphore: the solve
# guards itself on its solve gate (``solve_gate``) and every other press's setter
# is a single write. The optimize-now press must await its solve to answer
# the tap (#1644, D10-s1-02), and under a held slot that wait queues the
# other buttons' presses behind it -- the v6.6.12 bug-5 shape, where a
# restart cancelled a queued reset before its setter ran. Declared 0
# (parallel-updates, Silver): no press ever queues behind another.
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Heat Pump Optimizer buttons from a config entry."""
    coordinator = entry.runtime_data
    buttons: list[_OptimizerButtonBase] = [
        ForceOptimizationButton(coordinator, entry),
        SystemIdentificationButton(coordinator, entry),
        PowerResponseSweepButton(coordinator, entry),
        ResetComfortWeightButton(coordinator, entry),
        ResetHeatLossButton(coordinator, entry),
        DiagnoseIntervalButton(coordinator, entry),
    ]
    buttons.append(DebugFinalizeButton(coordinator, entry))
    groups = [zone_place(z.group_id) for z in coordinator.comfort_now().zones if z.heated]
    buttons += [FeelButton(coordinator, entry, warmer, place) for place in groups or [HOUSE] for warmer in (True, False)]
    async_add_entities(buttons)


class _OptimizerButtonBase(KeyedHeatPumpOptimizerEntity, ButtonEntity):
    """Shared plumbing so the buttons land on the existing device."""

    _platform_domain = "button"


class ForceOptimizationButton(_OptimizerButtonBase):
    """Run the optimization now, without waiting for the next interval."""

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        super().__init__(coordinator, entry, "force_optimization", "optimize_now")

    @property
    def available(self) -> bool:
        """Unavailable while a run is in flight, so repeated taps do nothing."""
        return bool(super().available and not self.coordinator.optimization_running)

    async def async_press(self) -> None:
        """Force an optimization run, raising when it did not run.

        The press answers a tap with the same refusal the
        ``run_optimization`` action raises (#1644, D10-s1-02): reporting
        success behind a dead price feed is the silent failure the action
        was fixed out of (#294). The press awaits the action's own path, one
        fetch-solve-actuate refresh (D17-s3-01): the platform takes no
        parallel-updates slot, so nothing queues behind it, which is what
        took the cycle off the press before (#1641).
        """
        _LOGGER.info("Optimization run requested from the dashboard")
        reason = await async_optimize_now(self.coordinator)
        if reason is not None:
            raise not_run_error({self._entry.entry_id: reason})


class SystemIdentificationButton(_OptimizerButtonBase):
    """Arm the commissioning step test (item 18).

    Pressing does not start an experiment immediately: it arms one, and the
    coordinator runs it at the next moment the gating conditions hold (mild
    weather, cheap electricity, night). Running it on demand regardless of
    conditions would be both expensive and uncomfortable.
    """

    _attr_entity_category = None
    _sweep = False

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        super().__init__(
            coordinator, entry, "system_identification", "learning_run_system_identification"
        )

    @property
    def available(self) -> bool:
        return bool(
            super().available and not self.coordinator.system_identification_active
        )

    async def async_press(self) -> None:
        """Arm the experiment, raising when nothing was armed (D10-s1-02).

        The arm is a synchronous decision, so the refusal reaches the press;
        the refresh that publishes the armed phase runs off the action, as
        the optimize-now press's does.
        """
        refused = await async_arm_sysid(self.coordinator, sweep=self._sweep)
        off_the_action(self, self.coordinator.async_request_refresh())
        if refused == sysid.ARM_REFUSED_DISABLED:
            raise ServiceValidationError(
                f"System identification is turned off for {self._entry.entry_id}",
                translation_domain=DOMAIN,
                translation_key="system_identification_disabled",
                translation_placeholders={"entry_ids": self._entry.entry_id},
            )
        if refused is not None:
            raise ServiceValidationError(
                f"System identification was not armed for {self._entry.entry_id}: {refused}",
                translation_domain=DOMAIN,
                translation_key=f"system_identification_not_armed_{refused.key}",
                translation_placeholders={"entry_ids": self._entry.entry_id, **refused.values},
            )


class PowerResponseSweepButton(SystemIdentificationButton):
    """Arm the power-response sweep (R10-DRAW-MAP-EVIDENCE part B).

    The one press that arms a sweep: the system-identification button never
    picks it. It shares that button's gate and busy state, since one
    experiment runs at a time, runs on the same kind of night, and refuses
    a press the same way.
    """

    _sweep = True

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        _OptimizerButtonBase.__init__(
            self, coordinator, entry, "power_response_sweep", "learning_measure_power_response"
        )


class ResetComfortWeightButton(_OptimizerButtonBase):
    """Undo the revealed-preference comfort tuning (item 19).

    A self-adjusting objective the user cannot reset would be alarming, so the
    learned value is always both visible and revertible.
    """

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        super().__init__(
            coordinator, entry, "reset_comfort_weight", "learning_reset_comfort_weight"
        )

    async def async_press(self) -> None:
        await self.coordinator.async_reset_comfort_weight()
        off_the_action(self, self.coordinator.async_request_refresh())


class ResetHeatLossButton(_OptimizerButtonBase):
    """Return both heat-loss learners to the configuration (R10-HOTFIX-LEARNER-INPUTS).

    The house heat-loss scale and the lower-floor ratio, through the one
    void path a zone-sensor swap takes; the coordinator re-plans.
    """

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        super().__init__(coordinator, entry, "reset_heat_loss", "learning_reset_heat_loss")

    async def async_press(self) -> None:
        await self.coordinator.async_reset_heat_loss_learners()
        off_the_action(self, self.coordinator.async_request_refresh())


class DiagnoseIntervalButton(_OptimizerButtonBase):
    """Attribute the last interval's temperature residual (T6 #52).

    One press, one attribution: the coordinator re-runs the interval that
    just settled, swapping realised inputs into the plan's assumptions one
    at a time, and publishes what each swap explains on the Prediction
    Accuracy sensor. A button rather than an automatic per-interval run,
    because the answer is for a person mid-investigation — computed
    unasked it would be noise, and noise about the model's errors is the
    fastest way to teach people to ignore them.
    """

    _attr_entity_category = None

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        super().__init__(
            coordinator, entry, "diagnose_interval", "diagnose_last_interval"
        )

    async def async_press(self) -> None:
        """Run the diagnosis, raising as the ``diagnose_interval`` action does
        when the worker cannot run it (D10-s1-02)."""
        try:
            await self.coordinator.async_diagnose_interval()
        except ProcessWorkerUnavailable as err:
            # The worker's own text is for the debug log, not the user's language (#3798, #4467).
            _LOGGER.debug(
                "The interval diagnosis could not run for %s: %s", self._entry.entry_id, err
            )
            raise HomeAssistantError(
                f"The interval diagnosis could not run for {self._entry.entry_id}",
                translation_domain=DOMAIN,
                translation_key="diagnose_interval_failed",
                translation_placeholders={"entry_ids": self._entry.entry_id},
            ) from err


class FeelButton(_OptimizerButtonBase):
    """Too cold, or too warm: a degree on, for the rest of the day or the night (``thermostat.pressed_c``)."""

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry, warmer: bool, place: str
    ) -> None:
        key = "too_cold" if warmer else "too_warm"
        super().__init__(coordinator, entry, key if place == HOUSE else f"{key}_{place}", key if place == HOUSE else f"{key}_zone")
        self._warmer, self._place = warmer, place
        if room := thermostat.room_of(coordinator, place):  # its id is its room's: the key's own would be every room's
            self._attr_translation_placeholders = {"zone": room["zone_name"]}
            self.entity_id = f"{self.entity_id}_{room['zone'].replace('-', '_')}"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {**thermostat.room_of(self.coordinator, self._place), **thermostat.asked_view(self.coordinator, self._place)}

    async def async_press(self) -> None:
        if await thermostat.press(self.coordinator, self._warmer, self._place):
            publish_then_refresh(self)


class DebugFinalizeButton(_OptimizerButtonBase):
    """End the debug collection now, so Download diagnostics carries it final (#1939).

    Unavailable unless the learning page's debug-collection option is on and
    the collection has not already stopped.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
    ) -> None:
        super().__init__(coordinator, entry, "debug_finalize", "learning_finalize_debug")

    @property
    def available(self) -> bool:
        collector = debugger.collector_for(self.coordinator)
        return bool(super().available and collector is not None and not collector.final)

    @property
    def extra_state_attributes(self) -> dict[str, str]:
        """Why the button is dark: the option is off (#1335), or the collection
        has finished and waits for the `debug_collect` action's `start` (#2809).

        Home Assistant drops these while the button is unavailable; the card's
        Health row is the surface a person sees.
        """
        collector = debugger.collector_for(self.coordinator)
        if collector is None:
            return {"waiting_for": "debug_collect"}
        if collector.final:
            return {"waiting_for": "debug_collect_start"}
        return {}

    async def async_press(self) -> None:
        """Returns at once; the self-tests the stop starts run in the background (#1940)."""
        if (collector := debugger.collector_for(self.coordinator)) is not None:
            collector.finalize(self.coordinator)
