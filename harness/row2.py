"""Row 2, reviewer's own harness. Run from a checkout root: python3 row2.py > out.json
Two real restores are owed when Off is chosen: the power switch and a compressor frequency number that stood at the user's 35 before the optimizer wrote 42."""
import asyncio, itertools, json, logging, os, sys
from types import SimpleNamespace as NS
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
logging.disable(logging.CRITICAL)
import setup_outcomes as so
from heatpump_optimizer import boost, const as C, coordinator as cm, off_restore as o, services as sv
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
M = list(C.OPERATION_MODES); SW, NUM = "switch.hp", "number.hz"
CFG = {C.CONF_TIBBER_TOKEN: "t", C.CONF_WEATHER_ENTITY: "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_HEAT_PUMP_SWITCH_ENTITY: SW, C.CONF_COMPRESSOR_FREQ_ENTITY: NUM}
K1, K2 = "pump_arbiter_supply", "compressor_frequency"

class House:
    def __init__(self, answer):
        storage._reset_store_disk(); self.answer, self.calls = answer, []
        self.hass, self.c, _ = so.make_hass_and_coord(CFG); self.e = self.c.entry
        self.put(SW, "on"); self.put(NUM, "35")
        real = self.hass.services.async_call
        async def call(domain, service, data=None, *a, **k):
            ent = (data or {}).get("entity_id")
            if ent not in (SW, NUM): return await real(domain, service, data, *a, **k)
            self.calls.append((service, (data or {}).get("value")))
            if self.answer: await asyncio.sleep(self.answer)
            self.put(ent, str(data["value"]) if ent == NUM else "on" if service == "turn_on" else "off")
        self.hass.services.async_call = call
    def put(self, ent, v):
        n = dt_util.now(); self.hass.states.set(ent, NS(entity_id=ent, state=v, attributes={"min": 10, "max": 60, "step": 1, "unit_of_measurement": "Hz"} if ent == NUM else {}, last_updated=n, last_reported=n, last_changed=n, context=None))
    async def arm(self):
        ok = [await o.async_arm(self.hass, self.e, CFG, k) for k in (K1, K2)]
        self.put(SW, "off"); self.put(NUM, "42"); return ok
    def pick(self, mode): return self.c.async_set_mode(mode, refresh=False)
    async def stored(self): return ((await self.c._accuracy_store.async_load()) or {}).get("mode")
    async def read(self):
        rec = await o._armed_record(self.hass, self.e)
        return {"mode": self.c._mode, "stored": await self.stored(), "boost": boost.held_for(self.c).mode_since is not None,
                "switch": self.hass.states.get(SW).state, "number": float(self.hass.states.get(NUM).state), "armed": sorted(rec.armed), "calls": len(self.calls)}

async def chain(start, picks, answer, gap=0.002):
    h = House(answer)
    if start != h.c._mode: await h.pick(start)
    ok = await h.arm(); ts = []
    for m in picks:
        ts.append(asyncio.ensure_future(h.pick(m))); await asyncio.sleep(gap)
    await asyncio.gather(*ts); r = await h.read(); last = picks[-1]; assert ok == [True, True] or start == "off", ok
    r["bad"] = [n for n, b in (("mode", r["mode"] != last), ("stored", r["stored"] != last), ("boost", r["boost"] != (last == "boost")),
                               ("baseline", ("off" in picks and start != "off") and (r["number"], r["switch"]) != (35.0, "on"))) if b]
    return r

async def many(cases, answer):
    out, ex = {}, {}
    for start, picks in cases:
        r = await chain(start, picks, answer)
        for b in r["bad"]: out[b] = out.get(b, 0) + 1; ex.setdefault(b, []).append(f"{start}: " + ">".join(picks))
    return {"cases": len(cases), "wrong": out, "examples": {k: v[:4] for k, v in ex.items()}}

async def writer(delay):
    """Auto in force again, and its cycle writes the number while Off's restore still runs; then a last Off: is the user's 35 still known?"""
    h = House(0.006); await h.arm()
    off = asyncio.ensure_future(h.pick("off")); await asyncio.sleep(0.002); auto = asyncio.ensure_future(h.pick("auto")); await asyncio.sleep(delay)
    async with o.writing(h.hass, h.e, K2):
        armed = await o.async_arm(h.hass, h.e, CFG, K2)
        if armed: await h.hass.services.async_call("number", "set_value", {"entity_id": NUM, "value": 45})
    await asyncio.gather(off, auto); mid = await h.read(); await h.pick("off"); end = await h.read()
    return {"write_let_through": armed, "between": mid["number"], "mode_between": mid["mode"], "after_last_off": end["number"], "armed": end["armed"]}

async def cancelled():
    h = House(0.02); await h.arm(); t = asyncio.ensure_future(h.pick("off")); await asyncio.sleep(0.005); t.cancel()
    try: await t
    except asyncio.CancelledError: pass
    a = await h.read(); await h.c._async_save_accuracy(); b = await h.stored()
    n = await o.async_cycle(h.hass, h.e, CFG, h.c._mode == "off", False); d = await h.read()
    return {"after_cancel": [a["mode"], a["stored"]], "stored_after_next_save": b, "next_cycle_restores": n, "number": d["number"], "switch": d["switch"]}

async def failing():
    h = House(0.0); await h.arm(); real = h.hass.services.async_call
    async def boom(d, s, data=None, *a, **k):
        if (data or {}).get("entity_id") in (SW, NUM): raise RuntimeError("device")
        return await real(d, s, data, *a, **k)
    h.hass.services.async_call = boom
    try: await h.pick("off"); raised = False
    except Exception: raised = True
    a = await h.read(); h.hass.services.async_call = real
    await o.async_cycle(h.hass, h.e, CFG, h.c._mode == "off", False); b = await h.read()
    return {"raised": raised, "mode": a["mode"], "stored": a["stored"], "armed": a["armed"], "retry": [b["number"], b["switch"], b["armed"]]}

async def cycle_beside():
    """The cycle's own hand-back runs while Off's restore waits: is a restore sent twice?"""
    h = House(0.006); await h.arm(); off = asyncio.ensure_future(h.pick("off")); await asyncio.sleep(0.002)
    seen = h.c._mode; await cm._async_hand_back(h.c); await off; r = await h.read()
    return {"mode_seen_by_cycle": seen, "calls": h.calls, "number": r["number"], "switch": r["switch"], "armed": r["armed"]}

async def unloaded(picks):
    h = House(0.01); await h.arm(); ts = []
    for m in picks: ts.append(asyncio.ensure_future(h.pick(m))); await asyncio.sleep(0.002)
    await h.c.async_shutdown(lambda: o.async_unload(h.hass, h.e, CFG, final=False))
    at_unload = await h.stored()
    n = cm.HeatPumpOptimizerCoordinator(h.hass, h.e); await n._async_load_accuracy(); loaded = n._mode
    await asyncio.gather(*ts, return_exceptions=True); r = await h.read()
    return {"chosen_last": picks[-1], "stored_at_unload": at_unload, "new_run_mode": loaded, "stored_at_end": r["stored"], "number": r["number"], "switch": r["switch"], "armed": r["armed"]}

async def service(answer):
    h = House(answer); await h.arm(); sv._loaded_coordinators = lambda _h: [("e", h.c)]
    async def none(): pass
    h.c.async_request_refresh = none
    ts = []
    for m in ("off", "auto"): ts.append(asyncio.ensure_future(sv.handle_set_mode(h.hass, NS(data={"mode": m})))); await asyncio.sleep(0.002)
    await asyncio.gather(*ts); r = await h.read(); return [r["mode"], r["stored"]]

async def main():
    pairs = [(s, p) for s in M for p in itertools.product(M, M)]; tri = [("auto", p) for p in itertools.product(M, M, M)]
    out = {"sample": await chain("auto", ("off", "auto"), 0.004), "pairs, slow device": await many(pairs, 0.004), "pairs, device at once (null)": await many(pairs, 0.0), "triples, slow device": await many(tri, 0.004)}
    for d in (0.0, 0.003, 0.006, 0.012, 0.02): out[f"cycle write {int(d*1000)} ms after Auto"] = await writer(d)
    out["Off cancelled while it restores"] = await cancelled(); out["device refuses the restore"] = await failing(); out["cycle beside Off"] = await cycle_beside()
    for p in (("off",), ("off", "auto"), ("off", "comfort")): out["unload during " + ">".join(p)] = await unloaded(p)
    out["set_mode action, slow | at once"] = [await service(0.006), await service(0.0)]
    print(json.dumps(out))
asyncio.run(main())
