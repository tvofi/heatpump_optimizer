"""Design revision 3: the writes revision 2 left outside an in-flight block, through the real setup, refresh and unload.

It runs beside the prototype's unload_probe.py and realloop.py: copy it into that ref's proto/, with or without
revision3.patch applied, or into a checkout of main that carries that folder.
From a repo root: PYTHONPATH=tests/hastub python3 proto/write_probe.py <arm>
Arms: disinfect  disinfect_null  handler  supply_on  mqtt  mode  restore. Each RESULT is 0 where the behaviour is right.
Every call runs in an executor thread, which a cancel does not stop.
"""
import asyncio, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
NAME = sys.argv[1]
src = open(os.path.join(HERE, "unload_probe.py")).read()
sys.argv = ["x", "null"]
__file__ = os.path.join(HERE, "unload_probe.py")
exec(compile(src[:src.index("ARMS = {")], __file__, "exec"))
ARM = NAME
SECS = float(os.environ.get("SECS", "0.5"))


def senders(hass, slow):
    """Every actuator service, landing from a thread; `slow` maps (entity or topic, value) to seconds."""
    def make(value_of):
        async def handler(call):
            ents = call.data.get("entity_id") or call.data.get("topic")
            ent = ents[0] if isinstance(ents, list) else ents
            value = value_of(call)

            def job():
                time.sleep(slow.pop(ent, 0.01) if (ent, value) not in slow else slow[ent, value])  # an entity key slows its first call
                LANDED.append((round(time.monotonic() - T0[0], 2), ent, value))
            await asyncio.get_running_loop().run_in_executor(None, job)
            if call.data.get("entity_id"):
                old = hass.states.get(ent)
                hass.states.set(ent, rl.FakeState(str(value), last_updated=dt_util.utcnow(),
                                                  attributes=dict(getattr(old, "attributes", None) or {})))
        return handler
    for dom in ("switch", "homeassistant"):
        hass.services.async_register(dom, "turn_on", make(lambda c: "on"))
        hass.services.async_register(dom, "turn_off", make(lambda c: "off"))
    hass.services.async_register("select", "select_option", make(lambda c: c.data["option"]))
    hass.services.async_register("mqtt", "publish", make(lambda c: str(c.data.get("payload"))))
    LANDED.clear()
    T0[0] = time.monotonic()


def landed(ent):
    return [v for _t, e, v in LANDED if e == ent]


async def boosted():
    hass = rl.RealLoopHass()
    rl.seed_states(hass)
    hass.states.set("switch.boost", rl.FakeState("off", last_updated=dt_util.utcnow()))
    entry = rl.RealEntry(data={**rl.DATA, "pump_duty_mode": "control", "dhw_disinfection_switch_entity": "switch.boost",
                               "dhw_disinfection_mode": "control"}, options={})
    inst = await rl.setup_instance(hass, entry, 1)
    if not await rl.wait_until(lambda: rl.solved(inst), 100):
        raise SystemExit("setup never solved")
    await rl.drain(5)
    coord = entry.runtime_data
    guard = coord._legionella
    assert guard.disinfect.controlling
    guard._dhw_blocked = lambda: False  # a pump mode that makes hot water

    async def follow(_tank):
        await guard._drive_switch(True)
    guard.follower._follow = follow  # the plan's boost, commanded
    return hass, entry, inst, coord


async def disinfect(settle=0.1):
    """The refresh's own follower turns the switch on; the unload comes while the call is out."""
    hass, entry, inst, coord = await boosted()
    senders(hass, {("switch.boost", "on"): SECS})
    asyncio.ensure_future(coord.async_refresh())
    assert await rl.wait_until(lambda: "switch.boost" in coord._legionella.disinfect.owned, 15)
    await asyncio.sleep(settle)
    entry.disabled_by = "user"
    await rl.unload_instance(hass, entry, inst)
    await asyncio.sleep(SECS + 0.5)
    got = landed("switch.boost")
    print("DETAIL", got, "owned", coord._legionella.disinfect.owned)
    print(f"RESULT {ARM}_left_on={int(bool(got) and got[-1] == 'on')}")


async def late(write, ent, slow=None, prep=None):
    """A caller no registry holds (a service handler) reaches its write only after the unload has restored."""
    hass, entry, inst, coord = await boosted()
    if prep:
        prep(hass, entry, coord)
    senders(hass, slow or {})
    gate = asyncio.Event()

    async def handler():
        await gate.wait()
        await write(hass, entry, coord)
    task = asyncio.get_running_loop().create_task(handler())
    entry.disabled_by = "user"
    await rl.unload_instance(hass, entry, inst)
    before = len(landed(ent))
    entry.runtime_data = coord  # what the handler still holds
    gate.set()
    await task
    await asyncio.sleep(0.2)
    print("DETAIL", landed(ent))
    print(f"RESULT {ARM}_sent_after_unload={len(landed(ent)) - before}")


async def on_the_way(write, ent, slow, prep=None):
    """The write is out in a thread when the unload begins: does it land before the unload is over?"""
    hass, entry, inst, coord = await boosted()
    if prep:
        await prep(hass, entry, coord)
    senders(hass, slow)
    task = coord.tasks.spawn(write(hass, entry, coord), stop=True) if hasattr(coord, "tasks") \
        else hass.async_create_task(write(hass, entry, coord))
    await asyncio.sleep(0.1)
    entry.disabled_by = None if ARM == "restore" else "user"
    await rl.unload_instance(hass, entry, inst)
    over = time.monotonic() - T0[0]
    await asyncio.sleep(SECS + 0.5)
    print("DETAIL", LANDED, f"unload over at {over:.2f}", type(task).__name__)
    late_ones = [x for x in LANDED if x[1] == ent and x[0] > over + 0.02]
    print(f"RESULT {ARM}_landed_after_unload={len(late_ones)}")
    print(f"RESULT {ARM}_sent={int(bool(landed(ent)))}")


MODE = "select.hp_mode"  # the row's own mode slot, which the unload hands back


async def mode(hass, entry, coord):
    from heatpump_optimizer import supply_hold
    inp = coord.arbiter_inputs()
    import dataclasses
    inp = dataclasses.replace(inp, config={**inp.config, "heat_pump_mode_entity": MODE, "no_cooling_circuit": True})
    print("DETAIL return_heating", await supply_hold.return_heating(entry, pump_arbiter.state_for(coord), inp))


async def cooling(hass, entry, coord):
    hass.states.set(MODE, rl.FakeState("Cooling", last_updated=dt_util.utcnow(),
                                                attributes={"options": ["Cooling", "Heating", "heat_dhw"]}))


async def restoring(hass, entry, coord):
    await off_restore.async_restore(hass, entry, coord.effective_config, "mode_off")


async def armed(hass, entry, coord):
    await off_restore.async_arm(hass, entry, coord.effective_config, pump_arbiter.SUPPLY)


async def supply_on(hass, entry, coord):
    await pump_arbiter.switch_supply(hass, entry, coord.effective_config, "switch.hp", True, "probe")


async def mqtt(hass, entry, coord):
    from types import SimpleNamespace as NS
    from heatpump_optimizer import heat_curve
    cfg = NS(ecl110_displace_set_topic="t/set", ecl110_command_topic="", ecl110_mqtt_qos=0, ecl110_mqtt_retain=False,
             heat_curve_displace_entity=None, heat_curve_target_kind="", heat_pump_fault_entity=None)
    heat_curve.fault_hold.holding = lambda *a, **k: False
    heat_curve.off_restore.async_arm = lambda *a, **k: asyncio.sleep(0, False)
    await heat_curve.publish(hass, entry, cfg, 3, {})


async def handler_on(hass, entry, coord):
    await coord._legionella._drive_switch(True)

RUN = {
    "disinfect": disinfect,
    "disinfect_null": lambda: disinfect(settle=SECS + 0.6),
    "handler": lambda: late(handler_on, "switch.boost"),
    "supply_on": lambda: late(supply_on, "switch.hp"),
    "mqtt": lambda: late(mqtt, "t/set"),
    "mode": lambda: on_the_way(mode, MODE, {(MODE, "Heating"): SECS}, cooling),
    "restore": lambda: on_the_way(restoring, "switch.hp", {"switch.hp": SECS}, armed),
}


async def main():
    try:
        await asyncio.wait_for(RUN[ARM](), 150)
    except BaseException:
        import traceback
        traceback.print_exc(file=sys.stdout)
    sys.stdout.flush()
    os._exit(0)
asyncio.run(main())
