"""The two trees' plans with the new keys unset, and the spike's limits with them set, on the real coordinator.

Run: python3 arms.py REPO null|limits   (null: compare the output of two trees; limits, relief: the spike alone)
"""
import sys
REPO, ARM = sys.argv[1:3]
src = open(f"{REPO}/dev/audit/harnesses/r13_solve_inputs.py").read()
src = src.replace('\nasync def planned(name, coord):\n', '\nasync def planned(name, coord):\n    for at in (1e9, 1e9 + 3600) if hasattr(coord._ctx, "moisture") else ():\n        coord._ctx.moisture.take_in(__import__("heatpump_optimizer.moisture").moisture.live_humidity(cm._live_reader(coord), coord._ctx._config), coord._ctx._current_state.room_temperature, at)\n')
head, tail = src.split("def differing(a, b", 1)
head += '''
def damp(rh):
    def state(c):
        c.hass.states.set("sensor.rh", FakeState(str(rh)))
    return state
MOLD = {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh"}
for _n, _x in (("one zone", {}), ("two floors, hot water", {"two_zone_mode": "on", "dhw_tank_volume": 200.0}), ("buffer", {"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_read"})):
    for _rh in (45, 62, 70):
        HOUSES[f"mold guard {_rh} %, {_n}"] = ({**MOLD, **_x}, damp(_rh))
HOUSES["mold guard on, no sensor"] = ({"mold_guard_enabled": True}, None)
def mold_away(c):
    damp(70)(c); away(c)
HOUSES["mold guard 70 %, away"] = ({**MOLD, "dhw_tank_volume": 200.0}, mold_away)
'''
src = head + "def differing(a, b" + tail
src = src.replace('    return [f"{path}={o.tolist()', '    return [] if path.endswith((".limits.relief", ".limits.outside_kw")) and o is None else [f"{path}={o.tolist()')
if ARM == "null":
    sys.argv = ["x", "plan", "--repo", REPO]
    exec(compile(src, "harness", "exec"), {"__name__": "__main__", "__file__": f"{REPO}/dev/audit/harnesses/r13_solve_inputs.py"})
    raise SystemExit
src = src[:src.rindex('{"ask": ask')]
sys.argv = ["x", "plan", "--repo", REPO]
ns = {"__name__": "__main__", "__file__": f"{REPO}/dev/audit/harnesses/r13_solve_inputs.py"}
exec(compile(src, "harness", "exec"), ns)
make, NOW, FakeState, cm, np, dt_util, asyncio, mock = (ns[k] for k in ("make", "NOW", "FakeState", "cm", "np", "dt_util", "asyncio", "mock"))
from datetime import timedelta  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from zone_rows import groups  # noqa: E402
dt_util.freeze(NOW)
LIM = {"power_limit_entity": "input_number.limit"}
ONOFF = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.0, "heat_pump_max_power": 3.0}
KINDS = {"modulating": {}, "on/off": ONOFF, "two floors": {"two_zone_mode": "on", "dhw_tank_volume": 200.0}, "fuse 16 A, house 8 kW": ns["FUSE"]}


def show(name, coord):
    rec = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
    jobs = []

    async def keep(_h, optimizer, inputs):
        jobs.append(inputs)
        raise RuntimeError("seen")

    async def ask():
        with ns["solving"](keep):
            await coord.async_simulate({}, limited=False)
    asyncio.run(ask())
    lim, ask_lim = rec.inputs.limits, jobs[0].limits
    caps = lim.power_caps_extra
    same = repr(None if caps is None else caps.tolist()) == repr(None if ask_lim.power_caps_extra is None else ask_lim.power_caps_extra.tolist())
    way = lim.relief if lim.relief is None else sorted(set(lim.relief[0].round(2).tolist()))
    print(f"LIMIT {name}: gives way to {way}; caps {None if caps is None else sorted(set(caps.round(2).tolist()))} by "
          f"{None if lim.power_caps_reasons is None else sorted(set(map(str, lim.power_caps_reasons)))} what-if the same {same}", flush=True)


if ARM == "relief":
    from heatpump_optimizer import ceilings as cm_ceil
    # One solve under a limit of 0.5 kW in each kind of house: when the ceiling gives way, and the plan's worst gap.
    ON = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.0, "heat_pump_max_power": 3.0}
    HOT = {"dhw_enabled": True, "dhw_tank_volume": 200.0}
    SMART = {"buffer_tank_volume": 750.0, "mixing_valve_mode": "smart_read"}
    H = {
        "one zone": ({}, None), "one zone, on/off": (ON, None), "lowest level stated 0": ({"heat_pump_min_power": 0.0}, None),
        "two floors, hot water, on/off": ({**ON, **HOT, "two_zone_mode": "on"}, None),
        "three zone groups, on/off": ({**ON, const.CONF_ZONE_GROUPS: groups(3)}, None),
        "buffer, smart valve, on/off": ({**ON, **SMART}, None),
        "buffer, manual valve, on/off": ({**ON, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, None),
        "combi store, on/off": (ns["gm"].two_tanks({**ON, **HOT, **SMART}), None),
        "away, on/off": ({**ON, **HOT}, ns["away"]),
        "fuse full of other loads, on/off": ({**ON, **ns["FUSE"]}, lambda c: setattr(c, "_measured_house_power", 10.9)),
        "mold guard 70 %, on/off": ({**ON, **ns["MOLD"]}, ns["damp"](70)),
    }
    for name, (extra, state) in [*H.items(), *((k + ", NO LIMIT", v) for k, v in H.items() if "zone groups" in k or "hot water" in k)]:
        try:
            coord = make(f"relief {name}", extra if "NO LIMIT" in name else {**extra, **LIM})[2]
        except Exception as err:  # noqa: BLE001
            print(f"RELIEF {name}: refused {type(err).__name__} {err}"[:200], flush=True)
            continue
        coord.hass.states.set("input_number.limit", FakeState("0.5", attributes={"unit_of_measurement": "kW"}))
        if state is not None:
            state(coord)
        coord._ctx.moisture.take_in(__import__("heatpump_optimizer.moisture").moisture.live_humidity(cm._live_reader(coord), coord._ctx._config), coord._ctx._current_state.room_temperature, 1e9)
        rec = coord._solve_record(cm.plan_step_start(NOW), coord._forecast_arrays(NOW))
        opt = cm.HeatPumpOptimizer(cm.ThermalModel(rec.params), rec.config)
        seen = []
        real = cm_ceil.relieved

        def kept(*a):
            seen.append(real(*a))
            return seen[-1]
        with mock.patch.object(cm_ceil, "relieved", kept):
            plan = opt.optimize(inputs=rec.inputs)
        caps = seen[0].power_caps_extra if seen and seen[0].power_caps_extra is not None else np.full(1, -1.0)
        up = np.flatnonzero(caps > 0)
        info = plan.predictive_info
        kw = np.asarray(plan.power_schedule) + np.asarray(plan.dhw_power_schedule or 0.0)
        print(f"RELIEF {name}: gives way after {up[0] * rec.config.dt_hours if up.size else None} h at {caps.max():.1f} kW; "
              f"planned {kw.sum() * rec.config.dt_hours:.1f} kWh; rooms under their floor {info.get('power_cap_breach_c')} K "
              f"{info.get('power_cap_breach_causes')}, tank {info.get('dhw_floor_breach_c')} {info.get('dhw_floor_breach_causes')}", flush=True)
        # LANDED: the same plan, landing in the middle of its first step; the level it goes on at.
        from heatpump_optimizer import solve_lead
        done = solve_lead.landed(plan, __import__("dataclasses").replace(rec.inputs.limits, held_kw=np.array([[0.0], [0.0], [0.5]])), opt)
        print(f"LANDED {name}: first step planned {kw[0]:.2f} kW, goes on at {done.power_schedule[0] + (done.dhw_power_schedule or [0.0])[0]:.2f}", flush=True)
    raise SystemExit
for kind, extra in KINDS.items():
    for value in ("3.5", "2000", "0.5", "0", "unavailable"):
        for cold in (False, True):
            coord = make(f"{kind} {value} {cold}", {**extra, **LIM})[2]
            coord.hass.states.set("input_number.limit", FakeState(value, attributes={"unit_of_measurement": "W" if value == "2000" else "kW"}))
            if kind.startswith("fuse"):
                coord._measured_house_power = 8.0
            if cold:
                coord._ctx = coord._ctx if False else coord._ctx
                coord._ctx._current_state.room_temperature = coord._ctx._current_state.upper_floor_temperature = 15.0
            show(f"{kind}, {value}{', room 15' if cold else ''}", coord)
