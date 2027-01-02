"""The delta reviewer's hung-device probe. From a tree's root: hub.py
The plan's write to <first> is in flight and never answers; every entity of <dead> answers no call either (one hub, one
cloud). The person turns Off; the minute ticks run as long as the integration keeps them. What of the OTHER devices stays?"""
import os, sys
sys.argv = [sys.argv[0], "none", "0/1"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "own.py")).read().split("\nif sys.argv[1] ==")[0]
exec(compile(src, "own", "exec"))
PUMP = ["select.pump_mode", "number.dhw_set", "number.water_set", SILENT, "number.freq"]


async def hub(first, dead, then, ticks=6):
    hass, entry = plant("switch"); base = read(hass, U.ENTITIES); c = await start(hass, entry, "d" * 8)
    back = flaky(hass, [first]); await run_pass(c, "s" * 8, 17, first != "switch.hp"); P._r11ar_settle(hass); back()
    never, real, tasks, flying = asyncio.Event(), hass.services.async_call, [], []
    async def call(domain, service, data=None, **kw):
        k = P._r11ar_key(data)
        if k in dead: flying.append(k); await never.wait()
        return await real(domain, service, data, **kw)
    async def go(coro):
        tasks.append(asyncio.ensure_future(coro))
        for _ in range(200): await asyncio.sleep(0)
        P._r11ar_settle(hass)
    hass.services.async_call = call
    async def step():
        P.learners_of(c).freq_map.recommend = lambda *_a, **_k: 52.0
        c._mode = MODE_AUTO; c._optimization_result = plan_of("-" * 8 if first == "switch.hp" else "b" * 8, c)
        c._current_action = {"heat_pump_on": first != "switch.hp", "displace_value": 4.0, "valve_target": 18.0}; c._freq_last_write = None
        await P._r11ar_cycle(c, 33)
    await go(step())
    c._refresh_task = tasks[0] if not tasks[0].done() else None  # the cycle in flight, as _async_update_data marks it
    inflight = flying[:1]
    stood = read(hass, U.ENTITIES)
    await go(c.async_set_mode(MODE_OFF, refresh=False))
    held = pump_arbiter.state_for(c); n = 0
    def others(): return [e for e in U.ENTITIES if e not in dead and norm(hass.states.get(e).state) != norm(base[e])]
    at_once = others()
    for m in range(ticks):
        if c._refresh_task is None:   # no cycle hangs: the next ones run
            await go(P._r11ar_cycle(c, 34 + m, post=True)); continue
        dt_util.freeze(T0 + timedelta(minutes=34 + m))
        if held.supply_unsub is not None: n += 1; await go(pump_arbiter.supply_tick(held, held.wiring))
    after = others(); end = []
    if then == "answers":
        never.set(); c._refresh_task = None
        for _ in range(400): await asyncio.sleep(0)
        P._r11ar_settle(hass)
        for m in (48, 59): await asyncio.wait_for(P._r11ar_cycle(c, m, post=True), 5); P._r11ar_settle(hass)
        end = [(e, base[e], hass.states.get(e).state) for e in U.ENTITIES if norm(hass.states.get(e).state) != norm(base[e])]
    for t in tasks: t.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    return inflight, at_once, after, n, end


HOUSES = {"one entity": None, "pump hub, switch apart": PUMP, "pump hub with its switch": [*PUMP, "switch.hp"], "both circulation pumps": ["switch.vvc", "switch.space_pump"],
          "curve: entity and topic": ["number.offset", "mqtt:ecl110/displace/set", "mqtt:ecl110/command"]}
for name, dead in HOUSES.items():
    tot, where = [0, 0, 0], []
    for first in dead or ["select.pump_mode", "number.dhw_set", "number.water_set", SILENT, "number.freq", "switch.hp", "number.valve", "switch.vvc", "switch.space_pump", "number.offset", "mqtt:ecl110/displace/set"]:
        try: fly, a, b, n, end = run(hub(first, dead or ([first] if not first.startswith("mqtt") else [first, "mqtt:ecl110/command"]), "answers"))
        except Exception as err: where.append((first, repr(err)[:160])); continue
        tot = [tot[0] + len(a), tot[1] + len(b), tot[2] + len(end)]
        where.append((first, "in flight: " + str(fly), "at once", a, "after ticks", n, b, "end", end))
    print(f"RESULT {name} tree={os.path.basename(os.getcwd())} others left at once={tot[0]} after six minutes={tot[1]} once it answers={tot[2]}")
    for w in where: print("   ", *w)
