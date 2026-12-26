"""Right entries over crossed axes, not rows: every selectable topology_layout with every way a tank is entered, emitter, season, every form
of the hot-water schedule, every source of the pump's mode, and three ways the house slots are filled. Two houses a cell.
Then the review's own probes on ten houses, each with its null. An argument puts back one wrong reading at a time: apart, mode, schedule (revision 2), circuit, tempered."""
import collections, dataclasses, itertools, multiprocessing, sys
import numpy as np
from heatpump_optimizer import const as C, process_plant, pump_mode, setup_check as sc, setup_history as sh
from heatpump_optimizer.thermal_model import ThermalParameters
from rows import FORMS, KEY, evidence, plant, take
Q = sc.QUESTION
DIRECT, FOUR = C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB, C.TOPOLOGY_TWO_TANK_4WAY
PIPES = {"no_valve, no tank": dict(pipe="direct"), "no_valve, tank with probe": dict(pipe="buffer"), "no_valve, tank by volume": dict(pipe="buffer", tank="volume"), "no_valve, tank charged 15 K over the need": dict(pipe="buffer", over=15.)}
for name, kw in {"single_tank_valve": {}, "single_tank_valve, tank charged 15 K over the need": dict(over=15.), f"{DIRECT}, tank charged 15 K over the need": dict(two=True, layout=DIRECT, over=15.), "single_tank_valve, two floors": dict(two=True), DIRECT: dict(two=True, layout=DIRECT), FOUR: dict(two=True, layout=FOUR, wood=True)}.items():
    PIPES |= {f"{name}, tank with probe": dict(kw, pipe="valve"), f"{name}, tank by volume": dict(kw, pipe="valve", tank="volume")}
    if name != FOUR and "charged" not in name: PIPES[f"{name}, no tank"] = dict(kw, pipe="valve only")
AXES = {"piping": PIPES, "emitter": {"floor": {}, "radiators": dict(emitter="radiators")}, "season": {"winter": {}, "summer": dict(season="summer")},
        "schedule": {"no hot water": dict(dhw=False), **{f: dict(form=f, minimum=50., tank_loss=2., draws=False, holiday=f == "holiday") for f in FORMS}},
        "mode": {"select and duty": {}, "status sensor": dict(status=True, duty=False), "none": dict(mode=False, duty=False)},
        "house slots": {"own sensors": {}, "as the product suggests": dict(prefill=True), "one sensor on a shared return": dict(shared=True)}}


def cell(job):
    names, kw, seeds = job; kw = {**kw}; judged = collections.Counter(); asked = collections.Counter()
    for s in seeds:
        made = plant(s, **kw); want = kw["pipe"] in ("buffer", "valve")
        if kw.get("shared") and want: continue                 # a tank between: the returns are two waters, so this is no right entry
        e = evidence(made)
        got = ThermalParameters.from_config(made[0]).topology_layout; assert got == next(k for k in (DIRECT, FOUR, "single_tank_valve", "no_valve") if names[0].startswith(k)), (names, got)
        verdicts = sc.review(e); judged["n"] += 1; judged["false"] += any(v.state == Q for v in verdicts)
        for v in verdicts:
            judged[v.rule, v.state] += 1
            if v.state == Q: asked[f"{v.rule}:{'+'.join(v.roles)}"] += 1
    return names, judged, asked


def cell_named(item):
    name, kw = item; judged, asked = collections.Counter(), collections.Counter()
    for s in range(10):
        verdicts = [v for v in sc.review(evidence(plant(s, **kw))) if v.state == Q]; judged["n"] += 1; judged["false"] += bool(verdicts)
        asked.update(f"{v.rule}:{'+'.join(v.roles)}" for v in verdicts)
    return name, judged, asked


def sweep(pool, seeds=(0, 1)):
    jobs = [(tuple(n for n, _ in c), merge(c), seeds) for c in itertools.product(*(a.items() for a in AXES.values()))]
    return list(pool.imap_unordered(cell, jobs, chunksize=16))


def merge(c): return {k: v for _, kw in c for k, v in kw.items()}


PROBES = {   # the review's table, its null beside each
    "tank by volume, no valve, house slots pre-filled": dict(pipe="buffer", tank="volume", prefill=True), "  null: tank with a probe": dict(pipe="buffer", prefill=True), "  null: no tank": dict(prefill=True),
    "valve, no tank, one sensor on the shared return": dict(pipe="valve only", shared=True), "  null: no valve": dict(shared=True),
    "status sensor in the mode slot, summer, direct floor": dict(status=True, duty=False, season="summer"), "  null: duty sensor": dict(season="summer"),
    "status sensor, summer, valve": dict(pipe="valve", status=True, duty=False, season="summer"),
    "weekend window, no draws, min 50, 2 W/K": dict(form="weekend", minimum=50., tank_loss=2., draws=False), "  null: daily window": dict(form="one daily", minimum=50., tank_loss=2., draws=False),
    "weekend window, 1.5 W/K, min 50": dict(form="weekend", minimum=50., tank_loss=1.5, draws=False), "weekend window, 1.5 W/K, min 45": dict(form="weekend", minimum=45., tank_loss=1.5, draws=False),
    "valve_upper_direct_slab, own house sensors": dict(pipe="valve", two=True, layout=DIRECT), "valve_upper_direct_slab, tank charged 15 K over the need": dict(pipe="valve", two=True, layout=DIRECT, over=15.), "valve_upper_direct_slab, no tank": dict(pipe="valve only", two=True, layout=DIRECT)}


def old_apart(config, p):
    either = p.mixing_valve_mode != "none" or process_plant.buffer_presence(config, p) != process_plant.BUFFER_ABSENT
    return process_plant.Apart(either, either)


def mutate(which):
    if which == "apart": process_plant.waters_apart = old_apart
    if which == "mode": sh._declared = lambda state, options: None if state is None else state.state
    if which == "schedule": sh._asked = lambda *a: True
    if which == "circuit":
        real = sh._evidence
        sh._evidence = lambda *a, **k: dataclasses.replace(real(*a, **k), one_circuit=True)
    if which == "tempered":
        real = sh._evidence
        sh._evidence = lambda *a, **k: dataclasses.replace(real(*a, **k), loop_tempered=True)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else ""
    with multiprocessing.Pool(4, mutate, (which,)) as pool:  # the workers start fresh: each is given the mutation
        print(f"[{which or 'as designed'}] review's probes, ten houses, right entries questioned")
        for (name, _), (_, n, asked) in zip(PROBES.items(), pool.map(cell_named, PROBES.items())): print(f"  {name}: {n['false']} of {n['n']} {dict(asked) or ''}")
        cells = sweep(pool, (0,) if which not in ("", "tempered") else (0, 1))  # the fifth reading shows in the second house
    total = sum((n for _, n, _ in cells), collections.Counter())
    print(f"crossed axes: {len(cells)} cells, {total['n']} houses, right entries questioned: {total['false']}", dict(sum((a for *_, a in cells), collections.Counter())) or "")
    for i, axis in enumerate(AXES):
        by = collections.defaultdict(collections.Counter)
        for names, n, _ in cells: by[names[i]] += n
        for value, n in by.items():
            settled = {r.__name__: n[r.__name__, "fits"] for r in sc.RULES}
            print(f"  {axis} | {value} | questioned {n['false']} of {n['n']} | judged and fits: {', '.join(f'{k} {v}' for k, v in settled.items() if v)}")
