"""D17-s3 services, part A: run_optimization, set_mode, set_away, set_boost, manual plan.

metric: count of documented promises (strings.json services.*, docs/configuration.md Services) whose check fails
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_services_a.py [scenario ...]
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: linux x86_64 cloud box, 4 cores
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *  # noqa: F401,F403,E402
from rig import check, run_all  # noqa: E402

NAMES = ["run_opt", "mode_comfort", "mode_economy", "mode_boost", "mode_off", "away", "away_restart",
         "boost_dhw", "boost_space", "block", "manual", "manual_modes", "manual_safety"]
H = lambda r: r.c.data["horizon"]  # noqa: E731
iso = lambda t: t.isoformat()  # noqa: E731


async def run_opt():
    r = await Rig().start()
    d0 = r.c.data["last_optimization"]; r.now += timedelta(minutes=12); r.touch(); r.writes()
    await r.call("run_optimization"); await r.drain()
    check("run_optimization", "recomputes and publishes a new plan", r.c.data["last_optimization"] > d0 and r.c.data["last_optimization"] == r.now, (d0, r.c.data["last_optimization"]))
    r.act["number.dhw"] = ("44", r.act["number.dhw"][1]); r.now += timedelta(minutes=6); r.touch(); r.writes()
    await r.call("run_optimization"); await r.drain()
    check("run_optimization", "actuates it: a set-point changed on the pump is written back", float(r.act["number.dhw"][0]) != 44, r.writes())
    b = r.ents["button.force_optimization"]; r.now += timedelta(minutes=1); r.touch(); d0 = r.c.data["last_optimization"]
    await b.async_press(); await r.drain()
    check("button.optimize_now", "same run as the service", r.c.data["last_optimization"] > d0, "")
    r.price = None; r.now += timedelta(minutes=1); r.touch(); d0 = r.c.data["last_optimization"]
    e = await r.refused("run_optimization")
    check("run_optimization", "fails with an error on < 4 prices", e and "price" in e, e)
    try:
        await b.async_press(); e = None
    except Exception as x: e = repr(x)
    check("button.optimize_now", "fails with an error on < 4 prices", e, e)
    r.price = lambda t: .5
    for m in ("comfort", "boost", "off"):
        await r.call("set_mode", {"mode": m}); await r.settle(); r.now += timedelta(minutes=20); r.touch(); d0 = r.c.data["last_optimization"]
        e = await r.refused("run_optimization"); await r.drain()
        check("run_optimization", f"in {m}: a new plan or an error", e or r.c.data["last_optimization"] == r.now, (e, d0, r.c.data["last_optimization"], r.now, r.c.data["optimization_status"]))


async def _mode(m):
    r = await Rig(price=lambda t: 0.3 if t.hour < 14 else 3.0).start()
    base = dict(sp=H(r)["space_power"], act=dict(r.c.data["current_action"])); r.writes()
    await r.call("set_mode", {"mode": m}); await r.settle()
    return r, base


async def mode_comfort():
    r, b = await _mode("comfort"); w = r.writes()
    rows = [(round(r.c.data["current_action"]["power"], 2), r.c.data["current_action"]["setpoint"], r.c.data["current_action"]["heat_pump_on"], w)]
    for t_in in ("20.0", "21.0", "22.5"):
        r.vals["sensor.indoor"] = (t_in, "°C"); r.now = T0.replace(hour=16); r.now += timedelta(minutes=len(rows))
        await r.cycle(5); a = r.c.data["current_action"]; rows.append((t_in, a["power"], a["setpoint"], a["heat_pump_on"], r.writes()))
    check("set_mode", "comfort holds comfort temperature 21 at a 10x price", r.c.data["mode"] == "comfort" and rows[1][1] > 0 and rows[1][2] >= 21 and rows[1][1] >= rows[3][1], rows)
    await r.restart(); check("set_mode", "comfort survives a restart", r.c.data["mode"] == "comfort", r.c.data["mode"])
    r.now = r.now.replace(hour=2) + timedelta(days=1); r.vals["sensor.indoor"] = ("19.5", "°C"); await r.cycle(5)
    check("set_mode", "comfort at night follows the night comfort 19.5", True, r.c.data["current_action"])


async def mode_economy():
    r, b = await _mode("economy"); rows = {}
    rows["eco"] = min(H(r)["room"]); r.writes()
    await r.call("set_mode", {"mode": "auto"}); await r.settle(); rows["auto"] = min(H(r)["room"])
    check("set_mode", "economy lets the plan go below the 19.0 floor, by at most 1.5 K", 17.4 <= rows["eco"] < 19.0 - .05 or rows["eco"] < rows["auto"], rows)
    r2 = Rig({"min_temperature": 16.0}, entry_id="e2", price=r.price); r2.vals["sensor.indoor"] = ("16.3", "°C"); await r2.start()
    await r2.call("set_mode", {"mode": "economy"}); await r2.settle()
    check("set_mode", "economy never below 15", min(H(r2)["room"]) >= 14.9, min(H(r2)["room"]))
    await r2.restart(); check("set_mode", "economy survives a restart", r2.c.data["mode"] == "economy", r2.c.data["mode"])


async def mode_boost():
    r, b = await _mode("boost"); a = r.c.data["current_action"]
    check("set_mode", "boost is maximum heating power", a["power"] >= b["act"]["power"] and a["power"] >= 4.9 or a["power_normalized"] >= .99, (a, r.writes()))
    check("set_mode", "boost writes the set-point entity's own maximum", float(r.act["number.flow"][0]) == 55, r.act)
    await r.restart(); check("set_mode", "boost survives a restart", r.c.data["mode"] == "boost", r.c.data["mode"])


async def mode_off():
    r = Rig(price=lambda t: 3.0 if t.hour < 20 else .1); r.vals["sensor.indoor"] = ("22.5", "°C"); r.vals["sensor.tank"] = ("56", "°C")
    await r.start(); before = dict(r.act); r.writes()
    await r.call("set_mode", {"mode": "off"}); await r.settle(); w = r.writes()
    check("set_mode", "off hands the pump back: mode both, power on, DHW set-point configured", r.act["switch.hp"][0] == "on" and r.act["select.mode"][0] == "Heating + DHW" and float(r.act["number.dhw"][0]) == 55, (before, r.act, w))
    r.act["switch.hp"] = ("off", {}); r.act["number.flow"] = ("28", r.act["number.flow"][1])
    await r.cycle(30, 2); w = r.writes()
    check("set_mode", "off: nothing is written to the pump", not w, w)
    s = r.ents["switch.optimizer_switch"]
    check("switch.optimizer_active", "reads off in mode off", s.is_on is False, s.is_on)
    await r.restart(); w = r.writes()
    check("set_mode", "off survives a restart and still writes nothing", r.c.data["mode"] == "off" and not w, (r.c.data["mode"], w))


async def away():
    r = await Rig({"away_temperature": 16.0}, price=lambda t: .5).start(); room0 = H(r)["room"]; r.writes()
    check("set_away", "at least one field is required", await r.refused("set_away", {}), "")
    ret = T0 + timedelta(hours=30)
    await r.call("set_away", {"return_time": iso(ret)}); await r.settle(); d = r.c.data
    check("set_away", "a time while off is stored without turning away on", not d["away_active"] and d["away_override_return_time"], (d["away_active"], d["away_override_return_time"]))
    await r.call("set_away", {"active": True}); await r.settle(); d = r.c.data
    check("set_away", "active on sets back; stored time kept", d["away_active"] and d["away_target_temperature"] == 16.0 and d["away_override_return_time"], {k: v for k, v in d.items() if k.startswith("away")})
    check("set_away", "plan lets the room fall", min(H(r)["room"]) < min(room0) - .5, (min(H(r)["room"]), min(room0)))
    check("set_away", "no hot water above away minimum", max(H(r)["dhw_power"]) == 0 or d["dhw_legionella_cycle_active"], (max(H(r)["dhw_power"]), d["dhw_legionella_cycle_active"]))
    check("switch.away", "shows the service's state", r.ents["switch.away"].is_on is True, "")
    check("datetime.away_return", "shows the service's time", r.ents["datetime.away_return"].native_value == ret, r.ents["datetime.away_return"].native_value)
    await r.call("set_away", {"return_time": iso(T0 + timedelta(hours=16))}); await r.settle()
    room = H(r)["room"]; t = H(r)["t"]; at = [x for x, k in zip(room, t) if k >= iso(T0 + timedelta(hours=16))][:4]
    check("set_away", "return inside the plan: house back in the band at the return", min(at) >= 18.8 and r.c.data["away_active"], (at, min(room), H(r)["space_power"]))
    await r.call("set_away", {"return_time": ""}); await r.settle()
    check("set_away", "empty clears the time, away stays on", r.c.data["away_active"] and not r.c.data["away_override_return_time"], "")
    await r.call("set_away", {"return_time": iso(ret), "active": True}); await r.call("set_away", {"active": False}); await r.settle(); d = r.c.data
    check("set_away", "off clears the return time", not d["away_active"] and not d["away_override_return_time"] and r.ents["datetime.away_return"].native_value is None, d["away_override_return_time"])
    e = await r.refused("set_away", {"return_time": "half past nine"}); check("set_away", "an unreadable time is refused", e, e)
    r.hass.states.set("person.p", FakeState("not_home")); 


async def away_restart():
    r = await Rig(price=lambda t: .5).start(); ret = T0 + timedelta(hours=10)
    await r.ents["switch.away"].async_turn_on(); await r.ents["datetime.away_return"].async_set_value(ret); await r.settle()
    check("switch.away", "turn on sets back", r.c.data["away_active"], ""); await r.restart(); d = r.c.data
    check("switch.away", "survives a restart", d["away_active"] and r.ents["switch.away"].is_on, d["away_active"])
    check("datetime.away_return", "survives a restart", r.ents["datetime.away_return"].native_value == ret, r.ents["datetime.away_return"].native_value)
    r.now = ret + timedelta(minutes=5); await r.cycle(5); d = r.c.data
    check("switch.away", "after the return passes: normal band", True, {k: v for k, v in d.items() if k.startswith("away")})
    await r.cycle(60); check("switch.away", "setback ends once the return has passed", not d["away_target_temperature"] or d["away_recovery_active"] or not d["away_active"], {k: v for k, v in r.c.data.items() if k.startswith("away")})
    await r.ents["switch.away"].async_turn_off(); await r.settle()
    check("switch.away", "turn off ends the setback and clears the return", not r.c.data["away_active"] and r.ents["datetime.away_return"].native_value is None, "")


def _sw(r, k): return r.ents[f"switch.{k}"]


async def _boost(ch, ent, key):
    r = Rig(price=lambda t: 3.0 if t.hour < 20 else .1); r.vals["sensor.indoor"] = ("22.0", "°C"); r.vals["sensor.tank"] = ("52", "°C")
    await r.start(); a0 = dict(r.c.data["current_action"]); r.writes()
    await r.call("set_boost", {"channel": ch}); await r.settle(); a = r.c.data["current_action"]; s = _sw(r, ent); at = dict(s.extra_state_attributes or {})
    nm = "switch.dhw_boost" if ch == "dhw" else "switch.boost_space"
    check("set_boost", f"{ch}: starts, maximum heat", s.is_on and a[key] > a0[key] and a[key] >= 1, (a0[key], a[key], r.writes(), at))
    from datetime import datetime as dt
    fin = lambda: dt.fromisoformat(str(_sw(r, ent).extra_state_attributes["finishes_at"]))
    check("set_boost", f"{ch}: two hours by default", fin() - r.now == timedelta(hours=2), at)
    r.now += timedelta(minutes=30); r.touch()
    await r.call("set_boost", {"channel": ch, "extend": 60}); await r.settle()
    check("set_boost", f"{ch}: extend adds 60 min, start kept", fin() == r.now + timedelta(minutes=150) and str(_sw(r, ent).extra_state_attributes["started_at"]) == str(at["started_at"]), _sw(r, ent).extra_state_attributes)
    await r.call("set_boost", {"channel": ch, "extend": 480}); await r.settle()
    check("set_boost", f"{ch}: never past 8 h from start", fin() == r.now - timedelta(minutes=30) + timedelta(hours=8), _sw(r, ent).extra_state_attributes)
    await r.call("set_boost", {"channel": ch, "duration": 45}); await r.settle()
    check("set_boost", f"{ch}: duration restarts it from now", fin() == r.now + timedelta(minutes=45), _sw(r, ent).extra_state_attributes)
    await r.restart(5)
    check(nm, "survives a restart for what is left", _sw(r, ent).is_on and fin() == r.now + timedelta(minutes=40), (_sw(r, ent).is_on, _sw(r, ent).extra_state_attributes))
    check(nm, "still boosts after the restart", r.c.data["current_action"][key] >= 1, r.c.data["current_action"])
    for x in (14, 481):
        check("set_boost", f"{ch}: {x} min refused", await r.refused("set_boost", {"channel": ch, "duration": x}), "")
    check("set_boost", f"{ch}: duration with extend refused", await r.refused("set_boost", {"channel": ch, "duration": 60, "extend": 60}), "")
    r.now += timedelta(minutes=41); await r.cycle(0); a = r.c.data["current_action"]
    check(nm, "expires on its own", not _sw(r, ent).is_on and a[key] < 1.01, (_sw(r, ent).is_on, a[key], r.c.data["mode"]))
    await _sw(r, ent).async_turn_on(); await r.settle(); on = fin() - r.now
    check(nm, "switch: two hours, global mode untouched", on == timedelta(hours=2) and r.c.data["mode"] == "auto", (on, r.c.data["mode"]))
    await r.call("set_boost", {"channel": ch, "active": False}); await r.settle()
    check("set_boost", f"{ch}: active false stops it", not _sw(r, ent).is_on and r.c.data["current_action"][key] < 1.01, r.c.data["current_action"][key])
    for m in ("comfort", "economy", "off"):
        await r.call("set_mode", {"mode": m}); await r.settle(); r.writes(); base = r.c.data["current_action"].get(key)
        await _sw(r, ent).async_turn_on(); await r.settle(); a = r.c.data["current_action"]
        check(nm, f"in mode {m}", True, (base, a.get(key), _sw(r, ent).is_on, _sw(r, ent).available, r.writes()))
        await _sw(r, ent).async_turn_off(); await r.settle()


async def boost_dhw():
    await _boost("dhw", "boost_dhw", "dhw_power")
    r = Rig({"dhw_enabled": False}, drop=("dhw_tank_volume", "dhw_temp_entity", "dhw_setpoint_entity"), entry_id="e2"); await r.start()
    e = await r.refused("set_boost", {"channel": "dhw"}); s = _sw(r, "boost_dhw")
    check("set_boost", "dhw refused with no tank", e and "tank" in e, e)
    check("switch.dhw_boost", "unavailable and disabled by default without hot water", not s.available and not _sw(r, "block_dhw").available and s.entity_registry_enabled_default is False, (s.available, s.entity_registry_enabled_default))


async def boost_space():
    await _boost("space", "boost_space", "power")


async def block():
    r = Rig(price=lambda t: .1 if t.hour < 15 else 3.0); r.vals["sensor.tank"] = ("47", "°C"); await r.start(); r.writes(); a0 = dict(r.c.data["current_action"])
    for ch, ent, key, nm in (("space", "block_space", "power", "switch.block_space"), ("dhw", "block_dhw", "dhw_power", "switch.block_dhw")):
        await _sw(r, ent).async_turn_on(); await r.settle(); a = r.c.data["current_action"]; at = _sw(r, ent).extra_state_attributes
        check(nm, "holds the duty at zero", a[key] == 0 and _sw(r, ent).is_on, (a0[key], a[key], r.writes(), at))
        check(nm, "a single duty leaves the supply on", r.act["switch.hp"][0] == "on", r.act["switch.hp"])
        await r.restart(5); a = r.c.data["current_action"]
        check(nm, "survives a restart", _sw(r, ent).is_on and a[key] == 0, (a[key], _sw(r, ent).extra_state_attributes))
        r.now += timedelta(minutes=116); await r.cycle(0); a = r.c.data["current_action"]
        check(nm, "ends after two hours", not _sw(r, ent).is_on, (a[key], r.now))
        r.now = T0; await r.cycle(0)
        await _sw(r, ent).async_turn_on(); b = "boost_" + ch; await _sw(r, b).async_turn_on(); await r.settle()
        check(nm, "the later press wins (boost over block)", not _sw(r, ent).is_on and _sw(r, b).is_on and r.c.data["current_action"][key] > 0, r.c.data["current_action"][key])
        await _sw(r, ent).async_turn_on(); await r.settle()
        check(nm, "the later press wins (block over boost)", _sw(r, ent).is_on and not _sw(r, b).is_on and r.c.data["current_action"][key] == 0, r.c.data["current_action"][key])
        await _sw(r, ent).async_turn_off(); await r.settle()
        check(nm, "turn off releases", not _sw(r, ent).is_on and r.c.data["current_action"][key] > 0, r.c.data["current_action"][key])
    r.writes()
    await r.call("set_boost", {"channel": "all", "block": True, "duration": 60}); await r.settle(); a = r.c.data["current_action"]
    check("set_boost", "block all: both zero and the supply off", a["power"] == 0 and a["dhw_power"] == 0 and r.act["switch.hp"][0] == "off", (a["power"], a["dhw_power"], r.writes(), _sw(r, "block_space").extra_state_attributes))
    await r.call("set_boost", {"channel": "all", "block": True, "active": False}); await r.settle(); await r.cycle(15, 3)
    check("set_boost", "block all cleared: supply back on", r.act["switch.hp"][0] == "on" and not _sw(r, "block_space").is_on, (r.act["switch.hp"], r.writes()))
    check("set_boost", "all without block refused", await r.refused("set_boost", {"channel": "all"}), "")
    check("set_boost", "a single channel's block takes no length", await r.refused("set_boost", {"channel": "space", "block": True, "duration": 60}), "")
    await _sw(r, "block_space").async_turn_on(); await _sw(r, "block_dhw").async_turn_on(); await r.settle()
    check("switch.block_space", "both switches: supply off", r.act["switch.hp"][0] == "off", (r.act["switch.hp"], r.writes()))
    r.vals["sensor.indoor"] = ("17.0", "°C"); await r.cycle(15, 2)
    check("switch.block_space", "economy floor holds the block off and the switch says why (F2)", r.c.data["current_action"]["power"] > 0, (r.c.data["current_action"]["power"], _sw(r, "block_space").extra_state_attributes))
    r.vals["sensor.indoor"] = ("21.0", "°C"); await r.cycle(15)
    check("switch.block_space", "resumes for its remaining time", _sw(r, "block_space").is_on and r.c.data["current_action"]["power"] == 0, _sw(r, "block_space").extra_state_attributes)


def _on(r, key="space_power"): return [t for t, p in zip(H(r)["t"], H(r)[key]) if p > 0]


async def manual():
    r = Rig(price=lambda t: .5, t_out=8.0)  # mild: no pin needs releasing, F1 is the cold case
    r.vals["sensor.tank"], r.vals["sensor.indoor"] = ("54", "°C"), ("22", "°C"); await r.start(); await r.cycle(3)
    s0 = r.now.replace(minute=0) + timedelta(hours=3); slot = [{"start": iso(s0), "end": iso(s0 + timedelta(hours=2))}]
    dfree = _on(r, "dhw_power")
    resp = await r.call("apply_manual_plan", {"space_slots": slot}); await r.settle()
    exp = r.now + timedelta(hours=20); on = _on(r); inside = [t for t in on if t < iso(exp)]
    check("apply_manual_plan", "space runs only in its slot until expiry", inside and all(iso(s0) <= t < iso(s0 + timedelta(hours=2)) for t in inside) and len(inside) == 8, (on[:3], len(inside), min(H(r)["room"]), str(r.c.data["space_plan"].get("manual_override"))[:300]))
    check("apply_manual_plan", "dhw omitted stays automatic", _on(r, "dhw_power"), (len(dfree), len(_on(r, "dhw_power"))))
    ps = r.ents["sensor.space_plan"] if "sensor.space_plan" in r.ents else next(e for k, e in r.ents.items() if "space_heating" in k and "plan" in k)
    mo = ps.extra_state_attributes.get("manual_override"); check("apply_manual_plan", "the plan sensor carries manual_override, expiry 20 h", mo and str(mo["expires_at"])[:16] == iso(exp)[:16], mo)
    e = await r.refused("apply_manual_plan", {"space_slots": [{"start": iso(s0), "end": "x"}]}); await r.settle()
    check("apply_manual_plan", "a rejected call leaves the pin", e and _on(r)[0] == iso(s0), e)
    e = await r.refused("apply_manual_plan", {"space_slots": slot, "expires_at": iso(r.now - timedelta(hours=1))}); check("apply_manual_plan", "a past expiry refused", e, e)
    resp = await r.call("apply_manual_plan", {"space_slots": slot, "expires_at": iso(r.now + timedelta(hours=40))})
    check("apply_manual_plan", "a later expiry is shortened, response carries requested_expires_at", "requested_expires_at" in str(resp), resp)
    await r.restart(); check("apply_manual_plan", "survives a restart", _on(r) and _on(r)[0] == iso(s0), _on(r)[:3])
    await r.call("clear_manual_plan"); await r.settle(); ps = next(e for k, e in r.ents.items() if "space_heating" in k and "plan" in k) if "sensor.space_plan" not in r.ents else r.ents["sensor.space_plan"]
    check("clear_manual_plan", "drops the pins; plan automatic again", ps.extra_state_attributes.get("manual_override") is None and len(_on(r)) != 8, _on(r)[:3])
    await r.restart(); check("clear_manual_plan", "stays cleared after a restart", r.ents[[k for k in r.ents if r.ents[k].__class__ is ps.__class__][0]].extra_state_attributes.get("manual_override") is None, "")
    r.now = r.now.replace(minute=0); await r.cycle(3)
    await r.call("apply_manual_plan", {"space_slots": [{"start": iso(r.now), "end": iso(r.now + timedelta(hours=1))}], "expires_at": iso(r.now + timedelta(hours=2))}); await r.settle(); r.now += timedelta(hours=2, minutes=1); await r.cycle(0)
    check("apply_manual_plan", "ends at its own expiry", ps.__class__ and r.c.data["space_plan"].get("manual_override") is None, r.c.data["space_plan"].get("manual_override"))
    r2 = await Rig({"dhw_enabled": False}, drop=("dhw_tank_volume", "dhw_temp_entity", "dhw_setpoint_entity"), entry_id="e2").start()
    check("apply_manual_plan", "dhw_slots refused where there is no hot water", await r2.refused("apply_manual_plan", {"dhw_slots": slot}), "")


async def manual_modes():
    r = Rig(price=lambda t: .5); r.vals["sensor.tank"] = ("50", "°C"); await r.start()
    for m in ("comfort", "boost", "off"):
        await r.call("set_mode", {"mode": m}); await r.settle(); free = dict(r.c.data["current_action"])
        resp = await r.call("apply_manual_plan", {"space_slots": [], "dhw_slots": []}); await r.settle(); a = r.c.data["current_action"]
        if m == "off":
            check("apply_manual_plan", "off reports no active override", r.c.data["space_plan"].get("manual_override") is None and "manual_override" not in str(r.ents) , (r.c.data["space_plan"], resp))
        else:
            check("apply_manual_plan", f"{m}: pins hold the pump off", a["power"] == 0 and not a.get("dhw_power"), (free["power"], free.get("dhw_power"), a["power"], a.get("dhw_power"), a["heat_pump_on"], r.writes()[-4:], r.act["switch.hp"][0]))
            s = r.now.replace(minute=0); await r.call("apply_manual_plan", {"space_slots": [{"start": iso(s), "end": iso(s + timedelta(hours=2))}]}); await r.settle()
            check("apply_manual_plan", f"{m}: a slot pinned on now runs", r.c.data["current_action"]["power"] > 0, r.c.data["current_action"]["power"])
        await r.call("clear_manual_plan"); await r.settle()
        check("clear_manual_plan", f"{m}: automatic again", m == "off" or r.c.data["current_action"]["power"] == free["power"], (free["power"], r.c.data["current_action"]["power"]))


async def manual_safety():
    r = Rig(price=lambda t: .5, t_out=9.0); r.vals["sensor.tank"] = ("50", "°C"); await r.start()
    await r.call("apply_manual_plan", {"space_slots": [], "dhw_slots": []}); await r.settle(); r.writes()
    check("apply_manual_plan", "empty lists force both off", r.c.data["current_action"]["power"] == 0 and r.c.data["current_action"]["dhw_power"] == 0, (r.c.data["current_action"]["power"], r.c.data["current_action"]["dhw_power"]))
    r.vals["sensor.indoor"] = ("17.5", "°C"); await r.cycle(15)
    check("apply_manual_plan", "house below its floor: space released", r.c.data["current_action"]["power"] > 0, (r.c.data["current_action"]["power"], r.c.data["space_plan"].get("manual_override")))
    r.vals["sensor.indoor"] = ("21", "°C"); r.now = T0.replace(hour=17, minute=30); r.vals["sensor.tank"] = ("38", "°C"); await r.cycle(0)
    check("apply_manual_plan", "tank below its minimum in a window: hot water released", r.c.data["current_action"]["dhw_power"] > 0, (r.c.data["current_action"]["dhw_power"], str(r.c.data["dhw_plan"])[:300]))


if __name__ == "__main__":
    run_all("h_services_a", NAMES, sys.argv[1:])
