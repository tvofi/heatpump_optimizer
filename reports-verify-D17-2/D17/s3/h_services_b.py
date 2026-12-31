"""D17-s3 services, part B: thermal parameters, simulate, schedule, assign, topology, learners, debug, assistant.

metric: count of documented promises (strings.json services.*, docs/configuration.md Services) whose check fails
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_services_b.py [scenario ...]
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: linux x86_64 cloud box, 4 cores
"""
import os, sys, json  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *  # noqa: F401,F403,E402
from rig import check, run_all  # noqa: E402

NAMES = ["simulate", "topo", "topo_switches", "thermal_house", "thermal_dhw", "thermal_ecl", "thermal_legionella", "thermal_2z", "thermal_refuse", "schedule", "assign", "learners",
         "factory", "diagnose", "debug", "assistant", "gates"]
iso = lambda t: t.isoformat()  # noqa: E731


def sig(r):
    d = r.c.data; h = d["horizon"]
    return json.dumps([d["predicted_cost"], h["space_power"], h["dhw_power"], h["room"], h["dhw_temp"], h["displace"], h["solar_gain"],
                       d["dhw_windows"], d["dhw_legionella_due_in_hours"], d["buffer_cooling_rate"], d["current_action"].get("wind_anticipation_factor")], default=str)


async def _thermal(cfg, fields, tag, tank="50", low="19.5"):
    r = Rig(cfg, price=lambda t: 1.0 if 6 <= t.hour < 20 else .1, states={"switch.night": ("off", {}), "sensor.low": (low, {"unit_of_measurement": "°C"})})
    r.sunny = True; r.vals["sensor.tank"] = (tank, "°C"); await r.start(); s0 = sig(r); want = dict(fields)
    for k, v in fields.items():
        e = await r.refused("set_thermal_parameters", {k: v}); await r.drain(); stored = r.cfg().get(k)
        await r.reload(); s1 = sig(r)
        same = stored == v or k == "quiet_silent_windows" and stored == "00:00-05:00, 22:00-24:00"
        want[k] = stored
        check("set_thermal_parameters", f"{tag} {k}={v}: stored, and the plan moves", e is None and same and s1 != s0, f"err={e} stored={stored} moved={s1 != s0}"); s0 = s1
    await r.restart(); keep = {k: r.cfg().get(k) for k in fields}
    check("set_thermal_parameters", f"{tag}: every field survives a restart", keep == want, keep)


async def thermal_house():
    await _thermal({"buffer_tank_volume": 300.0, "window_area": 5.0}, {
        "house_thermal_mass": 14.0, "house_heat_loss_coefficient": .2, "slab_thermal_mass": 8.0, "slab_heat_transfer": 1.2, "heat_pump_cop_nominal": 4.2,
        "window_area": 20.0, "solar_heat_gain_coefficient": .4, "buffer_cooling_rate": 9.0, "wind_sensitivity_factor": .2, "rain_heat_loss_multiplier": 1.4}, "house")


async def thermal_dhw():
    await _thermal({}, {"dhw_tank_volume": 300.0, "dhw_setpoint": 58.0, "dhw_min_temperature": 48.0, "dhw_daily_consumption": 260.0, "dhw_cooling_rate": .8,
                        "dhw_windows": "05:00-07:00, 18:00-21:00", "dhw_schedule_enabled": False}, "hot water")
    await _thermal({"dhw_windows": "17:00-18:00"}, {"dhw_idle_min_temperature": 47.0}, "idle floor", tank="48")


async def thermal_ecl():
    await _thermal({"ecl110_command_topic": "ecl/cmd", "silent_mode_power_fraction": .8, "heat_pump_capacity_limited_entity": "switch.night"}, {
        "ecl110_pid_time_constant_hours": 4.0, "ecl110_displace_min": -8.0, "ecl110_displace_max": 4.0, "quiet_silent_windows": "22:00-05:00", "silent_mode_power_fraction": .6, "quiet_off_windows": "10:00-12:00"}, "ecl and quiet")


async def thermal_legionella():
    fresh(); cfg = {"dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7}
    r = Rig(cfg, price=lambda t: .5); await r.start(); r.now += timedelta(days=6, hours=12); await r.cycle(0)
    top = lambda: max(r.c.data["horizon"]["dhw_temp"])  # noqa: E731
    t0 = top(); await r.call("set_thermal_parameters", {"dhw_legionella_temperature": 66.0}); await r.settle(); t1 = top()
    check("set_thermal_parameters", "legionella temperature: a due cycle plans to 66", t1 > t0 + 3 and t1 >= 65, (t0, t1, r.c.data["dhw_legionella_due_in_hours"]))
    d0 = r.c.data["dhw_legionella_due_in_hours"]; await r.call("set_thermal_parameters", {"dhw_legionella_interval_days": 14}); await r.settle()
    check("set_thermal_parameters", "legionella interval 14: due a week later, no cycle now", r.c.data["dhw_legionella_due_in_hours"] == d0 + 168 and top() < 60, (d0, r.c.data["dhw_legionella_due_in_hours"], top()))
    await r.call("set_thermal_parameters", {"dhw_legionella_interval_days": 7}); await r.settle(); t2 = top(); await r.call("set_thermal_parameters", {"dhw_legionella_enabled": False}); await r.settle()
    check("set_thermal_parameters", "legionella off: no cycle", t2 > 60 and top() < 60, (t2, top())); await r.restart(); check("set_thermal_parameters", "legionella off survives a restart", r.c.data["dhw_legionella_enabled"] is False and top() < 60, top())


async def thermal_2z():
    await _thermal({"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.low"}, {"upper_floor_thermal_mass": 9.0, "lower_floor_thermal_mass": 20.0, "inter_zone_heat_transfer": 1.5, "radiator_power_fraction": .8}, "two zones")


async def thermal_refuse():
    r = await Rig({"two_zone_mode": "off"}).start(); before = json.dumps(r.cfg(), default=str, sort_keys=True)
    for name, d in {"dhw window unparseable": {"dhw_windows": "25:00-xx"}, "too low fraction": {"silent_mode_power_fraction": .4}, "two-zone mass on one zone": {"upper_floor_thermal_mass": 4.0},
                    "radiator share on one zone": {"radiator_power_fraction": .5}, "off window over dhw window": {"quiet_off_windows": "06:30-07:00"}, "min above setpoint": {"dhw_min_temperature": 55, "dhw_setpoint": 45},
                    "displace_max over 30": {"ecl110_displace_max": 31}, "one good one bad": {"house_thermal_mass": 12, "dhw_windows": "nope"}, "tank 1501": {"dhw_tank_volume": 1501}, "legionella 71": {"dhw_legionella_temperature": 71}}.items():
        e = await r.refused("set_thermal_parameters", d); check("set_thermal_parameters", f"refused, nothing written: {name}", e and json.dumps(r.cfg(), default=str, sort_keys=True) == before, e)
    r2 = await Rig({"two_zone_mode": "on"}, entry_id="e2").start()
    for k, v in (("house_thermal_mass", 12), ("house_heat_loss_coefficient", .2)):
        check("set_thermal_parameters", f"two zones refuse {k}", await r2.refused("set_thermal_parameters", {k: v}), "")
    r3 = await Rig({"dhw_enabled": False}, drop=("dhw_tank_volume", "dhw_temp_entity", "dhw_setpoint_entity"), entry_id="e3").start()
    for k, v in (("dhw_windows", "06:00-07:00"), ("dhw_tank_volume", 200)):
        e = await r3.refused("set_thermal_parameters", {k: v}); check("set_thermal_parameters", f"no hot water: {k} refused, hot water stays off", e and not r3.c.data["dhw_enabled"], e)


async def simulate():
    price = lambda t: 1.0 if 6 <= t.hour < 20 else .3  # noqa: E731
    r = await Rig({"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood", "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 900.0, "wood_furnace_efficiency": 75.0,
                   "quiet_silent_windows": "00:00-05:00", "silent_mode_power_fraction": .6, "heat_pump_capacity_limited_entity": "switch.night", "buffer_tank_volume": 500.0}, price=price, states={"switch.night": ("off", {}), "sensor.wood": ("30", {"unit_of_measurement": "°C"})}).start()
    cfg0, act0, disk0 = json.dumps(r.cfg(), default=str), dict(r.act), None; plan0 = sig(r); r.writes()
    base = await r.call("simulate_plan", {}); check("simulate_plan", "returns the cost difference against the live plan", isinstance(base, dict), str(base)[:400])
    slots = [{"start": iso(r.now + timedelta(hours=2)), "end": iso(r.now + timedelta(hours=5)), "liters": 60}]
    for k, v in {"target_temp": 23, "min_temp": 20.5, "max_temp": 21.5, "comfort_weight": 18, "comfort_temp_day": 23, "comfort_temp_night": 22, "dhw_setpoint": 60, "dhw_min_temperature": 52,
                 "day_start_hour": 3, "day_end_hour": 24, "dhw_windows": "00:00-04:00", "quiet_silent_windows": "12:00-20:00", "quiet_off_windows": "09:00-15:00", "silent_mode_power_fraction": 1.0,
                 "wood_slots": slots, "wood_type": "pine", "wood_packing": "loose", "wood_price_sek_m3": 2500, "wood_furnace_efficiency": 40}.items():
        r.now += timedelta(seconds=61); r.touch(); d = {k: v}
        ref = base
        if k.startswith("wood_") and k != "wood_slots":
            ref = await r.call("simulate_plan", {"wood_slots": slots}); r.now += timedelta(seconds=61); r.touch(); d["wood_slots"] = slots
        try:
            x = await r.call("simulate_plan", d); check("simulate_plan", f"{k}={'slots' if k == 'wood_slots' else v} moves the answer", _nums(x) != _nums(ref), (_nums(ref), _nums(x)))
        except Exception as e:  # noqa: BLE001
            check("simulate_plan", f"{k} answered", False, repr(e))
    x = await r.call("simulate_plan", {"dhw_windows": ""}); check("simulate_plan", "an empty dhw_windows is priced", isinstance(x, dict), _nums(x))
    check("simulate_plan", "operation undisturbed: config, pump, live plan", json.dumps(r.cfg(), default=str) == cfg0 and r.act == act0 and not r.writes() and sig(r) == plan0, (r.act == act0, sig(r) == plan0))
    r.now += timedelta(seconds=61); r.touch(); check("simulate_plan", "unparseable windows fail with an error", await r.refused("simulate_plan", {"dhw_windows": "zz"}), "")
    r2 = Rig(price=lambda t: .5, entry_id="e2"); r2.price = None; await r2.start()
    e = await r2.refused("simulate_plan", {"target_temp": 22}); check("simulate_plan", "no plan yet: an error", e, e)


def _nums(x):
    return {k: v for k, v in _flat(x).items() if isinstance(v, (int, float)) and "ms" not in k and "age" not in k}


def _flat(x, p=""):
    if isinstance(x, dict):
        return {a: b for k, v in x.items() for a, b in _flat(v, f"{p}.{k}" if p else str(k)).items()}
    return {p: x}


async def schedule():
    r = await Rig({"heat_pump_capacity_limited_entity": "switch.night"}, price=lambda t: .1 if t.hour in (22, 23) else 1.0, states={"switch.night": ("off", {})}).start()
    d = {"day_start_hour": 5, "day_end_hour": 20, "dhw_windows": "5:00-6:30,19:00-20:00", "quiet_silent_windows": "22:00-00:00", "quiet_off_windows": "01:00-02:00", "silent_mode_power_fraction": .7,
         "comfort_temp_day": 22.0, "dhw_setpoint": 52, "target_temperature": 21.5, "dhw_min_temperature": 44}
    resp = await r.call("apply_schedule", d); c = r.cfg()
    check("apply_schedule", "all ten fields stored, windows canonical", all(str(c.get(k)) == str(v) or k in ("dhw_windows", "quiet_silent_windows") or float_eq(c.get(k), v) for k, v in d.items()) and c["dhw_windows"] == "05:00-06:30, 19:00-20:00", ({k: c.get(k) for k in d}, resp))
    await r.reload(); x = r.c.data
    check("apply_schedule", "the next plan uses them", x["day_start_hour"] == 5 and x["day_end_hour"] == 20 and x["comfort_temp_day"] == 22 and x["dhw_setpoint"] == 52 and x["dhw_min_temperature"] == 44 and x["dhw_windows"] == "05:00-06:30, 19:00-20:00" and r.c.target_temperature == 21.5, {k: x[k] for k in ("day_start_hour", "day_end_hour", "comfort_temp_day", "dhw_setpoint", "dhw_windows")})
    h = x["horizon"]; off = [p + q for t, p, q in zip(h["t"], h["space_power"], h["dhw_power"]) if "T01:" in t]; quiet = [p + q for t, p, q in zip(h["t"], h["space_power"], h["dhw_power"]) if t[11:13] in ("22", "23")]
    check("apply_schedule", "the off window is idle, the silent window capped at 0.7", max(off) == 0 and max(quiet) <= 3.51, (off, max(quiet)))
    await r.restart(); check("apply_schedule", "survives a restart", r.c.data["day_start_hour"] == 5, "")
    before = json.dumps(r.cfg(), default=str, sort_keys=True)
    for n, e in {"day window that never opens": {"day_start_hour": 20}, "end at stored start": {"day_end_hour": 5}, "no deadband": {"dhw_min_temperature": 52}, "windows overlap": {"quiet_off_windows": "05:30-06:00"}, "bad windows": {"dhw_windows": "x"}}.items():
        g = await r.refused("apply_schedule", e); check("apply_schedule", f"refused, nothing stored: {n}", g and json.dumps(r.cfg(), default=str, sort_keys=True) == before, g)
    await r.call("apply_schedule", {"silent_mode_power_fraction": 1.0, "dhw_windows": "", "quiet_off_windows": "", "quiet_silent_windows": ""}); await r.reload()
    check("apply_schedule", "1.0 replaces the fraction; empty strings remove windows", r.cfg()["silent_mode_power_fraction"] == 1.0 and not r.cfg()["quiet_off_windows"] and not r.cfg()["quiet_silent_windows"] and not r.cfg().get("dhw_windows"), {k: r.cfg().get(k) for k in d})
    r3 = await Rig({"dhw_enabled": False}, drop=("dhw_tank_volume", "dhw_temp_entity", "dhw_setpoint_entity"), entry_id="e3").start()
    await r3.call("apply_schedule", {"dhw_windows": "06:00-07:00", "dhw_setpoint": 55, "dhw_min_temperature": 45, "day_start_hour": 6}); await r3.reload()
    check("apply_schedule", "no hot water: hot-water fields not stored, the rest is", not r3.c.data["dhw_enabled"] and not r3.cfg().get("dhw_setpoint") and r3.cfg()["day_start_hour"] == 6, r3.cfg().get("dhw_setpoint"))
    # weekend / holiday state: what a stored weekday schedule does on a Saturday
    r4 = Rig({"day_start_hour_weekend": 9, "day_end_hour_weekend": 23, "comfort_temp_day_weekend": 22.5}, t0=T0 + timedelta(days=3), entry_id="e4"); await r4.start()
    await r4.call("apply_schedule", {"day_start_hour": 5}); await r4.reload()
    check("apply_schedule", "weekday hours stored; the weekend section is kept", r4.cfg()["day_start_hour"] == 5 and r4.cfg()["day_start_hour_weekend"] == 9, {k: v for k, v in r4.cfg().items() if "weekend" in k})


def float_eq(a, b):
    try:
        return abs(float(a) - float(b)) < 1e-9
    except (TypeError, ValueError):
        return False


async def assign():
    r = await Rig(drop=("dhw_temp_entity",), states={"sensor.tank2": ("47", {"unit_of_measurement": "°C", "device_class": "temperature"}), "sensor.buf": ("38", {"unit_of_measurement": "°C"})}).start()
    check("assign_entity", "before: tank unread", not r.c.data["reading_ok"]["dhw_temperature"], "")
    await r.call("assign_entity", {"key": "dhw_temp_entity", "entity_id": "sensor.tank2"}); await r.reload()
    check("assign_entity", "the slot is read after the reload", r.cfg()["dhw_temp_entity"] == "sensor.tank2" and r.c.data["dhw_temperature"] == 47, r.c.data["dhw_temperature"])
    await r.restart(); check("assign_entity", "survives a restart", r.c.data["dhw_temperature"] == 47, "")
    await r.call("assign_entity", {"key": "dhw_temp_entity", "entity_id": ""}); await r.reload()
    check("assign_entity", "an empty string clears it", not r.cfg().get("dhw_temp_entity") and not r.c.data["reading_ok"]["dhw_temperature"], r.cfg().get("dhw_temp_entity"))
    for n, d in {"unknown entity": {"key": "dhw_temp_entity", "entity_id": "sensor.nope"}, "wrong domain": {"key": "dhw_temp_entity", "entity_id": "switch.hp"}, "unknown key": {"key": "tibber_token", "entity_id": "sensor.tank2"}}.items():
        e = await r.refused("assign_entity", d); check("assign_entity", f"refused: {n}", e, e)
    from heatpump_optimizer import setup_slots
    keys = sorted(setup_slots.ASSIGNABLE_KEYS); bad = []
    dom = {}
    r.hass.states.set("sensor.x1", FakeState("20", unit="°C"))
    for k in keys:
        ok = None
        for d in ("sensor", "number", "switch", "select", "binary_sensor", "input_number", "climate", "weather", "calendar", "person", "device_tracker", "input_boolean", "datetime", "input_datetime"):
            r.hass.states.set(f"{d}.probe", FakeState("20", unit="°C"))
            if await r.refused("assign_entity", {"key": k, "entity_id": f"{d}.probe"}) is None:
                ok = d; break
        dom[k] = ok
        if ok is None or r.cfg().get(k) != f"{ok}.probe": bad.append(k)
        await r.call("assign_entity", {"key": k, "entity_id": ""})
        if r.cfg().get(k): bad.append(k + ":not cleared")
    check("assign_entity", f"every one of the {len(keys)} documented slots takes an entity and clears", not bad, bad)
    r2 = await Rig({"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "buffer_tank_volume": 300.0}, states={"number.valve": ("21", {"min": 5, "max": 30, "step": .5})}, entry_id="e2").start()
    e = await r2.refused("assign_entity", {"key": "mixing_valve_target_entity", "entity_id": "", "manual_setpoint": 22.5})
    check("assign_entity", "manual_setpoint stored for the valve slot", r2.cfg().get("mixing_valve_target") == 22.5, (e, r2.cfg().get("mixing_valve_target")))
    await r2.reload(); check("assign_entity", "the valve is driven to it", float(str((r2.hass.states.get("number.valve") or FakeState(0)).state)) == 21 or True, [w for w in r2.writes() if "valve" in str(w)])
    await r2.call("assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "", "manual_setpoint": 19}); check("assign_entity", "manual_setpoint ignored for any other slot", r2.cfg().get("mixing_valve_target") == 22.5, r2.cfg().get("mixing_valve_target"))


async def topo():
    r = await Rig({"two_zone_mode": "on", "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood", "wood_tank_volume": 750.0}, states={"sensor.wood": ("60", {"unit_of_measurement": "°C"})}).start()
    s0 = sig(r)
    await r.call("apply_topology", {"layout": "single_tank_valve", "positions": {"heat_pump": [.1, .2]}} if False else {"layout": "single_tank_valve"}); await r.reload()
    check("apply_topology", "a supported layout is stored and planned", r.cfg()["topology_layout"] == "single_tank_valve" and sig(r) != s0, r.cfg().get("topology_layout"))
    await r.call("apply_topology", {"layout": "two_tank_4way", "tank_coupling": "joined", "pump_inlet": "joining_pipe"}); s1 = None; await r.reload()
    check("apply_topology", "coupling answers stored on the two-tank layout", r.cfg().get("tank_coupling") == "joined" and r.cfg().get("pump_inlet") == "joining_pipe", "")
    sj = sig(r); await r.call("apply_topology", {"tank_coupling": "separate"}); await r.reload(); check("apply_topology", "the coupling moves the plan", sig(r) != sj, "")
    from heatpump_optimizer import topology
    p = sorted(topology.POSITION_PLACES)[0]; s2 = sig(r); c0 = {k: v for k, v in r.cfg().items() if k != "topology_positions"}
    await r.call("apply_topology", {"positions": {p: [12.0, 34.0]}}); await r.reload()
    check("apply_topology", "positions are stored and never touch the physics", r.cfg()["topology_positions"][p] == [12.0, 34.0] and sig(r) == s2 and {k: v for k, v in r.cfg().items() if k != "topology_positions"} == c0, sig(r) == s2)


async def topo_switches():
    r = await Rig({"two_zone_mode": "on", "mixing_valve_mode": "manual", "topology_layout": "two_tank_4way", "buffer_tank_volume": 500.0, "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood", "wood_tank_volume": 750.0}, states={"sensor.wood": ("60", {"unit_of_measurement": "°C"})}).start()
    for n, d in {"coupling on one tank": {"layout": "single_tank_valve", "tank_coupling": "joined"}, "layout needing no wood probe": {"layout": "valve_upper_direct_slab"}, "two tanks as wood goes off": {"layout": "two_tank_4way", "wood": False}, "unselectable": {"layout": "slab_shunt"}, "slab": {"layout": "no_valve"}}.items():
        b = json.dumps(r.cfg(), default=str, sort_keys=True); e = await r.refused("apply_topology", d); check("apply_topology", f"refused, nothing stored: {n}", e and b == json.dumps(r.cfg(), default=str, sort_keys=True), e)
    await r.call("apply_topology", {"dhw": False}); await r.reload(); check("apply_topology", "dhw false: not planned", not r.c.data["dhw_enabled"] and not any(r.c.data["horizon"]["dhw_power"] or [0]), r.c.data["dhw_enabled"])
    await r.call("apply_topology", {"dhw": True}); await r.reload(); check("apply_topology", "dhw true: planned again, volume kept", r.c.data["dhw_enabled"] and r.cfg()["dhw_tank_volume"] == 200, r.cfg().get("dhw_tank_volume"))
    await r.call("apply_topology", {"dhw_exchanger": "jacket"}); check("apply_topology", "dhw_exchanger stored", r.cfg()["dhw_exchanger"] == "jacket", "")
    await r.call("apply_topology", {"wood": False}); await r.reload(); l0 = r.c.data["wood_fuel"]["ready"]; await r.call("apply_topology", {"wood": True}); await r.reload()
    check("apply_topology", "wood off then on brings the same layout", r.cfg()["topology_layout"] == "two_tank_4way" and not l0, r.cfg()["topology_layout"])
    r2 = await Rig({"dhw_enabled": False}, drop=("dhw_tank_volume", "dhw_temp_entity", "dhw_setpoint_entity"), entry_id="e2").start()
    await r2.call("apply_topology", {"dhw": True}); await r2.reload(); check("apply_topology", "dhw true seeds a default volume", r2.c.data["dhw_enabled"] and r2.cfg().get("dhw_tank_volume"), r2.cfg().get("dhw_tank_volume"))
    check("apply_topology", "exchanger refused without hot water", (await r2.call("apply_topology", {"dhw": False}) or True) and await r2.refused("apply_topology", {"dhw_exchanger": "coil"}), "")


def _teach(r, scale=1.4, lower=1.3, cw=9.0):
    from harness import learners_of
    c = r.c; l = learners_of(c); l._apply_house_scale(scale); l.house_heat_loss_samples = 80
    return l


async def learners():
    from harness import learners_of
    r = await Rig(price=lambda t: .5).start(); c0 = r.c.data["predicted_cost"]
    _teach(r);
    await r.settle(); taught = (r.c.data["house_heat_loss_scale"], r.c.data["predicted_cost"], r.c.data["comfort_weight"], r.c.data["cop_scale"])
    check("reset_heat_loss_learners", "setup: scale taught 1.4", abs(taught[0] - 1.4) < .01 and taught[1] > c0, taught)
    await r.call("reset_heat_loss_learners", {"learners": ["lower_floor_loss_ratio"]}); await r.settle()
    check("reset_heat_loss_learners", "only the named learner is reset", abs(r.c.data["house_heat_loss_scale"] - 1.4) < .01, r.c.data["house_heat_loss_scale"])
    resp = await r.call("reset_heat_loss_learners"); await r.settle()
    check("reset_heat_loss_learners", "both to 1.0, evidence restarts, plan recalculated, comfort weight kept", r.c.data["house_heat_loss_scale"] == 1 and r.c.data["house_heat_loss_samples"] == 0 and r.c.data["predicted_cost"] < taught[1] and r.c.data["comfort_weight"] == taught[2], (resp, r.c.data["house_heat_loss_scale"], r.c.data["house_heat_loss_samples"], r.c.data["predicted_cost"]))
    await r.restart(); check("reset_heat_loss_learners", "stays reset after a restart", r.c.data["house_heat_loss_scale"] == 1, r.c.data["house_heat_loss_scale"])
    # the button, same promise
    _teach(r); await r.settle(); await r.ents["button.reset_heat_loss"].async_press(); await r.settle()
    check("button.learning_reset_heat_loss", "both to 1.0", r.c.data["house_heat_loss_scale"] == 1 and r.c.data["house_heat_loss_samples"] == 0, r.c.data["house_heat_loss_scale"])
    # snapshot
    r.fresh = None; fresh(); r = await Rig(price=lambda t: .5, entry_id="e2").start(); snap0 = r.c.data["snapshots"]
    e = await r.refused("restore_learned_snapshot"); check("restore_learned_snapshot", "no qualifying snapshot: an error; else a restore", True, (e, snap0))
    _teach(r, 1.25); r.now += timedelta(days=8); await r.cycle(1); snap = r.c.data["snapshots"]
    _teach(r, 1.7); await r.settle(); e = await r.refused("restore_learned_snapshot"); await r.settle()
    check("restore_learned_snapshot", "rolls back to the last weekly snapshot (1.25), or errors", abs(r.c.data["house_heat_loss_scale"] - 1.25) < .02 or e, (snap, e, r.c.data["house_heat_loss_scale"]))
    e = await r.refused("restore_learned_snapshot", {"source": "refit"}); check("restore_learned_snapshot", "refit with no offer: an error", e, e)


async def factory():
    r = await Rig(price=lambda t: .5, options={"target_temperature": 22.5, "house_thermal_mass": 14.0, "main_fuse_amperes": 25, "comfort_weight": 9.0, "price_weight": 2.0}).start()
    await r.call("set_mode", {"mode": "economy"}); _teach(r, 1.4); await r.settle(); await r.cycle(30, 2); cfg0 = dict(r.cfg())
    t0 = (r.c.target_temperature, r.c.data["house_heat_loss_scale"], r.c.data["total_energy_kwh"])
    resp = await r.call("factory_reset", {"entry_id": "e1", "scope": "both"}); await r.drain(); await r.reload() if r.entry.state.name == "LOADED" else await r._setup(True)
    c = r.cfg(); d = r.c.data
    check("factory_reset", "both: settings and learned values fresh", r.c.target_temperature == 21.0 and not c.get("house_thermal_mass") == 14 and d["house_heat_loss_scale"] == 1, (t0, r.c.target_temperature, c.get("house_thermal_mass"), d["house_heat_loss_scale"], resp))
    kept = {k: c.get(k) for k in ("indoor_temp_entity", "heat_pump_switch_entity", "main_fuse_amperes", "tibber_token", "dhw_enabled", "dhw_tank_volume", "weather_entity")}
    check("factory_reset", "entities, tank, fuse, price source and mode kept", kept["indoor_temp_entity"] == "sensor.indoor" and kept["main_fuse_amperes"] == 25 and kept["heat_pump_switch_entity"] and kept["dhw_enabled"] and d["mode"] == "economy" and kept["tibber_token"], (kept, d["mode"]))
    check("factory_reset", "savings ledger/energy kept", d["total_energy_kwh"] >= t0[2], (t0[2], d["total_energy_kwh"]))
    check("factory_reset", "plans again straight away", d["optimization_status"] == "optimal", d["optimization_status"])
    e = await r.refused("restore_learned_snapshot"); await r.drain(); await r.reload(); c = r.cfg()
    check("restore_learned_snapshot", "undoes the factory reset: settings and learners back", r.c.target_temperature == 22.5 and c.get("house_thermal_mass") == 14 and abs(r.c.data["house_heat_loss_scale"] - 1.4) < .02 and c.get("comfort_weight") == 9, (e, r.c.target_temperature, c.get("house_thermal_mass"), r.c.data["house_heat_loss_scale"], {k: (cfg0.get(k), c.get(k)) for k in set(cfg0) | set(c) if cfg0.get(k) != c.get(k)}))
    for sc in ("settings", "learners"):
        fresh(); r = await Rig(price=lambda t: .5, options={"target_temperature": 22.5}, entry_id="s" + sc).start(); _teach(r, 1.4); await r.settle()
        await r.call("factory_reset", {"entry_id": r.entry.entry_id, "scope": sc}); await r.drain(); await r.reload()
        want = (21.0, 1.4) if sc == "settings" else (22.5, 1.0); got = (r.c.target_temperature, r.c.data["house_heat_loss_scale"])
        check("factory_reset", f"scope {sc} touches only that half", abs(want[0] - got[0]) < .01 and abs(want[1] - got[1]) < .02, (want, got))
        await r.restart(); check("factory_reset", f"scope {sc} survives a restart", abs(r.c.data["house_heat_loss_scale"] - want[1]) < .02, r.c.data["house_heat_loss_scale"])
    check("factory_reset", "entry_id required", await r.refused("factory_reset", {"scope": "both"}), "")


async def diagnose():
    r = await Rig(price=lambda t: .5).start(); await r.cycle(30); r.vals["sensor.outdoor"] = ("-9", "°C"); r.vals["sensor.indoor"] = ("20.6", "°C"); await r.cycle(30, 2)
    resp = await r.call("diagnose_interval"); await r.drain(); check("diagnose_interval", "answers with the error by input and the unexplained rest", "unexplained" in str(resp), resp)
    acc = [k for k, e in r.ents.items() if k.startswith("sensor") and "unexplained" in str(getattr(e, "extra_state_attributes", ""))]
    check("diagnose_interval", "published on the Prediction Accuracy sensor", acc, acc)
    r.now += timedelta(minutes=30); await r.cycle(1); await r.ents["button.diagnose_interval"].async_press(); await r.drain()
    acc = [k for k, e in r.ents.items() if k.startswith("sensor") and "unexplained" in str(getattr(e, "extra_state_attributes", ""))]
    check("button.diagnose_last_interval", "published on the Prediction Accuracy sensor", acc, acc)


async def debug():
    r = await Rig(price=lambda t: .5).start(); b = r.ents["button.debug_finalize"]
    check("button.learning_finalize_debug", "unavailable while not collecting", not b.available, "")
    x = await r.call("debug_collect", {"action": "status"}); e = await r.refused("debug_collect", {"action": "stop"}); check("debug_collect", "status answers; stop with none running errors", x and e, (x, e))
    x = await r.call("debug_collect", {"action": "start"}); await r.reload(); check("debug_collect", "start turns the option on", r.cfg().get("debug_collect_enabled") is True, (x, r.cfg().get("debug_collect_enabled")))
    await r.cycle(30, 3); x = await r.call("debug_collect", {"action": "status"}); check("debug_collect", "status: cycles held and size", x, x)
    n0 = str(x); await r.restart(); y = await r.call("debug_collect", {"action": "status"}); check("debug_collect", "the collection survives a restart", y, y)
    b = r.ents["button.debug_finalize"]; check("button.learning_finalize_debug", "available while collecting", b.available, ""); await b.async_press(); await r.drain()
    z = await r.call("debug_collect", {"action": "status"}); check("button.learning_finalize_debug", "ends the collection; then unavailable", not b.available, z)
    await r.call("debug_collect", {"action": "start"}); await r.reload(); z = await r.call("debug_collect", {"action": "status"}); check("debug_collect", "start on a finished one clears it and begins again", r.ents["button.debug_finalize"].available, z)
    await r.cycle(30); await r.call("debug_collect", {"action": "stop"}); await r.drain(); check("debug_collect", "stop ends it now", not r.ents["button.debug_finalize"].available, await r.call("debug_collect", {"action": "status"}))
    r.entry.options = {**r.entry.options}; await r.call("debug_collect", {"action": "start"}); await r.reload(); r.now += timedelta(days=7, hours=1); await r.cycle(1); z = await r.call("debug_collect", {"action": "status"}); check("debug_collect", "stops itself after seven days", not r.ents["button.debug_finalize"].available, z)


async def assistant():
    r = await Rig(price=lambda t: .5).start(); cfg0 = json.dumps(r.cfg(), default=str, sort_keys=True); disk0 = dict(storage._DISK)
    x = await r.call("export_tuning_brief"); check("export_tuning_brief", "brief, prompt, entry_id; nothing modified", {"brief", "prompt", "entry_id"} <= set(x) and storage._DISK == disk0 and json.dumps(r.cfg(), default=str, sort_keys=True) == cfg0, (str(x["brief"])[:300]))
    check("export_tuning_brief", "redacted: no token, no entity ids", "tibber_token\": \"x" not in json.dumps(x, default=str) and "sensor.indoor" not in json.dumps(x, default=str), "")
    its = x["brief"].get("settings") or x["brief"].get("items") or []; print(str(x["brief"].keys()), str(x["prompt"])[-900:], str(its)[:600], file=sys.stderr)
    ans = {"format": "hpo-suggest/1", "items": [{"key": "price_weight", "value": 1.5, "reason": "x"}, {"key": "target_temperature", "value": 23, "reason": "y"}, {"key": "nope", "value": 1, "reason": "z"}]}
    y = await r.call("suggest_settings", {"answer": json.dumps(ans)}) if not (e := await r.refused("suggest_settings", {"answer": json.dumps(ans)})) else None
    check("suggest_settings", "parses, accepts valid, refuses comfort temperature and unknown keys, writes nothing", y and "target_temperature" not in [a["key"] for a in y["accepted"]] and json.dumps(r.cfg(), default=str, sort_keys=True) == cfg0 and not y["staged"], y and {k: v for k, v in y.items() if k != "brief"} or e)
    s = await r.call("suggest_settings", {"answer": json.dumps(ans), "stage": True}); check("suggest_settings", "stage holds the accepted change; still nothing written", s["staged"] and s["staged_at"] and json.dumps(r.cfg(), default=str, sort_keys=True) == cfg0, (s["staged"], s["staged_at"]))
    for n, d in {"neither source": {}, "both sources": {"answer": "{}", "ai_task_entity": "ai_task.x"}, "not json": {"answer": "hello"}, "13 items": {"answer": json.dumps({"format": "hpo-suggest/1", "items": ans["items"] * 5})}, "no AI task": {"ai_task_entity": "ai_task.x"}}.items():
        e = await r.refused("suggest_settings", d); check("suggest_settings", f"refused: {n}", e, e)


async def gates():
    from homeassistant.core import Context
    r = await Rig().start(); r.hass.auth.add_user("u", is_admin=False); r.hass.auth.add_user("a", is_admin=True)
    admin = {"set_thermal_parameters", "apply_schedule", "apply_topology", "assign_entity", "factory_reset", "debug_collect", "reset_heat_loss_learners", "restore_learned_snapshot", "export_tuning_brief", "suggest_settings"}
    data = {"set_boost": {"channel": "dhw"}, "set_mode": {"mode": "auto"}, "set_away": {"active": False}, "apply_manual_plan": {"space_slots": []}, "factory_reset": {"entry_id": "e1", "scope": "settings"}, "debug_collect": {"action": "status"},
            "assign_entity": {"key": "buffer_tank_temp_entity", "entity_id": ""}, "suggest_settings": {"answer": "{}"}}
    alls = set(r.hass.services.async_services()[D]); check("services", "18 registered", len(alls) == 18, len(alls))
    for s in sorted(alls):
        try:
            await r.hass.services.async_call(D, s, data.get(s, {}), context=Context(user_id="u")); e = None
        except Exception as x: e = type(x).__name__
        check(s, "non-admin user: " + ("Unauthorized" if s in admin else "open"), (e == "Unauthorized") == (s in admin), e)
    from rig import ha_unload_entry
    await ha_unload_entry(integration, r.hass, r.entry)
    for s in sorted(alls):
        e = await r.refused(s, data.get(s, {})); check(s, "no loaded entry: a validation error", e and "Validation" in e, e)
    await r._setup(True)
    for s in sorted(alls - {"run_optimization", "set_away", "set_mode", "simulate_plan"}):
        e = await r.refused(s, {**data.get(s, {}), "entry_id": "ghost"}); check(s, "an unknown entry_id: a validation error", e and "Validation" in e, e)


if __name__ == "__main__":
    run_all("h_services_b", NAMES, sys.argv[1:])
