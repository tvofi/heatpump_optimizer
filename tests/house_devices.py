"""The devices of a house under test: they take what is written, and are judged against the published plan.

Counting service calls passes a house whose pump was told the wrong thing. Here
each entity the optimizer commands is a device: a call changes its state at
once, with the stamp and the listeners a change has in Home Assistant. A call
the entity could not take is refused as Home Assistant refuses it.
:class:`Clock` runs the integration's own intervals and timers between the
cycles, which the test double only accepts.

:class:`Judge` reads the states each minute against the step the published plan
shows. It imports nothing of the modules that decide the writes, so a rule they
have wrong is not wrong here too. A state that differs from the step is a fault,
unless a rule the documents give the user names it; those minutes are counted
under that rule's name.
"""
from __future__ import annotations

import asyncio
import inspect
import sys
from bisect import bisect_right
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
from datetime import datetime, timedelta
from types import SimpleNamespace
from typing import Any

from harness import FakeState
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import event as ha_event
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C

PACKAGE = "heatpump_optimizer"
MINUTE = timedelta(minutes=1)
SPACE, DHW = "space", "dhw"
BOTH = frozenset((SPACE, DHW))
#: The documented shortest run and pause of the pump's power switch.
MIN_RUN = timedelta(minutes=10)
#: The documented longest stretch of hot water only with the room under the plan, and below -10 °C outdoors.
LEASE, COLD_LEASE, COLD_C = timedelta(minutes=90), timedelta(minutes=30), -10.0
#: The documented shortest time between two frequencies, counted from the start too.
FREQUENCY_PAUSE = timedelta(minutes=5)
#: The documented shortest share of a step that is served as a leg of its own.
SPLIT_MIN_MINUTES = 5.0
#: A planned draw under this is none, kW.
DRAWS_KW = 0.01
COMMANDED = ("switch", "input_boolean", "number", "input_number", "select", "input_select", "climate", "water_heater")

#: The settings that name what the integration commands. A command that reaches nothing named here is a fault, so the list
#: cannot fall behind the integration in a house that runs.
COMMANDS = (
    C.CONF_HEAT_PUMP_SWITCH_ENTITY, C.CONF_HEAT_PUMP_MODE_ENTITY, C.CONF_DHW_SETPOINT_ENTITY, C.CONF_SPACE_SETPOINT_ENTITY,
    C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY, C.CONF_DHW_DISINFECTION_SWITCH_ENTITY, C.CONF_HEAT_CURVE_DISPLACE_ENTITY,
    C.CONF_MIXING_VALVE_WRITE_ENTITY, C.CONF_COMPRESSOR_FREQ_ENTITY, C.CONF_VVC_PUMP_ENTITY, C.CONF_SPACE_PUMP_ENTITY,
    C.CONF_ECL110_DISPLACE_SET_TOPIC, C.CONF_ECL110_COMMAND_TOPIC,
)
#: The four numbers of a GCHV pump's night, which no setting names: they stand beside its capacity switch.
NIGHT_REGISTERS = "the night registers of a GCHV pump"
NIGHT_NUMBER = "_night_mode_"


def commanded(config: Mapping[str, Any], targets: Iterable[str]) -> tuple[set[str], list[str]]:
    """What of ``COMMANDS`` and ``NIGHT_REGISTERS`` the commands to ``targets`` reached, and the targets that are none of them."""
    named = {config[key]: key for key in COMMANDS if isinstance(config.get(key), str)}
    named |= {target: NIGHT_REGISTERS for target in targets if NIGHT_NUMBER in target}
    return {named[t] for t in targets if t in named}, sorted(t for t in targets if t not in named)


def _number(raw: Any) -> float | None:
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def reading(state: Any) -> str | float | None:
    """What a device stands at: a set temperature, a number, or its state as text."""
    if state is None:
        return None
    if state.attributes.get("temperature") is not None:
        return _number(state.attributes["temperature"])
    number = _number(state.state)
    return state.state if number is None else number


class Devices:
    """``hass.services`` with a device behind every entity: it takes the call, and its state follows."""

    def __init__(self, hass: Any) -> None:
        self.hass = hass
        #: Each command in order: when, what it reached (an entity or an MQTT topic), service, data.
        self.writes: list[tuple[datetime, str, str, dict[str, Any]]] = []
        #: The commands no device could take.
        self.refused: list[str] = []
        #: What each commanded entity read before its first command.
        self.found: dict[str, Any] = {}
        #: The state machine as it is now: a harness that logs the integration's reads wraps it after this.
        self.get = hass.states.get
        self._send = hass.services.async_call
        hass.services.async_call = self.async_call

    async def async_call(self, domain: str, service: str, data: Any = None, blocking: bool = False,
                         context: Any = None, **kwargs: Any) -> Any:
        answer = await self._send(domain, service, data, blocking, context, **kwargs)
        data = dict(data or {})
        if kwargs.get("return_response"):
            return answer
        now = dt_util.now()
        if domain == "mqtt":
            self.writes.append((now, str(data.get("topic")), f"{domain}.{service}", data))
            return answer
        targets = data.get("entity_id") or []
        for entity in [targets] if isinstance(targets, str) else list(targets):
            old = self.get(entity)
            if old is None or old.state == "unavailable":
                continue  # the double already skipped it, as Home Assistant does
            self.writes.append((now, entity, f"{domain}.{service}", data))
            self.found.setdefault(entity, reading(old))
            new = self._taken(entity, old, domain, service, data)
            if isinstance(new, str):
                self.refused.append(f"{domain}.{service} {entity}: {new}")
                raise HomeAssistantError(f"{entity}: {new}")
            await self.change(entity, *new)
        return answer

    @staticmethod
    def _taken(entity: str, old: Any, domain: str, service: str, data: Mapping[str, Any]) -> tuple[str, dict[str, Any]] | str:
        """The state and attributes ``entity`` has after the call, or why it cannot take it."""
        kind, attrs = entity.split(".", 1)[0], dict(old.attributes)
        switched = {"turn_on": "on", "turn_off": "off"}.get(service)
        if domain != kind and not (domain == "homeassistant" and switched):
            return f"a {kind} has no service of {domain}"
        if switched and kind in ("switch", "input_boolean", "fan", "light"):
            return switched, attrs
        if switched and kind in ("climate", "water_heater"):
            return ("off" if switched == "off" else "heat"), attrs
        if service == "set_hvac_mode" and kind == "climate":
            return str(data["hvac_mode"]), attrs
        if service == "select_option" and kind in ("select", "input_select"):
            option = data["option"]
            return (str(option), attrs) if option in (attrs.get("options") or ()) else f"{option!r} is not one of its options"
        if service in ("set_value", "set_temperature") and kind in ("number", "input_number", "climate", "water_heater"):
            warm = service == "set_temperature"
            if warm is not (kind in ("climate", "water_heater")):
                return f"a {kind} has no {service}"
            value = float(data["temperature" if warm else "value"])
            low, high = (_number(attrs.get(k)) for k in (("min_temp", "max_temp") if warm else ("min", "max")))
            if (low is not None and value < low - 1e-9) or (high is not None and value > high + 1e-9):
                return f"{value:g} is outside {low} to {high}"
            return (old.state, {**attrs, "temperature": value}) if warm else (str(value), attrs)
        return f"a {kind} has no {service}"

    async def change(self, entity: str, state: str, attributes: Mapping[str, Any]) -> None:
        """``entity`` now reads this, and its listeners hear of it; ``last_changed`` moves with the state only."""
        old, now = self.get(entity), dt_util.now()
        new = FakeState(state, last_updated=now, attributes=dict(attributes))
        if old is not None and old.state == state:
            new.last_changed = old.last_changed
        self.hass.states.set(entity, new)
        if old is not None and old.state == state and dict(old.attributes) == dict(attributes):
            return
        event = SimpleNamespace(data={"entity_id": entity, "old_state": old, "new_state": new}, time_fired=now)
        for entities, action in list(getattr(self.hass, "state_listeners", None) or ()):
            if entity in entities and inspect.isawaitable(answer := action(event)):
                asyncio.ensure_future(answer)


class Clock:
    """The intervals and one-shot timers the integration arms, run on the frozen clock, minute by minute."""

    def __init__(self, hass: Any) -> None:
        self.hass = hass
        self.every: list[list[Any]] = []
        self._due: dict[int, tuple[Any, datetime]] = {}

    def _track(self, _hass: Any, action: Any, interval: timedelta, **_kw: Any) -> Any:
        armed = [dt_util.now() + interval, interval, action]
        self.every.append(armed)
        return lambda: self.every.remove(armed) if armed in self.every else None

    @contextmanager
    def armed(self) -> Iterator[None]:
        """Every loaded module of the integration arms its intervals here instead of with the double."""
        name = "async_track_time_interval"
        held = [m for n, m in list(sys.modules.items()) if n.startswith(PACKAGE + ".") and hasattr(m, name)]
        was = [(m, getattr(m, name)) for m in (*held, ha_event)]
        create, self.hass.async_create_task = self.hass.async_create_task, self._task
        try:
            for module, _real in was:
                setattr(module, name, self._track)
            yield
        finally:
            self.hass.async_create_task = create
            for module, real in was:
                setattr(module, name, real)

    @staticmethod
    def _task(coro: Any, name: str | None = None, eager_start: bool = True) -> Any:
        return asyncio.ensure_future(coro)

    async def settle(self) -> None:
        """Let the work the last step started end; what waits on real time is left running."""
        me = asyncio.current_task()
        for _ in range(200):
            if all(t.done() for t in asyncio.all_tasks() if t is not me):
                return
            await asyncio.sleep(0)

    async def tick(self) -> None:
        """Run what is due at the frozen instant: intervals, then timers."""
        now = dt_util.now()
        for armed in [a for a in self.every if a[0] <= now]:
            armed[0] = now + armed[1]
            await self._run(armed[2], now)
        timers = getattr(self.hass, "timers", None) or []
        for entry in list(timers):
            delay = entry[0] if isinstance(entry[0], timedelta) else timedelta(seconds=float(entry[0]))
            _, due = self._due.setdefault(id(entry), (entry, now + delay))
            if due <= now and entry in timers:
                timers.remove(entry)
                del self._due[id(entry)]
                await self._run(entry[1], now)
        await self.settle()

    @staticmethod
    async def _run(action: Any, now: datetime) -> None:
        answer = action(now)
        if inspect.isawaitable(answer):
            await answer


def serves(option: str) -> frozenset[str]:
    """Which duties a pump heats for in the mode its select calls ``option``."""
    words = option.lower()
    water = {DHW} if "dhw" in words or "hot water" in words else set()
    return frozenset(water | ({SPACE} if "heat" in words and "cool" not in words else set()))


def _named(duties: Any) -> str:
    return " and ".join({DHW: "the tank", SPACE: "the rooms"}[d] for d in sorted(duties))


def inside(now: datetime, windows: str) -> bool:
    """Whether the local time is inside a list of clock windows, ``06:00-08:30, 17:00-22:00``."""
    at = dt_util.as_local(now)
    minute = at.hour * 60 + at.minute
    for part in windows.split(","):
        begin, end = (int(h) * 60 + int(m) for h, m in (t.split(":") for t in part.strip().split(" ")[-1].split("-")))
        if (begin <= minute < end) if begin <= end else (minute >= begin or minute < end):
            return True
    return False


class Judge:
    """Each minute's device states against the step the published plan shows."""

    def __init__(self, config: Mapping[str, Any], devices: Devices, stands: Mapping[str, Mapping[str, Any]] | None = None) -> None:
        #: ``stands``: each device as the house has it, and for a compressor the kW it draws for each Hz.
        self.config, self.devices, self.stands = config, devices, stands or {}
        self.control = config.get(C.CONF_PUMP_DUTY_MODE, C.DEFAULT_PUMP_DUTY_MODE) == C.PUMP_DUTY_MODES[2]
        self._since = dt_util.now()
        #: Fault -> minutes it stood, and the first of them; documented exception -> minutes; rule -> minutes judged.
        self.faults: Counter[str] = Counter()
        self.first: dict[str, str] = {}
        self.held: Counter[str] = Counter()
        self.judged: Counter[str] = Counter()
        self._plan: dict[str, Any] = {}
        self._stamps: list[datetime] = []
        self._legs: tuple[int, frozenset[str]] = (-1, frozenset())
        self._mode: str | None = None
        #: Since when the pump serves hot water only, and whether such a stretch ended on its documented longest.
        self._alone: datetime | None = None
        self._forecast: float | None = None
        self._lapsed = False
        self._guarded = self._begins = False
        self._valve_plan: list[float] = []
        #: What the pump draws at the minute judged last, kW: for the rooms, for the tank.
        self.drawn = (0.0, 0.0)

    def plan(self, data: Mapping[str, Any] | None) -> None:
        """The plan a cycle published: what the minutes after it are judged by."""
        self._plan = dict((data or {}).get("horizon") or {})
        self._guarded = bool((data or {}).get("peak_guard_suppressing"))
        self._valve_plan = list(((data or {}).get("space_plan") or {}).get("valve_target_schedule") or ())
        rows = self._plan.get("t", [])[: self._plan.get("schedule_steps", 0)]
        self._stamps = [dt_util.as_utc(datetime.fromisoformat(str(t))) for t in rows]

    def _step(self, now: datetime) -> dict[str, Any] | None:
        now = dt_util.as_utc(now)
        k = bisect_right(self._stamps, now) - 1
        if k < 0 or len(self._stamps) < 2:
            return None
        plan, width = self._plan, self._stamps[1] - self._stamps[0]
        if now >= self._stamps[k] + width:
            return None
        space, dhw = float(plan["space_power"][k] or 0.0), float(plan["dhw_power"][k] or 0.0)
        runs, minutes = plan["heat_pump_on"], width.total_seconds() / 60.0
        return {
            "k": k, "begin": self._stamps[k], "left": self._stamps[k] + width - now, "begins": now - self._stamps[k] < MINUTE,
            # A step the plan calls off draws for nothing, whatever crumb of power it has.
            "duties": frozenset(d for d, kw in ((SPACE, space), (DHW, dhw)) if kw > DRAWS_KW and runs[k]),
            "space": space, "dhw": dhw, "kw": space + dhw, "on": bool(runs[k]), "next_on": bool(runs[k + 1]) if k + 1 < len(runs) else True,
            "shorter_leg": minutes * min(space, dhw) / (space + dhw) if space + dhw > 0 else 0.0,
            "outdoor": _number(plan["outdoor"][k]),
            "room": float(plan["setpoint"][k]), "displace": float(plan["displace"][k]),
            "cycle": plan["dhw_reason"][k] == "legionella",
        }

    def _entity(self, key: str) -> tuple[str, Any] | None:
        """The configured entity and its state, where it is one a command can reach."""
        entity = self.config.get(key)
        state = self.devices.get(entity) if isinstance(entity, str) and entity else None
        return (entity, state) if state is not None and entity.split(".", 1)[0] in COMMANDED else None

    def _cold(self) -> float | None:
        """The outdoor temperature: the sensor's, or where there is none the plan's forecast for this step."""
        reads = self._sensor(C.CONF_OUTDOOR_TEMP_ENTITY)
        return self._forecast if reads is None else reads

    def _frost(self) -> bool:
        """Whether the cold outdoors, or no reading of it, keeps the pump on and heating through an idle step."""
        cold = self._cold()
        below = float(self.config.get(C.CONF_FROST_HOLD_BELOW_C, C.DEFAULT_FROST_HOLD_BELOW_C))
        return bool(self.config.get(C.CONF_FROST_HOLD, C.DEFAULT_FROST_HOLD)) and (cold is None or cold < below)

    def _stretch(self, now: datetime, step: Mapping[str, Any], serving: frozenset[str]) -> str | None:
        """Follow the hot-water-only stretches; the reason, while one that reached its longest lets the rooms have heat again."""
        longest = COLD_LEASE if (cold := self._cold()) is not None and cold < COLD_C else LEASE
        if serving == {DHW}:
            self._alone = self._alone or now
        elif self._alone is not None:
            self._lapsed, self._alone = now - self._alone >= longest, None
        if SPACE in step["duties"]:
            self._lapsed = False
        room = self._sensor(C.CONF_INDOOR_TEMP_ENTITY)
        return f"hot water only ends after {longest} in a room under the plan" if self._lapsed and (room is None or room < step["room"]) else None

    def _sensor(self, key: str) -> float | None:
        entity = self.config.get(key)
        entity = entity[0] if isinstance(entity, (list, tuple)) and entity else entity
        state = self.devices.get(entity) if isinstance(entity, str) and entity else None
        return None if state is None else _number(state.state)

    def _say(self, now: datetime, rule: str, fault: str | None = None, held: str | None = None) -> None:
        self.judged[rule] += 1
        if fault and not held and self._begins:
            held = "the first minute of a step"  # the integration looks at the clock once a minute
        if held:
            self.held[f"{rule}: {held}"] += 1
        elif fault:
            text = f"{rule}: {fault}"
            self.faults[text] += 1
            self.first.setdefault(text, f"{dt_util.as_utc(now):%H:%M}")

    def minute(self) -> None:
        """Judge every device the house has at the frozen minute."""
        now, self.drawn = dt_util.now(), (0.0, 0.0)
        if (step := self._step(now)) is None:
            return
        self._begins, self._forecast = step["begins"], step["outdoor"]
        runs, tank, rooms = self._switch(now, step), DHW in step["duties"], SPACE in step["duties"]
        if self.control:
            serving = self._select(now, step)
            tank, rooms = self._tank(now, step, serving), self._rooms(now, step, serving)
            self._both(now, step, tank, rooms)
            self._silent(now)
        self.drawn = self._draws(step, runs, tank, rooms)
        self._curve(now, step)
        self._valve(now, step)
        self._frequency(now, step)
        self._pumps(now, step)

    @staticmethod
    def _draws(step: Mapping[str, Any], runs: bool, tank: bool, rooms: bool) -> tuple[float, float]:
        """What a pump draws for the rooms and for the tank, kW: the step's power, in the duties it is asked for now."""
        asked = step["duties"] & {duty for duty, on in ((DHW, tank), (SPACE, rooms)) if on}
        if not runs or not asked:
            return 0.0, 0.0
        if asked == BOTH:
            return step["space"], step["dhw"]
        return (step["kw"], 0.0) if SPACE in asked else (0.0, step["kw"])

    def _switch(self, now: datetime, step: Mapping[str, Any]) -> bool:
        """The power switch runs the pump in a step planned to draw, and only then. Whether the pump may run."""
        if (found := self._entity(C.CONF_HEAT_PUMP_SWITCH_ENTITY)) is None:
            return True
        on, want = str(found[1].state) not in ("off", "0", "False"), step["on"]
        fault = held = None
        if on != want:
            changed = found[1].last_changed
            if changed is not None and now - changed < MIN_RUN:
                held = "its shortest run" if on else "its shortest pause"
            elif on and self._frost():
                held = "frost outdoors"
            elif want and not step["next_on"] and step["left"] < MIN_RUN:
                held = "a start the plan would end within its shortest run"
            else:
                fault = "on in a step planned idle" if on else "off in a step planned to draw"
        self._say(now, "power switch", fault, held)
        return on

    def _select(self, now: datetime, step: Mapping[str, Any]) -> frozenset[str]:
        """The mode serves what the step draws for, one duty alone where the pump offers it; an idle step writes none."""
        duties, found = step["duties"], self._entity(C.CONF_HEAT_PUMP_MODE_ENTITY)
        if found is None or not (options := found[1].attributes.get("options")):
            return BOTH
        mode, serving = str(found[1].state), serves(str(found[1].state))
        was, self._mode = self._mode, mode
        fault, held = None, self._stretch(now, step, serving)
        if not duties:
            fault = None if was in (None, mode) or step["begins"] else f"{was} changed to {mode} in an idle step"
            switch = self._entity(C.CONF_HEAT_PUMP_SWITCH_ENTITY)
            if switch is not None and switch[1].state == "on" and SPACE in serving and self._frost():
                held = "frost outdoors"
        elif duties == BOTH:
            fault = None if serving else f"{mode} in a step for both duties"
        elif not (serving == duties if any(serves(o) == duties for o in options if "cool" not in o.lower()) else serving >= duties):
            fault = f"{mode} in a step for {_named(duties)} only"
        self._say(now, "mode", fault, held if fault else None)
        return serving

    def _tank(self, now: datetime, step: Mapping[str, Any], serving: frozenset[str]) -> bool:
        """Whether the tank is asked for heat: its configured target where the step heats it, no charge where the plan has none."""
        if (found := self._entity(C.CONF_DHW_SETPOINT_ENTITY)) is None or not self.config.get(C.CONF_DHW_ENABLED):
            return DHW in serving
        asked, tank, attrs = reading(found[1]), self._sensor(C.CONF_DHW_TEMP_ENTITY), found[1].attributes
        target = float(self.config.get(C.CONF_DHW_SETPOINT, C.DEFAULT_DHW_SETPOINT))
        grid = _number(attrs.get("step") or attrs.get("target_temp_step")) or 1.0
        fault, meets = None, False
        if not isinstance(asked, float):
            fault = f"reads {asked!r}"
        else:
            meets = asked > target - grid if step["cycle"] else abs(asked - target) < grid
            if step["duties"] == {DHW} and not meets:
                fault = f"asked for {asked:g} °C in a step that heats the tank to {target:g} °C"
            elif step["duties"] == {SPACE} and DHW in serving and tank is not None and asked >= tank:
                fault = f"asked for {asked:g} °C with the tank at {tank:g} °C in a step for the rooms only"
        self._say(now, "tank set-point", fault)
        return meets and DHW in serving

    def _rooms(self, now: datetime, step: Mapping[str, Any], serving: frozenset[str]) -> bool:
        """Whether the rooms are asked for heat.

        A room set-point is the plan's own. A water set-point is over its do-not-heat value where the step heats the
        rooms, and at it elsewhere.
        """
        if (found := self._entity(C.CONF_SPACE_SETPOINT_ENTITY)) is None:
            return SPACE in serving
        asked, attrs = reading(found[1]), found[1].attributes
        water = self.config.get(C.CONF_SPACE_SETPOINT_UNIT, C.DEFAULT_SPACE_SETPOINT_UNIT) != C.SPACE_SETPOINT_UNITS[0]
        grid, room = _number(attrs.get("step") or attrs.get("target_temp_step")) or 1.0, self._sensor(C.CONF_INDOOR_TEMP_ENTITY)
        fault, asks = None, False
        if not isinstance(asked, float):
            fault = f"reads {asked!r}"
        elif water:
            gate = max(_number(attrs.get("min", attrs.get("min_temp"))) or 25.0, 25.0)
            asks = asked > gate
            if step["duties"] == {SPACE} and not asks:
                fault = f"asked for {asked:g} °C, its do-not-heat value, in a step that heats the rooms"
            elif SPACE not in step["duties"] and asks:
                fault = f"asked for {asked:g} °C in a step that does not heat the rooms"
        else:
            asks = abs(asked - step["room"]) < grid
            if step["duties"] == {SPACE} and not asks:
                fault = f"asked for {asked:g} °C where the plan has {step['room']:g} °C"
            elif step["duties"] == {DHW} and SPACE in serving and room is not None and asked >= room:
                fault = f"asked for {asked:g} °C in a room at {room:g} °C in a step for the tank only"
        held = self._stretch(now, step, serving) if fault and DHW in step["duties"] else None
        self._say(now, "water set-point" if water else "room set-point", fault, held)
        return asks and SPACE in serving

    def _both(self, now: datetime, step: Mapping[str, Any], tank: bool, rooms: bool) -> None:
        """A step that draws for both duties asks for each inside the step, at once or one after the other."""
        k, seen = self._legs
        told = frozenset(duty for duty, asked in ((DHW, tank), (SPACE, rooms)) if asked)
        self._legs = step["k"], told | (seen if k == step["k"] else frozenset())
        if step["duties"] == BOTH and step["left"] <= MINUTE and step["shorter_leg"] >= SPLIT_MIN_MINUTES + 1.0:
            missed = BOTH - self._legs[1]
            self._say(now, "step for both", f"never asked for {_named(missed)}" if missed else None)

    def _silent(self, now: datetime) -> None:
        """The silent switch is on inside the silent windows and off outside them."""
        found, windows = self._entity(C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY), self.config.get(C.CONF_QUIET_SILENT_WINDOWS)
        if found is not None and windows:
            want = inside(now, str(windows))
            fault = f"{found[1].state} {'inside' if want else 'outside'} {windows}"
            self._say(now, "silent switch", None if (found[1].state == "on") is want else fault)

    def _curve(self, now: datetime, step: Mapping[str, Any]) -> None:
        """A heat-curve offset stands at the step's planned displacement, less the published peak guard's nudge, inside the
        largest offset the user allows and the entity's own range."""
        if (found := self._entity(C.CONF_HEAT_CURVE_DISPLACE_ENTITY)) is None:
            return
        if self.config.get(C.CONF_HEAT_CURVE_TARGET_KIND, C.DEFAULT_HEAT_CURVE_TARGET_KIND) != C.HEAT_CURVE_KIND_OFFSET:
            self._stored_curve(now, step, *found)
            return
        asked, attrs = reading(found[1]), found[1].attributes
        want = step["displace"] - (C.PEAK_GUARD_DISPLACE_NUDGE_C if self._guarded else 0.0)
        band = float(self.config.get(C.CONF_HEAT_CURVE_OFFSET_BAND_K, C.DEFAULT_HEAT_CURVE_OFFSET_BAND_K))
        low, high = _number(attrs.get("min")), _number(attrs.get("max"))
        want = min(max(want, -band if low is None else max(low, -band)), band if high is None else min(high, band))
        fine = isinstance(asked, float) and abs(asked - want) < max(_number(attrs.get("step")) or 1.0, 1.0)
        self._say(now, "curve offset", None if fine else f"{asked} where the plan has {want:g}")

    def _stored_curve(self, now: datetime, step: Mapping[str, Any], entity: str, state: Any) -> None:
        """A curve the controller stores stands at the user's own figure plus the step's displacement, never further from it
        than the user allows, and moves no oftener than the shortest time between two writes."""
        asked, attrs = reading(state), state.attributes
        own = _number((self.stands.get(entity) or {}).get("state"))
        band = float(self.config.get(C.CONF_HEAT_CURVE_PERSISTENT_BAND_K, C.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K))
        dwell = float(self.config.get(C.CONF_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, C.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES))
        fault = held = None
        if own is None or not isinstance(asked, float):
            fault = f"reads {asked!r}, found at {own!r}"
        elif abs(asked - own) > band + 1e-9:
            fault = f"{asked:g} is more than {band:g} from the user's {own:g}"
        else:
            want = own + min(max(step["displace"], -band), band)
            if abs(asked - want) >= max(_number(attrs.get("step")) or 1.0, 1.0):
                if (last := self._written(entity)) is not None and now - last < timedelta(minutes=dwell):
                    held = "its shortest time between two writes"
                else:
                    fault = f"{asked:g} where the plan has {want:g}"
        self._say(now, "stored curve", fault, held)

    def _written(self, entity: str) -> datetime | None:
        return max((at for at, target, _, _ in self.devices.writes if target == entity), default=None)

    def _valve(self, now: datetime, step: Mapping[str, Any]) -> None:
        """A valve written for the room stands at the plan's target for the step; a plan without one leaves it at the
        configured target, or at the room's upper limit."""
        kind = self.config.get(C.CONF_MIXING_VALVE_WRITE_TARGET_KIND, C.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND)
        if (found := self._entity(C.CONF_MIXING_VALVE_WRITE_ENTITY)) is None or kind != "indoor" \
                or self.config.get(C.CONF_MIXING_VALVE_MODE) != "smart_write":
            return
        rest = self.config.get(C.CONF_MIXING_VALVE_TARGET) or self.config.get(C.CONF_MAX_TEMP, C.DEFAULT_MAX_TEMP)
        want = self._valve_plan[step["k"]] if step["k"] < len(self._valve_plan) else float(rest)
        asked, grid = reading(found[1]), _number(found[1].attributes.get("step")) or 1.0
        fine = isinstance(asked, float) and abs(asked - want) < grid
        self._say(now, "valve", None if fine else f"{asked} where the plan has {want:g} °C")

    def _frequency(self, now: datetime, step: Mapping[str, Any]) -> None:
        """A compressor that draws in proportion to its frequency is asked for the step's power, inside its range; a step
        that draws nothing asks for none."""
        found = self._entity(C.CONF_COMPRESSOR_FREQ_ENTITY)
        if found is None or self.config.get(C.CONF_FREQ_CONTROL_MODE) != "control" or not step["on"]:
            return
        asked, attrs = reading(found[1]), found[1].attributes
        low, high, grid = float(attrs["min"]), float(attrs["max"]), float(attrs.get("step") or 1.0)
        want = min(max(step["kw"] / self.stands[found[0]]["kw_per_hz"], low), high)
        # A learned band of frequencies answers as its middle, so the lowest one asks for half a band more than the range's end.
        fine = isinstance(asked, float) and (abs(asked - want) <= grid + 0.5 or asked <= low + (high - low) / 20 + grid >= want)
        waits = now - (self._written(found[0]) or self._since) < FREQUENCY_PAUSE
        self._say(now, "compressor", None if fine else f"{asked} Hz where the plan's {step['kw']:.1f} kW need {want:.0f}",
                  "its shortest time between two writes" if waits and not fine else None)

    def _pumps(self, now: datetime, step: Mapping[str, Any]) -> None:
        """The hot-water loop runs in its windows and their lead only; the rooms' pump runs where the step heats them."""
        if (found := self._entity(C.CONF_VVC_PUMP_ENTITY)) is not None:
            lead = int(float(self.config.get(C.CONF_VVC_LEAD_MINUTES, C.DEFAULT_VVC_LEAD_MINUTES)))
            windows = str(self.config.get(C.CONF_DHW_WINDOWS, C.DEFAULT_DHW_WINDOWS) or "")
            scheduled = self.config.get(C.CONF_DHW_ENABLED) and self.config.get(C.CONF_DHW_SCHEDULE_ENABLED, C.DEFAULT_DHW_SCHEDULE_ENABLED) and windows
            want = not scheduled or any(inside(step["begin"] + MINUTE * m, windows) for m in range(lead + 1))
            fault = f"{found[1].state} {'inside' if want else 'outside'} {windows}"
            self._say(now, "hot-water loop", None if (found[1].state == "on") is bool(want) else fault)
        if (found := self._entity(C.CONF_SPACE_PUMP_ENTITY)) is not None:
            stands = SPACE in step["duties"] and found[1].state == "off"
            self._say(now, "rooms' pump", "off in a step that heats the rooms" if stands else None)

    def released(self) -> None:
        """After Off and unload each commanded entity stands as it was found, or as the documents hand it back."""
        self._begins = False
        handed = {
            self.config.get(C.CONF_HEAT_PUMP_SWITCH_ENTITY): "on",
            self.config.get(C.CONF_DHW_SETPOINT_ENTITY): float(self.config.get(C.CONF_DHW_SETPOINT, C.DEFAULT_DHW_SETPOINT)),
        }
        for entity, found in self.devices.found.items():
            stands = reading(self.devices.get(entity))
            fine = stands == found or (entity in handed and stands == handed[entity])
            self._say(dt_util.now(), "release", None if fine else f"{entity} left at {stands}, found at {found}")

    def silent_after(self, count: int) -> None:
        """Nothing is commanded once the integration is unloaded: ``count`` commands were made until then."""
        late = sorted({target for _, target, _, _ in self.devices.writes[count:]})
        self._say(dt_util.now(), "after the unload", f"still commands {', '.join(late)}" if late else None)

    def result(self) -> dict[str, Any]:
        writes = Counter(target for _, target, _, _ in self.devices.writes)
        reached, strange = commanded(self.config, list(writes))
        return {
            "writes": dict(writes), "reached": sorted(reached),
            "faults": [f"{text} ({n} min from {self.first[text]})" for text, n in sorted(self.faults.items())]
            + [f"a command to {target}, which no setting in COMMANDS names" for target in strange],
            "refused": sorted(set(self.devices.refused)),
            "idle": sorted(entity for entity in self.stands if entity not in self.devices.found),
            "held": dict(self.held), "judged": dict(self.judged),
        }
