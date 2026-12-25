"""How far a solve moves for nothing: each row four times, as given, with every price one millionth up and down, and with every start
temperature one thousandth of a degree up.

spread.py run TREE COIL_ROWS OUT K/N   solve every N-th row from K on TREE, one JSON line per row and repeat
spread.py show OUT_DIR                 before.*.jsonl against head.*.jsonl: ranges, rows over 1 %, hours that change, work
"""
import glob
import json
import os
import sys
import time

if sys.argv[1] == "show":
    got = {}
    for tree in ("before", "head"):
        for path in glob.glob(os.path.join(sys.argv[2], tree + ".*.jsonl")):
            for line in open(path):
                d = json.loads(line)
                got.setdefault(d["row"], {}).setdefault(tree, {})[d["rep"]] = d
    # the one number: objective plus the priced missed hot water; the range is taken on the objective beside it
    tot = lambda d: d["obj"] + d["miss"]
    print("rows", len(got), "incomplete", [k for k, v in got.items() if any(len(v.get(t, {})) < 4 for t in ("before", "head"))])
    tally = {}
    for k in sorted(got):
        v = got[k]
        if any(len(v.get(t, {})) < 4 for t in ("before", "head")):
            continue
        cells, worse = [], ""
        for t in ("before", "head"):
            r = [v[t][i] for i in range(4)]
            objs, tots = [d["obj"] for d in r], [tot(d) for d in r]
            span, size = max(objs) - min(objs), max(1.0, abs(min(objs)))
            hours = max(sum(abs(a - b) > 0.05 for a, b in zip(r[0]["heat"], d["heat"])) for d in r[1:]) / 4
            bill = max(d["bill"] for d in r) - min(d["bill"] for d in r)
            work = sum(d["evals"] for d in r) / 4
            s = tally.setdefault((k.split(":")[0], t), dict(rows=0, over=0, spans=[], tspans=[], hours=[], evals=0.0, cpu=0.0, obj=0.0, best=0.0, held=0.0))
            s["rows"] += 1; s["over"] += span > 0.01 * size; s["spans"].append(100 * span / size); s["tspans"].append(max(tots) - min(tots)); s["hours"].append(hours)
            s["evals"] += work; s["cpu"] += sum(d["cpu"] for d in r) / 4; s["obj"] += sum(tots) / 4; s["best"] += min(tots)
            # what holding on to the plan of the solve before would leave: the running lowest of the four in their order
            s["held"] += sum(min(tots[: i + 1]) for i in range(4)) / 4
            cells.append(f"{t} total {tots[0]:.2f} obj {objs[0]:.2f} range {span:.2f} ({100 * span / size:.1f} %) total range {max(tots) - min(tots):.2f} bill {bill:.2f} hours {hours:.2f} evals {work:.0f} cpu {sum(d['cpu'] for d in r) / 4:.1f} max {max(d['cpu'] for d in r):.1f}")
        b, h = ([tot(v[t][i]) for i in range(4)] for t in ("before", "head"))
        if min(h) > max(b) + 1e-6:
            worse = " WORSE BEYOND THE SPREAD"
        elif h[0] > b[0] + 1e-6:
            worse = " higher, inside the spread"
        elif h == b:
            worse = " same"
        print(k + worse + "\n    " + "\n    ".join(cells))
    for (group, t), s in sorted(tally.items()):
        q = lambda a, p: sorted(a)[min(len(a) - 1, int(p * len(a)))]
        print(f"{group} {t}: rows {s['rows']}, objective range over 1 %: {s['over']}, range median {q(s['spans'], .5):.2f} % p90 {q(s['spans'], .9):.2f} % max {max(s['spans']):.2f} %; "
              f"total range median {q(s['tspans'], .5):.3f} max {max(s['tspans']):.2f}; hours changed median {q(s['hours'], .5):.2f} p90 {q(s['hours'], .9):.2f} max {max(s['hours']):.2f}; "
              f"evaluations a solve {s['evals'] / s['rows']:.0f}, cpu {s['cpu'] / s['rows']:.2f} s; mean total {s['obj'] / s['rows']:.2f}, best of four {s['best'] / s['rows']:.2f}, "
              f"holding the plan before {s['held'] / s['rows']:.2f}")
    sys.exit()

TREE, ROWS, OUT, PART = sys.argv[2], os.path.abspath(sys.argv[3]), os.path.abspath(sys.argv[4]), sys.argv[5]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["solve.py", "spread", TREE, ROWS, OUT]
src = open(os.path.join(HERE, "solve.py")).read()
exec(compile(src[: src.index('if what == "run":')], "solve.py", "exec"))

COMBI = dict(dhw_combi_tank_enabled=True, combi_potable_volume_l=40.0)
BASE = dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_min_temp=40.0, dhw_setpoint=55.0, dhw_windows=[(6., 9.), (17., 22.)], dhw_daily_consumption=150.0,
            mixing_valve_mode="smart_write", buffer_tank_volume=500.0, heat_loss_coefficient=0.2, max_electrical_power=6.0)
HOUSES = {"65 one zone": dict(dhw_setpoint=65.0), "65 two zones": dict(dhw_setpoint=65.0, two_zone_enabled=True), "55 outlet 50": dict(pump_max_outlet_c=50.0),
          "55 outlet 55": dict(pump_max_outlet_c=55.0), "55 buffer 50": dict(buffer_max_temp=50.0), "55 one zone": {}, "55 two zones": dict(two_zone_enabled=True)}


def combi_rows():
    for name, kw in HOUSES.items():
        for out in (-8.0, 6.0):
            for px, prices in (("flat", np.full(96, 1.0)), ("night", np.where(np.arange(96) < 32, 0.8, 1.6))):
                state = TM.ThermalState(room_temperature=21., slab_temperature=26., dhw_temperature=45., buffer_tank_temperature=45.,
                                        outdoor_temperature=out, dhw_hours_since_legionella=48.)
                yield f"combi: {name} {out:.0f} {px}", (TM.ThermalParameters(**{**BASE, **COMBI, **kw}), O.OptimizationConfig(), state, prices,
                                                        np.full(96, out), np.zeros(96), np.zeros(96), np.zeros(96)), {}, datetime(2026, 1, 15, 6)


def coil_rows():
    for kind, name, w in json.load(open(ROWS)):
        more = brought(w["add"].get("bring", ()), 96) if kind == "extra" else {}
        yield f"coil: {kind} {name}", (kind, w), more, START


def warmer(state):
    return dataclasses.replace(state, **{f.name: getattr(state, f.name) + 1e-3 for f in dataclasses.fields(state)
                                         if f.name.endswith("_temperature") and f.name != "outdoor_temperature" and isinstance(getattr(state, f.name), (int, float))})


k, n = map(int, PART.split("/"))
rows_all = [r for r in (*combi_rows(), *coil_rows()) if r[0].startswith(os.environ.get("ONLY", ""))]
with open(OUT, "w") as f:
    for name, given, more, start in rows_all[k::n]:
        for rep in range(4):
            params, cfg, state, px, ot, wi, ra, so = given if len(given) == 8 else problem(*given)
            o = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg)
            t = time.process_time()
            r = o.optimize(inputs=solve_inputs(initial_state=warmer(state) if rep == 3 else state, prices=px * (1.0, 1.000001, 0.999999, 1.0)[rep],
                                               outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start, **more))
            t = time.process_time() - t
            space = np.asarray(r.power_schedule, dtype=float)
            hot = np.asarray(r.dhw_power_schedule, dtype=float) if len(r.dhw_power_schedule or ()) else np.zeros(len(space))
            f.write(json.dumps(dict(row=name, rep=rep, obj=float(r.objective_value), miss=float(r.dhw_breach_cost), bill=float(np.sum((space + hot) * px)) / 4, cpu=t,
                                    evals=int(getattr(o, "_evaluations", 0)), heat=[round(float(v), 4) for v in space + hot])) + "\n")
            f.flush()
