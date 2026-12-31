#!/usr/bin/env python3
"""D9.M1 payload_bytes: JSON bytes the entry publishes, split by what the recorder excludes.

Metric: compact JSON bytes of coordinator:HeatPumpOptimizerCoordinator._build_data_dict's payload and of
every available entity's extra_state_attributes at every listener fan-out, recorded = the keys its class's
_unrecorded_attributes does not name. Per entity the maximum recorded JSON (B6: 16,384 bytes); per day the
bytes of the distinct recorded JSON texts (the recorder stores one state_attributes row per distinct text).
Budget: B6 of dev/governance/dimensions/criteria/D9-criteria.md, 5 MB per day at the 10 min interval.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/payload.py --arm owner --days 2
    ... --record-all       perturbation: every _unrecorded_attributes emptied; recorded bytes rise
    ... --interval 30      perturbation: a third of the cycles; bytes per day fall
Expected: REPORT.md's table, +-5 %. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; cloud seat, 4 vCPU Linux.
Key: the delivered attribute text, never the declaration.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig
import argparse, asyncio, json, subprocess, time
from collections import defaultdict

ap = argparse.ArgumentParser()
ap.add_argument("--arm", choices=sorted(rig.FIXTURES), default="synthetic")
ap.add_argument("--days", type=float, default=2)
ap.add_argument("--interval", type=int, default=10)
ap.add_argument("--record-all", action="store_true")
ap.add_argument("--extra", default="{}", help="JSON options on top, e.g. the two roles only an option creates")
ap.add_argument("--age-months", type=int, default=0, help="one simulated day a month before the count, so monthly attributes are full")
ap.add_argument("--flat", action="store_true", help="null control: inputs held at one instant's values")
ap.add_argument("--top", type=int, default=12)
a = ap.parse_args()
js = lambda o: json.dumps(o, separators=(",", ":"), default=str)


async def main():
    p0, th0 = time.process_time(), time.thread_time()
    r = rig.Rig(a.arm, overrides={"optimization_interval": a.interval, **json.loads(a.extra)})
    fan = [0]
    mx, mxall, texts, written, last = defaultdict(int), defaultdict(int), {}, defaultdict(int), {}
    keyb = defaultdict(int)
    seen_classes, day = set(), [None]

    def sweep():
        fan[0] += 1
        for e in r.entities:
            for k in type(e).__mro__:
                seen_classes.add(k.__name__)
            if not e.available:
                continue
            at = getattr(e, "extra_state_attributes", None) or {}
            un = frozenset() if a.record_all else getattr(e, "_unrecorded_attributes", frozenset())
            rec = {k: v for k, v in at.items() if k not in un}
            name = type(e).__name__ + ":" + str(getattr(e, "_attr_translation_key", "") or getattr(e, "translation_key", ""))
            t = js(rec)
            mx[name] = max(mx[name], len(t.encode()))
            mxall[name] = max(mxall[name], len(js(at).encode()))
            if day[0]:
                st = getattr(e, "native_value", None) if hasattr(e, "native_value") else getattr(e, "is_on", None)
                if last.get(name) != (str(st), t):
                    last[name] = (str(st), t)
                    written[name] += len(t.encode())
                if t not in texts:
                    texts[t] = name
                    for k, v in rec.items():
                        keyb[f"{name}.{k}"] += len(js({k: v}))

    await r.setup()
    c = r.coord
    orig = c.async_update_listeners

    def fanout():
        orig(); sweep()
    c.async_update_listeners = fanout
    if a.flat:
        t0 = r.t
        r.row_live, live = r.row, r.row
        r.row = lambda eid, t: (lambda x: x and (t, x[1], x[2], t))(live(eid, t0))
    per_day = int(rig.DAY / r.step)
    dd = []
    for _ in range(a.age_months):
        for _ in range(per_day):
            await r.cycle()
        r.t += 29 * rig.DAY
    for n in range(int(per_day * (a.days + 0.25))):
        if n == per_day // 4:  # the start's transient is left out
            day[0], fan[0] = True, 0
        await r.cycle()
        dd.append(len(js(c._build_data_dict()).encode()))
    P = f"RESULT {a.arm}_"
    uniq = defaultdict(int)
    for t, n in texts.items():
        uniq[n] += len(t.encode())
    print(P + f"errors={len(r.errors)} count"); print(r.errors[:2])
    print(P + f"data_dict_max={max(dd)} B"); print(P + f"data_dict_last={dd[-1]} B")
    print(P + f"fanouts_per_cycle={fan[0] / (per_day * a.days):.2f} count")
    print(P + f"attributes_all_max_sum={sum(mxall.values())} B")
    print(P + f"attributes_recorded_max_sum={sum(mx.values())} B")
    print(P + f"largest_recorded_entity={max(mx.values())} B ({max(mx, key=mx.get)}; limit 16384)")
    print(P + f"over_16384={sum(v > 16384 for v in mx.values())} count")
    print(P + f"recorded_distinct_per_day={sum(uniq.values()) / a.days / 1e6:.3f} MB/day")
    print(P + f"recorded_changed_per_day={sum(written.values()) / a.days / 1e6:.3f} MB/day")
    for n, v in sorted(uniq.items(), key=lambda kv: -kv[1])[:a.top]:
        print(f"  {n}: {v / a.days / 1e6:.3f} MB/day distinct, max recorded {mx[n]} of {mxall[n]} B")
    for n, v in sorted(keyb.items(), key=lambda kv: -kv[1])[:a.top]:
        print(f"  key {n}: {v / a.days / 1e6:.3f} MB/day")
    names = subprocess.run([sys.executable, "tools/audit/enumerate.py", "d9-attributes"],
                           capture_output=True, text=True, check=True).stdout.split("\n")
    miss = [x.split()[-1] for x in names if x and x.split()[-1] not in seen_classes]
    print(P + f"classes_swept={len([x for x in names if x]) - len(miss)} count; missing={miss}")
    rig.epilogue(p0, th0)

asyncio.run(main())
