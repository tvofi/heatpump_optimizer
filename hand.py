"""One house over the real coordinator: H hours, minute ticks, a tail each 15/30 min; the device misbehaves as told.
usage: hand.py <output> <case> [hours]   (cwd = tree)
outputs: thermostat valve curve dhw space circ.  The event is at minute 50, and names no user.
cases: none | lost (the first write never arrives) | cut_old, cut_default (away from 50 to 53, back with the value before, or its default)
  | reboot_old, reboot_default (the same without ever reading unavailable) | drift (falls back a minute after each write)
  | blip_hand (away from 50 to 51, back with our value, by hand at 55)
  | s:<minute>=<what>,... a script: away | unknown | ours | old | default | hand | person (by hand, signed in) | crash (Home Assistant comes
    back without a stop: a fresh coordinator on the stored data) | reload (the same after the orderly stop)
  | drift_moves (the same while the target moves 0.1 K each step)
  | hand_soon, hand_soon_before (by hand a minute after the write) | clamp (the device keeps another value than it was sent, and states no limit) | hand | hand_before (set by hand to the value it had before)"""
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
OUT, CASE = sys.argv[1:3]; HOURS = int(sys.argv[3]) if len(sys.argv) > 3 else 12
SC = "x"
#            entity, before, default, by hand, kept by a device that limits it
DEV = {"thermostat": ("climate.valve", 21.0, 18.0, 26.0, 21.5), "valve": ("number.valve", 21.0, 18.0, 26.0, 21.5), "curve": ("number.curve", 1.0, 0.0, -3.0, 1.5),
       "dhw": ("number.dhw", 45.0, 40.0, 55.0, 48.0), "space": ("number.space", 32.0, 25.0, 45.0, 33.0), "circ": ("switch.circ", "off", "off", "off", None)}
E, BEFORE, DEFAULT, HAND, KEPT = DEV[OUT]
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
DUTY = {"pump_duty_mode": "control", "ecl110_displace_set_topic": "e/set"}
CFG = {"curve_raises": CURVE, "curve_ok": CURVE, "valve_reverts": VALVE, "valve_reverts_still": VALVE,
       "curve_refused": CURVE, "supply_refused": {"ecl110_displace_set_topic": "e/set"}, "circ_refused": {"vvc_pump_entity": "switch.vvc", "ecl110_displace_set_topic": "e/set"},
       "slot_refused": {"pump_duty_mode": "control", "ecl110_displace_set_topic": "e/set"}, "mode_refused": {"pump_duty_mode": "control", "ecl110_displace_set_topic": "e/set"},
       "valve_person": {**VALVE, "mixing_valve_write_entity": "climate.valve"}, "valve_person_quiet": {**VALVE, "mixing_valve_write_entity": "climate.valve"}, "valve_person_knob": {**VALVE, "mixing_valve_write_entity": "climate.valve"},
       "cut_ok": {"ecl110_displace_set_topic": "e/set"}, "cut_refused": {"ecl110_displace_set_topic": "e/set"}, "cut_late": {"ecl110_displace_set_topic": "e/set"},
       "x": {"thermostat": {**VALVE, "mixing_valve_write_entity": "climate.valve"}, "valve": VALVE, "curve": CURVE, "dhw": DUTY, "space": DUTY,
             "circ": {"space_circulation_pump_entity": "switch.circ", "ecl110_displace_set_topic": "e/set"}}[OUT]}[SC]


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

    from types import SimpleNamespace

    def put(value, e=E, lost=False, user=None):
        """The entity reports ``value``; no user is named. Every listener hears it."""
        old = hass.states.get(e)
        attrs = dict(old.attributes)
        if e.startswith("climate") and not lost:
            text, attrs["temperature"] = "heat", value
        else:
            text = (lost if isinstance(lost, str) else "unavailable") if lost else str(value)
        f = FakeState(text, last_updated=dt_util.utcnow(), attributes=attrs, unit=attrs.get("unit_of_measurement"))
        f.last_changed = dt_util.utcnow() if text != old.state else old.last_changed
        f.context = SimpleNamespace(user_id=user, id="x", parent_id=None)
        hass.states.set(e, f)
        for ids, heard in list(getattr(hass, "state_listeners", None) or []):
            if e in ids:
                out = heard(SimpleNamespace(data={"entity_id": e, "old_state": old, "new_state": f}))
                if asyncio.iscoroutine(out):
                    asyncio.ensure_future(out)
    put(BEFORE)
    dropped = []
    seen = {"before": None, "held": False, "away": False, "at": 0}   # what a rule may know: the value before our write, held past the grace, away since

    def shows(e=E):
        st = hass.states.get(e)
        return None if st.state in ("unavailable", "unknown") else st.attributes["temperature"] if e.startswith("climate") else st.state if e.startswith("switch") else float(st.state)

    async def call(domain, service, data=None, blocking=False, **_k):
        e = data.get("entity_id")
        v = data.get("payload", data.get("option", data.get("value", data.get("temperature", {"turn_on": "on", "turn_off": "off"}.get(service, service)))))
        sent.append((now[0], e or data["topic"], v, shows() if e == E else None))
        if e is None or hass.states.get(e) is None or hass.states.get(e).state == "unavailable":
            return
        if e == E:
            if v != seen.get("sent"):
                seen.update(before=shows(), sent=v)
            seen.update(held=False, away=False, at=now[0])
            if CASE == "lost" and not dropped:
                dropped.append(1)
                return
            if CASE.startswith("drift"):
                back[e] = (now[0] + int(os.environ.get("BACK", "1")), BEFORE)
            put(KEPT if CASE == "clamp" and KEPT is not None else v)
        else:
            put(v, e)
    hass.services.async_call = call
    RULE = os.environ.get("RULE")
    if RULE:
        # A: the value before our write is a loss, any other is someone's.  B: a value shown past the grace and gone without the entity
        # having been away is someone's.  C: both must say loss, or the entity was away.  D: A, or the entity was away.
        from heatpump_optimizer import write_record as wr
        due = wr.Standing.resend

        def resend(self, state, reading, tolerance, at):
            num = {"on": 1.0, "off": 0.0}
            b = num.get(seen["before"], seen["before"])
            if reading is not None and self.written is not None and abs(reading - self.written) > tolerance and at - self.written_at >= wr.HELD_GRACE_S:
                old = b is not None and abs(reading - b) <= tolerance
                lost = {"A": old, "B": seen["away"] or not seen["held"], "C": seen["away"] or (old and not seen["held"]), "D": seen["away"] or old}[RULE]
                if not lost:
                    self.theirs = True
            return due(self, state, reading, tolerance, at)
        wr.Standing.resend = resend
    if True:   # the stub closes background work; the cut is background work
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
    valve = [22.0 + 0.1 * (i % 2) if SC == "valve_reverts" else 22.0 + 0.1 * (i % 2) if CASE == "drift_moves" else 22.0 for i in range(n)]
    r = OptimizationResult(
        timestamps=[t0 + 15 * minute * i for i in range(n)], power_schedule=[2.0] * n, dhw_power_schedule=[0.0] * n, optimal_setpoints=[21.0] * n,
        prices=[1.0] * n, room_temp_trajectory=[21.0] * (n + 1), slab_temp_trajectory=[23.0] * (n + 1), predicted_cost=1.0, baseline_cost=1.0,
        predicted_savings=0.0, savings_percentage=0.0, status="optimal", heat_pump_on_schedule=[True] * n, displace_schedule=[2.0] * n, valve_target_schedule=valve)
    r.duty_floor_kw = 1.0
    c._optimization_result = r
    held = arb.state_for(c)
    SCRIPT = dict((int(a), b) for a, b in (x.split("=") for x in CASE[2:].split(","))) if CASE.startswith("s:") else {}
    for m in range(HOURS * 60):
        now[0], clock[0] = m, clock[0] + 60
        dt_util.freeze(t0 + m * minute)
        for e, (at, v) in list(back.items()):
            if m >= at:
                put(v, e)
                back.pop(e)
        if shows() is None:
            seen["away"] = True
        elif "sent" in seen and now[0] - seen["at"] >= int(os.environ.get("HOLD", "2")) and str(shows()) in (str(seen["sent"]), str(float(seen["sent"])) if not isinstance(seen["sent"], str) else ""):
            seen["held"] = True
        if m == 1 and CASE.startswith("hand_soon"):
            put(HAND if CASE == "hand_soon" else BEFORE)
        ev = {"hand": HAND, "hand_before": BEFORE, "reboot_old": BEFORE, "reboot_default": DEFAULT}.get(CASE)
        if m == 50 and ev is not None:
            put(ev)
        what = SCRIPT.get(m)
        if what in ("crash", "reload"):
            if what == "reload":
                from heatpump_optimizer import off_restore
                await off_restore.async_let_go(hass, entry, c.effective_config, "stop")
            getattr(hass, "state_listeners", []).clear(); hass.data.clear()
            entry = FakeEntry(data=dict(entry.data), entry_id="p")
            c = HeatPumpOptimizerCoordinator(hass, entry)
            entry.runtime_data, c._mode, c._optimization_result = c, "auto", r
            held = arb.state_for(c)
        elif what in ("away", "unknown"):
            put(None, lost="unavailable" if what == "away" else "unknown")
        elif what:
            put({"ours": seen["sent"], "old": BEFORE, "default": DEFAULT, "hand": HAND, "person": HAND}[what], user="someone" if what == "person" else None)
        if CASE == "blip_hand" and m in (50, 51, 55):
            if m == 50:
                blip = shows()
                put(None, lost=True)
            else:
                put(blip if m == 51 else HAND)
        if m == 50 and CASE.startswith("cut_"):
            put(None, lost=True)
        if m == 53 and CASE.startswith("cut_"):
            put(BEFORE if CASE == "cut_old" else DEFAULT)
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
        for _ in range(3):
            await asyncio.sleep(0)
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
    mine = [x[0:1] + x[2:] for x in sent if x[1] == E]
    first = mine[0] if mine else None
    later = [x for x in mine if x[0] >= (1 if CASE in ("lost", "drift", "drift_moves", "clamp", "hand_soon", "hand_soon_before") else min(SCRIPT, default=50))]
    print(f"{OUT:10} {CASE:44} calls {len(mine):3} first {str(first):22} after the event {len(later):3} {str([x[:2] for x in later[:4]]):44} ends at {shows()}")


asyncio.run(main())
