"""Half-hour cycles of the real coordinator for many kinds of house, a restart in the middle: all it publishes, keeps and learns.

    python3 p9_cycles.py <tree> <out.jsonl> [part of a name]      then   python3 p9_cycles.py compare <base.jsonl> <head.jsonl>
    ... --save stores.json    at the end every learner gets a learned value and the tree writes its own stores
    ... --inputs asked.jsonl  what every solve is given, one row a solve
    ... --tick seconds        what the integration's own clock moves each time it is read (0.001): the computer's speed is no input of a comparison
    ... --open stores.json    the first start finds those stores: an update, where another tree wrote them

The rooms cool, the switch follows the plan's commands and the meter the switch, the tank (where one is read) cools, a reading goes missing now and then.
Group: r13-one-engine-end."""
import asyncio
import importlib
import json
import logging
import sys
import time
from collections import defaultdict
from dataclasses import fields, is_dataclass
from datetime import datetime, timedelta, timezone


def flat(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from flat(v, f"{path}/{k}")
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            yield from flat(v, f"{path}[{i}]")
    else:
        yield path, value


if sys.argv[1] == "compare":
    a, b = ({(r["name"], r["cycle"]): r for r in map(json.loads, open(f))} for f in sys.argv[2:4])
    print("rows", len(a), len(b), "only in one:", sorted(set(a) ^ set(b))[:6])
    moved, houses, figures = defaultdict(list), set(), 0
    for key in sorted(set(a) & set(b), key=str):
        x, y = dict(flat(a[key]["all"])), dict(flat(b[key]["all"]))
        figures += len(y)
        for path in sorted(set(x) | set(y)):
            if repr(x.get(path, "-")) != repr(y.get(path, "-")):
                houses.add(key[0])
                short = "/".join(p for p in "".join(ch for ch in path if not ch.isdigit()).replace("[]", "").split("/") if p)
                moved[short].append((key, path, x.get(path, "-"), y.get(path, "-")))
    print("figures", figures, "houses with a difference", len(houses), "of", len({k[0] for k in a}))
    for name in sorted(houses):
        print("  house:", name)
    for short, rows in sorted(moved.items(), key=lambda kv: -len(kv[1])):
        key, path, x, y = rows[0]
        print(f"{len(rows):6d} in {len({r[0][0] for r in rows}):3d} houses  {short}  e.g. {key[0]} cycle {key[1]}: {str(x)[:90]} -> {str(y)[:90]}")
    sys.exit()

from lib import use  # noqa: E402

tree, out = sys.argv[1:3]
options = {name: sys.argv[sys.argv.index(name) + 1] for name in ("--save", "--open", "--inputs", "--tick") if name in sys.argv}
pick = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else ""
label = use(tree)
logging.disable(logging.CRITICAL)
from harness import EndedTask, FakeEntry, FakeHass, FakeState, learners_of  # noqa: E402
from homeassistant.helpers import storage  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer as integration  # noqa: E402
from heatpump_optimizer import coordinator as cm, zone_answers as za  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

START = datetime(2026, 1, 15, 20, 0, tzinfo=timezone.utc) + timedelta(hours=4) * ("--open" in options)
FOUND, KEPT = json.load(open(options["--open"])) if "--open" in options else {}, {}
SHELVES = [n for n in vars(storage) if n.startswith("_") and n.isupper() and isinstance(vars(storage)[n], dict)]
CYCLES, RESTART = 7, 4
LOST = {("sensor.low", 2), ("sensor.b", 3), ("sensor.b", 4), ("sensor.tank", 5)}  # a reading that is missing at a cycle
ROOMS = ["sensor.a", "sensor.b", "sensor.c"]
A = za.ZoneAnswer
TWO = {"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12}


def kinds(**z):
    return {"zone_emitters": {zone: [{"kind": k} for k in ks] for zone, ks in z.items()},
            "upper_floor_emitter": next(iter(z.values()))[0], "lower_floor_emitter": list(z.values())[-1][0]}


def stated(*spec):
    return [{"group_id": f"g{i}", "label": f"g{i}", "rooms": [ROOMS[i]], "thermal_mass_kwh_per_k": 2.0 + i, "ua_share": 1.0 + 0.5 * i, "emitter_share": float(kind != "none"),
             "emitter_kind": "slab" if kind == "slab" else "direct", "slab_mass_kwh_per_k": 4.0 * (kind == "slab"), "slab_transfer_kw_per_k": 0.4 * (kind == "slab"),
             "adjacency": [[f"g{(i + 1) % len(spec)}", 0.1 + 0.05 * i]], "sensor_entity": ROOMS[i]} for i, kind in enumerate(spec)]


MIX = [A("Down", ("sensor.a",), "slab", 60.0), A("Up", ("sensor.b",), "direct", 50.0, 1.4)]
THREE = [*MIX, A("Cellar", ("sensor.c",), "none", 30.0, 0.6, 12.0)]
OWN = [A("a", ("sensor.a",), "direct", 30.0, 1.0, 21.0, 17.0), A("b", ("sensor.b",), "direct", 50.0, 1.4, 22.0, 19.5), A("c", ("sensor.c",), "direct", 40.0)]
BOTH = [A("a", ("sensor.a",), "slab", 60.0), A("b", ("sensor.b",), "slab", 50.0)]
LOW = {"lower_floor_temp_entity": "sensor.low"}
HOUSES = {
    "one zone floor": (kinds(house=["floor"]), None), "one zone radiators": (kinds(house=["radiators"]), None),
    "two floors rad/floor": ({**TWO, **LOW, **kinds(upper=["radiators"], lower=["floor"])}, None),
    "two floors rad/floor, lower unread": ({**TWO, **kinds(upper=["radiators"], lower=["floor"])}, None),
    "two floors floor/floor": ({**TWO, **LOW, **kinds(upper=["floor"], lower=["floor"])}, None),
    "1z editor floor+radiators": ({}, MIX), "1z editor floor+radiators+none": ({}, THREE), "1z editor radiators x3, own nights": ({}, OWN),
    "2f editor floor+radiators": ({**TWO, **LOW}, MIX), "2f editor floor+radiators+none": ({**TWO, **LOW}, THREE), "2f editor floors x2": ({**TWO, **LOW}, BOTH),
    "1z stated slab+direct": ({"zone_groups": stated("slab", "direct")}, None), "2f stated x3 one unheated": ({**TWO, "zone_groups": stated("direct", "slab", "none")}, None),
    "1z editor floor+radiators, no indoor sensor": ({"indoor_temp_entity": None}, MIX), "2f editor floor+radiators, no indoor sensor": ({**TWO, **LOW, "indoor_temp_entity": None}, MIX),
    "1z stated, one unread": ({"zone_groups": [{k: v for k, v in g.items() if i < 1 or k not in ("sensor_entity", "rooms")} for i, g in enumerate(stated("slab", "direct"))]}, None),
}
TANKS = {
    "no valve, 35 l": {"buffer_tank_volume": 35.0},
    "valve, 300 l read": {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0, "buffer_tank_temp_entity": "sensor.tank"},
    "valve, 300 l unread": {"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0},
    "valve set by us, 300 l read": {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_write_target_kind": "room", "buffer_tank_volume": 300.0,
                                    "buffer_tank_temp_entity": "sensor.tank"},
}


class Worker:
    """The solve runs in this process, so a plan is the same plan at every load."""

    def run(self, fn, args, *_more, **_kw):
        return fn(*args)


class Hass(FakeHass):
    """Keeps what a coordinator spawns to restore its session, for the probe to run after the constructor."""

    def __init__(self):
        super().__init__()
        self.restores = []

    def async_create_task(self, coro, name=None, eager_start=True):
        if getattr(coro, "__name__", "") != "restore_session":
            return super().async_create_task(coro)
        self.restores.append(coro)
        return EndedTask()


def plain(value):
    if is_dataclass(value) and not isinstance(value, type):
        return {f.name: plain(getattr(value, f.name)) for f in fields(value)}
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items() if "solve_time" not in str(k)}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, (set, frozenset)):
        return sorted(map(str, value))
    if hasattr(value, "tolist"):
        return value.tolist()
    return value if isinstance(value, (int, float, str, bool, type(None))) else type(value).__name__ if " at 0x" in str(value) else str(value)


def entities_of(hass, entry):
    found = []
    for platform in integration.PLATFORM_LIST:
        asyncio.run(importlib.import_module(f"heatpump_optimizer.{platform}").async_setup_entry(hass, entry, found.extend))
    return found


def shown(entities):
    got = {}
    for e in entities:
        name = getattr(e, "entity_id", None) or getattr(e, "_attr_unique_id", None) or type(e).__name__
        try:
            state = e.native_value if hasattr(e, "native_value") else e.is_on if hasattr(e, "is_on") else getattr(e, "native_target_temperature", None)
            got[str(name)] = [plain(state), plain(dict(getattr(e, "extra_state_attributes", None) or {}))]
        except Exception as err:  # noqa: BLE001 - what an entity raises is what it shows
            got[str(name)] = f"{type(err).__name__}: {err}"
    return got


def house(name, cfg):
    for shelf in SHELVES:
        vars(storage)[shelf].clear()
        vars(storage)[shelf].update(FOUND.get(name, {}).get(shelf, {}))
    hass = Hass()
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.room", "outdoor_temp_entity": "sensor.out",
                            "room_temperature_entities": ROOMS, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0, "heat_pump_power_entity": "sensor.power",
                            "heat_pump_switch_entity": "switch.hp", **cfg})

    def made():
        coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
        entry.runtime_data = coord
        while hass.restores:
            asyncio.run(hass.restores.pop(0))

        async def nothing(*_args, **_kw):
            return None
        coord._fetch_tibber_prices = coord._fetch_weather_forecast = coord._fetch_solar_forecast = nothing
        return coord, entities_of(hass, entry)

    coord, entities, on, turned = None, None, True, START - timedelta(hours=10)
    for i in range(CYCLES):
        now = START + timedelta(minutes=30 * i)
        dt_util.freeze(now)
        for entity, state, unit in (("sensor.room", 20.4 - 0.05 * i, "°C"), ("sensor.out", -3.0, "°C"), ("sensor.low", 20.1 - 0.05 * i, "°C"), ("sensor.a", 20.6 - 0.05 * i, "°C"),
                                    ("sensor.b", 20.0 - 0.1 * i, "°C"), ("sensor.c", 12.0 + 0.05 * i, "°C"), ("sensor.tank", 31.0 - 1.1 * i, "°C"), ("sensor.power", 1.4 * (on and i > 0), "kW"),
                                    ("sensor.dhw", 50.0 - 0.5 * i, "°C"), ("number.valve", 21.0, "°C")):
            state = "unavailable" if (entity, i) in LOST else state
            hass.states.set(entity, FakeState(str(round(state, 3)) if isinstance(state, float) else state, last_updated=now, last_reported=now,
                                              attributes={"unit_of_measurement": unit} if unit else {}))
        hass.states.set("switch.hp", FakeState("on" if on else "off", last_updated=turned, last_reported=now))
        if i in (0, RESTART):
            coord, entities = made()
        hour = now.replace(minute=0)
        coord._prices = [{"total": round(0.6 + 0.5 * (h % 12) / 12, 4), "level": "NORMAL", "starts_at": (START + timedelta(hours=h - 2)).isoformat()} for h in range(52)]
        coord._weather_forecast = [{"datetime": (hour + timedelta(hours=h)).isoformat(), "temperature": -4.0 + 0.2 * (h % 7), "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        wind()
        before = len(hass.services.calls)
        data = asyncio.run(coord._async_update_data())
        coord.data = data
        coord.last_update_success = True
        for call in hass.services.calls[before:]:
            if call[0] == "switch" and call[1] in ("turn_on", "turn_off") and (call[1] == "turn_on") is not on:
                on, turned = not on, now
        yield {"name": name, "cycle": i, "all": {
            "data": plain(data), "state": plain(coord._ctx._current_state), "calls": plain([(c[0], c[1], c[2]) for c in hass.services.calls[before:]]), "entities": shown(entities),
            "learners": json.loads(json.dumps(plain(learners_of(coord).payload()))), "disk": {k: json.loads(v) for k, v in storage._DISK.items()}}}
    if "--save" in options:
        held = learners_of(coord)
        held._apply_house_scale(1.25)
        held.house_heat_loss_samples = 300
        for k, zone in enumerate(list(held.splits)):
            held._apply_split(zone, held.splits[zone]._replace(ratio=(0.7, 1.35, 1.1)[k % 3], samples=200))
        asyncio.run(held.async_save())
        KEPT[name] = {shelf: dict(vars(storage)[shelf]) for shelf in SHELVES}


class Clock:
    """The time module as the integration sees it, its monotonic clock moved by reading it."""

    def __init__(self, tick):
        self.now, self.tick = 1000.0, tick

    def __getattr__(self, name):
        return getattr(time, name)

    def monotonic(self):
        self.now += self.tick
        return self.now


CLOCK = Clock(float(options.get("--tick", 0.001)))


def wind():
    for name, module in list(sys.modules.items()):
        if name.startswith("heatpump_optimizer") and module is not None:
            for held in ("time", "_time_mod"):
                if getattr(module, held, None) is time:
                    setattr(module, held, CLOCK)


worker = Worker()
cm._ensure_worker = lambda: worker
ASKED = open(options["--inputs"], "w") if "--inputs" in options else None


def solved(fn, args, cancelled=None):
    if ASKED:
        ASKED.write(json.dumps({"fn": fn.__name__, "args": plain([vars(a) if hasattr(a, "__dict__") and not is_dataclass(a) else a for a in args])}, default=str) + "\n")
        ASKED.flush()
    return fn(*args)


cm._run_in_process = solved
with open(out, "w") as handle:
    for n, (hname, (extra, answers)) in enumerate(HOUSES.items()):
        for m, (tname, tank) in enumerate(TANKS.items()):
            if m > 1 and n not in (2, 5, 6, 9, 11):
                continue
            wet = (n + m) % 2
            at = f"{hname} | {tname} | {'dhw' if wet else 'dry'}"
            if pick not in at:
                continue
            cfg = {**tank, **extra, **({"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.dhw"} if wet else {"dhw_enabled": False, "dhw_tank_volume": 0.0})}
            last, seen = None, []
            try:
                if answers is not None:
                    told = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": ROOMS, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0, **cfg}
                    cfg["zone_groups"] = za.build_groups(answers, told, ThermalParameters.from_config(told))
                for row in house(at, cfg):
                    last = row
                    seen.append((row["all"]["data"], row["all"]["state"]))
                    handle.write(json.dumps(row) + "\n")
                handle.flush()
                print(label, at, "| status", last["all"]["data"].get("optimization_status"), "| stores", len(last["all"]["disk"]), "| first kW by cycle, tank",
                      [(round(float((d.get("current_action") or {}).get("power") or 0.0), 2), round(float(s.get("buffer_tank_temperature") or 0.0), 1)) for d, s in seen], "|",
                      {k: v for k, v in last["all"]["learners"].items() if "samples" in k and v}, "| frozen", last["all"]["data"].get("learner_freeze_reason"),
                      "| scale", last["all"]["learners"].get("house_heat_loss_scale"), last["all"]["learners"].get("zone_loss_ratios") or last["all"]["learners"].get("lower_floor_loss_ratio"), flush=True)
            except Exception as err:  # noqa: BLE001 - a house that raises is a result
                import traceback
                print(label, at, "RAISED", type(err).__name__, err, traceback.format_exc().splitlines()[-3:], flush=True)
if "--save" in options:
    json.dump(KEPT, open(options["--save"], "w"))
print("END", label)
