"""Design-review probes on the designer's own unload_probe. Args: disinfect | failed_slow. Env HOW=executor|loop SECS OFFWAIT."""
import asyncio, os, sys, time
ROOT = os.getcwd(); sys.path.insert(0, os.path.join(ROOT, "proto"))
arm = sys.argv[1]; src = open(os.path.join(ROOT, "proto/unload_probe.py")).read()
src = src[:src.index("asyncio.run(asyncio.wait_for(ARMS")]
sys.argv = ["x", arm]; __file__ = os.path.join(ROOT, "proto/unload_probe.py")
exec(compile(src, __file__, "exec"))
HOW, SECS = os.environ.get("HOW", "executor"), float(os.environ.get("SECS", "0.5"))

async def disinfect():
    from heatpump_optimizer import const
    hass = rl.RealLoopHass(); rl.seed_states(hass)
    hass.states.set("switch.boost", rl.FakeState("off", last_updated=dt_util.utcnow()))
    entry = rl.RealEntry(data={**rl.DATA, "pump_duty_mode": "control", const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.boost", "dhw_disinfection_mode": "control"}, options={})
    inst = await rl.setup_instance(hass, entry, 1)
    await rl.wait_until(lambda: rl.solved(inst), 100); await rl.drain(5)
    coord = entry.runtime_data; sw = coord._legionella.disinfect
    print("DETAIL controlling", sw.controlling)
    async def h(call):
        ents = call.data["entity_id"]; ent = ents[0] if isinstance(ents, list) else ents
        new = "on" if call.service == "turn_on" else "off"; wait = SECS if (ent, new) == ("switch.boost", "on") else 0.01
        def job():
            time.sleep(wait); LANDED.append((round(time.monotonic() - T0[0], 2), ent, new))
        if HOW == "executor": await asyncio.get_running_loop().run_in_executor(None, job)
        else:
            await asyncio.sleep(wait); LANDED.append((round(time.monotonic() - T0[0], 2), ent, new))
        hass.states.set(ent, rl.FakeState(new, last_updated=dt_util.utcnow()))
    for d in ("switch", "homeassistant"):
        for s in ("turn_on", "turn_off"): hass.services.async_register(d, s, h)
    # the cycle's own follower drives the switch on, inside the real refresh task
    async def follow(_t):
        if os.environ.get("FIX"): await off_restore.in_flight(hass, entry, "disinfection", coord._legionella._drive_switch(True))
        else: await coord._legionella._drive_switch(True)
    coord._legionella._dhw_blocked = lambda: False  # a pump mode that makes hot water
    coord._legionella.follower._follow = follow
    T0[0] = time.monotonic()
    t = asyncio.ensure_future(coord.async_refresh())
    ok = await rl.wait_until(lambda: "switch.boost" in sw.owned, 15)
    await asyncio.sleep(float(os.environ.get("OFFWAIT", "0.1")))
    print("DETAIL owned", sw.owned, "refresh is _refresh_task", coord._refresh_task is t, "at", round(time.monotonic()-T0[0],2))
    entry.disabled_by = "user"
    await rl.unload_instance(hass, entry, inst)
    print("DETAIL unloaded at", round(time.monotonic()-T0[0],2))
    await asyncio.sleep(SECS + 0.5)
    seq = [x for x in LANDED if x[1] == "switch.boost"]
    print("DETAIL", seq)
    print(f"RESULT disinfection_left_on={int(bool(seq) and seq[-1][2] == 'on')}")

async def failed_slow():
    from homeassistant.exceptions import ConfigEntryNotReady
    hass = rl.RealLoopHass(); rl.seed_states(hass)
    entry = rl.RealEntry(data=dict(rl.DATA), options={})
    real = hass.config_entries.async_forward_entry_setups; old = {}
    async def later(coord):
        try: await pump_arbiter.switch_supply(hass, entry, coord.effective_config, "switch.hp", False, "old run")
        finally: pass
    async def second(coord, go):
        await go.wait()
        old["armed"] = await off_restore.async_arm(hass, entry, coord.effective_config, pump_arbiter.SUPPLY)
    go = asyncio.Event()
    async def boom(_e, _p):
        services(hass, "executor", 8.0); T0[0] = time.monotonic(); c = entry.runtime_data
        sp = (lambda x: c.tasks.spawn(x, stop=True)) if hasattr(c, "tasks") else hass.async_create_task
        old["w"], old["s"] = sp(later(c)), sp(second(c, go))
        await asyncio.sleep(0.05); raise ConfigEntryNotReady("probe")
    hass.config_entries.async_forward_entry_setups = boom
    try: await rl.setup_instance(hass, entry, 1)
    except ConfigEntryNotReady: pass
    print("DETAIL retry begins at", round(time.monotonic()-T0[0],2))
    hass.config_entries.async_forward_entry_setups = real
    await rl.setup_instance(hass, entry, 2)
    print("DETAIL retry done at", round(time.monotonic()-T0[0],2), "old write running", not old["w"].done())
    go.set(); await asyncio.sleep(0.1)
    print(f"RESULT failed_slow_old_run_arms={int(old.get('armed') is True)}")
    await pump_arbiter.switch_supply(hass, entry, entry.runtime_data.effective_config, "switch.hp", True, "new run")
    await asyncio.sleep(4)
    seq = [x for x in LANDED if x[1] == "switch.hp"]; print("DETAIL", seq)
    print(f"RESULT failed_slow_old_off_lands_over_new_on={int(bool(seq) and seq[-1][2]=='off')}")
F = {"disinfect": disinfect, "failed_slow": failed_slow}
async def main():
    try: await asyncio.wait_for(F[arm](), 150)
    except BaseException:
        import traceback; traceback.print_exc()
    sys.stdout.flush(); os._exit(0)
asyncio.run(main())
