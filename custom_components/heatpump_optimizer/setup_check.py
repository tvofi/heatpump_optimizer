"""Does what is entered fit what was measured? One judgement per rule; it tells the user and changes nothing."""
from __future__ import annotations

import hashlib
from collections.abc import Callable, Collection, Iterator, Mapping
from dataclasses import dataclass, replace
from typing import Any

import numpy as np

from . import const
from .draw_range import AGREE_TOLERANCE, COP_HEAT_METERED, COP_NO_ELECTRIC, COP_SENSOR
from .fabric_learning import HOUSE_LOSS_ALPHA, HOUSE_LOSS_MAX_STEP
from .slab_seed import SLAB_SEED_MAX_ABOVE_ROOM_K

FITS, QUESTION, UNCHECKED = "fits", "question", "unchecked"
SAMPLE_H = 0.25                 # the plan's own step
MIN_HOURS = 5.0                 # hours of evidence a median needs
MIN_RUNS = 4                    # hot-water runs a response needs
ANSWER_K = 5.0                  # a sensor in the pump's circuit moves this much when hot water starts
SENSORS_DIFFER_K = 1.0          # two right sensors of +-0.5 K in one water; less than this is no difference and no answer
HOT_TANK_K = 10.0               # tank this much above the loop before a run: the run must show
TANK_BELOW_MIN_K = 15.0         # hot water never held this far under the user's own minimum

#: Every temperature slot: the role the rules know it by, or why no rule reads it
#: (a phrase of ``selector.setup_check_reason``).
ROLES: Mapping[str, str] = {
    const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "pump_supply",
    const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "pump_return",
    const.CONF_HOUSE_SUPPLY_TEMP_ENTITY: "house_supply",
    const.CONF_HOUSE_RETURN_TEMP_ENTITY: "house_return",
    const.CONF_FLOOR_RETURN_TEMP_ENTITY: "loop_return",
    const.CONF_BUFFER_TANK_TEMP_ENTITY: "buffer",
    const.CONF_DHW_TEMP_ENTITY: "hot_water",
    const.CONF_INDOOR_TEMP_ENTITY: "indoor",
    const.CONF_OUTDOOR_TEMP_ENTITY: "outdoor",
}
NOT_JUDGED: Mapping[str, str] = {
    const.CONF_LOWER_FLOOR_TEMP_ENTITY: "any_room",
    const.CONF_ROOM_TEMPERATURE_ENTITIES: "any_room",
    const.CONF_ZONE_GROUPS: "any_room",
    const.CONF_VALVE_OUTLET_TEMP_ENTITY: "blended_water",
    const.CONF_WOOD_TANK_TOP_ENTITY: "fire_heated",
    const.CONF_WOOD_TANK_BOTTOM_ENTITY: "fire_heated",
    const.CONF_DHW_INLET_ENTITY: "mains_water",
    const.CONF_BUFFER_ROOM_TEMP_ENTITY: "plant_room_air",
    const.CONF_MIXING_VALVE_TARGET_ENTITY: "set_point",
    const.CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY: "set_point",
    const.CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: "set_point",
    const.CONF_EXTERNAL_HEAT_ENTITY: "fire_not_recorded",
    const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "fire_not_recorded",
    const.CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "fire_not_recorded",
}


@dataclass(frozen=True)
class Evidence:
    """History on the plan's grid, NaN where unread, newest last; and what is entered."""

    c: Mapping[str, np.ndarray]                      # role -> degrees, for every role with a sensor
    entity: Mapping[str, str]                        # role, or power/duty/mode/heaters -> entity id
    kw: np.ndarray | None = None                     # compressor meter
    hot_water: np.ndarray | None = None              # 1 in a hot-water run, 0 outside, NaN where its word is not known; None: not read
    cooling: np.ndarray | None = None                # 1 cooling, 0 heating, NaN where mode and duty do not say; None: neither is read
    heater: np.ndarray | None = None                 # an electric heater with a signal was on
    heater_unseen: bool = True                       # a heater slot has no signal
    heater_metered: bool | None = None               # the user's answer for a heater without a signal
    dhw: bool = False                                # hot water is enabled
    apart_supply: bool = False                       # process_plant.waters_apart: the house's supply is other water than the pump's
    apart_return: bool = False                       # the same for what comes back
    one_circuit: bool = True                         # the house pair and the loop return are one circuit: no circuit runs beside the valve
    one_tank: bool = False                           # rooms and hot water share one tank
    tank_kept: np.ndarray | None = None              # hot water was asked for: by the schedule, not away, not switched off; None: not known
    set_point: np.ndarray | None = None              # the hot-water set-point the pump was given; None: not read
    max_outlet_c: float | None = None                # the entered highest water temperature; None: empty
    tank_new: bool = False                           # the entry changed within the history, so fewer hours count
    schedule: str = ""                               # the hot-water schedule as entered
    loss_scale: float | None = None                  # the learned correction of the heat loss, once it has settled
    loss_answered: bool = False                      # the entered heat loss is the one the building answers give
    answers: str = ""                                # those answers
    loop_tempered: bool = True                       # the loop is fed by a valve or straight from the pump, never with unblended tank water
    floor_loop: bool = False                         # the loop with the return sensor is floor heating
    on_kw: float = 0.2                               # thermal_model.on_threshold_kw: above it the pump runs
    max_kw: float = 0.0
    hot_water_min_c: float | None = None
    stop_devices: tuple[StopDevice, ...] = ()


@dataclass(frozen=True)
class StopDevice:
    """One commanded device's stop-safety facts for :func:`home_assistant_stops`."""

    key: str
    entity_id: str
    kind: str  # "switch", "lent", "circulation", "last", "disinfection"
    minutes: float | None = None
    came_min: float | None = None
    came_date: str = ""
    held_past: bool = False
    not_back: bool = False
    other_twice: bool = False
    other_min: float | None = None
    repeat_failed: bool = False
    lend_ok: bool | None = None
    heats_rooms: bool = True


@dataclass(frozen=True)
class Verdict:
    """``roles[0]`` is the sensor asked about; ``key`` changes with the entries the verdict was judged on."""

    rule: str
    roles: tuple[str, ...]
    state: str
    why: str = ""
    value: float | None = None
    key: str = ""
    note: str = ""


def _latest(values: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """The newest hours of evidence: a sensor given a new job is judged on the new job."""
    return values[mask & np.isfinite(values)][-int(4 * MIN_HOURS / SAMPLE_H):]


def _running(e: Evidence) -> np.ndarray | None:
    return None if e.kw is None else np.nan_to_num(e.kw) > e.on_kw


def _heating(e: Evidence, on: np.ndarray) -> np.ndarray | None:
    """The running hours in which the pump heats: as its mode or duty says, else its water is warmer than the air on both sides."""
    said = np.full(len(on), np.nan) if e.cooling is None else e.cooling
    for a, b in (("pump_supply", "pump_return"), ("house_supply", "house_return"), ("house_supply", "loop_return")):
        if a in e.c and b in e.c and "indoor" in e.c:
            air = np.fmax(e.c["indoor"], e.c.get("outdoor", e.c["indoor"]))
            return np.asarray(on & ((said == 0) | (np.isnan(said) & ((e.c[a] + e.c[b]) / 2 > air))), dtype=bool)
    return None if np.isnan(said).all() else on & (said == 0)


def _median(e: Evidence, rule: str, roles: tuple[str, ...], values: np.ndarray, mask: np.ndarray, wrong: Callable[[float], bool]) -> Verdict:
    kept = _latest(values, mask)
    if len(kept) * SAMPLE_H < MIN_HOURS:
        return Verdict(rule, roles, UNCHECKED, "too_few_hours")
    mid = float(np.median(kept))
    return Verdict(rule, roles, QUESTION if wrong(mid) else FITS, value=mid)


def same_sensor(e: Evidence) -> Iterator[Verdict]:
    """One sensor cannot read two waters."""
    pairs = (
        ("loop_return", "pump_return", e.apart_return), ("house_return", "pump_return", e.apart_return), ("house_supply", "pump_supply", e.apart_supply),
        ("buffer", "hot_water", not e.one_tank), ("indoor", "outdoor", True))
    for a, b, apart in pairs:
        if a in e.entity and b in e.entity:
            if e.entity[a] != e.entity[b]:
                yield Verdict("same_sensor", (a, b), FITS)
            else:
                yield Verdict("same_sensor", (a, b), QUESTION if apart else UNCHECKED, "" if apart else "may_be_one_water")


def order(e: Evidence) -> Iterator[Verdict]:
    """The side heat comes from is the warmer one while the pump heats."""
    on = _running(e)
    heats = None if on is None else _heating(e, on)
    for warm, cool in (("pump_supply", "pump_return"), ("house_supply", "house_return"), ("house_supply", "loop_return"), ("indoor", "outdoor")):
        if warm not in e.c or cool not in e.c:
            continue
        roles = (warm, cool)
        if warm == "house_supply" and not e.one_circuit:
            yield Verdict("order", roles, UNCHECKED, "two_circuits")
        elif on is None:
            yield Verdict("order", roles, UNCHECKED, "no_power_sensor")
        elif heats is None:
            yield Verdict("order", roles, UNCHECKED, "cooling_not_known")
        elif warm != "pump_supply" and e.dhw and e.hot_water is None:
            yield Verdict("order", roles, UNCHECKED, "duty_not_known")
        else:
            mask = heats if warm == "pump_supply" or e.hot_water is None else heats & (e.hot_water == 0)
            yield _median(e, "order", roles, e.c[warm] - e.c[cool], mask, lambda m: m < -SENSORS_DIFFER_K)


#: How a hot-water run shows on each sensor: the pump's own water and the tank follow it, a loop or store behind a tank or valve does not.
_FOLLOWS: Mapping[str, bool] = {
    "pump_supply": True, "pump_return": True, "hot_water": True,
    "house_supply": False, "house_return": False, "loop_return": False, "buffer": False,
}


def _moves(e: Evidence, role: str, hot_water: np.ndarray) -> list[float]:
    """How far the sensor rose in each hot-water run that was read whole and had something to show."""
    x, moved = e.c[role], []
    for i in np.flatnonzero((hot_water[1:] == 1) & (hot_water[:-1] == 0)) + 1:
        before, during = x[max(0, i - 2):i], x[i:i + 4][hot_water[i:i + 4] == 1]
        if len(before) < 2 or len(during) < 2 or not np.isfinite([*before, *during]).all():
            continue
        if role.startswith("pump") and not e.c["hot_water"][i - 1] - before[-1] >= HOT_TANK_K:
            continue                                 # nothing to see: the tank is no warmer
        moved.append(float(during.max() - before[-1]))
    return moved


def _run_untold(e: Evidence, role: str) -> str:
    """Why a hot-water run says nothing of this sensor; empty when it does."""
    if e.hot_water is None:
        return "duty_not_known"
    if not _FOLLOWS[role] and not (e.apart_supply if role == "house_supply" else e.apart_return):
        return "may_be_one_water"
    return "no_tank_sensor" if role.startswith("pump") and "hot_water" not in e.c else ""


def hot_water_answer(e: Evidence) -> Iterator[Verdict]:
    """A hot-water run is a test signal: each sensor answers it as its place in the pipes does (:data:`_FOLLOWS`)."""
    for role in _FOLLOWS if e.dhw else ():
        if role not in e.c or (role == "buffer" and e.one_tank):
            continue
        name, why = ("hot_water_answer", (role,)), _run_untold(e, role)
        moved = [] if why or e.hot_water is None else _moves(e, role, e.hot_water)
        if why or len(moved) < MIN_RUNS:
            yield Verdict(*name, UNCHECKED, why or "too_few_runs")
            continue
        mid = float(np.median(moved[-3 * MIN_RUNS:]))
        if role == "hot_water":
            wrong = mid <= 0.0
        else:
            wrong = mid < SENSORS_DIFFER_K if _FOLLOWS[role] else mid > ANSWER_K
        yield Verdict(*name, QUESTION if wrong else FITS, value=mid)


def same_water(e: Evidence) -> Iterator[Verdict]:
    """A second sensor in the pump's own water keeps its temperature the whole run; a loop behind a tank or valve parts from it."""
    if "loop_return" in e.c and "pump_return" in e.c and e.entity["loop_return"] != e.entity["pump_return"]:
        on, roles = _running(e), ("loop_return", "pump_return")
        heats = None if on is None else _heating(e, on)
        if not e.one_circuit:
            # The lower circuit drinks tank water beside the valve, and may send it back as warm as the pump gets it.
            yield Verdict("same_water", roles, UNCHECKED, "two_circuits")
        elif not e.apart_return:
            yield Verdict("same_water", roles, UNCHECKED, "may_be_one_water")
        elif heats is None:
            yield Verdict("same_water", roles, UNCHECKED, "no_power_sensor" if on is None else "cooling_not_known")
        else:
            apart = _latest(np.abs(e.c["loop_return"] - e.c["pump_return"]), heats)
            if len(apart) * SAMPLE_H < MIN_HOURS:
                yield Verdict("same_water", roles, UNCHECKED, "too_few_hours")
            else:
                most = float(np.percentile(apart, 90))
                yield Verdict("same_water", roles, QUESTION if most <= SENSORS_DIFFER_K else FITS, value=most)


def _stops(e: Evidence, hot_water: np.ndarray, asked: np.ndarray) -> tuple[list[float], list[float]]:
    """For each hot-water run read whole: how far under the set-point, still standing after it, the tank ended, and the hottest water the pump made."""
    short, top = [], []
    for start in np.flatnonzero((hot_water[1:] == 1) & (hot_water[:-1] == 0)) + 1:
        end = start + int(np.argmin(np.append(hot_water[start:] == 1, False)))
        if end >= len(hot_water) or hot_water[end] != 0:
            continue                                 # still under way, or duty went unknown
        tank, supply = e.c["hot_water"][start:end + 1], e.c["pump_supply"][start:end]
        if np.isfinite([*tank, *supply, asked[end]]).all():
            short.append(float(asked[end] - tank.max()))
            top.append(float(supply.max()))
    return short[-3 * MIN_RUNS:], top[-3 * MIN_RUNS:]


def outlet_limit(e: Evidence) -> Iterator[Verdict]:
    """Hot-water runs that end under a set-point still standing, each at the same water temperature: the pump makes no hotter water."""
    if not (e.dhw and "hot_water" in e.c and "pump_supply" in e.c):
        return
    name = ("outlet_limit", ("pump_supply", "hot_water"))
    if e.hot_water is None or e.set_point is None:
        yield Verdict(*name, UNCHECKED, "duty_not_known" if e.hot_water is None else "no_set_point")
        return
    short, top = _stops(e, e.hot_water, e.set_point)
    if len(short) < MIN_RUNS:
        yield Verdict(*name, UNCHECKED, "too_few_runs")
        return
    # The grid can miss a run's last minutes, never overstate them: the highest is the one to offer.
    reached = max(top)
    stops = np.median(short) > SENSORS_DIFFER_K and sum(t >= reached - SENSORS_DIFFER_K for t in top) >= MIN_RUNS
    known = e.max_outlet_c is not None and e.max_outlet_c <= reached + SENSORS_DIFFER_K
    yield Verdict(*name, QUESTION if stops and not known else FITS, value=reached)


def loop_level(e: Evidence) -> Iterator[Verdict]:
    """A floor loop fed with water made for it is never this far over its room."""
    if "loop_return" in e.c and "indoor" in e.c:
        roles, over = ("loop_return", "indoor"), e.c["loop_return"] - e.c["indoor"]
        if not e.floor_loop:
            yield Verdict("loop_level", roles, UNCHECKED, "no_floor_loop")
        elif not e.loop_tempered:
            yield Verdict("loop_level", roles, UNCHECKED, "unblended_tank_water")
        elif e.dhw and e.hot_water is None and not e.apart_return:
            yield Verdict("loop_level", roles, UNCHECKED, "duty_not_known")
        else:
            calm = np.ones(len(over), bool) if e.hot_water is None else e.hot_water == 0
            yield _median(e, "loop_level", roles, over, calm, lambda m: m > SLAB_SEED_MAX_ABOVE_ROOM_K)


def tank_level(e: Evidence) -> Iterator[Verdict]:
    """In the hours the schedule asks for hot water, the tank is never this far under the user's own minimum."""
    if "hot_water" in e.c and e.hot_water_min_c is not None:
        if e.tank_kept is None:
            yield Verdict("tank_level", ("hot_water",), UNCHECKED, "not_known_when_asked")
        else:
            verdict = _median(e, "tank_level", ("hot_water",), e.c["hot_water"] - e.hot_water_min_c, e.tank_kept, lambda m: m < -TANK_BELOW_MIN_K)
            # A thermostat change is an entry change: the page says that the count began anew.
            yield replace(verdict, why="too_few_hours_since_change") if e.tank_new and verdict.state == UNCHECKED else verdict


def power(e: Evidence) -> Iterator[Verdict]:
    """The compressor's draw against the entered highest power."""
    on, name = _running(e), ("power", ("power",))
    if on is None or e.kw is None:
        yield Verdict(*name, UNCHECKED, "no_power_sensor")
    elif e.heater_unseen and e.heater_metered is not False:
        yield Verdict(*name, UNCHECKED, "ask_heater" if e.heater_metered is None else "heater_on_meter")
    else:
        drawn = _latest(e.kw, on if e.heater is None else on & ~e.heater)
        if len(drawn) * SAMPLE_H < MIN_HOURS:
            yield Verdict(*name, UNCHECKED, "too_few_hours")
        else:
            top = float(np.percentile(drawn, 99))
            yield Verdict(*name, QUESTION if top > (1 + AGREE_TOLERANCE) * e.max_kw else FITS, value=top)


def building(e: Evidence) -> Iterator[Verdict]:
    """The learned heat loss against the building answers: at the end of the learner's own range no house fits them.

    Sensor noise lifts the learned value off that end again. Within the change the learner itself takes for the same
    heat loss (``HOUSE_LOSS_MAX_STEP``) nothing new is known: a raised question stays, and none is raised.
    """
    name = ("building", ("heat_loss",))
    if not e.loss_answered:
        yield Verdict(*name, UNCHECKED, "heat_loss_typed")
    elif e.loss_scale is None:
        yield Verdict(*name, UNCHECKED, "still_learning")
    else:
        low, high = const.HOUSE_HEAT_LOSS_SCALE_MIN, const.HOUSE_HEAT_LOSS_SCALE_MAX
        if not low < e.loss_scale < high:
            yield Verdict(*name, QUESTION, value=e.loss_scale)
        elif low * (1 + HOUSE_LOSS_MAX_STEP) < e.loss_scale < high * (1 - HOUSE_LOSS_MAX_STEP):
            yield Verdict(*name, FITS, value=e.loss_scale)
        else:
            yield Verdict(*name, UNCHECKED, "near_the_end", value=e.loss_scale)


def _stop_switch_verdict(d: StopDevice, *, circ_controlled: bool) -> Verdict:
    roles = (d.key,)
    if circ_controlled:
        return Verdict("home_assistant_stops", roles, UNCHECKED, "stop_circulation_blocks")
    if d.minutes is None:
        return Verdict("home_assistant_stops", roles, UNCHECKED, "stop_no_timer")
    if d.not_back:
        return Verdict("home_assistant_stops", roles, QUESTION, "stop_did_not_return", value=d.minutes)
    if d.other_twice:
        return Verdict("home_assistant_stops", roles, QUESTION, "stop_wrong_time", value=d.other_min)
    if d.repeat_failed:
        return Verdict("home_assistant_stops", roles, QUESTION, "stop_came_despite_repeat", value=d.minutes)
    if d.came_min is not None and d.held_past:
        return Verdict("home_assistant_stops", roles, FITS, "stop_came_on", value=d.came_min, note=d.came_date)
    return Verdict("home_assistant_stops", roles, UNCHECKED, "stop_not_seen_yet")


def home_assistant_stops(e: Evidence) -> Iterator[Verdict]:
    """One line per device this configuration commands: what stands when Home Assistant stops."""
    circ_controlled = any(d.kind == "circulation" for d in e.stop_devices)
    for d in e.stop_devices:
        roles = (d.key,)
        if d.kind == "switch":
            yield _stop_switch_verdict(d, circ_controlled=circ_controlled)
        elif d.kind == "lent":
            if d.minutes is None:
                yield Verdict("home_assistant_stops", roles, UNCHECKED, "stop_orderly_leaves")
            elif d.lend_ok is True and d.heats_rooms:
                yield Verdict("home_assistant_stops", roles, UNCHECKED, "stop_lent_before_off")
            else:
                yield Verdict("home_assistant_stops", roles, UNCHECKED, "stop_not_covered_dhw")
        elif d.kind == "circulation":
            yield Verdict("home_assistant_stops", roles, UNCHECKED, "stop_circulation_not_covered")
        elif d.kind == "disinfection":
            yield Verdict("home_assistant_stops", roles, UNCHECKED, "stop_disinfection_stays_on")
        else:
            yield Verdict("home_assistant_stops", roles, UNCHECKED, "stop_keeps_last_value")


_DUTY = ("power", "duty", "mode")
#: Each rule with the entries it reads beside the sensors it names; a test holds the list complete.
RULES: Mapping[Callable[[Evidence], Iterator[Verdict]], tuple[tuple[str, ...], Callable[[Evidence], tuple[Any, ...]]]] = {
    same_sensor: ((), lambda e: (e.apart_supply, e.apart_return, e.one_tank)),
    order: ((*_DUTY, "pump_supply", "pump_return", "house_supply", "house_return", "loop_return", "indoor", "outdoor"), lambda e: (e.dhw, e.on_kw, e.one_circuit)),
    hot_water_answer: ((*_DUTY, "hot_water"), lambda e: (e.dhw, e.apart_supply, e.apart_return, e.one_tank)),
    same_water: ((*_DUTY, "pump_supply", "house_supply", "house_return", "indoor", "outdoor"), lambda e: (e.apart_return, e.on_kw, e.one_circuit)),
    outlet_limit: (("duty", "mode", "set_point"), lambda e: (e.dhw, e.max_outlet_c)),
    loop_level: (_DUTY, lambda e: (e.floor_loop, e.loop_tempered, e.dhw, e.apart_return)),
    tank_level: ((), lambda e: (e.hot_water_min_c, e.schedule)),
    building: ((), lambda e: (e.loss_answered, e.answers)),
    power: (("power", "space_heater", "tank_heater"), lambda e: (e.heater_unseen, e.heater_metered, e.on_kw, e.max_kw)),
    home_assistant_stops: ((), lambda e: (e.stop_devices,)),
}


def _key(e: Evidence, v: Verdict, roles: tuple[str, ...], entered: Callable[[Evidence], tuple[Any, ...]]) -> str:
    read = [e.entity.get(role) for role in (*v.roles, *roles)], entered(e)
    return f"{v.rule}_{'_'.join(v.roles)}_{hashlib.sha256(repr(read).encode()).hexdigest()[:8]}"


def review(evidence: Evidence) -> tuple[Verdict, ...]:
    """Every rule's verdict, the page's and the repairs' one source."""
    return tuple(replace(v, key=_key(evidence, v, *reads)) for rule, reads in RULES.items() for v in rule(evidence))


def speak(raised: Collection[str], verdicts: Collection[Verdict]) -> tuple[tuple[Verdict, ...], frozenset[str]]:
    """The questions to raise, one per sensor, and the raised keys to clear.

    A raised question stays only while it is asked, or cannot be judged on the same entries. Its key
    names them, so a changed or emptied entry clears it.
    """
    states = {v.key: v for v in verdicts}
    kept = {key for key in raised if key in states and states[key].state == UNCHECKED}
    asked, ask = {states[key].roles[0] for key in kept}, []
    for v in verdicts:
        if v.state == QUESTION and v.roles[0] not in asked:
            asked.add(v.roles[0])
            ask.append(v)
    return tuple(ask), frozenset(raised) - kept - {v.key for v in ask}


#: The answers a rule's question may be about beside the sensors it names, so the page can lead to them.
_ANSWERS: Mapping[str, tuple[str, ...]] = {
    "tank_level": (const.CONF_DHW_MIN_TEMP,),
    "outlet_limit": (const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP,),
    "power": (const.CONF_HEAT_PUMP_MAX_POWER,),
    "home_assistant_stops": (const.CONF_HEAT_PUMP_SWITCH_ENTITY, const.CONF_HEAT_PUMP_SWITCH_RETURN_MINUTES),
}
_UNITS: Mapping[str, str] = {"building": "×", "power": " kW", "home_assistant_stops": " min"}


def settings_asked(verdicts: Collection[Verdict]) -> tuple[str, ...]:
    """The settings a question is about, in the verdicts' order."""
    slot = {role: key for key, role in ROLES.items()}
    return tuple(dict.fromkeys(
        key for v in verdicts if v.state == QUESTION
        for key in (*(slot[role] for role in v.roles if role in slot), *_ANSWERS.get(v.rule, ()))))


def measured(verdict: Verdict) -> str:
    """The figure a verdict was judged on, with its unit."""
    if verdict.value is None:
        return "-"
    digits = 0 if verdict.rule == "home_assistant_stops" else 2 if verdict.rule == "building" else 1
    return f"{round(verdict.value, digits) + 0.0:.{digits}f}{_UNITS.get(verdict.rule, ' °C')}"


def sensors_note(evidence: Evidence, verdict: Verdict) -> str:
    """The sensors a verdict names."""
    return ", ".join(evidence.entity[role] for role in verdict.roles if role in evidence.entity)


def lines(evidence: Evidence, verdicts: Collection[Verdict], state: str, rules: Mapping[str, str], reasons: Mapping[str, str]) -> list[str]:
    """The page's rows for one state: rule, sensors, figure, and why it waits. ``rules`` and ``reasons`` are the user's words."""
    out = []
    for v in verdicts:
        if v.state == state:
            named = sensors_note(evidence, v)
            notes = [note for note in (measured(v) if v.value is not None else "", v.note, reasons.get(v.why, v.why)) if note]
            out.append(f"- {rules.get(v.rule, v.rule)}{f' ({named})' if named else ''}{': ' if notes else ''}{'; '.join(notes)}")
    return out


# --- Part 2: suggested figures from sensor data -------------------------------

#: Samples needed for ~98.2% of the fabric EWMA walk (4 / HOUSE_LOSS_ALPHA).
MIN_LOSS_SAMPLES = round(4 / HOUSE_LOSS_ALPHA)
#: (step, low, high, unit) for the four settings Part 2 may offer; matches config_flow._OPTION_FIELDS.
SUGGESTED_SPECS: Mapping[str, tuple[float, float, float, str]] = {
    const.CONF_HEAT_PUMP_MAX_POWER: (0.5, 1.0, 20.0, "kW"),
    const.CONF_HEAT_PUMP_MIN_POWER: (0.5, 0.0, 10.0, "kW"),
    const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: (1.0, 40.0, 85.0, "°C"),
    const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: (0.01, 0.01, 1.0, "kW/°C"),
}


@dataclass(frozen=True)
class LiveFigures:
    """Live learner figures and install facts the suggestions read (no coordinator import)."""

    learned_max_kw: float | None = None
    learned_min_kw: float | None = None
    min_reason: str = ""
    house_heat_loss_effective: float | None = None
    house_heat_loss_scale: float | None = None
    house_heat_loss_samples: int = 0
    cop_observability: str = ""
    metered_heat_basis: bool = False
    heat_counter: bool = False
    heat_basis_earned: bool = False
    plan_writes_power: bool = False
    single_zone: bool = True


@dataclass(frozen=True)
class Suggestion:
    """One setting's measured figure against what is entered; non-empty ``why_refused`` is status only."""

    key: str
    measured: float
    entered: float | None
    unit: str
    step: float
    source: str
    direction: str
    why_refused: str = ""


def snap(key: str, value: float) -> float:
    """Round ``value`` to the setting's step and clamp it inside its widget bounds."""
    step, low, high, _unit = SUGGESTED_SPECS[key]
    return float(min(high, max(low, round(round(value / step) * step, 6))))


def format_figure(value: float, step: float, unit: str) -> str:
    """Format a setting's figure to the precision of its step."""
    digits = 2 if step < 0.1 else 1 if step < 1.0 else 0
    return f"{round(value, digits) + 0.0:.{digits}f} {unit}"


def _cop_ok(live: LiveFigures) -> bool:
    if live.cop_observability in (COP_HEAT_METERED, COP_SENSOR):
        return True
    return (
        live.cop_observability == COP_NO_ELECTRIC
        and live.metered_heat_basis
        and (not live.heat_counter or live.heat_basis_earned)
    )


def _max_power_suggestions(
    e: Evidence, power_v: Verdict | None, live: LiveFigures, current: Mapping[str, Any],
) -> Iterator[Suggestion]:
    key = const.CONF_HEAT_PUMP_MAX_POWER
    entered = const.finite_float(current.get(key))
    base = entered if (entered is not None and entered > 0) else e.max_kw
    if base <= 0:
        return
    heater_ok = not e.heater_unseen or e.heater_metered is False
    if power_v is not None and power_v.state == QUESTION and power_v.value is not None and heater_ok:
        cand = snap(key, power_v.value)
        if cand > (1 + AGREE_TOLERANCE) * base:
            yield Suggestion(key, cand, entered, "kW", 0.5, "power", "up")
    if live.learned_max_kw is not None:
        low_cand = snap(key, live.learned_max_kw)
        if low_cand < (1 - AGREE_TOLERANCE) * base:
            yield Suggestion(key, low_cand, entered, "kW", 0.5, "learned_max_kw", "down", why_refused="transient_ceiling_cap")


def _min_power_suggestion(live: LiveFigures, current: Mapping[str, Any]) -> Iterator[Suggestion]:
    if live.plan_writes_power or live.learned_min_kw is None:
        return
    key = const.CONF_HEAT_PUMP_MIN_POWER
    entered = const.finite_float(current.get(key))
    base = const.DEFAULT_HEAT_PUMP_MIN_POWER if entered is None else entered
    cand = snap(key, live.learned_min_kw)
    if base >= 0 and cand > (1 + AGREE_TOLERANCE) * base:
        yield Suggestion(key, cand, entered, "kW", 0.5, "learned_min_kw", "up")


def _outlet_suggestion(by_rule: Mapping[str, Verdict], current: Mapping[str, Any]) -> Iterator[Suggestion]:
    outlet_v = by_rule.get("outlet_limit")
    if outlet_v is None or outlet_v.state != QUESTION or outlet_v.value is None:
        return
    key = const.CONF_HEAT_PUMP_MAX_OUTLET_TEMP
    entered = const.finite_float(current.get(key))
    cand = snap(key, outlet_v.value)
    if cand > outlet_v.value + SENSORS_DIFFER_K:
        yield Suggestion(key, cand, entered, "°C", 1.0, "outlet_limit", "down", why_refused="out_of_widget_range")
    elif entered is None or entered - cand >= SENSORS_DIFFER_K:
        yield Suggestion(key, cand, entered, "°C", 1.0, "outlet_limit", "down")


def _loss_suggestion(live: LiveFigures, current: Mapping[str, Any]) -> Iterator[Suggestion]:
    if not live.single_zone or live.house_heat_loss_effective is None or live.house_heat_loss_scale is None:
        return
    key = const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT
    entered = const.finite_float(current.get(key))
    if entered is None or entered <= 0:
        return
    cand = snap(key, live.house_heat_loss_effective)
    if abs(cand - entered) <= AGREE_TOLERANCE * entered:
        return
    low, high = const.HOUSE_HEAT_LOSS_SCALE_MIN, const.HOUSE_HEAT_LOSS_SCALE_MAX
    why = (
        "scale_at_limit" if not low < live.house_heat_loss_scale < high
        else "cop_unmeasured" if not _cop_ok(live)
        else "still_learning" if live.house_heat_loss_samples < MIN_LOSS_SAMPLES
        else ""
    )
    yield Suggestion(key, cand, entered, "kW/°C", 0.01, "house_heat_loss", "up" if cand > entered else "down", why_refused=why)


def suggested_figures(
    evidence: Evidence, verdicts: Collection[Verdict], live_rows: LiveFigures, current: Mapping[str, Any],
) -> tuple[Suggestion, ...]:
    """Click-to-take-over suggestions for the four approved settings, and status-only refusals."""
    by_rule = {v.rule: v for v in verdicts}
    return (
        *_max_power_suggestions(evidence, by_rule.get("power"), live_rows, current),
        *_min_power_suggestion(live_rows, current),
        *_outlet_suggestion(by_rule, current),
        *_loss_suggestion(live_rows, current),
    )
