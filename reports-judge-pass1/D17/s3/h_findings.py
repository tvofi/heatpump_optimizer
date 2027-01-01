"""D17-s3 findings: one subcommand per finding, each with its control and its perturbation.

command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F1|F2|...|F7 [--perturb]
metric: printed as RESULT <name>; one line per finding below. All are counts, kW, kWh or kelvin: no timing.
 F1 kWh of space heat planned in the first 4 h of apply_manual_plan(space_slots=[]) in a 21 C house, floor 19 C
    (hooks optimizer:HeatPumpOptimizer._expand_off_blocks)                       expect 8.3 +-1.0; perturbed 0.4
 F2 mean kelvin between the documented economy floor and the room at which Block Space Heating lets heat through
    (hooks boost:_space_floor through switch.block_space)                         expect 2.25 +-0.25; perturbed 0.3
 F3 kWh booked into Total energy by a 2 h boost in Off while the pump gets no write
    (hooks boost:apply)                                                           expect 10 +-0.5; perturbed 0
 F4 plan-less modes in which switch.away reads on and nothing is set back
    (hooks coordinator:async_set_away via switch.away)                            expect 2; perturbed (auto) 0
 F5 default-configured monthly receipts not delivered, over 3 month ends
    (hooks notifier:Notifier.handle's event into notifications.yaml)              expect 3; perturbed 0
 F6 extra manual-plan notifications for one override over 3 reloads
    (hooks sensor plan attribute manual_override into notify_on_manual_plan.yaml) expect 3; perturbed 0
 F7 kelvin the planned day room moves for apply_schedule(target_temperature) 19.5 -> 22.5
    (hooks services:handle_apply_schedule)                                        expect 0.0 +-0.05; perturbed up
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: linux x86_64 cloud box, 4 cores
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from unittest import mock  # noqa: E402
from rig import *  # noqa: F401,F403,E402
from rig import footer  # noqa: E402
from heatpump_optimizer import boost, optimizer as opt  # noqa: E402

P = "--perturb" in sys.argv
flat = lambda t: .5  # noqa: E731
H = lambda r: r.c.data["horizon"]  # noqa: E731


def out(name, v, unit):
    print(f"RESULT {name}={v if isinstance(v, (int, str)) else round(v, 3)} {unit}")


async def _pin(cfg, tin, tout, price, hours):
    fresh(); r = Rig(cfg, price=price, t_out=tout); r.vals["sensor.tank"], r.vals["sensor.indoor"] = ("54", "°C"), (str(tin), "°C"); await r.start(); r.writes()
    free = sum(H(r)["space_power"][:16]) / 4
    await r.call("apply_manual_plan", {"space_slots": [], "expires_at": (r.now + timedelta(hours=hours)).isoformat()}); await r.settle(); h = H(r)
    n = int(hours * 4); return free, sum(h["space_power"][:16]) / 4, min(h["room"][:n]), h["room"][15], r.c.data["current_action"]["power"], r.act["number.flow"][0]


async def F1():
    if P:  # release only the run-up a breach needs: the three hours before it, not the whole off block
        def near(pins, breaches):
            o = set()
            for i in breaches:
                for j in range(i, max(-1, i - 12), -1):
                    if opt._pin_is_free(float(pins[j])) or float(pins[j]) >= .5: break
                    o.add(j)
            return sorted(o)
        opt.HeatPumpOptimizer._expand_off_blocks = staticmethod(lambda pins, b: near(pins, b) if pins is not None and b else [])
    cells = []
    for nm, cfg, tin, tout, price in (("flat -3", {}, 21.0, -3.0, flat), ("cheap now", {}, 21.0, -3.0, lambda t: .1 if t.hour < 16 else 3.0), ("flat -8", {}, 21.0, -8.0, flat),
                                      ("heavy house", {"house_thermal_mass": 20.0}, 21.0, -5.0, flat), ("floor 18", {"min_temperature": 18.0}, 21.0, -5.0, flat), ("cheap now, mild", {}, 21.0, 0.0, lambda t: .1 if t.hour < 16 else 3.0)):
        free, kwh, low, at4, p0, flow = await _pin(cfg, tin, tout, price, 20); _, k4, low4, *_ = await _pin(cfg, tin, tout, price, 4)
        cells.append(kwh); print(f"  {nm}: automatic {free:.1f} kWh, forced off 20 h {kwh:.1f} kWh in the first 4 h (power now {p0:.2f} kW, flow set-point {flow}, room at 4 h {at4:.2f}); control forced off 4 h only: {k4:.1f} kWh, coldest room {low4:.2f}")
    out("f1_heat_while_forced_off_first_4h", sum(cells) / len(cells), "kWh"); out("f1_cells_min", min(cells), "kWh"); out("f1_cells_max", max(cells), "kWh")
    out("f1_drop_most_favourable", (sum(cells) - max(cells)) / (len(cells) - 1), "kWh")


async def F2():
    gaps = []
    ctx = mock.patch.object(boost, "ECONOMY_ABSOLUTE_FLOOR", 17.0) if P else mock.patch.object(boost, "ECONOMY_ABSOLUTE_FLOOR", boost.ECONOMY_ABSOLUTE_FLOOR)
    with ctx:
        for floor in (18.0, 18.5, 19.0, 19.5, 20.0):
            fresh(); r = await Rig({"min_temperature": floor}, price=flat, t_out=3.0).start(); await r.ents["switch.block_space"].async_turn_on(); await r.settle(); eco = max(15.0, floor - 1.5); hit = None
            room = eco + .5
            while hit is None and room > 14:
                r.vals["sensor.indoor"] = (f"{room:.2f}", "°C"); await r.cycle(2)
                if "block_release" in (r.ents["switch.block_space"].extra_state_attributes or {}): hit = room
                else: room -= .25
            print(f"  comfort floor {floor}: economy floor {eco}, block released at {hit} ({(r.ents['switch.block_space'].extra_state_attributes or {}).get('block_release')})"); gaps.append(eco - hit)
    out("f2_release_below_economy_floor", sum(gaps) / len(gaps), "K"); out("f2_min", min(gaps), "K"); out("f2_max", max(gaps), "K"); out("f2_drop_most_favourable", (sum(gaps) - max(gaps)) / (len(gaps) - 1), "K")


async def F3():
    if P:
        orig = boost.overlay
        def gated(action, held, **k):
            return None if MODE["m"] == "off" else orig(action, held, **k)
        boost.overlay = gated
    MODE = {"m": "off"}
    for mode, press, tag in (("off", "boost_space", "f3"), ("off", "boost_dhw", "f3_dhw"), ("off", None, "f3_null_no_boost"), ("auto", "boost_space", "f3_control_auto")):
        MODE["m"] = mode; fresh(); r = Rig(drop=("heat_pump_power_entity",), price=lambda t: 1.0); r.vals["sensor.indoor"] = ("22.8", "°C"); r.vals["sensor.tank"] = ("55", "°C"); await r.start()
        await r.call("set_mode", {"mode": mode}); await r.settle(); await r.cycle(30); r.writes(); e0, c0 = r.c.data["total_energy_kwh"], r.c.data["total_cost"]
        if press: await r.ents["switch." + press].async_turn_on(); await r.settle()
        shown = (r.ents["sensor.current_power"].native_value, r.ents["sensor.heat_pump_action"].native_value, press and r.ents["switch." + press].is_on)
        await r.cycle(30, 4); w = [x for x in r.writes() if x[1] != "turn_on"]
        print(f"  mode {mode}, {press}: power sensor {shown[0]} kW, action {shown[1]}, switch on {shown[2]}, pump writes {len(w)}"); out(tag + "_booked_energy", r.c.data["total_energy_kwh"] - e0, "kWh"); out(tag + "_booked_cost", r.c.data["total_cost"] - c0, "SEK"); out(tag + "_pump_writes", len(w), "count")


async def F4():
    n = 0
    for m in (("auto", "auto") if P else ("comfort", "boost")):
        fresh(); r = await Rig(price=flat).start(); await r.call("set_mode", {"mode": m}); await r.settle(); a = dict(r.c.data["current_action"])
        await r.ents["switch.away"].async_turn_on(); await r.settle(); await r.cycle(30, 4); b = r.c.data["current_action"]
        dead = r.ents["switch.away"].is_on and not r.c.data["away_active"] and b["setpoint"] >= a["setpoint"] and b["power"] >= a["power"]; n += dead
        print(f"  {m}: switch on {r.ents['switch.away'].is_on}, Away Mode sensor {r.c.data['away_active']}, set-point {a['setpoint']} -> {b['setpoint']}, power {a['power']:.1f} -> {b['power']:.1f} kW, flow set-point {r.act['number.flow'][0]}")
    out("f4_modes_away_reads_on_without_effect", n, "count")


async def F5():
    import bp
    kw = {"quiet_start": "00:00:00", "quiet_end": "00:00:00"} if P else {}; lost = 0
    for t0 in (datetime(2026, 1, 31, 20, 7, tzinfo=timezone.utc), datetime(2026, 2, 28, 20, 37, tzinfo=timezone.utc), datetime(2026, 3, 31, 21, 15, tzinfo=timezone.utc)):
        fresh(); r = await Rig(price=flat, t0=t0).start(); a = bp.Automation("notifications.yaml", lambda: r.now, notify_entity="notify.me", **kw); at = []
        for _ in range(22):
            await r.cycle(30)
            for t, d in r.hass.fired:
                if "receipt" in t: at.append(r.now.strftime("%d %H:%M")); a.event(t, d)
            r.hass.fired = []
        sent = a.take(); print(f"  month of {t0:%Y-%m}: event fired {at}, messages {len(sent)}"); lost += len(at) - len(sent)
    out("f5_receipts_fired_not_delivered", lost, "count")


async def F6():
    import bp
    fresh(); r = Rig(price=flat, t_out=5.0); r.vals["sensor.indoor"] = ("22", "°C"); await r.start(); a = bp.Automation("notify_on_manual_plan.yaml", lambda: r.now)
    if P:
        a.doc["condition"].append("{{ trigger.from_state is none or trigger.from_state.state not in ['unavailable', 'unknown'] }}")
    E = a.inputs["plan_sensor"]; step = lambda: a.state(E, bp.snap(next(e for e in r.ents.values() if e.entity_id == E)))  # noqa: E731
    step(); await r.call("apply_manual_plan", {"space_slots": []}); await r.settle(); step(); out("f6_first_notification", len(a.take()), "count")
    await r.cycle(30, 2); step(); out("f6_null_no_reload", len(a.take()), "count")
    for _ in range(3):
        a.state(E, bp.Snap("unavailable", {})); r.now += timedelta(minutes=5); await r.reload(); step()
    out("f6_repeat_notifications_one_override", len(a.take()), "count")


async def F7():
    async def day(**d):
        fresh(); r = await Rig({"comfort_weight": 15.0}, price=flat, t0=T0.replace(hour=5, minute=1)).start(); await r.call("apply_schedule", d); await r.reload(); h = H(r)
        x = [v for t, v in zip(h["t"], h["room"]) if "10" <= t[11:13] < "21"]; return sum(x) / len(x), r.ents["climate.climate"].target_temperature
    k = (lambda v: {"target_temperature": v, "comfort_temp_day": v}) if P else (lambda v: {"target_temperature": v})
    (a, ta), (b, tb) = await day(**k(19.5)), await day(**k(22.5)); print(f"  target {ta} -> day room {a:.2f}; target {tb} -> {b:.2f}"); out("f7_planned_day_room_shift", b - a, "K")
    (a, _), (b, _) = await day(comfort_temp_day=19.5), await day(comfort_temp_day=22.5); out("f7_control_comfort_temp_day_shift", b - a, "K")


if __name__ == "__main__":
    for f in [x for x in sys.argv[1:] if x.startswith("F")] or ["F1", "F2", "F3", "F4", "F5", "F6", "F7"]:
        asyncio.run(globals()[f]())
    footer()
