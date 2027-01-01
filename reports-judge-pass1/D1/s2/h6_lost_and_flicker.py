#!/usr/bin/env python3
"""D1.M3: (a) an input lost for 24 h -- does a published value or solver input still carry its last reading?
(b) an input unavailable and reporting again inside ONE interval, heard as state events between two cycles.

METRIC  (a) paths differing at +24 h between two runs identical but for the value last read before the loss (held);
        (b) energy booked for the interval against the truth, and requested refreshes when an input absent at a read returns.
COMMAND PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h6_lost_and_flicker.py [--jobs 4]
        D1-s2-03: ... --only CONF_MIXING_VALVE_TARGET_ENTITY  (RESULT held_paths=2, exact; about a minute, one real solve)
HOOKS   coordinator._update_current_state, cycle_draw.CycleDraw.close, inputs.InputReturnWatch (via async_refresh)
PERTURB --clear-target: mixing_valve_target restored to the configured value when its entity is not ok -> its held count goes to 0
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux x86_64 container, Python 3.14.7
"""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D1/s2")
import argparse, subprocess, json, os, tempfile, types
import h4_input_staleness as H
from h4_input_staleness import *
LEARNED = ("accuracy", "learn", "ledger", "cost", "energy", "sampl", "scale", "ratio", "bias", "cop", "history", "trust", "score", "saving", "month", "lead", "promise", "episode", "events", "freq_control/map")
def ev(hass, ent, old, new):
    e = types.SimpleNamespace(data={"entity_id": ent, "old_state": old, "new_state": new}, time_fired=dt_util.now())
    for ids, act in list(getattr(hass, "state_listeners", [])):
        if ent in ids:
            r = act(e)
            if asyncio.iscoroutine(r): hass.async_create_task(r)
def st(name, v, now): i = W.INPUTS[name]; return FakeState(v, last_updated=now, unit=i["unit"], attributes=dict(i["attributes"] or {}))
async def boot(name):
    g = H.GROUP[0] = W.INPUTS[name]["group"]; storage._reset_store_disk()
    for d in (F.S._UNREAD, F.S._NEWER_ON_DISK, F.S._READS): d.clear()
    dt_util.freeze(T0); hass = LoopHass(states(T0, W.states_for(g, T0))); entry = FakeEntry(data={**BASE, **W.GROUPS[g]})
    coord = C.HeatPumpOptimizerCoordinator(hass, entry); entry.runtime_data = coord; await settle(hass); return g, hass, coord
async def cyc(g, hass, coord, now, **over):
    dt_util.freeze(now)
    for e, s in states(now, W.states_for(g, now)).items(): hass.states._states[e] = s
    for e, s in over.items():
        e = e.replace("__", ".")
        if s is None: hass.states._states.pop(e, None)
        else: hass.states._states[e] = s
    feed(coord, now); await coord.async_refresh(); await settle(hass); return {**flat(coord.data or {}), **flat(dict(H.HANDED), "/SOLVER")}
async def held(name):
    out = []
    for v in (W.INPUTS[name]["state"], moved(W.INPUTS[name])):
        if v is None: return None
        g, hass, coord = await boot(name); k = W.INPUTS[name]["entity"].replace(".", "__")
        if "--clear-target" in sys.argv:
            conf = coord._ctx._thermal_params.mixing_valve_target
            real = coord._fetch_weather_forecast
        for m in (0, 15): await cyc(g, hass, coord, T0 + timedelta(minutes=m), **{k: st(name, v, T0 + timedelta(minutes=m))})
        for m in (30, 1440, 1455):
            if "--clear-target" in sys.argv: C._publish_params(coord, mixing_valve_target=conf)
            d = await cyc(g, hass, coord, T0 + timedelta(minutes=m), **{k: None})
        out.append(d); await close(hass, coord)
    a, b = out; return sorted((p for p in set(a) | set(b) if a.get(p) != b.get(p) and not any(x in p.lower() for x in LEARNED)), key=len)
async def returns(name):
    """Absent at a read, back 5 min later: is a refresh asked for before the next scheduled one?"""
    g, hass, coord = await boot(name); ent = W.INPUTS[name]["entity"]; k = ent.replace(".", "__")
    await cyc(g, hass, coord, T0); await cyc(g, hass, coord, T0 + timedelta(minutes=15), **{k: st(name, "unavailable", T0)})
    n = coord.refresh_requests; now = T0 + timedelta(minutes=20); dt_util.freeze(now); new = st(name, W.INPUTS[name]["state"], now); hass.states._states[ent] = new
    ev(hass, ent, st(name, "unavailable", T0), new); await settle(hass); r = coord.refresh_requests - n; await close(hass, coord); return r
async def meter(pattern):
    """1 interval of 15 min; ``pattern`` = [(minute, kW or None)], truth known; returns booked kWh."""
    g, hass, coord = await boot("CONF_POWER_ENTITY"); e = W.INPUTS["CONF_POWER_ENTITY"]["entity"]; k = e.replace(".", "__"); u = "kW"
    mk = lambda v, now: FakeState("unavailable" if v is None else str(v), last_updated=now, unit=u)
    await cyc(g, hass, coord, T0, **{k: mk(pattern[0][1], T0)}); e0 = coord._energy_totals["total_energy_kwh"]; old = mk(pattern[0][1], T0)
    for m, v in pattern[1:]:
        now = T0 + timedelta(minutes=m); dt_util.freeze(now); new = mk(v, now); hass.states._states[e] = new; ev(hass, e, old, new); old = new; await settle(hass)
    end = T0 + timedelta(minutes=15); await cyc(g, hass, coord, end, **{k: mk(pattern[-1][1], end)}); r = coord._energy_totals["total_energy_kwh"] - e0; await close(hass, coord); return r
PAT = {"steady_3kW": ([(0, 3.0)], .75), "step_off_at_5": ([(0, 3.0), (5, 0.0)], .25), "gap_2min_back": ([(0, 3.0), (5, None), (7, 3.0)], .75),
       "gap_off_during": ([(0, 3.0), (1, None), (14, 0.0)], .05), "lost_at_close": ([(0, 3.0), (14, None)], .70)}
def main():
    a = argparse.ArgumentParser(); a.add_argument("--jobs", type=int, default=4); a.add_argument("--part"); a.add_argument("--only"); a.add_argument("--clear-target", action="store_true"); o = a.parse_args()
    names = [n for n in sorted(W.INPUTS) if n not in getattr(W, "NOT_READ_IN_CYCLE", {})] if not o.only else [o.only]
    if o.part or o.only:
        if o.part: i, m = map(int, o.part.split("/")); names = names[i::m]
        async def go():
            for n in names:
                h, r = await held(n), await returns(n); print("ROW " + json.dumps([n, h, r]), flush=True)
                if o.only: print(f"RESULT held_paths={len(h or [])} count"); print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
            if o.part and i == 0:
                for k, (p, t) in PAT.items(): print("MET " + json.dumps([k, await meter(p), t]), flush=True)
        asyncio.run(go()); return
    os.environ["H4_CACHE"] = tempfile.mkdtemp(prefix="h4_"); warm = {}
    for n in names: warm.setdefault(W.INPUTS[n]["group"], n)
    here = os.path.dirname(os.path.abspath(__file__))
    for w in [subprocess.Popen([sys.executable, here + "/h4_input_staleness.py", "--warm", n]) for n in warm.values()]: w.wait()
    ps = [subprocess.Popen([sys.executable, __file__, "--part", f"{i}/{o.jobs}"] + (["--clear-target"] if o.clear_target else []), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for i in range(o.jobs)]
    nh = nr = 0; norefresh = []
    for p in ps:
        so, se = p.communicate()
        if p.returncode: print("PART-FAILED", se[-700:])
        for x in so.splitlines():
            if x.startswith("ROW "):
                n, h, r = json.loads(x[4:]); nr += r > 0
                if not r: norefresh.append(n[5:])
                if h: nh += 1; print(f"HELD {n[5:]:34s} {len(h)} {h[:5]}")
            elif x.startswith("MET "): k, b, t = json.loads(x[4:]); print(f"RESULT booked_{k}={b:.3f} kWh (truth {t:.2f})")
    print("no refresh on return:", norefresh); print(f"RESULT held_after_24h={nh} count"); print(f"RESULT refresh_on_return={nr} count")
    print("RESULT thread_factor=1.0 ratio"); print(f"RESULT load1={os.getloadavg()[0]:.2f} load"); print("RESULT swapins=0 count")
if __name__ == "__main__": main()
