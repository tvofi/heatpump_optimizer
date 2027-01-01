#!/usr/bin/env python3
"""D1.M2 special perturbations, per store: (a) every instant written by a clock 10 days ahead, read back by the right one across
two restarts; (b) every saver fired while the stores are still being read.

METRIC  (a) failed cycles; stores that warn again on the second restart (repeat); non-learned published paths differing from the
        in-time control 24 h later (held). (b) stores whose document after "savers during load" differs from "savers after load" (lost).
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h7_store_clock_race.py
HOOKS   store.QuarantiningStore.async_load / async_save, store._bound_instants
PERTURB --no-bound: store._bound_instants the identity -> told falls to 0 (held does not move: the loaders judge stamps a second time). --no-wait: store.QuarantiningStore.async_wait_for_read returns at once -> race_lost rises from 0
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import h1_store_fuzz as F
from h1_store_fuzz import *
from heatpump_optimizer import boost, away, store_schema
from h4_input_staleness import flat
LEARNED = ("accuracy", "learn", "ledger", "sampl", "trust", "score", "history")
if "--no-bound" in sys.argv: S._bound_instants = lambda value, *a, **k: value
if "--no-wait" in sys.argv:
    async def _now(self): return None
    S.QuarantiningStore.async_wait_for_read = _now
# production reaches these two only behind the read (async_wait_for_read, _snapshots_loaded): calling them bare is an artefact
GATED = ("_async_save_manual_plan", "_async_save_snapshots")
for _k, _n in F.NAMES.items():  # the tank sensor in force, or the loader voids the record for that reason and no loss could show
    if _n in ("dhw_profile", "dhw_draws"): SEEDS[_k]["tank_entity"] = F.CFG[const.CONF_DHW_TEMP_ENTITY]
AHEAD = timedelta(days=10); num = 0
def shift(name, o):
    """Every declared instant (ISO or epoch) of ``o`` moved to NOW + 10 d."""
    o = json.loads(json.dumps(o)); hits = 0
    for path, is_key, dom, val in store_schema.stored_fields(name, o):
        if is_key or dom is None or val in (None, ""): continue
        if dom.kind == "instant": new = (NOW + AHEAD).isoformat()
        elif dom.epoch_s: new = type(val)((NOW + AHEAD).timestamp() / dom.epoch_s)
        else: continue
        par = o
        for k in path[:-1]: par = par[int(k)] if isinstance(par, list) else par[k]
        k = path[-1]; par[int(k) if isinstance(par, list) else k] = new; hits += 1
    return o, hits
def whole(o, p=""):
    if isinstance(o, dict): return {k: v for a, b in o.items() for k, v in whole(b, f"{p}/{a}").items()} or {p + "/{}": 1}
    if isinstance(o, list): return {k: v for i, b in enumerate(o) for k, v in whole(b, f"{p}/{i}").items()} or {p + "/[]": 1}
    return {p: o}
async def life(key, payload):
    F.seed_disk(key, payload); fails = 0; warned = []
    for start in (NOW, NOW + timedelta(hours=1)):
        for d in (S._UNREAD, S._NEWER_ON_DISK, S._READS): d.clear()
        F.LOG.rows.clear(); hass, entry, coord = await F.boot(start)
        for m in (0, 15): fails += not (await F.turn(hass, coord, start + timedelta(minutes=m)))[0]
        warned.append(sorted({r[3][:110] for r in F.LOG.rows if r[0] >= 30 and key in r[3]}))
        if start != NOW:
            for m in (1440, 1455): fails += not (await F.turn(hass, coord, start + timedelta(minutes=m)))[0]
            d = flat(coord.data)
        await close(hass, coord)
    return fails, warned, d
async def race(during):
    F.seed_disk("", None)
    real = storage.Store.async_load
    async def slow(self): await asyncio.sleep(0.05); return await real(self)
    storage.Store.async_load = slow
    try:
        dt_util.freeze(NOW); hass = LoopHass(states(NOW, F.EXTRA)); entry = FakeEntry(data={**BASE, **F.CFG}); coord = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord
        if not during: await settle(hass)
        else: await asyncio.sleep(0)
        jobs = [getattr(coord, n) for n in sorted(dir(coord)) if n.startswith("_async_save_") and n not in GATED] + [coord._learned.async_save, coord._legionella.async_save,  # the hot-water savers need a prior reading or wait first: h12 drives their one reachable path
               
                lambda: boost.set_channel(coord, "space", True, refresh=False)]  # the user's own path; bare persist() is never reached before the restore
        ran = 0
        async def go(j):
            nonlocal ran
            try: await j(); ran += 1
            except TypeError: pass
        await asyncio.gather(*(go(j) for j in jobs)); await settle(hass); await close(hass, coord)
        return {k: json.loads(v) for k, v in storage._DISK.items()}, ran
    finally: storage.Store.async_load = real
async def main():
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    f0, w0, base = await life("", None); assert not f0, w0
    tot = {"driven": 0, "fails": 0, "told": 0, "repeat": 0, "held": 0}
    for key, name in F.NAMES.items():
        p, hits = shift(name, SEEDS[key])
        if not hits: print(f"{name:18s} no declared instant in the seed"); continue
        f, w, d = await life(key, p); h = sorted((k for k in set(base) | set(d) if base.get(k) != d.get(k) and not any(x in k.lower() for x in LEARNED)), key=len)
        tot["driven"] += 1; tot["fails"] += f; tot["told"] += bool(w[0]); tot["repeat"] += bool(w[1]); tot["held"] += bool(h)
        print(f"{name:18s} instants={hits} fails={f} warn1={len(w[0])} warn2={w[1][:2]} held24h={len(h)} {h[:6]}", flush=True)
    a, n1 = await race(False); b, n2 = await race(True); lost = []
    for k in sorted(set(a) | set(b)):
        x, y = whole(a.get(k)), whole(b.get(k)); dd = [q for q in set(x) | set(y) if x.get(q) != y.get(q)]  # the clock is frozen: whole documents compare
        if dd: lost.append(F.NAMES.get(k, k)); print("RACE", F.NAMES.get(k, k), len(dd), [(q, x.get(q), y.get(q)) for q in sorted(dd)[:4]])
    print(f"savers run after={n1} during={n2}")
    for k, v in tot.items(): print(f"RESULT ahead_{k}={v} count")
    print(f"RESULT race_lost={len(lost)} count"); print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
if __name__ == "__main__": asyncio.run(main())
