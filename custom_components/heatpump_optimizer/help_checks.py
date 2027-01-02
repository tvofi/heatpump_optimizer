"""The help page's rows: why is the house cold or dear, or the pump still (ADR-R13-009).

Pure over one evidence tree that ``help_page.gather`` fills, so no Home Assistant
import, no solve and no write. Each row returns parts, and its result is its worst
part. A Fine part names the keys that prove its reading was read (``proof``).
:func:`judge_page` turns it into Cannot tell when one is missing. ``D.x`` must not be None.
``!D.x`` must be True, ``+D.x`` a count above zero or a list with something in it.
What a coordinator holds before its first reading proves nothing. No number here is
a limit: a verdict is the program's own, or a limit the owner set.

Trees: D the payload, H each configured sensor, V the module views, C facts of the
coordinator and settings, R what the program keeps for this page (None: not kept).
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

LOOK, CANNOT, SHOWN, FINE, NOT = "look_here", "cannot_tell", "shown", "fine", "not_in_this_house"
#: A row's result is the first of these among its parts.
ORDER = (LOOK, CANNOT, SHOWN, FINE, NOT)
#: The symptoms the page is read by; ``help_page`` names them from the strings.
SYMPTOMS = tuple("ABCDEFGHIJK")
_PUMP_SENSORS = {"online": "heat_pump_online_entity", "fault": "heat_pump_fault_entity"}
_TEST_PHASES = ("armed", "settling", "step", "relax")
_SOLVING = ("auto", "economy")
_SHOWER_C = 40.0
#: A plan this far under its lowest is said to be under it, K.
_UNDER_K = 0.05


class Part(NamedTuple):
    result: str
    code: str
    proof: tuple[str, ...]
    where: Any  # an entity id or the pump's own words: for an administrator only
    values: dict[str, Any]


class Evidence:
    """The evidence tree, read by dotted path; a missing step reads as None."""

    def __init__(self, tree: Mapping[str, Any], symptom: str = "A") -> None:
        self.tree, self.symptom = tree, symptom

    def __call__(self, path: str) -> Any:
        at: Any = self.tree
        for step in path.lstrip("!+").split("."):
            at = at.get(step) if isinstance(at, Mapping) else None
        return at

    def proved(self, path: str) -> bool:
        value = self(path)
        if path[0] == "!":
            return value is True
        return bool(value) if path[0] == "+" else value is not None


Row = Callable[[Evidence], "list[Part]"]


def part(result: str, code: str, proof: tuple[str, ...] = (), where: Any = None, **values: Any) -> Part:
    assert (result == FINE) == bool(proof), code
    shortened = {k: round(v, 2) if isinstance(v, float) else v for k, v in values.items()}
    return Part(result, code, tuple(proof), where, shortened)


def one(result: str, code: str, proof: tuple[str, ...] = (), **values: Any) -> list[Part]:
    return [part(result, code, proof, **values)]


def _old(ev: Evidence) -> Part:
    """While updates fail: not known since the last cycle that published."""
    return part(CANNOT, "old", read=ev("C.read_at"))


def _no_tank(ev: Evidence) -> list[Part] | None:
    return None if ev("D.dhw_enabled") else one(NOT, "no_tank")


def _usable(ev: Evidence) -> list[str]:
    return [name for name, how in (ev("C.paths") or {}).items() if how == "commanded"]


#: Ways to the device that do not command the pump itself.
_BESIDE_THE_PUMP = ("circulation", "mixing_valve", "disinfection")


def run_pump(ev: Evidence) -> list[Part]:
    if ev("D.mode") == "off":
        return one(LOOK, "off")
    if ev("C.update_failed"):
        return one(LOOK, "update_failed", read=ev("C.read_at"))
    if ev("C.paths") is None:
        return one(CANNOT, "settings")
    pump = [name for name in _usable(ev) if name not in _BESIDE_THE_PUMP]
    return _commanding(ev, pump) if pump else _plans_only(ev)


def _plans_only(ev: Evidence) -> list[Part]:
    watched = [name for name, how in ev("C.paths").items() if how == "watched"]
    if not (watched or _usable(ev)):
        return one(LOOK, "plans_only_bare")
    return one(LOOK, "plans_only", watched=watched or ["none"], others=_usable(ev) or ["none"])


def _commanding(ev: Evidence, pump: list[str]) -> list[Part]:
    solving = ev("D.mode") in _SOLVING
    if solving and ev("D.plan_stale"):
        return one(LOOK, "stale")
    out = [part(CANNOT, "path_silent", where=ev(f"C.dead.{n}"), path=n) for n in pump if ev(f"C.answers.{n}") is False]
    out += [part(SHOWN, "path_unread", path=n) for n in pump if ev(f"C.answers.{n}") is None]
    # before this start's first command nothing has been sent, and a solving mode sends a plan
    proof = ("!C.commanded", "D.plan_age_minutes") if solving else ("!C.commanded",)
    return out + [part(FINE, "commands", (f"!C.answers.{n}", *proof), path=n) for n in pump if ev(f"C.answers.{n}")]


def plan(ev: Evidence) -> list[Part]:
    if ev("C.update_failed"):
        return one(LOOK, "update_failed", read=ev("C.read_at"))
    if ev("D.mode") not in _SOLVING:
        return one(NOT, "mode", mode=ev("D.mode"))
    status, age = ev("D.optimization_status") or "not_run", ev("D.plan_age_minutes")
    if status.startswith("failed") or ev("C.failures"):
        return one(LOOK, "failed", n=ev("C.failures"))
    if age is None or status == "not_run":
        return one(CANNOT, "none", since=ev("R.since"))
    if ev("D.plan_stale"):
        return one(LOOK, "stale", age=age)
    if ev("D.plan_shortened"):
        return one(LOOK, "short")
    if status == "optimal":
        return one(FINE, "made", ("D.plan_age_minutes",), age=age)
    return one(SHOWN, "rough", age=age)


def _linked(ev: Evidence, name: str) -> list[Part] | None:
    """A source asked over the network that did not answer last time, or has not been asked; None where it answered.

    The record of its last answer is the proof, never the values it left behind.
    """
    link = ev(f"R.links.{name}")
    if not link:
        return one(CANNOT, "no_record")
    if link["fails"]:
        code = f"{name}_failed" if link["last"] is None else f"{name}_failing"
        return one(LOOK, code, n=link["fails"], at=link["since"], error=link["error"])
    return None if link["last"] else one(CANNOT, "no_record")


def price_row(ev: Evidence) -> list[Part]:
    if silent := _linked(ev, "price"):
        return silent
    if ev("C.update_failed"):  # how many prices are known comes with the update
        return [_old(ev)]
    if not ev("D.price_known_steps"):
        return one(LOOK, "none")
    return one(FINE, "known", ("R.links.price.last", "D.price_known_steps"),
               hours=ev("D.price_known_steps") / 4, at=ev("R.links.price.last"))


def forecast(ev: Evidence) -> list[Part]:
    out = _linked(ev, "weather") or one(
        FINE, "reaches", ("R.links.weather.last", "+D.weather_forecast_available"),
        hours=ev("D.weather_forecast_available"), at=ev("R.links.weather.last"))
    if ev("D.solar_source") != "open_meteo":
        return out
    return out + (_linked(ev, "sun") or one(FINE, "sun", ("R.links.sun.last",), at=ev("R.links.sun.last")))


def _problems(ev: Evidence) -> list[Part]:
    return [
        part(LOOK, "problem" if p["age_minutes"] is not None else "problem_now",
             where=p["entity_id"], role=p["input"], problem=p["problem"], age=p["age_minutes"])
        for p in ev("D.input_problems") or []
    ]


def _room_number(ev: Evidence, entity: str) -> int:
    """The thermometer's place in the configured list, so a dead one does not renumber the rest."""
    order = ev("C.room_order") or []
    return order.index(entity) + 1 if entity in order else len(order) + 1


def _dead_rooms(ev: Evidence, dropped: str = "D.rooms.dropped") -> list[Part]:
    return [
        part(LOOK, "room_dead", where=entity, n=_room_number(ev, entity), problem=problem)
        for entity, problem in (ev(dropped) or {}).items()
    ]


def _silent(ev: Evidence, readings: Mapping[str, Any]) -> list[Part]:
    """Configured sensors that do not answer and are on no problem list."""
    named = {p[key] for p in ev("D.input_problems") or [] for key in ("input", "entity_id")}
    out = [part(SHOWN, "quiet", role=role) for role, r in readings.items() if not r["ok"] and r["quiet"]]
    return out + [
        part(CANNOT, "no_answer", role=role)
        for role, r in readings.items()
        if not r["ok"] and not r["quiet"] and not {role, r.get("entity")} & named
    ]


def _beside(ev: Evidence, readings: Mapping[str, Any]) -> tuple[int, list[Part]]:
    """The room and zone group thermometers that read, beside the configured sensors, and the groups' that do not."""
    groups = ev("C.groups") or []
    live = {*((ev("D.rooms") or {}).get("per_room") or {}), *(g["sensor"] for g in groups if g["c"] is not None)}
    dead = [part(CANNOT, "group_silent", where=g["sensor"], n=g["n"]) for g in groups if g["c"] is None]
    return len(live - {r.get("entity") for r in readings.values()}), dead


def _sensors_now(ev: Evidence) -> list[Part]:
    """While updates fail: what the reads of the failing cycle found, never the payload's problem list."""
    out: list[Part] = []
    if ev("C.health_live"):
        for role, r in (ev("H") or {}).items():
            if r["ok"]:
                continue
            if r["quiet"]:
                out.append(part(SHOWN, "quiet", role=role))
            elif r.get("problem"):
                out.append(part(LOOK, "problem_now", where=r.get("entity"), role=role, problem=r["problem"]))
            else:
                out.append(part(CANNOT, "no_answer", role=role))
        out += _dead_rooms(ev, "C.rooms_dead")
    return [*out, *_beside(ev, {})[1], _old(ev)]  # a group thermometer is read when asked


def sensor_row(ev: Evidence) -> list[Part]:
    if ev("C.update_failed"):
        return _sensors_now(ev)
    if ev("D.input_health") in (None, "unknown"):
        return one(CANNOT, "unread")
    readings = {role: r for role, r in (ev("H") or {}).items() if r}
    if not readings and ev("C.health_read") is False:  # after a reload, before the first read
        return one(CANNOT, "unread")
    bad, ok = _problems(ev) + _dead_rooms(ev), [role for role, r in readings.items() if r["ok"]]
    more, dead = _beside(ev, readings)
    out = bad + _silent(ev, readings) + dead
    if ok and not bad:
        out.append(part(FINE, "seen", tuple(f"!H.{role}.ok" for role in ok), n=len(ok) + more))
    return out or one(NOT, "none")


def why_heat(ev: Evidence) -> list[Part]:
    if not ev("D.current_action"):
        return one(CANNOT, "no_plan")
    return one(SHOWN, "heat", reason=ev("D.current_action.space_reason"))


def why_water(ev: Evidence) -> list[Part]:
    if absent := _no_tank(ev):
        return absent
    if not ev("D.current_action"):
        return one(CANNOT, "no_plan")
    return one(
        SHOWN, "water", reason=ev("D.current_action.dhw_reason"), hours=ev("D.dhw_next_window_in_hours")
    )


def obeyed(ev: Evidence) -> list[Part]:
    if ev("C.paths") is not None and not _usable(ev):
        return one(NOT, "plans_only")
    duty = ev("V.pump_duty")
    if not duty or duty["duty_mode"] == "off":
        return one(CANNOT, "not_checked")
    if ev("C.update_failed"):  # the steps were judged before it
        return [_old(ev)]
    if duty["retrying"]:
        return one(LOOK, "ignored", slots=duty["retrying"])
    return _judged(ev, [step["verdict"] for step in duty["ledger"]["steps"]])


def _judged(ev: Evidence, steps: list[str]) -> list[Part]:
    """The ledger's closed steps, in the words for what the pump did over them."""
    missed = [v for v in steps if v in ("no-rise", "not-startable") or v.endswith("-instead")]
    start = ev("C.dhw_start")
    if missed:
        code = "missed" if start is not None else "missed_nostart"
        return one(SHOWN, code, n=len(missed), m=len(steps), last=missed[-1], start=start)
    delivered = steps.count("delivered")
    if not delivered:
        blind = "unmeasured" in steps and not ev("C.power_sensor")
        return one(CANNOT, "unmeasured" if blind else "unmeasured_wait")
    if delivered != len(steps):  # held for a fault or frost, cut short or not planned: not seen to obey
        return one(SHOWN, "delivered_part", n=delivered, m=len(steps))
    return one(FINE, "delivered", ("+V.pump_duty.ledger.steps",), n=delivered, m=len(steps))


def _signal(ev: Evidence, name: str, setting: str, judge: Callable[[bool], Part]) -> list[Part]:
    """What one of the pump's own sensors says, by ``judge``; nothing where it is not set up."""
    sensor, value = ev(f"H.{setting}"), ev(f"D.heat_pump_signals.{name}")
    if not sensor:
        return []
    return [part(CANNOT, "silent", sensor=name) if not sensor["ok"] or value is None else judge(value)]


def _pump_signal(ev: Evidence, name: str, bad: bool) -> list[Part]:
    setting = _PUMP_SENSORS[name]

    def judge(value: bool) -> Part:
        if value is bad:
            return part(LOOK, name, where=ev("C.fault_text") if name == "fault" else None)
        return part(FINE, f"{name}_ok", (f"!H.{setting}.ok", f"D.heat_pump_signals.{name}"))

    return _signal(ev, name, setting, judge)


def _pump_mode(ev: Evidence) -> list[Part]:
    if not ev("C.mode_sensor"):
        return []
    signals = ev("D.heat_pump_signals") or {}
    if signals.get("mode_source") != "live":
        return [part(CANNOT, "mode_silent")]
    if signals.get("cooling"):
        return [part(LOOK, "cooling")]
    blocks = {"D": ("dhw_blocked",), "F": ("space_blocked", "dhw_blocked")}.get(ev.symptom, ("space_blocked",))
    for block in blocks:
        if signals.get(block):
            return [part(LOOK, block)]
    for block in ("space_blocked", "dhw_blocked"):  # true, though not what this symptom asks about
        if signals.get(block):
            return [part(SHOWN, block)]
    return [part(FINE, "mode_ok", ("C.mode_live",))]


def pump(ev: Evidence) -> list[Part]:
    out = _pump_signal(ev, "online", False) + _pump_signal(ev, "fault", True) + _pump_mode(ev)
    return out or one(NOT, "no_sensor")


def _frost(ev: Evidence) -> list[Part]:
    frost = ev("V.frost_hold") or {}
    if not (ev("C.switch") and frost.get("enabled")):
        return []
    # The hold keeps the pump ON: the answer to "why does it run", never to "why does it stand still".
    if frost["holding"]:
        code = "frost_no_reading" if frost["reading_c"] is None else "frost"
        return [part(LOOK if ev.symptom in "BEG" else SHOWN, code)]
    if frost["reading_c"] is None:
        return [part(CANNOT, "frost_unread")]
    return [part(FINE, "frost_off", ("V.frost_hold.reading_c",))]


def _power_limit(ev: Evidence) -> list[Part]:
    room = ev("D.power_headroom") or {}
    if ev("D.peak_guard_suppressing"):
        return [part(LOOK, "limit", limit=room.get("limit_kw"))]
    if not room.get("available"):
        return []
    if room["limit_source"].endswith("no peak reference yet"):
        return [part(SHOWN, "no_peak_yet")]
    if room["baseline_source"].startswith(("planned", "heat pump meter only")):
        return [part(CANNOT, "no_meter", limit=room["limit_kw"])]
    return [part(SHOWN, "free", kw=room["headroom_kw"], limit=room["limit_kw"])]


def _quiet_hours(ev: Evidence) -> list[Part]:
    if not ev("C.quiet_set"):
        return []
    return [part(LOOK, "quiet", kind=ev("C.quiet")) if ev("C.quiet") else part(SHOWN, "quiet_not_now")]


def holds(ev: Evidence) -> list[Part]:
    fault = [part(LOOK, "fault")] if (ev("V.fault_hold") or {}).get("holding") else []
    # While updates fail only the fault latch, read by the failing cycle, and the clock's windows are
    # current: a frost hold and an early stop are what was last written, the power figures what was last read.
    if ev("C.update_failed"):
        return [*fault, *_quiet_hours(ev), _old(ev)]
    out = _frost(ev) + fault
    if (ev("V.early_cutoff") or {}).get("cut_this_cycle"):
        out.append(part(LOOK, "warm_enough"))
    out += _quiet_hours(ev) + _power_limit(ev)
    if ev("D.peak_tariff_enabled") and ev("D.billed_peak_kw"):
        out.append(part(SHOWN, "peak", kw=ev("D.billed_peak_kw")))
    return out or one(NOT, "none_set")


def your_choice(ev: Evidence) -> list[Part]:
    """Every part is always there, so a part left out of a report does not show by its absence.

    "Away is off", "idle" and an empty action are what a coordinator starts with, so
    each is proved by a plan having been made with it.
    """
    if not ev("D.current_action"):
        return one(CANNOT, "no_plan")
    action, own = ev("D.current_action"), ev("D.manual_plan")
    test = ev("D.system_identification.phase")
    asking = ev.symptom in "JK"  # there "nothing is set" answers the question, so it is Shown

    def calm(code: str) -> Part:
        proof = () if asking else ("D.plan_age_minutes",)
        return part(SHOWN if asking else FINE, code, proof, since=ev("R.since"))

    asked = [k for k in ("boost_space", "boost_dhw") if action.get(k)]
    asked += [k for k in ("space_reason", "dhw_reason") if action.get(k) == "block"]
    return [
        part(LOOK, "away", where=ev("C.away_kind")) if ev("D.away_active") else calm("no_away"),
        part(LOOK, "own_plan", until=own.get("expires_at")) if own else calm("no_own_plan"),
        part(LOOK, "asked", what=asked) if asked else calm("none_asked"),
        part(LOOK, "test", phase=test) if test in _TEST_PHASES else calm("no_test"),
    ]


def _room_zone(ev: Evidence, key: str, zone: str) -> Part:
    """One floor's own reading against the lowest in force: the house's, or that of the zone group the sensor stands for."""
    if not ev(f"D.reading_ok.{key}"):
        return _rooms_average(ev)
    grouped, celsius = ev("C.zone_groups"), ev(f"D.{key}")
    lowest = ev("C.house_group_floor" if grouped else "C.room_floor")
    if lowest is not None and celsius < lowest:
        return part(LOOK, "below", zone=zone, c=celsius, lo=lowest)
    if grouped:
        return part(SHOWN, "zone_now", zone=zone, c=celsius)
    return part(SHOWN, "now", zone=zone, c=celsius, lo=lowest, wanted=ev("D.comfort_temp_day"))


def _rooms_average(ev: Evidence) -> Part:
    """What stands in for a house sensor that does not read: the rooms' average, or nothing."""
    average, has_sensor = (ev("D.rooms") or {}).get("average"), bool(ev("H.indoor_temp_entity"))
    if average is None:
        return part(CANNOT, "silent" if has_sensor else "no_sensor")
    # the rooms of several groups have no one lowest
    lowest = None if ev("C.zone_groups") else ev("C.room_floor")
    low = lowest is not None and average < lowest
    if has_sensor:
        return part(LOOK if low else SHOWN, "average", c=average, lo=lowest)
    return part(LOOK, "average_low", c=average, lo=lowest) if low else part(SHOWN, "average_only", c=average)


def rooms(ev: Evidence) -> list[Part]:
    """Never Fine: "above your lowest limit" is no comfort to someone who is cold."""
    two = ev("D.two_zone_enabled")
    out = [_room_zone(ev, "upper_floor_temperature", "upper" if two else "house")]
    if two and ev("D.reading_ok.lower_floor_temperature"):
        out.append(_room_zone(ev, "lower_floor_temperature", "lower"))
    floors, groups = ev("C.room_floors") or {}, ev("C.groups") or []
    if ev("C.zone_groups") and not (floors or groups or ev("C.house_group_floor") is not None):
        out.append(part(CANNOT, "groups_floor"))
    per_room = (ev("D.rooms") or {}).get("per_room") or {}
    out += [_one_room(ev, entity, room, floors.get(entity)) for entity, room in per_room.items()]
    return out + _dead_rooms(ev) + [_one_group(group) for group in groups]


def _one_room(ev: Evidence, entity: str, room: Mapping[str, Any], lowest: float | None) -> Part:
    n, celsius, wanted = _room_number(ev, entity), room["temperature"], room["target"]
    if lowest is not None and celsius < lowest:
        return part(LOOK, "room_below", where=entity, n=n, c=celsius, lo=lowest)
    return part(SHOWN, "room" if wanted is not None else "room_bare", n=n, c=celsius, wanted=wanted)


def _one_group(group: Mapping[str, Any]) -> Part:
    """A zone group's own thermometer, where no other row line shows it, against the group's own lowest."""
    n, celsius, lowest = group["n"], group["c"], group["lo"]
    if celsius is None:
        return part(CANNOT, "group_silent", where=group["sensor"], n=n)
    low = celsius < lowest
    return part(LOOK if low else SHOWN, "group_below" if low else "group_now", where=group["sensor"], n=n, c=celsius, lo=lowest)


def _tank_now(ev: Evidence) -> list[Part]:
    """The tank now, against the plan's need; no need from a plan nobody follows."""
    celsius = ev("D.dhw_temperature")
    need = ev("D.predictive_info.dhw_required_temperature_now") if ev("D.mode") in _SOLVING else None
    low = need is not None and celsius < need
    minutes = ev("D.dhw_mixed.shower_minutes")
    # shower minutes are for water of 40 °C, which a colder tank cannot give
    shower = minutes is not None and celsius >= _SHOWER_C
    return one(
        LOOK if low else SHOWN, "below" if low else "now" if shower else "now_plain",
        c=celsius, need=need, minutes=minutes,
    )


def hot_water(ev: Evidence) -> list[Part]:
    """Never Fine: warm now says nothing about the shower at seven."""
    if absent := _no_tank(ev):
        return absent
    if not ev("C.tank_read") and ev("C.health_read") is False:
        return one(CANNOT, "unread")
    if not ev("C.tank_read"):  # the sensor the store itself reads, whichever setting it stands under
        return one(CANNOT, "silent" if ev("C.tank_set") else "no_sensor")
    out = _tank_now(ev)
    celsius, need = ev("D.dhw_temperature"), out[0].values["need"]
    low = need is not None and celsius < need
    # KNOWN WEAKNESS of v12: this part and its text go with R13-HOT-WATER-STEP's repair.
    if low and ev("D.two_zone_enabled") and ev("C.one_store"):
        out.append(part(LOOK, "known_weakness"))
    if ev("C.dhw_start") is not None:
        out.append(part(SHOWN, "start", start=ev("C.dhw_start")))
    seen = [w["p90_kwh"] for w in (ev("D.dhw_draw_stats") or {}).values() if w["p90_kwh"] is not None]
    return out + ([part(SHOWN, "use", kwh=max(seen))] if seen else [])


def start_read(ev: Evidence, kind: str) -> tuple[str, ...]:
    """The proof keys: what was read when THIS plan was made (``plan_start``), never what answers now."""
    if kind == "dhw":
        return ("!C.plan_start.tank",)
    lower = ("!C.plan_start.lower_floor",) if ev("D.two_zone_enabled") else ()
    return ("!C.plan_start.house", *lower)


def _plan_keeps(ev: Evidence, kind: str, figure: str, lowest: str, limit: str) -> list[Part]:
    if ev("C.plan_start") is None or ev("D.mode") not in _SOLVING:
        return one(CANNOT, "no_plan")
    gap = ev(f"D.predictive_info.{figure}")
    causes = ev(f"D.predictive_info.{figure[:-2]}_causes")
    groups = kind == "space" and ev("C.zone_groups")
    if groups and not gap:
        return one(CANNOT, "groups")  # the payload does not say which groups were read
    read = () if groups else start_read(ev, kind)
    # Both ways: a full tank whose sensor is dead is planned from a cold one, and "falls" far below.
    if not all(map(ev.proved, read)):
        return _calculated(gap, causes)
    if gap is None:
        return _no_figure(ev(lowest), ev(limit))
    if gap == 0.0:
        return _kept(ev, kind, figure, read)
    return one(
        LOOK if gap > ev("C.notice_above_k") else SHOWN,
        "breach" if causes else "breach_unknown", gap=gap, causes=causes,
    )


def _no_figure(low: float | None, floor: float | None) -> list[Part]:
    """No breach published: still say so when the plan goes under its lowest."""
    under = low is not None and floor is not None and low < floor - _UNDER_K
    return one(LOOK if under else SHOWN, "under" if under else "no_limit", low=low, lo=floor)


def _calculated(gap: float | None, causes: Any) -> list[Part]:
    """A plan started from a calculated temperature: what it says is not certain."""
    if not gap:
        return one(CANNOT, "calculated")
    return one(CANNOT, "breach_calculated" if causes else "breach_calculated_unknown", gap=gap, causes=causes)


def _kept(ev: Evidence, kind: str, figure: str, read: tuple[str, ...]) -> list[Part]:
    """No breach. With two floors the figure judges the upper one alone, so the lower is checked here."""
    if not (kind == "space" and ev("D.two_zone_enabled")):
        return one(FINE, "kept", (f"D.predictive_info.{figure}", *read))
    low, floor = ev("C.low_lower"), ev("C.low_lower_floor")
    if low is None or floor is None:
        return one(SHOWN, "kept_upper")
    if low < floor - _UNDER_K:
        return one(LOOK, "lower_under", low=low, lo=floor)
    return one(FINE, "kept", (f"D.predictive_info.{figure}", *read))


def plan_cold(ev: Evidence) -> list[Part]:
    out = _plan_keeps(ev, "space", "power_cap_breach_c", "C.low_room", "C.low_room_floor")
    if ev("C.one_store") and ev.symptom == "A":
        out.append(part(SHOWN, "combi_cooler"))
    return out


def plan_dhw(ev: Evidence) -> list[Part]:
    return _no_tank(ev) or _plan_keeps(ev, "dhw", "dhw_floor_breach_c", "C.low_tank", "C.low_tank_floor")


def other_heat(ev: Evidence) -> list[Part]:
    """A stove the program watches for, and a second source it plans with."""
    out, fire = [], ev("D.external_heat") or {}
    if fire.get("source") not in (None, "none", "disabled"):
        rises = [f"D.external_heat.{k}" for k in ("dhw_rise_c_per_h", "buffer_rise_c_per_h") if fire.get(k) is not None]
        proof = rises or (["!H.external_heat_entity.ok"] if ev("H.external_heat_entity.ok") else [])
        if ev("D.external_heat_suppressing"):
            out.append(part(LOOK, "waits"))
        elif fire.get("active"):
            out.append(part(SHOWN, "ignored"))
        else:
            out.append(part(FINE, "none_seen", tuple(proof)) if proof else part(CANNOT, "unread"))
    if ev("D.hybrid_source"):
        out.append(part(SHOWN, "second"))
    return out or one(NOT, "none")


def learned_row(ev: Evidence) -> list[Part]:
    """Never Fine: the program publishes its alarm, and no sign that it had anything to compare."""
    samples = ev("D.house_heat_loss_samples")
    if ev("D.insight.model_restart.drift_alarm"):
        return one(LOOK, "changed")
    if samples is None:
        return one(CANNOT, "unread")
    paused = one(SHOWN, "paused", reason=ev("D.learner_freeze_reason")) if ev("D.learners_frozen") else []
    return paused + one(SHOWN, "as_learned" if ev("D.house_heat_loss_learned") else "learning", n=samples)


def setup_row(ev: Evidence) -> list[Part]:
    """The last set-up check. Fine only where it compared something with readings."""
    unanswered, check = ev("C.unanswered"), ev("R.setup_check")
    out = one(SHOWN, "assumed", n=len(unanswered)) if unanswered else []
    if not check:
        return out + one(CANNOT, "not_run")
    if check["findings"]:
        return out + [part(LOOK, "finding", rule=rule) for rule in check["findings"]]
    if not check["judged"]:
        return out + one(CANNOT, "too_little", at=check["at"], n=check["unjudged"])
    proof = ("R.setup_check.at", "+R.setup_check.judged")
    return out + one(FINE, "no_finding", proof, at=check["at"], n=check["judged"], open=check["unjudged"])


def starts_row(ev: Evidence) -> list[Part]:
    """Never Fine: how many starts are too many is the pump maker's to say."""
    kept = ev("D.insight.compressor_starts") or {}
    if kept.get("month") is None:
        return one(CANNOT, "unread")
    out = one(SHOWN, "month", n=kept["month"])
    if ev("D.optimization_status") not in (None, "not_run") and ev("D.compressor_starts") is not None:
        out.append(part(SHOWN, "planned", n=ev("D.compressor_starts")))
    if kept.get("wear_price_per_start") == 0:
        out.append(part(SHOWN, "start_free"))
    if ev("D.dhw_enabled") and ev("C.switch_price_learned") is False:
        out.append(part(SHOWN, "switch_free"))
    return out


def _heater(ev: Evidence, name: str) -> list[Part]:
    return _signal(ev, name, f"heat_pump_{name}_entity",
                   lambda on: part(LOOK if on else SHOWN, "on" if on else "off_now", sensor=name))


def electric(ev: Evidence) -> list[Part]:
    """Never Fine: off now says nothing about last night."""
    return _heater(ev, "backup_heater") + _heater(ev, "dhw_booster") or one(NOT, "no_sensor")


def valve(ev: Evidence) -> list[Part]:
    if ev("D.mixing_valve_mode") in (None, "none"):
        return one(NOT, "none")
    if ev("D.plan_age_minutes") is None:
        return one(CANNOT, "no_plan")
    best = ev("D.valve_target_recommendation") or {}
    known = best.get("configured_target") is not None
    return one(SHOWN, "set" if known else "best", c=best.get("configured_target"), best=best.get("target"))


def bacteria(ev: Evidence) -> list[Part]:
    if absent := _no_tank(ev):
        return absent
    if not ev("D.dhw_legionella_enabled"):
        return one(NOT, "off")
    switch, due = ev("D.dhw_disinfection_switch") or {}, ev("D.dhw_legionella_due_in_hours")
    if switch.get("write_failed") or switch.get("reverted"):
        return one(LOOK, "switch")
    if due is not None and due < 0:
        return one(LOOK, "overdue", hours=-due)
    if ev("D.dhw_legionella_last_confirmed") is None or due is None:
        return one(CANNOT, "unseen")
    return one(FINE, "done", ("D.dhw_legionella_last_confirmed", "D.dhw_legionella_due_in_hours"), hours=due)


def saving(ev: Evidence) -> list[Part]:
    """Never Fine: the program has no figure the saving ought to be."""
    months = ev("D.savings_months")
    if not months:
        return one(CANNOT, "none")
    money, share = months[-1].get("savings_sek"), months[-1].get("savings_pct")
    if money is None or share is None:
        return one(CANNOT, "not_comparable")
    return one(SHOWN, "month", money=money, currency=ev("C.currency"), pct=share)


#: Refusals that mean a meter was not read, whatever the last figure was.
_METERS_SILENT = ("no_measured_power", "no_heat_reading", "no_cop_reading", "unaligned_meters")


def efficiency(ev: Evidence) -> list[Part]:
    if ev("D.cop_observability") == "no_electric_meter":
        return one(NOT, "no_meter")
    cop, at, refusal = ev("D.measured_cop"), ev("D.measured_cop_at"), ev("D.cop_refusal")
    if cop is None or at is None or refusal in _METERS_SILENT:
        return one(CANNOT, "unmeasured", refusal=refusal)
    if ev("D.cop_health.alarm"):
        return one(LOOK, "lower")
    if refusal or not ev("D.cop_health.watched_buckets"):
        return one(SHOWN, "last", cop=cop, at=at)
    return one(FINE, "as_before", ("D.measured_cop", "D.measured_cop_at", "+D.cop_health.watched_buckets"), cop=cop)


#: Notices a row of this page already says, by the start of their id.
_SAID_BY_A_ROW = (
    "solve_failures", "solve_shortened", "no_plan_after_start", "price_feed_stale", "plan_below_comfort_floor",
    "plan_below_hot_water_floor", "pump_write_ignored", "cop_degradation", "accuracy_drift", "dhw_legionella_overdue",
    "pump_fault_hold", "setup_check_",
)


def notices(ev: Evidence) -> list[Part]:
    """An empty list is what a start has before any check ran: the first finished reading proves it."""
    if ev("R.notices.at") is None:
        return one(CANNOT, "no_record")
    rest = [n for issue_id, n in ev("R.notices.open").items() if not issue_id.startswith(_SAID_BY_A_ROW)]
    return [part(LOOK, "open", notice=key, given=given) for key, given in rest] or one(FINE, "none", ("R.notices.at",))


def refused_row(ev: Evidence) -> list[Part]:
    """Never Fine: what was refused before the last start is not kept."""
    kept = ev("R.refused")
    if kept is None:
        return one(CANNOT, "unread")
    return [
        part(LOOK, "refused", where=(r["key"], r["given"]), action=r["action"], at=r["at"], reason=r["key"])
        for r in kept[-3:]
    ] or one(SHOWN, "none")


#: (row id, the symptoms it belongs to, the row), in the order the page lists them.
PAGE_ROWS: tuple[tuple[str, str, Row], ...] = (
    ("run_pump", "ABDEFGJK", run_pump),
    ("plan", "ABDFIK", plan),
    ("prices", "EFGIK", price_row),
    ("forecast", "ABEIK", forecast),
    ("sensors", "ABCDEFIK", sensor_row),
    ("why_heat", "ABEFGK", why_heat),
    ("why_water", "DEFGK", why_water),
    ("obeyed", "ABDFGJK", obeyed),
    ("pump", "ABDFK", pump),
    ("holds", "ABDEFG", holds),
    ("your_choice", "ABDEFGJK", your_choice),
    ("other_heat", "ABEF", other_heat),
    ("rooms", "ABC", rooms),
    ("learned", "ABE", learned_row),
    ("hot_water", "DF", hot_water),
    ("setup", "ABCDEJ", setup_row),
    ("plan_cold", "AC", plan_cold),
    ("plan_dhw", "D", plan_dhw),
    ("starts", "EGH", starts_row),
    ("electric", "E", electric),
    ("valve", "ABC", valve),
    ("bacteria", "DEG", bacteria),
    ("saving", "E", saving),
    ("efficiency", "E", efficiency),
    ("notices", "ABCDEFGHIJK", notices),
    ("refused", "JK", refused_row),
)


#: Rows that read what is known now, or say themselves that the update failed.
_KNOWN_NOW = ("run_pump", "plan", "sensors", "obeyed", "holds", "setup", "prices", "forecast", "notices", "refused")


def _after_failure(ev: Evidence, row_id: str, parts: list[Part]) -> list[Part]:
    """The row while updates fail: the payload is from before, so no value of it is shown.

    What the home does not have stays said.
    """
    if row_id in _KNOWN_NOW or all(p.result == NOT for p in parts):
        return parts
    return [_old(ev)]


def _proved(ev: Evidence, p: Part, old: bool) -> Part:
    """``p``, or Cannot tell where it is Fine without its proof; after a failed update only the page's own records prove."""
    if p.result == FINE and old and not all(key.lstrip("!+").startswith("R.") for key in p.proof):
        return p._replace(result=CANNOT, code="old", values={"read": ev("C.read_at")})
    return p if all(map(ev.proved, p.proof)) else p._replace(result=CANNOT, code="unproved")


def judge_page(ev: Evidence) -> dict[str, tuple[str, list[Part]]]:
    """``{row id: (result, parts)}``. A Fine part without its proof is Cannot tell.

    A row that raises is Cannot tell on its own, and the page stands.
    """
    page: dict[str, tuple[str, list[Part]]] = {}
    old = ev("C.update_failed")  # what the payload holds was read before the failure
    for row_id, _symptoms, judge in PAGE_ROWS:
        try:
            parts = judge(ev)
        except Exception as err:  # noqa: BLE001 - one row's fault must not lose the page
            parts = one(CANNOT, "check_failed", error=type(err).__name__)
        if old:
            parts = _after_failure(ev, row_id, parts)
        parts = [_proved(ev, p, old) for p in parts]
        page[row_id] = (min((p.result for p in parts), key=ORDER.index), parts)
    return page
