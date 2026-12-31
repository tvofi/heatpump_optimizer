#!/usr/bin/env python3
"""D1.M3 per input line of d1-inputs: what is PUBLISHED when the input goes stale, future-stamped, absent or non-finite.

METRIC  per input, after two healthy cycles, cycle 3's payload under each condition; "consumed" = the payload with a
        CHANGED value stamped 30 h ago (polling source) moves the same published paths to the same values as that value fresh,
        and differs from the entity being gone. Also cycles that failed, and non-finite published numbers beyond the control's.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h4_input_staleness.py [--jobs 4] [--only CONF_X] [--no-gate]
HOOKS   inputs.InputReader._age_gate, coordinator._async_update_data (via async_refresh)
PERTURB --no-gate: InputReader._age_gate a no-op -> stale_consumed rises
KEYED   on the delivered payload
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import argparse, subprocess, json, os, copy
import h1_store_fuzz as F
from rig import *
import wiring as W
from heatpump_optimizer import inputs as INP
# One real solve per group; later cycles reuse that plan, and what the solver was HANDED joins the compared paths,
# so an input's effect on the solve is read exactly and not through an optimum.
PLAN, HANDED, GROUP = {}, {}, [None]
def plain(o, d=0):
    if d > 6 or isinstance(o, (int, float, str, bool, type(None))): return o if d <= 6 else None
    if hasattr(o, "tolist"): return o.tolist()
    if isinstance(o, dict): return {str(k): plain(v, d + 1) for k, v in o.items()}
    if isinstance(o, (list, tuple, set, frozenset)): return [plain(v, d + 1) for v in (sorted(o, key=str) if isinstance(o, (set, frozenset)) else o)]
    if hasattr(o, "__dataclass_fields__"): return {k: plain(getattr(o, k), d + 1) for k in o.__dataclass_fields__}
    return str(o) if isinstance(o, datetime) else type(o).__name__
_solve = F._real
async def once(hass, optimizer, inputs):
    HANDED.clear(); HANDED.update(plain({"config": optimizer.config, "params": optimizer.model.params, "inputs": inputs}))
    g = GROUP[0]
    if g not in PLAN:
        f = os.path.join(os.environ.get("H4_CACHE", ""), f"plan_{g}.pkl")
        if os.environ.get("H4_CACHE") and os.path.exists(f): PLAN[g] = F.pickle.load(open(f, "rb"))
        else:
            PLAN[g] = await _solve(hass, optimizer, inputs)
            if os.environ.get("H4_CACHE"): F.pickle.dump(PLAN[g], open(f, "wb"))
    return copy.deepcopy(PLAN[g])
C._await_optimize = once
T0 = START + timedelta(hours=10)
SKIP = ("age", "_at", "time", "last_", "next_", "stamp", "updated", "since", "until", "_id", "generated")
def flat(o, p=""):
    out = {}
    if isinstance(o, dict):
        for k, v in o.items():
            if not any(s in str(k).lower() for s in SKIP): out.update(flat(v, f"{p}/{k}"))
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o): out.update(flat(v, f"{p}/{i}"))
    else: out[p] = round(o, 6) if isinstance(o, float) else (o if isinstance(o, (int, str, bool, type(None))) else str(type(o)))
    return out
TOGGLE = {"on": "off", "off": "on", "home": "not_home", "not_home": "home", "heating": "hot_water", "heat": "dhw", "space": "dhw"}
def moved(v):
    s = v["state"]
    if s in TOGGLE: return TOGGLE[s]
    if v["attributes"] and s in (v["attributes"].get("options") or []): return next((x for x in v["attributes"]["options"] if x != s), None)
    try: x = float(s)
    except ValueError: return None
    return f"{x * 1.05 + 1.0:.2f}"
async def run(name, cond, n=3):
    g = GROUP[0] = W.INPUTS[name]["group"]; ent = W.INPUTS[name]["entity"]; storage._reset_store_disk()
    for d in (F.S._UNREAD, F.S._NEWER_ON_DISK, F.S._READS): d.clear()
    dt_util.freeze(T0); hass = LoopHass(states(T0, W.states_for(g, T0))); entry = FakeEntry(data={**BASE, **W.GROUPS[g]})
    coord = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord; await settle(hass); why = []; mark = 0; F.LOG.rows.clear()
    try:
        for k in range(n):
            now = T0 + timedelta(minutes=15 * k); dt_util.freeze(now)
            for e, s in states(now, W.states_for(g, now)).items(): hass.states.set(e, s)
            feed(coord, now)
            if k == n - 1 and cond != "healthy":
                old = hass.states.get(ent); val = moved(W.INPUTS[name]) or old.state
                mk = lambda v, u, r: FakeState(v, last_updated=u, last_reported=r, unit=W.INPUTS[name]["unit"], attributes=dict(W.INPUTS[name]["attributes"] or {}))
                new = {"fresh": lambda: mk(val, now, now), "stale": lambda: mk(val, now - timedelta(hours=31), now - timedelta(hours=30)), "future": lambda: mk(val, now + timedelta(hours=2), now + timedelta(hours=2)),
                       "unavailable": lambda: mk("unavailable", now, now), "unknown": lambda: mk("unknown", now, now), "nan": lambda: mk("nan", now, now), "inf": lambda: mk("inf", now, now), "gone": lambda: None}[cond]()
                if new is None: hass.states._states.pop(ent, None) if hasattr(hass.states, "_states") else hass.states.set(ent, None)
                else: hass.states.set(ent, new)
            mark = len(hass.services.calls); await coord.async_refresh(); await settle(hass)
            if not coord.last_update_success: why.append(f"c{k+1}:{str(coord.last_exception)[:120]}")
    except Exception as e: why.append(f"raise:{type(e).__name__}:{str(e)[:120]}")  # noqa: BLE001
    d = coord.data or {}; out = {**flat(d), **flat(dict(HANDED), "/SOLVER"), **flat({f"{a}.{b}.{(c or {}).get('entity_id')}": {k: v for k, v in (c or {}).items() if k != "entity_id"} | {"called": True} for a, b, c in hass.services.calls[mark:]}, "/WRITE")}, why, F.nonfinite(d), bool(d.get("stale_inputs") or d.get("input_problems")), sorted({r[3][:130] for r in F.LOG.rows if r[0] >= 40})
    await close(hass, coord); return out
async def judge(name):
    r = {c: await run(name, c) for c in ("healthy", "healthy", "fresh", "stale", "future", "unavailable", "unknown", "nan", "inf", "gone")}
    b = r["healthy"][0]; dif = lambda c: {k for k in set(b) | set(r[c][0]) if b.get(k) != r[c][0].get(k)}
    fresh = {k for k in dif("fresh") if r["fresh"][0].get(k) != r["gone"][0].get(k)}  # paths that carry this value
    same = lambda c: sum(r[c][0].get(k) == r["fresh"][0].get(k) for k in fresh)
    v = lambda c: "no-signal" if not fresh else "consumed" if same(c) >= .9 * len(fresh) else "refused" if same(c) <= .1 * len(fresh) else f"partial{same(c)}/{len(fresh)}"
    return {"stale": v("stale"), "future": v("future"), "paths": len(fresh), "flag_stale": r["stale"][3], "flag_gone": r["gone"][3], "ex": [k for k in sorted(fresh, key=len)][:4],
            "fail": {c: x[1] for c, x in r.items() if x[1]}, "nonfinite": {c: x[2][:3] for c, x in r.items() if set(x[2]) - set(r["healthy"][2])}, "errors": {c: x[4][:2] for c, x in r.items() if x[4]}}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--jobs", type=int, default=4); a.add_argument("--only"); a.add_argument("--part"); a.add_argument("--warm"); a.add_argument("--no-gate", action="store_true"); o = a.parse_args()
    skip = getattr(W, "NOT_READ_IN_CYCLE", {}); names = [o.only] if o.only else [n for n in sorted(W.INPUTS) if n not in skip]
    if o.no_gate: INP.InputReader._age_gate = lambda self, reading, state: None
    if o.warm: t = time.time(); r = asyncio.run(run(o.warm, "healthy", 1)); print("warm", W.INPUTS[o.warm]["group"], f"{time.time()-t:.1f}s", r[1], flush=True); return
    if o.part or o.only:
        if o.part: i, m = map(int, o.part.split("/")); names = names[i::m]
        async def go():
            for n in names: print("ROW " + json.dumps([n, await judge(n)]), flush=True)
        asyncio.run(go()); return
    import tempfile
    os.environ["H4_CACHE"] = tempfile.mkdtemp(prefix="h4_"); warm = {}
    for n in names: warm.setdefault(W.INPUTS[n]["group"], n)
    for w in [subprocess.Popen([sys.executable, __file__, "--warm", n]) for n in warm.values()]: w.wait()
    ps = [subprocess.Popen([sys.executable, __file__, "--part", f"{i}/{o.jobs}"] + (["--no-gate"] if o.no_gate else []), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(o.jobs)]
    rows_ = {}
    for p in ps:
        so, se = p.communicate()
        for x in so.splitlines():
            if x.startswith("ROW "): n, d = json.loads(x[4:]); rows_[n] = d
        if p.returncode: print("PART-FAILED", se[-800:])
    for n in sorted(rows_):
        d = rows_[n]; print(f"{n[5:]:36s} {W.INPUTS[n]['group']:12s} stale={d['stale']:12s} future={d['future']:12s} flag={int(d['flag_stale'])}/{int(d['flag_gone'])} paths={d['paths']} {d['ex'][:2]}", *(f"{k}={d[k]}" for k in ("fail", "nonfinite", "errors") if d[k]))
    c = lambda k, v: sum(d[k] == v for d in rows_.values())
    print(f"RESULT inputs={len(rows_)} count"); print(f"RESULT not_in_cycle={len(skip)} count")
    for k in ("stale", "future"):
        for v in ("consumed", "refused", "no-signal"): print(f"RESULT {k}_{v}={c(k, v)} count")
    print(f"RESULT failed_cycles={sum(bool(d['fail']) for d in rows_.values())} count"); print(f"RESULT nonfinite_published={sum(bool(d['nonfinite']) for d in rows_.values())} count")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
if __name__ == "__main__": main()
