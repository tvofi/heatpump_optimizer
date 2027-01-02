"""Scene B: Away ends while no plan can be made, -15 C, a warm house whose switch the plan holds off. Every kind of house; minutes until the
rooms get heat again (and the devices told), for three chosen modes, three ways home, two faults."""
from plant import *
PUMPONLY = ("heat_pump_switch_entity", "heat_pump_mode_entity", "dhw_setpoint_entity", "space_setpoint_entity", "space_setpoint_unit", "pump_duty_mode")
HOUSES = {
 "full": {}, "no switch": dict(drop=("heat_pump_switch_entity",)), "no mode": dict(drop=("heat_pump_mode_entity",)),
 "switch only": dict(drop=PUMPONLY[1:]), "no tank": dict(cfg={"dhw_enabled": False}, drop=("dhw_temp_entity", "dhw_setpoint_entity")),
 "frost hold": dict(cfg={"frost_hold": True}), "space pump": dict(cfg={"space_circulation_pump_entity": "switch.circ"}),
 "space pump only": dict(cfg={"space_circulation_pump_entity": "switch.circ"}, drop=PUMPONLY),
 "valve": dict(cfg=dict(mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve", mixing_valve_target=22.0)),
 "two zones": dict(cfg=dict(two_zone_mode="on", upper_floor_temp_entity="sensor.up", lower_floor_temp_entity="sensor.lo")),
 "frequency": dict(cfg=dict(compressor_freq_entity="number.hz", freq_control_mode="control")),
 "displace": dict(cfg={"ecl110_displace_set_topic": "ecl/set"}), "displace only": dict(cfg={"ecl110_displace_set_topic": "ecl/set"}, drop=PUMPONLY),
 "curve entity": dict(cfg={"heat_curve_displace_entity": "number.curve"}), "no room sensor": dict(drop=("indoor_temp_entity",)),
 "combi": dict(cfg={"dhw_combi_tank_enabled": True}), "hour cycles": dict(cfg={"optimization_interval": 60}), "15 min cycles": dict(cfg={"optimization_interval": 15}),
}
async def one(house, chosen, how, fault, crash=False):
    k = {a: dict(v) if isinstance(v, dict) else v for a, v in HOUSES[house].items()}
    if how == "presence": k.setdefault("cfg", {}).update(away_enabled=True, away_presence_entity="input_boolean.away")
    h = House(**k, room=22.6); every = (k.get("cfg") or {}).get("optimization_interval", 30)
    if how == "presence": h.flags["input_boolean.away"] = "off"
    await h.boot(); await h.go(every, every)
    if chosen != "auto": await h.call("set_mode", mode=chosen)
    end = h.now + 90 * M
    if how == "presence": h.flags["input_boolean.away"] = "on"
    else: await h.call("set_away", active=True, **({"return_time": end.isoformat()} if how == "clock" else {}))
    await h.go(60, every); h.prices, F.solver, h.auth = fault != "prices", fault != "solver", fault != "auth"
    await h.go(29, every); held = not h.heats(); was = h.told(); m0 = dict(h.mqtt)
    if crash: await h.crash(5)
    await h.go(1, every)
    if how == "hand" and h.up: await h.call("set_away", active=False)
    if how == "presence": h.flags["input_boolean.away"] = "off"
    got = []; t0 = h.now
    await h.go(200, every, each=lambda: got.append(round((h.now - t0).total_seconds() / 60)) if h.heats() and not got else None)
    diff = {k: (v, h.told()[k]) for k, v in was.items() if v != h.told()[k]}
    return held, (got or ["NEVER"])[0], h.c.plan_mode if h.up and hasattr(h.c, "plan_mode") else "-", diff, {k: (m0.get(k), v) for k, v in h.mqtt.items()}, h.errors[:1]
if __name__ == "__main__":
    part, of = int(sys.argv[1]), int(sys.argv[2]); what = sys.argv[3] if len(sys.argv) > 3 else "main"
    cells = [(x, m, w, f, False) for x in HOUSES for m, w, f in (("auto", "clock", "prices"), ("comfort", "clock", "prices"), ("boost", "hand", "solver"), ("auto", "presence", "prices"), ("auto", "hand", "solver"))]
    if what == "crash": cells = [(x, m, "clock", f, True) for x in ("full", "switch only", "frost hold", "space pump") for m in ("auto", "comfort") for f in ("prices", "solver", "auth")]
    for c in cells[part::of]: print("RESULT B", *c, "|", run(one(*c)), flush=True)
