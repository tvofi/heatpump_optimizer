"""Two-zone thermal model with DHW tank, each floor heated by radiators or a heated slab.

This module models the thermal dynamics of a house with two heating zones
served by an air-to-water heat pump with a buffer tank, plus a DHW (Domestic
Hot Water) storage tank:

    Zone 1 (Upper Floor) and Zone 2 (Lower Floor), each with its own emitters:
        radiators, into its air (fast), or floor heating, into its slab (slow)
    Buffer Tank: 35L buffer coupling the heat pump to both circuits
    DHW Tank: 200-300L hot water tank with its own thermal dynamics

The thermal dynamics are governed by:

    C_upper * dT_upper/dt = Q_air_upper - Q_loss_upper + Q_inter + Q_solar_upper + Q_internal_upper
    C_lower * dT_lower/dt = Q_air_lower - Q_loss_lower - Q_inter + Q_solar_lower + Q_internal_lower
    C_slab  * dT_slab/dt  = Q_circuit - Q_air, for each floor with a slab
    C_buf   * dT_buf/dt   = Q_hp - Q_circuit_upper - Q_circuit_lower - Q_buf_loss
    C_dhw   * dT_dhw/dt   = Q_hp_dhw - Q_dhw_draw - Q_dhw_loss

Where:
    Q_air = a floor's Q_circuit with radiators, else what its slab passes on
    Q_hp_dhw = heat pump power allocated to DHW heating
    Q_dhw_draw = heat lost from DHW draws (consumption)
    Q_dhw_loss = standby heat loss from DHW tank

Heat loss model includes:
    - Wind speed effect: h_conv = h_base * (1 + wind_sensitivity * wind_speed)
    - Rain effect: multiplier ramps linearly from 0.1 mm/h to full at 2 mm/h
    - Both use FORECASTED values per time step for true predictive control

The model falls back to the original single-zone behaviour when two-zone
parameters are not provided.
"""
from __future__ import annotations

import logging
from functools import lru_cache
import math
from collections.abc import Mapping, Sequence
from dataclasses import astuple, dataclass, field, replace
from functools import partial
from typing import Any, NamedTuple, cast

import numpy as np

from . import const
from . import cop_law
from . import mixing_valve
from . import presets
from .emitters import (
    THERMAL_MASS_FLOOR, Floors, House, ZoneEmitters, buffer_capacity, circuit_nodes, circuit_total, emitter_setup, floor_slabs, heated_by,
    house_emitters, kept_slabs, opened_house, read_fields, split_heat, stepped_nodes, valve_ua,
)
from .valve_store import (
    shifted_flow_set,
    MeteredStep, SecondSource, SourceStep, StepLimits, buffer_loss_kw, combi_net_floored_kw, dhw_coil_debit,
    direct_limits, floor_weighted_room, less_heats, limits_at, metered_step, single_valve_rates,
    source_lifts, source_steps, source_track, tank_charge_rate, two_tank_active, two_zone_lift, valve_flow_set,
    charging_outlet_c, dhw_heat_cap_kw, tanks_coupled, two_tank_coupling_kw, PLUMBING_ANSWERS,
    batch_excess, shared_heat, step_two_zone_excess, two_tank_rates, valve_two_zone_batch, nzone_flow_set, zone_bypasses_valve,
)
from .mixing_valve import MODE_NONE as MIXING_VALVE_MODE_NONE
from .const import (
    WATER_SPECIFIC_HEAT as _WATER_SPECIFIC_HEAT,
    BUFFER_STORE_MIN_VOLUME,
    DEFAULT_HOUSE_THERMAL_MASS,
    DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT,
    DEFAULT_SLAB_THERMAL_MASS,
    DEFAULT_SLAB_HEAT_TRANSFER,
    DEFAULT_HEAT_PUMP_COP_NOMINAL,
    DEFAULT_HEAT_PUMP_MAX_POWER,
    DEFAULT_HEAT_PUMP_MIN_POWER,
    DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE,
    MAX_HEAT_PUMP_COP_PARTLOAD_DERATE,
    DEFAULT_COP_SCALE,
    DEFAULT_UPPER_FLOOR_THERMAL_MASS,
    DEFAULT_LOWER_FLOOR_THERMAL_MASS,
    DEFAULT_UPPER_FLOOR_HEAT_LOSS,
    DEFAULT_LOWER_FLOOR_HEAT_LOSS,
    DEFAULT_LOWER_FLOOR_LOSS_RATIO,
    DEFAULT_INTER_ZONE_TRANSFER,
    POSITIVE_PARAM_FLOOR,
    DEFAULT_RADIATOR_POWER_FRACTION,
    DEFAULT_UPPER_FLOOR_AREA_RATIO,
    DEFAULT_BUFFER_TANK_VOLUME,
    buffer_cooling_rate_bounds,
    default_buffer_cooling_rate,
    DEFAULT_BUFFER_TANK_LOSS,
    DEFAULT_HOUSE_HEAT_LOSS_SCALE,
    DEFAULT_WINDOW_AREA,
    DEFAULT_SOLAR_ORIENTATION_FACTOR,
    DEFAULT_SOLAR_HEAT_GAIN_COEFF,
    DEFAULT_SOLAR_UPPER_FRACTION,
    DEFAULT_DHW_TANK_VOLUME,
    DEFAULT_DHW_SETPOINT,
    DEFAULT_DHW_MIN_TEMP,
    DEFAULT_DHW_DAILY_CONSUMPTION,
    DEFAULT_DHW_COOLING_RATE,
    DHW_COOLING_REFERENCE_DELTA,
    DEFAULT_TANK_ROOM_TEMP,
    DHW_MIXED_USE_TEMP,
    DHW_COOLING_RATE_MIN,
    DHW_COOLING_RATE_MAX,
    DEFAULT_DHW_SCHEDULE_ENABLED,
    DEFAULT_DHW_WINDOWS,
    DEFAULT_DHW_IDLE_MIN_TEMP,
    DEFAULT_DHW_LEGIONELLA_ENABLED,
    DEFAULT_DHW_LEGIONELLA_TEMP,
    DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS,
    DEFAULT_WIND_SENSITIVITY,
    DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER,
    DEFAULT_ECL110_DISPLACE_MIN,
    DEFAULT_ECL110_DISPLACE_MAX,
    DEFAULT_ECL110_PID_TIME_CONSTANT,
    DEFAULT_WOOD_TANK_VOLUME,
    DEFAULT_DHW_WOOD_COIL_ENABLED,
    DEFAULT_DHW_INLET_TEMP,
    DHW_WOOD_COIL_EFFECTIVENESS,
    TOPOLOGY_NO_VALVE,
    TOPOLOGY_SINGLE_TANK_VALVE,
    TOPOLOGY_TWO_TANK_4WAY,
    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
    WOOD_TANK_MAX_TEMP,
    HEAT_LOSS_MAX_SOLAR_W_M2,
    topology_layout_valid,
)
from .flow_lift import FLOW_SUPPLY_MAX_C, charge_offset_priors, curve_supply_temp
from .entry_config import SINGLE_ZONE_HOUSE_FIELDS as SINGLE_ZONE_HOUSE_FIELDS, TWO_ZONE_FIELDS as TWO_ZONE_FIELDS, EntryConfig, two_zone_from_config as two_zone_from_config
from .const import finite_float, typed_number
from .room_source import configured as room_source_configured
from .wood_fuel import wood_furnace_on
from .zone_groups import ZoneGroupSpec, legacy_zone_groups, zone_loss
from .zone_physics import (
    EULER_MONOTONE_MAX_RATIO, PumpHeat, WalkTrail, copy_state_with, first_row, house_tracks, simulate_nzone, step_implicit_nzone, step_legacy_two_zone,
)
from .dhw_schedule import (
    DHWWindowError,
    FULL_DAY,
    Window,
    overlap_fraction,
    parse_day_overrides,
    parse_weekly_windows,
    parse_windows,
)

_LOGGER = logging.getLogger(__name__)

# Specific heat capacity of water: ~0.00116 kWh/(liter·°C).
# Defined in `const` because the tank-geometry helpers there need it too, and
# re-exported here so the many uses below read unchanged.
WATER_SPECIFIC_HEAT: float = _WATER_SPECIFIC_HEAT

# Physical floor for the thermal-mass stores the per-step model divides by.
# 0.1 kWh/°C is about 90 litres of water — already implausibly small for a
# room, a slab or a floor; anything below it is a typo or a bad service
# write, and as a divisor it turns the objective into inf/NaN. Enforced once
# at the parameter boundary (``ThermalParameters.clamp``) so the simulate
# steps can keep dividing without per-call guards.

# Combi tank (#3225, R10-COMBI-TANK): one store of heating water serves the
# space circuit and hot water through an exchanger whose effectiveness is
# eps = (T_tap - T_in) / (T_store - T_in). The defaults are const.py's
# internal-coil preset; a value below the floor is no real exchanger, and the
# floor keeps the tap-to-store transform's divisor finite.
COMBI_DHW_EFFECTIVENESS_FLOOR: float = 0.1


def _holiday_dhw_windows(config: Mapping[str, Any]) -> list[Window] | None:
    spec = config.get(const.CONF_HOLIDAY_DHW_WINDOWS)
    if not spec:
        return None
    try:
        return parse_windows(spec)
    except DHWWindowError:
        return None


def _flow_curve_values(config: Mapping[str, Any], cop_flow_carnot: bool) -> dict[str, Any]:
    """#1067: ``from_config``'s flow-curve fields, kept out of its complexity.

    The lift is for a plant with no valve. Behind a throttling valve the tank
    temperature already is the flow the Carnot term prices, and a second,
    curve-derived flow would price the same lift twice -- so the option is
    refused there, here as well as on the options page, because a stored
    value can predate a valve.
    """
    enabled = bool(
        config.get(
            const.CONF_FLOW_CURVE_COP_ENABLED, const.DEFAULT_FLOW_CURVE_COP_ENABLED
        )
    )
    return {
        "flow_curve_cop": enabled and not cop_flow_carnot,
        "flow_curve_indoor_target": EntryConfig.from_mapping(config).target_temperature,
    }

@dataclass
class ThermalParameters:
    """Parameters for the two-zone thermal model with DHW."""

    room_thermal_mass: float = DEFAULT_HOUSE_THERMAL_MASS
    slab_thermal_mass: float = DEFAULT_SLAB_THERMAL_MASS
    heat_loss_coefficient: float = DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT
    # Learned dimensionless correction applied to every house heat loss
    # coefficient (single-zone and both two-zone floors). The configured
    # coefficients stay as the user entered them; this carries what the
    # coordinator has observed about the real building.
    house_heat_loss_scale: float = DEFAULT_HOUSE_HEAT_LOSS_SCALE
    slab_heat_transfer: float = DEFAULT_SLAB_HEAT_TRANSFER

    # --- Two-zone parameters ---
    upper_floor_thermal_mass: float = DEFAULT_UPPER_FLOOR_THERMAL_MASS  # kWh/°C
    lower_floor_thermal_mass: float = DEFAULT_LOWER_FLOOR_THERMAL_MASS  # kWh/°C
    upper_floor_heat_loss: float = DEFAULT_UPPER_FLOOR_HEAT_LOSS  # kW/°C
    lower_floor_heat_loss: float = DEFAULT_LOWER_FLOOR_HEAT_LOSS  # kW/°C
    # Learned redistribution between the zones (item 31). 1.0 is the configured
    # split; the learner only moves it when a real lower-floor sensor exists.
    lower_floor_loss_ratio: float = DEFAULT_LOWER_FLOOR_LOSS_RATIO

    # The configured zone groups (CONF_ZONE_GROUPS), in the order every zone
    # array has. None: one zone or two floors, as the fields above say. The ratios
    # are each group's learned share of the house's loss.
    zone_groups: tuple[ZoneGroupSpec, ...] = ()
    zone_loss_ratios: tuple[float, ...] = ()

    # --- Mixing valve and the buffer tank as a store (items 27/29) ---------
    #
    # `none` is the default and keeps the existing `draw == supply` identity,
    # which is *correct* for a system with no valve: whatever the pump makes
    # goes straight to the emitters. This is an added branch, not a fix.
    mixing_valve_mode: str = MIXING_VALVE_MODE_NONE
    valve_write_configured: bool = False
    # Indoor temperature the valve regulates to. 0.0 means "not configured",
    # and the comfort ceiling below is used instead — which is also what the
    # dumb-valve recommendation says to set a real valve to.
    mixing_valve_target: float = 0.0  # °C
    # The user's configured comfort maximum, carried here so the valve target
    # can genuinely default to "the top of the comfort band" as documented.
    # The previous fallback was `house_temp + 1.0` — a target that recedes
    # 1 K above wherever the house currently is, so the default valve never
    # throttled: the house overheated (29 °C in the release-notes scenario)
    # and the tank could not charge at all.
    comfort_ceiling: float = 23.0  # °C
    # Flow-to-zone difference the emitters are sized for, used to back an
    # emitter UA out of the nameplate output so the throttled branch reproduces
    # today's delivery at the design point rather than inventing a new balance.
    emitter_design_delta_t: float = 15.0  # K
    #: How far the house's tank moved its emitters from that nameplate figure (0) to the one sized
    #: on its loss (1): ``emitter_evidence`` learns it, ``emitters.emitter_circuits`` spends it.
    emitter_evidence: float = 0.0
    #: Open fraction of valve-side emitters during replay (``zone_learning.replay_params``, section 9).
    emitter_open_part: float = 1.0
    #: Learned per-zone emitter strength multipliers from ``emitter_learning`` (empty: inert).
    emitter_output: tuple[tuple[str, float], ...] = ()
    #: Per-zone ``water_moves`` overrides during replay or live circulation stop (empty: all move).
    zone_water_moves: tuple[tuple[str, bool], ...] = ()
    #: Per-group calling fraction during throttled replay (empty: fall back to ``emitter_open_part``).
    zone_open_parts: tuple[tuple[str, float], ...] = ()
    #: In-memory outlet-measured valve curve shift, K (Part 4, applied only when rooms < target).
    valve_curve_shift_k: float = 0.0
    #: The emitter answers as given; None: never answered, and no default stands in.
    upper_floor_emitter: str | None = None
    lower_floor_emitter: str | None = None
    zone_emitters: ZoneEmitters = ()  # the zones listed with their kinds; any other has the one its answer names
    still_fans: tuple[str, ...] = ()  # the zones whose fan convectors stand now: read each cycle, never planned on
    heated_area_m2: float = const.DEFAULT_HEATED_AREA  # sizes a heated upper floor's slab
    #: What a fit scaled the stored slab's mass and transfer by; the upper slab takes the same.
    upper_slab_fit: tuple[float, float] = (1.0, 1.0)
    second_source: bool = False  # on the flow or in a room
    valve_flow_written: bool = False  # the plan's flow target is what the valve is written with

    def __post_init__(self) -> None:
        # Every construction path — ``from_config``, snapshots, tests — runs
        # through here, so the divisor floor holds from birth. Post-init
        # writes call ``clamp`` again at their own chokepoint (the
        # ``set_thermal_parameters`` service builds a replacement snapshot).
        self.clamp()

    def clamp(self) -> None:
        """Enforce the physical floor on every thermal-mass divisor.

        The per-step simulate functions divide by these four stores raw; a
        zero or near-zero value from config or a service write would put
        inf/NaN inside the objective. One boundary owns the guard so the
        divisions stay unguarded.
        """
        for name in (
            "room_thermal_mass",
            "slab_thermal_mass",
            "upper_floor_thermal_mass",
            "lower_floor_thermal_mass",
        ):
            try:
                value = float(getattr(self, name))
            except (TypeError, ValueError):
                value = THERMAL_MASS_FLOOR
            if not np.isfinite(value) or value < THERMAL_MASS_FLOOR:
                value = THERMAL_MASS_FLOOR
            setattr(self, name, value)
        self.zone_groups = tuple(replace(
            g, thermal_mass_kwh_per_k=max(g.thermal_mass_kwh_per_k, THERMAL_MASS_FLOOR),
            slab_mass_kwh_per_k=max(g.slab_mass_kwh_per_k, THERMAL_MASS_FLOOR) if g.emitter_kind == "slab" else 0.0,
        ) for g in self.zone_groups)
        if len(self.zone_loss_ratios) != len(self.zone_groups):
            self.zone_loss_ratios = (1.0,) * len(self.zone_groups)

        # Neither of these is a divisor -- 0 does not produce inf/NaN, it
        # produces a house with no windows or two zones with no coupling,
        # which is not a real building. The service schema rejects 0
        # here, as the options pages do; this closes the gap for the two
        # paths that never go through it: a value stored before validation
        # existed, and one carried forward across a restart (D6-03, #274).
        # NOT a restored snapshot -- snapshots.py stores learner payloads,
        # never these fields, so saying so would name the wrong mechanism.
        for name in ("inter_zone_transfer", "window_area"):
            try:
                value = float(getattr(self, name))
            except (TypeError, ValueError):
                value = POSITIVE_PARAM_FLOOR
            if not np.isfinite(value) or value < POSITIVE_PARAM_FLOOR:
                value = POSITIVE_PARAM_FLOOR
            setattr(self, name, value)
        self.cop_partload_derate = _partload_derate(self.cop_partload_derate, self)

    @property
    def buffer_is_store(self) -> bool:
        """Whether the buffer tank is worth planning around as a store.

        Needs both a valve (or nothing can charge it) and enough volume to
        matter: the default 35 L tank holds less than one optimizer step of
        heat, and letting the terminal credit see it would have the solver
        planning around noise. The physics stay modelled either way.
        """
        return (
            mixing_valve.is_throttling(self.mixing_valve_mode)
            and self.buffer_tank_volume >= BUFFER_STORE_MIN_VOLUME
        )
    # The tank's safe ceiling. In the model this clamps the state; in the
    # optimizer it must become a hard constraint, because comfort and tank
    # limits there are soft penalties and the solver would plan to boil it.
    buffer_max_temp: float = 70.0  # °C
    # Combi tank (#3225): hot water is drawn from the buffer store through an
    # exchanger of effectiveness eps holding `combi_potable_volume_l` litres.
    dhw_combi_tank_enabled: bool = const.DEFAULT_DHW_COMBI_TANK_ENABLED
    combi_dhw_effectiveness: float = const.DEFAULT_COMBI_DHW_EFFECTIVENESS
    combi_potable_volume_l: float = const.DEFAULT_COMBI_POTABLE_VOLUME_L
    dhw_combi_legionella_force: bool = const.DEFAULT_DHW_COMBI_LEGIONELLA_FORCE

    @property
    def combi_tank_active(self) -> bool:
        """Whether the DHW tank is the buffer store (R10-COMBI-TANK)."""
        return (
            self.dhw_combi_tank_enabled and self.dhw_enabled
            and self.buffer_is_store and not self.dhw_coil_active
        )

    @property
    def legionella_cycle_active(self) -> bool:
        """The flag's one behaviour read: a combi store at or under the potable limit runs no cycle unless forced."""
        return self.dhw_legionella_enabled and (
            not self.combi_tank_active
            or self.combi_potable_volume_l > const.COMBI_LEGIONELLA_POTABLE_LIMIT_L
            or self.dhw_combi_legionella_force
        )

    @property
    def buffer_store_volume(self) -> float:
        """Store litres, combi's potable water included; off, no predicate per step."""
        if self.dhw_combi_tank_enabled and self.combi_tank_active:
            return self.buffer_tank_volume + self.combi_potable_volume_l
        return self.buffer_tank_volume

    @property
    def dhw_store(self) -> DhwStore:
        """The store every DHW recursion integrates: ``dhw_store_of``."""
        return dhw_store_of(self)

    # --- Two-tank topology (issue #40) --------------------------------------
    #
    # Whether a wood-tank probe is configured (top or bottom entity).
    # Deliberately stricter than the diagram's "wood present": the two-tank
    # model activates only when it can be initialized from a real
    # measurement, never from a flue switch alone.
    wood_tank_configured: bool = False
    # Shares the detector's config key (CONF_WOOD_TANK_VOLUME) — one number
    # for one physical tank, no migration.
    wood_tank_volume: float = DEFAULT_WOOD_TANK_VOLUME  # liters
    # The DHW tank refills through a coil in the wood tank (v3.15.1).
    dhw_wood_coil_enabled: bool = DEFAULT_DHW_WOOD_COIL_ENABLED

    @property
    def dhw_coil_active(self) -> bool:
        """Whether DHW refill water is preheated by the modelled wood tank.

        Requires the option, hot water, and the two-tank model — the
        preheat is a function of a real wood-tank temperature, so without
        the modelled tank there is nothing sound to compute it from.
        """
        return (
            self.dhw_wood_coil_enabled
            and self.dhw_enabled
            and self.two_tank_modelled
        )

    # The user's stored layout choice (v3.16.0, CONF_TOPOLOGY_LAYOUT).
    # None = derive the default below, which is every pre-editor install.
    topology_layout_override: str | None = None

    #: Memo for `topology_layout`, keyed on its inputs like the UA caches:
    #: the step function asks `two_tank_modelled`/`slab_fed_direct` once
    #: per step, a few million times per solve, and re-deriving a constant
    #: there is the exact mistake the buffer-UA profiling found.
    _layout_cache: tuple[tuple[Any, ...], str] | None = field(
        default=None, init=False, repr=False, compare=False
    )

    @property
    def topology_layout(self) -> str:
        """The hydronic layout key this configuration resolves to.

        A stored choice wins when it is still honest for the configuration
        (``topology_layout_valid`` — the same predicate the apply_topology
        service enforces at write time, so a key can only stop being valid
        when the configuration changes underneath it, and then it falls
        back to the derived default rather than erroring). Everything that
        needs "is the two-tank model active" reads ``two_tank_modelled``
        below — one home for the gating, as the config flow, the
        coordinator and ``describe_setup`` must all agree.
        """
        key = (
            self.topology_layout_override,
            self.mixing_valve_mode,
            self.two_zone_enabled,
            self.wood_tank_configured,
            self.zone_groups,
        )
        cached = self._layout_cache
        if cached is not None and cached[0] == key:
            return cached[1]
        throttling = mixing_valve.is_throttling(self.mixing_valve_mode)
        if self.nzone_active and throttling and zone_bypasses_valve(self):
            value = TOPOLOGY_VALVE_UPPER_DIRECT_SLAB
        elif self.topology_layout_override and topology_layout_valid(
            self.topology_layout_override,
            two_zone=self.several_zones,
            throttling=throttling,
            wood_probe=self.wood_tank_configured,
        ) and not (self.nzone_active and self.topology_layout_override == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB):
            value = self.topology_layout_override
        elif not throttling:
            value = TOPOLOGY_NO_VALVE
        elif self.several_zones and self.wood_tank_configured:
            value = TOPOLOGY_TWO_TANK_4WAY
        else:
            value = TOPOLOGY_SINGLE_TANK_VALVE
        self._layout_cache = (key, value)
        return value

    @property
    def two_tank_modelled(self) -> bool:
        """Whether the wood tank is simulated as its own store."""
        return self.topology_layout == TOPOLOGY_TWO_TANK_4WAY

    @property
    def slab_fed_direct(self) -> bool:
        """Whether the slab circuit bypasses the valve (v3.16.0 layout).

        The layout the pre-v3.14.1 drawing showed, and some houses have:
        the valve throttles a radiator circuit while a slab drinks raw
        tank water. Its validity predicate excludes a wood probe, so this
        can never be true together with ``two_tank_modelled``.
        """
        return self.topology_layout == TOPOLOGY_VALVE_UPPER_DIRECT_SLAB

    @property
    def wood_tank_thermal_mass(self) -> float:
        """Thermal mass of the wood tank in kWh/°C."""
        return self.wood_tank_volume * WATER_SPECIFIC_HEAT
    # Carnot-derived COP penalty for charging hot. Off keeps `compute_cop`
    # exactly as it was. Without it, storing heat at 70 °C appears to cost the
    # same per kWh as delivering it at 35 °C, so storage looks free.
    cop_flow_carnot: bool = False
    cop_flow_reference_temp: float = 35.0  # °C
    #: #1067: on a DIRECT plant, price the same Carnot lift at the supply the
    #: weather curve implies (``flow_lift.curve_supply_temp``) plus the
    #: learned ``flow_curve_bias``. ``from_config`` never sets this together
    #: with ``cop_flow_carnot``; a valve's tank temperature is the flow there.
    flow_curve_cop: bool = False
    flow_curve_bias: float = 0.0  # K, pushed per cycle by the coordinator
    flow_curve_indoor_target: float = 21.0  # °C, the curve's indoor target
    #: The pump's outlet above the store it charges, K (``valve_store.charging_outlet_c``):
    #: the space buffer's and the hot-water tank's, priors from ``flow_lift.charge_offset_priors``,
    #: learned values pushed per cycle by the coordinator; 0 prices the store itself.
    charge_offset_space_k: float = 0.0
    charge_offset_dhw_k: float = 0.0
    #: The pump's maximum outlet temperature, °C, a machine rating; None: no ceiling.
    pump_max_outlet_c: float | None = None
    #: The heating-flow ceiling (°C) from ``configured_flow_heat_c``, capping unvalved direct delivery.
    flow_heat_c: float = const.DEFAULT_FLOW_HEAT_C
    #: Two-tank plumbing answers (``two_tank_4way``, R11-OWNER-TWO-TANK-COUPLING-COP), as
    #: apply_topology stored them: ``CONF_TANK_COUPLING`` and ``CONF_PUMP_INLET``; None: unanswered.
    tank_coupling: str | None = None
    pump_inlet: str | None = None
    #: The coupling's learned share of the pump's flow, 0-1; None: ``valve_store.coupling_phi``'s prior.
    coupling_phi: float | None = None
    inter_zone_transfer: float = DEFAULT_INTER_ZONE_TRANSFER  # kW/°C
    radiator_power_fraction: float = DEFAULT_RADIATOR_POWER_FRACTION  # 0-1, the upper floor's part of the heat
    #: Share of the heated area on the upper floor; splits internal gains.
    upper_floor_area_ratio: float = DEFAULT_UPPER_FLOOR_AREA_RATIO

    # Buffer tank
    buffer_tank_volume: float = DEFAULT_BUFFER_TANK_VOLUME  # liters
    buffer_tank_heat_loss: float = DEFAULT_BUFFER_TANK_LOSS  # kW/°C, legacy
    # Standby cooling in °C/h at the same reference ΔT used for the DHW tank.
    # Like the DHW rate this is stated as an observable so it can be learned
    # from a buffer tank temperature sensor; the UA the simulation needs is
    # derived from it. When ``buffer_cooling_rate`` is set the derived UA wins
    # over the legacy ``buffer_tank_heat_loss``.
    #
    # 0.0 means "not known yet, derive a prior from the tank's size". It cannot
    # be a fixed default because the right rate depends on the volume, and it is
    # resolved in the property rather than in __post_init__ so that changing the
    # volume at runtime still produces a sensible prior.
    buffer_cooling_rate: float = 0.0  # °C/h

    window_area: float = DEFAULT_WINDOW_AREA  # m²
    solar_orientation_factor: float = DEFAULT_SOLAR_ORIENTATION_FACTOR
    solar_heat_gain_coefficient: float = DEFAULT_SOLAR_HEAT_GAIN_COEFF
    solar_upper_fraction: float = DEFAULT_SOLAR_UPPER_FRACTION

    # DHW tank parameters
    dhw_tank_volume: float = DEFAULT_DHW_TANK_VOLUME  # liters
    dhw_setpoint: float = DEFAULT_DHW_SETPOINT  # °C "ready" temp at window start
    dhw_min_temp: float = DEFAULT_DHW_MIN_TEMP  # °C usable min inside windows
    dhw_daily_consumption: float = DEFAULT_DHW_DAILY_CONSUMPTION  # liters/day
    # Standby cooling in °C/h at the reference condition (45 °C tank, 20 °C
    # ambient). This is the parameter the coordinator learns; the UA value the
    # simulation needs is derived from it and the tank's thermal mass.
    dhw_cooling_rate: float = DEFAULT_DHW_COOLING_RATE  # °C/h

    dhw_schedule_enabled: bool = DEFAULT_DHW_SCHEDULE_ENABLED
    dhw_windows: list[Window] = field(default_factory=list)
    #: The seven-day window structure when the configured spec carries day
    #: selectors (weekly windows, owner request #3); None when it does not,
    #: which is every spec written before the feature and the common case.
    #: ``dhw_windows`` above is always the merged every-day view, so every
    #: existing consumer keeps working unchanged; day-aware consumers ask
    #: this instead.
    dhw_weekly_windows: list[list[Window]] | None = None
    #: Per-weekday override windows (#1260), from the ``dhw_windows_<day>``
    #: keys. None when the feature is off or every field is empty; a None
    #: entry is a day inheriting the rest of the chain. Resolution order,
    #: applied by ``dhw_schedule.windows_for_day``: this entry, then the
    #: holiday overlay below, then the default spec's own structure.
    dhw_day_windows: list[list[Window] | None] | None = None
    #: Holiday-profile windows (#700). None unless the user stored a spec.
    dhw_holiday_windows: list[Window] | None = None
    dhw_idle_min_temp: float = DEFAULT_DHW_IDLE_MIN_TEMP  # °C outside windows

    dhw_legionella_enabled: bool = DEFAULT_DHW_LEGIONELLA_ENABLED
    dhw_legionella_temp: float = DEFAULT_DHW_LEGIONELLA_TEMP  # °C
    dhw_legionella_interval_days: float = DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS

    # --- Hot water, v4.0.0 T3 ------------------------------------------
    # The cold-water inlet (annual mean): the one default `from_config` and
    # the options flow also read, so moving it moves every site at once.
    dhw_inlet_temp: float = DEFAULT_DHW_INLET_TEMP  # °C
    tank_room_temp: float = DEFAULT_TANK_ROOM_TEMP  # °C air every tank loses standby heat to (#1741)
    buffer_room_current: float | None = None  # °C, this cycle's buffer-room probe; read ``buffer_room_temp``
    #: Seasonal swing amplitude, °C; 0 keeps the inlet constant year-round.
    dhw_inlet_seasonal_amplitude: float = 0.0
    #: The inlet the coordinator resolved for "now" (live sensor, or the
    #: seasonal model). None means the configured annual mean — which is
    #: how every pre-T3 install behaves.
    dhw_inlet_current: Any = None
    #: Fraction of drain heat a greywater recovery unit gives back (#3
    #: of the draw energy chain); 0 = none installed.
    greywater_recovery: float = 0.0
    #: #20: learned per-window ready energies in kWh, keyed by the demand
    #: window's label. None (the default) keeps the mean-profile targets.
    dhw_window_ready_energy: Any = None
    #: #47: the legionella cycle may shop for a cheap day inside its
    #: interval. The price ceiling is set per solve by the coordinator
    #: from the learned prior's expected daily minimum; None = inelastic.
    dhw_elastic_legionella_enabled: bool = False
    dhw_legionella_min_interval_days: float = 5.0
    dhw_legionella_price_ceiling: Any = None
    #: Extra headroom above dhw_legionella_temp for coarse tank sensors (K).
    dhw_cycle_headroom_c: float = 0.0
    #: T4a #11 (gated): extra readiness the coordinator asks for when the
    #: immersion element keeps rescuing late tanks, °C. 0 = inert.
    dhw_ready_margin_c: float = 0.0
    #: T4b #36 (gated): learned scale on the modelled solar aperture.
    #: 1.0 = inert; set per solve by the coordinator when the flag is on.
    solar_aperture_scale: float = 1.0
    #: T4b #53 (gated): learned per-hour internal gains, kW, 24 entries.
    #: None = the flat ``internal_gains`` constant, byte-inert.
    internal_gains_profile: Any = None

    # Weather sensitivity parameters (configurable)
    wind_sensitivity: float = DEFAULT_WIND_SENSITIVITY  # fraction per m/s
    rain_heat_loss_multiplier: float = DEFAULT_RAIN_HEAT_LOSS_MULTIPLIER  # multiplier

    ecl110_displace_min: float = DEFAULT_ECL110_DISPLACE_MIN
    ecl110_displace_max: float = DEFAULT_ECL110_DISPLACE_MAX
    ecl110_pid_time_constant_hours: float = DEFAULT_ECL110_PID_TIME_CONSTANT

    cop_nominal: float = DEFAULT_HEAT_PUMP_COP_NOMINAL
    cop_reference_temp: float = 7.0  # °C
    max_electrical_power: float = DEFAULT_HEAT_PUMP_MAX_POWER  # kW
    min_electrical_power: float = DEFAULT_HEAT_PUMP_MIN_POWER  # kW
    cop_partload_derate: float = DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE
    # Learned multiplicative correction to the modelled COP curve. 1.0 leaves
    # the nameplate-derived curve untouched; the coordinator moves it when
    # measured power or heat-counter evidence makes efficiency observable.
    cop_scale: float = DEFAULT_COP_SCALE
    # #4002: the user's performance map (cop_law.CopMap). ``None`` prices the
    # nameplate curve and the flow lift; a map replaces both, not the scale.
    cop_map: Any = None
    # Learned capacity/efficiency derate as a function of outdoor temperature
    # and humidity — see ``defrost.py``. ``None`` means no derate is applied.
    defrost_derate: Any = None
    # Current outdoor relative humidity, used to select the derate bucket when
    # a caller does not pass one explicitly.
    #
    # Carried on the parameters rather than threaded through every
    # ``compute_cop`` call because the humidity dimension of the derate is a
    # single coarse split (dry versus humid), and a 24-hour horizon rarely
    # crosses it. Threading a per-step array through the whole simulation to
    # resolve a binary bucket would be a lot of plumbing for no accuracy. The
    # learner records the humidity that was actually present when it observed
    # an interval, so lookup and learning agree on what "now" means.
    ambient_humidity: Any = None

    # Internal gains (kW) - baseline heat from occupancy, appliances, etc.
    internal_gains: float = 0.3

    two_zone_enabled: bool = False

    dhw_enabled: bool = False

    # Learned/adjustable DHW usage profile (hourly multipliers, avg ~= 1.0)
    dhw_hourly_draw_pattern: list[float] = field(
        default_factory=lambda: DHW_HOURLY_DRAW_PATTERN.copy()
    )

    @property
    def lower_floor_heat_loss_learned(self) -> float:
        """The lower zone's loss after the learned redistribution.

        Every consumer of the *dynamics* must go through this rather than the
        raw configured value, or the learner would fit a number the model never
        actually uses.
        """
        return self.lower_floor_heat_loss * self.lower_floor_loss_ratio

    @property
    def nzone_active(self) -> bool:
        """Whether the house runs its configured zone groups, whatever its other zone settings say."""
        return self.zone_groups != ()

    @property
    def two_floors(self) -> bool:
        """Whether the house runs the upper and the lower floor: two zones, and no zone groups."""
        return self.two_zone_enabled and not self.zone_groups

    @property
    def several_zones(self) -> bool:
        """Whether the house has more than one heated zone: its groups, or its two floors."""
        return len(self.zone_groups) > 1 if self.zone_groups else self.two_zone_enabled

    @property
    def zone_heat_losses(self) -> tuple[float, ...]:
        """Each zone group's loss after the learned redistribution, kW/°C: its
        share of the house's configured loss, before the learned scale."""
        return tuple(base * ratio for base, ratio in zip(self.zone_loss_bases, self.zone_loss_ratios))

    @property
    def zone_loss_bases(self) -> tuple[float, ...]:
        """Each zone group's share of the house's configured loss, kW/°C: what its learned ratio multiplies."""
        house = (self.upper_floor_heat_loss + self.lower_floor_heat_loss if self.two_zone_enabled
                 else self.heat_loss_coefficient)
        shares = sum(g.ua_share for g in self.zone_groups)
        return tuple(house * g.ua_share / shares for g in self.zone_groups)

    @property
    def house_heat_loss_base(self) -> float:
        """The whole house's configured loss, kW/°C, before the learned scale.

        Both zones with the learned split where there are two, so a figure
        built on it is the loss the dynamics actually use.
        """
        if self.nzone_active:
            return sum(self.zone_heat_losses)
        if self.two_zone_enabled:
            return self.upper_floor_heat_loss + self.lower_floor_heat_loss_learned
        return self.heat_loss_coefficient

    @property
    def envelope_thermal_mass(self) -> float:
        """Heat capacity inside the envelope as the dynamics store it, kWh/°C.

        The zones -- or the single room -- and the emitter slab between them:
        the stores the house's loss drains (R10-SCORES). The room mass alone
        left out the slow mass ``presets.derive`` puts in the slab of a
        floor-heated house, and on a two-zone house is a mass the two-zone
        step never reads.
        """
        groups = self.zone_groups or legacy_zone_groups(self)
        return sum(g.thermal_mass_kwh_per_k for g in groups) + sum(g.slab_mass_kwh_per_k for g in groups)

    #: Memo for `buffer_tank_heat_loss_coefficient`, keyed on its own inputs.
    #: `init=False` and `compare=False` so it is neither a constructor argument
    #: nor part of equality -- it is a cache, not a parameter.
    _buffer_ua_cache: tuple[tuple[float, float], float] | None = field(
        default=None, init=False, repr=False, compare=False
    )

    @property
    def buffer_charge_max_c(self) -> float:
        """The hottest the pump charges the buffer, °C: its rating, or the pump's outlet limit if lower."""
        return min(self.buffer_max_temp, self.pump_max_outlet_c or self.buffer_max_temp)

    @property
    def combi_store_limited(self) -> bool:
        """Whether a combi store is held at the user's limit and filled for the tap. Not where a circuit takes its water straight,
        around the valve: nothing can close that circuit, so its rooms draw on every charge for the tap. One mixed node cannot
        keep the two apart: on cold days such a house misses hot water while the pump has power left, and a store charged for the tap
        alone would cost its rooms' comfort and more heat instead.
        The hot-water set-point limits what is charged for the tap only: heating may store hotter for a circuit that needs it, up to its own limit."""
        return self.dhw_combi_tank_enabled and self.combi_tank_active and not zone_bypasses_valve(self)  # off, no predicate per step

    def pump_heat_stop_c(self, flow_c: float) -> float | None:
        """Where the pump's space heat into the buffer stops short of its maximum, °C, ``None`` where nothing stops it:
        the pump's outlet limit. A combi store also stops at its everyday limit (``dhw_everyday_max_c``), or at ``flow_c``, the
        water the emitters need this step, where that is higher: a low limit must not leave the rooms cold."""
        if not self.combi_store_limited:
            return self.pump_max_outlet_c
        stop = max(self.dhw_everyday_max_c, flow_c)
        return min(stop, self.pump_max_outlet_c or stop)

    @property
    def buffer_store_max_c(self) -> float:
        """The hottest the pump stores heat for later, °C: ``buffer_charge_max_c`` or, on a combi store, its everyday
        limit (``dhw_everyday_max_c``) if lower."""
        return min(self.buffer_charge_max_c, self.dhw_everyday_max_c) if self.combi_store_limited else self.buffer_charge_max_c

    @property
    def buffer_tank_thermal_mass(self) -> float:
        """Thermal mass of buffer tank in kWh/°C."""
        return self.buffer_store_volume * WATER_SPECIFIC_HEAT

    @property
    def buffer_tank_heat_loss_coefficient(self) -> float:
        """Standby loss of the buffer tank in kW/°C.

        Derived from ``buffer_cooling_rate`` exactly as the DHW tank UA is
        derived from ``dhw_cooling_rate``, so both tanks can be learned by the
        same estimator.

        Memoised on the two values it reads, because the simulation asks for it
        once per step and a 24-hour solve runs a few million steps: profiled, it
        and the volume^(2/3) surface area behind it were 29 % of a valved
        solve's entire runtime, recomputing a constant. The key is the inputs
        rather than a dirty flag, so the learner writing a new cooling rate --
        or anything else mutating the parameters in place -- invalidates it
        for free (the coordinator publishes replacement snapshots).
        """
        # Bounds depend on the tank: UA follows surface area, which grows as
        # volume^(2/3), while the rate is UA/C and so falls as volume^(-1/3).
        # Clamping every size against a 35 L tank's numbers is what floored a
        # large accumulator an order of magnitude above its real standby loss.
        volume = self.buffer_store_volume
        key = (volume, self.buffer_cooling_rate)
        cached = self._buffer_ua_cache
        if cached is not None and cached[0] == key:
            return cached[1]
        low, high = buffer_cooling_rate_bounds(volume)
        rate = self.buffer_cooling_rate
        if rate <= 0.0:
            rate = default_buffer_cooling_rate(volume)
        # min/max rather than np.clip: this is a scalar, and np.clip on a
        # Python float costs about six microseconds, which at a few million
        # calls per solve is seconds for nothing.
        rate = min(max(float(rate), low), high)
        value = rate * self.buffer_tank_thermal_mass / DHW_COOLING_REFERENCE_DELTA
        self._buffer_ua_cache = (key, value)
        return value

    #: Memo for `wood_tank_heat_loss_coefficient`, same shape as the buffer's.
    _wood_ua_cache: tuple[float, float] | None = field(
        default=None, init=False, repr=False, compare=False
    )

    @property
    def wood_tank_heat_loss_coefficient(self) -> float:
        """Standby loss of the wood tank in kW/°C.

        No learner and no configured rate in v1: the prior derived from the
        tank's volume by the same volume^(2/3) surface law as the buffer is
        used directly. Memoised for the same reason as the buffer's UA — the
        two-tank step asks once per step, a few million times per solve.
        """
        key = self.wood_tank_volume
        cached = self._wood_ua_cache
        if cached is not None and cached[0] == key:
            return cached[1]
        rate = default_buffer_cooling_rate(self.wood_tank_volume)
        value = rate * self.wood_tank_thermal_mass / DHW_COOLING_REFERENCE_DELTA
        self._wood_ua_cache = (key, value)
        return value

    # -- One floor per thermal parameter (round 9, class P3) -----------------
    # Shared positive floors live here (optimizer.py still floors ``heat_loss_coefficient`` at 0.001):
    # an inline copy at each point of use is how one sibling lost its clip
    # (D12-s2-03) and how slab_heat_transfer came to be floored at 1e-6 in the
    # optimizer and 1e-9 in sysid. tests/features_cycle.py's R9-P3 census refuses a
    # second floor, a second constant, or a raw divisor beside a floor.

    @property
    def cop_nominal_floored(self) -> float:
        """``cop_nominal``, never below 1.0 (a heat pump delivers at least its draw)."""
        return self.cop_nominal if self.cop_nominal > 1.0 else 1.0

    @property
    def emitter_design_delta_t_floored(self) -> float:
        """``emitter_design_delta_t`` in kelvin, never below 1.0, for dividing by."""
        return self.emitter_design_delta_t if self.emitter_design_delta_t > 1.0 else 1.0

    @property
    def ecl110_pid_tau_hours(self) -> float:
        """The ECL110 PID filter constant in hours, never below 0.1, for dividing by."""
        return max(0.1, self.ecl110_pid_time_constant_hours)

    @property
    def slab_heat_transfer_floored(self) -> float:
        """``slab_heat_transfer`` in kW/K, never below 1e-6, for dividing by."""
        return max(self.slab_heat_transfer, 1e-6)

    @property
    def flow_lift_power_floor_kw(self) -> float:
        """Measured draw below which a COP or flow-lift sample says little, kW.

        0.8 x the modulation floor, never below 0.2 kW: a running compressor
        draws at least ``min_electrical_power``, and ``on_threshold_kw`` calls
        half of it standby, so the floor sits between the two with 20 % for a
        meter that under-reads. Keyed on the floor, not on the nameplate
        maximum: an overstated maximum (14 kW on a pump drawing 2.5) put a
        third of it above every draw and no sample ever folded. With no
        modulation floor configured (0) the nameplate third stands. The folds
        read it through ``draw_range.power_floor_kw``, which caps it by the
        metered running draw. An interval departing from its ask is judged on
        the draw evidence besides (``MeasuredCop.judge_ratio``).
        """
        if self.min_electrical_power > 0.0:
            return max(0.8 * self.min_electrical_power, 0.2)
        return self.nameplate_power_floor_kw

    @property
    def nameplate_power_floor_kw(self) -> float:
        """The pre-#2066 duty floor: a third of nameplate, never below 0.2 kW.

        Still the bar for an interval whose draw departs from its ask where
        the evidence that the draw follows the ask is unobtainable or never
        came (``MeasuredCop.release``), so such an install folds nothing base
        would not have.
        """
        return max(0.3 * self.max_electrical_power, 0.2)

    @property
    def dhw_tank_thermal_mass(self) -> float:
        """Thermal mass of DHW tank in kWh/°C."""
        return self.dhw_tank_volume * WATER_SPECIFIC_HEAT

    #: Memos for the three DHW helpers the tank step reads every step, keyed
    #: on each one's own inputs like `_buffer_ua_cache`: a DHW solve asked for
    #: them ~15-45 k times per solve to recompute constants (R9 D9-s1-71), and
    #: a key rather than a per-solve flag keeps in-place learner writes
    #: visible (the coordinator publishes replacement snapshots).
    _dhw_ua_cache: tuple[tuple[Any, Any], float] | None = field(
        default=None, init=False, repr=False, compare=False
    )
    _dhw_inlet_cache: tuple[tuple[Any, ...], float] | None = field(
        default=None, init=False, repr=False, compare=False
    )
    _dhw_pattern_cache: tuple[tuple[Any, ...], list[float]] | None = field(
        default=None, init=False, repr=False, compare=False
    )

    @property
    def dhw_tank_heat_loss_coefficient(self) -> float:
        """Standby loss of the DHW tank in kW/°C.

        Derived from the observable cooling rate rather than configured
        directly: a tank that drops ``dhw_cooling_rate`` °C per hour while
        sitting ``DHW_COOLING_REFERENCE_DELTA`` °C above its surroundings has

            UA = rate * C_tank / ΔT_reference

        Stating the parameter as a cooling rate is what makes it learnable —
        it is exactly what a temperature sensor measures when nobody is
        drawing water.
        """
        key = (self.dhw_cooling_rate, self.dhw_tank_volume)
        cached = self._dhw_ua_cache
        if cached is not None and cached[0] == key:
            return cached[1]
        rate = float(
            np.clip(self.dhw_cooling_rate, DHW_COOLING_RATE_MIN, DHW_COOLING_RATE_MAX)
        )
        value = rate * self.dhw_tank_thermal_mass / DHW_COOLING_REFERENCE_DELTA
        self._dhw_ua_cache = (key, value)
        return value

    @property
    def buffer_room_temp(self) -> float:
        """The air the buffer (and a combi store, which is it) loses heat to: its probe, else the tank room, °C."""
        return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current

    @property
    def dhw_inlet_reference(self) -> float:
        """The cold-water temperature the tank refills at, °C.

        The coordinator-resolved value (live sensor or seasonal model) wins
        when present; otherwise the configured annual mean, whose default is
        the 10.0 the model always assumed.
        """
        key = (self.dhw_inlet_current, self.dhw_inlet_current.__class__, self.dhw_inlet_temp)
        if (cached := self._dhw_inlet_cache) is not None and cached[0] == key:
            return cached[1]
        value = finite_float(typed_number(self.dhw_inlet_current), float(self.dhw_inlet_temp))
        self._dhw_inlet_cache = (key, value)
        return value

    def seasonal_inlet_temp(self, day_of_year: int) -> float:
        """The inlet model: annual mean minus a cosine dipping in late winter.

        Swedish tap water bottoms out around day 60 (late February) and
        peaks in late summer; the amplitude is the half-swing in °C. With
        the default amplitude of 0 this is exactly the constant mean.
        """
        swing = float(self.dhw_inlet_seasonal_amplitude)
        if swing <= 0.0:
            return float(self.dhw_inlet_temp)
        phase = 2.0 * np.pi * (float(day_of_year) - 60.0) / 365.0
        return float(self.dhw_inlet_temp - swing * np.cos(phase))

    @property
    def dhw_draw_power(self) -> float:
        """Average DHW draw power in kW (heat lost from tank due to consumption).

        Based on daily consumption heated from the cold-water inlet to tank
        temp. A greywater recovery unit pre-warms the incoming water with
        drain heat, which scales the whole chain down by its effectiveness.
        """
        liters_per_hour = self.dhw_daily_consumption / 24.0
        # Heat needed: mass * Cp * delta_T
        delta_t = self.dhw_setpoint - self.dhw_inlet_reference  # °C rise
        recovery = float(np.clip(self.greywater_recovery, 0.0, 0.9))
        return (
            liters_per_hour * WATER_SPECIFIC_HEAT * max(delta_t, 0.0)
            * (1.0 - recovery)
        )

    @property
    def dhw_windows_active(self) -> bool:
        """True when user-configured DHW demand windows should be honoured."""
        return bool(self.dhw_schedule_enabled and self.dhw_windows)

    @property
    def dhw_demand_windows(self) -> list[Window]:
        """Windows during which hot water must be available.

        Falls back to the whole day when the schedule is off or unset, which
        reproduces the previous "hot water always available" behaviour.
        """
        if not self.dhw_windows_active:
            return [FULL_DAY]
        return list(self.dhw_windows)

    @property
    def dhw_max_temp(self) -> float:
        """The everyday charge limit: how hot a plan may take the tank.

        This is the user's own "Highest tank temperature to charge to", and
        nothing else: with the disinfection temperature folded in (until
        v5.1.10) the cost planner spent that ceiling every day, and a 52/60
        pair ran the tank to ~58 °C with no cycle due. A cycle goes above it
        only around the step it runs, to ``dhw_cycle_temp``.
        """
        return min(70.0, self.dhw_setpoint)

    @property
    def dhw_everyday_max_c(self) -> float:
        """How hot the hot-water store is charged with no cycle due, °C: the user's limit (``dhw_max_temp``), or on a combi
        store what the tap minimum takes of it where that is higher, never above 70. A tap at 45 takes 51.2."""
        if not self.combi_store_limited:
            return self.dhw_max_temp
        inlet = self.dhw_inlet_reference
        return max(self.dhw_max_temp, min(70.0, inlet + (self.dhw_min_temp - inlet) / _combi_effectiveness(self)))

    @property
    def dhw_hard_max_temp(self) -> float:
        """The tank's rating, the hottest it may ever be driven: a cycle's
        temperature where one runs, else the everyday ceiling. ``simulate_dhw_step``
        clamps to it, so a pinned plan, a replay or a legionella boost is
        bounded without the everyday limit capping a cycle at the set-point.
        """
        top = self.dhw_cycle_temp
        return min(70.0, self.dhw_setpoint if top is None else top)

    @property
    def dhw_disinfection_temp(self) -> float | None:
        """°C a disinfection cycle must reach; ``None`` where none runs, for every reader."""
        return self.dhw_legionella_temp if self.legionella_cycle_active else None

    @property
    def dhw_cycle_temp(self) -> float | None:
        """°C held through a cycle: the higher of the everyday charge (``dhw_everyday_max_c``) and the
        disinfection temperature plus headroom, as a cycle never lowers the tank; else ``None``."""
        target = self.dhw_disinfection_temp
        return None if target is None else max(self.dhw_setpoint, self.dhw_everyday_max_c, target + self.dhw_cycle_headroom_c)

    def effective_dhw_draw_pattern(self) -> list[float]:
        """Hourly draw multipliers restricted to the configured demand windows.

        The daily hot water volume is preserved: when windows are configured the
        learned pattern is masked by the window coverage of each hour and then
        re-scaled so the 24-hour sum stays at 24 (average multiplier 1.0).
        """
        key = (
            tuple(self.dhw_hourly_draw_pattern),
            self.dhw_schedule_enabled,
            tuple(self.dhw_windows or ()),
        )
        cached = self._dhw_pattern_cache
        if cached is None or cached[0] != key:
            cached = (key, self._windowed_draw_pattern())
            self._dhw_pattern_cache = cached
        return list(cached[1])

    def _windowed_draw_pattern(self) -> list[float]:
        """``effective_dhw_draw_pattern`` computed afresh."""
        base = list(self.dhw_hourly_draw_pattern)
        if len(base) != 24:
            base = DHW_HOURLY_DRAW_PATTERN.copy()
        if not self.dhw_windows_active:
            return base

        masked = [
            value * overlap_fraction(float(hour), float(hour) + 1.0, self.dhw_windows)
            for hour, value in enumerate(base)
        ]
        total = sum(masked)
        if total <= 1e-6:
            return base
        scale = 24.0 / total
        return [value * scale for value in masked]

    @staticmethod
    def _tabled_values(config: Mapping[str, Any]) -> dict[str, Any]:
        """The fields a table can express, resolved from ``config``.

        The mapping is a table rather than ninety lines of near-identical
        ``config.get(KEY, DEFAULT)`` calls. Adding a parameter is one row, and
        a typo in a key or a default is visible by comparison with its
        neighbours instead of buried in prose. ``from_config`` holds the rest.
        """
        # field name -> the name its CONF_ key and DEFAULT_ value share in
        # ``const``, resolved by name so the table stays readable and a missing
        # constant raises rather than silently substituting a default.
        table = {
            "room_thermal_mass": "HOUSE_THERMAL_MASS",
            "slab_thermal_mass": "SLAB_THERMAL_MASS",
            "heat_loss_coefficient": "HOUSE_HEAT_LOSS_COEFFICIENT",
            "slab_heat_transfer": "SLAB_HEAT_TRANSFER",
            "upper_floor_thermal_mass": "UPPER_FLOOR_THERMAL_MASS",
            "lower_floor_thermal_mass": "LOWER_FLOOR_THERMAL_MASS",
            "upper_floor_heat_loss": "UPPER_FLOOR_HEAT_LOSS",
            "lower_floor_heat_loss": "LOWER_FLOOR_HEAT_LOSS",
            "inter_zone_transfer": "INTER_ZONE_TRANSFER",
            "radiator_power_fraction": "RADIATOR_POWER_FRACTION",
            "upper_floor_area_ratio": "UPPER_FLOOR_AREA_RATIO",
            # Buffer tank
            "buffer_tank_volume": "BUFFER_TANK_VOLUME",
            "buffer_tank_heat_loss": "BUFFER_TANK_LOSS",
            "window_area": "WINDOW_AREA",
            "solar_orientation_factor": "SOLAR_ORIENTATION_FACTOR",
            "solar_heat_gain_coefficient": "SOLAR_HEAT_GAIN_COEFF",
            "solar_upper_fraction": "SOLAR_UPPER_FRACTION",
            "dhw_tank_volume": "DHW_TANK_VOLUME",
            "dhw_setpoint": "DHW_SETPOINT",
            "dhw_min_temp": "DHW_MIN_TEMP",
            "dhw_daily_consumption": "DHW_DAILY_CONSUMPTION",
            "dhw_cooling_rate": "DHW_COOLING_RATE",
            "dhw_idle_min_temp": "DHW_IDLE_MIN_TEMP",
            "dhw_legionella_temp": "DHW_LEGIONELLA_TEMP",
            "dhw_legionella_interval_days": "DHW_LEGIONELLA_INTERVAL_DAYS",
            # Hot water, v4.0.0 T3. None of these joins the dhw_enabled
            # presence trio below — a configured inlet must never phantom-
            # enable hot water on an entry that has none.
            "dhw_inlet_temp": "DHW_INLET_TEMP",
            "dhw_inlet_seasonal_amplitude": "DHW_INLET_SEASONAL_AMPLITUDE",
            "tank_room_temp": "TANK_ROOM_TEMP",
            "greywater_recovery": "GREYWATER_RECOVERY",
            "dhw_legionella_min_interval_days": "DHW_LEGIONELLA_MIN_INTERVAL_DAYS",
            "buffer_cooling_rate": "BUFFER_COOLING_RATE",
            "house_heat_loss_scale": "HOUSE_HEAT_LOSS_SCALE",
            "lower_floor_loss_ratio": "LOWER_FLOOR_LOSS_RATIO",
            "wind_sensitivity": "WIND_SENSITIVITY",
            "rain_heat_loss_multiplier": "RAIN_HEAT_LOSS_MULTIPLIER",
            "ecl110_displace_min": "ECL110_DISPLACE_MIN",
            "ecl110_displace_max": "ECL110_DISPLACE_MAX",
            "ecl110_pid_time_constant_hours": "ECL110_PID_TIME_CONSTANT",
            "cop_nominal": "HEAT_PUMP_COP_NOMINAL",
            "max_electrical_power": "HEAT_PUMP_MAX_POWER",
            "min_electrical_power": "HEAT_PUMP_MIN_POWER",
            "cop_partload_derate": "HEAT_PUMP_COP_PARTLOAD_DERATE",
            "combi_dhw_effectiveness": "COMBI_DHW_EFFECTIVENESS",
            "combi_potable_volume_l": "COMBI_POTABLE_VOLUME_L",
        }

        values = {
            name: config.get(
                getattr(const, f"CONF_{key}"), getattr(const, f"DEFAULT_{key}")
            )
            for name, key in table.items()
        }

        # Booleans are coerced because a config entry may carry a string.
        for name, key in (
            ("dhw_schedule_enabled", "DHW_SCHEDULE_ENABLED"),
            ("dhw_legionella_enabled", "DHW_LEGIONELLA_ENABLED"),
            ("dhw_elastic_legionella_enabled", "DHW_ELASTIC_LEGIONELLA_ENABLED"),
            ("dhw_combi_tank_enabled", "DHW_COMBI_TANK_ENABLED"),
            ("dhw_combi_legionella_force", "DHW_COMBI_LEGIONELLA_FORCE"),
        ):
            values[name] = bool(config.get(getattr(const, f"CONF_{key}"), getattr(const, f"DEFAULT_{key}")))
        return values

    @classmethod
    def from_config(cls, config: Mapping[str, Any]) -> ThermalParameters:
        """Create ThermalParameters from a config dictionary.

        Two halves. ``_tabled_values`` resolves everything a field/key/default
        table can express; what follows here is everything it cannot -- the
        fields that need validating against a set of legal values, deriving
        from another field, or defaulting on *absence* rather than on value.
        """
        parsed = EntryConfig.from_mapping(config)
        values = cls._tabled_values(config)

        # The buffer cooling rate has no single right default: it depends on the
        # tank's size. Leave it unset when the user has not configured one, so
        # the prior is derived from the volume instead of from a 35 L tank's
        # number. `DEFAULT_BUFFER_COOLING_RATE` is kept only so an existing
        # entry that stored it explicitly keeps working.
        if const.CONF_BUFFER_COOLING_RATE not in config:
            values["buffer_cooling_rate"] = 0.0

        # Mixing valve. The mode is validated here rather than trusted, because
        # an unknown string would silently fall through to the unthrottled
        # branch and the user would see no valve behaviour with no explanation.
        mode = config.get(const.CONF_MIXING_VALVE_MODE, mixing_valve.MODE_NONE)
        values["mixing_valve_mode"] = (
            mode if mode in mixing_valve.MODES else mixing_valve.MODE_NONE
        )
        values["valve_write_configured"] = bool(config.get(const.CONF_MIXING_VALVE_WRITE_ENTITY))
        values["mixing_valve_target"] = parsed.mixing_valve_target
        values["buffer_max_temp"] = parsed.buffer_max_temperature
        values["comfort_ceiling"] = parsed.max_temperature
        # The COP penalty only means anything when a valve can actually charge
        # the tank, so it follows the mode rather than being separately switched.
        values["cop_flow_carnot"] = mixing_valve.is_throttling(
            values["mixing_valve_mode"]
        )
        values.update(_flow_curve_values(parsed, values["cop_flow_carnot"]))
        values["cop_map"] = cop_law.map_from_config(
            config.get(const.CONF_COP_MAP, const.DEFAULT_COP_MAP),
            config.get(const.CONF_COP_MAP_INCLUDES_DEFROST, const.DEFAULT_COP_MAP_INCLUDES_DEFROST))

        # Two-tank gating (issue #40): a probe, not a flag. The volume shares
        # the external-heat detector's key — one number for one physical tank.
        _on = wood_furnace_on(config)
        values["wood_tank_configured"] = _on and bool(
            config.get(const.CONF_WOOD_TANK_TOP_ENTITY)
            or config.get(const.CONF_WOOD_TANK_BOTTOM_ENTITY))
        values["wood_tank_volume"] = parsed.wood_tank_volume if _on else 0.0
        values["dhw_wood_coil_enabled"] = _on and bool(config.get(
            const.CONF_DHW_WOOD_COIL_ENABLED, const.DEFAULT_DHW_WOOD_COIL_ENABLED))
        # The stored layout choice (v3.16.0). An unknown string is dropped
        # here rather than carried: the property would refuse it anyway,
        # and carrying it would make diagnostics show a key that does
        # nothing.
        layout = str(config.get(const.CONF_TOPOLOGY_LAYOUT))
        values["topology_layout_override"] = layout if layout in (
            TOPOLOGY_NO_VALVE, TOPOLOGY_SINGLE_TANK_VALVE, TOPOLOGY_TWO_TANK_4WAY, TOPOLOGY_VALVE_UPPER_DIRECT_SLAB) else None
        values["two_zone_enabled"] = two_zone_from_config(config)
        values["zone_groups"] = parsed.zone_groups
        values.update(emitter_setup(config, parsed, values["two_zone_enabled"]))
        values["second_source"] = bool(config.get(const.CONF_HYBRID_SOURCE_ENABLED)) or room_source_configured(config)
        for key, allowed in PLUMBING_ANSWERS.items():
            values[key] = config.get(key) if config.get(key) in allowed else None
        values["pump_max_outlet_c"] = parsed.heat_pump_max_outlet_temp
        values["flow_heat_c"] = configured_flow_heat_c(config)
        values["dhw_enabled"] = dhw_enabled_from_config(config)

        # Demand windows: fall back to the default schedule when the stored
        # value is missing, and to "always available" when it cannot be parsed.
        windows_spec = config.get(const.CONF_DHW_WINDOWS, DEFAULT_DHW_WINDOWS)
        try:
            values["dhw_windows"] = parse_windows(windows_spec)
            # Weekly windows (#3): None unless the spec names days, so the
            # field costs nothing on the flat specs every install has.
            # Parsed with the same call the optimizer will use, so the two
            # structures can never disagree about what was configured.
            values["dhw_weekly_windows"] = parse_weekly_windows(windows_spec)
        except DHWWindowError as err:
            _LOGGER.warning(
                "Invalid DHW window configuration %r (%s); falling back to "
                "always-available hot water",
                windows_spec,
                err,
            )
            values["dhw_windows"] = []
            values["dhw_weekly_windows"] = None
        values["dhw_holiday_windows"] = _holiday_dhw_windows(config)
        # Per-weekday overrides (#1260): None unless the feature is on and
        # some field holds a spec, so every pre-existing config loads the
        # None it always did. Parsed beside the two structures above for
        # the same reason they are: one place, every loader.
        values["dhw_day_windows"] = parse_day_overrides(config)

        params = cls(**values)
        params = replace(params, **presets.setup_floors(params, config))
        space_k, dhw_k = charge_offset_priors(bool(config.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)), params)
        return replace(params, charge_offset_space_k=space_k, charge_offset_dhw_k=dhw_k)


def dhw_enabled_from_config(config: Mapping[str, Any]) -> bool:
    """The explicit switch, else the presence of a hot water key.

    A None value does NOT count as presence (v4.0.0 T3): clearing the DHW
    temperature sensor on the entities page writes the key back as None, and
    counting that as "configured" phantom-enabled hot water on entries that
    never had it. An empty string still counts — an empty ``dhw_windows``
    legitimately means "learned windows".
    """
    if const.CONF_DHW_ENABLED in config:
        return bool(config[const.CONF_DHW_ENABLED])
    return any(
        config.get(key) is not None
        for key in (const.CONF_DHW_TANK_VOLUME, const.CONF_DHW_TEMP_ENTITY, const.CONF_DHW_WINDOWS)
    )


def dhw_windows_save_updates(saved: Mapping[str, Any], current: Mapping[str, Any], *, explicit: bool = False) -> dict[str, Any]:
    """Enable DHW when an options save supplies non-empty ``dhw_windows`` (#4433)."""
    spec = saved.get(const.CONF_DHW_WINDOWS)
    if not spec or (not explicit and spec == current.get(const.CONF_DHW_WINDOWS)):
        return {}
    merged = {**current, **saved}
    if dhw_enabled_from_config(merged):
        return {}
    return {const.CONF_DHW_ENABLED: True} if dhw_enabled_from_config({k: v for k, v in merged.items() if k != const.CONF_DHW_ENABLED}) else {}

#: The smallest PLANNED draw that runs the pump, in kW. One fact, one owner
#: (R9 D12-s2-01, #1644 P2). The solve reads a step below the pump's
#: modulation floor as duty cycling WITHIN the step -- its bounds start at 0
#: and ``_compute_baseline_power`` says why flooring them would burn
#: ``min_electrical_power`` around the clock -- so every watt a plan books
#: above this floor is heat its trajectory, its cost and its published
#: savings all count as delivered, and it is what ``runs.edge_count``
#: counts as a run. No seam that actuates or reports the plan may call such a
#: step off. Until this owner existed the switch schedule called it off at
#: half the modulation floor instead (see ``on_threshold_kw``), which on a
#: fixed-speed pump -- min == max, a configuration ``_power_errors`` accepts
#: -- is half the rating: a shoulder day plan trickling 1.0 kW against a 6 kW
#: rating had 67 % of its booked heat switched off, and the actuated house
#: ended 17.2 K*h below the trajectory the same plan was priced on.
MIN_RUNNING_DRAW_KW = 0.1

def planned_draws_run(space_kw: Any, dhw_kw: Any = None) -> list[bool]:
    """Which steps of a plan run the pump: the plan's own on schedule.

    The step's whole ask, space plus DHW, against ``MIN_RUNNING_DRAW_KW`` --
    the same total the plan prices (``_build_result``'s ``total_power``) and
    the same rule its published ``compressor_starts`` counts, so one result
    cannot book a start on a step its own on schedule calls off. Elementwise
    rather than a per-step interpreter call: 96 steps is the
    N-solve-recompute class's shape. ``planned_draw_runs`` is the same fact for
    one step, and the pair is pinned equal over a grid that straddles the floor,
    so writing the comparison twice cannot drift.
    """
    space = np.asarray(space_kw, dtype=float)
    dhw = (
        np.zeros_like(space)
        if dhw_kw is None
        else np.asarray(dhw_kw, dtype=float)
    )
    # The annotated local, not a bare `return ...tolist()`: numpy's stub types
    # ``tolist()`` as ``Any``, so returning it directly is a ``no-any-return``
    # the typing ruler ratchets. This is the shape the optimizer's own copy of
    # this comparison had before the owner existed.
    on_steps: list[bool] = ((space + dhw) > MIN_RUNNING_DRAW_KW).tolist()
    return on_steps

#: A channel's own draw above which a plan step counts that channel as heating,
#: in kW: the idle line ``classify_space_steps`` and ``classify_dhw_steps`` code
#: their idle reasons against, and the line a plan view merges slots on. It sits
#: under ``MIN_RUNNING_DRAW_KW`` because the pump's running rule is the step's
#: WHOLE ask, space plus DHW; a channel can carry a share of a running step.
CHANNEL_ACTIVE_KW = 0.05


def channel_heating_steps(channel_kw: Any, other_kw: Any = None, runs: Any = None) -> list[bool]:
    """Which plan steps a channel heats at, in the plan's own terms (D8-s1-01).

    Its own draw above :data:`CHANNEL_ACTIVE_KW`, on a step the pump runs:
    ``runs``, else ``planned_draws_run`` over both channels, so the plan slot
    merge and the reason classifiers never count a step the on schedule calls
    off. ``runs`` is a running action's own switch (``entity.action_heating``).
    An ``other`` series shorter than ``channel`` draws nothing past its end.
    """
    channel = np.asarray(channel_kw, dtype=float)
    other = np.zeros_like(channel)
    if other_kw is not None:
        given = np.asarray(other_kw, dtype=float)[: len(channel)]
        other[: len(given)] = given
    runs = planned_draws_run(channel, other) if runs is None else runs
    return [bool(on and kw > CHANNEL_ACTIVE_KW) for kw, on in zip(channel, runs)]


def channel_heating_draw(channel_kw: Any, other_kw: Any = None) -> np.ndarray:
    """A channel's draw on the steps it heats (``channel_heating_steps``), 0 elsewhere.

    What the reason classifiers read in place of the raw draw, so a step whose
    share sits over :data:`CHANNEL_ACTIVE_KW` while the plan runs no pump at
    all is idle to them, as it is to the switch schedule.
    """
    channel = np.asarray(channel_kw, dtype=float)
    return np.where(channel_heating_steps(channel, other_kw), channel, 0.0)

def planned_draw_runs(
    space_kw: float,
    dhw_kw: float = 0.0,
    *,
    modulation_floor: float | None = None,
) -> bool:
    """``planned_draws_run`` for one step, in plain floats.

    One circuit's own draw is the same question with the other circuit at
    zero, which is how the action grades the space circuit and how the
    pump-duty arbiter splits a step between its two duties. Both are per-call
    paths -- an action per cycle, a duty per arbiter tick -- so this does NOT
    build the two one-element arrays the batch form needs: a scalar predicate
    that allocates is the N-solve-recompute shape one level down, and the
    stress lane's attributable-RSS arm is sensitive enough to read it. Both
    forms compare float64 against the one owned constant, so they agree
    exactly rather than to a tolerance.

    ``modulation_floor`` is the install probe's refusal (#1955): a level in
    ``(MIN_RUNNING_DRAW_KW, p_min)`` is a duty-cycle average, and a
    switch-plus-setpoint surface cannot realize one. It arrives as THIS
    argument and nowhere else: the arbiter used to hand it over through a
    ``modulation_floor`` attribute on this function object, one module-level
    slot for a per-plan value that any floorless caller then read
    (D7-arch3-04). ``None`` — every caller that does not pass it — keeps the
    duty-cycle reading.
    """
    # The floor is this argument alone (D7-arch3-04): the lookup that could
    # fall back to a module-level attribute is gone, and ``floor`` names the
    # value the two lines below read.
    floor = modulation_floor
    total = float(space_kw) + float(dhw_kw)
    below_floor = False
    if floor is not None:
        below_floor = total < floor
    if below_floor:
        space_kw = 0.0
        dhw_kw = 0.0
    return (float(space_kw) + float(dhw_kw)) > MIN_RUNNING_DRAW_KW


@dataclass(frozen=True)
class InstallCapability:
    """What one install can observe and write (#1955).

    ``writes`` is a subset of ``switch``, ``setpoint`` and ``frequency``.
    ``measured_power`` is a power entity. ``frequency`` is a frequency
    entity or sensor, read or write. ``measured_heat`` is a thermal power
    entity, a heat counter (fold e) or ``flow_heat``: the flow meter with both
    water probes and neither of those (``flow_meter``). ``heat_counter`` is the heat counter
    alone and ``electric_counter`` the electric counter its span divides by.
    ``heat_sees_dhw``: the heat reading covers the hot-water circuit.
    ``cop_sensor``: a COP entity (#4002), the COP evidence alone where set.
    ``cop_estimated``: that evidence is a vendor's model, not a meter (the
    sensor's source, else the heat's or the power's); ``cop_sees_dhw``: it
    covers the hot-water circuit (the sensor's own flag, else
    ``heat_sees_dhw``). (a), (c), (d) and (e) all read this probe.
    """

    writes: frozenset[str]
    measured_power: bool
    frequency: bool
    measured_heat: bool = False
    flow_heat: bool = False
    heat_counter: bool = False
    electric_counter: bool = False
    heat_sees_dhw: bool = False
    on_off: bool = False
    cop_sensor: bool = False
    cop_estimated: bool = False
    cop_sees_dhw: bool = False
    heat_estimated: bool = False

    @property
    def metered_heat_basis(self) -> bool:
        """Measured heat eligible for ``HEAT_LOSS_BASES[-1]`` (not a pump estimate, #4671)."""
        return self.measured_heat and not self.heat_estimated

    def cop_electric(self) -> bool:
        """An electrical figure a COP divides by: a heat counter's span reads
        the electric counter, every other reading the power entity (#2262)."""
        return self.electric_counter if self.heat_counter else self.measured_power

    @property
    def reads_cop(self) -> bool:
        """The COP is read, off a heat reading or a COP sensor, never inferred from the plan's ask."""
        return self.measured_heat or self.cop_sensor

    def cop_measured(self, dhw: bool) -> bool:
        """Heat over electricity on this install is a measured COP.

        Both sides metered, neither a vendor's model: estimated heat over
        estimated power is the vendor's own fitted COP, and either one alone is
        the model on that side; a COP sensor's ratio is its own. A hot-water
        interval also needs evidence declared to see that circuit. The
        interval's own reading is the caller's to check: this is what the
        install can measure at all.
        """
        return bool(
            (self.cop_sensor or self.measured_heat and self.cop_electric())
            and not self.cop_estimated
            and (self.cop_sees_dhw or not dhw)
        )

    def cop_sample(self, reading: float | None, dhw: bool) -> bool | None:
        """Whether one folded interval is a measured COP (R10-HOTFIX-COP-UNMEASURED).

        ``True`` for an interval's heat reading where this install measures
        that curve (``cop_measured``): recorded and graded. ``False`` for no
        heat slot, or an estimate: the plan's inference or the vendor's fitted
        COP trains the COP scale alone (tvofi, 2026-11-07: "Training on
        estimated power should be good enough and better than nothing though
        so retain that"). ``None`` -- refuse -- for a configured thermal power
        that read no heat, unavailable or negative: a missing input, never an
        inference. ``reading`` is the heat, or a COP sensor's COP where one is
        configured, which a missing reading refuses alike.
        """
        if reading is None:
            return None if self.cop_sensor or (self.measured_heat and not self.heat_counter) else False
        return self.cop_measured(dhw)

    def can_duty_cycle(self) -> bool:
        """A sub-minimum average is realizable.

        A frequency entity or sensor means the compressor modulates. Any write
        surface with a power switch and no frequency cannot (#4588): the
        compressor runs at or above its modulation floor whenever the switch is
        on. Neither can a compressor declared on/off (``on_off``, from
        :func:`declared_modulation`), whatever the surface.
        """
        if self.on_off:
            return False
        return self.frequency or "frequency" in self.writes or "switch" not in self.writes

    def plan_writes_power(self) -> bool:
        """The plan sets the compressor's draw itself: a frequency write.

        Every other surface leaves the draw to the pump's own controller, so
        a meter reading there is the pump's choice; here it is the plan's
        echo, and a learner that clamps or caps the plan to it can only
        ratchet down (``draw_range``, the capacity envelope).
        """
        return "frequency" in self.writes

    def fully_metered(self) -> bool:
        """Power, frequency, and a surface that can realize a duty cycle."""
        return self.measured_power and self.frequency and self.can_duty_cycle()


def plan_step_runs(result: Any, i: int) -> bool:
    """Whether the plan switches the pump on for its step ``i``.

    The plan's ``heat_pump_on_schedule`` is the authority; a result built
    without it falls back to :func:`planned_draw_runs` on that step's two
    draws. One rule for every reader of the plan's switch: the action a cycle
    actuates (``optimizer.get_current_action``), the schedule it publishes and
    the supply the step tick writes (``pump_arbiter.supply_tick``, #2492).
    """
    runs = getattr(result, "heat_pump_on_schedule", None)
    if runs and i < len(runs):
        return bool(runs[i])
    dhw = getattr(result, "dhw_power_schedule", None) or ()
    return planned_draw_runs(result.power_schedule[i], dhw[i] if i < len(dhw) else 0.0)


#: The flow meter and the heat pump's two water probes: ``flow_heat``'s keys.
FLOW_HEAT_KEYS: tuple[str, ...] = (
    const.CONF_FLOW_METER_ENTITY, const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)


def _install_estimates(cfg: Mapping[str, Any], cop_entity: Any) -> tuple[bool, bool]:
    """Return ``(cop_estimated, heat_estimated)`` for ``probe_install`` (#4671)."""
    no_counter = not cfg.get(const.CONF_HEAT_ENERGY_ENTITY)
    thermal_entity = cfg.get(const.CONF_THERMAL_POWER_ENTITY)
    heat_est_raw = _estimated(cfg.get(const.CONF_THERMAL_POWER_SOURCE, const.DEFAULT_METER_SOURCE), thermal_entity)
    heat_est = bool(no_counter and thermal_entity and heat_est_raw)
    if cop_entity:
        return _estimated(cfg.get(const.CONF_COP_SOURCE, const.DEFAULT_METER_SOURCE), cop_entity), heat_est
    power_est = _estimated(cfg.get(const.CONF_POWER_SOURCE, const.DEFAULT_METER_SOURCE), cfg.get(const.CONF_POWER_ENTITY))
    return no_counter and (heat_est_raw or power_est), heat_est


def probe_install(config: Any) -> InstallCapability:
    """The one install-capability probe (#1955)."""
    cfg = config or {}
    freq_entity = bool(cfg.get(const.CONF_COMPRESSOR_FREQ_ENTITY))
    metered = bool(cfg.get(const.CONF_HEAT_ENERGY_ENTITY) or cfg.get(const.CONF_THERMAL_POWER_ENTITY))
    flow_heat = not metered and all(cfg.get(key) for key in FLOW_HEAT_KEYS)
    heat_sees_dhw = bool(cfg.get(const.CONF_HEAT_METER_SEES_DHW, const.DEFAULT_HEAT_METER_SEES_DHW))
    cop_entity = cfg.get(const.CONF_COP_ENTITY)
    cop_estimated, heat_estimated = _install_estimates(cfg, cop_entity)
    freq_ctrl = freq_entity and cfg.get(const.CONF_FREQ_CONTROL_MODE, const.DEFAULT_FREQ_CONTROL_MODE) == "control"
    return InstallCapability(
        writes=frozenset(filter(None, (
            "switch" if cfg.get(const.CONF_HEAT_PUMP_SWITCH_ENTITY) else None,
            "setpoint" if cfg.get(const.CONF_SPACE_SETPOINT_ENTITY) else None,
            "frequency" if freq_ctrl else None,
        ))),
        measured_power=bool(cfg.get(const.CONF_POWER_ENTITY)),
        frequency=bool(freq_entity or cfg.get(const.CONF_COMPRESSOR_FREQ_SENSOR)),
        measured_heat=metered or flow_heat,
        flow_heat=flow_heat,
        heat_counter=bool(cfg.get(const.CONF_HEAT_ENERGY_ENTITY)),
        electric_counter=bool(cfg.get(const.CONF_ENERGY_ENTITY)),
        heat_sees_dhw=heat_sees_dhw,
        on_off=declared_modulation(cfg) is False,
        cop_sensor=bool(cop_entity),
        cop_estimated=cop_estimated,
        cop_sees_dhw=bool(cfg.get(const.CONF_COP_SEES_DHW, heat_sees_dhw)) if cop_entity else heat_sees_dhw,
        heat_estimated=heat_estimated,
    )


def declared_modulation(config: Any) -> bool | None:
    """Whether the user declared the compressor modulating, ``None`` undeclared.

    The one reader of ``compressor_modulation`` and of the legacy
    ``clamp_planned_levels`` (#3289): ``on_off`` -> ``False``,
    ``modulating`` -> ``True``. ``auto``, absent, or any unrecognised value
    falls through to the legacy key (``True`` clamping on/off, ``False``
    modulating); otherwise returns ``None`` and the probe decides.
    """
    cfg = config or {}
    mode = cfg.get(
        const.CONF_COMPRESSOR_MODULATION, const.DEFAULT_COMPRESSOR_MODULATION
    )
    legacy = cfg.get(const.CONF_CLAMP_PLANNED_LEVELS)
    return (
        False if mode == const.COMPRESSOR_MODULATION_ON_OFF
        else True if mode == const.COMPRESSOR_MODULATION_MODULATING
        else False if legacy is True
        else True if legacy is False
        else None
    )


def _estimated(source: Any, entity_id: Any) -> bool:
    """Whether ``entity_id`` is a vendor's estimate, by its ``source`` answer (``CONF_POWER_SOURCE``)."""
    if source == const.METER_SOURCE_ESTIMATE:
        return True
    if source == const.METER_SOURCE_METER:
        return False
    return const.ESTIMATE_ID_MARK in str(entity_id or "").lower()


def flow_setpoint_driven(config: Any) -> bool:
    """The pump-duty arbiter drives the space circuit through a flow set-point.

    Control duty, a water unit (``flow``/``return`` in
    ``const.SPACE_SETPOINT_WATER_UNITS``), and no plan-written compressor power.
    Otherwise metered draw reflects the pump or a frequency echo, not our
    set-point. ``pump_arbiter._flow_command`` adds the run-time half (written
    record, optimizer not off).
    """
    cfg = EntryConfig.from_mapping(config or {})
    return (
        cfg.pump_duty_mode == const.PUMP_DUTY_MODES[2]
        and cfg.space_setpoint_unit in const.SPACE_SETPOINT_WATER_UNITS
        and not probe_install(cfg).plan_writes_power()
    )


def ceiling_probe_install(config: Any) -> bool:
    """The install can run the ceiling probe (R10-CEILING-PROBE): a meter to
    read the draw, and a flow set-point the arbiter writes at the ceiling."""
    return flow_setpoint_driven(config) and probe_install(config).measured_power


def _configured(cap: InstallCapability, cfg: Any, key: str) -> bool:
    """The class's own config key holds an entity."""
    return bool(cfg.get(key))


#: The feedback sensor classes (#1956): ``(class, name of the const holding
#: its config key, probe)``. Adding a class is one entry here. A key name
#: ``const`` does not define yet is a class not offered yet
#: (``CONF_FLOW_METER_ENTITY`` is now defined). Power and frequency read
#: the one install probe; the others read their key.
_FEEDBACK_CLASSES: tuple[tuple[str, str, Any], ...] = (
    ("power", "CONF_POWER_ENTITY", lambda cap, cfg, key: cap.measured_power),
    ("energy", "CONF_ENERGY_ENTITY", _configured),
    (
        "frequency",
        "CONF_COMPRESSOR_FREQ_SENSOR",
        lambda cap, cfg, key: cap.frequency,
    ),
    ("flow", "CONF_FLOW_METER_ENTITY", _configured),
)


def feedback_gaps(config: Any) -> list[dict[str, str]]:
    """The sensor classes to add when nothing feeds back (#1956).

    Empty when any offered class is already present. Otherwise one row per
    offered class with the config key that would use it. A class whose
    config key ``const`` does not define is not offered.
    """
    cfg = config or {}
    cap = probe_install(cfg)
    offered = [
        (name, getattr(const, attr), probe)
        for name, attr, probe in _FEEDBACK_CLASSES
        if hasattr(const, attr)
    ]
    # Frequency is satisfied by its entity as well as its sensor: the probe
    # reads both, so the row's key is the sensor but presence is the probe's.
    return (
        []
        if any(probe(cap, cfg, key) for _, key, probe in offered)
        else [{"class": name, "key": key} for name, key, _ in offered]
    )


def duty_cycle_realizable(config: Any) -> bool:
    """The duty-cycle reading stands for this config.

    A compressor declared modulating (:func:`declared_modulation`) is the
    opt-out. Otherwise the probe decides, and an undeclared one follows it.
    """
    cfg = config or {}
    cap = probe_install(cfg)
    # A fully metered install keeps today's reading: goldens and a
    # frequency-plus-power plant stay byte-identical (#1955).
    return declared_modulation(cfg) is True or cap.fully_metered() or cap.can_duty_cycle()


def levels_clamped(config: Any) -> bool:
    """Planned levels project onto ``{0} ∪ [p_min, p_max]``."""
    return not duty_cycle_realizable(config)


#: Freeze reason when the house-heat-loss learner would train on commanded
#: kilowatts a switch-plus-setpoint install cannot deliver (#1955).
UNMETERED_POWER_FREEZE = "unmetered_power"

#: Freeze reason when the house-heat-loss learner has no observed room
#: (#2508): the indoor temperature entity is not configured.
INDOOR_UNCONFIGURED_FREEZE = f"not_configured:{const.CONF_INDOOR_TEMP_ENTITY}"
#: ... and, with a room list, while a room is unusable at either end of the interval.
ROOMS_PARTIAL_FREEZE = "rooms_partial"


def learner_room_unread(config: Any, rooms_whole: bool | None = None) -> str | None:
    """The house-learner freeze when no indoor temperature entity is configured.

    ``_learning_frozen`` passes an unconfigured slot on purpose, and must: an
    install without an *optional* sensor would otherwise never learn anything,
    and the slots it protects there (power, outdoor, thermal power) are
    regressors the replay can do without. The house heat-loss learner's
    observed variable IS the room, so its absence removes the measurement
    rather than one term of it, bar ``rooms_whole`` (``rooms.whole_since``:
    the list's whole mean, ``room_temperature``, at both ends of the interval;
    None with no list, two-zone, or a caller not reading it, ``sysid``). A
    configured slot is left to ``_learning_frozen``, which freezes on any
    unusable reading of it.

    ``None`` is "no configuration to inspect", not "empty configuration": a
    caller that cannot see the entry answers ``None`` rather than inventing a
    freeze, so a host modelling only the fields a seam reads (the sysid
    harness) is not silently frozen.
    """
    if config is None or (config or {}).get(const.CONF_INDOOR_TEMP_ENTITY):
        return None
    if rooms_whole is None:
        return INDOOR_UNCONFIGURED_FREEZE
    return None if rooms_whole else ROOMS_PARTIAL_FREEZE


def learner_unmetered(config: Any) -> str | None:
    """The house-learner freeze, or ``None`` when learning stands.

    No measured power, and a surface that cannot duty-cycle, bar a power switch
    alone: its plan is clamped (#4588), and it learns from that plan as before.
    A frequency install or one declared modulating learns from the commanded figure.
    """
    cfg = config or {}
    if declared_modulation(cfg) is True or cfg.get(const.CONF_POWER_ENTITY):
        return None
    cap = probe_install(cfg)
    switch_alone = cap.writes == {"switch"} and not cap.on_off
    return None if cap.can_duty_cycle() or switch_alone else UNMETERED_POWER_FREEZE


def heat_loss_basis(config: Any, earned: bool = False) -> str:
    """The ``HEAT_LOSS_BASES`` entry the heat-loss learners replay on this install.

    ``earned``: a fold has replayed a measured heat, which counts while the
    install still has a non-estimated heat source (#4671).
    """
    cap = probe_install(config or {})
    return const.HEAT_LOSS_BASES[2 if earned and cap.metered_heat_basis else 1 if cap.measured_power else 0]


def heat_loss_basis_voids(stored: Any, basis: str) -> bool:
    """Whether evidence fitted on ``stored`` is void on ``basis`` (an earlier one)."""
    bases = const.HEAT_LOSS_BASES
    return stored in bases and bases.index(stored) < bases.index(basis)


def project_planned_levels(power: Any, p_min: float, p_max: float) -> np.ndarray:
    """Map a schedule onto ``{0} ∪ [p_min, p_max]``.

    Zero stays off: the power switch can realize it. A value in
    ``(0, p_min)`` is the duty-cycle average the solver books and a
    switch-plus-setpoint surface delivers as ``p_min``, so it is clamped
    up. Above ``p_max`` is clipped. Design choice (#1955): the feasible
    set is not the closed interval ``[p_min, p_max]``, which would force
    the pump on for the whole horizon.
    """
    return _onto_band(np.asarray(power, dtype=float), float(p_min), float(p_max))


def _onto_band(arr: np.ndarray, lo: Any, hi: Any) -> np.ndarray:
    """``arr`` clipped to ``[0, hi]``, a value in ``(0, lo)`` raised to ``lo``.

    ``lo`` and ``hi`` are floats or arrays broadcasting against ``arr``.
    """
    capped = np.where(np.greater(arr, hi), hi, arr)
    nonneg = np.where(np.less(capped, 0.0), 0.0, capped)
    return np.where(
        np.logical_and(np.greater(nonneg, 0.0), np.less(nonneg, lo)),
        lo,
        nonneg,
    )


def project_space_against(
    space: Any, dhw: Any, p_min: float, p_max: float
) -> np.ndarray:
    """Space heating onto what one on/off compressor leaves beside ``dhw``.

    ``dhw`` is the DHW schedule already projected by
    :func:`project_planned_levels`, an ``N`` vector; ``space`` is an ``N``
    vector or a ``B x N`` matrix, broadcast row by row (#3289). One
    compressor serves both channels, so per step space is clipped to
    ``[0, p_max - dhw]`` and a value in ``(0, p_min - dhw)`` is raised to
    that bound: the total lands in ``{0} ∪ [p_min, p_max]`` and DHW keeps
    the level its planner booked. A negative bound needs no floor at 0: a
    cap below 0 clips to 0, and a raise below 0 matches no running level.
    With ``dhw`` zero this is :func:`project_planned_levels`. Design choice:
    a shared scale on the total lost because it writes into the DHW plan the
    space solve treats as fixed.
    """
    other = np.asarray(dhw, dtype=float)
    return _onto_band(
        np.asarray(space, dtype=float), float(p_min) - other, float(p_max) - other
    )


#: The flow set-point's lift over the measured water the pump heats, at
#: the modulation floor, in kelvin: the 5 K supply-over-return spread a
#: heat-pump condenser is rated at (EN 14511, W35 at 30/35 °C). The pump's
#: own water thermostat holds its supply at the set-point, so a set-point
#: at the inlet commands no heat at all; this one commands at least the
#: floor, whose spread is below the rated one.
FLOW_MIN_LIFT_K = 5.0


def modulation_floor_flow_c(
    inlet_c: Any, gate_c: Any = None, lift_k: float = FLOW_MIN_LIFT_K
) -> float | None:
    """The flow set-point for the modulation floor, °C, or ``None``.

    The measured inlet (heat-pump return first, then buffer behind a
    mixing valve) plus ``lift_k``: :data:`FLOW_MIN_LIFT_K`, or the configured
    lift (:func:`configured_flow_min_lift_k`). The set-point is a power
    command (tvofi, 2026-10-19): the system water behind it rises slowly,
    so a set-point anchored anywhere but the water it heats commands a
    power the plan never booked. It is the open-loop half: a controller
    that integrates on set-point minus inlet keeps ramping while the inlet
    lags this value, so the arbiter closes it on measured power
    (R10-WATER-SETPOINT-FEEDBACK). ``gate_c`` is the set-point a step that
    does not heat writes; the lift is taken from whichever of the two is
    higher, so a step that heats never writes the value that means off --
    on a tank at or below the gate it did (R10-SETPOINT-BOOST). ``None``
    for an unmeasured inlet.
    """
    inlet = finite_float(inlet_c)
    if inlet is None:
        return None
    gate = finite_float(gate_c)
    return (inlet if gate is None or inlet > gate else gate) + float(lift_k)


def flow_setpoint_for_level(
    planned_kw: Any,
    p_min: Any,
    p_max: Any,
    heat_c: float,
    floor_c: float,
) -> float:
    """Heating flow for one planned level, °C.

    Full modulation holds ``heat_c``, so full power still writes the
    configured ceiling. A positive level below it slides toward
    ``floor_c``, the set-point that commands the modulation floor
    (:func:`modulation_floor_flow_c`), so the pump's own water thermostat
    can realize a lower output; a fixed heating flow never cycles. A
    non-positive level is not a partial — a boost over an idle plan still
    holds ``heat_c``. A missing or fixed band keeps ``heat_c``, which is
    the historical constant.
    """
    heat = float(heat_c)
    planned, lo, hi, floor = map(finite_float, (planned_kw, p_min, p_max, floor_c))
    if planned is None or lo is None or hi is None or floor is None or not math.isfinite(heat):
        return heat
    if planned <= 0.0 or hi - lo <= 0.1:
        return heat
    low = min(floor, heat)
    return low + min(max((planned - lo) / (hi - lo), 0.0), 1.0) * (heat - low)


def configured_flow_heat_c(config: Any, default: float | None = None) -> float:
    """The heating-flow ceiling from config, else ``default`` (°C).

    An absent key reads as :data:`const.DEFAULT_FLOW_HEAT_C`, the value the
    options flow shows for it, named at the read so the untouched-page proof
    (``tests/config_flow_steps.py``) can see that storing it changes
    nothing; ``default`` stands in for a stored value that is not a number.
    Every caller passes ``pump_arbiter.FLOW_HEAT_C``, the same 55 °C.
    """
    fallback = const.DEFAULT_FLOW_HEAT_C if default is None else default
    raw = (config or {}).get(const.CONF_FLOW_HEAT_C, const.DEFAULT_FLOW_HEAT_C)
    number = finite_float(raw)
    return (
        float(fallback) if number is None else number
    )


def configured_flow_min_lift_k(config: Any) -> float:
    """The modulation floor's lift over the measured inlet from config, K.

    :data:`FLOW_MIN_LIFT_K` when absent, unreadable or not positive: a lift
    of zero or less writes the inlet itself at the floor, which commands no
    heat on a step the plan heats -- the value the floor exists to keep off
    the entity. The options flow offers 0.5-15 K. A controller that takes
    the set-point as its return-water target (through a smart-home
    interface input, for one) modulates its compressor on the gap between
    target and return, so the rated 5 K drives it to near full speed at the
    plan's lowest level; such a controller wants about 1-2 K.
    """
    raw = (config or {}).get(const.CONF_FLOW_MIN_LIFT_K, FLOW_MIN_LIFT_K)
    number = finite_float(raw)
    return (
        number if number is not None and number > 0.0 else FLOW_MIN_LIFT_K
    )

def start_flow_min_lift_k(config: Any, start_hysteresis_k: Any = None) -> float:
    """The modulation floor's lift a heating write uses, K.

    The configured lift (:func:`configured_flow_min_lift_k`), never below the
    pump's own heating start hysteresis where one is read
    (``ThermalState.space_start_hysteresis_k``): its controller starts only
    once the target sits that far above the water, so a floor written closer
    books heat on a step the pump never starts. The one lift every reader of
    the floor takes; no hysteresis, or one at or below the configured lift,
    is the configured lift.
    """
    lift = configured_flow_min_lift_k(config)
    hysteresis = finite_float(start_hysteresis_k)
    return lift if hysteresis is None else max(lift, hysteresis)


def dhw_step_target_c(params: ThermalParameters, cycle: bool, grid: Any = None) -> float:
    """The hot-water target a step holds on the pump, °C: the one statement
    of it, which the write, the plan, the duty ledger and the start notice read.

    On a ``cycle`` step (the plan books a disinfection cycle or the pump's
    disinfection switch is held on) the cycle's temperature (``dhw_cycle_temp``,
    the higher of the everyday set-point and the disinfection temperature) at
    or below the tank's hard maximum (``dhw_hard_max_temp``, that temperature
    capped at 70 °C), which no write exceeds. On any other, and where no cycle
    is active, the everyday charge limit (``dhw_everyday_max_c``): above it the
    tank would be held over the user's own limit for good. Holding the everyday set-point through a cycle stopped the
    pump's own thermostat short of the cycle's target (2026-11-01: 60 °C
    planned, 55 °C written back within a minute).

    ``grid`` is the set-point entity's (``inputs.SetpointGrid``): the value
    goes on its step and never above the bound, which is rounded down (everyday
    58, step 5: 55, not 60; everyday 57, disinfection 50, step 5: a cycle
    writes 55). Where the tap takes more of a combi store than the user's limit, that need is rounded up instead: a step
    under it is a charge the pump ends before the plan's floor is met. With none, no entity is written and the target stands as it is.
    """
    target = params.dhw_cycle_temp if cycle else None
    value, limit = (
        (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
        else (target, params.dhw_hard_max_temp)
    )
    if grid is None:
        return min(float(value), float(limit))
    written = cast(float, grid.bounded(float(value), hi=limit))
    if params.dhw_everyday_max_c <= params.dhw_max_temp:
        return written
    return max(written, cast(float, grid.bounded(params.dhw_everyday_max_c, rounding="up", hi=70.0)))


def dhw_start_below_c(target_c: Any, start_hysteresis_k: Any) -> float | None:
    """The tank temperature below which the pump starts a charge, °C, or ``None``.

    The target the step holds less the pump's own hot-water start hysteresis
    (``ThermalState.dhw_start_hysteresis_k``): its tank thermostat starts a
    charge only below that, whatever mode it is handed. ``None`` with no
    target, no hysteresis read, or one not above zero: every charge is then
    taken to start, which is the pump that starts on the mode alone.
    """
    target, hysteresis = finite_float(target_c), finite_float(start_hysteresis_k)
    if target is None or hysteresis is None or hysteresis <= 0.0:
        return None
    return target - hysteresis


def on_threshold_kw(params: ThermalParameters) -> float:
    """The MEASURED draw above which the compressor counts as running, in kW.

    Half the pump's minimum electrical power, floored at
    ``MIN_RUNNING_DRAW_KW``: a running pump draws at least its modulation
    floor, so half of it separates a run from a standby or circulation draw
    with the widest margin. This is the meter's question and not the plan's.
    One formula answered both until R9 D12-s2-01, and the plan lost: reading
    a meter is asking whether the pump DID run, while reading a plan is
    asking whether the pump must, and a plan step the solver priced as duty
    cycling must not be switched off. Readers of a measured draw (the arbiter's
    ledger, the start counter) take this over the learned idle draw,
    ``draw_range.meter_on_kw``; readers of the plan take ``planned_draw_runs``.
    """
    return max(MIN_RUNNING_DRAW_KW, float(params.min_electrical_power) * 0.5)


def immersion_level_kw(params: ThermalParameters) -> float:
    """The MEASURED draw over which the meter carries more than the compressor (#11), in kW."""
    return float(params.max_electrical_power) * const.IMMERSION_FACTOR


def immersion_over(measured_kw: float | None, params: ThermalParameters, commanded_kw: float) -> bool:
    """Whether one reading is the immersion element wearing the pump's meter (#11).

    Over :func:`immersion_level_kw` while the plan commands heat: no
    compressor pulls that. The coordinator's latch counts two of these, and
    the running signal reads the meter as no signal on one, so the two never
    disagree on what over means.
    """
    return (
        measured_kw is not None
        and float(params.max_electrical_power) > 0.1
        and measured_kw > immersion_level_kw(params)
        and commanded_kw > 0.1
    )


def is_sunlit_interval(solar_radiation: float | None) -> bool:
    """Whether an interval's measured sun is past the dark gauge (#2223).

    One question, five readers (two heat-loss folds, gains fold, drift
    refit, and ``learner_progress_view``) -- answered
    once here, on the measured irradiance. ``None`` (no sensor, or a
    sample written before the field existed) reads as no sun, which is how
    the tree reads an unknown irradiance everywhere else.
    """
    return float(solar_radiation or 0.0) > HEAT_LOSS_MAX_SOLAR_W_M2


@dataclass
class ThermalState:
    """Current thermal state of the two-zone system with DHW.

    Falls back to single-zone semantics when two_zone_enabled is False:
    - room_temperature is the single room temp
    - slab_temperature is the single slab temp
    A house of radiators alone has no slab, and slab_temperature stays as it was.
    """

    room_temperature: float = 21.0  # °C (or upper floor temp in two-zone)
    slab_temperature: float = 22.0  # °C
    outdoor_temperature: float = 5.0  # °C

    # Two-zone additions
    upper_floor_temperature: float = 21.0  # °C
    lower_floor_temperature: float = 21.0  # °C
    buffer_tank_temperature: float = 40.0  # °C
    floor_return_temperature: float | None = None  # °C (from real sensor)
    solar_radiation: float = 0.0  # W/m² current solar irradiance
    # A heated upper floor's own slab, °C. None: no such slab, or none kept yet (``emitters.with_upper_slab``).
    upper_slab_temperature: float | None = None

    # DHW state
    dhw_temperature: float = 55.0  # °C current DHW tank temperature
    # Hours since the tank was last known to be at anti-legionella temperature.
    # None means "unknown" and is treated as not due.
    dhw_hours_since_legionella: float | None = None
    # The pump's own start hysteresis per duty, K (``dhw_hysteresis_entity``,
    # ``space_hysteresis_entity``). None: not configured or unread, and every
    # planned charge and every heating write is taken to start the pump.
    dhw_start_hysteresis_k: float | None = None
    space_start_hysteresis_k: float | None = None
    # The hot-water set-point entity's grid (``inputs.SetpointGrid``); None with no entity to write.
    dhw_setpoint_grid: Any = None
    dhw_charge_under_way: bool = True  # a hot-water charge runs now (``pump_signals.with_dhw_under_way``)

    # ECL110 control state
    ecl110_displace_command: float = 0.0  # °C requested parallel shift
    ecl110_effective_displace: float = 0.0  # °C filtered PI/PID effect

    # Whether something other than the heat pump (typically a wood furnace) is
    # currently charging the tanks. Set by the coordinator's detector; the
    # optimizer reads it to suppress discretionary electric hot water.
    external_heat_active: bool = False

    # The live peak guard is holding electric DHW back for the rest of the
    # billed metering window (#7, v4.0.0 T2). Consumed by the same
    # discretionary-DHW suppression gate as external heat; carries no
    # free-heat forecast semantics.
    peak_guard_active: bool = False

    # Measured wood-tank temperature (issue #40). None means "not sensed or
    # not modelled" and reproduces the single-tank abstraction exactly; a
    # value activates the two-tank draw law when the parameters gate it on.
    # None rather than a sentinel temperature so a silent reset is visible.
    wood_tank_temperature: float | None = None

    # Each zone group's air and slab temperature, °C, in the groups' order; a
    # group without a slab holds its place there. None: no groups, or not yet stepped.
    zone_temperatures: tuple[float, ...] | None = None
    zone_slab_temperatures: tuple[float, ...] | None = None
    # False: a tank level kept or assumed (``tank_memory``), never published as measured.
    dhw_publishable: bool = True
    buffer_publishable: bool = True

    def dhw_shown(self, held: float | None) -> float | None:
        """The hot water temperature to publish: ``held``, a reading of this setup, else this level where publishable."""
        if held is not None:
            return held
        return self.dhw_temperature if self.dhw_publishable else None


def weather_or_calm(
    n_steps: int, wind_speeds: Any, precipitation: Any, solar_radiation: Any
) -> tuple[Any, Any, Any]:
    """Wind, precipitation and solar series, each one not given read as calm,
    dry and dark: a zero series of ``n_steps``."""
    return (
        np.zeros(n_steps) if wind_speeds is None else wind_speeds,
        np.zeros(n_steps) if precipitation is None else precipitation,
        np.zeros(n_steps) if solar_radiation is None else solar_radiation,
    )


class Tracks(NamedTuple):
    """What a space trajectory returns: each store at every step's start and at the end, °C, and what
    each step refused and the second source gave, kW. ``wood``, ``source`` and ``upper_slab`` are None
    without one. ``slab`` is the lower floor's, or the upper's where only that exists."""

    room: np.ndarray
    slab: np.ndarray
    upper: np.ndarray
    lower: np.ndarray
    buffer: np.ndarray
    refused: np.ndarray
    wood: np.ndarray | None
    source: np.ndarray | None
    upper_slab: np.ndarray | None


class DhwTracks(NamedTuple):
    """:class:`Tracks` beside the hot-water tank's own track, without what the space side refused."""

    room: np.ndarray
    slab: np.ndarray
    upper: np.ndarray
    lower: np.ndarray
    dhw: np.ndarray
    buffer: np.ndarray
    wood: np.ndarray | None
    source: np.ndarray | None
    upper_slab: np.ndarray | None


def _step_floats(n_steps: int, series: Any, absent: float | None = 0.0) -> list[Any]:
    """A per-step series as Python floats, converted once for a step loop;
    ``absent`` at every step for one not given."""
    return [absent] * n_steps if series is None else np.asarray(series, dtype=float).tolist()


def _nzone_pump_heat(model: ThermalModel, power: np.ndarray, level: Any, weather: WeatherSeries) -> PumpHeat:
    """The pump's heat from ``power``, ``[B, n]`` kW, for the zone groups' step:
    the COP at the step's weather and, behind a valve, at the tank it charges."""
    p = model.params
    throttled = p.mixing_valve_mode in mixing_valve.THROTTLING_MODES
    factor = partload_factor(p, np.broadcast_to(level, power.shape)) if p.cop_partload_derate else None
    outdoor, humidity = weather.outdoor_temps, _step_floats(power.shape[1], weather.humidity, None)

    def heat(i: int, tank: np.ndarray) -> np.ndarray:
        return cast(np.ndarray, delivered_heat_kw(
            p, model._batch_cop(outdoor[i], humidity[i], tank, throttled), power[:, i],
            factor=None if factor is None else factor[:, i]))

    return heat


def _step_horizon(
    model: ThermalModel, electrical_power: float, air: tuple[float, float, float, float], humidity: float | None,
    external_heat_kw: float, buffer_exo_kw: float, source: SourceStep | None,
    room_heat_kw: tuple[float, ...] | None, level_kw: float | None, measured_kw: float | None,
) -> tuple[PumpHeat, WeatherSeries]:
    """One step's scalars as the zone groups' step takes them: the pump's heat,
    a meter's figure where one read it, and a horizon of one step. ``air`` is
    the outdoor temperature, wind, rain and sun."""
    outdoor, wind, rain, sun = (np.array([value], dtype=float) for value in air)
    weather = WeatherSeries(
        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=sun,
        humidity=None if humidity is None else np.array([humidity]),
        external_heat_kw=np.array([external_heat_kw]), buffer_exo_kw=np.array([buffer_exo_kw]),
        second_source=None if source is None else SecondSource(
            capacity_kw=np.array([source.capacity_kw]), hold_temp_c=source.hold_temp_c,
            design_spread_k=source.design_spread_k),
        room_heat_kw=None if room_heat_kw is None else np.array([room_heat_kw]))
    if measured_kw is not None:
        return (lambda _i, tank: np.full_like(tank, measured_kw)), weather
    power = np.array([[float(electrical_power)]])
    return _nzone_pump_heat(model, power, power if level_kw is None else level_kw, weather), weather


@dataclass(frozen=True, slots=True)
class DhwStore:
    """The store the hot-water recursions integrate (R10-COMBI-TANK design, Shape).

    Off combi: the separate DHW tank's own values, and both transforms are the
    identity (they return their argument, so every plan is byte-identical).
    In combi: the buffer store, one mixed node, seen through the exchanger. A
    limit stated at the tap enters the store frame through
    ``store_temp_for_tap``; a store temperature reaches the tap through
    ``tap_temp_for_store``. The legionella target is a store temperature
    (standing water reaches the store's own), so it never passes through either.
    """

    capacity_kwh_per_c: float
    ua_kw_per_c: float
    volume_l: float
    charge_max_temp: float
    rating_max_temp: float
    effectiveness: float
    inlet_c: float
    combi: bool
    #: The air the store stands in, °C (``tank_room_temp``; a combi store's is ``buffer_room_temp``).
    ambient_c: float = DEFAULT_TANK_ROOM_TEMP
    #: ``ThermalParameters.combi_store_limited``.
    limited: bool = False

    def store_temp_for_tap(self, tap_c: float) -> float:
        """The store temperature at which the tap delivers ``tap_c``."""
        if not self.combi:
            return tap_c
        return self.inlet_c + (tap_c - self.inlet_c) / self.effectiveness

    def tap_temp_for_store(self, store_c: float) -> float:
        """The tap temperature a store at ``store_c`` delivers."""
        if not self.combi:
            return store_c
        return self.inlet_c + self.effectiveness * (store_c - self.inlet_c)

    def space_flux(self, space_net_kw: np.ndarray | None) -> np.ndarray | None:
        """The space side's net flux as this store sees it: a separate tank
        shares no water with the space side, so for it the series is dead."""
        return space_net_kw if self.combi else None


class StepEnd(NamedTuple):
    """Where a store that also feeds the rooms ends a step: at ``bare_c`` without the hot-water charge, ``k_per_kw`` higher for each kW
    of it. The rooms can take several K within a step, so a limit read at the start refused heat the store had room for."""

    bare_c: Any
    k_per_kw: Any
    rating_c: float


def charge_reads(store: DhwStore, temp: float, draw_nominal_kw: float, beside_kw: float, dt_hours: float) -> Any:
    """What a charge's limits are read at (:func:`dhw_cap_per_cop_kw`): a separate tank's temperature, or a combi store's
    :class:`StepEnd` beside the space side's flux ``beside_kw``."""
    if not store.combi or store.capacity_kwh_per_c <= 0.0:
        return temp
    bare = store_step(store, temp, beside_kw, draw_nominal_kw, store.ambient_c, dt_hours)[0]
    return StepEnd(bare, dt_hours / store.capacity_kwh_per_c, store.rating_max_temp)


def _combi_flux_beside(
    store: DhwStore, temp: float, dhw_kw: float, step: Any, draw_nominal_kw: float, charge_at: Any, dt_hours: float,
) -> float:
    """The hot water's net flux into a combi store at ``temp`` over one step: ``charge_at`` the end the space ``step`` itself reaches,
    whose emitters take more from a warmer store."""
    net = partial(_combi_net_kw, store, temp, draw_nominal_kw, dt_hours)
    drawn = net(0.0)
    if not dhw_kw > 0.0:
        return drawn
    bare = step(buffer_exo_kw=drawn).buffer_tank_temperature
    reads = StepEnd(bare, dt_hours / store.capacity_kwh_per_c, store.rating_max_temp)
    probe = charge_at(reads)
    if not probe > 0.0:
        return drawn
    rise = (step(buffer_exo_kw=net(probe)).buffer_tank_temperature - bare) / probe
    return net(charge_at(reads._replace(k_per_kw=rise)) if rise > 0.0 else probe)


def _combi_net_kw(store: DhwStore, temp: float, draw_nominal_kw: float, dt_hours: float, charge_kw: float) -> float:
    """A hot-water charge less the draw debited at the tap, held to what the store has over ``dt_hours`` (``combi_net_floored_kw``)."""
    draw = draw_nominal_kw * dhw_draw_scale(store.tap_temp_for_store(temp), store.inlet_c)
    return float(combi_net_floored_kw(store, temp, charge_kw - draw, dt_hours))


def combi_store_of(p: ThermalParameters) -> DhwStore | None:
    """The combi store, or None off combi: read once per walk, never per step."""
    if not p.combi_tank_active:
        return None
    return dhw_store_of(p)


def _combi_effectiveness(p: ThermalParameters) -> float:
    """A combi store's exchanger effectiveness, one that is not a number above the floor read as the floor."""
    eps = float(p.combi_dhw_effectiveness)
    return min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR else COMBI_DHW_EFFECTIVENESS_FLOOR


def dhw_store_of(p: ThermalParameters) -> DhwStore:
    """``ThermalParameters.dhw_store``: the separate tank, or the combi store.

    In combi the capacity and loss are the buffer's (over the store volume,
    potable water included), the charge limit (``dhw_everyday_max_c``) and the
    rating, which never lies under it, are the tighter of the DHW and buffer
    ones, and an effectiveness that is not a number above
    the floor reads as the floor, the guard ``ThermalParameters.clamp`` gives
    every divisor.
    """
    if not p.combi_tank_active:
        return DhwStore(
            p.dhw_tank_thermal_mass, p.dhw_tank_heat_loss_coefficient,
            p.dhw_tank_volume, p.dhw_max_temp, p.dhw_hard_max_temp, 1.0,
            p.dhw_inlet_reference, False, p.tank_room_temp,
        )
    everyday = p.dhw_everyday_max_c
    return DhwStore(
        buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
        p.buffer_store_volume, min(everyday, p.buffer_max_temp),
        min(max(p.dhw_hard_max_temp, everyday), p.buffer_max_temp), _combi_effectiveness(p),
        p.dhw_inlet_reference, True, p.buffer_room_temp, p.combi_store_limited,
    )


def store_step(
    store: DhwStore, temp: float, heat_in_kw: float, draw_nominal_kw: float,
    ambient_temp: float, dt_hours: float,
) -> tuple[float, float, float, float]:
    """One step of a hot-water store, the separate tank and the combi store
    alike: ``(new temp, refused kW, floor-injected kW, draw kW)``.

    ``heat_in_kw`` is everything entering the node but the draw and the
    standing loss: the pump's DHW charge, plus in combi the space side's net
    flux. The three rules, each booked so the step balances exactly,
    ``C * dT = (heat_in - draw - loss - refused + injected) * dt``:

    * The draw is the NOMINAL demand (volume heated from the inlet to the
      setpoint) debited at the TAP temperature through ``dhw_draw_scale``. At
      or above the 40 °C mixed-use temperature the tap mixes, so the enthalpy
      removed stays nominal (the ``MixedHotWater`` convention); below it the
      store delivers only the rise it holds. Referencing the setpoint instead
      under-debited the 40..setpoint band by up to a third and booked the
      deleted demand as savings (v4.0.5 review). Demand-side quantities (the
      planner's ready-energy targets, the always-hot baseline) stay nominal.
    * The rating clamps only the charging direction, and the refused heat is
      booked, never deleted: the published trajectory replays pinned plans
      and legionella boosts that no planner pre-clamped. The rating, not the
      everyday charge limit, or a disinfection boost would silently fall short.
    * The floor is the inlet or the surroundings, whichever is lower: an inlet
      above ambient would make the floor a heat source with no physical
      origin (R6-D2-02). With the scaled draw it is a no-op safety bound, and
      any heat it does fabricate is booked.
    """
    capacity = store.capacity_kwh_per_c
    if capacity <= 0.0:
        return temp, 0.0, 0.0, 0.0
    draw = draw_nominal_kw * dhw_draw_scale(store.tap_temp_for_store(temp), store.inlet_c)
    d_temp = (heat_in_kw - draw - store.ua_kw_per_c * (temp - ambient_temp)) / capacity
    cap = max(0.0, store.rating_max_temp - temp) / max(dt_hours, 1e-6)
    refused = 0.0
    if d_temp > cap:
        refused, d_temp = (d_temp - cap) * capacity, cap
    new_temp = temp + d_temp * dt_hours
    floor = min(store.inlet_c, ambient_temp)
    injected = 0.0
    if new_temp < floor:
        injected, new_temp = (floor - new_temp) * capacity / max(dt_hours, 1e-6), floor
    return new_temp, refused, injected, draw


def dhw_mixed_litres(p: ThermalParameters, tank_c: float, mixed_c: float) -> float:
    """Litres of ``mixed_c`` water the hot-water store at ``tank_c`` holds (#28).

    The separate tank: its volume delivered by displacement and mixed down,
    ``V * (T - T_in) / (T_mix - T_in)``. A combi store, one mixed node: the
    heat above the store temperature at which the tap stops reaching
    ``mixed_c``, over what a litre of it takes from the inlet. The caller
    refuses ``mixed_c`` within a kelvin of the inlet.
    """
    store = p.dhw_store
    if not store.combi:
        return p.dhw_tank_volume * max(0.0, tank_c - store.inlet_c) / (mixed_c - store.inlet_c)
    usable_kwh = store.capacity_kwh_per_c * max(0.0, tank_c - store.store_temp_for_tap(mixed_c))
    return usable_kwh / (WATER_SPECIFIC_HEAT * (mixed_c - store.inlet_c))


def combi_dhw_net_kw(
    model: ThermalModel, store: DhwStore, temp: float, dhw_power_kw: float,
    draw_nominal_kw: float, outdoor_temp: float, humidity: float | None = None,
    *, dt_hours: float, level_kw: float | None = None, reads: Any = None,
) -> float:
    """The hot-water side's net flux into a combi store at ``temp``, kW."""
    if reads is None:
        reads = charge_reads(store, temp, draw_nominal_kw, 0.0, dt_hours)
    charge = dhw_charge_kw(model, temp, dhw_power_kw, outdoor_temp, humidity, level_kw, reads)
    return _combi_net_kw(store, temp, draw_nominal_kw, dt_hours, charge)


def outlet_bounded_kw(
    p: ThermalParameters, store: DhwStore, heat_kw: float, temp: float, dt_hours: float,
) -> float:
    """``heat_kw`` of hot-water charge, no more than lifts a store at ``temp``
    to the pump's maximum outlet in this step; unbounded where none is entered."""
    ceiling = p.pump_max_outlet_c
    if ceiling is None or not heat_kw > 0.0:
        return heat_kw
    return min(heat_kw, max(ceiling - temp, 0.0) * store.capacity_kwh_per_c / max(dt_hours, 1e-6))


def dhw_charge_kw(
    model: ThermalModel, temp: float, dhw_power_kw: float, outdoor_temp: float,
    humidity: float | None = None, level_kw: float | None = None, reads: Any = None,
) -> float:
    """The heat a DHW draw of ``dhw_power_kw`` puts into a store at ``temp``,
    at the DHW COP at the pump's outlet, bounded by the taper (:func:`dhw_heat_kw`):
    the charge term of the separate tank and the combi store. ``level_kw`` is
    :func:`delivered_heat_kw`'s, ``reads`` :func:`charge_reads`'s."""
    cop = model.marginal_cop(outdoor_temp, "dhw", temp, humidity)
    return float(dhw_heat_kw(model.params, cop, temp if reads is None else reads, dhw_power_kw, level_kw))


def combi_dhw_net_series(
    model: ThermalModel, temps: Any, dhw_power: Any, draw_rates: Any,
    outdoor_temps: Any, humidity: Any = None, *, dt_hours: float, level_kw: Any = None, space_net_kw: Any = None,
) -> np.ndarray:
    """``combi_dhw_net_kw`` per step along a DHW plan's own store trajectory ``temps`` (length n + 1)."""
    store, outlet = model.params.dhw_store, model.params.pump_max_outlet_c
    top = store.rating_max_temp if outlet is None else min(store.rating_max_temp, outlet)
    series, before = np.zeros(len(dhw_power)), 0.0
    for i in range(len(dhw_power)):
        temp, after, draw = float(temps[i]), float(temps[i + 1]), float(draw_rates[i])
        under = after < top - 1e-6
        reads = after if under else charge_reads(
            store, temp, draw, before if space_net_kw is None else float(space_net_kw[i]), dt_hours)
        series[i] = combi_dhw_net_kw(
            model, store, temp, float(dhw_power[i]), draw, float(outdoor_temps[i]),
            None if humidity is None else float(humidity[i]),
            dt_hours=dt_hours, level_kw=None if level_kw is None else float(level_kw[i]), reads=reads)
        before = _space_net_kw(store, temp, after, float(series[i]), dt_hours) if under else before
    return series


def _space_net_kw(store: DhwStore, temp: Any, after: Any, dhw_net_kw: Any, dt_hours: float) -> Any:
    """:func:`combi_space_net_kw` over one step."""
    return store.capacity_kwh_per_c * (after - temp) / max(dt_hours, 1e-6) + store.ua_kw_per_c * (temp - store.ambient_c) - dhw_net_kw


def combi_space_net_kw(
    store: DhwStore, buffer_temps: Any, dhw_net_kw: Any, dt_hours: float,
) -> np.ndarray:
    """The space side's net flux into a combi store, kW per step: what the
    store gained along a space trajectory, plus its standing loss, less the
    hot-water flux that trajectory was simulated with. The series the DHW
    planner's recursions take as ``tank_exo_kw``, so heat moved by either side
    is counted once and the loss once (R10-COMBI-TANK design, Solver)."""
    temps = np.asarray(buffer_temps, dtype=float)
    return np.asarray(_space_net_kw(store, temps[:-1], temps[1:], np.asarray(dhw_net_kw, dtype=float), dt_hours))


def _opened(
    p: ThermalParameters, start: ThermalState, shape: tuple[int, ...],
) -> tuple[House, ThermalState, list[Any]]:
    """The house's slabs and circuits, ``start`` with the slabs they have, and the trajectory arrays of ``shape``, at ``start`` all along.
    These are the room, slab, upper and lower floors, tank, wood tank and upper slab, ``None`` for a store the house has not."""
    house, start = opened_house(p, start)
    floors = house.floors
    slab, upper_slab = (start.slab_temperature, None) if len(floors) < 2 else kept_slabs(
        floors, (start.upper_slab_temperature, start.slab_temperature), start.slab_temperature)
    return house, start, [None if first is None else np.full(shape, first, dtype=float) for first in (
        start.room_temperature, slab, start.upper_floor_temperature, start.lower_floor_temperature,
        start.buffer_tank_temperature, start.wood_tank_temperature, upper_slab)]


def partload_derate_limit(min_power: Any, max_power: Any) -> float:
    """The derate at which delivered heat stops rising with power on the band.

    ``heat = cop * P * (1 - d * (P - p_min) / band)`` has slope
    ``cop * (1 - d * (band + p_max) / band)`` at ``p_max``, its least on the
    band, so heat rises across the whole band exactly while ``d`` is below
    ``band / (band + p_max)``; at or above it more power buys less heat, which
    no vapour-compression pump does. Infinite for an empty band, where the
    factor is 1 and a derate prices nothing."""
    p_min = const.finite_float(min_power, DEFAULT_HEAT_PUMP_MIN_POWER)
    p_max = const.finite_float(max_power, DEFAULT_HEAT_PUMP_MAX_POWER)
    band = p_max - p_min
    if band <= 0.0 or band + p_max <= 0.0:
        return float("inf")
    return band / (band + p_max)


def _partload_derate(value: Any, params: ThermalParameters | None = None) -> float:
    """A configured part-load derate, or the 0 default when it is not a
    number inside [0, ``MAX_HEAT_PUMP_COP_PARTLOAD_DERATE``] or, given the
    parameters, not strictly below their band's ``partload_derate_limit``.

    Refused to 0 rather than clamped to the limit: a clamp would price a
    derate nobody configured, and the limit itself is a pump whose heat stops
    rising at max power. 0 is the term off, every plan as it was before it,
    and the options page names the refusal on the field."""
    derate = const.finite_float(value, DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE)
    limit = float("inf") if params is None else partload_derate_limit(
        params.min_electrical_power, params.max_electrical_power)
    if 0.0 <= derate <= MAX_HEAT_PUMP_COP_PARTLOAD_DERATE:
        return derate if derate < limit else DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE
    return DEFAULT_HEAT_PUMP_COP_PARTLOAD_DERATE


def partload_factor(params: ThermalParameters, electrical_power: Any) -> Any:
    """COP multiplier at ``electrical_power`` kW: 1 at or below the modulation
    floor (a lower draw duty-cycles at the floor), falling linearly to
    ``1 - cop_partload_derate`` at max power, as heat-exchanger approach grows
    with the heat rate. The hot-water schedule takes it too, on top of its own
    tank lift (``compute_cop_dhw``). Elementwise, so the batch twin's rows and
    the scalar step share it: 1 at every draw of a fixed-speed pump."""
    band = params.max_electrical_power - params.min_electrical_power
    if band <= 0.0:
        return 1.0 if type(electrical_power) in (int, float) else np.ones_like(electrical_power, dtype=float)[()]
    x = (electrical_power - params.min_electrical_power) / band
    # min/max keep a scalar a float; np.clip is the same IEEE op per row.
    x = (0.0 if x < 0.0 else (1.0 if x > 1.0 else x)) if type(x) in (int, float) else (min(max(float(x), 0.0), 1.0) if np.ndim(x) == 0 else np.clip(x, 0.0, 1.0))
    return 1.0 - params.cop_partload_derate * x


def heat_per_cop_kw(params: ThermalParameters, electrical_power: Any, cop: Any = None, beside_kw: Any = 0.0) -> Any:
    """Heat per unit of COP at ``electrical_power`` kW: the draw itself while
    the derate is 0, else the draw times its part-load factor.

    It depends on the draw alone, so a loop whose COP moves per sub-step
    (the batch twin, the hot-water refresh) takes it once for the whole
    schedule and multiplies by each step's COP, instead of re-deriving it in
    every sub-step: that per-sub-step call was stress.py's production-call
    channel firing at 1.051x-1.064x. Elementwise, like ``partload_factor``,
    so a schedule's rows and a scalar step get the same IEEE product.

    ``cop`` floors it as :func:`delivered_heat_kw` is floored: the draw's heat
    is never under the draw itself where the COP is 1 or more (#4651).
    ``beside_kw`` is the other leg's draw in the same step (#4656)."""
    if not params.cop_partload_derate:
        return electrical_power
    factor = partload_factor(params, electrical_power + beside_kw)
    return electrical_power * (factor if cop is None else cop_law.derated_factor(cop, factor))


def pump_heat_now_kw(
    model: ThermalModel, measured_kw: float | None, outdoor_c: float, power_kw: float | None, tank_c: float | None = None,
) -> float | None:
    """The pump's heat now, kW: the meter's where one reads it, else the
    model's at the measured draw, into ``tank_c`` where given; None with neither."""
    if measured_kw is not None:
        return measured_kw
    if power_kw is None:
        return None
    cop = model.compute_cop(outdoor_c, humidity=model.params.ambient_humidity, flow_temp=tank_c)
    return float(delivered_heat_kw(model.params, cop, power_kw))


def power_for_heat_per_cop_kw(params: ThermalParameters, heat_per_cop: Any, hours: float = 1.0, cop: Any = None, beside_kw: float = 0.0) -> Any:
    """The inverse of :func:`heat_per_cop_kw`: the electrical kW whose heat per
    unit of COP is ``heat_per_cop`` -- ``heat / cop`` in, the draw out.

    The input itself while the derate is 0, so an inverse conversion with no
    part-load term is byte-identical to the ``heat / cop`` it replaces. On the
    band ``h = P - a * P * (P - p_min)``, ``a = d / band``, is quadratic, and
    the draw is its smaller positive root, the one on the rising branch
    ``_partload_derate`` keeps the band to: ``2h / (b + sqrt(b^2 - 4ah))``
    with ``b = 1 + a * p_min``, the form that stays exact as ``a`` falls.
    Below the floor the factor is 1 and the draw is ``h``; past max power the
    factor is held, so it is ``h / (1 - d)``. Elementwise, like the forward.

    ``hours`` reads ``heat_per_cop`` as an energy over that many hours of
    steady draw and returns the electrical kWh: the band scales with it, so a
    day's total converts without a division and multiplication that would
    leave the zero-derate answer an ulp off ``heat / cop``. ``cop`` floors the
    law as the forward's does: the draw is never more than the heat itself.
    Beside another leg's ``beside_kw`` the band starts that much lower."""
    d = params.cop_partload_derate
    band = (params.max_electrical_power - params.min_electrical_power) * hours
    if not d or band <= 0.0:
        return heat_per_cop
    p_min, p_max = ((edge - beside_kw) * hours for edge in (params.min_electrical_power, params.max_electrical_power))
    h = np.asarray(heat_per_cop, dtype=float)
    a = d / band
    b = 1.0 + a * p_min
    on_band = 2.0 * h / (b + np.sqrt(np.maximum(b * b - 4.0 * a * h, 0.0)))
    held = h / (1.0 - d)
    power = np.where(h <= p_min, h, np.where(held >= p_max, held, on_band))
    if cop is not None:
        power = np.where(np.asarray(cop) >= 1.0, np.minimum(power, h * cop), power)
    return float(power) if np.ndim(power) == 0 else power


def refill_power_kwh(
    params: ThermalParameters, heat_per_cop_kwh: float, hours: float, heat_kwh: float | None = None,
) -> float:
    """The electrical kWh that buys back ``heat_per_cop_kwh`` (heat over COP)
    as a steady draw over ``hours``: :func:`power_for_heat_per_cop_kw` at that
    rate, so a refill above the modulation floor pays its part-load derate.

    Sign-symmetric: a surplus is credited at the law a deficit is charged at.
    The input itself, bit for bit, while the derate is 0 or ``hours`` is not
    positive: the inverse passes ``abs`` through unchanged there (its own
    ``band <= 0`` guard) and ``copysign`` restores the sign. ``heat_kwh`` is
    the heat itself, over stores of several COPs: their mean floors the law."""
    cop = abs(heat_kwh / heat_per_cop_kwh) if heat_kwh and heat_per_cop_kwh else None
    return math.copysign(power_for_heat_per_cop_kw(params, abs(heat_per_cop_kwh), hours, cop), heat_per_cop_kwh)


def added_power_for_heat_per_cop_kw(
    params: ThermalParameters, power_kw: Any, heat_per_cop: Any, cop: Any = None, beside_kw: float = 0.0,
) -> Any:
    """The draw to add to ``power_kw`` so its heat per unit of COP grows by
    ``heat_per_cop`` (negative: falls by it): a top-up, or a cut, of a step
    already planned. On the band one kW more buys less heat at a higher draw,
    so the increment is not the plain quotient's even where the total is.

    ``heat_per_cop`` itself while the derate is 0, so ``plan + increment`` is
    byte-identical to the ``plan + heat / cop`` it replaces."""
    if not params.cop_partload_derate:
        return heat_per_cop
    return power_for_heat_per_cop_kw(
        params, heat_per_cop_kw(params, power_kw, cop, beside_kw) + heat_per_cop, 1.0, cop, beside_kw) - power_kw


def dhw_cap_per_cop_kw(params: ThermalParameters, temp: Any, cop: Any = None) -> Any | None:
    """The hot-water charge's taper at the pump's maximum outlet, as heat per
    unit of COP (``valve_store.dhw_heat_cap_kw`` at the pump's full draw), or
    ``None`` where nothing tapers. ``cop`` floors it as the law it bounds is
    floored (:func:`heat_per_cop_kw`); above the floor the COP cancels. Every
    hot-water power<->heat conversion takes it through the three functions
    below and nowhere else. A combi store's ``temp`` is its :class:`StepEnd`:
    the taper is taken where the step ends with the charge in it, and the
    charge stops at the store's rating and at the pump's outlet."""
    outlet = params.pump_max_outlet_c
    if outlet is None and not isinstance(temp, StepEnd):
        return None
    full = heat_per_cop_kw(params, params.max_electrical_power, cop)
    if not isinstance(temp, StepEnd):
        return dhw_heat_cap_kw(full, temp, params.charge_offset_dhw_k, outlet)
    k_per_cop = cop * temp.k_per_kw
    room = np.maximum((temp.rating_c if outlet is None else min(temp.rating_c, outlet)) - temp.bare_c, 0.0) / k_per_cop
    taper = dhw_heat_cap_kw(full, temp.bare_c, params.charge_offset_dhw_k, outlet)
    if outlet is None or taper is None:
        return room
    return np.minimum(room, taper / (1.0 + dhw_heat_cap_kw(full, outlet - 1.0, params.charge_offset_dhw_k, outlet) * k_per_cop))


def dhw_heat_per_cop_kw(params: ThermalParameters, temp: Any, power_kw: Any, cop: Any = None, beside_kw: Any = 0.0) -> Any:
    """:func:`heat_per_cop_kw` of a hot-water draw into a tank at ``temp``,
    under the taper."""
    per_cop, cap = heat_per_cop_kw(params, power_kw, cop, beside_kw), dhw_cap_per_cop_kw(params, temp, cop)
    return per_cop if cap is None else np.minimum(per_cop, cap)


def dhw_heat_kw(
    params: ThermalParameters, cop: Any, temp: Any, power_kw: Any, level_kw: float | np.ndarray | None = None,
) -> Any:
    """The forward hot-water charge law: the heat a draw of ``power_kw`` puts
    into a tank at ``temp`` at ``cop`` (:func:`delivered_heat_kw`), bounded by
    the taper."""
    heat, cap = delivered_heat_kw(params, cop, power_kw, level_kw), dhw_cap_per_cop_kw(params, temp, cop)
    return heat if cap is None else np.minimum(heat, cop * cap)


def dhw_power_kw(params: ThermalParameters, temp: Any, heat_per_cop: Any, cop: Any = None, beside_kw: Any = 0.0) -> Any:
    """The inverse: the draw for a heat per unit of COP at ``temp``; asking past
    the taper buys only the taper, so no plan books a charge that ends short.
    The top-up from zero power: ``heat_per_cop_kw`` of 0 is 0."""
    return dhw_added_power_kw(params, temp, 0.0, heat_per_cop, cop, beside_kw)


def dhw_added_power_kw(params: ThermalParameters, temp: Any, power_kw: Any, heat_per_cop: Any, cop: Any = None, beside_kw: Any = 0.0) -> Any:
    """The inverse for a top-up of a step already at ``power_kw``: the increment
    buys only the room left under the taper."""
    cap = dhw_cap_per_cop_kw(params, temp, cop)
    if cap is not None:
        heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw(params, power_kw, cop, beside_kw), 0.0))
    return added_power_for_heat_per_cop_kw(params, power_kw, heat_per_cop, cop, beside_kw)


def delivered_heat_kw(
    params: ThermalParameters, cop: Any, electrical_power: Any,
    level_kw: float | np.ndarray | None = None, *, factor: Any = None,
) -> Any:
    """Heat the pump delivers at ``cop`` and ``electrical_power``, space or hot
    water: the part-load derated COP (``cop_law.derated_cop``) times the draw.

    ``level_kw`` is the compressor's whole draw where another channel runs in
    the same step (#4656); without it the draw is the level. ``factor`` hands
    in a :func:`partload_factor` already taken, which the batch does once per
    schedule: taken per sub-step it was stress.py's production-call channel.

    Exactly ``cop * electrical_power`` while the derate is 0, so a plan with
    no part-load term is byte-identical to one priced before it."""
    if not params.cop_partload_derate:
        return cop * electrical_power
    if factor is None:
        factor = partload_factor(params, electrical_power if level_kw is None else level_kw)
    return cop_law.derated_cop(cop, factor) * electrical_power


def power_for_heat_kw(params: ThermalParameters, cop: float, heat: float, hours: float = 1.0) -> float:
    """The inverse of :func:`delivered_heat_kw` at its own level: the draw
    that delivers ``heat``, never more than the resistive heat itself where
    ``cop`` is 1 or more. ``hours`` is :func:`power_for_heat_per_cop_kw`'s:
    kWh in, kWh out."""
    return float(power_for_heat_per_cop_kw(params, heat / cop, hours, cop))


# DHW draw pattern: normalized hourly multipliers (24 values, sum=24)
# Morning peak (6-9), evening peak (17-21), low overnight
DHW_HOURLY_DRAW_PATTERN: list[float] = [
    0.2, 0.1, 0.1, 0.1, 0.2, 0.5,   # 00-05: very low
    1.5, 2.5, 2.0, 1.0, 0.8, 0.7,   # 06-11: morning peak
    0.8, 0.7, 0.6, 0.6, 0.8, 1.5,   # 12-17: afternoon
    2.0, 2.2, 1.8, 1.2, 0.8, 0.4,   # 18-23: evening peak
]
_DHW_SUM = sum(DHW_HOURLY_DRAW_PATTERN)
DHW_HOURLY_DRAW_PATTERN = [x * 24.0 / _DHW_SUM for x in DHW_HOURLY_DRAW_PATTERN]


def saturation_vapor_pressure(temp_c: float) -> float:
    """Magnus saturation vapour pressure over water, hPa (T5 #54).

    Magnus-Tetens with the WMO coefficients; agrees with steam tables
    within ~0.2 hPa up to 40 °C (73.67 vs 73.85 hPa at 40 °C).
    """
    return 6.112 * math.exp(17.62 * temp_c / (243.12 + temp_c))


def dew_point_for_pressure(vapor_pressure_hpa: float) -> float:
    """The Magnus inverse: temperature at which this pressure saturates."""
    ln = math.log(max(vapor_pressure_hpa, 1e-9) / 6.112)
    return 243.12 * ln / (17.62 - ln)


def mold_safe_room_floor(
    room_temp_c: float,
    indoor_rh_percent: float,
    outdoor_temp_c: float,
    frsi: float,
    surface_rh_limit: float = 0.8,
) -> float:
    """Lowest room temperature keeping the worst surface under mold RH (#54).

    The indoor vapour pressure is taken from the measured room state and
    held constant — cooling the room does not remove moisture. The worst
    surface sits at ``T_out + fRsi (T_room − T_out)``; its RH stays under
    the limit iff the surface stays above the dew point of
    ``e / limit``, which inverts to a closed-form floor on the room:

        T_room ≥ T_out + (T_dew(e / limit) − T_out) / fRsi

    Colder outside means a higher floor (fRsi < 1), which is the physics
    the guard exists for.
    """
    frsi = min(max(frsi, 0.3), 0.98)
    rh = min(max(indoor_rh_percent, 0.0), 100.0) / 100.0
    e = rh * saturation_vapor_pressure(room_temp_c)
    if e <= 1e-9:
        return -100.0  # bone-dry air: no floor at all
    t_surface_min = dew_point_for_pressure(e / max(surface_rh_limit, 0.05))
    return outdoor_temp_c + (t_surface_min - outdoor_temp_c) / frsi


def dhw_coil_draw_reduction(
    draw_kw: float,
    wood_temp: float,
    dhw_setpoint: float,
    inlet_temp: float = DEFAULT_DHW_INLET_TEMP,
) -> tuple[float, float]:
    """The DHW draw after the wood-tank refill coil, and the coil's heat.

    The owner's DHW tank refills through a coil immersed in the wood tank
    (v3.15.1): cold mains water enters at ``inlet_temp`` and
    leaves the coil at ``mains + ε·(T_wood − mains)⁺``, never usefully
    hotter than the DHW setpoint the draw model heats to. The draw the
    electric side must cover scales with the remaining temperature rise,
    and the exact difference is the heat the coil pulled from the wood
    tank — the two are one identity, so conservation holds by
    construction.

    ``inlet_temp`` must be the same reference the draw itself was computed
    from — ``ThermalParameters.dhw_inlet_reference`` at every real call
    site. Hard-coding a fixed 10 °C here while the draw used the
    live/seasonal inlet split a (setpoint − 4 °C)-sized winter draw with
    10 °C-based ratios: the identity still held arithmetically but both
    halves were misallocated between the wood tank and the electric side.
    The default is ``DEFAULT_DHW_INLET_TEMP``, the configured mean's own.

    Returns ``(reduced_draw_kw, coil_heat_kw)`` with
    ``reduced + coil == draw`` exactly. Pure and module-level (the hot-water savings baseline itself is
    coil-free in ``dhw_planner._baseline_dhw_economics``). Both halves
    are NOMINAL: a tank below the mixed-use temperature is debited the
    reduced draw on ``dhw_draw_scale``, so the wood tank gives up the coil
    heat on that same scale (``ThermalModel.apply_dhw_coil``).
    """
    if draw_kw <= 0.0:
        return draw_kw, 0.0
    t_in = inlet_temp + DHW_WOOD_COIL_EFFECTIVENESS * max(
        0.0, wood_temp - inlet_temp
    )
    t_in = min(t_in, dhw_setpoint)
    span = max(dhw_setpoint - inlet_temp, 1e-6)
    reduced = draw_kw * max(0.0, dhw_setpoint - t_in) / span
    return reduced, draw_kw - reduced


def dhw_draw_scale(dhw_temp: float, inlet_temp: float) -> float:
    """The share of a nominal draw a tank at ``dhw_temp`` actually loses.

    A nominal draw is volume heated from the inlet to the setpoint. At or
    above ``DHW_MIXED_USE_TEMP`` the tap mixes, so the enthalpy removed stays
    nominal; below it the tank can only deliver the rise it holds, so the
    debit scales with ``(T - inlet) / (T_use - inlet)`` (see
    ``ThermalModel.simulate_dhw_step``). One rule for the tank's debit, the
    coil's wood debit and the planner's capacity clamp, so none can drift.
    """
    span = max(DHW_MIXED_USE_TEMP - inlet_temp, 1e-6)
    return min(1.0, max(0.0, dhw_temp - inlet_temp) / span)


def step_humidity(humidity: np.ndarray | None, i: int) -> float | None:
    """Step ``i``'s forecast humidity; None falls back to the ambient (#1520)."""
    return None if humidity is None else float(humidity[i])


def mean_humidity(humidity: np.ndarray | None) -> float | None:
    """The humidity a horizon-mean outdoor valuation prices at (#1520)."""
    return None if humidity is None else float(np.nanmean(humidity))


def learner_newton_step(
    current: float,
    base_u: float,
    capacity: float,
    residual: float,
    delta_t: float,
    dt_hours: float,
    *,
    trust_region: float,
    alpha: float,
) -> tuple[float, float] | None:
    """One bounded Newton step for a multiplicative heat-loss correction.

    Single-zone dynamics make the predicted temperature change linear in UA
    with slope ``-(T - T_out)*dt / C``, so a residual of ``e`` degrees implies
    ``dUA = -e*C / (dT*dt)``. Returns ``(target, updated)`` for a correction
    sitting at ``current``, or ``None`` where the sample yields no finite one.

    Both heat-loss learners take this same step -- the house scale about the
    upper zone, the lower-floor ratio about the lower one -- which is why it
    lives here rather than at either call site (#193).

    The target is bounded symmetrically about the current value rather than
    discarded or clamped to fixed global bounds. Discarding was one-sided: a
    warm-side residual of +0.13 C, inside sensor noise, drove the target
    non-positive and threw the sample away while cold-side residuals were kept
    to the full guard, so zero-mean noise ratcheted the scale 1.0 -> 1.2 in 60
    days at sigma=0.1 C. Fixed global bounds only slow that, because their
    midpoint is not the current estimate and symmetric noise then clips
    asymmetrically. The lower zone needs the trust region most: its standalone
    time constant ``C/u`` is over a hundred hours, so a residual of +0.12 K
    already implies a dU larger than the whole coefficient -- a negative
    target, on exactly the intervals where the house lost less than predicted.

    No sample moves the estimate by more than ``alpha * trust_region`` of
    it: the EWMA moves ``alpha`` of the way to a target at most
    ``trust_region * current`` away. That is the per-interval rate limit;
    a separate clip after the EWMA could never bind and was removed
    (R10-DEAD-RATE-LIMIT).
    """
    if base_u <= 1e-6 or capacity <= 1e-6:
        return None

    current_u = base_u * current
    # Warmer than predicted means the model is over-estimating the loss.
    delta_u = -residual * capacity / (delta_t * dt_hours)
    target = (current_u + delta_u) / base_u
    if not np.isfinite(target):
        return None
    # A fraction of the current estimate, so the bound in UA is
    # ``current_u * trust_region`` however UA splits into base and multiplier
    # (#2252: a fixed offset made a reseed change the step size alone).
    reach = current * trust_region
    target = float(np.clip(target, current - reach, current + reach))

    # The EWMA decides how fast genuine signal moves the estimate; the trust
    # region keeps noise even and, with it, bounds one sample's move.
    updated = float((1.0 - alpha) * current + alpha * target)
    return target, updated


@dataclass(frozen=True, kw_only=True)
class WeatherSeries:
    """The per-step weather one trajectory simulates against, each named, built from a solve horizon with ``from_horizon``.

    The trajectory entry points used to take these five series positionally,
    all same-shape float arrays, so a transposition passed silently (#1776).
    ``None`` keeps each one's neutral default: no wind, rain, sun, free heat
    or humidity, byte-for-byte the previous behaviour. The solve-level record
    that carries these plus the price series is ``optimizer.ForecastSeries``;
    this one holds only what the physics consumes, which ``optimizer``
    builds from its horizon.
    """

    outdoor_temps: np.ndarray
    wind_speeds: np.ndarray | None = None
    precipitation: np.ndarray | None = None
    solar_radiation: np.ndarray | None = None
    humidity: np.ndarray | None = None
    external_heat_kw: np.ndarray | None = None
    #: Combi store (R10-COMBI-TANK): the hot-water side's net flux into the
    #: buffer, kW per step, signed; ``None`` off combi. Not weather, but like
    #: ``external_heat_kw`` an exogenous flux the space physics consumes.
    buffer_exo_kw: np.ndarray | None = None
    #: A priced second heat source in series on a valve's flow
    #: (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510): its capacity per step,
    #: zero where it is unavailable; ``None`` off. Like ``external_heat_kw``
    #: part of the plant every simulation of the plan sees.
    second_source: SecondSource | None = None
    room_heat_kw: np.ndarray | None = None
    #: The hot-water plan's draw beside the space schedule, kW: with it the
    #: compressor's level, which sets the part-load factor (#4656).
    dhw_power_kw: np.ndarray | None = None
    #: The joint walk derates its hot-water leg at that leg's own draw, as it was planned.
    dhw_alone: bool = False
    #: What the hot water asks of a combi store at each step, degC, where a disinfection cycle asks for more than its
    #: everyday limit: the pump's space heat may charge the store that far then too. ``None`` without a cycle.
    store_need_c: np.ndarray | None = None
    #: 1 where the space pump moves the water behind a valve, 0 where it stands; ``None``: never. Zone groups have no stand.
    space_flow: np.ndarray | None = None

    @classmethod
    def from_horizon(cls, h: Any) -> "WeatherSeries":
        """The weather of a solve horizon: the fields read by name, so any
        record carrying them works (``optimizer._Horizon`` and the planner's
        read-only view of it both do)."""
        return cls(
            outdoor_temps=h.outdoor_temps,
            wind_speeds=h.wind_speeds,
            precipitation=h.precipitation,
            solar_radiation=h.solar_radiation,
            humidity=h.humidity,
            external_heat_kw=h.external_heat_kw,
            second_source=h.second_source,
            room_heat_kw=getattr(h, "room_heat_kw", None),
            space_flow=getattr(h, "space_flow", None),
        )


class ThermalModel:
    """Thermal model supporting single-zone, two-zone, and DHW operation."""

    #: Per-step scratch for buffer cap refusal, written by the step function.
    _step_buffer_refused: float = 0.0
    #: The DHW step's three booked terms, kW (``store_step`` states the rules):
    #: heat the rating refused (v4.0.5: a trajectory paying for deleted heat
    #: boils the real tank), heat the inlet floor fabricated (non-zero is a
    #: conservation bug, and the tests assert it), and the draw actually
    #: debited, so accounting outside the model balances the step exactly.
    _step_dhw_refused: float = 0.0
    _step_dhw_floor_injected: float = 0.0
    _step_dhw_draw_kw: float = 0.0
    #: Wood-tank analogue of the buffer/DHW refused-heat ledgers (R5-D2-01).
    #: The 95 °C ceiling clamps the external-heat forecast's charge rate, and
    #: the heat the ceiling refuses is booked here (kW) rather than silently
    #: deleted -- the same reasoning as the buffer and DHW caps: a per-step
    #: energy balance that cannot see the refused term reads the deleted heat
    #: as a conservation failure of the model itself.
    _step_wood_refused: float = 0.0
    #: The wood tank's draw the last two-zone step used, kW (the coupling estimator's input).
    _step_wood_draw_kw: float = 0.0
    _step_wood_loss_kw: float = 0.0
    #: The priced second source's heat this step, kW, sub-step averaged like
    #: the refused ledgers (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510).
    _step_source_kw: float = 0.0
    #: The house meter's emitter node (``valve_store.metered_step``): the valve
    #: laws' factor, the emitters' kWh this step, the last metered step.
    _emitter_factor: float = 1.0
    _step_emitter_kwh: float = 0.0
    _step_house: MeteredStep = MeteredStep()

    def __init__(self, params: ThermalParameters) -> None:
        """Initialize the thermal model."""
        self.params = params

    # ------------------------------------------------------------------
    # Common helpers
    # ------------------------------------------------------------------

    def compute_cop(
        self,
        outdoor_temp: float,
        humidity: float | None = None,
        flow_temp: float | None = None,
    ) -> float:
        """Compute heat pump COP as function of outdoor temperature.

        COP ≈ COP_nominal * (1 + 0.025 * (T_outdoor - T_ref))

        Two learned corrections are applied on top of the nameplate curve:
        ``cop_scale``, a single multiplier fitted from measured electrical
        input, and the defrost derate, which is a function of outdoor
        temperature and humidity and captures the frosting band the smooth
        curve cannot represent. Both default to no change.

        ``humidity`` falls back to ``params.ambient_humidity`` so that the
        derate's humidity dimension is actually used. Without that fallback
        every lookup landed in the dry bucket while learning wrote into
        whichever bucket was real, so everything observed in humid frosting
        conditions — the conditions the derate exists for — was recorded and
        then never applied.

        #1067: a passed ``flow_temp`` is priced only behind a throttling valve
        (``cop_flow_carnot``), where the tank temperature is the flow. On a
        direct plant with ``flow_curve_cop`` on, the flow is instead the
        supply the weather curve implies plus the learned bias
        (:meth:`curve_flow_temp`), and that replaces whatever was passed:
        every space-heat price -- the horizon's steps, the settlement and
        terminal valuations, the efficiency learner's reference and the
        capacity caps -- inherits the lift from this one place rather than
        from a call site each. Hot water is not lifted twice:
        :meth:`compute_cop_dhw` passes :meth:`_cop_law` the tank's own water.
        The lift is one-sided, applied only above the reference flow, which
        is the batch twin's semantics and is kept for its bitwise parity: a
        curve below 35 °C earns no boost. Under a performance map (#4002,
        ``cop_law.priced``) the curve reads the map's own lower rows instead.
        """
        if not self.params.cop_flow_carnot:
            flow_temp = (
                self.curve_flow_temp(outdoor_temp)
                if self.params.flow_curve_cop
                else None
            )
            return self._cop_law(outdoor_temp, humidity, flow_temp)
        return self._cop_law(outdoor_temp, humidity, flow_temp, tank=True)

    def curve_flow_temp(self, outdoor_temp: float) -> float | None:
        """#1067: the supply a direct plant runs at, as the plan prices it.

        The weather curve through :func:`flow_lift.curve_supply_temp` -- the
        one expression of it the bias was learned against -- plus that bias.
        ``None`` for a non-finite input, which prices no lift at all. Capped
        at :data:`flow_lift.FLOW_SUPPLY_MAX_C`: a bias learned on a mild day
        lands on a colder day's curve, and a restored one on any curve, so
        only this sum can hold the plant to its ceiling.
        """
        p = self.params
        curve = curve_supply_temp(self, outdoor_temp, p.flow_curve_indoor_target)
        if curve is None:
            return None
        return min(curve + p.flow_curve_bias, FLOW_SUPPLY_MAX_C)

    def _cop_law(
        self,
        outdoor_temp: float,
        humidity: float | None,
        flow_temp: float | None,
        tank: bool = False,
    ) -> float:
        """:meth:`compute_cop`'s law, with ``flow_temp`` already resolved.

        ``tank`` marks a flow that is a store's water (a throttled buffer, the
        hot-water tank) rather than the supply the machine runs at; only a
        map reads it (``cop_law.priced``).
        """
        if self.params.cop_map is not None:
            return float(cop_law.priced(self.params, outdoor_temp, flow_temp, tank,
                                        lambda: self._derate_factor(outdoor_temp, humidity)))
        delta = outdoor_temp - self.params.cop_reference_temp
        factor = max(0.3, 1.0 + 0.025 * delta)
        cop = self.params.cop_nominal * min(factor, 1.5) * self.params.cop_scale
        if self.params.defrost_derate is not None:  # no call per step without one
            cop *= self._derate_factor(outdoor_temp, humidity)
        # Lifting water to a higher flow temperature costs COP. Carnot-derived
        # rather than a fitted %/K: a linear term is fine over the 5-15 K a
        # weather curve moves through, but storage deliberately goes far beyond
        # that, and at 2 %/K a 70 °C flow costs 70 % of COP and hits the floor.
        # A real unit manages 1.5-2.0 there, which the Carnot ratio reproduces
        # because it is the actual shape of the physics.
        if flow_temp is not None:
            cop *= self.flow_lift_factor(outdoor_temp, flow_temp)
        # The corrections above multiply in after the nameplate curve's own
        # factor floor, so their product can cross 1.0 in deep cold (#928):
        # each factor is individually bounded, the product is not. Floor the
        # delivered COP at the resistive bound -- no vapour-compression
        # cycle returns less heat than the electricity it is charged for,
        # and the resistive backup every such system carries prices exactly
        # 1.0. Below this floor the model would under-value heating and
        # price stored heat back at a COP no machine has; the flat 1.0 it
        # leaves in the floored band also stops the Carnot ratio's fall
        # from inverting the curve as outdoor rises.
        return max(cop, 1.0)

    def _derate_factor(self, outdoor_temp: float, humidity: float | None) -> float:
        """The learned defrost derate at ``outdoor_temp``; the caller checks one is learned.

        The laws call it only then: they run per solve step, and a call on every
        step grew the stress lane's production calls past its allowance."""
        # A forecast humidity series marks unknown steps as NaN (#21);
        # those fall back exactly like an absent argument.
        if humidity is not None and not np.isfinite(humidity):
            humidity = None
        if humidity is None:
            humidity = self.params.ambient_humidity
        return float(self.params.defrost_derate.factor(outdoor_temp, humidity))

    def lift_factor(self, outdoor_temp: float, supply: float) -> float:
        """The COP multiplier of running at ``supply`` against the reference
        flow, as the law in force prices it: :meth:`flow_lift_factor` on the
        nameplate law, the map's own ratio under a map. The health watch
        divides by it (#1067)."""
        if self.params.cop_map is None:
            return self.flow_lift_factor(outdoor_temp, supply)
        return cop_law.map_lift(self.params, outdoor_temp, supply)

    def flow_lift_factor(self, outdoor_temp: float, flow_temp: float) -> float:
        """The Carnot COP multiplier for lifting water to ``flow_temp``.

        1.0 at or below the reference flow (and for a NaN flow, which
        compares false). Shared by :meth:`_cop_law` and by the health watch's
        lift normalisation (#1067), so both divide by the same physics.
        """
        ref = self.params.cop_flow_reference_temp
        if not flow_temp > ref:
            return 1.0
        return cast(float, cop_law.carnot_ratio(self.params.cop_reference_temp, outdoor_temp, flow_temp, ref, max))

    def marginal_cop(
        self,
        outdoor_temp: float,
        store: str,
        store_temp: float | None = None,
        humidity: float | None = None,
    ) -> float:
        """The COP at which one more kWh actually enters a given store.

        One price of heat per (store, temperature, outdoor), shared by the
        simulation and by every terminal/deferred valuation. The divergence
        this closes (v4.0.5): the simulation charges a throttled buffer tank
        at the flow-derated COP of the tank's own temperature and charges
        the DHW tank at ``compute_cop_dhw``, while the optimizer's
        settlement terms priced every stored kWh at the plain space curve.
        Marginal value below marginal cost means systematic under-charging —
        the solver only stored when the price spread also paid for an
        artificial COP gap that the physics never charged.

        ``store`` is ``"buffer"``, ``"dhw"``, or any of the building-mass
        stores (``"room"``, ``"slab"``, ``"upper"``, ``"lower"``, ``"wood"``),
        which heat at the plain curve. ``store_temp`` is the settlement or
        charge temperature of a tank store; for ``"buffer"`` the
        ``cop_flow_carnot`` gate inside :meth:`compute_cop` makes the derate
        a no-op whenever no valve throttles, so unthrottled paths return the
        plain curve bit for bit.
        """
        p = self.params
        if store == "dhw":
            tank = store_temp if store_temp is not None else p.dhw_setpoint
            return self.compute_cop_dhw(
                outdoor_temp, charging_outlet_c(tank, p.charge_offset_dhw_k, p.pump_max_outlet_c),
                humidity=humidity,
            )
        if store == "buffer" and store_temp is not None:
            return self.compute_cop(outdoor_temp, humidity=humidity, flow_temp=charging_outlet_c(
                store_temp, p.charge_offset_space_k, p.pump_max_outlet_c))
        return self.compute_cop(outdoor_temp, humidity=humidity)

    def compute_cop_dhw(
        self,
        outdoor_temp: float,
        dhw_temp: float,
        humidity: float | None = None,
    ) -> float:
        """Compute heat pump COP for DHW mode.

        DHW requires higher supply temperature (55-65°C vs 35-45°C for space
        heating), so COP is lower. The tank pays the flow lift at its own water
        temperature -- the same Carnot ratio the buffer tank pays, and the same
        one-sided rule: below the reference flow the lift is skipped, not
        clipped, so a cold tank earns no boost it never gets.

        One law for both plants (D2-s2-01). ``cop_flow_carnot`` is a
        SPACE-circuit fact -- it decides whether a passed ``flow_temp`` is the
        supply the machine runs at (:meth:`compute_cop`) -- and it used to
        select a second, linear law here (0.008/K, floored at 0.5), so the same
        tank at the same outdoor was priced up to 1.4346x apart and below the
        reference flow took a boost of up to 1.2x that :meth:`_batch_cop`'s own
        comment refuses. The tank's water temperature is passed as the flow
        instead of a curve (the #1067 note above): the curve would price a
        space supply the hot-water circuit never runs at, and the lift the tank
        does pay is priced once.
        """
        return self._cop_law(outdoor_temp, humidity, dhw_temp, tank=True)

    def effective_heat_loss_coefficient(
        self, base_u: float, wind_speed: float = 0.0, precipitation: float = 0.0
    ) -> float:
        """Compute effective heat loss coefficient using configurable weather sensitivity.

        Wind effect: convective heat transfer increases with wind speed.
        h_eff = h_base * (1 + wind_sensitivity * wind_speed)

        Rain effect: wet building envelope has higher U-value.
        U_eff = U_wind_adjusted * rain_factor: none of the multiplier at
        0.1 mm/h or less, all of it from 2 mm/h, in proportion between.
        """
        p = self.params
        # The configured coefficient is a nameplate estimate; the learned scale
        # corrects it towards what this house actually does.
        base_u = base_u * p.house_heat_loss_scale
        wind_factor = 1.0 + p.wind_sensitivity * wind_speed
        u_wind = base_u * wind_factor

        # Rain effect: apply multiplier when raining
        if precipitation > 0.1:  # threshold for "raining"
            # Scaled by intensity: the full multiplier from 2 mm/h.
            rain_intensity = min(precipitation / 2.0, 1.0)
            rain_factor = 1.0 + (p.rain_heat_loss_multiplier - 1.0) * rain_intensity
            u_wind *= rain_factor

        return u_wind

    def flow_target_for_indoor(self, indoor_target: float, outdoor_temp: float, *, nameplate: bool = False) -> float:
        """The flow temperature the valve curve implies for `indoor_target` (#398): the plant's
        own behind a valve, at zero wind; else `flow_setpoint` on the house's loss.
        ``nameplate``: whatever the emitters' evidence says."""
        p = replace(self.params, emitter_evidence=0.0, emitter_output=()) if nameplate and (self.params.emitter_evidence or self.params.emitter_output) else self.params
        if p.nzone_active and p.mixing_valve_mode in mixing_valve.THROTTLING_MODES and not zone_bypasses_valve(p):
            return nzone_flow_set(p, zone_loss(self, [0.0], [0.0]), [outdoor_temp], [indoor_target])[0]
        if p.mixing_valve_mode in mixing_valve.THROTTLING_MODES and not p.nzone_active:
            u, u_lower = self._zone_loss(0.0, 0.0) if p.two_zone_enabled else (
                self.effective_heat_loss_coefficient(p.heat_loss_coefficient), 0.0)
            return valve_flow_set(p, indoor_target, outdoor_temp, u, valve_ua(p), u_lower)
        return mixing_valve.flow_setpoint(
            target_temp=indoor_target, outdoor_temp=outdoor_temp,
            heat_loss_coefficient=self.effective_heat_loss_coefficient(p.house_heat_loss_base), emitter_ua=valve_ua(p))

    def compute_solar_gain(self, solar_radiation: float) -> float:
        """Compute total solar heat gain in kW from solar radiation (W/m²).

        Q_solar = solar_radiation * window_area * orientation_factor * SHGC / 1000

        ``solar_aperture_scale`` is #36's learned correction on the whole
        aperture product — window area, orientation and SHGC are configured
        guesses, and only their product is observable. 1.0 (the default,
        and the value whenever the learning flag is off) is byte-inert.
        """
        p = self.params
        if solar_radiation <= 0:
            return 0.0
        return float(
            solar_radiation
            * p.window_area
            * p.solar_orientation_factor
            * p.solar_heat_gain_coefficient
            * p.solar_aperture_scale
            / 1000.0  # W → kW
        )

    def internal_gains_at(self, hour_of_day: float | None) -> float:
        """Internal gains in kW for one hour of the day (#53).

        The learned per-hour profile applies only when it exists AND the
        caller knows the hour; every other combination is the configured
        constant, byte-for-byte the previous behaviour.
        """
        profile = self.params.internal_gains_profile
        if profile is None or hour_of_day is None:
            return self.params.internal_gains
        try:
            return float(profile[int(hour_of_day) % 24])
        except (TypeError, ValueError, IndexError):
            return self.params.internal_gains

    def solar_gain_per_zone(
        self, solar_radiation: float
    ) -> tuple[float, float]:
        """Split solar gain between upper and lower floor.

        Returns: (Q_solar_upper, Q_solar_lower) in kW
        """
        total = self.compute_solar_gain(solar_radiation)
        upper = total * self.params.solar_upper_fraction
        lower = total * (1.0 - self.params.solar_upper_fraction)
        return upper, lower

    def update_ecl110_displace_state(
        self,
        state: ThermalState,
        displace_command: float,
        dt_hours: float = 0.25,
    ) -> ThermalState:
        """Update ECL110 effective displace with first-order PI/PID-like lag.

        The manual documents that ECL110 applies PI-style loop dynamics. We model
        this as a first-order response from commanded to effective displace.
        """
        p = self.params
        cmd = float(np.clip(displace_command, p.ecl110_displace_min, p.ecl110_displace_max))
        tau = p.ecl110_pid_tau_hours
        alpha = float(np.clip(dt_hours / tau, 0.0, 1.0))

        effective = state.ecl110_effective_displace + alpha * (
            cmd - state.ecl110_effective_displace
        )
        state.ecl110_displace_command = cmd
        state.ecl110_effective_displace = float(
            np.clip(effective, p.ecl110_displace_min, p.ecl110_displace_max)
        )
        return state

    # ------------------------------------------------------------------
    # DHW tank model
    # ------------------------------------------------------------------

    def dhw_draw_rate(self, hour_of_day: float) -> float:
        """Get DHW draw rate in kW for a given hour of day.

        Uses a time-of-day pattern multiplied by average draw power. When the
        user configured DHW demand windows, draws only occur inside them.
        """
        hour_idx = int(hour_of_day) % 24
        pattern = self.params.effective_dhw_draw_pattern()
        return self.params.dhw_draw_power * pattern[hour_idx]

    def dhw_draw_rates(self, step_hours: np.ndarray) -> np.ndarray:
        """Vectorized draw rates (kW) for a sequence of hour-of-day values."""
        pattern = np.asarray(self.params.effective_dhw_draw_pattern(), dtype=float)
        indices = (np.asarray(step_hours, dtype=float).astype(int)) % 24
        return np.asarray(
            self.params.dhw_draw_power * pattern[indices], dtype=float
        )

    def dhw_usage_intensity(self, hour_of_day: float) -> float:
        """Return normalized DHW usage intensity for a given hour (avg ~= 1.0)."""
        return self.params.effective_dhw_draw_pattern()[int(hour_of_day) % 24]

    def dhw_hold_hours(self) -> float:
        """Hours a fully charged tank can coast before dropping to the min temp.

        Purely standby-driven, i.e. how long stored heat survives when nobody
        draws water. It is reported for diagnostics and used as a fallback
        pre-heating horizon; the cost planner itself does not need a lead-time
        cap because it prices the storage losses directly.
        """
        p = self.params
        # "Fully charged" means the everyday charge limit, not the rating: a
        # disinfection cycle is a few hours a week, and sizing the pre-heat
        # horizon off a temperature the tank only sees during one would
        # over-state how far ahead ordinary hot water may be bought.
        store = p.dhw_store
        floor = store.store_temp_for_tap(p.dhw_min_temp)
        top = max(store.charge_max_temp, floor + 1.0)
        return self.dhw_coast_hours(top, floor)

    def dhw_coast_hours(
        self,
        from_temp: float,
        to_temp: float,
    ) -> float:
        """Hours of pure standby decay between two tank temperatures.

        Exact solution of ``C·dT/dt = -UA·(T - T_ambient)``, the store's room:

            t = (C / UA) · ln((T_from - T_amb) / (T_to - T_amb))

        Returns 0 when the tank is already at or below the target, and the
        model's horizon cap when the tank barely loses heat at all.
        """
        p = self.params
        if to_temp >= from_temp:
            return 0.0
        # One store, read twice (D2-01): `ua` is built from this same mass, so
        # `C/ua` is `delta/rate` by construction -- a floor on *either* is a
        # disagreement, not a guard. A zero coefficient is the only guard left.
        store = p.dhw_store
        c_dhw, ua = store.capacity_kwh_per_c, store.ua_kw_per_c
        hot = from_temp - store.ambient_c
        cold = to_temp - store.ambient_c
        if hot <= 0.0:
            return 0.0
        if cold <= 0.0 or ua <= 0.0:
            # At or below ambient, or no loss at all: it never gets there.
            return 168.0
        return float(np.clip((c_dhw / ua) * np.log(hot / cold), 0.0, 168.0))

    def simulate_dhw_step(
        self,
        dhw_temp: float,
        dhw_power_thermal: float,
        hour_of_day: float,
        dt_hours: float = 0.25,
        draw_power: float | None = None,
        exo_kw: float = 0.0,
        store: DhwStore | None = None,
    ) -> float:
        """Simulate one time step of DHW tank dynamics (``store_step``).

        Args:
            dhw_temp: Current DHW tank temperature (°C)
            dhw_power_thermal: Thermal power from HP to DHW (kW)
            hour_of_day: Current hour (0-24) for draw pattern
            dt_hours: Time step (hours)
            draw_power: Pre-computed nominal draw power (kW); avoids recomputing
                the hourly pattern inside hot optimization loops.
            exo_kw: In combi, the space side's net flux into the shared store.
            store: The parameters' ``dhw_store`` (its room included), hoisted by a walk; None reads it.

        Returns:
            New DHW tank temperature (°C); the refused, floor-injected and
            debited heat of the step are booked on the ``_step_dhw_*`` ledgers.
        """
        q_draw = self.dhw_draw_rate(hour_of_day) if draw_power is None else draw_power
        store = self.params.dhw_store if store is None else store
        if self.params.pump_max_outlet_c is not None and not store.combi:  # the pump never lifts the tank past its outlet
            dhw_power_thermal = outlet_bounded_kw(self.params, store, dhw_power_thermal, dhw_temp, dt_hours)
        (new_temp, self._step_dhw_refused, self._step_dhw_floor_injected,
         self._step_dhw_draw_kw) = store_step(
            store, dhw_temp,
            dhw_power_thermal + exo_kw if exo_kw else dhw_power_thermal,
            q_draw, store.ambient_c, dt_hours,
        )
        return new_temp

    def simulate_dhw_only(
        self,
        initial_temp: float,
        dhw_power_schedule: np.ndarray,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt_hours: float = 0.25,
        humidity: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None, beside_kw: np.ndarray | None = None,
    ) -> np.ndarray:
        """Simulate the DHW tank alone (used for fast schedule planning).

        Returns an array of length ``n_steps + 1`` starting at ``initial_temp``.
        ``humidity`` is the forecast series the published trajectory uses (#1520);
        ``exo_kw`` the combi store's space-side flux, per step (``simulate_dhw_step``).
        """
        schedule = np.asarray(dhw_power_schedule, dtype=float)
        temps = np.empty(schedule.size + 1)
        temps[0] = initial_temp
        return self.extend_dhw_temps(
            temps,
            0,
            schedule,
            outdoor_temps,
            draw_rates,
            dt_hours=dt_hours,
            humidity=humidity,
            exo_kw=exo_kw, **({} if beside_kw is None else {"beside_kw": beside_kw}),
        )

    def extend_dhw_temps(
        self,
        temps: np.ndarray,
        from_step: int,
        dhw_power_schedule: np.ndarray,
        outdoor_temps: np.ndarray,
        draw_rates: np.ndarray,
        dt_hours: float = 0.25,
        humidity: np.ndarray | None = None,
        exo_kw: np.ndarray | None = None, beside_kw: np.ndarray | None = None,
    ) -> np.ndarray:
        """Refresh ``temps[from_step + 1:]`` after the schedule changed there."""
        power = np.asarray(dhw_power_schedule, dtype=float)
        outdoor = np.asarray(outdoor_temps, dtype=float)
        draws = np.asarray(draw_rates, dtype=float)
        temp, p = float(temps[from_step]), self.params  # tank_law: no ceiling or offset, the law's float 2 calls cheaper
        store = p.dhw_store
        tank_law = (p.pump_max_outlet_c is None and not store.combi and not p.cop_partload_derate
                    and charging_outlet_c(0.0, p.charge_offset_dhw_k) == 0.0)
        for i in range(from_step, power.size):
            h, exo = None if humidity is None else humidity[i], 0.0 if exo_kw is None else float(exo_kw[i])
            temp = self.simulate_dhw_step(
                dhw_temp=temp,
                dhw_power_thermal=(self.compute_cop_dhw(outdoor[i], temp, humidity=h) * power[i] if tank_law
                                   else dhw_heat_kw(p, self.marginal_cop(outdoor[i], "dhw", temp, h),
                                                    charge_reads(store, temp, draws[i], exo, dt_hours), power[i],
                                                    None if beside_kw is None else power[i] + beside_kw[i])),
                hour_of_day=0.0,
                dt_hours=dt_hours,
                draw_power=draws[i],
                exo_kw=exo,
                store=store,
            )
            temps[i + 1] = temp
        return temps

    # ------------------------------------------------------------------
    # Single-zone simulation (backward compatible)
    # ------------------------------------------------------------------

    def _simulate_step_single(
        self,
        state: ThermalState,
        electrical_power: float,
        outdoor_temp: float,
        wind_speed: float = 0.0,
        precipitation: float = 0.0,
        solar_radiation: float = 0.0,
        dt_hours: float = 0.25,
        external_heat_kw: float = 0.0,
        humidity: float | None = None,
        hour_of_day: float | None = None,
        measured_heat_kw: float | None = None,
        valve_target: float | None = None,
        buffer_exo_kw: float = 0.0,
        source: SourceStep | None = None,
        _cop: float | None = None,
        _u_eff: float | None = None,
        _q_solar: float | None = None,
        room_heat_kw: tuple[float, float] | None = None,
        level_kw: float | None = None,
        limits: StepLimits | None = None, house: House | None = None,
        space_flow: float = 1.0,
    ) -> ThermalState:
        """Simulate one step with the original single-zone model.

        ``_cop``, ``_u_eff`` and ``_q_solar`` are the per-call constants
        below, precomputed by :meth:`simulate_step` when it stability-
        subdivides: every sub-step of one call sees the same outdoor, wind,
        rain, solar and humidity, so recomputing them per sub-step priced
        the sysid rollout out of its own harness budget. ``None`` (any
        direct caller's default) computes them here, unchanged.
        """
        p = self.params
        # `is_throttling` inlined: a per-step component call is priced by
        # stress.py's production-call channel on the unvalved path.
        throttled = p.mixing_valve_mode in mixing_valve.THROTTLING_MODES
        # Behind a valve the tank is the flow and moves every sub-step, so a
        # precomputed COP cannot stand in; unvalved it is the caller's.
        cop = _cop
        if throttled or cop is None:
            cop = (self.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature, humidity)
                   if throttled else self.compute_cop(outdoor_temp, humidity=humidity))
        # Free thermal input (a wood furnace, item 28) joins the pump's output
        # at the hydronic mix. It is heat, not electricity, so it never touches
        # the COP and costs the plan nothing. The pump's own term is measured
        # where a flow meter read it (#2016) and inferred from the draw and
        # this step's COP everywhere else.
        pump_heat_kw = float(delivered_heat_kw(p, cop, electrical_power, level_kw)) if measured_heat_kw is None else measured_heat_kw

        u_eff = self.effective_heat_loss_coefficient(p.heat_loss_coefficient, wind_speed, precipitation) if _u_eff is None else _u_eff
        house = house or house_emitters(p)
        slab, circuits = house.floors[0], house.circuits
        heated = heated_by(house, (state.room_temperature,), (state.slab_temperature,))
        q_loss = u_eff * (state.room_temperature - outdoor_temp)
        q_solar = self.compute_solar_gain(solar_radiation) if _q_solar is None else _q_solar

        ext_kw = max(0.0, external_heat_kw)

        new_buf = state.buffer_tank_temperature
        if throttled:
            heats, dT_buf, refused, source_kw = single_valve_rates(
                p, new_buf, heated, pump_heat_kw + ext_kw + buffer_exo_kw,
                outdoor_temp, u_eff, valve_target, dt_hours, source,
                emitter_factor=self._emitter_factor * space_flow, room_heat_kw=room_heat_kw, pump_kw=pump_heat_kw, limits=limits, house=house, rooms_c=(state.room_temperature,),
            )
            heats, new_buf = [float(kw) for kw in heats], float(new_buf + dT_buf * dt_hours)
            self._step_emitter_kwh += circuit_total(heats) * dt_hours
            self._step_buffer_refused = float(refused)
            self._step_source_kw = float(source_kw)
        else:
            over = step_two_zone_excess(p, limits, measured_heat_kw is not None, pump_heat_kw, heated, dt_hours, house)
            heats, self._step_buffer_refused = shared_heat(circuits, pump_heat_kw, over, ext_kw)

        new_room, new_slab = self._single_zone_step(
            house, heats, slab, (state.room_temperature, state.slab_temperature),
            q_loss, hour_of_day, q_solar, room_heat_kw, dt_hours,
        )

        # ``copy_state_with`` carries every field not overridden — a field
        # enumerated here silently reset the legionella clock and the
        # external-heat flag to their defaults on every simulated step (the
        # same trap ``dataclasses.replace`` exists to avoid; see its
        # docstring for the equivalence and why the cheap copy is sound).
        return copy_state_with(
            state,
            room_temperature=new_room,
            slab_temperature=new_slab,
            outdoor_temperature=outdoor_temp,
            upper_floor_temperature=new_room,
            lower_floor_temperature=new_room,
            buffer_tank_temperature=new_buf,
            solar_radiation=solar_radiation,
        )

    # ------------------------------------------------------------------
    # Two-zone simulation
    # ------------------------------------------------------------------

    def _simulate_step_two_zone(
        self,
        state: ThermalState,
        electrical_power: float,
        outdoor_temp: float,
        wind_speed: float = 0.0,
        precipitation: float = 0.0,
        solar_radiation: float = 0.0,
        dt_hours: float = 0.25,
        external_heat_kw: float = 0.0,
        valve_target: float | None = None,
        humidity: float | None = None,
        hour_of_day: float | None = None,
        measured_heat_kw: float | None = None,
        buffer_exo_kw: float = 0.0,
        _loss: tuple[float, float] | None = None,
        source: SourceStep | None = None,
        room_heat_kw: tuple[float, float] | None = None,
        level_kw: float | None = None,
        limits: StepLimits | None = None, house: House | None = None,
        space_flow: float = 1.0,
    ) -> ThermalState:
        """Simulate one step with the two-zone model including buffer tank.

        State vector: each floor's air, the slab of each heated floor, and the tank

        ``_loss`` is the two floors' ``_zone_loss`` for this step's wind and
        rain, which :meth:`simulate_step` has already computed for the
        stability count; ``None`` (a direct caller) computes it here.
        """
        p = self.params
        throttled = p.mixing_valve_mode in mixing_valve.THROTTLING_MODES  # inlined as in the single-zone step
        # With a valve the pump is charging the tank, so the tank temperature is
        # the flow temperature and charging it hotter costs COP. That coupling is
        # the entire economics of storing heat; without it storage looks free.
        # In the two-tank model this is the HP tank's own temperature — the
        # fix issue #40 exists for: a wood burn heats the *wood* tank, so it
        # can no longer penalize the modelled COP or eat cap headroom.
        cop = self.marginal_cop(outdoor_temp, "buffer", state.buffer_tank_temperature if throttled else None, humidity)
        # The pump's own term is measured where a flow meter read it (#2016) and
        # inferred from the draw and this step's COP everywhere else. Free
        # thermal input (a wood furnace, item 28) is heat, not electricity, so it
        # never touches the COP: it joins the pump's at the hydronic mix.
        pump_heat_kw = measured_heat_kw if measured_heat_kw is not None else float(
            delivered_heat_kw(p, cop, electrical_power, level_kw))
        return step_legacy_two_zone(
            self, state, (pump_heat_kw, max(0.0, external_heat_kw), buffer_exo_kw),
            (outdoor_temp, solar_radiation, hour_of_day, room_heat_kw), dt_hours,
            self._zone_loss(wind_speed, precipitation) if _loss is None else _loss,
            valve_target, source, unvalved=(limits, measured_heat_kw is not None), house=house,
            space_flow=space_flow,
        )

    # ------------------------------------------------------------------
    # Public simulation interface
    # ------------------------------------------------------------------

    def simulate_step(
        self,
        state: ThermalState,
        electrical_power: float,
        outdoor_temp: float,
        wind_speed: float = 0.0,
        precipitation: float = 0.0,
        solar_radiation: float = 0.0,
        dt_hours: float = 0.25,
        external_heat_kw: float = 0.0,
        valve_target: float | None = None,
        humidity: float | None = None,
        hour_of_day: float | None = None,
        measured_heat_kw: float | None = None,
        buffer_exo_kw: float = 0.0,
        source: SourceStep | None = None,
        house_heat_kw: float | None = None,
        room_heat_kw: tuple[float, float] | None = None,
        level_kw: float | None = None,
        limits: StepLimits | None = None, house: House | None = None,
        space_flow: float = 1.0,
    ) -> ThermalState:
        """Simulate one time step (dispatches to single or two-zone).

        ``valve_target`` overrides the configured mixing-valve target for this
        step, in either zoning.
        ``humidity`` is the step's forecast relative humidity (#21) for the
        defrost derate; ``hour_of_day`` selects the learned internal-gains
        hour (#53). ``None`` for either falls back to the single configured
        value, which is byte-for-byte the previous behaviour.

        ``measured_heat_kw`` is the pump's thermal output for this step as a
        meter read it (#2016), and it stands in for the
        ``delivered_heat_kw`` both zone steps would otherwise infer; free
        external heat joins it exactly as before. ``None`` -- the default, and
        what every planning call passes, a horizon holding no measurement --
        leaves Q_hp inferred, byte-for-byte the previous behaviour. Trusted
        rather than validated, like ``electrical_power``: its producer
        (``flow_meter.read_heat_output_kw``) refuses a reading that is stale,
        negative, of an unknown unit or no warmer than the return, and only
        the two interval learners, which replay one elapsed step, ever have
        one to pass. ``buffer_exo_kw`` is ``WeatherSeries.buffer_exo_kw``'s
        step, which joins the tank's input behind the valve; a net draw is
        held at each sub-step to what the emitters left in the store (#4649). ``source`` is
        ``WeatherSeries.second_source``'s step (``valve_store.SourceStep``):
        a priced source in series on a valve's flow, its heat booked on
        ``_step_source_kw``; ``None`` or no capacity is the step without one.
        ``house_heat_kw`` is the house circuit's metered heat for an elapsed
        interval (``flow_meter.read_house_heat_kw``), the emitters' delivery
        on a valved step (``valve_store.metered_step``); ``None`` is today's.
        ``limits`` is ``valve_store.direct_limits`` and ``house``
        ``emitters.house_emitters``, which a trajectory takes once for all its
        steps, its first state opened with them; ``None`` takes them here.
        """
        if house_heat_kw is not None:
            return metered_step(self, house_heat_kw, dt_hours, partial(
                self.simulate_step, state, electrical_power, outdoor_temp, wind_speed, precipitation,
                solar_radiation, dt_hours, external_heat_kw, valve_target, humidity, hour_of_day,
                measured_heat_kw, buffer_exo_kw, source, room_heat_kw=room_heat_kw, level_kw=level_kw, limits=limits, house=house))
        # Only a throttled step books the buffer cap, so the scratch would
        # otherwise carry a stale value from an earlier step. The wood
        # ledger likewise: only the two-zone step can book it.
        self._step_buffer_refused = 0.0
        self._step_wood_refused = 0.0
        self._step_source_kw = 0.0
        self._step_emitter_kwh = 0.0
        if self.params.zone_groups:
            return step_implicit_nzone(
                self, state, *_step_horizon(
                    self, electrical_power, (outdoor_temp, wind_speed, precipitation, solar_radiation), humidity,
                    external_heat_kw, buffer_exo_kw, source, room_heat_kw, level_kw, measured_heat_kw),
                dt_hours, valve_target, hour_of_day,
                (limits or direct_limits(self.params, dt_hours)) if measured_heat_kw is None else None)
        # Explicit-Euler stability: with u·dt/C past ~2 the update
        # overshoots equilibrium and oscillates divergently. The parameter
        # boundary floors the masses, but a floored mass against a large
        # coupling can still land in that regime, so the step is subdivided
        # to the smallest n that brings every store's ratio under the
        # margin. n == 1 gives the untouched arithmetic; small buffers
        # behind a throttling valve subdivide (e.g. 35 L at dt=0.25 h).
        # The step's loss coefficients depend on its wind and rain alone, so
        # they are computed once here for both the stability count and every
        # sub-step (the per-step call count is stress.py's production-call
        # channel, which a helper called twice per step tripped).
        if house is None:
            house, state = opened_house(self.params, state)
        n_sub, u_first, u_second = self._substeps_and_loss(wind_speed, precipitation, dt_hours, house=house)
        # Likewise a single zone's outdoor, solar and humidity constants:
        # recomputing them per sub-step priced the sysid rollout out of its
        # own harness budget (#1723).
        two_zone = self.params.two_zone_enabled
        q_solar = None if two_zone else self.compute_solar_gain(solar_radiation)
        cop = None if two_zone or n_sub == 1 else self.compute_cop(outdoor_temp, humidity=humidity)
        if limits is None and electrical_power and n_sub > 1:
            limits = direct_limits(self.params, dt_hours, house=house)
        refused = wood_refused = source_kw = 0.0
        dt = dt_hours / n_sub
        for _ in range(n_sub):
            exo_kw = buffer_exo_kw if buffer_exo_kw >= 0.0 else float(
                combi_net_floored_kw(self.params.dhw_store, state.buffer_tank_temperature, buffer_exo_kw, dt))
            state = self._simulate_step_two_zone(
                state, electrical_power, outdoor_temp, wind_speed, precipitation, solar_radiation, dt, external_heat_kw,
                valve_target, humidity, hour_of_day, measured_heat_kw, exo_kw, (u_first, u_second), source,
                room_heat_kw, level_kw, limits, house, space_flow,
            ) if two_zone else self._simulate_step_single(
                state, electrical_power, outdoor_temp, wind_speed, precipitation, solar_radiation, dt, external_heat_kw,
                humidity, hour_of_day, measured_heat_kw, valve_target, exo_kw, source,
                cop, u_first, q_solar, room_heat_kw, level_kw, limits, house, space_flow)
            refused += self._step_buffer_refused
            wood_refused += self._step_wood_refused
            source_kw += self._step_source_kw
        # Refused charge is a power (kW); equal sub-steps make the
        # step's figure the plain mean.
        self._step_buffer_refused, self._step_wood_refused, self._step_source_kw = (
            refused / n_sub, wood_refused / n_sub, source_kw / n_sub)
        return state

    def _single_zone_rates(
        self, q_slab_to_room: Any, q_loss: Any, hour_of_day: float | None, q_solar: Any,
        thermal_power: Any, room_kw: tuple[float, float] | None = None, beside: Sequence[Any] | None = None,
    ) -> tuple[Any, Any]:
        """dT/dt of the room and the slab in the single-zone model, K/h, one expression for
        the scalar step and its batch twin; radiators hand the room ``thermal_power`` itself, and the slab
        stands. ``beside`` is what of it radiators beside a slab give the room, None for nothing. Internal gains read from the hour as in :meth:`_two_zone_rates`, by attribute on the hot default path."""
        p = self.params
        q_internal = self.internal_gains_at(hour_of_day) if hour_of_day is not None else p.internal_gains
        if beside is not None:
            q_slab_to_room = q_slab_to_room + beside[0]
        q_room = q_slab_to_room - q_loss + q_internal + q_solar
        if room_kw is not None:
            q_room = q_room + (room_kw[0] + room_kw[1])
        return q_room / p.room_thermal_mass, (thermal_power - q_slab_to_room) / p.slab_thermal_mass

    def _single_zone_step(self, house: House, heats: list[Any], slab: Any, temps: tuple[Any, Any],
                          q_loss: Any, hour_of_day: float | None, q_solar: Any, room_kw: tuple[float, float] | None, dt: float) -> tuple[Any, Any]:
        """Advance single-zone ``(room, slab)`` by ``dt`` hours (scalar and batch)."""
        (power,), beside = split_heat(house, heats)
        q_to_room = power if slab is None else slab.transfer * (temps[1] - temps[0])
        d_room, d_slab = self._single_zone_rates(q_to_room, q_loss, hour_of_day, q_solar, power, room_kw, beside)
        return temps[0] + d_room * dt, temps[1] + d_slab * dt

    def _zone_loss(self, wind_speed: Any, precipitation: Any) -> tuple[Any, Any]:
        """The two floors' weather-adjusted loss coefficients; the lower floor
        is half as exposed (partially underground, sheltered). One copy for
        the scalar step, the batch twin and the stability count."""
        p = self.params
        return (
            self.effective_heat_loss_coefficient(
                p.upper_floor_heat_loss, wind_speed, precipitation
            ),
            self.effective_heat_loss_coefficient(
                p.lower_floor_heat_loss * p.lower_floor_loss_ratio, wind_speed * 0.5, precipitation * 0.5
            ),
        )

    def _two_zone_rates(
        self, floors: Floors, air: tuple[Any, Any], nodes: tuple[Any, ...], outdoor: Any,
        heat_kw: Sequence[Any], zone_loss: tuple[Any, Any],
        solar_radiation: float, hour_of_day: float | None,
        room_kw: tuple[float, float] | None = None, beside: Sequence[Any] | None = None,
    ) -> tuple[Any, Any, Any, Any]:
        """dT/dt of the upper and the lower floor's air, then of what each one's circuit heats, ``nodes``, in K/h.

        ``heat_kw`` goes into the floor's slab, or into its air, whose rate is then the node's too.
        ``beside`` is what of it heats the air of a floor that has a slab as well, None for nothing. Floats for the
        scalar step, arrays for the batch twin: one expression each, so the two paths cannot drift
        apart. Each sum keeps its original order, since a re-association is a different float. Solar
        gains split by ``solar_upper_fraction`` and internal gains by floor area."""
        p = self.params
        u_upper, u_lower = zone_loss
        (T_upper, T_lower), (above, below) = air, floors
        q_solar_upper, q_solar_lower = self.solar_gain_per_zone(solar_radiation)
        q_internal = self.internal_gains_at(hour_of_day) if hour_of_day is not None else p.internal_gains
        q_internal_upper = q_internal * p.upper_floor_area_ratio
        q_internal_lower = q_internal * (1.0 - p.upper_floor_area_ratio)
        q_upper = heat_kw[0] if above is None else above.transfer * (nodes[0] - T_upper)
        q_lower = heat_kw[1] if below is None else below.transfer * (nodes[1] - T_lower)
        if beside is not None:
            q_upper, q_lower = q_upper + beside[0], q_lower + beside[1]
        q_inter = p.inter_zone_transfer * (T_lower - T_upper)
        q_loss_upper = u_upper * (T_upper - outdoor)
        q_loss_lower = u_lower * (T_lower - outdoor)
        num_upper = q_upper - q_loss_upper + q_inter + q_solar_upper + q_internal_upper
        num_lower = q_lower - q_loss_lower - q_inter + q_solar_lower + q_internal_lower
        if room_kw is not None:
            num_upper = num_upper + room_kw[0]
            num_lower = num_lower + room_kw[1]
        dT_upper, dT_lower = num_upper / p.upper_floor_thermal_mass, num_lower / p.lower_floor_thermal_mass
        return (dT_upper, dT_lower, dT_upper if above is None else (heat_kw[0] - q_upper) / above.mass,
                dT_lower if below is None else (heat_kw[1] - q_lower) / below.mass)

    def lower_zone_at_rest(self, state: ThermalState, wind_speed: float, precipitation: float, hour_of_day: float) -> float:
        """Lower-floor temperature (°C) whose rate is zero with ``state`` at rest (R11-D12-TWOZONE-LEARNER-P2)."""
        loss, at = self._zone_loss(wind_speed, precipitation), state.upper_floor_temperature
        floors = floor_slabs(self.params)
        nodes = circuit_nodes(floors, state)
        r0, r1 = (float(self._two_zone_rates(
            floors, (at, lower), nodes, state.outdoor_temperature, (0.0, 0.0), loss, state.solar_radiation, hour_of_day)[1])
            for lower in (at, at + 1.0))
        return at - r0 / (r1 - r0)

    def _substeps_and_loss(
        self, wind_speed: float, precipitation: float, dt_hours: float, house: House | None = None,
    ) -> tuple[int, float, float]:
        """Sub-steps that keep the coupled Euler step matrix monotone, and the
        step's weather-adjusted loss coefficients they were judged with, as
        ``(n_sub, first, second)``: the upper and lower floors' when two-zone,
        else the single zone's and ``0.0``. The step integrates with those same
        coefficients, so one call per step serves both (stress.py's
        production-call channel prices a second one).

        Each store's row of the step matrix is ``1 - h*a_ii`` on the diagonal
        and ``h*c_ij/C_i`` towards every neighbour, where ``a_ii`` is total
        conductance over mass (buffer row: emitter conductance only, no loss). With
        ``h*a_ii`` at or under ``EULER_MONOTONE_MAX_RATIO`` every entry is
        non-negative and every row sums to at most 1: the Gershgorin bound
        on the coupled matrix, so the spectral radius stays at or under 1
        and no store leaves the envelope of its neighbours. Judging each
        store's ratio alone against 1.5 did not: a coupled pair at 1.5 each
        has an eigenvalue near 3 and diverged (R9 D2-s1-01).

        Where the valve throttles, the emitters are part of that matrix.
        Each step draws ``ua*(t_mix - zone)`` out of the tank with the
        conductance both circuits are backed out of the nameplate output at,
        so the buffer's row carries both circuits and each slab, or the air
        over none, carries its own (``t_mix`` is the tank while the valve is
        wide open, the curve while it regulates; either way the zone's row
        holds the conductance). A bent output's slope is steepest at its hottest
        excess, so that is what counts. Past a buffer row of 1 explicit Euler
        overshoots the zone, and the discharge bound snaps the overshoot
        (T_buf pinned to the coldest zone it feeds) -- the shipped 35 L
        valved config lost 43.47 K on a +1 kW bump before the buffer was
        judged. An unvalved buffer is a pass-through (``q =
        share*thermal_power`` does not depend on T_buf), so it adds
        nothing to any row. No weather changes the tank's row and the slabs',
        so ``house`` brings their largest (``House.stiffness``).
        """
        p = self.params
        house = house or house_emitters(p)
        if p.two_zone_enabled:
            u_upper, u_lower = self._zone_loss(wind_speed, precipitation)
            (ua_upper, mass_upper), (ua_lower, mass_lower) = house.air
            worst = max(house.stiffness, (u_upper + p.inter_zone_transfer + ua_upper) / mass_upper,
                        (u_lower + p.inter_zone_transfer + ua_lower) / mass_lower)
        else:
            u_upper = self.effective_heat_loss_coefficient(
                p.heat_loss_coefficient, wind_speed, precipitation
            )
            u_lower = 0.0
            (ua_air, mass), = house.air
            worst = max(house.stiffness, (u_upper + ua_air) / mass)
        ratio = worst * dt_hours / EULER_MONOTONE_MAX_RATIO
        return 1 if ratio <= 1.0 else int(np.ceil(ratio)), u_upper, u_lower


    def simulate_trajectory(
        self,
        initial_state: ThermalState,
        power_schedule: np.ndarray,
        weather: WeatherSeries,
        *,
        dt_hours: float = 0.25,
        valve_targets: np.ndarray | None = None,
        step_hours: np.ndarray | None = None,
    ) -> Tracks:
        """Simulate the full trajectory given a power schedule.

        ``weather`` is the per-step series the physics consumes
        (:class:`WeatherSeries`); ``valve_targets`` is an optional
        per-step mixing-valve target schedule, fully resolved -- every entry a
        real temperature, no sentinel values -- which is how a commanded valve
        holds its charge between cheap hours and the price peak.
        ``None`` for
        either is the default and is byte-for-byte the previous
        behaviour.

        Returns the :class:`Tracks`.
        """
        if self.params.nzone_active:
            rows = self.simulate_trajectory_batch(
                initial_state, np.asarray(power_schedule, dtype=float)[None], weather, dt_hours=dt_hours,
                valve_targets=valve_targets, step_hours=step_hours)
            return Tracks(*first_row(rows))
        outdoor_temps = weather.outdoor_temps
        wind_speeds = weather.wind_speeds
        precipitation = weather.precipitation
        solar_radiation = weather.solar_radiation
        humidity = weather.humidity
        external_heat_kw = weather.external_heat_kw
        buffer_exo = weather.buffer_exo_kw
        room_kw = weather.room_heat_kw
        level = power_schedule if weather.dhw_power_kw is None else power_schedule + weather.dhw_power_kw
        n_steps = len(power_schedule)

        wind_speeds, precipitation, solar_radiation = weather_or_calm(n_steps, wind_speeds, precipitation, solar_radiation)

        house, initial_state, (room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, wood_temps, upper_slab) = _opened(
            self.params, initial_state, (n_steps + 1,))
        buffer_refused, flow = np.zeros(n_steps), _step_floats(n_steps, weather.space_flow, 1.0)
        lift, source_kw = source_steps(weather.second_source, n_steps)

        # The hour only matters when a learned gains profile exists (#53);
        # this loop runs thousands of times per solve, so the per-step
        # modulo is not paid on the default path.
        gains_clock = step_hours if self.params.internal_gains_profile is not None else None

        state, limits = initial_state, direct_limits(self.params, dt_hours, house=house)
        for i in range(n_steps):
            state = self.simulate_step(
                state=state, electrical_power=power_schedule[i], outdoor_temp=outdoor_temps[i],
                wind_speed=wind_speeds[i], precipitation=precipitation[i], solar_radiation=solar_radiation[i],
                dt_hours=dt_hours,
                external_heat_kw=float(external_heat_kw[i]) if external_heat_kw is not None else 0.0,
                valve_target=float(valve_targets[i]) if valve_targets is not None else None,
                humidity=float(humidity[i]) if humidity is not None else None,
                hour_of_day=float(gains_clock[i]) % 24.0 if gains_clock is not None else None,
                buffer_exo_kw=0.0 if buffer_exo is None else float(buffer_exo[i]),
                source=lift[i], room_heat_kw=None if room_kw is None else (float(room_kw[i, 0]), float(room_kw[i, 1])), level_kw=level[i],
                limits=limits if weather.store_need_c is None else limits_at(limits, weather.store_need_c, i), house=house, space_flow=flow[i],
            )
            room_temps[i + 1], slab_temps[i + 1] = state.room_temperature, state.slab_temperature
            upper_temps[i + 1], lower_temps[i + 1] = state.upper_floor_temperature, state.lower_floor_temperature
            buffer_temps[i + 1], buffer_refused[i] = state.buffer_tank_temperature, self._step_buffer_refused
            if wood_temps is not None:
                wood_temps[i + 1] = state.wood_tank_temperature
            source_kw[i] = self._step_source_kw
            if upper_slab is not None:
                upper_slab[i + 1] = state.upper_slab_temperature

        return Tracks(
            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps,
            buffer_refused, wood_temps, source_track(weather.second_source, source_kw), upper_slab,
        )

    def _batch_cop(
        self,
        out_i: float,
        hum_i: float | None,
        T_buf: np.ndarray,
        flow_carnot_eligible: bool,
    ) -> np.ndarray:
        """The batch twins' COP, elementwise over the batch's tanks.

        The scalar :meth:`compute_cop` law verbatim -- nameplate factor,
        learned scale, defrost derate, the Carnot flow ratio (the scalar's
        own ``cop_law.carnot_ratio``) and the resistive floor -- because the
        batch/scalar bitwise-parity contract pins this path to the scalar one.
        ``flow_carnot_eligible`` is whether a valve throttles, the one case
        either scalar step passes the tank as its flow temperature.
        """
        p = self.params
        if flow_carnot_eligible and (p.charge_offset_space_k or p.pump_max_outlet_c is not None):
            T_buf = charging_outlet_c(T_buf, p.charge_offset_space_k, p.pump_max_outlet_c)
        if p.cop_map is not None:
            tank = flow_carnot_eligible and p.cop_flow_carnot
            curve = self.curve_flow_temp(out_i) if p.flow_curve_cop and not p.cop_flow_carnot else None
            return cast(np.ndarray, cop_law.priced(p, out_i, T_buf if tank else curve, tank,
                                                   lambda: self._derate_factor(out_i, hum_i)))
        delta = out_i - p.cop_reference_temp
        factor = max(0.3, 1.0 + 0.025 * delta)
        # float until the optional batch-mode factors (defrate, Carnot) make
        # it an elementwise ndarray over the batch's tanks.
        cop: float | np.ndarray = p.cop_nominal * min(factor, 1.5) * p.cop_scale
        if p.defrost_derate is not None:
            cop = cop * self._derate_factor(out_i, hum_i)
        if flow_carnot_eligible and p.cop_flow_carnot:
            ref = p.cop_flow_reference_temp
            # The scalar applies the lift cost only ABOVE the reference flow
            # temperature; below it the term is skipped, not clipped -- a
            # below-ref tank must not earn a COP boost it never gets.
            cop = cop * np.where(T_buf > ref, cop_law.carnot_ratio(p.cop_reference_temp, out_i, T_buf, ref), 1.0)
        elif p.flow_curve_cop and not p.cop_flow_carnot:
            # #1067: a direct plant's curve flow is one value per step, the
            # same for every row, so the scalar factor is exact here -- the
            # same float the scalar path multiplies by, not a re-derivation.
            curve = self.curve_flow_temp(out_i)
            if curve is not None:
                cop = cop * self.flow_lift_factor(out_i, curve)
        # The resistive floor the scalar returns (#928): the corrections
        # multiply in after the curve's own factor floor and their product
        # can cross 1.0 in deep cold. Bitwise parity with the scalar path
        # requires the identical clamp here, not merely a compatible one.
        return np.maximum(cop, 1.0)

    def simulate_trajectory_batch(
        self,
        initial_state: ThermalState,
        power_matrix: np.ndarray,
        weather: WeatherSeries,
        *,
        dt_hours: float = 0.25,
        valve_targets: np.ndarray | None = None,
        step_hours: np.ndarray | None = None,
        held: bool = True,
    ) -> dict[str, np.ndarray]:
        """Simulate B trajectories at once: ``power_matrix`` is [B, n].

        The vectorized twin of ``simulate_trajectory``, built for the
        solver's finite-difference gradient (issue #97): the 97 perturbed
        schedules a gradient costs are simulated as one batch, cutting the
        gradient's simulation cost from 97 sequential scalar loops to one
        vectorized one.

        **Bitwise parity is the contract.** Every row must equal what the
        scalar path produces for the same schedule, to the last bit -- the
        solver's iterates depend on it, and the equivalence harness in
        tests/features.py plus the drift gate hold it. The rules that make
        that true: ``min``/``max`` become ``np.minimum``/``np.maximum``
        (IEEE-identical for the finite values states carry), branch
        conditionals become ``np.where`` selections of already-computed
        values (never re-associated arithmetic), and every expression keeps
        the scalar code's exact operation order -- the comments in the
        two-zone step about division-vs-reciprocal ulps apply here doubly.

        ``held=False`` lifts the supply ceiling: a descent's slope over refused heat (#4859).

        Returns dict of arrays shaped [B, n+1]: room, slab, upper, lower,
        buffer, wood and upper_slab (None when not modelled), plus refused [B, n] and source
        [B, n], the second source's kW (None without one). With zone groups also
        zone_air and zone_slab, [B, K, n+1].
        """
        p = self.params
        power_arr = np.asarray(power_matrix, dtype=float)
        level = power_arr if weather.dhw_power_kw is None else power_arr + weather.dhw_power_kw
        if p.nzone_active:
            run = simulate_nzone(
                self, initial_state, _nzone_pump_heat(self, power_arr, level, weather), weather,
                (power_arr.shape[0], power_arr.shape[1]), dt_hours,
                valve_targets=valve_targets, hours=step_hours, limits=direct_limits(p, dt_hours, held))
            return house_tracks(p, initial_state, run, weather.second_source is not None)
        pl_matrix = partload_factor(p, level) if p.cop_partload_derate else None
        outdoor_temps = weather.outdoor_temps
        room_kw = weather.room_heat_kw
        n_steps = power_arr.shape[1]
        buffer_exo = weather.buffer_exo_kw
        wind, rain, solar, ext_kw, exo_kw = (_step_floats(n_steps, x) for x in (
            weather.wind_speeds, weather.precipitation, weather.solar_radiation, weather.external_heat_kw, buffer_exo))
        hum, targets, flow = _step_floats(n_steps, weather.humidity, None), _step_floats(n_steps, valve_targets, None), _step_floats(n_steps, weather.space_flow, 1.0)

        house, initial_state, (room, slab, upper, lower, buf, wood, upper_slab) = _opened(
            p, initial_state, (power_arr.shape[0], n_steps + 1))
        refused = np.zeros((power_arr.shape[0], n_steps))
        lift = weather.second_source
        source = None if lift is None else np.zeros_like(refused)

        throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
        # Uniform across the batch by construction: every row shares the
        # initial state, so the wood probe's presence cannot vary per row.
        two_tank, coupled = throttled and two_tank_active(p, initial_state), tanks_coupled(p)  # coupled: asked once per batch
        gains_clock = step_hours if p.internal_gains_profile is not None else None
        lifts = lift is not None and source_lifts(p, throttled, two_tank)
        # Configuration constants hoisted out of the step (uniform per batch).
        C_buf, floors, circuits = house.c_buf, house.floors, house.circuits
        area_ratio = p.upper_floor_area_ratio
        limits = direct_limits(p, dt_hours, held, house)
        store = p.dhw_store
        C_w = p.wood_tank_thermal_mass

        T_upper = upper[:, 0].copy()
        T_lower = lower[:, 0].copy()
        T_slab = slab[:, 0].copy()  # the single zone's
        # What each floor's circuit heats, its slab or its air.
        opening = circuit_nodes(floors, initial_state)
        N_upper, N_lower = np.full_like(T_slab, opening[0]), np.full_like(T_slab, opening[-1])
        T_buf = buf[:, 0].copy()
        T_wood = wood[:, 0].copy() if wood is not None else None
        # The single-zone branch carries the room as its own state (the
        # scalar step sets upper/lower to it rather than the other way
        # round), so it is seeded here beside the rest. Re-seeded in the
        # loop it lost the sub-steps of step 0 already taken.
        T_room = room[:, 0].copy()

        if not throttled:
            # No tank sets the flow: one product is the batch's heat, its peak per step the ceiling's gate.
            heat = delivered_heat_kw(p, np.array(
                [self._batch_cop(outdoor_temps[i], hum[i], T_buf, False) for i in range(n_steps)]), power_arr, factor=pl_matrix)
            peak = heat.max(axis=0).tolist()

        substeps_at = lru_cache(maxsize=16)(lambda w, r: self._substeps_and_loss(w, r, dt_hours, house))
        for i in range(n_steps):
            out_i, wind_i, rain_i, sol_i = outdoor_temps[i], wind[i], rain[i], solar[i]
            power_i, pl_i = power_arr[:, i], (None if pl_matrix is None else pl_matrix[:, i])
            ext, exo_i, vt = max(0.0, ext_kw[i]), exo_kw[i], targets[i]  # vt: None falls back to target
            room_i = None if room_kw is None else (float(room_kw[i, 0]), float(room_kw[i, 1]))
            src_i = lift.at(i) if lift is not None and lifts else None
            source_acc: Any = 0.0  # the second source's kW, summed over sub-steps
            need_i = limits if weather.store_need_c is None else limits_at(limits, weather.store_need_c, i)
            hour_i = float(gains_clock[i]) % 24.0 if gains_clock is not None else None
            n_sub, u_first, u_second = substeps_at(wind_i, rain_i)
            refused_acc: Any = 0.0
            if p.two_zone_enabled and throttled:  # the curve's inputs are per step
                flow_set = valve_flow_set(p, vt, out_i, u_first, house.curve_ua, u_second, room_i, house)
                flow_set = shifted_flow_set(flow_set, p, (T_upper, T_lower))
            for _sub in range(n_sub):
                dt = dt_hours / n_sub
                exo_sub = exo_i if exo_i >= 0.0 else combi_net_floored_kw(store, T_buf, exo_i, dt)
                # Behind a valve only the flow-temp correction varies per element
                # (the scalar law is _batch_cop's); the draws' part-load
                # factor was taken once for the whole batch above.
                pump_heat_i = heat[:, i] if not throttled else delivered_heat_kw(
                    p, self._batch_cop(out_i, hum[i], T_buf, True), power_i, factor=pl_i)
                if p.two_zone_enabled:
                    q_buf_loss = buffer_loss_kw(p, T_buf)
                    heated = heated_by(house, (T_upper, T_lower), (N_upper, N_lower))
                    thermal_power = pump_heat_i if two_tank or not ext else pump_heat_i + ext
                    if throttled and exo_i:
                        thermal_power = thermal_power + exo_sub
                    if src_i is not None:
                        given = two_zone_lift(
                            p, (*heated, T_buf), flow_set, thermal_power,
                            q_buf_loss, dt, src_i, emitter_factor=self._emitter_factor * flow[i], circuits=circuits,
                        )
                        heats, lifted = list(given[:len(circuits)]), given[len(circuits):]
                    elif throttled:
                        heats, wood_draw, q_wood_loss = valve_two_zone_batch(
                            p, (heated, T_buf, T_wood), flow_set, thermal_power,
                            q_buf_loss, ext, dt, two_tank, house, C_w, emitter_factor=self._emitter_factor * flow[i],
                        )
                    else:
                        heats, over = shared_heat(
                            circuits, thermal_power, batch_excess(house, limits, peak[i], pump_heat_i, heated, dt))
                        thermal_power = thermal_power - over
                        refused_acc = refused_acc + over

                    q_x = None
                    if two_tank and T_wood is not None:
                        q_x = two_tank_coupling_kw(p, pump_heat_i, T_buf, T_wood, (C_buf, C_w), dt) if coupled else None
                        dT_buf, dT_wood = two_tank_rates(
                            thermal_power, heats, q_buf_loss,
                            wood_draw, ext, q_wood_loss, C_buf, C_w, q_x,
                        )
                        dT_wood_cap = np.maximum(0.0, WOOD_TANK_MAX_TEMP - T_wood) / max(dt, 1e-6)
                        T_wood = T_wood + np.minimum(dT_wood, dT_wood_cap) * dt
                    else:
                        dT_buf = (less_heats(thermal_power, heats) - q_buf_loss) / C_buf
                    if throttled:
                        # Accumulated per substep, averaged at record time, as the scalar path does.
                        dT_buf, refused_sub = tank_charge_rate(p, dT_buf, pump_heat_i, T_buf, C_buf, dt, flow_set, q_x, need_i)
                        refused_acc = refused_acc + refused_sub
                    if src_i is not None:
                        heats = [store_kw + source_kw for store_kw, source_kw in zip(heats, lifted)]
                        source_acc = source_acc + circuit_total(lifted)

                    every, beside = split_heat(house, heats)
                    dT_upper, dT_lower, dN_upper, dN_lower = self._two_zone_rates(
                        floors, (T_upper, T_lower), (N_upper, N_lower), out_i,
                        every, (u_first, u_second), sol_i, hour_i, room_i, beside,
                    )
                    T_upper = T_upper + dT_upper * dt
                    T_lower = T_lower + dT_lower * dt
                    N_upper, N_lower = stepped_nodes(floors, (T_upper, T_lower), (N_upper, N_lower), (dN_upper, dN_lower), dt)
                    T_slab, held_upper = kept_slabs(floors, (N_upper, N_lower), T_slab)
                    T_buf = T_buf + dT_buf * dt
                    out_upper, out_lower = T_upper, T_lower
                else:
                    # Single-zone twin of _simulate_step_single. The room is
                    # its own state here (upper/lower are set to it by the
                    # scalar step), so it carries its own initial value --
                    # starting it from the upper-floor field is the classic
                    # parity bug when the two differ in the initial state.
                    # T_room is seeded with the other states above the step
                    # loop and carried across sub-steps from there.
                    below = floors[0]
                    heated = heated_by(house, (T_room,), (T_slab,))
                    if not throttled:
                        heats, over = shared_heat(
                            circuits, pump_heat_i, batch_excess(house, limits, peak[i], pump_heat_i, heated, dt), ext)
                        refused_acc = refused_acc + over
                    else:
                        # The scalar step's own law, called: one copy of it
                        # beats the calls, and this family is re-planned by
                        # the store itself (#2500), the growth the
                        # production-call channel exempts.
                        heats, dT_sub, refused_sub, source_sub = single_valve_rates(
                            p, T_buf, heated, pump_heat_i + ext + exo_sub if ext or exo_i else pump_heat_i, out_i,
                            u_first, vt, dt, src_i, emitter_factor=self._emitter_factor * flow[i], room_heat_kw=room_i, pump_kw=pump_heat_i, limits=need_i, house=house, rooms_c=(T_room,),
                        )
                        refused_acc = refused_acc + refused_sub
                        source_acc = source_acc + source_sub
                        T_buf = T_buf + dT_sub * dt
                    q_loss = u_first * (T_room - out_i)
                    q_solar = self.compute_solar_gain(sol_i)
                    # dt, not dt_hours: this is one sub-step of the
                    # stability subdivision, exactly as _simulate_step_single
                    # takes it. Integrating n_sub sub-steps at the full step
                    # length is the divergence the guard exists to prevent.
                    T_room, T_slab = self._single_zone_step(
                        house, heats, below, (T_room, T_slab), q_loss, hour_i, q_solar, room_i, dt,
                    )
                    out_upper = out_lower = T_room
                if upper_slab is not None:
                    upper_slab[:, i + 1] = held_upper
                slab[:, i + 1] = T_slab
                upper[:, i + 1], lower[:, i + 1] = out_upper, out_lower
                buf[:, i + 1], refused[:, i] = T_buf, refused_acc / n_sub
                if wood is not None:
                    wood[:, i + 1] = T_wood
            if source is not None:
                source[:, i] = source_acc / n_sub
        room[:, 1:] = floor_weighted_room(upper[:, 1:], lower[:, 1:], area_ratio) if p.two_zone_enabled else upper[:, 1:]

        return cast(dict[str, np.ndarray], {
            "room": room, "slab": slab, "upper": upper, "lower": lower,
            "buffer": buf, "wood": wood, "refused": refused, "source": source, "upper_slab": upper_slab,
        })

    def simulate_trajectory_with_dhw(
        self,
        initial_state: ThermalState,
        space_power_schedule: np.ndarray,
        dhw_power_schedule: np.ndarray,
        weather: WeatherSeries,
        *,
        step_hours: np.ndarray | None = None,
        dt_hours: float = 0.25,
        dhw_draw_rates: np.ndarray | None = None,
        valve_targets: np.ndarray | None = None,
        coil_wood_read: np.ndarray | None = None,
        trail: WalkTrail | None = None,
        end_state: list[ThermalState] | None = None,
    ) -> DhwTracks:
        """Simulate full trajectory with coordinated space + DHW heating.

        Args:
            dhw_draw_rates: Optional pre-computed per-step DHW draw power (kW),
                the planner's own series; None derives it from the pattern.
            coil_wood_read: Optional length-``n_steps`` array, filled with the
                wood temperature each step's coil reduction reads: after that
                step's space update, before the coil's drain -- a temperature
                neither ``wood_temps[i]`` nor ``wood_temps[i + 1]`` is.
            trail: Optional earlier walk of the same day (``WalkTrail``), or a new one: taken up at the first step whose powers
                changed, and left with every state of this walk. The last is the trajectory's end (every store, the coil's
                wood debit included), which a settle-up reads.

        Returns the :class:`DhwTracks`; a combi store is one node, so its ``dhw`` is its ``buffer``.
        """
        # astuple: deep-copies non-container values (arrays are copied), in field order.
        (outdoor_temps, wind_speeds, precipitation, solar_radiation,
         humidity, external_heat_kw, _, _, room_kw, _, dhw_alone, _, space_flow) = astuple(weather)
        n_steps = len(space_power_schedule)

        wind_speeds, precipitation, solar_radiation = weather_or_calm(n_steps, wind_speeds, precipitation, solar_radiation)
        # The caller's step clock, never start + i * dt across a DST day (P7, #3786).
        clock = np.arange(n_steps) * dt_hours if step_hours is None else step_hours
        hours = np.asarray(clock, dtype=float) % 24.0
        if dhw_draw_rates is None:
            dhw_draw_rates = self.dhw_draw_rates(hours)

        house, initial_state, (room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, wood_temps, upper_slab) = _opened(
            self.params, initial_state, (n_steps + 1,))
        store, limits = combi_store_of(self.params), direct_limits(self.params, dt_hours, house=house)
        dhw_temps = np.zeros(n_steps + 1)
        dhw_temps[0] = (initial_state.dhw_temperature, initial_state.buffer_tank_temperature)[store is not None]
        lift, source_kw = source_steps(weather.second_source, n_steps)

        state = initial_state
        # The DHW refill coil (v3.15.1): active only with the two-tank
        # model, and only while the wood state is real. Hoisted so the
        # feature-off path stays byte-identical inside the loop.
        coil = self.params.dhw_coil_active
        # #53: the space step needs its hour only when a learned gains
        # profile exists — hoisted for the same reason as the coil flag.
        gains_hours_matter = self.params.internal_gains_profile is not None
        ext_kw, targets, rooms, flow = _step_floats(n_steps, external_heat_kw), _step_floats(n_steps, valve_targets, None), _step_floats(n_steps, room_kw, None), _step_floats(n_steps, space_flow, 1.0)
        tracks = [room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, source_kw, *(() if wood_temps is None else (wood_temps,)), *(() if upper_slab is None else (upper_slab,))]
        trail = trail or WalkTrail()
        first = trail.taken_up(space_power_schedule, dhw_power_schedule, tracks, initial_state)
        state = trail.states[first]

        for i in range(first, n_steps):
            sp_i, dw_i = float(space_power_schedule[i]), float(dhw_power_schedule[i])
            draw_i, hum_i = float(dhw_draw_rates[i]), step_humidity(humidity, i)
            # Both legs of a two-leg step run at the compressor's one level (#4656).
            level, lim_i = sp_i + dw_i, limits if weather.store_need_c is None else limits_at(limits, weather.store_need_c, i)
            dhw_level, hr_i = (dw_i if dhw_alone else level), (float(hours[i]) if gains_hours_matter else None)
            if store is not None:
                step = partial(self.simulate_step, state, sp_i, outdoor_temps[i], wind_speeds[i], precipitation[i],
                               solar_radiation[i], dt_hours, ext_kw[i], targets[i], hum_i, hr_i, source=lift[i],
                               room_heat_kw=rooms[i], level_kw=level, limits=lim_i, house=house, space_flow=flow[i])
                exo_i = _combi_flux_beside(store, state.buffer_tank_temperature, dw_i, step, draw_i, partial(
                    dhw_charge_kw, self, state.buffer_tank_temperature, dw_i, outdoor_temps[i], hum_i, dhw_level), dt_hours)
                state = step(buffer_exo_kw=exo_i)
            else:
                state = self.simulate_step(state, sp_i, outdoor_temps[i], wind_speeds[i], precipitation[i],
                                           solar_radiation[i], dt_hours, ext_kw[i], targets[i], hum_i, hr_i,
                                           source=lift[i], room_heat_kw=rooms[i], level_kw=level, limits=lim_i, buffer_exo_kw=0.0, house=house, space_flow=flow[i])
            source_kw[i] = self._step_source_kw

            if coil and state.wood_tank_temperature is not None:
                # Refill water arrives preheated by the wood tank, debited
                # from that tank in the same step on the DHW tank's own
                # draw scale (`apply_dhw_coil`).
                if coil_wood_read is not None:
                    coil_wood_read[i] = state.wood_tank_temperature
                draw_i = self.apply_dhw_coil(state, draw_i, state.dhw_temperature, dt_hours)

            if store is not None:
                new_dhw = state.buffer_tank_temperature
            else:
                new_dhw = self.simulate_dhw_step(
                    dhw_temp=state.dhw_temperature,
                    dhw_power_thermal=dhw_charge_kw(self, state.dhw_temperature, dw_i, outdoor_temps[i], hum_i, dhw_level),
                    hour_of_day=float(hours[i]),
                    dt_hours=dt_hours,
                    draw_power=draw_i,
                )
            state.dhw_temperature = new_dhw

            room_temps[i + 1] = state.room_temperature
            slab_temps[i + 1] = state.slab_temperature
            upper_temps[i + 1] = state.upper_floor_temperature
            lower_temps[i + 1] = state.lower_floor_temperature
            dhw_temps[i + 1] = new_dhw
            buffer_temps[i + 1] = state.buffer_tank_temperature
            if wood_temps is not None:
                wood_temps[i + 1] = state.wood_tank_temperature
            if upper_slab is not None:
                upper_slab[i + 1] = state.upper_slab_temperature
            trail.states.append(state)

        trail.keep(space_power_schedule, dhw_power_schedule, tracks)
        if end_state is not None:
            end_state.append(state)
        return DhwTracks(
            room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps,
            source_track(weather.second_source, source_kw), upper_slab,
        )

    def apply_dhw_coil(
        self,
        state: ThermalState,
        draw_kw: float,
        dhw_temp: float,
        dt_hours: float,
    ) -> float:
        """Run one step of the wood-tank refill coil; return the reduced draw.

        The caller has checked ``dhw_coil_active``; a state with no wood
        reading passes the draw through untouched.
        ``dhw_coil_draw_reduction`` splits the nominal draw; the DHW step
        then debits a tank at ``dhw_temp`` only ``dhw_draw_scale`` of the
        reduced half, so the coil spares it that same share of the coil
        half. The wood tank gives up exactly that share -- debiting it the
        nominal coil heat deleted ``(1 - scale) * coil`` per step below the
        mixed-use temperature (R9 D2-s1-02). When that share exceeds the heat
        the wood tank holds above ``inlet``, the excess stays on ``draw_kw``
        so the wood tank reaches ``inlet`` without fabricating heat (#4648).
        The mains temperature is the shared inlet reference, the number the
        draw was computed from, so the coil's cold-side base and the wood
        tank's floor are one value. Mutates ``state.wood_tank_temperature``.
        """
        wood = state.wood_tank_temperature
        if wood is None:
            return draw_kw
        p = self.params
        inlet = p.dhw_inlet_reference
        draw_kw, q_coil = dhw_coil_draw_reduction(
            draw_kw, wood, p.dhw_setpoint, inlet_temp=inlet,
        )
        if q_coil > 0.0:
            # The capacity is the raw one, not a floor: this decrement and
            # the space step before it are one iteration of one store's
            # dynamics, and the step already divides by
            # `p.wood_tank_thermal_mass` unguarded (D2-01).
            state.wood_tank_temperature, excess = dhw_coil_debit(
                wood, inlet, p.wood_tank_thermal_mass, q_coil, dhw_draw_scale(dhw_temp, inlet), dt_hours,
            )
            draw_kw += excess
        return draw_kw

    def update_slab_from_return_temp(
        self, state: ThermalState, return_temp: float | None
    ) -> ThermalState:
        """Update the read slab's temperature (``emitters.read_fields``) from the actual floor return sensor.

        The return temperature of the floor heating circuit is a good proxy
        for the average slab temperature (typically return_temp ≈ T_slab - 2°C
        to T_slab + 0°C depending on flow rate and delta-T).

        We use a simple weighted merge: 70% sensor, 30% model to smooth noise.
        """
        if return_temp is None:
            return state

        estimated_slab = return_temp + 1.0

        merged_slab = 0.7 * estimated_slab + 0.3 * state.slab_temperature

        for field_name in read_fields(self.params):
            if field_name == "slab_temperature":
                state.slab_temperature = merged_slab
            else:
                state.upper_slab_temperature = merged_slab
        state.floor_return_temperature = return_temp
        return state