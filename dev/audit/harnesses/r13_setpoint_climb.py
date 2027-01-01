"""Closed loop of the power-feedback law on a flow set-point (#5064): ``tests/plants.py``'s ``_sc_loop`` over a grid of pumps.

    python3 dev/audit/harnesses/r13_setpoint_climb.py [--tree DIR] [--label L] [--grid cycle|size|houses] [k=v ...]

``--tree`` runs another checkout's ``custom_components`` under this tree's plant, so releases compare on one physics. ``size``
is steps 0.1 to 2 K by sensors in tenths and whole degrees by plans 0.5 to 4 kW, with and without a minimum power;
``cycle`` is pumps that stop 0.5 to 4 K over the set-point. ``houses`` is 9216 pumps, sensors, plans and histories;
``--sample N`` takes N of them, ``--out`` keeps the figures and ``--against`` judges them by three rules on another tree's. ``k=v`` overrides ``_sc_loop``'s arguments; alone, one case.
"""
import argparse, ast, itertools, json, math, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
ap = argparse.ArgumentParser()
ap.add_argument("--tree", default=str(ROOT))
ap.add_argument("--label", default="")
ap.add_argument("--grid", choices=("cycle", "size", "houses"))
ap.add_argument("--sample", type=int, default=0)
ap.add_argument("--unread", type=float, help="houses: no hysteresis is read and the lift is configured this much off, K")
ap.add_argument("--out")
ap.add_argument("--against")
ap.add_argument("case", nargs="*")
args = ap.parse_args()
TREE = Path(args.tree).resolve()
sys.path[:0] = [str(TREE / d) for d in ("custom_components", "tests/hastub", "tests")]
import plants  # noqa: E402  the tree's own fixtures, which match its production

if not Path(plants._fb_pa.__file__).is_relative_to(TREE):
    sys.exit(f"the arbiter under test is not --tree's: {plants._fb_pa.__file__}")
# This tree's plant in every tree, so releases differ in the law alone.
_SRC = (ROOT / "tests/plants.py").read_text()
_LOOP = next(n for n in ast.parse(_SRC).body if getattr(n, "name", "") == "_sc_loop")
exec(compile(ast.Module([_LOOP], []), "_sc_loop", "exec"), plants.__dict__.setdefault("math", math) and plants.__dict__)

GRIDS = {
    "size": [dict(step=s, sensor=r, plan=p, low=m, pmin=max(m, 0.2), top=6.0, load=4 * p + 4, bias=b, kw=max(p, 0.53)) for s, r, p, m, b in
             itertools.product((0.1, 0.5, 1.0, 2.0), (0.1, 1.0), (0.5, 1.0, 2.0, 4.0), (0.0, 0.53), (0.0, 0.5))],
    "cycle": [dict(step=s, stop_k=k, start_k=1.0, **x) for s, k, x in itertools.product((0.1, 0.5, 1.0, 2.0), (0.5, 1.0, 2.0, 4.0), (
        dict(plan=0.5, load=4), dict(plan=0.5, load=8, bias=0.5), dict(plan=2, load=8)))],
}


BEFORE = {"heating": {}, "hot water": {"hot": 15}, "a stop": {"kill": 20}, "a restart": {"reboot": 20}, "0 kW 1 min": {"dark": (20,)},
          "0 kW 6 min": {"dark": tuple(range(20, 26))}}
CELLS = [(f"step {s} sensor {r} offset {b} stop {k} min {m} plan {p} after {n}",
          dict(step=s, sensor=r, bias=b, stop_k=k, start_k=min(k, 2.0), low=m, pmin=m, plan=p, load=6.0, kw=max(m, 1.0), hours=2.0, top=4.0, **e))
         for s, r, b, k, m, p, (n, e) in itertools.product((0.1, 0.5, 1.0, 2.0), (0.1, 1.0), (-0.5, 0.0, 0.5, 0.8, 1.0, 1.4),
                                                          (0.5, 2.0, 4.0, 8.0), (0.5, 1.0), (0.0, 0.5, 1.5, 3.0), BEFORE.items())]


def cell(named):
    name, case = named
    if args.unread is not None:
        case = {**case, "hyst": False, "lift": max(0.5, case["start_k"] + 0.5 + args.unread)}
    r = plants._sc_loop(**case)
    hot = case.get("hot", 0)
    return name, [round(r["kw"] * case["hours"], 3), round(r["starts"] * case["hours"]), max(x[3] for x in r["rows"][hot:])]


def judge(mine, base):
    """Per rule: how many cells break it, by how much on the worst, and that cell."""
    both = [n for n in mine if n in base]
    for rule, over in (("energy, kWh", lambda a, b: a[0] - b[0] - 0.05), ("starts", lambda a, b: a[1] - b[1]),
                       ("ceiling", lambda a, b: a[2] - b[2] if a[2] >= 55.0 else 0)):
        broken = sorted(((over(mine[n], base[n]), n) for n in both if over(mine[n], base[n]) > 0), reverse=True)
        print(f"{rule}: {len(broken)} of {len(both)} break it" + "".join(f"\n    {d:+.2f} {n}: {mine[n]} against {base[n]}" for d, n in broken[:6]))


def line(case):
    r = plants._sc_loop(**case)
    return (f"{args.label}{' '.join(f'{k}={v}' for k, v in case.items())}: first hour {r['first']:.2f} kWh, mean {r['kw']:.2f} kW, "
            f"top {r['top']:.2f}, starts/h {r['starts']:.1f}, writes/h {r['writes']:.0f}")


if __name__ == "__main__":
    extra = {k: tuple(map(float, v.split(","))) if k == "outage" else float(v) for k, v in (a.split("=") for a in args.case)}
    if args.grid == "houses":
        cells = random.Random(1).sample(CELLS, args.sample) if args.sample else CELLS
        with ProcessPoolExecutor() as pool:
            got = dict(pool.map(cell, cells, chunksize=8))
        if args.out:
            Path(args.out).write_text(json.dumps(got))
        if args.against:
            judge(got, json.loads(Path(args.against).read_text()))
        sys.exit()
    with ProcessPoolExecutor() as pool:
        for text in pool.map(line, [{**c, **extra} for c in GRIDS[args.grid]] if args.grid else [extra]):
            print(text, flush=True)
