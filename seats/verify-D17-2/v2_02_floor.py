"""V2 of D17-s3-02. Metric: K by which the room is under max(15, comfort floor - 1.5) at the first cycle whose *pump command* heats
again under Block Space Heating (current_action space power > 0), found by lowering the room 0.25 K a cycle.
Second route: boost._space_floor called straight. Control: unblocked economy mode's own planned coldest room. Baseline 9b111749."""
from common import *  # noqa: F403
from heatpump_optimizer import boost


async def one(floor, duty):
    fresh(); r = await Rig({"min_temperature": floor, "pump_duty_mode": duty}, price=lambda t: .8, t_out=-2.0).start()
    await r.ents["switch.block_space"].async_turn_on()
    await r.settle(); room, eco = floor + .5, max(15.0, floor - 1.5); hit = None; n = 0
    while room > 14.3:
        r.vals["sensor.indoor"] = (f"{room:.2f}", "°C"); await r.cycle(5); n += 1
        a = r.c.data["current_action"]; rel = (r.ents["switch.block_space"].extra_state_attributes or {}).get("block_release")
        if rel: hit = room; print(f"  floor {floor} {duty}: heat back at room {room} after {n} cycles, power {a['power']:.2f} kW, on {a.get('heat_pump_on')}, still on: {r.ents['switch.block_space'].is_on}, {rel}"); break
        room -= .25
    return eco - hit if hit else None


async def block():
    g = [await one(f, "control") for f in (17.0, 19.0, 21.0)]
    res("gap_min", min(g), "K"); res("gap_max", max(g), "K"); res("gap_mean", sum(g) / 3, "K")


async def economy():
    for f in (19.0, 21.0):
        fresh(); r = Rig({"min_temperature": f}, price=lambda t: .1 if t.hour < 15 else 3.0, t_out=-5.0); await r.start(); await r.call("set_mode", {"mode": "economy"}); await r.settle()
        res(f"economy_mode_planned_coldest_room_floor_{f:.0f}", min(r.c.data["horizon"]["room"]), "C")

async def reach():
    """How cold a house gets in the longest block there is (8 h): free cooling read off an all-off plan whose own floor is 15.5 C."""
    for t_out in (-5.0, -15.0):
        for start in (19.0, 21.0):
            fresh(); r = Rig({"min_temperature": 15.5}, price=lambda t: .8, t_out=t_out); r.vals["sensor.indoor"] = (str(start), "°C"); r.vals["sensor.tank"] = ("55", "°C"); await r.start()
            await r.call("apply_manual_plan", {"space_slots": [], "expires_at": (r.now + timedelta(hours=8)).isoformat()}); await r.settle(); h = r.c.data["horizon"]
            res(f"room_after_8h_off_from_{start:.0f}_at_{t_out:.0f}C", h["room"][31], "C"); print("   heat inside", sum(h["space_power"][:31]) / 4)

go({"reach": reach, "block": block, "economy": economy})
