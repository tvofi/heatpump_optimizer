"""D17-s1 b_sweep: every enumerated option, saved through its own options page, restarted, cycled.

METRIC: per `option <step>.<field>` line of the enumerator, the number of observable keys
(published coordinator data minus the field's own echo, entity writes, repair issues, stored
documents) that differ between the option at a changed value and the same page saved at its defaults,
in the first cycle after the save (a fresh coordinator); and whether they still differ after a second restart 2 h later.
KEY: delivered values only (published data, hass.services.calls, issues, store disk), never the
entry's option value.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/b_sweep.py [--shard i/n] [--only step.field] [--v]
NULL CONTROL: the same page saved at its defaults twice; RESULT null_changed must be 0.
PERTURBATION: --blind (EntryConfig built from data only, options dropped): moved falls to 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, json, re, subprocess, traceback
from datetime import timedelta
from harness import FakeState
from homeassistant.helpers import issue_registry as ir, storage
from ctx import CTX, STEP_CTX, FIELD_CTX, FIELD_VALUE, STATE_FOR

VOL = re.compile(r"solve_time|_ms$|input_ages|last_optimization$|sensor_advisor")

def flat(o, pre="", out=None):
    out = {} if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            flat(v, f"{pre}.{k}" if pre else str(k), out)
    else:
        out[pre] = repr(round(o, 4)) if isinstance(o, float) else repr(
            [round(x, 3) if isinstance(x, float) else x for x in o]) if isinstance(o, (list, tuple)) else repr(o)
    return out

def observe(entry, states, restarts=1, cycles=1, now=rig.NOW, seed=None, prep=None, snaps=None, stale_h=0):
    if snaps is None:
        snaps = []; storage._reset_store_disk()
    for r in range(len(snaps), restarts):
        t0 = now + timedelta(hours=2 * r)
        hass, coord = rig.build_coord(entry, states, now=t0, seed=seed)
        if prep == 'swing':
            from d_oracle import swing as prep
        if prep: prep(coord)
        if stale_h:
            for eid, v in states.items(): hass.states.set(eid, rig.as_state(eid, v, t0 - timedelta(hours=stale_h)))
        for i in range(cycles):
            t = t0 + timedelta(minutes=30 * i); rig.dt_util.freeze(t)
            for eid, v in {**rig.BASE_STATES, **states}.items():
                if i and eid.split('.')[0] == 'sensor': hass.states.set(eid, rig.as_state(eid, v, t))
            data = rig.run_cycles(coord, 1)
        s = {f"data.{k}": v for k, v in flat(data).items() if not VOL.search(k)}
        s["writes"] = repr([c for c in hass.services.calls])
        iss = getattr(ir.async_get(hass), "issues", {})
        s["issues"] = repr(sorted(map(str, iss)))
        s["store"] = repr(sorted(storage._DISK))
        snaps.append(s)
    return snaps

def diff(a, b, field=""):
    ks = {k for k in set(a) | set(b) if a.get(k) != b.get(k)}
    return sorted(k for k in ks if k.split(".")[-1] != field)

def find(form, field):
    for k, v in form["data_schema"].schema.items():
        if type(v).__name__ == "section":
            for k2, v2 in v.schema.schema.items():
                if str(k2) == field: return k2, v2
        elif str(k) == field: return k, v
    return None, None

def values(field, key, sel, step):
    if (v := FIELD_VALUE.get(f"{step}.{field}", FIELD_VALUE.get(field))) is not None:
        return v if isinstance(v, list) else [v]
    c = getattr(sel, "config", None) or {}
    d = getattr(key, "default", None)
    try: d = d() if callable(d) else None
    except Exception: d = None
    t = type(sel).__name__
    if t == "BooleanSelector" or sel is bool: return [not bool(d)]
    if t == "NumberSelector":
        lo, hi, st = float(c.get("min", 0)), float(c.get("max", 100)), c.get("step", 1)
        def snap(x):
            if isinstance(st, (int, float)) and st: x = lo + round((x - lo) / st) * st
            return round(min(hi, max(lo, x)), 6)
        d = lo if d is None else float(d)
        return [v for v in dict.fromkeys((snap(d + (hi - d) * .4), snap(d - (d - lo) * .5))) if v != d]
    if t == "SelectSelector":
        o = [x["value"] if isinstance(x, dict) else x for x in c.get("options", [])]
        if c.get("multiple"): return [[x] for x in o if [x] != d][:3]
        return [x for x in o if x != d]
    if t == "EntitySelector":
        f = (c.get("filter") or [{}])[0].get("domain") or ["sensor"]
        eid = f"{f[0]}.x_{field}"
        return [[eid]] if c.get("multiple") else [eid]
    return []

_BASE = {}
def one(step, field, verbose=False):
    names = FIELD_CTX.get(f"{step}.{field}", FIELD_CTX.get(field, STEP_CTX.get(step, ["base"])))
    best = None
    for cn in names:
        c = CTX[cn]
        data, opts = {**rig.BASE_DATA, **c.get("data", {})}, dict(c.get("options", {}))
        states, now = dict(c.get("states", {})), c.get("now", rig.NOW)
        rig.FLOW_STATES = {**{f"{dm}.x_{field}": STATE_FOR.get(field, "1.0") for dm in ("sensor", "number", "binary_sensor", "switch", "select", "climate", "input_number", "person", "calendar")}, **states}
        flow, _, _ = rig.new_flow(data, opts)
        form = asyncio.run(getattr(flow, f"async_step_{step}")(None))
        if form.get("type") != "form": return "NOFORM", cn, None, [], [], repr(form)[:100]
        key, sel = find(form, field)
        if key is None:
            best = best or ("NOTRENDERED", cn, None, [], [], ""); continue
        k0 = (cn, step)
        if k0 not in _BASE:
            res, e0 = asyncio.run(rig.save_option(step, None, None, data, opts))
            _BASE[k0] = (res.get("errors"), observe(e0, states, 2, now=now, prep=c.get('prep'), cycles=c.get('cycles', 1), stale_h=c.get('stale_h', 0)))
        err0, s0 = _BASE[k0]
        for v in values(field, key, sel, step):
            res, e1 = asyncio.run(rig.save_option(step, field, v, data, opts))
            if res.get("errors"):
                best = best or ("REFUSED", cn, v, [], [], repr(res["errors"])); continue
            if "--blind" in sys.argv: e1.options = dict(opts)
            st = dict(states)
            for eid in (v if isinstance(v, list) else [v]):
                if isinstance(eid, str) and re.match(r"^[a-z_]+\.x_", eid): st[eid] = STATE_FOR.get(field, "1.0")
            s1 = observe(e1, st, 1, now=now, prep=c.get('prep'), cycles=c.get('cycles', 1), stale_h=c.get('stale_h', 0)); d1, d2 = diff(s0[0], s1[0], field), []
            if d1: d2 = diff(s0[1], observe(e1, st, 2, now=now, prep=c.get('prep'), cycles=c.get('cycles', 1), stale_h=c.get('stale_h', 0), snaps=s1)[1], field)
            stored = e1.options.get(field, "<absent>")
            row = ("MOVED" if d1 else "SILENT", cn, v, d1, d2, f"stored={stored!r}"[:80] + (f" base_err={err0}" if err0 else ""))
            if best is None or (best[0] != "MOVED" and (d1 or best[0] in ("NOTRENDERED", "REFUSED"))): best = row
            if d1: return best
    return best or ("NOVALUE", "", None, [], [], "")

def fan(n=4):
    """Run the shards side by side and print every row that is not MOVED, then the totals."""
    here = os.path.abspath(__file__); rest = [a for a in sys.argv[1:] if a not in ("--fan", "--all")]
    ps = [subprocess.Popen([sys.executable, here, "--shard", f"{i}/{n}", *rest], stdout=open(os.path.join(rig._TMP, f'sw{i}'), 'w'), stderr=subprocess.DEVNULL, text=True) for i in range(n)]
    rows, tot = [], {}
    for i, p in enumerate(ps):
        p.wait()
        for l in open(os.path.join(rig._TMP, f'sw{i}')).read().splitlines():
            if l.startswith("RESULT "):
                k, v = l[7:].split("=", 1); v = float(v.split()[0])
                tot[k] = max(tot.get(k, 0), v) if k in ("thread_factor", "load1") else tot.get(k, 0) + v
            else: rows.append(l)
    for l in sorted(rows):
        if "--all" in sys.argv or not l.startswith("MOVED"): print(l[:260])
    for k, v in tot.items(): print(f"RESULT {k}={v:g}")

def main():
    lines = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d17-features", "--kind", "option"],
                           capture_output=True, text=True).stdout.split("\n")
    items = [l[7:].split(" #")[0] for l in lines if l.startswith("option ")]
    a = sys.argv
    if "--only" in a: items = [i for i in items if re.search(a[a.index("--only") + 1], i)]
    if "--shard" in a:
        i, n = map(int, a[a.index("--shard") + 1].split("/")); items = items[i::n]
    from collections import Counter
    cnt = Counter()
    for it in items:
        step, field = it.split(".", 1)
        try: r = one(step, field)
        except Exception as e:
            r = ("RAISED", "", None, [], [], f"{type(e).__name__}: {e}"[:160] + " @" + traceback.format_exc().strip().split("\n")[-3].strip()[-90:])
        cnt[r[0]] += 1
        tops = list(dict.fromkeys(".".join(k.split(".")[:3]) for k in r[3]))
        print(f"{r[0]}\t{it}\tctx={r[1]}\tv={r[2]!r}\tn={len(r[3])}\tafter_restart={len(r[4])}\t{r[5]}\t{tops[:400 if '--v' in a else 6]}", flush=True)
    s0 = asyncio.run(rig.save_option("comfort", None, None))[1]
    print(f"RESULT null_changed={len(diff(observe(s0, {})[0], observe(s0, {})[0]))} count")
    for k, v in cnt.items(): print(f"RESULT {k.lower()}={v} count")
    print(f"RESULT items={len(items)} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")

if __name__ == "__main__": fan() if "--fan" in sys.argv else main()
