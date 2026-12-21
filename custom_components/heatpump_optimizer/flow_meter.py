"""The heat the pump delivers, read off a heat meter or the water flow.

Three sources, one answer (:func:`read_heat_output_kw`), in rank order, and a
configured one answers alone, even in a cycle its reading is unusable, so a
learner never mixes two. A delivered-heat counter (#2261) ranks first: it
integrates the compressor's cycling, which a point reading samples, and it
answers per span (``heat_energy``), so a cycle reads ``None`` from it. A
thermal power entity (#1955 fold e) is the direct reading at one instant.
Without either, a flow meter with both of the heat pump's water probes gives
flow x c_p x (supply - return) (#2016), a measured heat ranked above every
inference (``probe_install``'s ``flow_heat``), whatever electrical signal the
install has. The meter sits in the heat-pump loop, on the probes' water. An
install with none of the keys reads exactly what it read before.

A COP sensor (#4002, Markus8510) is the COP evidence alone where configured
(:func:`read_cop`): it moves the COP scale and the health watch, and the heat
above keeps every other use.

Kept free of Home Assistant imports so it can be unit-tested directly, like
``flow_lift``.
"""
from __future__ import annotations

import logging
from typing import Any

import numpy as np

from . import const, mixing_valve
from .flow_lift import read_water_temps
from .heat_energy import DHW, SPACE, observed_duty
from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, ThermalParameters, probe_install
from .valve_store import charging_outlet_c

_LOGGER = logging.getLogger(__name__)

#: The least flow, kg/s (1.2 L/min), the meter reads as water moving while the
#: compressor runs on a duty it sees. Below it the loop's pump is off, air-locked
#: or the meter dead: the reading is the input problem ``no_flow``.
MIN_RUN_FLOW_KG_S = 0.02

#: :func:`metered_run`'s answers. ``None`` is a compressor whose state is not
#: known, which reads today's rule.
RUN_METERED = "metered"
RUN_STOPPED = "stopped"
RUN_UNSEEN = "unseen"

#: The COP readings :func:`read_cop` takes as evidence, inclusive. An idle
#: pump's 0 and a start-up spike are outside it: no measurement of a run.
COP_READING_RANGE = (0.5, 10.0)


def metered_run(running: bool | None, duty: str | None, sees_dhw: bool) -> str | None:
    """What the flow meter's water carries of the compressor's heat this cycle.

    ``running``: the compressor's settled class (``running_signal.running_now``),
    ``None`` unknown. ``duty``: the observed duty (``heat_energy.observed_duty``),
    ``None`` for a combined or unobserved mode,
    :data:`heat_energy.NO_HEAT` for an idle or defrosting pump: both unknown here. ``sees_dhw``: the meter sits
    before the hot-water diverter (``CONF_HEAT_METER_SEES_DHW``).

    Stopped is :data:`RUN_STOPPED`: no heat, at any circulation. Running on a
    duty the meter sees is :data:`RUN_METERED`. Running on hot water past a
    space-side meter is :data:`RUN_UNSEEN`: that leg carries none of the heat,
    a missing figure and no fault. Running on an unknown duty, and an unknown
    compressor, are ``None``.
    """
    if running is None:
        return None
    if not running:
        return RUN_STOPPED
    if sees_dhw or duty == SPACE:
        return RUN_METERED
    return RUN_UNSEEN if duty == DHW else None


def needs_probes(page: Any, current: Any) -> dict[str, str]:
    """The options flow's refusal of a flow meter without both water probes.

    ``page`` is one page's save, ``current`` the stored config it merges onto.
    Judged only on a save that changes one of ``FLOW_HEAT_KEYS``, so a stored
    install's unrelated edit is never blocked by a slot it did not touch.
    """
    saved = {**current, **page}
    flow, *probes = FLOW_HEAT_KEYS
    changed = any(k in page and page[k] != current.get(k) for k in FLOW_HEAT_KEYS)
    if changed and saved.get(flow) and not all(map(saved.get, probes)):
        return {"base": "flow_meter_needs_probes"}
    return {}


def cop_entity_needs_power(page: Any, current: Any) -> dict[str, str]:
    """The options flow's refusal of a COP sensor with no electrical figure to weigh it by.

    Neither a power entity nor a heat counter leaves the COP learner no
    running interval to fold the reading on. Judged, like :func:`needs_probes`,
    only on a save that changes one of the three keys.
    """
    saved = {**current, **page}
    keys = (const.CONF_COP_ENTITY, const.CONF_POWER_ENTITY, const.CONF_HEAT_ENERGY_ENTITY)
    changed = any(k in page and page[k] != current.get(k) for k in keys)
    if changed and saved.get(keys[0]) and not any(map(saved.get, keys[1:])):
        return {"base": "cop_entity_needs_power"}
    return {}


def learns_cop(config: Any) -> bool:
    """Whether the COP learner takes evidence at all (``CONF_COP_LEARNING_ENABLED``, #4002)."""
    return bool((config or {}).get(const.CONF_COP_LEARNING_ENABLED, const.DEFAULT_COP_LEARNING_ENABLED))


def read_cop(reader: Any, config: Any) -> float | None:
    """This cycle's COP sensor reading, or ``None``: unset, unreadable or
    outside :data:`COP_READING_RANGE`. An unset slot is not read."""
    if not (config or {}).get(const.CONF_COP_ENTITY):
        return None
    got = reader.read(const.CONF_COP_ENTITY)
    low, high = COP_READING_RANGE
    return got.value if got.ok and low <= got.value <= high else None


def thermal_output_kw(
    flow_kg_s: float | None,
    supply_c: float | None,
    return_c: float | None,
    run: str | None = None,
) -> float | None:
    """Heat handed to the water in kW, or ``None`` with any input missing.

    ``run`` is :func:`metered_run`'s answer: a stopped compressor hands the
    water nothing, a hot-water run past a space-side meter is not on this
    water. Otherwise a supply no warmer than the return is no output (a
    defrost, or the probes crossed): a negative kW is not a measurement.
    """
    if flow_kg_s is None or supply_c is None or return_c is None:
        return None
    if run == RUN_STOPPED:
        return 0.0
    if run == RUN_UNSEEN:
        return None
    drop = supply_c - return_c
    return (
        None
        if drop <= 0.0
        else flow_kg_s * const.WATER_CP_KJ_PER_KG_K * drop
    )


def read_heat_output_kw(
    reader: Any,
    config: Any,
    temps: tuple[float | None, float | None] | None = None,
    run: str | None = None,
) -> float | None:
    """This cycle's thermal output, or ``None`` when it is not to be used.

    A configured heat counter answers alone and per span, so ``None`` here. A
    configured thermal entity answers alone: its reading in kW, ``None``
    when unusable or negative. Otherwise the flow meter with both water
    probes (``probe_install``'s ``flow_heat``). ``temps`` is the cycle's
    (supply, return) when already read, so the two slots are not read twice.
    ``run`` is :func:`metered_run`'s: on a metered run a flow under
    :data:`MIN_RUN_FLOW_KG_S` is the reader's ``no_flow`` problem and
    ``None``. ``None`` without a source, or when the flow, supply or return
    cannot be read.
    """
    cfg = config or {}
    if cfg.get(const.CONF_HEAT_ENERGY_ENTITY):
        return None
    if cfg.get(const.CONF_THERMAL_POWER_ENTITY):
        heat = reader.read_power_kw(const.CONF_THERMAL_POWER_ENTITY)
        kw = heat.value if heat.ok else None
        return kw if kw is not None and kw >= 0.0 else None
    if not probe_install(cfg).flow_heat:
        return None
    flow = reader.read_flow_kg_s(
        const.CONF_FLOW_METER_ENTITY,
        min_kg_s=MIN_RUN_FLOW_KG_S if run == RUN_METERED else None,
    )
    supply, returned = temps or read_water_temps(reader)
    return thermal_output_kw(
        flow.value if flow.ok else None, supply, returned, run
    )


#: The house circuit's meter: flow, supply probe, return probe (all three or none).
HOUSE_HEAT_KEYS: tuple[str, ...] = (
    const.CONF_HOUSE_FLOW_METER_ENTITY, const.CONF_HOUSE_SUPPLY_TEMP_ENTITY,
    const.CONF_HOUSE_RETURN_TEMP_ENTITY)


def read_house_heat_kw(reader: Any, config: Any, cooling: bool = False) -> float | None:
    """The heat the house circuit's emitters receive this cycle, kW, or ``None``.

    Flow x c_p x (house supply - house return) on the emitters' water, after
    any valve or buffer (R11-OWNER-FLOW-METER-HEAT-P2). ``None`` with any of
    :data:`HOUSE_HEAT_KEYS` unset, unreadable or stale, an unlisted flow unit,
    a cooling mode (``cooling``), or a drop of zero or less with water moving
    (a cooling circuit, or swapped probes). A flow under
    :data:`MIN_RUN_FLOW_KG_S` is 0.0: the circuit pump is off and the emitters
    receive nothing, whatever the compressor does. Never the pump's output:
    it enters no ``read_heat_output_kw``, ``measured_heat`` or COP evidence.
    """
    cfg = config or {}
    if cooling or not all(cfg.get(k) for k in HOUSE_HEAT_KEYS):
        return None
    flow = reader.read_flow_kg_s(const.CONF_HOUSE_FLOW_METER_ENTITY)
    supply = reader.read(const.CONF_HOUSE_SUPPLY_TEMP_ENTITY)
    returned = reader.read(const.CONF_HOUSE_RETURN_TEMP_ENTITY)
    if not (flow.ok and supply.ok and returned.ok):
        return None
    if flow.value < MIN_RUN_FLOW_KG_S:
        return 0.0
    return thermal_output_kw(flow.value, supply.value, returned.value)


def _separated(cfg: Any) -> bool:
    """A valve or a probed buffer separates the pump's loop from the house's."""
    return mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)) or bool(
        cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY))


def house_probe_suggestions(config: Any) -> dict[str, Any]:
    """The house probe slots' pre-fill from entities already on the same water.

    Behind a valve: the valve outlet, and on one zone the floor return. A
    probed buffer without a valve: its probe for the supply. Otherwise the
    pump's own probes, the house's water on a direct plant. A suggestion is
    rendered, never written (:func:`house_meter_page`).
    """
    cfg = config or {}
    _, supply, ret = HOUSE_HEAT_KEYS
    if mixing_valve.is_throttling(cfg.get(const.CONF_MIXING_VALVE_MODE)):
        return {supply: cfg.get(const.CONF_VALVE_OUTLET_TEMP_ENTITY), ret: None if
                ThermalParameters.from_config(cfg).two_zone_enabled else cfg.get(const.CONF_FLOOR_RETURN_TEMP_ENTITY)}
    if cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY):
        return {supply: cfg.get(const.CONF_BUFFER_TANK_TEMP_ENTITY), ret: None}
    return {supply: cfg.get(const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), ret: cfg.get(const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)}


def house_meter_refusal(page: Any, current: Any) -> dict[str, str]:
    """The options flow's refusals of the house meter, judged like
    :func:`needs_probes` on a save that changes one of :data:`HOUSE_HEAT_KEYS`.
    Refused: a house flow sensor without both house probes, and one on the
    layout whose slab bypasses the valve, where only the radiators' water
    passes the meter."""
    saved = {**current, **page}
    flow, *probes = HOUSE_HEAT_KEYS
    if not any(k in page and page[k] != current.get(k) for k in HOUSE_HEAT_KEYS) or not saved.get(flow):
        return {}
    if not all(map(saved.get, probes)):
        return {"base": "house_flow_meter_needs_probes"}
    params = ThermalParameters.from_config(saved)
    return {"base": "house_flow_meter_direct_slab"} if params.two_zone_enabled and params.slab_fed_direct else {}


def house_meter_page(page: dict[str, Any], current: Any) -> dict[str, Any]:
    """What a page saves of the house meter: without a house flow sensor in
    force a probe slot's value is dropped, so a kept pre-fill stores nothing
    (a cleared slot still clears).
    A pump-loop probe in a house slot while a valve or buffer separates the
    loops is logged, never refused."""
    saved = {**current, **page}
    flow, *probes = HOUSE_HEAT_KEYS
    if not saved.get(flow):
        return {k: v for k, v in page.items() if k not in probes or not v}
    pump = {saved.get(k) for k in FLOW_HEAT_KEYS[1:]} - {None, ""}
    if _separated(saved) and pump & {saved.get(k) for k in probes}:
        _LOGGER.warning("House meter: a heat pump loop probe sits in a house probe slot, "
                        "but a valve or buffer separates the two loops' water")
    return page


def replay_freeze(
    frozen: str | None, config: Any, heat_kw: float | None
) -> str | None:
    """An interval learner's freeze, lifted where a thermal meter measured it.

    For the two learners that replay the interval (the house heat-loss scale
    and the lower floor's ratio). The unmetered-power freeze (#1955 c)
    exists because the replay would
    otherwise credit commanded kilowatts the pump never delivered; an
    interval whose delivered heat a thermal entity measured (``heat_kw``,
    the replay's own figure) replays that heat instead, so the reason is
    gone. Every other reason stands, and so does this one for an interval
    without a measurement.
    """
    lifted = (
        frozen == UNMETERED_POWER_FREEZE
        and heat_kw is not None
        and probe_install(config).measured_heat
    )
    return None if lifted else frozen


def cop_evidence(
    modelled_cop: float,
    commanded_kw: float,
    electrical_kw: float,
    heat_kw: float | None,
    cop_scale: float,
    observed_cop: float | None = None,
) -> tuple[float, float]:
    """``(observed COP, cop_scale target)`` for one interval.

    A COP sensor's ``observed_cop`` is the observed COP. Otherwise, with
    ``heat_kw`` measured the COP is observed outright, heat over
    electricity. Either way the target is the current scale times its ratio to
    ``modelled_cop``. Without both the delivered heat is assumed to be what the
    plan intended, ``commanded_kw`` at ``modelled_cop``, which is the
    v4.0.5 inference and its float order, kept bit for bit.
    """
    if observed_cop is None:
        if heat_kw is None:
            observed = modelled_cop * commanded_kw / electrical_kw
            return observed, cop_scale * commanded_kw / electrical_kw
        observed_cop = heat_kw / electrical_kw
    return observed_cop, cop_scale * observed_cop / modelled_cop


def cop_scale_step(cop_scale: float, target_scale: float, alpha: float, max_step: float) -> float:
    """One EWMA step of ``cop_scale`` toward ``cop_evidence``'s target at ``alpha``, clipped to ``max_step`` of the scale."""
    step = cop_scale * max_step
    return float(np.clip((1.0 - alpha) * cop_scale + alpha * target_scale, cop_scale - step, cop_scale + step))


def space_reference_cop(
    model: Any, outdoor_c: float, observed: bool, supply_c: float | None
) -> float:
    """The space COP an interval's evidence is judged against.

    ``observed`` is a measured heat or a COP sensor's reading. A measured
    COP carries the lift of the supply the machine
    ran at, so it is judged at that supply: the one COP law at a known water
    temperature, which :meth:`~.thermal_model.ThermalModel.compute_cop_dhw`
    is. The scale then learns what is left once lift is accounted for, and no
    longer walks with the weather on a direct plant (``flow_lift``). Without
    a measured COP, or without a fresh supply, the plan's own price, as
    before: the commanded inference already carries the lift in the draw
    (``_cop_reference_curve``'s #1067 note).
    """
    if not observed or supply_c is None:
        return float(model.compute_cop(outdoor_c))
    return float(model.compute_cop_dhw(outdoor_c, supply_c))


def dhw_reference_temp(params: Any, tank_c: float, observed: bool, supply_c: float | None) -> float:
    """The water temperature a hot-water interval's evidence is judged at, degC:
    the supply it ran at when observed (as :func:`space_reference_cop`), else the
    outlet the plan priced the charge at (``valve_store.charging_outlet_c``)."""
    if observed and supply_c is not None:
        return supply_c
    return float(charging_outlet_c(tank_c, params.charge_offset_dhw_k, params.pump_max_outlet_c))


def observe_water(
    bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None,
    meter: Any = None, power_kw: float | None = None, cooling: bool = False,
) -> None:
    """Fold this cycle's supply temperature, heat output, house-circuit heat and COP reading into the flow-bias holder.

    ``running`` is the compressor's settled class and ``signals`` this cycle's
    ``pump_signals`` read, whose duty :func:`metered_run` reads; ``cooling`` the
    pump's cooling mode, which :func:`read_house_heat_kw` refuses. On a heat
    counter's ``meter`` the COP reading is weighed into the open span by the
    cycle's electricity (``HeatEnergyMeter.cycle_elec_kwh`` of ``power_kw``,
    the power entity's reading); never the commanded kW, the inference a
    COP sensor replaces.
    """
    temps = read_water_temps(reader)
    duty = None if signals is None else observed_duty(signals.mode.key, signals.mode_live, signals.duty)
    run = metered_run(running, duty, probe_install(config).heat_sees_dhw)
    bias.observe_temps(
        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run),
        house_heat_kw=read_house_heat_kw(reader, config, cooling), returned=temps[1],
    )
    counter = meter is not None and meter.counter
    bias.observe_cop(read_cop(reader, config), meter.cycle_elec_kwh(power_kw) if counter else None,
                     counter and meter.span_turned)
