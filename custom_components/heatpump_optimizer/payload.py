"""The typed contract of the coordinator's published payload.

Every key ``HeatPumpOptimizerCoordinator._build_data_dict`` can publish, with
the value type its producer gives it. ``Payload`` and its view slices are
``total=False`` (keys may be conditional or omitted while off), while
fixed-shape sub-records (e.g. ``WhyNow``, ``LearnerProgress``, ``Room``) are
total TypedDicts. Reading an unset producer key is a type error, not a fallback.

``Payload`` inherits one slice per assembler view, and each view returns its
slice, so mypy checks a producer's literal against the keys it may publish and
no cast is needed to hand the assembled dict out.

A slice joins ``data`` through ``data = {**data, **view()}`` and not
``data.update(view())``: under the pinned ruler's flags ``update`` takes the
whole payload's keys and refuses a slice, and a display with a ``**`` item must
cover every key, which ``**data`` does.

A fixed-shape report has its own TypedDict. A value that stays a
``dict[str, object]`` is an open-ended report, kept open on purpose, and each
is named here with its reason (R9-EG-B3b). ``object``, not ``Any``, so a read
must narrow it:

* ``monthly_report``: a frozen month receipt, persisted and restored, so one
  written by an older release carries that release's keys.
* ``ComfortLearning.recent_overrides``: the learner's history, which the comfort
  store restores keeping any entry that passes an ``isinstance(dict)`` check
  alone, so its keys are whatever the store held.

Every other report is fixed-shape and typed, including the ones the first draft
kept open (``solar_diagnostics``, ``ecl110_last_payload``, ``sensor_advisor``,
``Narrative.items``, ``FreqControl.map``, ``last_diagnosis``, ``fuse_advisor``
and ``ManualPlan.released_space`` / ``released_dhw``): each has a closed shape
-- ``fuse_advisor`` is admitted from the store only through ``store_schema.admitted``'s
declared keys, ``released_*`` are never saved -- and a producer whose literal
mypy now checks. Values read through a coordinator's hubs are checked too:
``_ctx_of`` types them, where ``getattr(self, "_ctx", self)`` was ``Any``.
"""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, NotRequired, TypedDict

if TYPE_CHECKING:
    from .open_meteo import SolarDiagnostics  # standalone-loaded by a test: not imported at run time


# ---------------------------------------------------------------------------
# The reason fields' vocabulary (``CurrentAction.space_reason`` /
# ``dhw_reason`` and every plan row's ``reason``): the optimizer writes the
# plan-step codes, the coordinator and ``boost.py`` write the whole-action
# causes below them, and the legionella guard and the card read them (item
# 16). One vocabulary for both, because the settlement books either kind.
# ---------------------------------------------------------------------------

REASON_COMFORT_FLOOR = "comfort_floor"
#: A step at the comfort floor that the floor without the room lift would not
#: hold (#3616): the rooms' share of ``comfort_floor``, never an idle code.
REASON_ROOM_FLOOR = "room_floor"
REASON_CHEAP_PRICE = "cheap_price"
REASON_PREHEAT_WEATHER = "preheat_weather"
#: The neutral fall-through: a step that is none of the specific cases below,
#: which is to say an ordinary slot holding the house at target. Until v5.1.7
#: these steps were tagged ``preheat_weather`` — the same code as the genuine
#: high-heat-loss branch — so the card told a user that a mid-price hour on a
#: mild afternoon was "Pre-heating before colder weather". A reason code that
#: doubles as a default is a reason code that cannot be trusted, and this one
#: was read as evidence that the optimizer was chasing weather it had not been
#: shown.
REASON_SCHEDULED = "scheduled"
#: A ``scheduled`` step of a run without which a zone or the tank would fall
#: under its minimum later (``slot_drivers.judge_runs``).
REASON_LATER_FLOOR = "later_floor"
REASON_TERMINAL_VALUE = "terminal_value"
REASON_SOLAR_SURPLUS = "solar_surplus"
REASON_DHW_WINDOW = "dhw_window"
REASON_DHW_READY = "dhw_ready"
REASON_DHW_PREHEAT = "dhw_preheat"
REASON_LEGIONELLA = "legionella"
REASON_IDLE = "idle"
#: Why an idle step is idle, when the solved plan shows it (R9-UX-5). One
#: code, the most specific that applies: a hard limit, then a named wait,
#: then the price, then coasting. ``idle`` remains the fall-through.
REASON_IDLE_OTHER = "idle_other_channel"
REASON_IDLE_FUSE = "idle_fuse"
REASON_IDLE_SILENT_MODE = "idle_silent_mode"
REASON_IDLE_CAPACITY = "idle_capacity"
REASON_IDLE_SOLAR = "idle_solar"
REASON_IDLE_DEARER = "idle_dearer"
REASON_IDLE_COASTING = "idle_coasting"

#: A step ran because the manual plan said so, not because the optimizer chose
#: it. Kept distinct from the automatic reasons so a pinned slot is never
#: mistaken for the solver's own decision.
REASON_MANUAL = "manual_plan"

#: A step is empty because the heat pump's *operating mode* cannot serve that
#: channel at all — a unit in ``heat`` makes no hot water, a unit in ``DHW`` or
#: ``cool`` heats no rooms. Deliberately distinct from ``idle``: idle means the
#: optimizer chose not to run, and a user reading "not heating" against a
#: comfort floor the plan is missing would look for a bug in the optimizer
#: instead of at the mode selector on the pump. See ``pump_mode.py``.
REASON_PUMP_MODE = "pump_mode"

#: A channel ran because the user laid a timed boost on it, or selected the
#: global boost mode: the overlay asked for maximum heat, not the plan. The
#: settlement books the boosted channel's energy under this code, because the
#: plan's reason for that step describes what the *plan* wanted — often
#: nothing — and an idle step carrying a boost's kilowatts is why "Not
#: heating" was the costliest attribution category (#2256).
REASON_BOOST = "boost"

#: A channel is empty because the user blocked it with a block switch or the
#: card's block panel (``boost.py``). Neither the plan nor the pump's mode
#: chose that. The settlement books no planned heat on it (an idle code).
REASON_BLOCK = "block"

#: The user selected the global comfort mode, which commands a fixed share of
#: nameplate power. Like ``REASON_BOOST`` it is a whole-action cause and not a
#: plan step's reason; without it that mode's draw booked "untagged".
REASON_COMFORT_MODE = "comfort_mode"

#: The step-response experiment commanded this interval's draw. The action used
#: to blank its reason, so the settlement could only say "untagged" about a
#: draw whose cause it knew exactly (#2256).
REASON_SYSTEM_IDENTIFICATION = "system_identification"

#: No plan governed this interval's energy: a restart before the first solve, or
#: a step whose reason says the plan was drawing nothing there while the meter
#: saw a draw. The token is shipped — it is a ledger line and a receipt
#: category — so the code keeps its name and gains a constant; a cause that is
#: known books under its own code, never here.
REASON_UNTAGGED = "untagged"

#: The codes that say the plan drew NOTHING on the channel at this step:
#: ``idle`` and its sub-codes, and a channel the pump's mode blocked. The
#: settlement books a metered draw that lands on one of these as
#: ``REASON_UNTAGGED`` (#2256): the step's own reason says there was no
#: planned energy for it to name, so the draw needs a different cause. Every
#: other code says the plan ran the channel, and explains the channel's draw
#: whatever the meter's magnitude — a step below the modulation floor is duty
#: cycling WITHIN it (``thermal_model.planned_draw_runs``), so a reading above
#: the step's average is the pump's own cycling, not an unplanned draw.
#:
#: One owner: the optimizer's classifier, its blocked relabel and the
#: settlement all read this set, so a new idle sub-code cannot be idle to one
#: and planned to another.
IDLE_REASONS = frozenset({
    REASON_IDLE, REASON_IDLE_OTHER, REASON_IDLE_FUSE, REASON_IDLE_SILENT_MODE,
    REASON_IDLE_CAPACITY, REASON_IDLE_SOLAR, REASON_IDLE_DEARER,
    REASON_IDLE_COASTING, REASON_PUMP_MODE, REASON_BLOCK,
})


def mark_cap_reasons(reasons: list[str], cap_reasons: Any) -> list[str]:
    """Replace ``REASON_IDLE_FUSE`` with the binding cap source where known."""
    if cap_reasons is None:
        return reasons
    return [
        str(cap_reasons[i]) if r == REASON_IDLE_FUSE and i < len(cap_reasons) and cap_reasons[i] else r
        for i, r in enumerate(reasons)
    ]

#: The ledger lines a resistive element's kWh book under, one per source
#: (#11, #2729): a declared immersion element, or one of the pump's own two
#: heaters. Each is spot energy carved out of ``spot``, so each is metered
#: energy like it -- one owner, read by the booking that names the line
#: (``pump_signals.resistive_carve_out``) and by the totals that must count it
#: (``ledger.ENERGY_LINES`` and the closed month's receipt).
LINE_IMMERSION = "immersion"
LINE_DHW_BOOSTER = "dhw_booster"
LINE_BACKUP_HEATER = "backup_heater"
RESISTIVE_LINES = (LINE_IMMERSION, LINE_DHW_BOOSTER, LINE_BACKUP_HEATER)


class WhyNowDriver(TypedDict):
    code: str  # a term of the objective
    zone: str  # "house", "upper", "lower" or "hot_water" on a "floor" row, else ""
    direction: str  # "run", "idle" or "neutral"
    weight: float  # signed percent of all rows' magnitudes
    cost: float  # what the objective's term rises by without the run


#: What set a raised comfort floor (``comfort_floor.raised_by``, #5066).
RAISED_BY_NOTHING = "none"
RAISED_BY_FORECAST_MARGIN = "forecast_margin"
RAISED_BY_ROOM_LIFT = "room_lift"
RAISED_BY_MOLD_GUARD = "mold_guard"


class WhyNowFloor(TypedDict):
    """The minimum a run is for, where its absence would miss it most."""

    zone: str
    limit_c: float
    with_c: float  # the kept plan's own temperature then, under limit_c where it misses the minimum too
    without_c: float
    at: str
    # A room's floor only: the one in the settings then, and what raised it to ``limit_c`` (``RAISED_BY_*``).
    configured_c: NotRequired[float]
    raised_by: NotRequired[str]


class WhyNowChannel(TypedDict):
    """One circuit at the current step; the run's account only while it runs."""

    channel: str
    reason: str
    drivers: NotRequired[list[WhyNowDriver]]
    floor: NotRequired[WhyNowFloor]


class WhyNow(TypedDict):
    """``slot_drivers.why_now_at``: the current step, space heating first."""

    t: str
    channels: list[WhyNowChannel]


class PredictiveInfo(TypedDict, total=False):
    """The keys of ``predictive_info`` that readers name; the optimizer's diagnostics hold more."""

    solar_reduction_factor: float
    wind_anticipation_factor: float
    pre_heat_urgency: float


class CurrentAction(TypedDict, total=False):
    mode: str
    power: float
    power_normalized: float
    setpoint: float
    upper_setpoint: float
    lower_setpoint: float
    displace_value: float
    heat_pump_on: bool
    price: float | None
    valve_target: float
    solar_gain_kw: float
    baseline_kw: float
    # The step's stored-heat change (kW_th), comfort shortfall (kW_e) and
    # steady COP, for the month row's settlement
    # (``OptimizationResult.settlement_schedule``).
    stored_kw_th: float
    comfort_kw: float
    steady_cop: float
    dhw_power: float
    dhw_heating_active: bool
    dhw_temperature: float
    dhw_target_temperature: float | None
    solar_reduction_factor: float
    wind_anticipation_factor: float
    pre_heat_urgency: float
    space_reason: str | None
    dhw_reason: str | None
    plan_start: datetime | None  # both for the legionella guard only (``planned_cycle``); never published
    cycle_shown: bool
    boost_space: bool
    boost_dhw: bool
    why_now: WhyNow
    # The system-identification override's experiment (``sysid.KIND_*``);
    # absent on every other action.
    kind: str


class DisinfectionSwitch(TypedDict, total=False):
    entity_id: str
    mode: str
    state: bool | None
    turned_on_by_optimizer: bool
    write_failed: bool
    reverted: bool


class InputProblem(TypedDict, total=False):
    input: str
    entity_id: str
    problem: str | None
    age_minutes: float | None
    max_age_minutes: float | None


class SolarForecastStep(TypedDict, total=False):
    t: str
    ghi: float


class DhwMixed(TypedDict, total=False):
    litres_40c: float
    tank_temperature: float
    shower_minutes: float


class DrawStat(TypedDict, total=False):
    events: int
    p90_kwh: float | None


class CopHealth(TypedDict, total=False):
    watched_buckets: int
    alarm: bool
    evidence: list[str]


class CapacityEnvelope(TypedDict, total=False):
    buckets: dict[str, list[float]]


class SolarAperture(TypedDict, total=False):
    scale: float
    samples: int


class LearnerProgress(TypedDict):
    phase: str  # "off" | "waiting" | "counting" | "settling" | "frozen"
    progress: float | None
    waiting_for: str | None  # "colder" | "darker" | "sunnier" | "boost"
    eta_days: float | None  # counting only
    samples: int
    samples_needed: int | None
    frozen_until: NotRequired[str | None]  # phase "frozen" only; None unknown


class SnapshotRing(TypedDict, total=False):
    count: int
    alarm: bool
    last_taken: str | None


class PeakTariff(TypedDict, total=False):
    price_per_kw: float
    window_minutes: int
    peaks_averaged: int


class SavingsMonth(TypedDict, total=False):
    month: str
    baseline_sek: float
    actual_sek: float
    savings_sek: float | None
    savings_pct: float | None
    # Booked against a retired reference: the two columns stand, no saving does.
    old_basis: bool
    # Booked reference kWh under ``ledger.METER_FLOOR`` of metered kWh: the
    # reference collapsed, so the two columns stand and no saving does.
    below_meter_floor: bool
    estimated: bool
    # Metered over modelled kWh on the row's intervals: the factor the
    # thermostat's cost is scaled by; None where it was left at modelled.
    meter_calibration: float | None
    # Which kWh it came from: "meter" (the month's), "wood_free" (the
    # intervals wood did not heat) or "wood_floor" (the month's, only
    # raising the thermostat); None with the calibration.
    calibration_basis: str | None
    # The plan's stored-heat change over the row, priced at the row's
    # metered kWh price: already inside ``baseline_sek`` (R10-SAV-COMFORT).
    stored_heat_sek: float
    # What the plan saved by delivering less comfort than the schedule:
    # published beside ``savings_sek``, not netted out of it.
    comfort_sek: float
    # ``savings_sek`` in parts, on rows that state one: these, ``stored_heat_sek``
    # and less ``fuel_sek``. The metered kWh at the thermostat's mean price less at
    # their own; ``comfort_sek``, no more than kWh not bought plus heat kept, nor below
    # minus the room heat bought; the rest.
    cheaper_hours_sek: NotRequired[float]
    cooler_rooms_sek: NotRequired[float]
    less_energy_sek: NotRequired[float]
    # Per heat source, its estimated fuel cost subtracted from ``savings_sek``
    # (``ledger.FUEL_LINE_PREFIX``); absent where the month booked none.
    fuel_sek: NotRequired[dict[str, float]]
    # With wood configured, ``wood_fuel.saving_wood_cost``'s answer for the
    # row: "not_counted" where the month holds unpriced wood hours.
    saving_wood_cost: NotRequired[str]
    # Opt-in counterfactual Scenario savings (R11-OWNER-SCENARIO-SAVINGS); absent when off.
    scenario_baseline_sek: NotRequired[float | None]
    scenario_actual_sek: NotRequired[float | None]
    scenario_savings_sek: NotRequired[float | None]
    scenario_savings_pct: NotRequired[float | None]
    scenario_coverage: NotRequired[float]
    scenario_estimated: NotRequired[bool]
    scenario_other_basis: NotRequired[bool]
    # On a hybrid month, "not_counted" where any hybrid heat/price was unpriced.
    saving_hybrid_cost: NotRequired[str]


class NarrativeItem(TypedDict):
    reason: str
    kwh: float
    sek: float
    hours: float


class Narrative(TypedDict, total=False):
    items: list[NarrativeItem]
    language: str
    lines: list[str]


class Scores(TypedDict, total=False):
    overall: float | None
    machine: float | None
    operation: float | None
    envelope: float | None
    #: One code per score that is None, and only for those (#2258).
    reasons: dict[str, str]
    #: What moves each grade off its ``coordinator.SCORE_REFERENCE``: ``code``
    #: and signed ``points`` summing to the grade minus it (#2816); empty with
    #: no grade.
    envelope_drivers: list[dict[str, Any]]
    machine_drivers: list[dict[str, Any]]
    operation_drivers: list[dict[str, Any]]
    #: What an ungraded heat pump waits on (``coordinator.machine_evidence``).
    machine_evidence: dict[str, Any]


class CompressorStarts(TypedDict, total=False):
    lifetime: int
    month: int
    wear_price_per_start: float


class PriceTile(TypedDict, total=False):
    overrides: dict[str, float]
    #: The mean of the tile's daily means over ``horizon_days`` (price_tiles.py).
    monthly_cost_delta: float | None
    horizon_days: int
    min_room_temperature: float | None
    computed_at: str
    #: On a slow machine only: ``calculating``, ``paced`` or ``too_slow`` (``solve_gate.tile_status``).
    status: str


class FreqMapBucket(TypedDict):
    mid_hz: float
    kw_per_hz: float
    samples: int


class FreqControl(TypedDict, total=False):
    mode: str
    fallback_active: bool
    reported_hz: float | None
    recommended_hz: float | None
    evidence_exhausted: bool
    commanded_hz: float | None
    range_hz: list[float] | None
    map: dict[str, FreqMapBucket]
    source: str


class Insight(TypedDict, total=False):
    narrative: Narrative
    scores: Scores
    compressor_starts: CompressorStarts
    monthly_report: dict[str, object] | None
    price_tiles: dict[str, PriceTile]
    last_diagnosis: DiagnosisReport | None
    #: ``model_restart_advice``, taken once a cycle.
    model_restart: dict[str, object]


class ReleasedStep(TypedDict):
    step: int
    reason: str


class DiagnosisReport(TypedDict, total=False):
    predicted: float
    actual: float
    residual: float
    contributions: dict[str, float]
    unexplained: float
    interval_end: str


class FuseAdvisor(TypedDict, total=False):
    """Two code paths fill it: the rate-limited stub (``error``) and the answer."""

    month: str
    current_fuse_a: int
    candidate_fuse_a: int
    candidate_kw: float
    feasible: bool
    comfort_shortfall_c: float
    worst_margin_kw: float
    #: The what-if's steady-state figure (#2257); None when its pair failed.
    cost_delta_sek_month: float | None
    error: str


class ManualPlan(TypedDict, total=False):
    active: bool
    #: When the override was applied: what tells one override from the next.
    created_at: str | None
    expires_at: str
    space_slots: list[dict[str, str]] | None
    dhw_slots: list[dict[str, str]] | None
    released_space: list[ReleasedStep]
    released_dhw: list[ReleasedStep]
    not_run_space: list[int]
    not_run_dhw: list[int]


class MixingValveRecommendation(TypedDict, total=False):
    target: float
    reason: str
    configured_target: float | None
    price_ratio: float | None


class HeatPumpSignals(TypedDict, total=False):
    """``PumpSignals.as_dict``: the pump's slots, already resolved."""

    mode: str
    mode_key: str | None
    mode_state: str | None
    mode_source: str
    space_heat_available: bool
    dhw_available: bool
    cooling: bool
    concurrent_duties: bool
    space_blocked: bool
    dhw_blocked: bool
    defrosting: bool | None
    online: bool | None
    fault: bool | None
    freeze_reason: str | None
    backup_heater: bool | None
    dhw_booster: bool | None
    capacity_limited: bool | None
    dhw_booster_started: bool
    resistive_heat: bool
    compressor_draw_distorted: bool
    duty: str | None  # the actual-duty role's reading; absent without one (#3529)
    duty_since: str | None


class ElectricHeatSignals(TypedDict, total=False):
    """``PumpElectricHeat.as_dict``: the part of the above it spreads in."""

    backup_heater: bool | None
    dhw_booster: bool | None
    capacity_limited: bool | None
    dhw_booster_started: bool
    resistive_heat: bool
    compressor_draw_distorted: bool


class BatteryComponent(TypedDict, total=False):
    name: str
    temperature: float
    stored_kwh: float
    usable_capacity_kwh: float
    soc_percent: float
    standing_loss_kw: float
    measured: bool


class Battery(TypedDict, total=False):
    stored_energy_kwh: float
    usable_capacity_kwh: float
    state_of_charge_percent: float
    charge_rate_kw: float
    charge_power_electrical_kw: float
    discharge_rate_kw: float
    hours_of_autonomy: float | None
    round_trip_efficiency_6h: float
    components: list[BatteryComponent]
    measured_components: list[str]
    modelled_components: list[str]


class NightAdvice(TypedDict, total=False):
    action: str
    text: str
    when: str | None
    reason: str


class WoodSlot(TypedDict, total=False):
    start: str
    end: str
    source: str


class WoodWindow(TypedDict):
    start: str
    end: str


class WoodFuel(TypedDict, total=False):
    ready: bool
    cheaper: bool
    show_whatif: bool
    sek_per_kwh: float | None
    type: str | None
    packing: str | None
    efficiency: float | None
    price_sek_m3: float | None
    cheaper_hour_count: int
    slots: list[WoodSlot]
    night_advice: NightAdvice
    cheaper_windows: list[WoodWindow]
    lighting_start: str
    lighting_end: str


class Accuracy(TypedDict, total=False):
    samples: int
    temperature_mae: float | None
    temperature_bias: float | None
    power_ratio: float | None
    cost_error_percent: float | None
    realised_cost: float
    predicted_cost: float
    trust: float
    lead_sigma: dict[str, float]


class PricePrior(TypedDict, total=False):
    weekday_days: int
    weekend_days: int
    weekday_shape: list[float]
    weekend_shape: list[float]
    weekday_quarter_days: int
    weekend_quarter_days: int
    weekday_sigma: list[float]
    weekend_sigma: list[float]


class Ecl110Command(TypedDict):
    type: str
    heat_pump_on: bool
    displace: int


class Ecl110Context(TypedDict):
    price: float | None
    mode: str | None
    pre_heat_urgency: float | None


class Ecl110Payload(TypedDict, total=False):
    """The legacy command body ``heat_curve.ecl110_legacy_payload`` returns."""

    source: str
    reason: str
    timestamp: str
    command: Ecl110Command
    context: Ecl110Context


class SensorAdvisorRow(TypedDict, total=False):
    key: str
    label: str
    priced: bool
    reason: str
    parameters: list[str]
    spread_c: float


class SensorAdvisor(TypedDict):
    basis: str
    candidates: list[SensorAdvisorRow]


class ExternalHeat(TypedDict, total=False):
    active: bool
    confidence: float
    fading: bool
    source: str
    evidence: list[str]
    since: str | None
    dhw_rise_c_per_h: float | None
    buffer_rise_c_per_h: float | None
    displacement: float
    free_heat_kw: float
    wood_energy_kwh: float
    fire_share: float  # joined tanks only: the fire's share of the wood tank's energy
    pump_origin_kwh: float
    block_ignored: bool


class SysIdResultView(TypedDict, total=False):
    completed: bool
    time_constant_hours: float | None
    # On the configured zone total the learned scale multiplies, not the
    # model's effective UA -- `SysIdResult.heat_loss_kw_per_c` names the basis,
    # and `house_heat_loss_effective` publishes the effective one.
    heat_loss_kw_per_c: float | None
    thermal_mass_kwh_per_c: float | None
    internal_gains_kw: float | None
    confidence: float
    slab_mode_tau_hours: float | None
    reason: str


class SysIdView(TypedDict, total=False):
    phase: str
    active: bool
    samples: int
    last_run: str | None
    # R10-CEILING-PROBE / #2808: the armed kind ("fit" or "ceiling_probe"),
    # a learners' freeze holding the armed run, and the last arm press.
    kind: str
    held: str | None
    last_attempt: str | None
    result: SysIdResultView


class DefrostBucket(TypedDict, total=False):
    outdoor_range: list[float]
    humidity_range: list[float]
    source: str
    derate: float
    learned: float
    samples: int
    duty: float
    events: int
    duty_samples: int


class ComfortLearning(TypedDict, total=False):
    configured: float
    learned: float
    evidence: float
    overrides: int
    recent_overrides: list[dict[str, object]]


class HeatCurve(TypedDict, total=False):
    bias_k: float
    comfortable_days: int
    resets: int


class ContractComparison(TypedDict, total=False):
    month: str
    kwh: float
    hourly_spot_sek: float
    grid_fee_sek: float
    monthly_avg_spot_sek: float
    load_profile_value_per_kwh: float
    fixed_sek: float
    cheapest: str


class PowerHeadroom(TypedDict, total=False):
    available: bool
    limit_kw: float
    headroom_kw: float
    baseline_source: str
    limit_source: str
    horizon_headroom_kw: list[float]


class Pv(TypedDict, total=False):
    forecast_production_kwh: float
    forecast_surplus_kwh: float
    surplus_hours: float
    peak_production_kw: float
    export_price: float
    measured_production_kw: float
    forecast_source: str
    forecast_sensor_steps: int
    forecast_reason: str | None


class DhwCandidate(TypedDict):
    setpoint: int
    cost_per_day: float
    cost_per_month: float
    meets_heaviest_window: bool


class DhwAdvisor(TypedDict, total=False):
    current_setpoint: float
    recommended_setpoint: int | None
    covers_heaviest_window: bool
    heaviest_window_kwh: float
    candidates: list[DhwCandidate]


class ScheduleStep(TypedDict, total=False):
    time: str
    power: float
    dhw_power: float
    setpoint: float
    price: float
    room_temp: float
    #: None unless the model runs two zones (R11-LATE-P2-ZONE-GATE).
    upper_temp: float | None
    lower_temp: float | None
    solar_gain: float
    displace: float
    heat_pump_on: bool


class DhwScheduleStep(TypedDict, total=False):
    time: str
    dhw_power: float
    dhw_temp: float


class PlanSlot(TypedDict, total=False):
    start: str
    end: str
    duration_hours: float
    avg_power_kw: float
    energy_kwh: float
    avg_price: float
    cost: float
    shared_kwh: float
    reason: str
    reasons: list[str]


class SpaceForecastStep(TypedDict, total=False):
    t: str
    price: float | None
    price_known: bool
    outdoor: float | None
    space_power: float | None
    room: float | None
    upper: float | None
    lower: float | None
    reason: str | None
    pv_surplus: float | None
    #: ``price`` over the step's planned COP, per kWh of heat (``heat_price``).
    heat_price: float | None
    #: Hybrid second source's cost per kWh of heat, when configured and priced.
    heat_source_price: float | None


class DhwForecastStep(TypedDict, total=False):
    t: str
    price: float | None
    price_known: bool
    outdoor: float | None
    dhw_power: float | None
    dhw_temp: float | None
    dhw_temp_lo: float | None
    dhw_temp_hi: float | None
    reason: str | None
    heat_price: float | None


class SpacePlan(TypedDict, total=False):
    slots: list[PlanSlot]
    total_energy_kwh: float
    total_cost: float
    active_now: bool
    valve_target_schedule: list[float]
    pv_export_price: float


class DhwPlan(TypedDict, total=False):
    slots: list[PlanSlot]
    total_energy_kwh: float
    total_cost: float
    active_now: bool


class PlanHorizon(TypedDict, total=False):
    """The planned steps, once: a column per series; ``plan_rows`` projects the published rows."""

    t: list[str]
    price: list[float | None]
    price_known: list[bool]
    outdoor: list[float | None]
    space_power: list[float | None]
    dhw_power: list[float | None]
    setpoint: list[float]
    room: list[float | None]
    upper: list[float | None]
    lower: list[float | None]
    solar_gain: list[float]
    displace: list[float]
    heat_pump_on: list[bool]
    dhw_temp: list[float | None]
    dhw_temp_lo: list[float | None]
    dhw_temp_hi: list[float | None]
    space_reason: list[str | None]
    dhw_reason: list[str | None]
    pv_surplus: list[float | None]
    space_heat_price: list[float | None]
    dhw_heat_price: list[float | None]
    #: How many steps every scheduled series covers: the ``schedule`` rows' count.
    schedule_steps: int
    #: The hybrid second source's one cost per kWh of heat, when configured and priced.
    heat_source_price: float | None
    #: Each zone group's planned air by its id, one value per step; only with zone groups.
    zone_temps: dict[str, list[float | None]]


class PlanViews(TypedDict, total=False):
    """``published_plan.plan_views``: the two plans, or two empty dicts."""

    space_plan: SpacePlan
    dhw_plan: DhwPlan


class AssemblerSlice(TypedDict, total=False):
    mode: str
    current_action: CurrentAction
    last_optimization: datetime | None
    next_optimization: datetime | None
    plan_age_minutes: float | None
    plan_stale: bool
    weather_forecast_stale_hours: float | None
    heat_pump_power_series: list[float]
    house_power_series: list[float]
    energy_totals_counting_since: str
    dhw_advisor: DhwAdvisor
    battery: Battery
    insight: Insight
    freq_control: FreqControl
    currency: str
    wood_fuel: WoodFuel
    # On a wood house, the firewood price per kWh the saving subtracts, None
    # where not estimable (``wood_fuel.wood_fuel_price``); absent without wood.
    wood_fuel_sek_per_kwh: NotRequired[float | None]
    manual_plan: ManualPlan
    # Only on the setup-time refresh's payload (``solve_gate.mark_first_solve_pending``).
    first_solve_pending_since: NotRequired[datetime]
    first_solve_pending_bound_s: NotRequired[float]


class PlanSettingsView(TypedDict, total=False):
    comfort_temp_day: float
    comfort_temp_night: float
    day_start_hour: int
    day_end_hour: int
    horizon_hours: float
    min_temperature: float
    configured_min_temperature: float
    max_temperature: float


class ThermalView(PlanSettingsView, total=False):
    indoor_temperature: float
    outdoor_temperature: float
    slab_temperature: float
    #: The heated upper floor's own slab, only where the lower floor has one too.
    upper_slab_temperature: float | None
    upper_floor_temperature: float
    lower_floor_temperature: float
    buffer_tank_temperature: float | None
    floor_return_temperature: float | None
    reading_ok: dict[str, bool]
    #: ``None`` while a configured irradiance source yields no reading (#4491).
    solar_radiation: float | None
    solar_heat_gain: float | None
    solar_source: str
    solar_forecast: list[SolarForecastStep]
    solar_diagnostics: SolarDiagnostics | None
    two_zone_enabled: bool
    two_tank_modelled: bool
    wood_tank_temperature: float | None


class DisinfectionView(TypedDict, total=False):
    """``DisinfectionSwitch.view``: nothing at all when no switch is involved."""

    dhw_disinfection_switch: DisinfectionSwitch


class LegionellaView(DisinfectionView, total=False):
    """``LegionellaGuard.view``: the last confirmed cycle and the switch's."""

    dhw_legionella_last_confirmed: str | None


class DhwView(LegionellaView, total=False):
    dhw_enabled: bool
    dhw_temperature: float | None
    dhw_setpoint: float
    dhw_min_temperature: float
    dhw_usage_profile: list[float]
    dhw_hold_hours: float
    dhw_windows: str
    dhw_schedule_enabled: bool
    dhw_in_demand_window: bool
    dhw_next_window_in_hours: float | None
    dhw_idle_min_temperature: float
    dhw_legionella_enabled: bool
    dhw_legionella_cycle_active: bool
    dhw_legionella_due_in_hours: float | None
    dhw_inlet_temperature: float
    dhw_mixed: DhwMixed
    dhw_draw_stats: dict[str, DrawStat]


class LearningView(TypedDict, total=False):
    dhw_cooling_rate: float
    dhw_cooling_samples: int
    dhw_cooling_rate_learned: bool
    buffer_cooling_rate: float
    buffer_cooling_samples: int
    buffer_cooling_rate_learned: bool
    house_heat_loss_scale: float
    house_heat_loss_samples: int
    house_heat_loss_learned: bool
    house_heat_loss_effective: float
    lower_floor_loss_ratio: float
    lower_floor_loss_samples: int
    lower_floor_loss_learned: bool
    learner_progress: dict[str, LearnerProgress]
    cop_scale: float
    #: ``map`` while a user performance map is the COP law the scale multiplies; absent on the nameplate (#4002).
    cop_basis: str
    cop_samples: int
    measured_cop: float | None
    #: When ``measured_cop`` folded (ISO), the latest interval's refusal code,
    #: and ``accuracy.cop_observability`` (#2262).
    measured_cop_at: str | None
    cop_refusal: str | None
    #: ``draw_range.SolveBand.as_dict()`` stamped on the live plan, or None:
    #: both ends of the band, under the top's historical name.
    pump_max_power: dict[str, Any] | None
    cop_observability: str
    defrost_derate: float
    defrost_samples: int
    defrost_measured_samples: int
    defrost_flag_configured: bool
    defrost_store_migrated: bool
    defrost_buckets: list[DefrostBucket]
    comfort_weight: float
    comfort_learning: ComfortLearning
    system_identification: SysIdView
    accuracy: Accuracy
    heat_pump_signals: HeatPumpSignals
    ventilation_active: bool
    ventilation_evidence: list[str]
    immersion_active: bool
    immersion_evidence: list[str]
    cop_health: CopHealth
    capacity_envelope: CapacityEnvelope
    solar_aperture: SolarAperture
    internal_gains_profile: list[float] | None
    heat_curve: HeatCurve
    snapshots: SnapshotRing


class MeasurementView(TypedDict, total=False):
    measured_power: float | None
    measured_house_power: float | None
    measured_energy: float | None
    measured_power_available: bool
    measured_heat_output_kw: float | None


class ScenarioSavings(TypedDict):
    source: str
    template: str
    label: str
    status: str


class GridView(TypedDict, total=False):
    current_price: float | None
    recent_kwh_price: float | None
    price_day_rank: float | None
    prices_available: int
    weather_forecast_available: int
    outdoor_forecast_temperature: float | None
    price_known_steps: int
    price_prior: PricePrior
    contract_comparison: ContractComparison
    current_grid_fee: float | None
    power_headroom: PowerHeadroom
    fuse_advisor: FuseAdvisor
    peak_guard_suppressing: bool
    peak_guard_evidence: list[str]
    outage_recovery_active: bool
    peak_tariff_enabled: bool
    peak_tariff: PeakTariff
    billed_peak_kw: float
    peak_threshold_kw: float
    peak_month: str
    pv_enabled: bool
    pv: Pv
    savings_months: list[SavingsMonth]
    scenario_savings: ScenarioSavings
    # R9-UX-6: every receipt kept, oldest first (ledger.freeze_month_report),
    # and yesterday's plan against what was measured (AccuracyTracker.replay).
    receipts: list[dict[str, object]]
    plan_replay: dict[str, object] | None


class Ecl110View(TypedDict, total=False):
    ecl110_command_topic: str
    ecl110_state_topic: str
    ecl110_displace: float
    ecl110_effective_displace: float
    ecl110_last_payload: Ecl110Payload


class ExternalHeatView(TypedDict, total=False):
    external_heat_active: bool
    external_heat_suppressing: bool
    external_heat: ExternalHeat


class RoomSourceSlot(TypedDict):
    kind: str
    zone: str
    accuracy: str
    release_kw: float
    stored_kwh: float
    firing_since: str | None
    unknown: bool
    unknown_reason: str | None
    mean_kw: float
    delivered_kwh: float


class RoomSourcesView(TypedDict, total=False):
    room_sources: dict[str, RoomSourceSlot]


class InputHealthView(TypedDict, total=False):
    input_health: str
    stale_inputs: list[str]
    input_problems: list[InputProblem]
    problem_inputs: list[str]
    problem_messages: list[str]
    input_ages_minutes: dict[str, float]
    input_ages_at: datetime | None
    learners_frozen: bool
    learner_freeze_reason: str | None


class Room(TypedDict):
    temperature: float
    target: float | None
    calling: bool | None
    hvac_mode: str | None


class RoomLift(TypedDict):
    """``rooms.HeldLift`` as published: K asked of the floor before the
    per-step clip, the room that set it, the gate that zeroed it."""

    size: float
    entity: str | None
    gate: str | None


class Rooms(TypedDict, total=False):
    """The room list's summary (#3616); None leaves under its quorum.

    ``per_room`` holds each readable room, ``dropped`` each other room's
    problem word, both keyed by entity id: no room name is stored. ``lift``
    is None until a solve has run.
    """

    configured_count: int
    valid_count: int
    average: float | None
    spread: float | None
    coldest_entity: str | None
    warmest_entity: str | None
    per_room: dict[str, Room]
    dropped: dict[str, str]
    lift: RoomLift | None


class RoomsView(TypedDict, total=False):
    rooms: Rooms


class ZoneView(TypedDict):
    """One zone group as the plan sensor and the card show it."""

    group_id: str
    label: str
    temperature: float
    #: Whether a thermometer gave ``temperature``; else it is the model's.
    measured: bool
    #: Minutes since that thermometer reported; None where the temperature is the model's.
    age_minutes: float | None
    heated: bool
    #: The comfort target and floor the plan holds the group to now, degC.
    target_c: float
    min_c: float
    emitter_kind: str
    verdict: str | None
    call_share: float | None


class ZonesView(TypedDict, total=False):
    zones: list[ZoneView]


class MixingValveView(TypedDict, total=False):
    mixing_valve_mode: str
    valve_target_recommendation: MixingValveRecommendation


class AwayView(TypedDict, total=False):
    away_active: bool
    away_override_active: bool
    away_override_return_time: str | None
    away_recovery_active: bool
    away_recovery_hours: float | None
    away_return_time: str | None
    away_source: str
    away_target_temperature: float | None
    away_dhw_min_temperature: float | None
    away_hours_until_return: float | None


class AwayFold(AwayView, total=False):
    """Away keys plus the floor published while a setback is in force.

    ``min_temperature`` is the floor the solve used. ``configured_min_temperature``
    is present only when that floor is below the configured one.
    """

    min_temperature: float
    configured_min_temperature: float


class EnergyTotals(TypedDict, total=False):
    space_energy_kwh: float
    dhw_energy_kwh: float
    total_energy_kwh: float
    space_cost: float
    dhw_cost: float
    total_cost: float


class SolvedSlice(TypedDict, total=False):
    """What a solve leaves: ``published_plan``'s ``solved_payload`` / ``unsolved_payload``."""

    predicted_cost: float | None
    baseline_cost: float | None
    predicted_savings: float | None
    savings_percentage: float | None
    deferred_energy_cost: float | None
    optimization_status: str
    solve_time_ms: float
    #: The solve ran under a budget that made it drop part of its search (``work``).
    plan_shortened: bool
    #: Why no shortened plan enters this house though one was due (``work.refusal``).
    plan_shortened_refused: str | None
    dhw_heating_cost: float
    dhw_heating_active: bool
    predictive_info: PredictiveInfo
    projected_peak_kw: float
    projected_peak_cost: float
    compressor_starts: int
    pv_self_consumed_kwh: float
    plan_price_known: list[bool]
    horizon: PlanHorizon
    space_plan: SpacePlan
    dhw_plan: DhwPlan
    why_now: WhyNow


class HybridSource(TypedDict, total=False):
    status: str
    refusal: str | None
    freeze_reason: str | None
    space_learning_frozen: bool
    available: bool
    availability_reason: str | None
    enabled: bool
    manual: bool
    cost_per_kwh: float | None
    pump_heat_cost: list[float | None]
    cheaper_steps: list[bool]
    cheaper_hour_count: int
    cheaper: bool
    step_cheaper: list[str | None]
    planned_source_kwh: float
    planned_pump_heat_kwh: float
    fuel_cost: float | None
    source_alone_cost: float | None


class HybridSourceView(TypedDict, total=False):
    hybrid_source: HybridSource


class Payload(
    AssemblerSlice,
    ThermalView,
    DhwView,
    LearningView,
    MeasurementView,
    GridView,
    Ecl110View,
    ExternalHeatView,
    RoomSourcesView,
    InputHealthView,
    RoomsView,
    ZonesView,
    MixingValveView,
    AwayView,
    EnergyTotals,
    SolvedSlice,
    HybridSourceView,
    total=False,
):
    """The coordinator's ``data``: one key per published attribute.

    The keys are the slices'. ``sensor_advisor`` is the one this class adds:
    ``_with_sensor_advisor`` attaches it after the assembler has run.
    """

    sensor_advisor: SensorAdvisor
