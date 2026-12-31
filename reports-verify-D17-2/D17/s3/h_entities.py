"""D17-s3 entities: climate, optimizer switch, hybrid switches, external-heat override, experiments, comfort weight.

metric: count of documented promises (README.md entity tables and the prose under them, docs/how-it-works.md) whose check fails
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_entities.py [scenario ...]
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: linux x86_64 cloud box, 4 cores
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *  # noqa: F401,F403,E402
from rig import check, run_all  # noqa: E402

NAMES = ["clim_modes", "clim_target", "clim_states", "opt_switch", "hybrid", "extheat", "sysid_step", "sysid_sweep", "comfort_weight", "away_states"]
H = lambda r: r.c.data["horizon"]  # noqa: E731
C = "climate.climate"


async def clim_modes():
    r = await Rig(price=lambda t: .5).start(); e = lambda: r.ents[C]
    N = "climate.heat_pump_optimizer"
    for hv, want in (("off", "off"), ("heat", "comfort"), ("auto", "auto")):
        await e().async_set_hvac_mode(hv); await r.settle(); check(N, f"hvac {hv} -> mode {want}, shown back", r.c.data["mode"] == want and str(e().hvac_mode) == hv, (r.c.data["mode"], str(e().hvac_mode)))
    for p in ("comfort", "economy", "boost", "auto"):
        await e().async_set_preset_mode(p); await r.settle(); check(N, f"preset {p}", r.c.data["mode"] == p and e().preset_mode == p, (r.c.data["mode"], e().preset_mode, str(e().hvac_mode), str(e().hvac_action)))
        await r.restart(); check(N, f"preset {p} survives a restart", e().preset_mode == p, e().preset_mode)
    await e().async_turn_off(); await r.settle(); a = str(e().hvac_mode); await e().async_turn_on(); await r.settle(); check(N, "turn off / turn on", a == "off" and str(e().hvac_mode) == "auto", (a, str(e().hvac_mode)))
    at = e().extra_state_attributes; check(N, "hot-water status and predictive factors ride in the attributes", any("dhw" in k for k in at) and any("wind" in k or "solar" in k for k in at), sorted(at))
    r.hass.states.set("sensor.indoor", FakeState("unavailable")); r.vals.pop("sensor.indoor"); r.extra["sensor.indoor"] = "unavailable"; await r.cycle(30, 2)
    check(N, "no indoor reading: not shown as measured", not e().available or e().current_temperature is None, (e().available, e().current_temperature))
    r2 = await Rig({"two_zone_mode": "on", "lower_floor_temp_entity": "sensor.low"}, states={"sensor.low": ("20.2", {"unit_of_measurement": "°C"})}, entry_id="e2").start(); at = r2.ents[C].extra_state_attributes
    check(N, "zone temperatures ride in the attributes", 20.2 in at.values(), {k: v for k, v in at.items() if "floor" in k or "zone" in k})


async def clim_target():
    N = "climate.heat_pump_optimizer"
    r = await Rig({"comfort_learning_enabled": True}, price=lambda t: .5).start(); e = lambda: r.ents[C]
    room0 = H(r)["room"]; n0 = r.c.data["comfort_learning"]["overrides"]
    await e().async_set_temperature(temperature=22.5); await r.settle()
    check(N, "target set and shown", e().target_temperature == 22.5, e().target_temperature)
    room1 = H(r)["room"]; check(N, "the plan keeps to the day and night comfort temperatures (strings.json target_temperature; see F7)", abs(sum(room1) - sum(room0)) / 96 < .1, (round(sum(room0) / 96, 2), round(sum(room1) / 96, 2), r.c.data["comfort_temp_day"], r.c.data["comfort_temp_night"]))
    check(N, "setting it records a comfort-weight observation", r.c.data["comfort_learning"]["overrides"] == n0 + 1, r.c.data["comfort_learning"])
    await r.reload(); a = e().target_temperature; await r.restart(); check(N, "survives a reload and a restart", a == 22.5 and e().target_temperature == 22.5, (a, e().target_temperature))
    try: await e().async_set_temperature(temperature=30); x = None
    except Exception as err: x = repr(err)
    check(N, "a target outside the band is refused", x and e().target_temperature == 22.5, x)


async def clim_states():
    """The target against the day/night, weekend and holiday comfort temperatures the plan also reads."""
    N = "climate.heat_pump_optimizer"
    for name, cfg, t0, st in (("weekday defaults", {}, T0, {}), ("weekday comfort_temp_day set 21", {"comfort_temp_day": 21.0, "comfort_temp_night": 19.5}, T0, {}),
                          ("Saturday, weekend section", {"comfort_temp_day_weekend": 21.0, "comfort_temp_night_weekend": 20.0}, T0 + timedelta(days=3), {}),
                          ("holiday", {"holiday_calendar_entity": "calendar.h", "holiday_comfort_temp_day": 21.0}, T0, {"calendar.h": ("on", {"start_time": "2026-01-14 00:00:00", "end_time": "2026-01-16 00:00:00", "all_day": True, "message": "x"})})):
        fresh(); r = await Rig(cfg, t0=t0, price=lambda t: .5, states=st).start(); a = sum(H(r)["room"]) / 96
        await r.ents[C].async_set_temperature(temperature=22.5); await r.settle(); await r.reload(); b = sum(H(r)["room"]) / 96
        check(N, f"{name}: the plan keeps to that day's comfort temperatures (see F7)", abs(b - a) < .1, (round(a, 2), round(b, 2), r.c.data["comfort_temp_day"], r.c.data["comfort_temp_night"], r.ents[C].target_temperature))
        await r.call("set_mode", {"mode": "comfort"}); await r.settle(); check(N, f"{name}: comfort mode holds the target", r.c.data["current_action"]["setpoint"] == 22.5, r.c.data["current_action"]["setpoint"])


async def opt_switch():
    N = "switch.optimizer_active"; r = await Rig(price=lambda t: .5).start(); s = lambda: r.ents["switch.optimizer_switch"]
    for m in ("comfort", "economy", "boost"):
        await r.call("set_mode", {"mode": m}); await r.settle(); await s().async_turn_on(); await r.settle(); check(N, f"on over {m} never clobbers it", r.c.data["mode"] == m, r.c.data["mode"])
    r.act["number.flow"] = ("33", r.act["number.flow"][1]); await r.call("set_mode", {"mode": "auto"}); await r.settle(); await r.cycle(30, 2); r.writes()
    await s().async_turn_off(); await r.settle(); await r.cycle(15); check(N, "off hands back mode, hot water and power", r.act["select.mode"][0] == "Heating + DHW" and float(r.act["number.dhw"][0]) == 55 and r.act["switch.hp"][0] == "on", (r.act, r.writes()))
    r.act["number.flow"] = ("29", r.act["number.flow"][1]); await r.cycle(15, 2); check(N, "off: a hand-set value is left alone", r.act["number.flow"][0] == "29", r.act["number.flow"][0])
    await r.restart(); check(N, "off survives a restart", s().is_on is False, ""); await s().async_turn_on(); await r.settle(); check(N, "on from off is auto and writes again", r.c.data["mode"] == "auto" and r.writes(), r.c.data["mode"])


async def hybrid():
    cfg = {"hybrid_source_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "hybrid_source_cost": .05, "hybrid_source_capacity_kw": 12.0}
    price = lambda t: 2.0  # noqa: E731
    r = await Rig(cfg, price=price).start(); st = lambda: next(e for k, e in r.ents.items() if k.startswith("sensor") and "hybrid" in k)
    kwh = lambda: round(sum(H(r)["space_power"]) / 4, 2)  # noqa: E731
    a = (st().native_value, kwh()); r2 = await Rig({k: v for k, v in cfg.items() if not k.startswith("hybrid")}, price=price, entry_id="e2").start(); base = round(sum(H(r2)["space_power"]) / 4, 2)
    check("switch.hybrid_source", "created only with the option", "switch.hybrid_source" not in r2.ents and "switch.hybrid_source" in r.ents, "")
    dt_util.freeze(r.now); check("switch.hybrid_source", "available and cheap: the plan buys less from the pump", a[1] < base - 1, (a, base))
    await r.ents["switch.hybrid_source"].async_turn_off(); await r.settle(); b = (st().native_value, kwh()); check("switch.hybrid_source", "off: status disabled, the plan heats with the pump alone", b[0] == "disabled" and abs(b[1] - base) < 1, (b, base))
    await r.restart(); check("switch.hybrid_source", "off survives a restart", st().native_value == "disabled" and not r.ents["switch.hybrid_source"].is_on, st().native_value)
    await r.ents["switch.hybrid_source"].async_turn_on(); await r.settle(); check("switch.hybrid_source", "on again: planned", abs(kwh() - a[1]) < 1, (st().native_value, kwh()))
    await r.ents["switch.hybrid_manual"].async_turn_on(); await r.settle(); c = (st().native_value, kwh()); check("switch.hybrid_manual", "status manual; source out of the plan", c[0] == "manual" and abs(c[1] - base) < 1, (c, base))
    await r.restart(); check("switch.hybrid_manual", "survives a restart", st().native_value == "manual" and r.ents["switch.hybrid_manual"].is_on, st().native_value)
    await r.ents["switch.hybrid_manual"].async_turn_off(); await r.settle(); check("switch.hybrid_manual", "off resumes planning", abs(kwh() - a[1]) < 1, (st().native_value, kwh()))


async def extheat():
    N = "switch.external_heat_ignore_block"
    cfg = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood", "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.fire", "buffer_tank_volume": 500.0}
    r = Rig(cfg, states={"sensor.wood": ("70", {"unit_of_measurement": "°C"}), "binary_sensor.fire": "off"}); r.vals["sensor.tank"] = ("48", "°C"); await r.start()
    kwh = lambda: round(sum(H(r)["dhw_power"][:18]) / 4, 2)  # noqa: E731
    s = lambda: r.ents["switch.external_heat_ignore_block"]; bs = lambda: next(e for k, e in r.ents.items() if k.startswith("binary") and "external_heat" in k)
    off = kwh(); r.extra["binary_sensor.fire"] = "on"; await r.cycle(5, 3); fire = kwh(); check(N, "setup: a fire holds discretionary hot water back", bs().is_on and fire < off - .5, (off, fire))
    await s().async_turn_on(); await r.settle(); ign = kwh(); at = bs().extra_state_attributes
    check(N, "on: planned as if there were no fire, the fire still shown", ign > fire + .5 and bs().is_on and at.get("block_ignored") is True, (off, fire, ign, at.get("block_ignored")))
    await r.restart(); check(N, "stays on across a restart", s().is_on and kwh() > fire + .5, (s().is_on, kwh()))
    r.now += timedelta(hours=26); await r.cycle(5, 2); check(N, "stays on until turned off (a day later)", s().is_on, "")
    await s().async_turn_off(); await r.settle(); await r.cycle(5); check(N, "off: the block is back", not s().is_on and "block_ignored" not in bs().extra_state_attributes, kwh())
    r2 = await Rig({**cfg, "external_heat_detection_enabled": False}, price=lambda t: .5, states=r.extra, entry_id="e2").start(); a = H(r2)["space_power"]; await r2.ents["switch.external_heat_ignore_block"].async_turn_on(); await r2.settle()
    check(N, "does nothing while detection is off", max(abs(x - y) for x, y in zip(H(r2)["space_power"], a)) < .2, "")


NIGHT = T0.replace(hour=22, minute=1)
saw = lambda t: .1 if t.hour >= 23 or t.hour < 5 else 1.0  # noqa: E731


async def sysid_step():
    N = "button.learning_run_system_identification"
    r = await Rig(t0=NIGHT, t_out=3.0, price=saw).start()
    try: await r.ents["button.system_identification"].async_press(); x = None
    except Exception as e: x = repr(e)
    check(N, "option off: refused with an error naming the option", x and "turned off" in x, x)
    r = await Rig({"system_identification_enabled": True, "pump_duty_mode": "off"}, t0=NIGHT, t_out=3.0, price=saw, entry_id="e2").start(); ph = lambda: r.c.data["system_identification"]["phase"]
    await r.ents["button.system_identification"].async_press(); await r.settle(); check(N, "armed; the button is then unavailable", ph() == "armed" and not r.ents["button.system_identification"].available, (ph(), r.c.data["system_identification"]))
    await r.restart(5); check(N, "armed survives a restart", ph() == "armed", ph()); seq, pw, room, slab = [], [], 21.0, 24.4
    for i in range(40):
        a = r.c.data["current_action"]; p = a.get("power", 0); slab += (p * 3.0 - .8 * (slab - room)) / 5 * .25; room += (.8 * (slab - room) - .15 * (room - 3)) / 10 * .25; r.vals["sensor.indoor"] = (f"{room:.2f}", "°C"); r.vals["sensor.power"] = (f"{p + .05:.2f}", "kW")
        await r.cycle(15); seq.append((r.now.strftime("%H:%M"), ph())); pw.append((ph(), a.get("mode"), round(p, 1)))
    phases = [p for i, (_, p) in enumerate(seq) if i == 0 or seq[i - 1][1] != p]; first = next((t for t, p in seq if p not in ("armed", "idle")), None)
    check(N, "steps in the cheap night window: settling, step, relax, done", all(p in phases for p in ("settling", "step", "relax", "done")) and first and first[:2] in ("23", "00", "01"), (phases, first, [x for x in pw if x[0] == "step"][:3], r.c.data["system_identification"]["result"]))
    check(N, "the step is a commanded heating step", any(m == "system_identification" for _, m, _ in pw), sorted({(a, b) for a, b, _ in pw}, key=str))
    r = await Rig({"system_identification_enabled": True}, t0=NIGHT, t_out=3.0, price=saw, entry_id="probe").start(); await r.ents["button.system_identification"].async_press(); await r.settle(); check(N, "on a duty-controlled pump the press arms the documented ceiling probe", ph() == "armed" and "probe" in r.c.data["system_identification"]["kind"], r.c.data["system_identification"]["kind"])
    for nm, kw in {"too cold (-12)": dict(t_out=-12.0), "too mild (14)": dict(t_out=14.0), "never cheap at night": dict(price=lambda t: 1.0 if t.hour >= 23 or t.hour < 5 else .1)}.items():
        r = await Rig({"system_identification_enabled": True}, entry_id="n" + nm[:7], **{**dict(t0=NIGHT, t_out=3.0, price=saw), **kw}).start(); await r.ents["button.system_identification"].async_press(); await r.settle(); await r.cycle(60, 5); check(N, f"does not run: {nm}", ph() == "armed", ph())
    r = await Rig({"system_identification_enabled": True}, entry_id="abort", t0=NIGHT, t_out=3.0, price=saw).start(); await r.ents["button.system_identification"].async_press(); await r.settle(); await r.cycle(30, 3); a = ph(); r.vals["sensor.indoor"] = ("23.2", "°C"); await r.cycle(15); check(N, "aborts when the room drifts too far", a in ("settling", "step") and ph() in ("aborted", "idle", "armed"), (a, ph(), r.c.data["system_identification"]["result"]["reason"]))


async def sysid_sweep():
    N = "button.learning_measure_power_response"
    r = await Rig({"system_identification_enabled": True, "heat_pump_min_power": .8}, t0=NIGHT, t_out=3.0, price=saw).start(); b = r.ents["button.power_response_sweep"]; ph = lambda: r.c.data["system_identification"]
    d0 = dict(r.cfg())
    try: await b.async_press(); x = None
    except Exception as e: x = repr(e)
    await r.settle(); check(N, "arms the sweep on a pump with duty control, a flow set-point and a power meter", x is None and ph()["phase"] == "armed" and ph()["kind"] == "power_sweep", (x, ph()))
    seq = []; room = 21.0
    for i in range(30):
        a = r.c.data["current_action"]; p = a.get("power", 0); room += (p * 3.0 - .15 * 18) / 15 * .25; r.vals["sensor.power"] = (f"{p + .05:.2f}", "kW"); r.vals["sensor.sup"] = (r.act["number.flow"][0], "°C")
        await r.cycle(15); seq.append((r.now.strftime("%H:%M"), ph()["phase"], round(p, 2), r.act["select.mode"][0], r.act["number.flow"][0]))
    step = [s for s in seq if s[1] == "step"]; check(N, "settles an hour, then holds up to five levels half an hour each, hot water paused", step and len({s[4] for s in step}) >= 2 and all(s[3] == "Heating" for s in step[1:]), [s for s in seq if s[1] == "step"])
    check(N, "it changes no setting", r.cfg() == d0, "")
    for nm, drop, cfg in (("no power meter", ("heat_pump_power_entity",), {}), ("duty control off", (), {"pump_duty_mode": "off"}), ("no flow set-point", ("space_setpoint_entity", "space_setpoint_unit"), {})):
        r = await Rig({"system_identification_enabled": True, **cfg}, drop=drop, t0=NIGHT, t_out=3.0, price=saw, entry_id="n" + nm[:6]).start(); b = r.ents["button.power_response_sweep"]
        try: await b.async_press(); x = None
        except Exception as e: x = repr(e)
        check(N, f"refused with an error: {nm}", x, x)
    r = await Rig(t0=NIGHT, price=saw, entry_id="noopt").start()
    try: await r.ents["button.power_response_sweep"].async_press(); x = None
    except Exception as e: x = repr(e)
    check(N, "refused with the option off", x, x)


async def comfort_weight():
    N = "button.learning_reset_comfort_weight"; r = await Rig({"comfort_learning_enabled": True}, price=lambda t: 1.0 if t.hour < 18 else .2).start(); w0 = r.c.data["comfort_weight"]
    for i in range(12):
        await r.ents[C].async_set_temperature(temperature=21.5 + (i % 3) * .5); await r.settle(); r.now += timedelta(hours=13); await r.cycle(0)
    w1 = r.c.data["comfort_weight"]; check(N, "setup: overrides moved the weight", w1 != w0, (w0, w1, r.c.data["comfort_learning"]))
    await r.restart(); check(N, "setup: learned weight kept over a restart", r.c.data["comfort_weight"] == w1, r.c.data["comfort_weight"])
    await r.ents["button.reset_comfort_weight"].async_press(); await r.settle(); check(N, "press returns the configured weight", r.c.data["comfort_weight"] == w0 and r.c.data["comfort_learning"]["evidence"] == 0, r.c.data["comfort_learning"])
    await r.restart(); check(N, "the reset survives a restart", r.c.data["comfort_weight"] == w0, r.c.data["comfort_weight"])


async def away_states():
    """The Away switch with a named state changed: presence, weekend, holiday, each mode."""
    N = "switch.away"
    for name, cfg, t0, st in (("weekend", {}, T0 + timedelta(days=3), {}), ("presence home", {"away_enabled": True, "away_presence_entity": "person.p"}, T0, {"person.p": "home"}),
                          ("presence not_home", {"away_enabled": True, "away_presence_entity": "person.p"}, T0, {"person.p": "not_home"}),
                          ("holiday", {"holiday_calendar_entity": "calendar.h", "holiday_comfort_temp_day": 22.0}, T0, {"calendar.h": ("on", {"start_time": "2026-01-14 00:00:00", "end_time": "2026-01-16 00:00:00", "all_day": True, "message": "x"})})):
        fresh(); r = await Rig(cfg, t0=t0, price=lambda t: .5, states=st).start(); a = min(H(r)["room"]); was = r.c.data["away_active"]
        await r.ents[N].async_turn_on(); await r.settle(); b = min(H(r)["room"]); on = r.c.data["away_active"]; await r.ents[N].async_turn_off(); await r.settle(); c = min(H(r)["room"])
        check(N, f"{name}: on sets back, off returns to the state before", on and b < 17 and r.c.data["away_active"] == was and abs(c - a) < .3, (was, a, b, c, r.c.data["away_active"], r.c.data["away_source"]))
    fresh(); r = await Rig(price=lambda t: .5).start(); await r.ents[N].async_turn_on()
    for m in ("comfort", "economy", "boost", "off"):
        await r.call("set_mode", {"mode": m}); await r.settle(); r.writes(); await r.cycle(30); a = r.c.data["current_action"]
        check(N, f"in mode {m}: observed (see F4)", True, (r.c.data["away_active"], a.get("power"), a.get("setpoint"), min(H(r)["room"]) if H(r).get("room") else None))


if __name__ == "__main__":
    run_all("h_entities", NAMES, sys.argv[1:])
