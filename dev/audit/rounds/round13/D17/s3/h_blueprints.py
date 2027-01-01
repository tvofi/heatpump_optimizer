"""D17-s3 blueprints: each shipped automation, driven by the running entry's own sensors and events.

metric: count of documented promises (blueprint descriptions, docs/automations.md) whose check fails
command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_blueprints.py [scenario ...]
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: linux x86_64 cloud box, 4 cores
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *  # noqa: F401,F403,E402
from rig import check, run_all  # noqa: E402
import bp  # noqa: E402

NAMES = ["defaults", "ev", "economy", "manual", "wood", "events", "receipt"]


def by_id(r, eid):
    return next((e for e in r.ents.values() if e.entity_id == eid), None)


async def defaults():
    r = await Rig({"main_fuse_amperes": 25, "house_power_entity": "sensor.house"}, states={"sensor.house": ("2.0", {"unit_of_measurement": "kW"})}).start()
    for f in sorted(os.listdir(bp.DIR)):
        a = bp.Automation(f, lambda: r.now)
        for k, v in a.inputs.items():
            if isinstance(v, str) and v.split(".")[0] in ("sensor", "binary_sensor"):
                e = by_id(r, v); check("blueprint " + f, f"default {k} names an entity the integration creates", e is not None, (v, getattr(e, "_attr_native_unit_of_measurement", None)))


async def ev():
    N = "blueprint charge_ev_from_grid_headroom.yaml"
    r = Rig({"main_fuse_amperes": 16, "house_power_entity": "sensor.house"}, states={"sensor.house": ("8.5", {"unit_of_measurement": "kW"})}); r.vals["sensor.power"] = ("0.0", "kW"); await r.start()
    a = bp.Automation(N.split()[1], lambda: r.now, charger_switch="switch.ev"); E = a.inputs["headroom_sensor"]; out = []
    a.state(E, bp.snap(by_id(r, E))); a.take()
    for load in ("8.5", "2.0", "7.0", "10.0", "7.0", "1.0"):
        r.extra["sensor.house"] = (load, {"unit_of_measurement": "kW"}); await r.cycle(5); s = bp.snap(by_id(r, E)); a.state(E, s); out.append((load, s.state, [c[0] for c in a.take()]))
    ok = all(not c or (c == ["switch.turn_on"] and float(s) > 5) or (c == ["switch.turn_off"] and float(s) < 2) for _, s, c in out)
    check(N, "on when headroom opens past 5 kW, off below 2 kW, nothing between", ok and any("switch.turn_on" in c for *_, c in out) and any("switch.turn_off" in c for *_, c in out), out)
    r2 = await Rig(entry_id="e2").start(); check(N, "the sensor is unavailable while nothing bounds the house", not by_id(r2, E).available, "")


async def economy():
    N = "blueprint economy_mode_on_price_peak.yaml"
    r = await Rig(price=lambda t: .2 if t.hour < 14 or t.hour >= 18 else .9).start(); a = bp.Automation(N.split()[1], lambda: r.now); E = a.inputs["price_sensor"]; a.state(E, bp.snap(by_id(r, E))); out = []
    for i in range(8):
        await r.cycle(60); a.state(E, bp.snap(by_id(r, E)))
        for s, d in a.take():
            await r.hass.services.async_call(*s.split("."), d); await r.settle()
        out.append((r.now.hour, by_id(r, E).native_value, r.c.data["mode"]))
    check(N, "economy above the threshold, auto again below", all(m == ("economy" if p > .4 else "auto") for _, p, m in out) and {m for *_, m in out} == {"economy", "auto"}, out)


async def manual():
    N = "blueprint notify_on_manual_plan.yaml"
    r = Rig(price=lambda t: .5, t_out=5.0); r.vals["sensor.indoor"] = ("22", "°C"); await r.start(); a = bp.Automation(N.split()[1], lambda: r.now); E = a.inputs["plan_sensor"]; step = lambda: a.state(E, bp.snap(by_id(r, E)))  # noqa: E731
    step(); await r.cycle(5); step(); check(N, "silent with no manual plan", not a.take(), "")
    slot = lambda h: [{"start": (r.now.replace(minute=0) + timedelta(hours=h)).isoformat(), "end": (r.now.replace(minute=0) + timedelta(hours=h + 2)).isoformat()}]  # noqa: E731
    await r.call("apply_manual_plan", {"space_slots": slot(2)}); await r.settle(); step(); c = a.take(); check(N, "one notification when an override takes effect", len(c) == 1 and "pinned until" in c[0][1]["message"], c)
    await r.cycle(30, 1); step(); r.vals["sensor.indoor"] = ("18.6", "°C"); await r.cycle(30); step(); check(N, "none for a solve that changes the released slots", not a.take(), "")
    r.now += timedelta(minutes=1); await r.call("apply_manual_plan", {"space_slots": slot(3)}); await r.settle(); step(); check(N, "again for a replacing override", len(a.take()) == 1, "")
    a.state(E, bp.Snap("unavailable", {})); await r.reload(); step(); await r.cycle(5); step(); c = a.take(); check(N, "none for the same override after a reload of the entry", not c, c)


async def wood():
    N = "blueprint notify_wood_cheaper_window.yaml"
    cfg = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.wood", "external_heat_detection_enabled": True, "wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 900.0, "wood_furnace_efficiency": 75.0, "buffer_tank_volume": 500.0}
    st = {"sensor.wood": ("30", {"unit_of_measurement": "°C"})}
    for nm, price, want in (("dear afternoon", lambda t: 9.0 if 16 <= t.hour < 20 else 2.5 if t.hour < 16 else .3, True), ("cheap day", lambda t: .1, False)):
        fresh(); r = await Rig(cfg, price=price, states=st, t0=T0.replace(hour=5, minute=31), t_out=-8.0).start(); a = bp.Automation(N.split()[1], lambda: r.now, notify_device="dev"); E = a.inputs["wood_sensor"]; step = lambda: a.state(E, bp.snap(by_id(r, E), "binary"))  # noqa: E731
        step(); r.now = r.now.replace(minute=56); await r.cycle(4); step(); early = a.take(); a.at("daily"); c = a.take(); at = by_id(r, E).extra_state_attributes
        check(N, f"{nm}: " + ("one message naming the windows and the lighting time" if want else "silent"), (len(c) == 1 and c[0][0] == "notify.mobile_app_pixel_9_pro" and ":" in c[0][1]["message"]) if want else not c, (c, {k: at.get(k) for k in ("cheaper_windows", "lighting_start", "lighting_end")}))
        check(N, f"{nm}: a replan before the send time sends nothing", not early, early)
        if want:
            await r.cycle(30, 4); step(); n = a.take(); check(N, "a replan that only moves a window sends no follow-up", not n, n)
            W = lambda h1, h2: {"start": r.now.replace(hour=h1, minute=0).isoformat(), "end": r.now.replace(hour=h2, minute=0).isoformat()}  # noqa: E731
            base = a.states[E]; add = bp.Snap("on", {**base.attributes, "cheaper_windows": [*base.attributes["cheaper_windows"], W(21, 23)]}); a.state(E, add); n = a.take(); check(N, "a new window not yet open sends the follow-up", len(n) == 1, n)
            r.now = r.now.replace(hour=21, minute=5); a.states[E] = base; a.state(E, add); check(N, "no follow-up after 21:00", not a.take(), "")


def pump(r, a):
    ev, r.hass.fired = [x for x in r.hass.fired], []
    for t, d in ev:
        a.event(t, d)
    return ev


async def events():
    N = "blueprint notifications.yaml"; mk = lambda r, **k: bp.Automation(N.split()[1], lambda: r.now, notify_entity="notify.me", **k)  # noqa: E731
    r = Rig(price=lambda t: .5); r.vals["sensor.indoor"] = ("16.5", "°C"); await r.start(); a = mk(r); ev = pump(r, a); c = a.take(); check(N, "comfort at risk: event and message", c and "comfort at risk" in c[0][1]["title"] and "below your" in c[0][1]["message"], (ev, c))
    r.now = T0.replace(hour=23); a.event(*next(e for e in ev if "comfort" in e[0])); check(N, "the comfort alert passes quiet hours", len(a.take()) == 1, "")
    fresh(); r = Rig(price=lambda t: .5, entry_id="e2"); r.vals["sensor.tank"] = ("54", "°C"); await r.start(); a = mk(r); await r.call("apply_manual_plan", {"space_slots": []}); await r.settle(); ev = pump(r, a); c = a.take(); check(N, "manual plan released: event and message", any("Safety released" in x[1]["message"] for x in c), (ev, c)[1])
    old = r.touch
    def stale_touch():
        old(); s = r.hass.states.get("sensor.outdoor"); s.last_updated = s.last_changed = s.last_reported = T0
    r.touch = stale_touch; await r.cycle(60, 8); ev = pump(r, a); c = a.take(); check(N, "input stale: event and message, once", sum("has not updated" in x[1]["message"] for x in c) == 1, [e for e in ev if "stale" in e[0]] + c)
    orig = r.c.async_run_optimization
    async def broken(*_a, **_k): return "solve_failed"
    r.c.async_run_optimization = broken; r.now = T0 + timedelta(days=1); 
    await r.cycle(60, 4); ev = pump(r, a); c = a.take(); check(N, "plan stale: event and message", any("past three solve cycles" in " ".join(x[1]["message"].split()) for x in c), ([e for e in ev], c))
    a = mk(r, notify_plan_stale=False); a.event("heatpump_optimizer_plan_stale", {"age_minutes": 200}); check(N, "a switched-off event sends nothing", not a.take(), "")


async def receipt():
    N = "blueprint notifications.yaml"
    r = await Rig({"heat_pump_energy_entity": ""}, price=lambda t: .5, t0=datetime(2026, 1, 31, 18, 7, tzinfo=timezone.utc)).start(); a = bp.Automation(N.split()[1], lambda: r.now, notify_entity="notify.me"); awake = bp.Automation(N.split()[1], lambda: r.now, notify_entity="notify.me", quiet_start="00:00:00", quiet_end="00:00:00"); got = []
    for _ in range(28):
        await r.cycle(30)
        for t, d in r.hass.fired:
            if "receipt" in t: got.append((r.now.strftime("%d %H:%M"), d.get("month"))); a.event(t, d); awake.event(t, d)
        r.hass.fired = []
    c, w = a.take(), awake.take()
    check(N, "with quiet hours off the closed month's receipt is sent once", len(w) == 1 and "Heating and hot water cost" in w[0][1]["message"], (got, w))
    check(N, "with every input at its default the monthly receipt is sent", len(c) == 1, (got, c))


if __name__ == "__main__":
    run_all("h_blueprints", NAMES, sys.argv[1:])
