# The five rules of the design verdict d159b42679 on R12-SEAM-actuation-feedback part 2, over m4_solve.py's rows, main's rule against the proposal.
# The reviewer's own script and rows are on no ref; this is rebuilt from the verdict's words, on rows chosen here.
#
# Rows: `seen` (the design's 120 of m4_solve.py and 144 more, MORE below), or `check` (108 others, run once the rule was fixed).
# Settings: one (one plan for the day), mixed (a solve every 30 minutes, landing at minute 0, 10 or 20, drawn per row), ten (all at minute 10).
# Rules, per run its kWh, the kWh booked as it opens; margin: three minutes at the pump's highest draw.
#   1a  no run further from its booked than main's from its own by more than the margin
#   1b  over the runs not identical to main's the sum of the distances at most half of main's; no row's sum above main's by more than the margin
#   2   a run draws at most the larger of main's and the booked, plus the margin
#   3   starts a row at most main's, pauses included, and no run more than one above main's
#   4   the house at most 0.5 K under the plan's
# Controls, each must fail 1b: main against itself, main without every fifth booked run, main with each run cut or stretched by up to 3 minutes (20 draws).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_bar.py [--rows seen|check] [--setting NAME] [--bad] [--keep DIR]
#   --bad prints each run and row that breaks a rule; --keep DIR reuses main's rows from there.
# Exit 1 where a rule fails or a control holds.
import argparse
import asyncio
import itertools
import json
import multiprocessing as mp
import os
import random
import sys

os.environ.setdefault("ENTITY_MIN", "15")
os.environ.setdefault("ARM", "open")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_solve as solve  # noqa: E402

#: Row sets chosen here: run patterns in steps, pumps (lowest, highest, booked kW), cells (gain, stop margin, entity step).
MORE = {"mix": ((3, 6), (15, 10), (33, 4), (47, 16)), "short": ((2, 5), (13, 3), (24, 9), (45, 6), (59, 7))}
MORE_PUMPS = {"7": (1.4, 7.0, 2.4), "3": (0.8, 3.0, 1.1), "10": (2.0, 10.0, 4.0)}
MORE_CELLS = list(itertools.product((0.05, 0.1, 0.25), (0.5, 1.5), (0.1, 0.5)))
CHECK = {"late": ((4, 9), (21, 5), (36, 14)), "five": ((2, 7), (14, 6), (27, 12), (48, 4), (60, 10))}
CHECK_PUMPS = {"9": (1.8, 9.0, 2.7), "35": (0.9, 3.5, 1.6), "65": (1.1, 6.5, 3.1)}
CHECK_CELLS = list(itertools.product((0.07, 0.12, 0.22), (0.7, 1.2, 2.2), (0.1, 0.5)))
for names, pumps, cells in ((MORE, MORE_PUMPS, MORE_CELLS), (CHECK, CHECK_PUMPS, CHECK_CELLS)):
    solve.SETS.update(names)
    solve.PUMPS.update(pumps)
    solve.CELLS.update(dict.fromkeys(names, cells))
SETTINGS = {"one": None, "mixed": (0, 10, 20), "ten": (10,)}


def rows(which):
    if which == "check":
        return [(s, p, "ret_cold", c) for s in CHECK for p in CHECK_PUMPS for c in range(len(CHECK_CELLS))]
    out = [(s, p, "ret_cold", c) for s in ("4x1", "3x3") for p in ("5", "8", "6b") for c in range(12)]
    out += [("first", p, u, c) for p in ("4", "6") for u in ("ret_cold", "ret_warm") for c in range(12)]
    return out + [(s, p, u, c) for s in MORE for p in MORE_PUMPS for u in ("ret_cold", "ret_warm") for c in range(12)]


def one(job):
    setting, arm, row = job
    asyncio.run = LOOP[0].run_until_complete if LOOP else LOOP.append(asyncio.new_event_loop()) or LOOP[0].run_until_complete
    phases = SETTINGS[setting]
    solve.PHASE = -1 if phases is None else random.Random(repr(row)).choice(phases)
    solve.done.ARM = arm
    return setting, arm, *solve.series(row)


LOOP = []


def judge(mine, main):
    """``{rule: [(row, run, amount over)]}`` and the sums rule 1b compares."""
    bad, sums, moved = {k: [] for k in ("1a", "1b", "2", "3", "4")}, [0.0, 0.0], 0
    for key, row in mine.items():
        base, margin, far = main[key], row["top"] / 20 + 1e-6, [0.0, 0.0]
        for i, (a, b) in enumerate(zip(row["runs"], base["runs"])):
            d, e = abs(a[0] - a[2]), abs(b[0] - b[2])
            far[0], far[1] = far[0] + d, far[1] + e
            if tuple(a) != tuple(b):
                moved, sums[0], sums[1] = moved + 1, sums[0] + d, sums[1] + e
            if d > e + margin:
                bad["1a"].append((key, i, round(d - e - margin, 2)))
            if a[0] > max(b[0], a[2]) + margin:
                bad["2"].append((key, i, round(a[0] - max(b[0], a[2]) - margin, 2)))
            if a[1] > b[1] + 1:
                bad["3"].append((key, i, a[1] - b[1]))
        if far[0] > far[1] + margin:
            bad["1b"].append((key, "row", round(far[0] - far[1] - margin, 2)))
        more = sum(r[1] for r in row["runs"]) - sum(r[1] for r in base["runs"])
        if more > 0:
            bad["3"].append((key, "row", more))
        if row["least"] < -0.5:
            bad["4"].append((key, "row", row["least"]))
    share = sums[0] / sums[1] if moved and sums[1] else 1.0
    if share > 0.5:
        bad["1b"].append(("all", "sum", round(share, 2)))
    return bad, share, moved


def controls(main):
    def changed(f):
        return {k: {**r, "runs": [f(i, x, r["top"]) for i, x in enumerate(r["runs"])]} for k, r in main.items()}
    count, rng, out = itertools.count(1), random.Random(3), {}
    out["itself"] = [main]
    out["a fifth left out"] = [changed(lambda _i, x, _t: x if next(count) % 5 else [0.0, 0, *x[2:]])]
    out["3 minutes either way"] = [changed(lambda _i, x, t: [max(0.0, x[0] + rng.uniform(-t, t) / 20), *x[1:]]) for _ in range(20)]
    return {name: sum(bool(judge(m, main)[0]["1b"]) for m in ms) for name, ms in out.items()}, {n: len(m) for n, m in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", choices=("seen", "check"), default="seen")
    ap.add_argument("--setting", action="append", choices=tuple(SETTINGS))
    ap.add_argument("--bad", action="store_true")
    ap.add_argument("--keep")
    ap.add_argument("--json")
    ap.add_argument("--only", type=int, metavar="N", help="every N-th row, for a quick look")
    a = ap.parse_args()
    settings, file = a.setting or list(SETTINGS), os.path.join(a.keep or "", f"main-{a.rows}.json")
    kept = json.load(open(file)) if a.keep and os.path.exists(file) else {}
    jobs = [(s, arm, r) for s in settings for arm in ("none", os.environ["ARM"]) for r in rows(a.rows)[::a.only or 1] if arm != "none" or s not in kept]
    got = {}
    with mp.get_context("fork").Pool(int(os.environ.get("JOBS", os.cpu_count()))) as pool:
        for s, arm, key, row in pool.imap_unordered(one, jobs, chunksize=4):
            got.setdefault((s, arm), {})[key] = json.loads(json.dumps(row))
    for s in settings:
        kept.setdefault(s, got.get((s, "none")))
    if a.keep and not a.only:
        json.dump(kept, open(file, "w"))
    if a.json:
        json.dump({s: got[s, os.environ["ARM"]] for s in settings}, open(a.json, "w"))
    failed = 0
    kept = {s: {k: r for k, r in (kept[s] or {}).items() if k in got[s, os.environ["ARM"]]} for s in settings}
    for s in settings:
        mine = dict(sorted(got[s, os.environ["ARM"]].items()))
        bad, share, moved = judge(mine, kept[s])
        red, drawn = controls(dict(sorted(kept[s].items())))
        n = sum(len(r["runs"]) for r in mine.values())
        starts = [sum(x[1] for r in rs.values() for x in r["runs"]) for rs in (mine, kept[s])]
        print(f"RESULT {a.rows} {s}: rows={len(mine)} runs={n} moved={moved} starts={starts[0]} main={starts[1]} share={share:.2f}"
              f" house={min(r['least'] for r in mine.values()):+.2f}..{max(r['most'] for r in mine.values()):+.2f} K")
        for rule, hits in bad.items():
            most = max((abs(h[2]) for h in hits), default=0)
            print(f"RESULT {a.rows} {s}: rule ({rule}) {'holds' if not hits else f'FAILS in {len(hits)}, at most {most}'}")
            failed += bool(hits)
            if a.bad:
                for key, i, by in hits:
                    print("  BAD", rule, key, i, by, mine.get(key, {}).get("runs"), "main", kept[s].get(key, {}).get("runs"))
        print(f"RESULT {a.rows} {s}: controls red " + ", ".join(f"{k} {v} of {drawn[k]}" for k, v in red.items()))
        failed += sum(v < drawn[k] for k, v in red.items())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
