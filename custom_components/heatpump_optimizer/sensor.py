"""Sensor entities for Heat Pump Cost Optimizer."""
from __future__ import annotations

from collections import Counter
from datetime import datetime
from typing import TYPE_CHECKING, Any, Literal, Mapping, TypedDict

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.const import (
    UnitOfEnergy,
    UnitOfPower,
    UnitOfTemperature,
    UnitOfVolume,
    PERCENTAGE,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import duty_ledger, duty_switch, narrative, pump_arbiter, room_history, room_record
from . import topology
from .accuracy import COP_ESTIMATED, COP_NOT_MEASURABLE
from .const import (
    CONF_BUFFER_TANK_TEMP_ENTITY,
    CONF_DHW_TEMP_ENTITY,
    CONF_ECL110_COMMAND_TOPIC,
    CONF_ECL110_DISPLACE_SET_TOPIC,
    CONF_ECL110_STATE_TOPIC,
    CONF_HEAT_CURVE_DISPLACE_ENTITY,
    CONF_FLOOR_RETURN_TEMP_ENTITY,
    CONF_LOWER_FLOOR_TEMP_ENTITY,
    CONF_COP_SCALE,
    DEFAULT_DHW_MIN_TEMP,
    DEFAULT_DHW_SETPOINT,
    DHW_MIN_TEMP_SETPOINT_MARGIN,
    HEAT_PUMP_ACTION_STATES,
    MANUAL_PLAN_WINDOW_HOURS,
    OPTIMIZATION_MODE_STATES,
    SOLAR_APERTURE_MIN_SAMPLES,
    WATER_SPECIFIC_HEAT,
)
from .coordinator import (
    HeatPumpOptimizerConfigEntry,
    HeatPumpOptimizerCoordinator,
    predicted_next_room_temp,
)
from .entity import ConfiguredInputMixin as _ConfiguredInputMixin
from .entity import DHWEntityMixin as _DHWEntityMixin
from .entity import HeatPumpOptimizerEntity, commanded_power_kw
from .entity import effective_outdoor, payload_number, zone_setpoint_attributes
from .entity import PayloadFlagMixin, dhw_split_attributes
from .entry_config import EntryConfig
from .payload import Payload
from .mixing_valve import is_throttling
from .thermal_model import dhw_enabled_from_config, feedback_gaps
from .wood_fuel import saving_includes_wood

if TYPE_CHECKING:
    _SensorMixinBase = HeatPumpOptimizerEntity
else:
    _SensorMixinBase = object

#: The heat-curve outputs: any one stored means the displace is commanded --
#: the ECL110 MQTT topics, or the heat-curve entity (R10-GENERIC-HEAT-CURVE).
ECL110_TOPIC_SLOTS = (
    CONF_ECL110_DISPLACE_SET_TOPIC,
    CONF_ECL110_COMMAND_TOPIC,
    CONF_ECL110_STATE_TOPIC,
    CONF_HEAT_CURVE_DISPLACE_ENTITY,
)

#: A temperature DIFFERENCE in K/degC (D10-s2-04): TEMPERATURE would convert it
#: as an absolute for a Fahrenheit user. Home Assistant 2025.11.0 added this class,
#: above hacs.json's floor, where it reads None and the readout stays classless.
_TEMPERATURE_DELTA = getattr(SensorDeviceClass, "TEMPERATURE_DELTA", None)

# Coordinator-fed and read-only: the coordinator serialises the one inbound
# refresh, and no entity here calls out, so there is nothing to throttle
# (parallel-updates, Silver).
PARALLEL_UPDATES = 0


def _as_str(value: Any, default: str | None = None) -> str | None:
    return value if isinstance(value, str) else default


def _as_float(value: Any) -> float | None:
    number = payload_number(value)
    return None if number is None else float(number)


def _as_datetime(value: Any) -> datetime | None:
    return value if isinstance(value, datetime) else None


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _resolved_dhw_attribute(resolved_spec: Any) -> dict[str, str]:
    """The #1260 resolved-spec attribute, published only when one exists.

    Absent -- not null -- whenever no per-day override is in force, so an
    unchanged install publishes exactly the attributes it did before the
    feature and the card keeps its fallback chain.
    """
    return {"dhw_windows_resolved": resolved_spec} if resolved_spec else {}


def _quiet_windows_attributes(coordinator: Any, data: Any) -> dict[str, Any]:
    """The #1910 quiet-window attributes, published only when rows exist.

    The two configured specs (with their not-enforced marker when a silent
    spec has no control that can hold it), so the card's editor works
    before a solve; and the resolved per-step action the last solve
    actually assumed, out of the plan's predictive info. Absent -- not
    null -- whenever no row is configured, so an unchanged install
    publishes exactly the attributes it did before the feature.
    """
    specs = coordinator.configured_quiet_windows()
    if not (
        specs.get("quiet_silent_windows_spec")
        or specs.get("quiet_off_windows_spec")
    ):
        return {}
    out: dict[str, Any] = dict(specs)
    if specs.get("quiet_silent_not_enforced"):
        out["quiet_silent_not_enforced"] = True
    cfg = coordinator.effective_config
    out["silent_mode_power_fraction"] = cfg.silent_mode_power_fraction
    actions = (data.get("predictive_info") or {}).get("quiet_actions")
    if actions:
        out["quiet_actions"] = actions
    return out


def _sensor_advisor_attribute(coordinator: Any) -> dict[str, Any]:
    """The #1269 ranking attribute, published only when something ranks.

    Computed from configuration plus the same live power series the #699
    gap advisor reads, so it needs no solve of its own. The coordinator
    ranks it once per cycle off the event loop (D9-s2-01: re-simulated here
    at every state write, it was about a third of the loop's CPU) and this
    reads the answer. Absent when every optional temperature sensor is
    already configured: a fully wired install publishes exactly the
    attributes it did before the feature.
    """
    ranking = (coordinator.data or {}).get("sensor_advisor")
    return {"sensor_advisor": ranking} if ranking else {}


def _reading_ok(coordinator: Any, key: str) -> bool:
    """Whether the input behind a published temperature actually read OK.

    The coordinator publishes one ``reading_ok`` map per cycle. A missing key
    is ``False``: an entity that cannot find its own freshness answer must not
    fall back to claiming the number is good.
    """
    data = getattr(coordinator, "data", None) or {}
    flags = data.get("reading_ok") or {}
    return bool(flags.get(key))


class _MeasuredStoreMixin(_SensorMixinBase):
    """A thermal-battery entity, gated on at least one store being sensed.

    The battery view is assembled entirely from `ThermalState`: the house
    from the indoor thermometer, the slab from the floor return, the two
    tanks from their probes. A field there is overwritten only when its
    entity read OK, so on an install with **no thermometer at all** -- which
    is what the shipping config flow produces when every form is submitted
    untouched, all six probe fields being `vol.Optional` -- state of charge
    and stored energy are computed from 55/40/22/21 °C and published as a
    `BATTERY` percentage and an `ENERGY_STORAGE` kWh, both `MEASUREMENT`, so
    Home Assistant writes long-term statistics rows that survive the recorder
    purge for a number nothing measured.

    The threshold is deliberately "at least one": an install with only an
    indoor thermometer -- the common one -- keeps the entity and every figure
    in it unchanged, because the house is the largest store and it is then
    genuinely sensed. Only the install where nothing at all is measured loses
    it, and that is exactly the case where there is nothing to report.
    """

    @property
    def available(self) -> bool:
        battery = (getattr(self.coordinator, "data", None) or {}).get(
            "battery"
        ) or {}
        return bool(super().available and battery.get("measured_components"))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HeatPumpOptimizerConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Heat Pump Optimizer sensors from a config entry."""
    coordinator = entry.runtime_data

    entities = [
        OptimizationModeSensor(coordinator, entry),
        OptimizationStatusSensor(coordinator, entry),
        PredictedSavingsSensor(coordinator, entry),
        MonthlySavingsSensor(coordinator, entry),
        SavingsPercentageSensor(coordinator, entry),
        PredictedCostSensor(coordinator, entry),
        BaselineCostSensor(coordinator, entry),
        CurrentPriceSensor(coordinator, entry),
        CurrentSetpointSensor(coordinator, entry),
        CurrentPowerSensor(coordinator, entry),
        CurrentCOPSensor(coordinator, entry),
        IndoorTempSensor(coordinator, entry),
        OutdoorTempSensor(coordinator, entry),
        SolarIrradianceSensor(coordinator, entry),
        SlabTempSensor(coordinator, entry),
        NextOptimizationSensor(coordinator, entry),
        LastOptimizationSensor(coordinator, entry),
        HeatPumpActionSensor(coordinator, entry),
        ScheduleSensor(coordinator, entry),
        ScheduleStepsSensor(coordinator, entry),
        # Two-zone sensors
        UpperFloorTempSensor(coordinator, entry),
        LowerFloorTempSensor(coordinator, entry),
        FloorReturnTempSensor(coordinator, entry),
        SolarHeatGainSensor(coordinator, entry),
        BufferTankTempSensor(coordinator, entry),
        # DHW sensors
        DHWTemperatureSensor(coordinator, entry),
        DHWScheduleSensor(coordinator, entry),
        DHWHeatingCostSensor(coordinator, entry),
        # Predictive insight sensors
        PredictiveInsightSensor(coordinator, entry),
        ECL110DisplaceSensor(coordinator, entry),
        ECL110EffectiveDisplaceSensor(coordinator, entry),
        # Plan sensors backing the dashboard card
        SpaceHeatingPlanSensor(coordinator, entry),
        DHWHeatingPlanSensor(coordinator, entry),
        # Measured draw and observed efficiency (items 6, 14)
        MeasuredPowerSensor(coordinator, entry),
        ObservedCOPSensor(coordinator, entry),
        # Long-term energy and cost statistics (item 15)
        SpaceEnergySensor(coordinator, entry),
        DHWEnergySensor(coordinator, entry),
        TotalEnergySensor(coordinator, entry),
        SpaceCostSensor(coordinator, entry),
        DHWCostSensor(coordinator, entry),
        TotalCostSensor(coordinator, entry),
        # Closed-loop accuracy (item 11)
        PredictionAccuracySensor(coordinator, entry),
        # Model status and the plan's next-interval prediction (R9-UX-7)
        ModelStatusSensor(coordinator, entry),
        PredictedIndoorTempSensor(coordinator, entry),
        # Capacity tariff (item 8)
        MonthlyPeakSensor(coordinator, entry),
        # PV self-consumption (item 9)
        PVSurplusSensor(coordinator, entry),
        # The house as a virtual battery (item 20)
        ThermalBatterySensor(coordinator, entry),
        ThermalBatteryEnergySensor(coordinator, entry),
        # Learned comfort weight (item 19)
        ComfortWeightSensor(coordinator, entry),
        ContractComparisonSensor(coordinator, entry),
        PowerHeadroomSensor(coordinator, entry),
        DHWSetpointAdvisorSensor(coordinator, entry),
        MixedHotWaterSensor(coordinator, entry),
        DHWHeavyDaySensor(coordinator, entry),
        # Dumb-valve setting recommendation (item 29)
        ValveTargetRecommendationSensor(coordinator, entry),
        # Insight (v4.0.0 T6)
        PlanNarrativeSensor(coordinator, entry),
        OptimizationScoreSensor(coordinator, entry),
        CompressorStartsSensor(coordinator, entry),
        # Inverter frequency (v4.0.0 T7)
        FrequencyAdvisorSensor(coordinator, entry),
        SensorGapAdvisorSensor(coordinator, entry),
        WoodBurnAdvisorSensor(coordinator, entry),
        ModelRestartAdvisorSensor(coordinator, entry),
    ]
    # The room list's three sensors exist only where a list is configured
    # (#3616); an options save reloads the entry, so the set holds for its life.
    if EntryConfig.from_mapping(coordinator.effective_config).room_temperature_entities:
        entities += [RoomAverageTempSensor(coordinator, entry), RoomSpreadSensor(coordinator, entry),
                     RoomSeparabilitySensor(coordinator, entry)]
    # The duty ledger runs while the pump duty option is not off; changing it reloads the entry.
    if pump_arbiter.duty_mode(coordinator.effective_config) != pump_arbiter.DUTY_OFF:
        entities.append(DutyStepSensor(coordinator, entry))

    async_add_entities(entities)


class HeatPumpOptimizerSensorBase(HeatPumpOptimizerEntity, SensorEntity):
    """Base class for Heat Pump Optimizer sensors.

    Display names come from the translation files (``strings.json`` /
    ``translations/*.json``) via ``translation_key``, so the UI follows the
    Home Assistant language while ``unique_id`` — and therefore history and
    statistics — never moves.
    """

    _platform_domain = "sensor"

    def __init__(
        self,
        coordinator: HeatPumpOptimizerCoordinator,
        entry: HeatPumpOptimizerConfigEntry,
        key: str,
        translation_key: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._pin_identity(entry, key, translation_key)
        self._key = key
        self._stamped_currency = coordinator.currency

    @property
    def native_unit_of_measurement(self) -> str | None:
        """The unit stamped at construction, its money code following the
        coordinator's: a price feed that loads after the platforms is
        adopted there (#1657), and the figures are in its currency."""
        unit: str | None = super().native_unit_of_measurement
        old: str = self._stamped_currency
        new: str = self.coordinator.currency
        if isinstance(unit, str) and old != new and unit.partition("/")[0] == old:
            return new + unit[len(old):]
        return unit


class _MeasuredTemperatureMixin(_SensorMixinBase):
    """A published temperature that is real only while its input reads OK.

    ``ThermalState`` is a dataclass with constructor defaults: 55.0 °C for the
    hot water tank, 40.0 °C for the buffer, 22.0 °C for the slab, 21.0 °C for
    either floor. The coordinator overwrites a field only when the entity
    behind it produced a usable value this cycle, so an install with no tank
    thermometer published a rock-steady 55.0 °C — indistinguishable, in the
    UI, in history and in an automation, from a tank that really is at 55.0 °C
    and holding. The same number with the same unit and the same device class,
    with nothing anywhere saying it is a constructor default.

    Availability is the mechanism Home Assistant already has for "this entity
    has nothing to report", and it is the one every consumer already handles:
    the history chart breaks the line rather than drawing a flat one, the
    recorder stops writing, and a template that checks ``is_state('unknown')``
    or ``has_value`` sees the truth.
    """

    #: Key in the coordinator's ``reading_ok`` map that produces this value.
    _reading_key: str = ""

    @property
    def available(self) -> bool:
        return bool(
            super().available and _reading_ok(self.coordinator, self._reading_key)
        )


class _PayloadNumberMixin(_SensorMixinBase):
    """A sensor whose state is the number at one path of the coordinator payload.

    Each of these sensors spelled the read as its own ``native_value`` -- the
    key or the section walk, a guard, the rounding -- and the guards had
    drifted four ways (D7-s2-52, D7-s2-53, D7-s2-60): ``True`` published as
    1, as ``True`` or as ``None``, and a numeric string raised, passed raw or
    read ``None``. The read is declared here once, on ``payload_number``'s
    rule; a sensor names its path and, where it rounds, its decimals. A
    missing or non-mapping section reads as empty.
    """

    #: Section keys, then the leaf key.
    _payload_path: tuple[str, ...] = ()
    #: Decimals the state is rounded to; ``None`` publishes the leaf as read.
    _payload_digits: int | None = None
    #: The number types the leaf may be: an integer count declares ``(int,)``.
    _payload_types: tuple[type[int | float], ...] = (int, float)

    def _payload_number(self) -> int | float | None:
        node: Any = self._data()
        for key in self._payload_path[:-1]:
            node = _mapping(node.get(key))
        return payload_number(node.get(self._payload_path[-1]), self._payload_types)

    @property
    def native_value(self) -> float | None:
        value = self._payload_number()
        if value is None or self._payload_digits is None:
            return value
        return round(value, self._payload_digits)


class _WaitsForEvidenceMixin(_SensorMixinBase):
    """An entity whose source is configured but whose evidence has not arrived.

    Three sensors were available the moment their *source* existed and then
    published ``None`` until their first sample landed — hours for the COP
    baseline, a full billing month for the contract comparison. Home Assistant
    renders that as "Unknown", which is the same thing it renders for a sensor
    whose integration has thrown, so the honest state "I have not measured this
    yet" was indistinguishable from "this is broken". Unavailable is the state
    that means "nothing to report", and it is the one the recorder, the history
    chart and ``has_value`` all already understand.

    ``waiting_for`` names which of the several preconditions is the missing
    one, as a stable machine-readable code. Home Assistant suppresses extra
    state attributes while an entity is unavailable, so its reader is whoever
    holds the entity object — the diagnostics dump, a test, the platform —
    plus the state written on the cycle the evidence finally arrives; the
    value is that the reason lives in one place and is named, instead of being
    reconstructed from three unrelated keys of the published payload.
    """

    @property
    def _waiting_for(self) -> str | None:
        """The missing precondition, or ``None`` when there is none."""
        raise NotImplementedError

    @property
    def available(self) -> bool:
        return bool(super().available and self._waiting_for is None)

    def _evidence_attributes(
        self,
        block: Literal["accuracy", "contract_comparison", "freq_control"],
        report_key: Literal["last_diagnosis", "monthly_report"] | None = None,
    ) -> dict[str, Any]:
        """The payload ``block``, ``waiting_for``, and at most one ``insight`` report.

        The report rides on the sensor whose evidence it explains, and only
        when one exists; ``report_key`` None publishes none.
        """
        data = self._data()
        attrs = dict(data.get(block, {}) or {})
        attrs["waiting_for"] = self._waiting_for
        if report_key is not None:
            report = (data.get("insight") or {}).get(report_key)
            if report:
                attrs[report_key] = report
        return attrs


# ---------------------------------------------------------------------------
# Original sensors (maintained for backward compatibility)
# ---------------------------------------------------------------------------


class OptimizationModeSensor(HeatPumpOptimizerSensorBase):
    """Sensor showing the current optimization mode."""

    # ENUM is what makes the STATE translatable rather than only the name, and
    # it is not free: Home Assistant enforces the option list on every write,
    # so it lives in const.py beside the producer that bounds it (#558 D3).
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(OPTIMIZATION_MODE_STATES)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "mode", "optimization_mode")

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            return _as_str(self.coordinator.data.get("mode", "unknown"), "unknown")
        return "unknown"


class OptimizationStatusSensor(HeatPumpOptimizerSensorBase):
    """Sensor showing the optimization solver status."""

    # The solver's own health, not a quantity about the house (#179).
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "optimization_status", "optimization_status")

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            return _as_str(
                self.coordinator.data.get("optimization_status", "not_run"),
                "not_run",
            )
        return "not_run"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            return {
                "solve_time_ms": self.coordinator.data.get("solve_time_ms", 0),
                "prices_available": self.coordinator.data.get("prices_available", 0),
                "weather_forecast_available": self.coordinator.data.get(
                    "weather_forecast_available", 0
                ),
                "two_zone_enabled": self.coordinator.data.get("two_zone_enabled", False),
            }
        return {}


class PredictedSavingsSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    # No MONETARY device class here or on the other horizon-money sensors
    # below: Home Assistant only accepts state class TOTAL for MONETARY, and
    # these are rolling predictions re-published every solve — MEASUREMENT is
    # their honest state class, and MONETARY on top of it would make HA
    # reject their long-term statistics (the trap the price sensor's comment
    # documents). The settled accumulators further down carry MONETARY.
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    _payload_path = ("predicted_savings",)
    _payload_digits = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "predicted_savings", "plan_predicted_savings")
        self._attr_native_unit_of_measurement = coordinator.currency

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # Stable machine-readable marker for the dashboard card's headline
        # stats, same contract as plan_kind on the plan sensors: ids can be
        # renamed by users, attributes cannot.
        return {"stat_kind": "predicted_savings"}


class MonthlySavingsSensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2
    # R9-UX-6: 24 receipts are about 30 KB, over the recorder's 16 KB
    # attribute limit, and the replay is restated daily: the Savings tab
    # reads both live, and history has the ledger's own months.
    _unrecorded_attributes = frozenset({"receipts", "plan_replay"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "monthly_savings", "plan_monthly_savings")
        self._attr_native_unit_of_measurement = coordinator.currency

    def _rows(self) -> list[Any]:
        rows = (self._data()).get("savings_months")
        return rows if isinstance(rows, list) else []

    def _open_saving(self) -> float | None:
        """The open month's estimated saving: the one number both the state and
        the availability read (D8-s1-03), ``None`` while the ledger has no open
        row or withholds its saving (``old_basis``, ``below_meter_floor``)."""
        for row in self._rows():
            if isinstance(row, dict) and row.get("estimated"):
                return payload_number(row.get("savings_sek"))
        return None

    @property
    def _waiting_for(self) -> str | None:
        # Closed months and no open saving: the ledger holds the open month
        # back until it has covered ``ledger.MIN_COVERAGE_HOURS``.
        if self._open_saving() is not None:
            return None
        return "open_month_coverage" if self._rows() else "settled_savings_month"

    @property
    def native_value(self) -> float | None:
        val = self._open_saving()
        return None if val is None else round(val, 2)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        attrs: dict[str, Any] = {
            "savings_months": self._rows(),
            "receipts": data.get("receipts") or [],
            "plan_replay": data.get("plan_replay"),
            # The state is the metered saving the receipt states: with wood
            # configured it includes wood's heat and not firewood's cost.
            "saving_includes_wood": saving_includes_wood(data),
        }
        waiting = self._waiting_for
        if waiting is not None:
            attrs["waiting_for"] = waiting
        return attrs


class SavingsPercentageSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_suggested_display_precision = 1

    _payload_path = ("savings_percentage",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "savings_percentage", "plan_savings_percentage")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        return {
            # Card headline-stat marker; see PredictedSavingsSensor.
            "stat_kind": "savings_percentage",
            "baseline_cost": data.get("baseline_cost"),
            "predicted_cost": data.get("predicted_cost"),
            # Heat the plan leaves unstored at the end of the horizon has to be
            # bought back later, so it is charged against the savings even
            # though it is not part of predicted_cost.
            "deferred_energy_cost": data.get("deferred_energy_cost"),
        }


class PredictedCostSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    _payload_path = ("predicted_cost",)
    _payload_digits = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "predicted_cost", "cost_predicted")
        self._attr_native_unit_of_measurement = coordinator.currency


class BaselineCostSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    _payload_path = ("baseline_cost",)
    _payload_digits = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "baseline_cost", "cost_baseline")
        self._attr_native_unit_of_measurement = coordinator.currency


class CurrentPriceSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2
    # No device_class: this is a unit price, not a monetary total. Home
    # Assistant only accepts state_class "total" for device_class "monetary",
    # so declaring it here made HA reject the sensor's statistics.

    _payload_path = ("current_price",)
    _payload_digits = 4

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "current_price", "cost_current_electricity_price")
        self._attr_native_unit_of_measurement = f"{coordinator.currency}/kWh"


class CurrentSetpointSensor(HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "current_setpoint", "optimal_setpoint")

    @property
    def native_value(self) -> float | None:
        if self.coordinator.data:
            action = _mapping(self.coordinator.data.get("current_action", {}))
            return _as_float(action.get("setpoint"))
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            return zone_setpoint_attributes(
                self.coordinator.data.get("current_action", {})
            )
        return {}


class CurrentPowerSensor(HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "current_power", "recommended_power")

    @property
    def native_value(self) -> float | None:
        if self.coordinator.data:
            return commanded_power_kw(self.coordinator.data.get("current_action"))
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # Read off the flow meter on an install with no power or frequency
        # signal (#2016); None everywhere else.
        heat = (self._data()).get("measured_heat_output_kw")
        return {
            "measured_heat_output_kw": None if heat is None else round(heat, 3)
        }


class CurrentCOPSensor(HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "current_cop", "learning_estimated_cop")

    @property
    def native_value(self) -> float | None:
        if self.coordinator.data:
            # The same outdoor answer the Outdoor Temperature sensor gives,
            # for the same reason: this is "modelled COP at the current
            # outdoor temperature", and without a thermometer the old
            # `data.get(..., 5.0)` read the constructor default while the
            # plan being priced beside it was solved at the forecast's −5 °C.
            outdoor_temp, _source = effective_outdoor(self._data())
            if outdoor_temp is None:
                return None
            cop = payload_number(self.coordinator.thermal_model.compute_cop(outdoor_temp))
            return None if cop is None else round(cop, 2)
        return None


class IndoorTempSensor(_PayloadNumberMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase):
    """Indoor temperature — unavailable while the thermometer does not read.

    The coordinator still writes ``ThermalState.room_temperature``'s 21.0 °C
    constructor default into the payload when no indoor entity is configured
    (A3(e)). Publishing that number as an available temperature sensor is
    indistinguishable from a room that really is at 21.0 °C. Availability
    follows the same ``reading_ok`` key as the upper-floor sensor: both are
    the indoor thermometer.
    """

    _reading_key = "upper_floor_temperature"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1

    _payload_path = ("indoor_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "indoor_temp", "indoor_temperature_optimizer")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The thermometer this reading comes from (D4 side of the L1 lead).

        The reading goes unavailable through a long thermometer silence while
        the thermometer's own state is still valid, so the card needs its id
        to draw the raw trace through that gap. ``None`` with no thermometer.
        """
        config = self.coordinator.effective_config
        return {"source_entity": EntryConfig.from_mapping(config).indoor_temp_entity}


class RoomAverageTempSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """The mean over the room list's readable rooms (#3616).

    Unknown under the list's quorum (``rooms.summarize``). Each readable
    room's temperature (and a thermostat's target, whether it calls for heat
    and its HVAC mode), and each dropped room's problem word, keyed by entity
    id: a dead thermostat shows here, never as an input problem.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1

    _payload_path = ("rooms", "average")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "room_average_temp", "room_average_temperature")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        block = _mapping(self._data().get("rooms"))
        return {key: block.get(key) for key in ("valid_count", "configured_count", "per_room", "dropped")}


class RoomSeparabilitySensor(HeatPumpOptimizerSensorBase):
    """How many rooms the room history can model apart (#3616, phase 3a).

    The state counts the rooms whose verdict is ``separable``; the attributes
    carry each room's verdict and the house line (``room_history.identifiability_report``).
    Unknown until the history is loaded on the first cycle.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "room_separability", "room_separability")

    @property
    def native_value(self) -> int | None:
        return room_history.separable_count(room_record.report_of(self.coordinator))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        view = room_record.report_of(self.coordinator) or {}
        return {"rooms": view.get("rooms"), "house": view.get("house"), "rows": view.get("rows")}


class RoomSpreadSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """The warmest readable room less the coldest, K (#3616).

    A temperature difference: no temperature device class, which Home
    Assistant would convert as a temperature. Unknown under the quorum.
    ``lift`` is the floor lift the last solve was given (``rooms.HeldLift``).
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "K"
    _attr_suggested_display_precision = 1

    _payload_path = ("rooms", "spread")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "room_spread", "room_temperature_spread")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        block = _mapping(self._data().get("rooms"))
        return {key: block.get(key) for key in ("coldest_entity", "warmest_entity", "lift")}


class OutdoorTempSensor(HeatPumpOptimizerSensorBase):
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "outdoor_temp", "outdoor_temperature_optimizer")

    @property
    def native_value(self) -> float | None:
        if self.coordinator.data:
            val, _source = effective_outdoor(self._data())
            return round(val, 1) if val is not None else None
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Where the number came from — the same disclosure the upper floor
        makes, and for the same reason: two entities carrying one number look
        like corroboration until one owns up. ``weather_forecast`` here means
        there is no outdoor thermometer and this is the horizon's first step.
        """
        _val, source = effective_outdoor(self._data())
        return {"source": source}


class SolarIrradianceSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """Global horizontal irradiance the optimizer is currently planning with.

    Publishing this makes an otherwise invisible input checkable: if the
    forecast source is misconfigured the value sits at zero in daylight, which
    is immediately obvious here and very hard to spot in the schedule.

    v5.0.0: absorbed the near-identical "Solar Radiation (Optimizer)" sensor,
    which published the same ``data["solar_radiation"]`` value with no
    attributes and no marker; this is the sensor the dashboard card, the docs
    and the tests always pointed at.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "W/m²"
    _attr_device_class = SensorDeviceClass.IRRADIANCE
    _attr_suggested_display_precision = 0
    # The forecast series is far too large to write to the recorder on every
    # update, and its history is of no interest once superseded.
    _unrecorded_attributes = frozenset({"forecast"})

    _payload_path = ("solar_radiation",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "solar_irradiance", "solar_irradiance")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        attrs: dict[str, Any] = {
            # A stable marker the dashboard card discovers this sensor by.
            # Entity ids are derived from the device name, so they are not a
            # contract — hardcoding one is what caused the v2.6.1 bug where the
            # card never found its plan sensors.
            "plan_kind": "solar",
            "source": data.get("solar_source"),
            "solar_heat_gain_kw": round(data.get("solar_heat_gain", 0.0) or 0.0, 3),
            "forecast": data.get("solar_forecast", []),
        }
        diagnostics = data.get("solar_diagnostics")
        if diagnostics:
            attrs.update(diagnostics)
        return attrs


class SlabTempSensor(
    _PayloadNumberMixin, _ConfiguredInputMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase
):
    """The modelled slab temperature, while there is something modelling it.

    The slab is never measured. It is integrated forward from the floor
    heating return through ``update_slab_from_return_temp``, so it is a real
    estimate exactly while that sensor is reading and a one-off
    ``room + 1.0`` seed otherwise — which, on the default room temperature,
    is the 22.0 °C the dataclass would have given anyway.
    """

    _reading_key = "slab_temperature"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1
    # Integrated from the floor-return probe, which the shipping config flow
    # leaves empty: off by default without it (#1335), on with it.
    _input_slots = (CONF_FLOOR_RETURN_TEMP_ENTITY,)

    _payload_path = ("slab_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "slab_temp", "slab_temperature_estimated")


class NextOptimizationSensor(HeatPumpOptimizerSensorBase):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    # The integration's own cycle clock (#179).
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "next_optimization", "next_optimization")

    @property
    def native_value(self) -> datetime | None:
        if self.coordinator.data:
            return _as_datetime(self.coordinator.data.get("next_optimization"))
        return None


class LastOptimizationSensor(HeatPumpOptimizerSensorBase):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    # The integration's own cycle clock (#179).
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "last_optimization", "last_optimization")

    @property
    def native_value(self) -> datetime | None:
        if self.coordinator.data:
            return _as_datetime(self.coordinator.data.get("last_optimization"))
        return None


class HeatPumpActionSensor(HeatPumpOptimizerSensorBase):
    # See OptimizationModeSensor; the four producers are named on
    # HEAT_PUMP_ACTION_STATES (#558 D3).
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(HEAT_PUMP_ACTION_STATES)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "heat_pump_action", "heat_pump_action")

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            action = _mapping(self.coordinator.data.get("current_action", {}))
            return _as_str(action.get("mode", "unknown"), "unknown")
        return "unknown"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            action = self.coordinator.data.get("current_action", {})
            attrs = {
                # The whole commanded draw: the card's actioned series reads
                # it against both plan slots (#1499).
                "power_kw": commanded_power_kw(action),
                "setpoint": action.get("setpoint"),
                "price": action.get("price"),
                "power_normalized": action.get("power_normalized"),
                "heat_pump_on": action.get("heat_pump_on"),
                "ecl110_displace": action.get("displace_value"),
            }
            attrs.update(zone_setpoint_attributes(action))
            if "solar_gain_kw" in action:
                attrs["solar_gain_kw"] = action["solar_gain_kw"]
            return attrs
        return {}


class DutyStepSensor(HeatPumpOptimizerSensorBase):
    """The pump duty ledger's last closed step (:mod:`duty_ledger`), one state per step.

    The recorder keeps the history: the day's rows as an attribute would near
    its 16 KiB attribute cap. Written when a row closes (the arbiter's
    ``DUTY_STEP_SIGNAL``), not on the coordinator's cycle; unavailable until one has.
    """

    # See OptimizationModeSensor: the options are the ledger's own verdicts.
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(duty_ledger.VERDICTS)
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "duty_step", "duty_step")
        self._signal = pump_arbiter.DUTY_STEP_SIGNAL.format(entry.entry_id)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(async_dispatcher_connect(self.hass, self._signal, self._closed))

    @callback
    def _closed(self) -> None:
        self.async_write_ha_state()

    def _log(self) -> Any:
        return pump_arbiter.state_for(self.coordinator).log

    @property
    def available(self) -> bool:
        return bool(super().available and self._log())

    @property
    def native_value(self) -> str | None:
        log = self._log()
        return str(log[-1]["verdict"]) if log else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        log = self._log()
        if not log:
            return {}
        day = log[-1]["start"][:10]  # the closed step's local date
        return {**log[-1], "counts": dict(Counter(r["verdict"] for r in log if r["start"][:10] == day))}


class ScheduleSensor(HeatPumpOptimizerSensorBase):
    """The raw solve, step by step. **Deprecated**; use
    ``optimization_schedule_steps`` (#558 D6).

    Its state is an English sentence, so it cannot be translated, cannot be
    read as a number, and says "no schedule" both when no solve has run and
    when one produced nothing. ``ScheduleStepsSensor`` publishes the count
    and separates those two.

    Deprecated means documented, not changed: the state, the attributes and
    the entity all stay exactly as shipped, because an automation may be
    comparing against them. Nothing here raises a repair issue either -- the
    entity is enabled on every install, so that would warn every user about
    a sensor that still works, which is the kind of notice this programme is
    removing rather than adding.
    """

    # The plan sensors are the product view of the same answer and stay
    # primary (#179).
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    # The schedule is re-published every update and superseded history is of
    # no interest; recording it would write kilobytes per cycle, the same
    # reason the plan sensors keep their forecasts out of the recorder.
    _unrecorded_attributes = frozenset({"schedule"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "schedule", "optimization_schedule")

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            schedule = self.coordinator.data.get("schedule", [])
            return f"{len(schedule)} steps" if schedule else "no schedule"
        return "no schedule"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            return {
                "schedule": self.coordinator.data.get("schedule", []),
            }
        return {}


class ScheduleStepsSensor(HeatPumpOptimizerSensorBase):
    """How many steps the current schedule has, as a number (#558 D6).

    The numeric half of ``ScheduleSensor``, added beside it rather than
    replacing its state. ``None`` before the first solve and ``0`` for a
    solve that produced nothing -- a distinction the sentence collapses into
    one string.

    No state class and no unit. The count is the planning horizon, which
    D8-03 measured as constant across 170 of 170 cycles, so long-term
    statistics would write one identical row an hour forever. What was
    missing was an integer a template can read, not a history.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "schedule_steps", "optimization_schedule_steps"
        )

    @property
    def native_value(self) -> int | None:
        if self.coordinator.data is None:
            return None
        return len(self.coordinator.data.get("schedule") or [])


# ---------------------------------------------------------------------------
# New two-zone and solar sensors
# ---------------------------------------------------------------------------


class UpperFloorTempSensor(_PayloadNumberMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase):
    """The upper zone's temperature — which is the indoor thermometer.

    There is no separate upper-floor input. The coordinator sets
    ``upper_floor_temperature = indoor.value`` in the same branch that sets
    ``room_temperature``, on the integration's stated two-zone convention
    that the indoor sensor is the upper floor, and no ``UPPER_FLOOR_TEMP``
    configuration key exists anywhere in the package. So this entity has
    always published, to the last decimal, the value Indoor Temperature
    publishes.

    It is kept rather than dropped, and the duplication is now stated
    instead of implied: ``source`` names where the number comes from, and
    availability follows the indoor reading, so the pair go unknown together
    rather than this one holding 21.0 °C on its own. Removing it would take
    a registry cleanup for the retired unique id, a README count change and
    a breaking-change note, and would silently orphan every dashboard card,
    automation and long-term statistic pointing at
    ``sensor.heat_pump_optimizer_upper_floor_temperature`` — a migration
    that belongs to a release that can announce it, not to an availability
    pass. Giving it a genuinely distinct source needs a new configuration
    entity and a config-flow page for it.

    Kept but shipped disabled (#1669, D8-s3-03): an enabled-by-default byte
    duplicate of Indoor Temperature lights up on every install, single-zone
    ones included, where there is no upper floor. It stays opt-in — the
    registry keeps existing entries' state, so no migration is needed —
    and ``source`` above still names what a re-enabled card is reading.
    """

    _reading_key = "upper_floor_temperature"
    # #1669: the duplicate ships off until the user asks for it.
    _attr_entity_registry_enabled_default = False
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1

    _payload_path = ("upper_floor_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "upper_floor_temp", "upper_floor_temperature"
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # Stated, not implied: two entities carrying the same number look
        # like corroboration until one of them admits it is the other one.
        return {"source": "indoor_temperature"}


class LowerFloorTempSensor(
    _PayloadNumberMixin, _ConfiguredInputMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase
):
    """The lower zone's temperature, when a thermometer reports it.

    With no lower-floor sensor the coordinator falls back to the room
    temperature as an honest *modelling* stand-in — and says so in a repair
    issue — but publishing that stand-in here as "Lower Floor Temperature"
    turns a documented assumption into what looks like a second measurement
    of a different room. It is the upstairs number wearing a downstairs
    label, and it tracks upstairs exactly.
    """

    _reading_key = "lower_floor_temperature"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1
    # The lower-floor probe is an optional field the shipping config flow
    # leaves empty: off by default without it (#1335), on with it.
    _input_slots = (CONF_LOWER_FLOOR_TEMP_ENTITY,)

    _payload_path = ("lower_floor_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "lower_floor_temp", "lower_floor_temperature"
        )


class FloorReturnTempSensor(
    _PayloadNumberMixin, _ConfiguredInputMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase
):
    """The floor heating return temperature, straight from the sensor.

    ``_floor_return_temp`` holds the last good reading and is never cleared,
    so a sensor that dies mid-winter left this entity publishing the last
    temperature it ever saw, indefinitely and without a mark. The state is
    the same either way; only availability can tell the two apart.
    """

    _reading_key = "floor_return_temperature"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1
    # The floor-return probe is an optional field the shipping config flow
    # leaves empty: off by default without it (#1335), on with it.
    _input_slots = (CONF_FLOOR_RETURN_TEMP_ENTITY,)

    _payload_path = ("floor_return_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "floor_return_temp", "floor_heating_return_temperature"
        )


class SolarHeatGainSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """Sensor showing the current solar heat gain contribution in kW."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_suggested_display_precision = 2

    _payload_path = ("solar_heat_gain",)
    _payload_digits = 3

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "solar_heat_gain", "solar_heat_gain"
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            return {
                "solar_radiation_wm2": self.coordinator.data.get("solar_radiation", 0),
                "window_area_m2": self.coordinator.thermal_params.window_area,
                "shgc": self.coordinator.thermal_params.solar_heat_gain_coefficient,
                "orientation_factor": self.coordinator.thermal_params.solar_orientation_factor,
            }
        return {}


class BufferTankTempSensor(
    _PayloadNumberMixin, _ConfiguredInputMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase
):
    """The buffer tank temperature, while a sensor is reporting it.

    The buffer tank probe is optional and most installs do not have one.
    Without it nothing ever writes ``buffer_tank_temperature`` and this
    entity published ``ThermalState``'s 40.0 °C default for the life of the
    install — a tank that never charges, never cools and never drifts.
    """

    _reading_key = "buffer_tank_temperature"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1
    # The buffer tank probe is optional and most installs do not have one
    # (own docstring above): off by default without it (#1335), on with it.
    _input_slots = (CONF_BUFFER_TANK_TEMP_ENTITY,)

    _payload_path = ("buffer_tank_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "buffer_tank_temp", "buffer_tank_temperature_model"
        )


# ---------------------------------------------------------------------------
# DHW (Domestic Hot Water) sensors
# ---------------------------------------------------------------------------


class DHWTemperatureSensor(
    _PayloadNumberMixin, _DHWEntityMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase
):
    """The hot water tank temperature, while a thermometer reports it.

    Without a tank sensor this published 55.0 °C — ``ThermalState``'s
    default, and a plausible setpoint — with a temperature device class and
    a measurement state class, for ever. It is the most convincing of the
    constants because it is the one a user is most likely to believe.
    """

    _reading_key = "dhw_temperature"
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1
    # Hot water is on from the tank volume alone, but the tank thermometer
    # is an optional probe most installs never configure: off by default
    # without it (#1335), on once it is configured (#1542).
    _dhw_probe_slot = CONF_DHW_TEMP_ENTITY

    _payload_path = ("dhw_temperature",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "dhw_temperature", "dhw_temperature"
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            data = self.coordinator.data
            info = data.get("predictive_info", {})
            return {
                "dhw_setpoint": data.get("dhw_setpoint"),
                "dhw_min_temperature": data.get("dhw_min_temperature"),
                "dhw_heating_active": data.get("dhw_heating_active", False),
                "dhw_enabled": data.get("dhw_enabled", False),
                "dhw_windows": data.get("dhw_windows"),
                "dhw_in_demand_window": data.get("dhw_in_demand_window"),
                "dhw_next_window_in_hours": data.get("dhw_next_window_in_hours"),
                "dhw_required_temperature": info.get(
                    "dhw_required_temperature_now", data.get("dhw_min_temperature")
                ),
                "dhw_idle_min_temperature": data.get("dhw_idle_min_temperature"),
                "dhw_legionella_due_in_hours": data.get(
                    "dhw_legionella_due_in_hours"
                ),
                "dhw_cooling_rate": data.get("dhw_cooling_rate"),
                "dhw_cooling_rate_learned": data.get("dhw_cooling_rate_learned"),
                "dhw_cooling_samples": data.get("dhw_cooling_samples"),
                "dhw_hold_hours": data.get("dhw_hold_hours"),
            }
        return {}


class DHWScheduleSensor(_DHWEntityMixin, HeatPumpOptimizerSensorBase):
    """Sensor showing the planned DHW heating schedule for the next 24 hours."""

    # Superseded plans are of no interest; see ScheduleSensor.
    _unrecorded_attributes = frozenset({"dhw_schedule"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "dhw_schedule", "dhw_heating_schedule"
        )

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            schedule = self.coordinator.data.get("dhw_schedule", [])
            if schedule:
                # #1644 (D8-s1-02): a period is one of the plan's own slots
                # (plan_slots.plan_slots, merged on channel_heating_steps),
                # so this count is DHW Heating Plan's slot count. The
                # coordinator publishes dhw_plan beside every non-empty
                # dhw_schedule; a payload without it has no period count to
                # give (D8-s1-01: a raw dhw_power step does not say whether
                # the plan runs the pump), so the state is unknown.
                plan = self.coordinator.data.get("dhw_plan")
                if not (isinstance(plan, dict) and isinstance(plan.get("slots"), list)):
                    return None
                periods = len(plan["slots"])
                return f"{periods} heating period{'s' if periods != 1 else ''}"
            return "no schedule"
        return "no schedule"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            data = self.coordinator.data
            info = data.get("predictive_info", {})
            return {
                "dhw_schedule": data.get("dhw_schedule", []),
                "dhw_windows": data.get("dhw_windows"),
                "dhw_schedule_enabled": data.get("dhw_schedule_enabled"),
                "dhw_in_demand_window": data.get("dhw_in_demand_window"),
                "dhw_next_window_in_hours": data.get("dhw_next_window_in_hours"),
                "dhw_planned_heating_hours": info.get("dhw_planned_heating_hours", []),
                "dhw_preheat_hours": info.get("dhw_preheat_hours"),
                "dhw_legionella_due": info.get("dhw_legionella_due"),
                "dhw_legionella_step_hour": info.get("dhw_legionella_step_hour"),
                "dhw_legionella_due_in_hours": data.get(
                    "dhw_legionella_due_in_hours"
                ),
            }
        return {}


class DHWHeatingCostSensor(_PayloadNumberMixin, _DHWEntityMixin, HeatPumpOptimizerSensorBase):
    """Sensor showing the estimated DHW heating cost."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    _payload_path = ("dhw_heating_cost",)
    _payload_digits = 2
    # Static documentation, as ``split_method`` is on the accumulators.
    _unrecorded_attributes = frozenset({"dhw_split"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "dhw_heating_cost", "dhw_heating_cost"
        )
        self._attr_native_unit_of_measurement = coordinator.currency

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Which split the figure shows, on a combi store only."""
        return dhw_split_attributes(getattr(self.coordinator, "thermal_params", None)) or None


# ---------------------------------------------------------------------------
# Predictive insight sensors
# ---------------------------------------------------------------------------


class PredictiveInsightSensor(HeatPumpOptimizerSensorBase):
    """Sensor showing predictive optimization insights.

    Exposes the anticipatory control signals from the forecast analysis:
    - Solar reduction factor (how much heating is reduced due to upcoming sun)
    - Wind anticipation factor (how much extra heating due to upcoming wind)
    - Pre-heat urgency (overall urgency to pre-heat)
    """

    # The forecast analysis's internal factors, not a plan quantity (#179).
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    # The per-hour usage profile is series-shaped, read by the card from the
    # live coordinator; the recorder gains nothing from writing it each cycle.
    _unrecorded_attributes = frozenset({"dhw_usage_profile"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "predictive_insight", "predictive_optimization_insight"
        )

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            info = self.coordinator.data.get("predictive_info", {})
            if not info:
                return "no forecast"

            urgency = info.get("pre_heat_urgency", 0)
            solar_red = info.get("solar_reduction_factor", 1.0)

            if solar_red < 0.8:
                return "solar_anticipation"
            elif urgency > 0.5:
                return "pre_heating"
            else:
                return "normal"
        return "unknown"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            info = self.coordinator.data.get("predictive_info", {})
            return {
                "solar_reduction_factor": info.get("solar_reduction_factor"),
                "wind_anticipation_factor": info.get("wind_anticipation_factor"),
                "rain_anticipation_factor": info.get("rain_anticipation_factor"),
                "pre_heat_urgency": info.get("pre_heat_urgency"),
                "future_solar_energy_kwh": info.get("future_solar_energy_kwh"),
                "future_solar_6_12h_kwh": info.get("future_solar_6_12h_kwh"),
                "avg_future_wind_ms": info.get("avg_future_wind_ms"),
                "avg_future_precip_mmh": info.get("avg_future_precip_mmh"),
                "dhw_preheat_lead_hours": info.get("dhw_preheat_lead_hours"),
                "dhw_peak_usage_hours": info.get("dhw_peak_usage_hours"),
                "dhw_min_temperature": info.get("dhw_min_temperature"),
                "dhw_target_temperature": info.get("dhw_target_temperature"),
                "dhw_windows": info.get("dhw_windows"),
                "dhw_in_demand_window": info.get("dhw_in_demand_window"),
                "dhw_next_window_in_hours": info.get("dhw_next_window_in_hours"),
                "dhw_required_temperature_now": info.get(
                    "dhw_required_temperature_now"
                ),
                "dhw_idle_min_temperature": info.get("dhw_idle_min_temperature"),
                "dhw_legionella_due": info.get("dhw_legionella_due"),
                "dhw_planned_heating_hours": info.get("dhw_planned_heating_hours"),
                "dhw_usage_profile": self.coordinator.data.get("dhw_usage_profile", []),
            }
        return {}


class ECL110DisplaceSensor(_PayloadNumberMixin, _ConfiguredInputMixin, HeatPumpOptimizerSensorBase):
    """Current ECL110 displace command value."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_device_class = _TEMPERATURE_DELTA
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1
    # ECL110 hardware is a per-install opt-in (its MQTT topics live on the
    # heat-curve options page): with no topic stored nothing is commanded or
    # read, so the readout is off and unavailable; with one, on (#1302).
    _input_slots = ECL110_TOPIC_SLOTS
    # Diagnostic like every other opt-in hardware advisory here (the
    # frequency advisor, the valve target): an opt-in path's readout belongs
    # with the machinery, not the headline (#177).
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    _payload_path = ("ecl110_displace",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "ecl110_displace", "ecl110_displace")


class ECL110EffectiveDisplaceSensor(_PayloadNumberMixin, _ConfiguredInputMixin, HeatPumpOptimizerSensorBase):
    """Modeled effective displace after ECL110 PI/PID dynamics."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_device_class = _TEMPERATURE_DELTA
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_suggested_display_precision = 1
    # Same opt-in hardware as ECL110 Displace above, same gate and category.
    _input_slots = ECL110_TOPIC_SLOTS
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    _payload_path = ("ecl110_effective_displace",)
    _payload_digits = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator,
            entry,
            "ecl110_effective_displace",
            "ecl110_effective_displace",
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self.coordinator.data:
            return {
                "command_topic": self.coordinator.data.get("ecl110_command_topic"),
                "state_topic": self.coordinator.data.get("ecl110_state_topic"),
            }
        return {}

def _dhw_min_ceiling(setpoint: Any) -> float | None:
    """Highest usable minimum that still leaves a deadband below the setpoint.

    Returns ``None`` when the setpoint is not known yet, so the card can tell
    "no answer" from a real limit and fall back rather than clamp to zero.
    """
    value = _as_float(setpoint)
    return None if value is None else round(value - DHW_MIN_TEMP_SETPOINT_MARGIN, 1)


class _PlanSensorBase(HeatPumpOptimizerSensorBase):
    """Shared behaviour for the two full-horizon plan sensors.

    These carry the whole optimization horizon (96 points at the default 15
    minute resolution) so the dashboard card can chart it. That is far too much
    data to write to the recorder database every update, so the bulky series
    are declared unrecorded; the state and the small summary attributes are
    still recorded and remain usable in history and automations.
    """

    # manual_override and dhw_windows ride along for the card (issue #99):
    # one is a whole manual-plan dict, the other a window list, and both are
    # read from the live coordinator where the card reads them -- writing
    # them to the recorder database on every state change costs an SD card
    # for nothing history can use.
    _unrecorded_attributes = frozenset(
        {
            "forecast",
            "slots",
            "setup_topology",
            "manual_override",
            "dhw_windows",
            "dhw_windows_spec",
            # The #1269 ranking: read by the card from the live coordinator,
            # like the two above it, and worth no SD-card writes per update.
            "sensor_advisor",
            # Lovelace reads plan-sensor attributes, not coordinator.data.
            "wood_fuel",
            # The space plan's current-step drivers (R10-WHY-NOW-WIDGET):
            # card-only, and new at every step.
            "why_now",
        }
    )
    _plan_key: str = ""
    # Stable machine-readable marker. Entity ids depend on the device name and
    # can be renamed by the user, so the dashboard card discovers these sensors
    # by this attribute rather than by guessing at an entity id.
    _plan_kind: str = ""

    @property
    def _plan(self) -> dict[str, Any]:
        if not self.coordinator.data:
            return {}
        plan = self.coordinator.data.get(self._plan_key)
        return plan if isinstance(plan, dict) else {}

    @property
    def native_value(self) -> str | None:
        plan = self._plan
        if not plan:
            return "no plan"
        slots = plan.get("slots", [])
        if not slots:
            return "no heating planned"
        if plan.get("active_now"):
            return "heating now"
        return f"{len(slots)} slot{'s' if len(slots) != 1 else ''} planned"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        plan = self._plan
        # DHW attributes describe hot-water plant, so they are published
        # only on a plant that has some. The payload's own `dhw_enabled` is
        # the flag the DHW entities' availability already rides on (the
        # mixin above), and on a no-DHW plant the payload still carries the
        # DHW DEFAULTS -- a windows string and the 45.0 minimum -- so
        # publishing them unconditionally made a space-heating plan
        # advertise a hot-water schedule nobody configured (round-5 D12-01,
        # #1237).
        dhw_configured = bool((self._data()).get("dhw_enabled"))
        # plan_kind is emitted even with no plan yet so the card can still find
        # the entity and report *why* it is empty rather than "not found".
        if not plan:
            return {
                "plan_kind": self._plan_kind,
                "manual_override": (self._data()).get("manual_plan"),
                # Published here too: it is a fixed property of the integration,
                # not something derived from a plan, and the card needs it to
                # bound editing before the first plan has arrived.
                "manual_plan_window_hours": MANUAL_PLAN_WINDOW_HOURS,
                # Configuration-derived, so it exists before the first plan
                # does; the card's setup page should not need a solve to draw.
                "setup_topology": self.coordinator.describe_setup(),
                # Likewise the #1269 ranking of unconfigured optional
                # temperature sensors: config plus the live power series,
                # never a solve. Absent when nothing can be ranked.
                **_sensor_advisor_attribute(self.coordinator),
                # Likewise the configured hot-water windows, in the spec
                # grammar, so the schedule editor can be used before a solve
                # -- once there is hot water to schedule (above).
                **(
                    {"dhw_windows_spec": self.coordinator.configured_dhw_windows()}
                    if dhw_configured
                    else {}
                ),
                **_quiet_windows_attributes(self.coordinator, self._data()),  # #1910
                # The currency every cost figure on this device is priced in,
                # published so the dashboard card labels its axis from the
                # integration's own answer rather than guessing from the
                # browser or the HA install.
                "currency": self.coordinator.currency,
                # The projection statement rides the empty path too: the
                # period question is about what the numbers MEAN, and it has
                # the same answer before the first plan as after it.
                "projection": (
                    "planned for the optimization horizon ahead; recomputed "
                    "on every replan. Not a measurement and not accumulated."
                ),
                "horizon_hours": float(
                    (self._data()).get("horizon_hours", 24.0)
                ),
                "wood_fuel": (self._data()).get("wood_fuel"),
            }
        slots = plan.get("slots", [])
        next_slot = None
        if not plan.get("active_now") and slots:
            next_slot = slots[0].get("start")
        elif plan.get("active_now") and len(slots) > 1:
            next_slot = slots[1].get("start")
        data = self._data()
        # The resolved per-day schedule the plan was made against (#1260),
        # straight from the optimizer's predictive info -- None whenever no
        # override is in force, which is what keeps the attribute absent
        # and the payload byte-identical on an unchanged install.
        resolved_spec = (data.get("predictive_info") or {}).get(
            "dhw_windows_resolved"
        )
        return {
            "plan_kind": self._plan_kind,
            "space_blocked": bool(data.get("heat_pump_signals", {}).get("space_blocked")),
            "forecast": plan.get("forecast", []),
            "slots": slots,
            "slot_count": len(slots),
            # Projection, not history: these are what the CURRENT plan is
            # expected to use and cost over the horizon, recomputed on every
            # replan. Stated so the plan sensors and the lifetime
            # accumulators (DHW Cost (lifetime) and friends) cannot be
            # read as the same number with different magnitudes.
            "projection": (
                "planned for the optimization horizon ahead; recomputed on "
                "every replan. Not a measurement and not accumulated."
            ),
            "horizon_hours": float((self._data()).get("horizon_hours", 24.0)),
            "total_energy_kwh": plan.get("total_energy_kwh", 0.0),
            "total_cost": plan.get("total_cost", 0.0),
            "active_now": plan.get("active_now", False),
            "next_slot_start": next_slot,
            # The schedule this plan was made against, so the card's what-if
            # editor can pre-fill from what is really in force rather than
            # from a default that would propose an unasked-for change.
            "day_start_hour": data.get("day_start_hour"),
            "day_end_hour": data.get("day_end_hour"),
            "comfort_temp_day": data.get("comfort_temp_day"),
            "comfort_temp_night": data.get("comfort_temp_night"),
            # The hot-water block, on a plant that has hot water (above).
            # `dhw_windows` is what the plan was made against -- learned
            # windows when none are configured, one day's set of a weekly
            # spec. `dhw_windows_spec` is the configuration itself, in the
            # grammar the config flow and `apply_schedule` accept
            # ("weekdays 06:00-08:30, weekend 08:00-09:30"), which is what
            # the card's schedule editor edits: without it a weekly schedule
            # could neither be shown nor saved without flattening it.
            **(
                {
                    "dhw_windows": data.get("dhw_windows"),
                    "dhw_windows_spec": self.coordinator.configured_dhw_windows(),
                    # #1260: the day-aware schedule this plan resolved
                    # against, per-day overrides folded onto the configured
                    # spec -- what the card's plan-tab band draws. The
                    # editor above keeps `dhw_windows_spec`, the
                    # configuration it writes back; this one is read-only.
                    **_resolved_dhw_attribute(resolved_spec),
                    "dhw_min_temperature": data.get("dhw_min_temperature"),
                    "dhw_setpoint": data.get("dhw_setpoint"),
                    # The ceiling the hot water minimum has to stay under,
                    # computed here rather than in the card so the margin
                    # lives in exactly one place and the card's slider
                    # re-clamps on its own whenever the setpoint is
                    # reconfigured -- a slider whose maximum was fixed at
                    # render time against a stale setpoint is the same class
                    # of bug `_draftRuns` had in v3.2.0.
                    "dhw_min_temperature_max": _dhw_min_ceiling(
                        data.get("dhw_setpoint")
                    ),
                }
                if dhw_configured
                else {}
            ),
            **_quiet_windows_attributes(self.coordinator, data),  # #1910
            # The active manual override (or None). The card reads this to show
            # which slots are pinned and which pins safety had to release.
            "manual_override": data.get("manual_plan"),
            # How far ahead a hand-arranged plan may be pinned, published rather
            # than duplicated in the card so the chart's edit ceiling and the
            # service's expiry default cannot drift apart. If they did, the card
            # would show slots as pinned beyond the point `channel_pins` frees
            # them -- which is the failure this number exists to prevent.
            "manual_plan_window_hours": MANUAL_PLAN_WINDOW_HOURS,
            # The configured topology for the card's setup page (item 33),
            # emitted by the coordinator so the config flow's overview and
            # the card can never disagree about what the system looks like.
            "setup_topology": self.coordinator.describe_setup(),
            # The #1269 sensor ranking, on the populated path too: the same
            # config-derived payload as above, absent when nothing ranks.
            **_sensor_advisor_attribute(self.coordinator),
            # The currency the plan's costs are in (see the no-plan branch).
            "currency": self.coordinator.currency,
            "wood_fuel": data.get("wood_fuel"),
        }


class SpaceHeatingPlanSensor(_PlanSensorBase):
    """Planned space heating slots for the full optimization horizon."""

    _plan_key = "space_plan"
    _plan_kind = "space"

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "space_heating_plan", "plan_space_heating"
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """The plan's attributes, and the current step's why-now drivers
        (R10-WHY-NOW-WIDGET): absent while the plan has none, the card's
        "no data"."""
        attrs = super().extra_state_attributes
        why_now = self._data().get("why_now")
        return {**attrs, "why_now": why_now} if why_now else attrs


class DHWHeatingPlanSensor(_DHWEntityMixin, _PlanSensorBase):
    """Planned DHW heating slots for the full optimization horizon."""

    _plan_key = "dhw_plan"
    _plan_kind = "dhw"

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "dhw_heating_plan", "plan_dhw_heating")


# ---------------------------------------------------------------------------
# Measured electrical draw and observed COP (item 6)
# ---------------------------------------------------------------------------


class MeasuredPowerSensor(PayloadFlagMixin, _PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """The heat pump's actual electrical draw.

    Deliberately named to contrast with "Recommended Power", which is what the
    optimizer is *commanding*. Two sensors on one device that differ only in
    whether they are a plan or a measurement will be confused constantly unless
    the names say which is which.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_suggested_display_precision = 2
    # Requires the opt-in measured-power entity; unavailable for everyone
    # else, so disabled rather than shipped dead (#1335) — the same verdict
    # as the frequency advisor. Existing registry entries keep their state.
    _attr_entity_registry_enabled_default = False

    _payload_path = ("measured_power",)
    _payload_digits = 3

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "measured_power", "measured_power")

    _available_flag = ("measured_power_available",)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        return {
            "recommended_power": commanded_power_kw(data.get("current_action")),
            "house_power": data.get("measured_house_power"),
            "energy_meter": data.get("measured_energy"),
        }


class ObservedCOPSensor(
    _PayloadNumberMixin, _WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase
):
    """COP derived from measured electrical input, not from the nameplate curve.

    Every plan is priced through COP, so an error here is an error in every
    cost the integration reports. With a measured power entity it stops being
    an assumption and becomes an observable.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 2

    _payload_path = ("measured_cop",)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "observed_cop", "learning_observed_cop")

    def _modelled_cop(self, data: Payload) -> float | None:
        model = getattr(self.coordinator, "thermal_model", None)
        if model is None:
            return None
        cop = payload_number(model.compute_cop(data.get("outdoor_temperature", 5.0)))
        return None if cop is None else round(cop, 2)

    @property
    def _waiting_for(self) -> str | None:
        data = self._data()
        if not data.get("measured_power_available"):
            return "measured_power_entity"
        if data.get("cop_observability") == COP_ESTIMATED:
            # R10-HOTFIX-COP-UNMEASURED: a vendor's estimate on either side
            # makes heat over power the vendor's own COP, never a measurement.
            return "metered_inputs"
        if data.get("cop_observability") == COP_NOT_MEASURABLE:
            # #2262: the draw does not follow the plan's ask, so its ratio to
            # the ask is no COP; only a heat reading measures one here.
            return "heat_meter"
        if self._payload_number() is None:
            # A power entity is not a COP: the learner needs the pump to run,
            # against a known outdoor temperature, for long enough to divide.
            return "first_cop_sample"
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        _cop = CONF_COP_SCALE
        return {
            "waiting_for": self._waiting_for,
            _cop: data.get(_cop),
            "cop_samples": data.get("cop_samples"),
            # The latch outlives every later refusal, so its time is part of
            # the reading; the refusal is the latest interval's own code
            # (``span_open``: a heat counter's span still open, not a refusal).
            "measured_at": data.get("measured_cop_at"),
            "last_refusal": data.get("cop_refusal"),
            "observability": data.get("cop_observability"),
            # The same curve the Estimated COP sensor publishes, so observed
            # and modelled can be compared side by side. The previous source,
            # current_action["cop"], is a key nothing ever writes.
            "modelled_cop": self._modelled_cop(data),
            "defrost_derate": data.get("defrost_derate"),
            "defrost_samples": data.get("defrost_samples"),
            "defrost_buckets": data.get("defrost_buckets", []),
        }


# ---------------------------------------------------------------------------
# Energy dashboard statistics (item 15)
# ---------------------------------------------------------------------------


class _AccumulatingSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """Base for the TOTAL_INCREASING accumulators.

    Every monetary sensor in the integration was ``MEASUREMENT``, so none of it
    reached Home Assistant's Energy dashboard and there was no long-term cost
    history. The result was that the integration's central claim — that it
    saves money — was invisible in the one place users look for exactly that.

    The friendly names carry ``(lifetime)`` and the attributes state the
    period outright: a lifetime number that answers to no stated period reads
    as "very high", because nothing says since when (an owner report). The
    plan sensors carry ``(next 24 h)`` for the mirror reason.
    """

    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 2
    _payload_digits = 3
    #: The ledger line this channel books under, for the month attribute.
    _ledger_line: str | None = None
    # ``period`` and ``split_method`` are static documentation strings, byte-
    # identical on all six accumulators. They stay visible in the UI on every
    # accumulator, but the recorder writes them once per accumulating sensor
    # per cycle for nothing — so every accumulator declares them unrecorded
    # and exactly one (TotalCostSensor) keeps them in the recorder (#1462).
    _unrecorded_attributes = frozenset({"period", "split_method", "dhw_split"})

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = {
            # Stated rather than implied: one meter cannot separate two
            # circuits, so the split is apportioned by what the plan asked each
            # circuit to draw.
            "split_method": (
                "apportioned from the planned space/DHW power split; the "
                "total is measured when a power entity is configured"
            ),
            "measured": bool(
                (self._data()).get("measured_power_available")
            ),
            # The period, in words and as a date: "very high" was the owner
            # reading a lifetime figure with no stated period. The date is
            # when this integration started RECORDING (an upgrade states
            # the upgrade day), never a claim about the install itself.
            "period": (
                "lifetime accumulator; never reset. The state is the whole "
                "history, not today's or this month's figure; "
                "this_month_kwh / this_month_cost carry the current month."
            ),
        }
        since = (self._data()).get("energy_totals_counting_since")
        if since:
            attrs["counting_since"] = since
        if self._ledger_line == "dhw":
            attrs.update(dhw_split_attributes(getattr(self.coordinator, "thermal_params", None)))
        if self._ledger_line:
            month = self.coordinator.month_channel_totals(self._ledger_line)
            if month is not None:
                attrs["this_month_kwh"] = round(month[0], 3)
                attrs["this_month_cost"] = round(month[1], 2)
        return attrs


class SpaceEnergySensor(_AccumulatingSensor):
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _payload_path = ("space_energy_kwh",)
    _ledger_line = "space"

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "space_energy", "space_heating_energy"
        )


class DHWEnergySensor(_DHWEntityMixin, _AccumulatingSensor):
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _payload_path = ("dhw_energy_kwh",)
    _ledger_line = "dhw"

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        # Translation key (and so the suggested object id on new installs)
        # moved from hot_water_energy in #174; the unique id did not, so an
        # existing install keeps sensor.…_hot_water_energy and its history.
        super().__init__(coordinator, entry, "dhw_energy", "dhw_energy")


class TotalEnergySensor(_AccumulatingSensor):
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _payload_path = ("total_energy_kwh",)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "total_energy", "total_energy")


class _AccumulatingCostSensor(_AccumulatingSensor):
    """Monetary accumulator.

    Home Assistant only accepts state class ``TOTAL`` for ``MONETARY`` (the
    same rule the price sensor documents), and statistics require a currency
    unit; ``TOTAL_INCREASING`` with no unit made HA reject these sensors'
    long-term statistics — the exact feature the accumulators exist for.
    """

    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry, key: str, translation_key: str) -> None:
        super().__init__(coordinator, entry, key, translation_key)
        self._attr_native_unit_of_measurement = coordinator.currency


class SpaceCostSensor(_AccumulatingCostSensor):
    _payload_path = ("space_cost",)
    _ledger_line = "space"

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "space_cost", "space_heating_cost")


class DHWCostSensor(_DHWEntityMixin, _AccumulatingCostSensor):
    _payload_path = ("dhw_cost",)
    _ledger_line = "dhw"

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        # Moved from hot_water_cost in #174; see DHWEnergySensor.
        super().__init__(coordinator, entry, "dhw_cost_total", "dhw_cost")


class TotalCostSensor(_AccumulatingCostSensor):
    _payload_path = ("total_cost",)
    # The one accumulator that keeps ``period``/``split_method`` in the
    # recorder, so the lifetime explanation is written once per cycle rather
    # than once per accumulating sensor (#1462). See _AccumulatingSensor.
    _unrecorded_attributes = frozenset()

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "total_cost", "cost_total_heating")


# ---------------------------------------------------------------------------
# Closed-loop accuracy (item 11)
# ---------------------------------------------------------------------------


class PredictionAccuracySensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
    """Mean absolute error of the predicted indoor temperature.

    Publishing the *bias* alongside it matters more than the magnitude: an
    absolute error cannot distinguish random noise from a model that is
    consistently half a degree optimistic, and it is the second that indicates
    drift.

    Unavailable until an interval has been scored, like the observed COP and
    the contract comparison (#176): a fresh install has nothing to be accurate
    about yet, and "Unknown" is what a broken sensor shows.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_device_class = _TEMPERATURE_DELTA
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "prediction_accuracy", "prediction_accuracy"
        )

    @property
    def _waiting_for(self) -> str | None:
        accuracy = (self._data()).get("accuracy") or {}
        if payload_number(accuracy.get("temperature_mae")) is None:
            # The tracker scores an interval only once its prediction can be
            # held against what the room actually did.
            return "first_scored_interval"
        return None

    @property
    def native_value(self) -> float | None:
        return _as_float(
            _mapping((self._data()).get("accuracy", {})).get(
                "temperature_mae"
            )
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # T6 #52: the last interval's residual, attributed input by input —
        # accuracy's "how wrong" gets its "why" on the same sensor.
        return self._evidence_attributes("accuracy", "last_diagnosis")


class PredictedIndoorTempSensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
    """The room temperature the plan predicts for the next interval (R9-UX-7).

    The figure the accuracy tracker files and scores an interval later, so
    the recorder keeps what was predicted beside what the indoor sensor read.
    Unavailable while no plan governs the room -- before the first plan, or
    in comfort, boost or off mode -- which is when the tracker files nothing
    either, so history breaks the line instead of drawing a prediction
    nothing acts on; ``waiting_for`` says which.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 1

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "indoor_temp_predicted", "indoor_temperature_predicted"
        )

    @property
    def _waiting_for(self) -> str | None:
        if self.native_value is not None:
            return None
        # No plan yet, or a plan that is not what runs the room this interval.
        plan = _mapping(self._data().get("space_plan"))
        return "plan_not_in_control" if plan.get("forecast") else "first_plan"

    @property
    def native_value(self) -> float | None:
        value = _as_float(predicted_next_room_temp(self.coordinator))
        return None if value is None else round(value, 2)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"waiting_for": self._waiting_for}


#: The model status sensor's states, the enum Home Assistant enforces.
MODEL_STATUS_STATES = ("learning", "learned", "attention")


def _learner_row(data: Mapping[str, Any], value_key: str, field: str, stem: str) -> dict[str, Any]:
    """One learner's published value, its sample count and its learned flag."""
    return {
        field: data.get(value_key),
        "samples": data.get(f"{stem}_samples"),
        "learned": bool(data.get(f"{stem}_learned")),
    }


class ModelStatusSensor(HeatPumpOptimizerSensorBase):
    """What the self-learning estimators believe (R9-UX-7, #1795).

    Reads the learning view the coordinator already publishes. The state
    says whether the heat-loss learner -- the one every plan rests on -- has
    evidence yet, or that the COP health watch has raised an alarm. The
    attributes are one compact row per learner (value, samples, learned),
    recorded; the per-hour gains, the capacity envelope, the system
    identification state and each learner's progress are bulky and change
    every cycle, so they stay out of the recorder and the card reads them live.
    """

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(MODEL_STATUS_STATES)
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _unrecorded_attributes = frozenset(
        {"internal_gains_kw", "capacity_envelope", "system_identification", "learner_progress"}
    )

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "model_status", "learning_model_status")

    @property
    def native_value(self) -> str | None:
        if not self.coordinator.data:
            return None
        data = self._data()
        if _mapping(data.get("cop_health")).get("alarm"):
            return "attention"
        return "learned" if data.get("house_heat_loss_learned") else "learning"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        effective = _as_float(data.get("house_heat_loss_effective"))
        cop_health = _mapping(data.get("cop_health"))
        return {
            # The view publishes kW/°C; W/K is the unit a house is described in.
            "heat_loss_w_per_k": None if effective is None else round(effective * 1000.0, 1),
            "heat_loss": _learner_row(data, "house_heat_loss_scale", "scale", "house_heat_loss"),
            "lower_floor": _learner_row(data, "lower_floor_loss_ratio", "ratio", "lower_floor_loss"),
            "solar_aperture": {
                **_mapping(data.get("solar_aperture")),
                "needed": SOLAR_APERTURE_MIN_SAMPLES,
            },
            "tank_cooling": (
                {
                    "rate_c_per_h": data.get("dhw_cooling_rate"),
                    "samples": data.get("dhw_cooling_samples"),
                    "learned": bool(data.get("dhw_cooling_rate_learned")),
                }
                if data.get("dhw_enabled")
                else None
            ),
            "cop": {
                "scale": data.get("cop_scale"),
                "samples": data.get("cop_samples"),
                "alarm": bool(cop_health.get("alarm")),
                "watched_buckets": cop_health.get("watched_buckets"),
                "cop_observability": data.get("cop_observability"),
                "cop_refusal": data.get("cop_refusal"),
                "measured_cop_at": data.get("measured_cop_at"),
            },
            "internal_gains_kw": data.get("internal_gains_profile"),
            "capacity_envelope": _mapping(data.get("capacity_envelope")).get("buckets"),
            "system_identification": data.get("system_identification"),
            "system_identification_outcome": _sysid_outcome(data.get("system_identification")),
            "learner_progress": data.get("learner_progress"),
            **_pump_max_power(data.get("pump_max_power")),
            **_pump_min_power(data.get("pump_max_power")),
        }


def _pump_max_power(band: Any) -> dict[str, Any]:
    """Which electrical maximum the live plan booked, and why (R10-COP-GATE
    part D)."""
    return _pump_power_end(band, "max", _MAX_ROW, "source", "reason")


def _pump_min_power(band: Any) -> dict[str, Any]:
    """Which electrical minimum the live plan booked, and why
    (R11-OUTSIDE-HONEST-METERED-FLOOR), read off the same stamp."""
    return _pump_power_end(band, "min", _MIN_ROW, "min_source", "min_reason")


#: Each end's evidence row: the attribute key and the stamp key it reads.
_MAX_ROW = {k: k for k in ("configured_max_kw", "planned_max_kw", "learned_max_kw", "samples", "since_s")}
_MIN_ROW = {
    "configured_min_kw": "configured_min_kw", "planned_min_kw": "planned_min_kw",
    "learned_min_kw": "learned_min_kw", "samples": "min_samples",
}


def _pump_power_end(band: Any, end: str, row: dict[str, str], source: str, reason: str) -> dict[str, Any]:
    """One end of the band stamped on the live plan (``draw_range.SolveBand``).
    The source and reason are top-level codes, so the entity's
    ``state_attributes`` translations render them; the evidence rides the
    ``pump_<end>_power`` row. No plan publishes all three as ``None``."""
    b = _mapping(band)
    return {
        f"pump_{end}_power": {k: b.get(v) for k, v in row.items()} if b else None,
        f"pump_{end}_power_source": b.get(source),
        f"pump_{end}_power_reason": b.get(reason),
    }


def _sysid_outcome(view: Any) -> dict[str, Any] | None:
    """The experiment's outcome, compact enough to record (#2808).

    The kind armed, its phase, a freeze holding it, the result's reason and
    the last arm press: the bulky view beside it stays unrecorded, so without
    this row no history says why an arm was refused or what a run did.
    """
    v = _mapping(view)
    if not v:
        return None
    return {
        "kind": v.get("kind"), "phase": v.get("phase"), "held": v.get("held"),
        "reason": _mapping(v.get("result")).get("reason"), "last_attempt": v.get("last_attempt"),
    }


# ---------------------------------------------------------------------------
# Capacity tariff (item 8)
# ---------------------------------------------------------------------------


class MonthlyPeakSensor(PayloadFlagMixin, _PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """The peak level this month's capacity tariff is currently based on."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_suggested_display_precision = 2
    # The capacity tariff is an options-page opt-in that ships off; without
    # it there is no billed peak, so disabled rather than shipped dead
    # (#1335). Existing registry entries keep their state.
    _attr_entity_registry_enabled_default = False

    _payload_path = ("billed_peak_kw",)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "monthly_peak", "cost_monthly_peak_power")

    _available_flag = ("peak_tariff_enabled",)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        out: dict[str, Any] = {
            "month": data.get("peak_month"),
            # Below this a new hour is free: the bill is already set by the
            # peaks already recorded, so keeping power low buys nothing.
            "free_headroom_threshold_kw": data.get("peak_threshold_kw"),
            "projected_peak_kw": data.get("projected_peak_kw"),
            "projected_peak_cost": data.get("projected_peak_cost"),
        }
        # The fuse right-sizing advisor's monthly answer (#3, v4.0.0 T2):
        # whether this house, with the optimizer flattening peaks, would run
        # under the next-smaller main fuse, and at what cost.
        advisor = data.get("fuse_advisor")
        if advisor:
            out["fuse_advisor"] = advisor
        if data.get("outage_recovery_active"):
            out["outage_recovery_active"] = True
        return out


# ---------------------------------------------------------------------------
# PV self-consumption (item 9)
# ---------------------------------------------------------------------------


class PVSurplusSensor(PayloadFlagMixin, HeatPumpOptimizerSensorBase):
    """Forecast solar surplus available to the heat pump."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_suggested_display_precision = 2
    # Deliberately no device class (#305). kWh suggests ENERGY, but Home
    # Assistant's own table (sensor/const.py DEVICE_CLASS_STATE_CLASSES)
    # admits ENERGY only with TOTAL/TOTAL_INCREASING -- consumption meters --
    # and would reject the MEASUREMENT pair on every state write. This is a
    # rolling forecast of what the PV will feed over a horizon, recomputed
    # every cycle: not a meter, and not stored energy either, so
    # ENERGY_STORAGE (see ThermalBatteryEnergySensor, which does measure
    # stored energy) would be a lie told to silence a lint. The Gold rule
    # asks for device classes "where possible"; for a forecast it is not.
    #
    # PV self-consumption is an options-page opt-in that ships off; the
    # surplus forecast is unavailable without it, so disabled rather than
    # shipped dead (#1335). Existing registry entries keep their state.
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "pv_surplus", "solar_surplus_forecast")

    _available_flag = ("pv_enabled",)

    @property
    def native_value(self) -> float | None:
        return _as_float(
            _mapping((self._data()).get("pv", {})).get(
                "forecast_surplus_kwh"
            )
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        attrs = dict(data.get("pv", {}) or {})
        attrs["self_consumed_kwh"] = data.get("pv_self_consumed_kwh")
        return attrs


# ---------------------------------------------------------------------------
# The house as a virtual battery (item 20)
# ---------------------------------------------------------------------------


class ThermalBatterySensor(_MeasuredStoreMixin, HeatPumpOptimizerSensorBase):
    """State of charge of the building fabric and tanks, as a battery.

    Reported against the comfort band rather than against absolute zero:
    energy stored above the minimum acceptable temperature is what is actually
    available, and counting the rest would overstate the asset.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_suggested_display_precision = 1
    # The per-store component list is series-shaped, read by the card from
    # the live coordinator; the recorder gains nothing from writing it each
    # cycle.
    _unrecorded_attributes = frozenset({"components"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "thermal_battery", "thermal_battery_charge"
        )

    @property
    def native_value(self) -> float | None:
        return _as_float(
            _mapping((self._data()).get("battery", {})).get(
                "state_of_charge_percent"
            )
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict((self._data()).get("battery", {}) or {})


class ThermalBatteryEnergySensor(_MeasuredStoreMixin, HeatPumpOptimizerSensorBase):
    """Stored thermal energy available above the comfort floor."""

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    # Stored energy, not consumed energy. ENERGY_STORAGE is the device class
    # for a state of charge in kWh and is the one that accepts MEASUREMENT;
    # plain ENERGY would demand TOTAL/TOTAL_INCREASING and be rejected.
    _attr_device_class = SensorDeviceClass.ENERGY_STORAGE
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "thermal_battery_energy", "thermal_battery_energy"
        )

    @property
    def native_value(self) -> float | None:
        return _as_float(
            _mapping((self._data()).get("battery", {})).get(
                "stored_energy_kwh"
            )
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        battery = (self._data()).get("battery", {}) or {}
        return {
            "usable_capacity_kwh": battery.get("usable_capacity_kwh"),
            "charge_rate_kw": battery.get("charge_rate_kw"),
            "discharge_rate_kw": battery.get("discharge_rate_kw"),
            "hours_of_autonomy": battery.get("hours_of_autonomy"),
            "round_trip_efficiency_6h": battery.get("round_trip_efficiency_6h"),
            # Which stores in the figures above are sensed and which are the
            # thermal model's own estimate. The percentage sensor carries the
            # whole view, so it gets this from `components[].measured`; here
            # the attributes are a hand-picked set and the disclosure has to
            # be picked with them.
            "modelled_components": battery.get("modelled_components"),
        }


# ---------------------------------------------------------------------------
# Learned comfort weight (item 19)
# ---------------------------------------------------------------------------


def valve_throttling(coordinator: Any) -> bool:
    """Whether a throttling mixing valve is configured on this install.

    The configured mode via ``thermal_params``, because the registry asks
    before the first refresh; the payload's copy where a test double has
    only that — ``has_hot_water``'s two paths. ``is_throttling`` answers
    false for no valve and for the passive ``none`` mode alike, so "no
    readout" is one state both ways.
    """
    params = getattr(coordinator, "thermal_params", None)
    if params is not None:
        return is_throttling(getattr(params, "mixing_valve_mode", None))
    return is_throttling(
        (getattr(coordinator, "data", None) or {}).get("mixing_valve_mode")
    )


class _MixingValveGate(HeatPumpOptimizerSensorBase):
    """A mixing-valve readout, gated on a throttling valve being configured.

    On and available exactly where ``is_throttling`` holds (#1644,
    D8-s3-61): the recommendation is computed only under such a mode, so
    the static disabled default this sensor carried kept it hidden from the
    very installs that had the valve, while installs without one got an
    available sensor parked at unknown. The same two-sided shape
    ConfiguredInputMixin and DHWEntityMixin give their opt-in readouts.
    """

    @property
    def entity_registry_enabled_default(self) -> bool:
        return valve_throttling(self.coordinator)

    @property
    def available(self) -> bool:
        return bool(super().available and self.entity_registry_enabled_default)


class ValveTargetRecommendationSensor(
    _PayloadNumberMixin, _MixingValveGate, HeatPumpOptimizerSensorBase
):
    """What to set a dumb mixing valve to, and why.

    Item 29 asks the integration to *recommend* a setting for a valve it
    cannot command. The number alone would invite blind trust, so the
    attributes carry the reasoning and what it costs — a target at the
    comfort ceiling gives up the valve's own overshoot protection. Unknown
    unless a mixing valve mode is configured.
    """

    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_suggested_display_precision = 1
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    _payload_path = ("valve_target_recommendation", "target")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry,
            "valve_target_recommendation", "valve_target_recommendation",
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = self._data()
        rec = data.get("valve_target_recommendation")
        if not isinstance(rec, dict):
            return {}
        return {
            "reason": rec.get("reason"),
            "configured_target": rec.get("configured_target"),
            "mixing_valve_mode": data.get("mixing_valve_mode"),
            "price_ratio": rec.get("price_ratio"),
        }


class ComfortWeightSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """The comfort weight actually in force, learned or configured.

    An invisible self-adjusting objective would be alarming, so the learned
    value, the configured value and the evidence behind the difference are all
    published, and a button resets it.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 2

    _payload_path = ("comfort_weight",)
    _payload_digits = 2

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "comfort_weight", "learning_comfort_weight")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict((self._data()).get("comfort_learning", {}) or {})


class ContractComparisonSensor(
    _PayloadNumberMixin, _WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase
):
    """This month's consumption settled under each contract type (#23).

    The state is the load-profile value: how many SEK/kWh below the month's
    flat-consumer average the optimizer's shifting lands. A household on
    monthly-average spot gains nothing from hourly shifting, and this sensor
    is the proof, either way — which is why the per-contract totals ride
    along as attributes.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 3
    # Meaningful only once a contract comparison is configured and settled;
    # off by default so a fresh install's entity list is not padded with a
    # diagnostic most households never enable.
    _attr_entity_registry_enabled_default = False

    _payload_path = ("contract_comparison", "load_profile_value_per_kwh")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "contract_comparison", "cost_contract_comparison"
        )
        self._attr_native_unit_of_measurement = f"{coordinator.currency}/kWh"

    @property
    def _waiting_for(self) -> str | None:
        data = (self._data()).get("contract_comparison") or {}
        if not data:
            return "contract_comparison_configuration"
        if self._payload_number() is None:
            # The comparison is settled per metered month; a fresh install has
            # the configuration but no month to settle yet.
            return "settled_metered_month"
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        # T6 #40: the latest frozen month's itemised receipt rides on the
        # month-money sensor — the receipt is that comparison, settled.
        return self._evidence_attributes("contract_comparison", "monthly_report")


class PowerHeadroomSensor(PayloadFlagMixin, _PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """How many kW the house can draw right now without new cost (#5).

    ``min(main fuse, capacity threshold) − current house draw``, clamped at
    zero — a number an EV charger's dynamic circuit limit can follow with a
    two-line automation. The per-step horizon headroom rides in attributes,
    along with where the baseline came from: without a house meter the
    figure only sees the heat pump, and pretending otherwise would be worse
    than saying so.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_device_class = SensorDeviceClass.POWER
    _attr_suggested_display_precision = 2
    # Answers only while a main fuse or a capacity tariff bounds the house
    # (coordinator._power_headroom) — both options-page opt-ins that ship
    # off; disabled rather than shipped dead (#1335), the same verdict as
    # its Monthly Peak twin. Existing registry entries keep their state.
    _attr_entity_registry_enabled_default = False

    _payload_path = ("power_headroom", "headroom_kw")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "power_headroom", "cost_power_headroom"
        )

    _available_flag = ("power_headroom", "available")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        data = dict(
            (self._data()).get("power_headroom", {}) or {}
        )
        data.pop("available", None)
        return data


class DHWSetpointAdvisorSensor(_PayloadNumberMixin, _DHWEntityMixin, HeatPumpOptimizerSensorBase):
    """The cheapest hot-water setpoint that still covers the heavy days (#9).

    Read-only by design: it replays candidate setpoints against everything
    the integration has learned — the usage profile, the per-window draw
    quantiles, the tank's own cooling rate, the inlet — and reports what
    each would cost per day. Whether to act on it stays the user's call.

    Wrapped in the DHW gate (#1461): it was the one hot-water sensor outside
    ``_DHWEntityMixin``, so a no-DHW install shipped it enabled-by-default
    while its ``available`` (which needs ``dhw_advisor.recommended_setpoint``)
    was False forever.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    # An absolute tank temperature, so it converts and formats like one: a
    # household on Fahrenheit was reading a bare "52" in a °C-labelled box.
    # MEASUREMENT is the state class DEVICE_CLASS_STATE_CLASSES allows here.
    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    # The advisor sweeps whole-degree candidate setpoints.
    _attr_suggested_display_precision = 0
    # The candidate sweep is series-shaped, read by the card from the live
    # coordinator; the recorder gains nothing from writing it every cycle.
    _unrecorded_attributes = frozenset({"candidates"})

    _payload_path = ("dhw_advisor", "recommended_setpoint")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "dhw_setpoint_advisor", "dhw_setpoint_advisor"
        )

    @property
    def available(self) -> bool:
        data = (self._data()).get("dhw_advisor") or {}
        return bool(
            super().available and data.get("recommended_setpoint") is not None
        )

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict((self._data()).get("dhw_advisor", {}) or {})


class MixedHotWaterSensor(
    PayloadFlagMixin, _PayloadNumberMixin, _DHWEntityMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase
):
    """The tank translated into shower terms (#28).

    ``V·(T_tank − T_inlet)/(40 − T_inlet)`` litres of 40 °C water. "212
    litres of shower water, 26 minutes" answers the question the tank
    temperature never did.

    It is the tank temperature in shower clothes, so it carries the same gate
    (round-2 audit, D8-01). Without one, an install with no tank thermometer
    published 270 litres and 33.8 shower minutes off the ``ThermalState()``
    constructor default of 55.0 °C -- steady across cycles, while DHW
    Temperature beside it was correctly unavailable and the input-problem
    sensor read "ok". That is the default install: the config flow completes
    with no thermometers and hot water on. A litre count carries a
    ``state_class``, so the number was not merely displayed but written to
    long-term statistics.
    """

    #: The reading the litres are computed from; see _MeasuredTemperatureMixin.
    _reading_key = "dhw_temperature"

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfVolume.LITERS
    # A quantity *held*, not a quantity delivered, which is exactly what
    # VOLUME_STORAGE means; VOLUME would invite HA to treat it as throughput.
    _attr_device_class = SensorDeviceClass.VOLUME_STORAGE
    _attr_suggested_display_precision = 0
    # The tank temperature in shower clothes, so the same gate and the same
    # probe-keyed default as DHW Temperature above (#1335, #1542).
    _dhw_probe_slot = CONF_DHW_TEMP_ENTITY

    _payload_path = ("dhw_mixed", "litres_40c")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        # Moved from mixed_hot_water in #174; see DHWEnergySensor.
        super().__init__(
            coordinator, entry, "dhw_mixed_water", "dhw_mixed_water"
        )

    _available_flag = ("dhw_mixed",)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict((self._data()).get("dhw_mixed", {}) or {})


class DHWHeavyDaySensor(HeatPumpOptimizerSensorBase):
    """The learned heavy-day demand per hot-water window (#32/#20).

    State: the largest p90 occurrence energy across the windows — what the
    quantile ready targets are standing on. The per-window reservoir
    counts ride in attributes, so "why is the tank hotter on Saturdays"
    has a visible answer.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 2
    # Stands on the learned per-window draw quantiles, which need weeks of
    # DHW draw evidence few installs collect; disabled until asked for.
    _attr_entity_registry_enabled_default = False
    # Deliberately no device class (#305), same verdict as PVSurplusSensor:
    # this is the largest learned p90 occurrence energy across windows -- an
    # estimate of what a heavy day will draw, recomputed as evidence
    # accumulates -- not a consumption meter (ENERGY demands
    # TOTAL/TOTAL_INCREASING) and not stored energy (ENERGY_STORAGE). Bare
    # kWh + MEASUREMENT is the honest declaration; tests/entities.py pins it.

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "dhw_heavy_day", "dhw_heavy_day_demand"
        )

    @property
    def available(self) -> bool:
        stats = (self._data()).get("dhw_draw_stats") or {}
        return bool(
            super().available
            and any((v or {}).get("events") for v in stats.values())
        )

    @property
    def native_value(self) -> float | None:
        stats = (self._data()).get("dhw_draw_stats") or {}
        values = [
            p90
            for v in stats.values()
            if (p90 := payload_number(v.get("p90_kwh"))) is not None
        ]
        return max(values) if values else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return dict(
            (self._data()).get("dhw_draw_stats", {}) or {}
        )


# ---------------------------------------------------------------------------
# Insight (v4.0.0 T6): #29 narrative, #65 scores, #55 compressor starts
# ---------------------------------------------------------------------------


class PlanNarrativeSensor(HeatPumpOptimizerSensorBase):
    """The plan told in sentences, grouped by reason (#29).

    State: the reason code carrying the most money in the current plan —
    "what is today mostly about". The full narrative rides in attributes,
    both as structured items (for the card) and as rendered lines in the
    HA language, so an automation can speak the plan aloud verbatim.
    """

    # No entity category: this is one of the card's four headline stats
    # (``stat_kind``), with Predicted Savings and Savings Percentage, and the
    # family is either all primary or all Diagnostic. Half of it buried on
    # the device page's Diagnostic side was #175.

    # The state is a reason CODE, so the options are the narrative's own
    # template keys rather than a second list to keep in step: render() skips
    # a code it has no sentence for, but native_value publishes it, and under
    # ENUM an untemplated code raises instead of merely going unsaid (#558 D3).
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = sorted(narrative.TEMPLATES["en"])

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(coordinator, entry, "plan_narrative", "plan_narrative")

    @property
    def native_value(self) -> str | None:
        items = (
            ((self._data()).get("insight") or {})
            .get("narrative", {})
            .get("items")
        ) or []
        if not isinstance(items, list):
            items = []
        for item in items:
            if not isinstance(item, dict):
                continue
            reason = item.get("reason")
            if reason != "idle":
                return reason if isinstance(reason, str) else None
        return "idle" if items else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attrs = dict(
            ((self._data()).get("insight") or {}).get(
                "narrative", {}
            )
            or {}
        )
        # Card headline-stat marker; see PredictedSavingsSensor.
        attrs["stat_kind"] = "plan_narrative"
        return attrs


class OptimizationScoreSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """Envelope, machine and operation graded 0–100 (#65).

    State: the mean of whatever scores have evidence. Each sub-score
    answers a different question — how good is the house, how healthy is
    the machine, how well is it driven — so a low overall points at its
    own cause in the attributes. The price tiles (#39) ride here too:
    they are the operation score's actionable counterpart, "what would a
    different choice cost".
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    # Primary, not Diagnostic: a headline stat; see PlanNarrativeSensor (#175).
    _attr_suggested_display_precision = 1

    _payload_path = ("insight", "scores", "overall")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "optimization_score", "plan_optimization_score"
        )

    # No ``available`` override: with no overall grade the state is
    # ``unknown`` and the attributes stay readable (#2258). The waiting
    # sensors that go unavailable instead (``_WaitsForEvidenceMixin``) lose
    # their attributes there, and the card needs this one's ``reasons`` to
    # say why each part has no grade; ``waiting_for`` names the overall one,
    # which is the "not measured yet, not broken" answer that mixin wants.

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        insight = (self._data()).get("insight") or {}
        scores = insight.get("scores") or {}
        attrs = {
            # Card headline-stat marker; see PredictedSavingsSensor.
            "stat_kind": "optimization_score",
            **scores,
            "price_tiles": insight.get("price_tiles") or {},
        }
        if scores.get("overall") is None:
            # A card headline stat stays enabled for the card, so before the
            # machine or operation sub-score has evidence it names what it
            # waits for instead of reading as feature-dead (#1335): the
            # coordinator's code, never one spelled here.
            attrs["waiting_for"] = _mapping(scores.get("reasons")).get("overall")
        return attrs


class CompressorStartsSensor(PayloadFlagMixin, _PayloadNumberMixin, HeatPumpOptimizerSensorBase):
    """Realised compressor starts, counted from the meter (#55).

    State: lifetime starts. TOTAL_INCREASING, so long-term statistics and
    "starts per day" template sensors come for free. The month's count and
    the wear price each start books ride in attributes — with the default
    replacement cost of 0 the money stays at zero and the counter is pure
    observation.
    """

    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    # Counted from the opt-in measured-power entity (own docstring); the
    # counter is unavailable without it, so disabled rather than shipped
    # dead (#1335). Existing registry entries keep their state.
    _attr_entity_registry_enabled_default = False

    _payload_path = ("insight", "compressor_starts", "lifetime")
    _payload_types = (int,)

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "compressor_starts", "compressor_starts"
        )

    _available_flag = ("measured_power_available",)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        starts = (
            ((self._data()).get("insight") or {}).get(
                "compressor_starts"
            )
        ) or {}
        # Beside the counter it explains, and off the payload the goldens snapshot.
        return {**starts, **duty_switch.starts_attributes(self.coordinator)}


class FrequencyAdvisorSensor(
    _PayloadNumberMixin, _WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase
):
    """What compressor frequency the plan's power asks for (T7 #61).

    State: the recommended Hz for the current commanded power, from the
    learned kW-per-Hz map. In observe mode this sensor IS the product —
    evidence for the go/no-go before any wire is touched; in control mode
    it shows what is being commanded, with the watchdog's stand-down state
    in attributes. Unavailable until a frequency entity is configured.
    """

    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_device_class = SensorDeviceClass.FREQUENCY
    _attr_native_unit_of_measurement = "Hz"
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 1
    # Requires the opt-in compressor frequency entity (T7); unavailable for
    # everyone else, so disabled rather than shipped dead.
    _attr_entity_registry_enabled_default = False

    _payload_path = ("freq_control", "recommended_hz")

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "frequency_advisor", "compressor_frequency_advisor"
        )

    @property
    def _waiting_for(self) -> str | None:
        view = (self._data()).get("freq_control") or {}
        if view.get("mode") in (None, "unconfigured"):
            # A compressor frequency number or sensor: either one configures it.
            return "compressor_frequency_entity"
        if self._payload_number() is None:
            # Observe mode with an entity but no learned kW-per-Hz map yet.
            return "first_frequency_map_sample"
        return None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self._evidence_attributes("freq_control")


#: The price of a consumed kWh the Sensor-Gap Advisor assumes when the
#: payload publishes none (a first cycle after a restart, or an install whose
#: prices have not been read yet). A spot-only figure in the instance
#: currency, so the advisor still ranks instead of dropping both probe rows
#: to zero. Deliberately not the capacity tariff's per-kW price: a kWh priced
#: with that is off by a whole month (#1226).
FALLBACK_ENERGY_PRICE_PER_KWH = 1.0


def _numeric_samples(series: Any) -> list[float]:
    """The number-typed samples of a published power series, holes dropped.

    A rolling window can carry a hole -- a ``None``, or a raw string that
    never parsed -- and every reader of the series (the probe terms and the
    house meter's window peak alike) must see numbers only: raw, the hole
    raises out of ``extra_state_attributes``, or NaN-marks the window and
    ranks its row a silent 0.00. Dropped, the series ranks as its clean
    twin (#1226).
    """
    return [value for value in map(_as_float, series) if value is not None]


def _gap_energy_rate(data: Mapping[str, Any], config: Mapping[str, Any]) -> float:
    """The price of a consumed kWh, with the advisor's documented fallbacks.

    The ledger's recent kWh price first: the row is a monthly figure, and the
    price now moved it by the hour it was read, several-fold within one day
    (#2257 item 6; ``dev/audit/harnesses/r10_advisor_residue.py inbox``).
    A payload with neither it nor a published spot price -- a fresh install,
    or one whose prices have not been read yet -- falls back to the
    fixed contract price and then to a nominal spot figure, so the ranking
    survives it. Never the capacity tariff's per-kW price: a kWh priced with
    that is off by a whole month (D8-01, #1226).
    """
    rate = _as_float(data.get("recent_kwh_price"))
    if rate is None or rate <= 0.0:
        rate = _as_float(data.get("current_price"))
    if rate is None or rate <= 0.0:
        rate = EntryConfig.from_mapping(config).contract_fixed_price
    if rate <= 0.0:
        rate = FALLBACK_ENERGY_PRICE_PER_KWH
    return float(rate)


class _GapTerms(TypedDict):
    """The keyword terms ``rank_sensor_gaps`` takes from the probe series.

    A named shape, not ``dict[str, float]``: unpacked with ``**`` a plain
    float dict could, to the type checker, also supply the ``language`` str.
    """

    outdoor_load_kw: float
    outdoor_hours: float
    outdoor_price: float
    dhw_extra_kwh: float
    dhw_price: float


def _gap_probe_terms(
    config: Mapping[str, Any],
    hp_vals: list[float],
    house_vals: list[float],
    rate: float,
) -> _GapTerms:
    """The COP-miss and DHW-coast inputs, from the series the payload carries.

    With no measured power series there is nothing to price, so every term
    stays 0.0 rather than being invented from an imaginary duty cycle --
    which is also why the advisor against a series-less payload ranks
    nothing. That payload is the measured window `_build_data_dict`
    publishes (#1460), so it is non-empty exactly when a power meter is
    reading; an install with none ranks nothing, and its zero is the absent
    window rather than a priced one. Once
    a series is present the COP terms read the pump load and duty cycle the
    window shows; on an install with hot water (``dhw_enabled_from_config``)
    the DHW term is a month of the tank's usable band, one
    reheat a day at the resolved rate, priced from the configured tank volume
    (``CONF_DHW_TANK_VOLUME``, else the documented ``DEFAULT_DHW_TANK_VOLUME``)
    over the documented ``DEFAULT_DHW_SETPOINT`` - ``DEFAULT_DHW_MIN_TEMP``
    band. That kWh figure is the documented tank sizing, not reheat energy
    observed in a series: the payload carries no DHW series to read one from.
    """
    terms: _GapTerms = {
        "outdoor_load_kw": 0.0,
        "outdoor_hours": 0.0,
        "outdoor_price": 0.0,
        "dhw_extra_kwh": 0.0,
        "dhw_price": 0.0,
    }
    if not (hp_vals or house_vals):
        return terms
    # The COP miss: the pump's mean observed load, standing for a month of
    # the duty cycle the window shows.
    duty = (
        sum(1 for value in hp_vals if value > 0.0) / len(hp_vals)
        if hp_vals
        else 0.0
    )
    # The DHW-coast miss: one reheat of the tank's usable band a day, over a
    # month, at the same resolved rate.
    volume = EntryConfig.from_mapping(config).dhw_tank_volume
    band = float(DEFAULT_DHW_SETPOINT) - float(DEFAULT_DHW_MIN_TEMP)
    terms["outdoor_load_kw"] = sum(hp_vals) / len(hp_vals) if hp_vals else 0.0
    terms["outdoor_hours"] = 24.0 * 30.0 * duty
    terms["outdoor_price"] = rate
    # An install with no hot water has no tank to coast (D8-s1-01): the
    # model's own answer, so the default volume is never priced for it.
    if dhw_enabled_from_config(config):
        terms["dhw_extra_kwh"] = volume * band * WATER_SPECIFIC_HEAT * 30.0
    terms["dhw_price"] = rate
    return terms


class SensorGapAdvisorSensor(HeatPumpOptimizerSensorBase):
    """Rank empty topology slots by estimated extra cost per month (#699)."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_suggested_display_precision = 0
    # The ranked slot list is series-shaped, read by the card from the live
    # coordinator; the recorder gains nothing from writing it each cycle.
    _unrecorded_attributes = frozenset({"gaps"})

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "sensor_gap_advisor", "sensor_gap_advisor"
        )
        self._attr_native_unit_of_measurement = coordinator.currency

    def _gaps(self) -> list[dict[str, Any]]:
        config = self.coordinator.effective_config
        data = self._data()
        # Sanitise once, HERE, so every reader below sees numbers only --
        # the house meter's peak term inside rank_sensor_gaps reads the
        # series too, and a hole left raw there becomes a NaN window (a
        # silently ranked-0.00 row) or raises in numpy (#1226).
        house = _numeric_samples(data.get("house_power_series") or ())
        hp = _numeric_samples(data.get("heat_pump_power_series") or ())
        peak = data.get("peak_tariff") or {}
        return topology.rank_sensor_gaps(
            config,
            house_kw=house,
            hp_kw=hp,
            peak_price=float(peak.get("price_per_kw") or 45.0),
            peak_window=int(peak.get("window_minutes") or 60),
            peak_count=int(peak.get("peaks_averaged") or 3),
            language=self.coordinator.hass.config.language,
            **_gap_probe_terms(
                config,
                hp,
                house,
                _gap_energy_rate(data, config),
            ),
        )

    @property
    def native_value(self) -> float | None:
        gaps = [g for g in self._gaps() if g.get("empty") and g.get("sek_per_month")]
        if not gaps:
            return 0.0
        return float(gaps[0]["sek_per_month"])

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        gaps = self._gaps()
        top = next((g for g in gaps if g.get("empty") and g.get("sek_per_month")), None)
        return {
            "gaps": gaps,
            "top_slot": None if top is None else top.get("key"),
            "feedback_gaps": feedback_gaps(self.coordinator.effective_config),
        }


class WoodBurnAdvisorSensor(_WaitsForEvidenceMixin, HeatPumpOptimizerSensorBase):
    """48 h light/skip advice when the wood furnace is on (#702)."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    # The wood furnace is an options-page opt-in most installs never turn
    # on; the advisor waits for it, so disabled rather than shipped dead
    # (#1335), with the binary twin on the same gate. Existing registry
    # entries keep their state.
    _attr_entity_registry_enabled_default = False

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "wood_burn_advisor", "wood_burn_advisor"
        )

    def _advice(self) -> dict[str, Any]:
        advice = ((self._data()).get("wood_fuel") or {}).get("night_advice")
        return dict(advice) if isinstance(advice, dict) else {}

    @property
    def _waiting_for(self) -> str | None:
        fuel = (self._data()).get("wood_fuel") or {}
        if not fuel.get("ready"):
            return "wood_furnace"
        return None

    @property
    def native_value(self) -> str | None:
        if not self.available:
            return None
        return self._advice().get("text") or "none"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        advice = self._advice()
        return {
            "action": advice.get("action") or "none",
            "when": advice.get("when"),
            "reason": advice.get("reason") or "",
        }


class ModelRestartAdvisorSensor(HeatPumpOptimizerSensorBase):
    """The drift alarm's restart points, recommend-only (R9-DIAG-2S, #1936).

    The state is the ``house_heat_loss_scale`` the advisor recommends: the
    refit while one is on offer, otherwise the scale in use -- nothing to
    change. The attributes carry both restart points for the card's inbox;
    accepting either goes through ``restore_learned_snapshot``.
    """

    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_suggested_display_precision = 3

    def __init__(self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry) -> None:
        super().__init__(
            coordinator, entry, "model_restart_advisor", "model_restart_advisor"
        )

    def _advice(self) -> dict[str, Any]:
        """The advice the cycle took once (``insight.model_restart``).

        Before the first cycle there is none: the scale in use, nothing to
        change, as the advice reads with no alarm.
        """
        data = self._data()
        advice = _mapping(_mapping(data.get("insight")).get("model_restart"))
        if advice:
            return dict(advice)
        scale = _as_float(data.get("house_heat_loss_scale"))
        return {
            "drift_alarm": False,
            "current_scale": None if scale is None else round(scale, 3),
            "refit": None,
            "restore": None,
        }

    @property
    def native_value(self) -> float | None:
        advice = self._advice()
        refit = _as_float(_mapping(advice.get("refit")).get("scale"))
        return refit if refit is not None else _as_float(advice.get("current_scale"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return self._advice()
