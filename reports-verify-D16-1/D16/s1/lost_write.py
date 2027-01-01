"""D16.M1/M2, holds: a value the device loses after the write (a device restart brings its own value back) while the plan
and its target stand. Metric: minutes until the entity shows the optimizer's value again, of 180, cycles 5 min apart.
Key: the entity's state each cycle. The dedup record is the hold; its release must need no person.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/lost_write.py [--fix]
Expected: valve 180, space pump 180, hot-water pump 180 (75 of them its own demand windows), heat curve 0, supply 0, water set-point 0. Baseline 9b111749. 4-core Linux.
Hooks heatpump_optimizer.mixing_valve:ValveTarget.command, heatpump_optimizer.circulation:command.
Perturbation --fix: the record is dropped where the entity reads another value (in memory) -> 0. Null control: no loss -> 0."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from cells import *  # noqa: F401,F403
import cells, logging
from heatpump_optimizer import mixing_valve
logging.disable(logging.CRITICAL)
c0, t0 = time.process_time(), time.thread_time()
if "--fix" in sys.argv:
    _v = CO.HeatPumpOptimizerCoordinator._command_valve_target

    async def valve(self):
        st = self.hass.states.get("number.valve")
        if self._valve_target.commanded_c is not None and abs(float(st.state) - self._valve_target.commanded_c) > 0.25:
            self._valve_target.commanded_c = None
        return await _v(self)
    CO.HeatPumpOptimizerCoordinator._command_valve_target = valve
    _c = circulation.command

    async def command(hass, entry, config, pump, on, reason, **k):
        e = circulation._ENTITY_OF[pump](circulation.EntryConfig.from_mapping(config)); rec = circulation.commanded(entry)
        if e in rec and hass.states.get(e).state != ("on" if rec[e] else "off"):
            rec.pop(e)
        return await _c(hass, entry, config, pump, on, reason, **k)
    circulation.command = command
LONG = 24


def long_plan():
    return NS(timestamps=[T0 + timedelta(minutes=15 * i) for i in range(LONG)], power_schedule=[0.0, 0.0] + [2.5] * (LONG - 2), dhw_power_schedule=[0.0] * LONG,
              optimal_setpoints=[21.0] * LONG, room_temp_trajectory=[20.8] * LONG, dhw_temp_trajectory=[45.0] * LONG, duty_floor_kw=1.0, solve_band={"planned_min_kw": 1.0, "planned_max_kw": 4.0})


CASES_ = {"valve": (VAL, "number.valve"), "space_pump": ({"space_circulation_pump_entity": "switch.circ"}, "switch.circ"),
          "hot_water_pump": ({"vvc_pump_entity": "switch.vvc", "dhw_windows_enabled": False}, "switch.vvc"), "curve_offset": (OFFS, "number.curve"),
          "supply_switch": ({}, "switch.hp"), "arbiter_water": ({}, "number.water")}
clock = [time.monotonic()]
heat_curve.time = NS(monotonic=lambda: clock[0])
for name, (x, ent) in CASES_.items():
    for lose in (True, False):
        cells.CUR["state"] = "partial"
        c = mk("partial", extra=x, ents=(ent,) if ent not in PUMP else ()); c._optimization_result = long_plan(); own = c.hass.states.get(ent).state
        for m in (0, 5, 10):
            play(c, at(2, m)); clock[0] += 300
        want = val(c, ent)
        if lose:
            c.hass.states.get(ent).state = own
        off = sent = 0
        for m in range(15, 195, 5):
            sent += sum(e == ent for e, _v in play(c, at(2, m))); clock[0] += 300
            off += 5 * (val(c, ent) != want)
        print(f"{name} lose={lose}: optimizer's {want}, device's {own}; now {val(c, ent)}; writes after the loss {sent}")
        print(f"RESULT minutes_off_target_{name}{'' if lose else '_null'}={off} min of 180", flush=True)
footer(c0, t0)
