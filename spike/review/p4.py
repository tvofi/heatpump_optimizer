"""Away under Comfort and Boost against Away under Auto, same house and same inputs: the note says they run alike. Every difference but the selector is a place the mode in force did not reach.

p4.py OUT.json first step
"""
import json, sys, asyncio
sys.path.insert(0, "dev/audit/rounds/round13/D8/s1")
import d8common as d
from dataclasses import replace
from heatpump_optimizer import work, boost, coordinator as cm
from heatpump_optimizer.optimizer import optimize_in_process


async def solve(_hass, optimizer, inputs, *_a, **_k):
    return optimize_in_process(optimizer, replace(inputs, limits=replace(inputs.limits, work_budget=work.LEAST_UNITS / 4)))

cm._await_optimize = solve
SKIP = {"mode_off", "mode_boost", "mode_comfort", "mode_economy", "away"}


def plain(x):
    return json.loads(json.dumps(x, default=str, sort_keys=True))


def run(topology, toggle, mode):
    learn, box = [], {}
    def tick(coord, i):
        learn.append([boost.space_learning_frozen(coord), boost.space_boost_active(coord)])
    def prepare(coord):
        if mode not in ("auto",):
            asyncio.run(coord.async_set_mode(mode, refresh=False))
        asyncio.run(coord.async_set_away(active=True, refresh=False))
        box["c"] = coord
    rows = d.run_cell(topology, toggle, prepare=prepare, cycles=3, tick=tick)
    calls = [(a, b, plain(c)) for a, b, c in box["c"].hass.services.calls]
    return {"data": [plain(x[0]) for x in rows], "ents": [plain(x[1]) for x in rows], "calls": plain(calls), "learn": learn}


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            yield from diff(a.get(k, "<absent>"), b.get(k, "<absent>"), f"{path}.{k}")
    elif isinstance(a, list) and isinstance(b, list) and not len(a) - len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from diff(x, y, f"{path}[{i}]")
    elif a != b:
        yield path, str(a)[:120], str(b)[:120]

todo = [c for c in d.cells() if c[1] not in SKIP][int(sys.argv[2])::int(sys.argv[3])]
out = {}
for top, tog in todo:
    try:
        ref = run(top, tog, "auto")
        for mode in ("auto", "comfort", "boost"):
            got = run(top, tog, mode)
            rows = []
            for part in ("data", "calls", "learn"):
                rows += [(part + p, x, y) for p, x, y in diff(ref[part], got[part])]
            for i, (ea, eb) in enumerate(zip(ref["ents"], got["ents"])):
                for x, y in zip(ea, eb):
                    rows += [(f"ent[{i}].{x['platform']}.{x['tkey']}" + p, u, v) for p, u, v in diff(x, y)]
            out[f"{top}/{tog}/{mode}"] = rows
            print(top, tog, mode, len(rows), flush=True)
    except Exception as e:
        out[f"{top}/{tog}"] = repr(e); print(top, tog, "ERR", repr(e)[:200], flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=0)
