"""Second review: S9, S5's last clause, S7, on the prototype. `patches` build the note's rules as literally as they read."""
import sys, os, asyncio, contextlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rig as R
from rig import *
import unittest.mock as um

def rows_waits(passing):
    """_row_waits with TIMED let past a switch that reads off."""
    kept = PA._row_waits
    def waits(hass, entry, config, reason):
        if passing and reason == OR.TIMED:
            return PA.fault_hold.stands(entry, hass, config)
        return kept(hass, entry, config, reason)
    return um.patch.object(PA, "_row_waits", waits)

def regs(passing):
    """register the slot restorers anew so that they pick the patched function up (functools.partial looks the global up)."""
    return rows_waits(passing)

async def orderly(w, cfg, variant):
    """Home Assistant's stop: the ledger's own, then S9's exit as `variant` has it."""
    D.freeze(w.now)
    await OR.async_let_go(w.hass, w.entry, cfg, OR.STOP)
    if variant == "S9 as written" or variant.startswith("S9 closing"):
        await OR.async_restore(w.hass, w.entry, cfg, OR.TIMED)
    for _ in range(4 + (0 if variant.endswith("late") else w.lag)):
        await asyncio.sleep(0)
    for _ in range(w.lag + 4):
        await asyncio.sleep(0)

async def stop_at(kind, m, variant, lag):
    w = await World(house(kind, **{OPT: 120}), timer=120, proof=120, lag=lag).up()
    await w.run(m)
    wanted = w.trace[-1][0]
    n = len(w.calls)
    await orderly(w, w.c._config, variant)
    g = w.hass.states.get
    return wanted, w.real_on, w._heats(), g("select.pump_mode").state, w.water, [c[1:] for c in w.calls[n:]]

def s9(kinds=("mode and water", "mixed")):
    for kind in kinds:
        for variant, closing, passing in (("no S9", 0, 0), ("S9 as written", 0, 0), ("S9 closing reason", 1, 0), ("S9 closing + row passes", 1, 1)):
            for lag in (0, 60):
                reasons = OR._CLOSING_REASONS + ((OR.TIMED,) if closing else ())
                out = {"pause": [0, 0], "run": [0, 0]}
                with um.patch.object(OR, "_CLOSING_REASONS", reasons), regs(passing):
                    writes = 0
                    for m in range(5, 1440, 15):
                        ran, on, heats, mode, water, sent = R.go(stop_at(kind, m, variant, lag))
                        k = "run" if ran else "pause"
                        out[k][1] += 1; out[k][0] += on and heats; writes = max(writes, len(sent))
                print(f"S9 {kind:15} {variant:24} reading {'late' if lag else 'prompt':6} on+heating after stop: pause {out['pause']} run {out['run']} most writes {writes}", flush=True)

async def refused(kind, fail_from, fail_for, passing, lend_on_renew, n=120):
    """A relay that refuses the off for `fail_for` minutes, then takes it. S5: lend once, bare off until one lands, the next renewal lends."""
    w = World(house(kind, **{OPT: n}), timer=n, proof=n, plan="sd" + "-" * 10)
    dev = w.hass.services.async_call
    async def call(domain, service, data=None, **kw):
        if (data or {}).get("entity_id") == w.sw and service == "turn_off" and fail_from <= w.m < fail_from + fail_for:
            w.refusals = getattr(w, "refusals", 0) + 1
            raise RuntimeError("refused")
        return await dev(domain, service, data, **kw)
    w.hass.services.async_call = call
    await w.up()
    state = {"bare": False, "redo": False}
    restore, order = OR.async_restore, TO._order
    async def lend(hass, entry, config, reason, **kw):
        if reason == OR.TIMED and state["bare"] and not kw.pop("force", None):
            return 0
        kw.pop("force", None)
        return await restore(hass, entry, config, reason, **kw)
    async def _order(hass, entry, config, entity, on, reason):
        if not on and state["redo"] and lend_on_renew and R.switch_off(w):
            await lend(hass, entry, config, OR.TIMED, force=True); state["redo"] = False
        sent = await order(hass, entry, config, entity, on, reason)
        if not on:
            if sent: state["redo"], state["bare"] = state["bare"] or state["redo"], False
            else: state["bare"] = True
        return sent
    with um.patch.object(OR, "async_restore", lend), um.patch.object(TO, "_order", _order), regs(passing):
        rows = []
        for _ in range(660):
            await w.minute()
            on, heats, _x = w.trace[-1]
            if not on: rows.append((w.m, heats, w.hass.states.get("select.pump_mode").state, w.water))
    per = {k: sum(1 for c in w.calls if c[1] == k and c[0] >= 120) for k in ("select.pump_mode", "number.water_set", "number.dhw_set")}
    bad = [r for r in rows if not r[1]]
    return {"refused": getattr(w, "refusals", 0), "paused min": len(rows), "not covered": len(bad), "first/last not covered": (bad[0][0], bad[-1][0]) if bad else None,
            "state then": sorted({r[2:] for r in bad}), "writes after 08:00": per}

def switch_off(w):
    return w.hass.states.get(w.sw).state == "off"
R.switch_off = switch_off

def s5():
    for kind in ("mode and water", "mode only"):
        for ff in (5, 20, 60):
            for passing, renew, label in ((0, 0, "no later lend"), (0, 1, "S5 as written"), (1, 1, "S5, row lets the exit pass")):
                print(f"S5 {kind:15} refused {ff:3} min | {label:27}", R.go(refused(kind, 120, ff, passing, renew)), flush=True)

@contextlib.contextmanager
def owed():
    """S7: a switch that came on by itself while the off stands counts as an owed off."""
    kept = TO.came_on
    def came_on(config, entry):
        kept(config, entry)
        if TO.limit(config) is not None and (c := getattr(entry, "runtime_data", None)) is not None:
            PA.state_for(c).supply_owed = True
    with um.patch.object(TO, "came_on", came_on):
        yield

async def first_day(n, cycle, fresh, plan="s" + "-" * 11, lag=0, report=0, timer=None):
    """The first long pause of a switch nobody has seen come back. `fresh`: the plan never goes stale for want of a solve."""
    w = await World(house("mode and water", **{OPT: n, "optimization_interval": cycle}), timer=timer or n, cycle=cycle, plan=plan, lag=lag, report=report).up()
    for _ in range(720):
        if fresh: w.c._last_optimization = w.now
        await w.minute()
    on = [t[0] for t in w.trace[60:]]
    runs = [(k and 1, len(list(g))) for k, g in itertools.groupby(on)]
    return {"runs on in the pause": [l for k, l in runs if k], "offs": w.n("turn_off"), "seen": TO.came_back(w.entry, w.entry.data, w.now),
            "off minutes heating": f"{sum(1 for t in w.trace[60:] if not t[0] and t[1])} of {sum(1 for t in w.trace[60:] if not t[0])}"}

def s7():
    for n, cycle in ((30, 30), (30, 120), (60, 30), (60, 120), (100, 30), (120, 30), (120, 120), (240, 120)):
        for fresh in (False, True):
            a = R.go(first_day(n, cycle, fresh))
            with owed(): b = R.go(first_day(n, cycle, fresh)); c = R.go(first_day(n, cycle, fresh, lag=60)); d = R.go(first_day(n, cycle, fresh, report=3))
            print(f"S7 N {n:3} cycle {cycle:3} {'fresh' if fresh else 'as rig'} | prototype {a}\n      owed off {b}\n      owed, late reading {c}\n      owed, 3 min report {d}", flush=True)

if __name__ == "__main__":
    {"s9": s9, "s5": s5, "s7": s7}[sys.argv[1]]()
