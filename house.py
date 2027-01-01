"""One house over the real coordinator: H hours, minute ticks, a tail each 15/30 min; the device misbehaves as told.
usage: house.py <scenario> [hours]   (cwd = tree)"""
import asyncio, os, sys, logging, tempfile, collections
from datetime import datetime, timedelta, timezone
from pathlib import Path
tree = Path.cwd(); os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = [str(tree / p) for p in ("tests/hastub", "tests", "custom_components")]
import solve_state  # noqa
from harness import FakeEntry, FakeHass, FakeState, learners_of
from homeassistant.util import dt as dt_util
from heatpump_optimizer import heat_curve, pump_arbiter as arb
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.optimizer import OptimizationResult
logging.disable(logging.CRITICAL)
try:
    from heatpump_optimizer import write_door as _door      # its day runs on the system clock from 79054b2fd0 on
    if hasattr(_door, "time"):
        _door.time = type("W", (), {"time": staticmethod(lambda: dt_util.utcnow().timestamp())})
except ImportError:
    pass
SC = sys.argv[1]; HOURS = int(sys.argv[2]) if len(sys.argv) > 2 else 24
t0, minute = datetime(2026, 1, 14, 12, tzinfo=timezone.utc), timedelta(minutes=1)
clock = [0.0]
heat_curve.time = type("C", (), {"monotonic": staticmethod(lambda: clock[0])})


def num(v, lo, hi, st, u):
    return FakeState(v, unit=u, last_updated=t0 - timedelta(hours=2), attributes={"min": lo, "max": hi, "step": st})


ST = {"switch.hp": FakeState("off", last_updated=t0 - timedelta(hours=2)), "switch.circ": FakeState("off"), "switch.vvc": FakeState("off"),
      "select.mode": FakeState("Heating", last_updated=t0 - timedelta(hours=2), attributes={"options": ["Heating", "DHW (Hot Water)", "Heating + DHW"]}),
      "number.dhw": num("50", 25, 65, 1, "°C"), "number.space": num("35", 20, 63, .5, "°C"), "number.valve": num("21", 15, 45, .1, "°C"),
      "number.freq": num("40", 20, 100, 1, "Hz"), "number.curve": num("0", -9, 9, 1, "K"),
      "sensor.tank": FakeState("52" if SC.startswith("cut_") else "42", unit="°C"), "sensor.indoor": FakeState("20.5", unit="°C"), "sensor.outdoor": FakeState("2.0", unit="°C"),
      "sensor.power": FakeState("0.05", unit="kW"),
      "climate.valve": FakeState("heat", last_updated=t0, attributes={"min_temp": 15, "max_temp": 45, "target_temp_step": 0.5, "temperature": 21, "current_temperature": 20.0})}
VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_target": 22.0, "ecl110_displace_set_topic": "e/set"}
CURVE = {"heat_curve_displace_entity": "number.curve", "heat_curve_target_kind": "offset"}
CFG = {"curve_raises": CURVE, "curve_ok": CURVE, "valve_reverts": VALVE, "valve_reverts_still": VALVE,
       "curve_refused": CURVE, "supply_refused": {"ecl110_displace_set_topic": "e/set"}, "circ_refused": {"vvc_pump_entity": "switch.vvc", "ecl110_displace_set_topic": "e/set"},
       "slot_refused": {"pump_duty_mode": "control", "ecl110_displace_set_topic": "e/set"}, "mode_refused": {"pump_duty_mode": "control", "ecl110_displace_set_topic": "e/set"},
       "valve_person": {**VALVE, "mixing_valve_write_entity": "climate.valve"}, "valve_person_quiet": {**VALVE, "mixing_valve_write_entity": "climate.valve"}, "valve_person_knob": {**VALVE, "mixing_valve_write_entity": "climate.valve"},
       "cut_ok": {"ecl110_displace_set_topic": "e/set"}, "cut_refused": {"ecl110_displace_set_topic": "e/set"}, "cut_late": {"ecl110_displace_set_topic": "e/set"},
       "vvc_motion": {"vvc_pump_entity": "switch.vvc", "ecl110_displace_set_topic": "e/set"}}[SC]


def climate(hass, target, current, user):
    from types import SimpleNamespace
    f = FakeState("heat", last_updated=dt_util.utcnow(), attributes={"min_temp": 15, "max_temp": 45, "target_temp_step": 0.5, "temperature": target, "current_temperature": current})
    f.context = SimpleNamespace(user_id=user, id="x", parent_id=None)
    old = hass.states.get("climate.valve")
    hass.states.set("climate.valve", f)
    for ids, heard in list(getattr(hass, "state_listeners", None) or []):   # the bus
        if "climate.valve" in ids:
            heard(SimpleNamespace(data={"entity_id": "climate.valve", "old_state": old, "new_state": f}))


async def main():
    dt_util.freeze(t0)
    hass, sent, now, back = FakeHass(dict(ST)), [], [0], {}

    async def call(domain, service, data=None, blocking=False, **_k):
        e = data.get("entity_id")
        v = data.get("payload", data.get("option", data.get("value", data.get("temperature", service))))
        sent.append((now[0], e or data["topic"], v))
        s = hass.states.get(e) if e else None
        if e and {"curve_refused": "number.curve", "supply_refused": "switch.hp", "circ_refused": "switch.vvc", "slot_refused": "number.dhw", "mode_refused": "select.mode"}.get(SC) == e:
            raise TimeoutError("refused")
        if SC == "cut_refused" and e == "switch.hp" and service == "turn_off":
            raise TimeoutError("refused")
        if e == "climate.valve":
            climate(hass, v, 20.0, None)
            return
        if s is not None:
            if SC.startswith("valve_reverts") and e == "number.valve":
                back[e] = (now[0] + 1, "21")
            f = FakeState({"turn_on": "on", "turn_off": "off"}.get(service, str(v)), last_updated=dt_util.utcnow(), attributes=s.attributes)
            f.last_changed = dt_util.utcnow() if f.state != s.state else s.last_changed
            hass.states.set(e, f)
        if SC == "cut_late" and e == "switch.hp" and service == "turn_off":
            raise TimeoutError("the cloud answered late")
        if SC == "curve_raises" and e == "number.curve":
            raise TimeoutError("the cloud answered late")
    hass.services.async_call = call
    if SC.startswith("cut_"):   # the stub closes background work; the cut is background work
        hass.async_create_task = lambda coro, name=None, eager_start=True: asyncio.ensure_future(coro)
    entry = FakeEntry(data={
        "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "frost_hold": False,
        "heat_pump_switch_entity": "switch.hp", "heat_pump_mode_entity": "select.mode", "dhw_setpoint_entity": "number.dhw", "space_setpoint_entity": "number.space",
        "space_setpoint_unit": "flow", "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0, "dhw_setpoint": 50.0, "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor", "heat_pump_power_entity": "sensor.power", "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0,
        "staleness_watchdog_enabled": False, "pump_duty_mode": "observe", "buffer_tank_volume": 0.0, "dhw_enabled": True, **CFG}, entry_id="p")
    c = HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data, c._mode = c, "auto"
    n = HOURS * 4 + 2
    valve = [22.0 + 0.1 * (i % 2) if SC == "valve_reverts" else 22.0 for i in range(n)]
    r = OptimizationResult(
        timestamps=[t0 + 15 * minute * i for i in range(n)], power_schedule=[2.0] * n, dhw_power_schedule=[0.0] * n, optimal_setpoints=[21.0] * n,
        prices=[1.0] * n, room_temp_trajectory=[21.0] * (n + 1), slab_temp_trajectory=[23.0] * (n + 1), predicted_cost=1.0, baseline_cost=1.0,
        predicted_savings=0.0, savings_percentage=0.0, status="optimal", heat_pump_on_schedule=[True] * n, displace_schedule=[2.0] * n, valve_target_schedule=valve)
    r.duty_floor_kw = 1.0
    c._optimization_result = r
    held = arb.state_for(c)
    for m in range(HOURS * 60):
        now[0], clock[0] = m, clock[0] + 60
        dt_util.freeze(t0 + m * minute)
        for e, (at, v) in list(back.items()):
            if m >= at:
                s = hass.states.get(e)
                hass.states.set(e, FakeState(v, last_updated=dt_util.utcnow(), attributes=s.attributes))
                back.pop(e)
        if SC == "vvc_motion" and m % 120 in (47, 57):   # the household's motion automation: on, and its own off 10 min later
            hass.states.set("switch.vvc", FakeState("on" if m % 120 < 50 else "off", last_updated=dt_util.utcnow()))
        if SC.startswith("valve_person") and m == 50:
            climate(hass, 30.0, 20.0, None if SC == "valve_person_knob" else "someone")      # a person sets 30 in the dashboard, or at the thermostat itself
        if SC == "valve_person" and m == 53:
            climate(hass, 30.0, 20.1, None)           # the thermostat reports its next room reading
        if m % 30 == 0:
            await c._update_current_state()
            c._last_optimization = dt_util.now()
            c._cut_action(); c._overlay_boost()
            await c._apply_action()
            async with held.tail_lock:
                await held.run_tail(c._async_step_tail)
        await arb.apply(c, dt_util.now())
        if held.wiring is not None:
            await arb.supply_tick(held, held.wiring, dt_util.now())
        if SC.startswith("cut_") and 46 <= m < 50:   # four warm readings of the room, a minute apart
            from types import SimpleNamespace
            from heatpump_optimizer import early_cutoff as ec
            f = FakeState(str(24 + m / 100), unit="°C", last_updated=dt_util.utcnow())
            for ids, heard in list(getattr(hass, "state_listeners", None) or []):
                if "sensor.indoor" in ids:
                    heard(SimpleNamespace(data={"entity_id": "sensor.indoor", "old_state": None, "new_state": f}))
            for _ in range(50):
                await asyncio.sleep(0.001)
            k = ec.state_for(c)
            if m == 46:
                i = c.arbiter_inputs()
                print("  why", ec._exempt(i, k.wiring.boosts, dt_util.now()), "duty", arb.step_duty(i.plan, dt_util.now()), "limit", ec.threshold(i, dt_util.now()),
                      "room", k.room, "listeners", [x for x, _ in getattr(hass, "state_listeners", [])], "action", i.action)
            print("  cut", m, hass.states.get("switch.hp").state, "booked", k.cut_this_cycle, "count", k.count, "held", k.last_held, "departed", k.departed(), "frozen", c._learning_frozen())
    k = collections.Counter(e for _, e, _v in sent)
    print(SC, f"hours={HOURS}", dict(k))
    tgt = {"slot_": "number.dhw", "mode_": "select.mode", "suppl": "switch.hp", "circ_": "switch.vvc", "curve": "number.curve", "valve": "climate.valve" if "person" in SC else "number.valve", "vvc_m": "switch.vvc", "cut_o": "switch.hp", "cut_r": "switch.hp", "cut_l": "switch.hp"}[SC[:5]]
    print("  first:", [(m, v) for m, e, v in sent if e == tgt][:14])
asyncio.run(main())
