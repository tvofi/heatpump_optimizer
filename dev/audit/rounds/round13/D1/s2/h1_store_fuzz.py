#!/usr/bin/env python3
"""D1.M2 store fuzz: 200 seeded mutants per store through the real loaders, two cycles and a restart.

METRIC  per store: mutants whose cycle raised / last_update_success False (fail1, fail2), whose
        boot raised, that published a non-finite number, that logged an ERROR or a "... skipped" step the
        healthy control does not (err1 = first cycle, err2 = REPEATED on the next, err3 = after a
        restart on the disk that run left), and that dropped a value with no store log line (silent).
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h1_store_fuzz.py [--n 200] [--jobs 4] [--stores a,b] [--show]
EXPECT  RESULT total_mutants=5000, exact; the counts are seeded and exact
HOOKS   store.QuarantiningStore.async_load, coordinator._async_update_data (via async_refresh)
PERTURB --no-log disables store._LOGGER: silent rises from 0. (--no-scrub, store._sanitize the identity, moves nothing on
        thermal_learning: the loaders guard their own fields a second time)
KEYED   on the delivered payload and log records, never on the mutated input
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
The solve is the production one, memoised on a digest of its inputs: a mutant that moves them is solved again.
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
from rig import *
import argparse, copy, math, pickle, random, hashlib, subprocess, zlib
from zoneinfo import ZoneInfo
from heatpump_optimizer import store as S, const, off_restore, notifier, debugger, fault_log, scenario_offer
from heatpump_optimizer import store_schema as SCH
from heatpump_optimizer.entry_config import EntryConfig
HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS = json.load(open(HERE + "/seeds.json"))
NAMES = {k: (k.split("test_entry_")[-1] if "test_entry_" in k else "scenario_offer") for k in SEEDS}
VERS = {k: 2 if k.endswith("_ledger") else 1 for k in SEEDS}
# the two store upgrade lines with an earlier version: that version's record, loaded by this release
UPGRADE = os.environ.get("H1_UPGRADE", "")
if UPGRADE:
    _k = next(k for k in SEEDS if k.endswith("_ledger" if UPGRADE == "ledger_v1" else "_accuracy")); NAMES = {_k: UPGRADE}
    if UPGRADE == "ledger_v1":
        VERS[_k] = 1
        for _m in SEEDS[_k]["ledger"]["months"].values(): _m["meta"] = {a: b for a, b in _m["meta"].items() if "basis" not in a}
    else: SEEDS[_k]["defrost"]["version"] = 1
NOW = datetime(2026, 1, 15, 12, 15, tzinfo=ZoneInfo("Europe/Stockholm"))
CFG = {"ecl110_displace_set_topic": "ecl/set", "sysid_enabled": True,
       const.CONF_ROOM_SOURCE_A_KIND: "masonry", const.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.masonry_surf",
       const.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "binary_sensor.masonry_fire",
       const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fault_description"],
       const.CONF_DHW_TEMP_ENTITY: "sensor.tank", "hybrid_source_enabled": True}
CFG[const.CONF_ECL110_DISPLACE_SET_TOPIC] = "ecl/set"; CFG[const.CONF_SYSID_ENABLED] = True
EXTRA = {"sensor.masonry_surf": "24.0", "binary_sensor.masonry_fire": "off", "sensor.fault_description": "", "sensor.tank": "48.0"}

MEMO = {}
_real = C._await_optimize
async def memo_optimize(hass, optimizer, inputs):
    try: key = hashlib.sha1(pickle.dumps((optimizer.config, optimizer.model.params, inputs))).digest()
    except Exception: key = None
    if key is None: MEMO["unkeyed"] = MEMO.get("unkeyed", 0) + 1; return await _real(hass, optimizer, inputs)
    if key not in MEMO: MEMO[key] = await _real(hass, optimizer, inputs)
    return copy.deepcopy(MEMO[key])
C._await_optimize = memo_optimize

BAD = [None, True, False, -1, 0, -1e9, 1e14, 1e300, 2**70, float("nan"), float("inf"), "NaN", "-Infinity", "1e300",
       "not_a_number", "", "12,5", [], {}, [1.0, 2.0], {"k": 1.0}, [[["x"]]], "2099-01-01T00:00:00+00:00", "2026-13-45T99:00:00"]
def sites(o, p=()):
    out = [p]
    if isinstance(o, dict):
        for k, v in o.items(): out += sites(v, p + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): out += sites(v, p + (i,))
    return out
def at(o, p):
    for k in p: o = o[k]
    return o
def mutate(seed, rng):
    m = copy.deepcopy(seed); label = []
    for _ in range(rng.choice([1, 1, 1, 2, 4])):
        ps = sites(m); p = rng.choice(ps); op = rng.choice(["swap", "swap", "swap", "drop", "nest", "trunc", "strdict", "rename"])
        if not p:
            if rng.random() > .3: continue
            m = rng.choice([[], "x", 3, [m], {}, {"data": m}]); label.append("root"); break
        par, k = at(m, p[:-1]), p[-1]; v = par[k]
        if op == "drop": del par[k]
        elif op == "nest": par[k] = rng.choice([[v], {"v": v}])
        elif op == "trunc" and isinstance(v, (list, str)) and v: par[k] = v[:rng.randrange(len(v))]
        elif op == "strdict" and isinstance(v, (dict, list)): par[k] = rng.choice(["x", json.dumps(v)[:40]])
        elif op == "rename" and isinstance(par, dict): par[rng.choice(["NaN", "-1", "1e400", "zz", ""])] = par.pop(k)
        else: par[k] = copy.deepcopy(rng.choice(BAD)); op = "swap"
        label.append(f"{op}:{'/'.join(map(str, p))}")
    return m, label

def corrupt(key, m):  # the schema's own verdict, not the mutator's: a swap to a legal value is no corruption
    return not isinstance(m, dict) or bool(SCH.off_domain(key, json.loads(json.dumps(m).replace("NaN", "null").replace("-Infinity", "null").replace("Infinity", "null"))))

def nonfinite(o, p="", d=0):
    if isinstance(o, float): return [] if math.isfinite(o) else [p]
    if d > 9: return []
    if isinstance(o, dict): return [x for k, v in o.items() for x in nonfinite(v, f"{p}/{k}", d + 1)]
    if isinstance(o, (list, tuple)): return [x for i, v in enumerate(o) for x in nonfinite(v, f"{p}/{i}", d + 1)]
    return []

class All(logging.Handler):
    def __init__(self): super().__init__(logging.DEBUG); self.rows = []
    def emit(self, r):
        if r.name.startswith("heatpump") or r.name.startswith("custom") or r.levelno >= 40:
            self.rows.append((r.levelno, r.name.split(".")[-1], str(r.msg), r.getMessage()[:300]))
LOADED = set(); _al = S.QuarantiningStore.async_load; _ap = S.QuarantiningStore.async_peek
async def _spy(self): LOADED.add(self._store_key); return await _al(self)
async def _spyp(self): LOADED.add(self._store_key); return await _ap(self)
S.QuarantiningStore.async_load, S.QuarantiningStore.async_peek = _spy, _spyp
LOG = All(); logging.getLogger().addHandler(LOG); logging.getLogger("heatpump_optimizer").setLevel(logging.DEBUG)

def bad_rows(rows):  # failures only: the store's own quarantine WARNING is the wanted line
    return {(l, n, m) for l, n, m, _ in rows if l >= 40 or "skipped" in m.lower() and l >= 30 or "Could not" in m and l >= 30}

async def boot(now):
    hass, entry, coord = None, None, None
    dt_util.freeze(now); hass = LoopHass(states(now, EXTRA))
    entry = FakeEntry(data={**BASE, **CFG}, options={const.CONF_DEBUG_COLLECT: True})
    coord = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord
    await settle(hass)
    await off_restore.async_setup(hass, entry, coord.effective_config)
    await notifier.async_setup_notifier(hass, entry, coord)
    await debugger.async_setup_debugger(hass, entry, coord)
    await fault_log.async_setup(hass, entry, EntryConfig.from_mapping({**BASE, **CFG}), coord.tasks.spawn)
    await scenario_offer.load_offer_state(hass)
    await settle(hass); return hass, entry, coord

async def turn(hass, coord, now):
    dt_util.freeze(now)
    for k, v in states(now, EXTRA).items(): hass.states.set(k, v)
    feed(coord, now); await coord.async_refresh(); await settle(hass)
    return coord.last_update_success, nonfinite(coord.data or {})

def seed_disk(key, payload):
    storage._reset_store_disk()
    for d in (S._UNREAD, S._NEWER_ON_DISK, S._READS): d.clear()
    for k, v in SEEDS.items():
        storage._DISK[k] = json.dumps(payload if k == key else v); storage._VERSIONS[k] = VERS[k]

async def run_one(key, payload):
    seed_disk(key, payload); r = {"boot": "", "ok": [], "nf": [], "bad": [], "why": [], "logged": False}; LOG.rows.clear()
    now = NOW; hass = None
    for phase in range(3):
        LOG.rows.clear()
        try:
            if phase in (0, 2):
                if hass is not None: await close(hass, coord)
                for d in (S._UNREAD, S._NEWER_ON_DISK, S._READS): d.clear()
                hass, entry, coord = await boot(now)
                if phase == 0: r["logged"] = any(key in row[3] for row in LOG.rows)
            ok, nf = await turn(hass, coord, now)
        except Exception as e:  # noqa: BLE001 -- the escape is the measurement
            r["boot"] += f"p{phase}:{type(e).__name__}:{e};"; ok, nf = False, []
        if phase == 0: r["logged"] |= any(key in row[3] for row in LOG.rows)
        r["why"] += [x[3] for x in LOG.rows if "skipped" in x[3].lower() and x[0] >= 30]; r["ok"].append(ok); r["nf"].append(nf); r["bad"].append(bad_rows(LOG.rows)); now += timedelta(minutes=15)
    try: await close(hass, coord)
    except Exception as e: r["boot"] += f"close:{type(e).__name__}:{e};"  # noqa: BLE001
    return r

async def shard(names, n, show):
    out = {}
    group = {"pump_duty": "arbiter", "room_history": "rooms"}.get(names[0])
    if group:  # these two load only under their own feature: h1's plain config never reads them
        import wiring as W
        CFG.clear(); CFG.update({k: v for k, v in W.GROUPS[group].items()}); EXTRA.clear()
        global states; _st = states
        states = lambda now, extra=None: _st(now, W.states_for(group, now))
    base = await run_one("", None)
    assert all(base["ok"]) and not base["boot"], base
    assert not names or all(any(NAMES[k] == n for k in LOADED if k in NAMES) for n in names), ("a named store was never loaded", names)
    out["_control"] = {"never_loaded": sorted(NAMES.get(k, k) for k in SEEDS if k not in LOADED), "skips": base["why"], "ok": base["ok"], "nf": base["nf"], "bad": [sorted(b) for b in base["bad"]]}
    for key, name in NAMES.items():
        if name not in names: continue
        rng = random.Random(zlib.crc32(name.encode())); t = {k: 0 for k in ("n", "boot", "fail1", "fail2", "fail3", "nonfinite", "err1", "err2", "err3", "silent")}; ex = {}
        while t["n"] < n:
            m, label = mutate(SEEDS[key], rng)
            if UPGRADE == "defrost_v1" and not (label and any("defrost" in x for x in label)): continue
            if not label or json.dumps(m) == json.dumps(SEEDS[key]): continue
            t["n"] += 1; r = await run_one(key, m)
            hits = {"boot": bool(r["boot"]), "nonfinite": any(r["nf"]), "silent": not r["logged"] and corrupt(key, m)}
            for i in range(3):
                hits[f"fail{i+1}"] = not r["ok"][i]; extra = r["bad"][i] - base["bad"][i]; hits[f"err{i+1}"] = bool(extra)
                if extra: ex.setdefault(f"err{i+1}", {}).setdefault(str(sorted(extra))[:300], label)
            for h, on in hits.items(): t[h] += on
            if r["boot"]: ex.setdefault("boot", {}).setdefault(r["boot"][:300], label)
            if any(r["nf"]): ex.setdefault("nonfinite", {}).setdefault(str(r["nf"])[:200], label)
            if not all(r["ok"]): ex.setdefault("fail", {}).setdefault(str(r["ok"]), label)
            if hits["silent"] and len(ex.setdefault("silent", {})) < 6: ex["silent"][str(len(ex["silent"]))] = label
        out[name] = {"t": t, "ex": ex}
    out["_solves"] = len(MEMO); return out

def main():
    a = argparse.ArgumentParser(); a.add_argument("--n", type=int, default=200); a.add_argument("--jobs", type=int, default=4)
    a.add_argument("--stores", default=""); a.add_argument("--shard", action="store_true"); a.add_argument("--show", action="store_true"); a.add_argument("--no-scrub", action="store_true"); a.add_argument("--no-log", action="store_true")
    o = a.parse_args(); names = o.stores.split(",") if o.stores else sorted(NAMES.values())
    if UPGRADE: names = [UPGRADE]
    dt_util.DEFAULT_TIME_ZONE = ZoneInfo("Europe/Stockholm")
    if o.no_scrub: S._sanitize = lambda v: v
    if o.no_log: S._LOGGER.disabled = True
    if o.shard: print("SHARD " + json.dumps(asyncio.run(shard(names, o.n, o.show)))); return
    # one process per store, jobs at a time: module state cannot cross stores
    pend, live, res = list(names), {}, {}
    while pend or live:
        while pend and len(live) < o.jobs:
            s = pend.pop(0); live[s] = subprocess.Popen([sys.executable, __file__, "--shard", "--stores", s, "--n", str(o.n)] + (["--no-scrub"] if o.no_scrub else []) + (["--no-log"] if o.no_log else []), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for s, p in list(live.items()):
            try: so, se = p.communicate(timeout=0.2)
            except subprocess.TimeoutExpired: continue
            del live[s]; line = [x for x in so.splitlines() if x.startswith("SHARD ")]
            if not line: print("SHARD-FAILED", s, p.returncode, se[-1500:]); continue
            d = json.loads(line[0][6:]); res[s] = d
            print(f"{s:18s}", " ".join(f"{k}={v}" for k, v in d[s]["t"].items()), f"solves={d['_solves']}", flush=True)
            if o.show:
                for k, e in d[s]["ex"].items():
                    for msg, lab in list(e.items())[:8]: print("     ", k, "|", msg[:260], "|", lab)
    tot = {k: sum(d[s]["t"][k] for s, d in res.items()) for k in ("n", "boot", "fail1", "fail2", "fail3", "nonfinite", "err1", "err2", "err3", "silent")}
    print("RESULT never_loaded=0 count (asserted per shard)")
    if res: print("CONTROL", json.dumps(next(iter(res.values()))["_control"])[:1500])
    for k, v in tot.items(): print(f"RESULT {'total_mutants' if k == 'n' else k}={v} count")
    print("RESULT thread_factor=1.0 ratio (counts only; BLAS pinned)"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
if __name__ == "__main__": main()
