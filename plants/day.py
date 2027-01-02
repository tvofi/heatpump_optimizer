"""A day by the minute in six houses: run in a tree; prints HOUSE json. usage: day.py <house 0-5> <device lag 0/1>"""
import asyncio, json, logging, os, sys, tempfile, random
from pathlib import Path
from datetime import datetime, timedelta, timezone
tree = Path.cwd(); os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp())
sys.path[:0] = [str(tree / p) for p in ("tests/hastub", "tests", "custom_components")]
import solve_state  # noqa
from harness import FakeEntry, FakeHass, FakeState, learners_of
from homeassistant.util import dt as dt_util
from heatpump_optimizer import heat_curve, pump_arbiter as arb
try:
    from heatpump_optimizer import step_pass as ticks
except ImportError:
    ticks = arb
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
from heatpump_optimizer.optimizer import OptimizationResult
logging.disable(logging.CRITICAL)
H, SEED = int(sys.argv[1]), 7
t0, minute = datetime(2026, 1, 14, 0, 0, tzinfo=timezone.utc), timedelta(minutes=1)
clock = [0.0]; heat_curve.time = type("C", (), {"monotonic": staticmethod(lambda: clock[0])})
THREE, SINGLE = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling"], ["Heating", "DHW (Hot Water)"]
SW, MODE = {"heat_pump_switch_entity": "switch.hp"}, {"heat_pump_mode_entity": "select.mode"}
FREQ = {"compressor_freq_entity": "number.freq", "freq_control_mode": "control"}
CIRC = {"space_circulation_pump_entity": "switch.circ", "vvc_pump_entity": "switch.vvc"}
DIS = {"dhw_legionella_enabled": True, "dhw_legionella_switch_entity": "switch.dis", "dhw_legionella_switch_mode": "control"}
CASES = [
 ("radiators, switch, three modes, frequency, disinfection; Cooling by hand at 10:10", {**SW, **MODE, **FREQ, **DIS}, THREE, [(610, "select.mode", "Cooling")]),
 ("hot water off, switch, three modes, frequency; tank 47 by hand at 10:10", {**SW, **MODE, **FREQ, "dhw_enabled": False}, THREE, [(610, "number.dhw", "47")]),
 ("no switch, three modes; room value by hand at 10:10", {**MODE, **FREQ}, THREE, [(610, "number.space", "31")]),
 ("single duties, switch, circulation; Heating by hand at 10:10", {**SW, **MODE, **CIRC}, SINGLE, [(610, "select.mode", "Heating")]),
 ("two floors, 500 l tank, valve flow, curve topic, circulation; switch off by hand at 10:10", {**SW, **MODE, **CIRC, "two_zone_mode": "on", "buffer_tank_volume": 500.0, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_target": 22.0, "mixing_valve_write_target_kind": "flow", "ecl110_displace_set_topic": "e/set", "ecl110_command_topic": "e/cmd"}, THREE, [(610, "switch.hp", "off")]),
 ("room set-point, switch, no mode select, circulation; tank 47 by hand at 10:10", {**SW, **CIRC, "space_setpoint_unit": "indoor"}, THREE, [(610, "number.dhw", "47")]),
]
name, config, options, person = CASES[H]
rnd = random.Random(SEED)
def plan_of(water):
    out, kinds = [], [(0., 0.), (2.5, 0.), (4., 0.), (0., 2.), (1., 2.), (0., 0.)]
    while len(out) < 100:
        a, b = rnd.choice(kinds)
        out += [(a, b if water else 0.)] * rnd.choice((1, 1, 2, 3, 4))
    return out[:100]
def num(v, lo, hi, st, u): return FakeState(v, unit=u, last_updated=t0 - timedelta(hours=2), attributes={"min": lo, "max": hi, "step": st})
async def main():
    dt_util.freeze(t0)
    st = {"switch.hp": FakeState("off", last_updated=t0 - timedelta(hours=2)), **{f"switch.{k}": FakeState("off") for k in ("circ", "vvc", "dis")},
      "select.mode": FakeState("Heating", last_updated=t0 - timedelta(hours=2), attributes={"options": options}),
      "number.dhw": num("50", 25, 65, 1, "°C"), "number.space": num("21" if H == 5 else "35", 5 if H == 5 else 20, 63, .5, "°C"), "number.valve": num("21", 15, 45, .5, "°C"),
      "number.freq": num("40", 20, 100, 1, "Hz"), "sensor.tank": FakeState("47", unit="°C"), "sensor.indoor": FakeState("21.5", unit="°C"),
      "sensor.outdoor": FakeState("4.0", unit="°C"), "sensor.power": FakeState("0.05", unit="kW")}
    hass = FakeHass(st); sent, now, trace = [], [0], []
    def put(e, text):
        s = hass.states.get(e); f = FakeState(text, last_updated=dt_util.utcnow(), attributes=s.attributes)
        f.last_changed = dt_util.utcnow() if text != s.state else s.last_changed; hass.states.set(e, f)
    async def call(domain, service, data=None, blocking=False, **_k):
        e = data.get("entity_id"); v = data.get("payload", data.get("option", data.get("value", data.get("temperature", service))))
        s = hass.states.get(e) if e else None
        text = {"turn_on": "on", "turn_off": "off"}.get(service, str(v))
        def eq(a, b):
            try: return float(a) == float(b)
            except (TypeError, ValueError): return a == b
        sent.append([now[0], e or data["topic"], text, bool(s is not None and eq(s.state, text))])
        if s is not None: put(e, text)
    hass.services.async_call = call
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home", "frost_hold": False,
      "dhw_setpoint_entity": "number.dhw", "space_setpoint_entity": "number.space", "space_setpoint_unit": "flow", "dhw_temp_entity": "sensor.tank",
      "dhw_tank_volume": 200.0, "dhw_setpoint": 50.0, "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "heat_pump_power_entity": "sensor.power",
      "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0, "staleness_watchdog_enabled": False, "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0,
      "buffer_tank_volume": 0.0, "dhw_enabled": True, "pump_duty_mode": "control", **config}, entry_id=f"h{H}")
    coord = HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data, coord._mode = coord, "auto"
    plan = plan_of(entry.data["dhw_enabled"]); n = len(plan)
    res = OptimizationResult(timestamps=[t0 + 15 * minute * i for i in range(n)], power_schedule=[a for a, _ in plan], dhw_power_schedule=[b for _, b in plan],
      optimal_setpoints=[20. + .5 * (i % 5) for i in range(n)], prices=[1.] * n, room_temp_trajectory=[21.] * (n + 1), slab_temp_trajectory=[23.] * (n + 1),
      predicted_cost=1., baseline_cost=1., predicted_savings=0., savings_percentage=0., status="optimal", heat_pump_on_schedule=[a + b > 0 for a, b in plan],
      displace_schedule=[float(i % 5 - 2) for i in range(n)], valve_target_schedule=[20. + i % 6 for i in range(n)])
    res.duty_floor_kw = 1.0; coord._optimization_result = res
    for hz in range(20, 101, 4):
        for _ in range(40): learners_of(coord).freq_map.observe(float(hz), hz / 20., 20., 100.)
    held, tank = arb.state_for(coord), 47.0
    for m in range(1440):
        now[0], clock[0] = m, clock[0] + 60.; dt_util.freeze(t0 + m * minute + timedelta(seconds=20))
        mode, on = hass.states.get("select.mode").state, hass.states.get("switch.hp").state == "on" or "heat_pump_switch_entity" not in config
        heats = on and ("DHW" in mode or H == 5) and float(hass.states.get("number.dhw").state) > tank
        tank += 12 / 60 if heats else -1.1 / 60
        put("sensor.tank", f"{tank:.1f}"); put("sensor.power", "2.4" if on and (plan[m // 15][0] + plan[m // 15][1]) else "0.05")
        for at, e, v in person:
            if at == m: put(e, v); sent.append([m, "PERSON " + e, v, False])
        if m % 30 == 7:
            await coord._update_current_state(); coord._last_optimization = dt_util.now(); coord._cut_action(); coord._overlay_boost(); await coord._apply_action()
            async with held.tail_lock: await held.run_tail(coord._async_step_tail)
        else:
            if getattr(held.wiring, "row", None) is None: await arb.apply(coord, dt_util.now())
            if held.wiring is not None: await ticks.supply_tick(held, held.wiring, dt_util.now())
        trace.append([plan[m // 15], *(hass.states.get(e).state for e in ("switch.hp", "select.mode", "number.dhw", "number.space", "number.freq", "switch.circ")), round(tank, 1)])
    print("HOUSE " + json.dumps({"name": name, "sent": sent, "trace": trace, "warm": None}))
asyncio.run(main())
