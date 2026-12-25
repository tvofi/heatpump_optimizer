# The five rules of the design verdict d159b42679 on R12-SEAM-actuation-feedback part 2, over m4_solve.py's rows, main's rule against the proposal.
# The reviewer's own script and rows are on no ref; this is rebuilt from the verdict's words, on rows chosen here.
#
# Rows: `seen` (the design's 120 of m4_solve.py and 128 drawn at random, `draw`), `check` (124 others, read by revision 3 and so seen since),
#   or `unseen` (248 others, opened once, after the seen rows held).
# Settings: one (one plan for the day), mixed (a solve every 30 minutes, landing at minute 0, 10 or 20, drawn per row), ten (all at minute 10).
# Rules, per run its kWh, the kWh booked as it opens; margin: three minutes at the pump's highest draw.
#   1a  no run further from its booked than main's from its own by more than the margin
#   1b  over the runs not identical to main's the sum of the distances at most half of main's; no row's sum above main's by more than the margin
#   2   a run draws at most the larger of main's and the booked, plus the margin
#   3   starts a row at most main's, pauses included, and no run more than one above main's
#   4   the house at most 0.5 K under the plan's from the opening of a run booked at most 8 hours to the next opening; from the opening
#       of a longer one that, or no colder than main there past main's own move under another draw of the meter's noise
# One number a row (`number` of m4_solve.py), against main's: worse where it is over by more than the larger of the row's own move of main's
# under that other draw and the 95th percentile of those moves over the rows. The largest move is printed beside it.
# Runs booked over 8 hours as they open are main's rule: the rules above leave them out, and a line of their own says how they moved.
# Controls, each must fail 1b: main against itself, main without every fifth booked run, main with each run cut or stretched by up to 3 minutes (20 draws).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_bar.py [--rows seen|check] [--setting NAME] [--plant NAME] [--every N] [--bad] [--keep DIR]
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
from types import SimpleNamespace

os.environ.setdefault("ENTITY_MIN", "15")
os.environ.setdefault("ARM", "open")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_solve as solve  # noqa: E402



def draw(seed, n, long=False):
    """``n`` rows drawn at random inside what the design's own sets span: three to five runs of 1 to 4 hours, 1 to 4 hours
    apart (``long``: 3 to 10 hours, booked low, where the pump is done hours ahead of its plan); a pump of 3 to 8 kW that goes down to a fifth to a third of that and is booked at up to 60 % of it; its loop's
    gain and stop margin, the entity's step, cold or warm water at the start."""
    rng, out = random.Random(seed), []
    for i in range(n):
        name, at, runs = f"{seed}-{i}", rng.randint(2, 6), []
        for _ in range(3 if long else rng.randint(3, 5)):
            runs.append((at, rng.randint(*((12, 40) if long else (4, 16)))))
            at += runs[-1][1] + rng.randint(4, 16)
        top = round(rng.uniform(3, 8), 1)
        low = round(top * rng.uniform(*((0.1, 0.2) if long else (0.2, 0.33))), 2)
        solve.SETS[name], solve.PUMPS[name] = tuple(runs), (low, top, round(rng.uniform(low, (0.3 if long else 0.6) * top), 2))
        solve.CELLS[name] = [(round(rng.uniform(0.04, 0.25), 3), round(rng.uniform(0.5, 2.2), 2), rng.choice((0.1, 0.5)))]
        out.append((name, name, rng.choice(("ret_cold", "ret_warm")), 0))
    return out


DRAWN = {"seen": draw(1, 64) + draw(3, 64, True), "check": draw(2, 62) + draw(4, 62, True), "unseen": draw(5, 124) + draw(6, 124, True)}
#: The heating installs the rule can meet, as the plant's water (kW*min/K), its heat to the rooms (kW/K), the floor's and the room's mass (kWh/K)
#: and the house's loss (kW/K). `floor` is the design's own.
PLANTS = {"floor": (20.0, 0.5, 6.0, 4.0, 0.15), "radiators": (10.0, 0.5, 1.0, 5.0, 0.15), "buffer": (60.0, 0.5, 6.0, 4.0, 0.15),
          "zones shut": (12.0, 0.35, 6.0, 4.0, 0.15), "light house": (20.0, 0.5, 2.0, 3.0, 0.25), "heavy house": (20.0, 0.5, 12.0, 8.0, 0.1),
          "on/off": (20.0, 0.5, 6.0, 4.0, 0.15)}  # and the pump always at its highest draw
SETTINGS = {"one": None, "mixed": (0, 10, 20), "ten": (10,)}


def rows(which):
    if which != "seen":
        return DRAWN[which]
    out = [(s, p, "ret_cold", c) for s in ("4x1", "3x3") for p in ("5", "8", "6b") for c in range(12)]
    return out + [("first", p, u, c) for p in ("4", "6") for u in ("ret_cold", "ret_warm") for c in range(12)] + DRAWN["seen"]


def one(job):
    setting, arm, row = job
    asyncio.run = LOOP[0].run_until_complete if LOOP else LOOP.append(asyncio.new_event_loop()) or LOOP[0].run_until_complete
    if PLANT[0] == "on/off":
        _low, top, level = solve.PUMPS[row[1]]
        solve.PUMPS[row[1]] = top - 0.01, top, level
    phases = SETTINGS[setting]
    solve.m4.Pump.C_W, solve.m4.Pump.UA, solve.FLOOR, solve.ROOM, solve.LOSS = PLANTS[PLANT[0]]
    solve.PHASE = -1 if phases is None else random.Random(repr(row)).choice(phases)
    solve.done.ARM = arm.split("+")[0]
    solve.rate.random = SimpleNamespace(Random=lambda _seed, own=6 if "+" in arm else 5: random.Random(own))
    return setting, arm, *solve.series(row)


LOOP, PLANT, LONG = [], ["floor"], solve.done.LONG


def picked(row, only):
    return not only or any(f"|{x}|" in "|" + "|".join(map(str, row)) + "|" for x in only.split(","))


def judge(mine, main, null):
    """``{rule: [(row, run, amount over)]}`` and the sums rule 1b compares; ``left``: the same per-run rules over the runs the proposal leaves to
    main's rule, and of those that open their row, which start from main's own state, how many are not main's run to the digit."""
    bad, sums, moved = {k: [] for k in ("1a", "1b", "2", "3", "4")}, [0.0, 0.0], 0
    left = {"runs": 0, "1a": [], "2": [], "3": [], "first": 0, "first not main's": 0}
    for key, row in mine.items():
        base, margin, far = main[key], row["top"] / 20 + 1e-6, [0.0, 0.0]
        for i, (a, b) in enumerate(zip(row["runs"], base["runs"])):
            d, e = abs(a[0] - a[2]), abs(b[0] - b[2])
            if row["open"][i] > LONG:
                left["runs"] += 1
                left["first"] += i == 0
                left["first not main's"] += i == 0 and tuple(a) != tuple(b)
                for rule, over in (("1a", d - e - margin), ("2", a[0] - max(b[0], a[2]) - margin), ("3", a[1] - b[1] - 1)):
                    if over > 0:
                        left[rule].append((key, i, round(over, 2)))
                continue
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
        more = sum(a[1] - b[1] for a, b, n in zip(row["runs"], base["runs"], row["open"]) if n <= LONG)
        if more > 0:
            bad["3"].append((key, "row", more))
        for i, (c, b, n, k) in enumerate(zip(row["cold"], base["cold"], null[key]["cold"], row["open"])):
            limit = min(-0.5, b - abs(n - b)) if k > LONG else -0.5
            if c < limit - 1e-6:
                bad["4"].append((key, i, round(limit - c, 3)))
    share = sums[0] / sums[1] if moved and sums[1] else 1.0
    if share > 0.5:
        bad["1b"].append(("all", "sum", round(share, 2)))
    return bad, share, moved, left


def controls(main):
    def changed(f):
        return {k: {**r, "runs": [f(i, x, r["top"]) for i, x in enumerate(r["runs"])]} for k, r in main.items()}
    count, rng, out = itertools.count(1), random.Random(3), {}
    out["itself"] = [main]
    out["a fifth left out"] = [changed(lambda _i, x, _t: x if next(count) % 5 else [0.0, 0, *x[2:]])]
    out["3 minutes either way"] = [changed(lambda _i, x, t: [max(0.0, x[0] + rng.uniform(-t, t) / 20), *x[1:]]) for _ in range(20)]
    return {name: sum(bool(judge(m, main, main)[0]["1b"]) for m in ms) for name, ms in out.items()}, {n: len(m) for n, m in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", choices=tuple(DRAWN), default="seen")
    ap.add_argument("--setting", action="append", choices=tuple(SETTINGS))
    ap.add_argument("--plant", choices=tuple(PLANTS), default="floor")
    ap.add_argument("--every", type=int, default=1, help="each N-th row")
    ap.add_argument("--bad", action="store_true")
    ap.add_argument("--keep")
    ap.add_argument("--json")
    ap.add_argument("--only", help="rows whose name holds one of these, by commas")
    a = ap.parse_args()
    PLANT[0] = a.plant
    settings, file = a.setting or list(SETTINGS), os.path.join(a.keep or "", f"main-{a.rows}-{a.plant.replace('/', ' ')}-{a.every}.json")
    kept = json.load(open(file)) if a.keep and os.path.exists(file) else {}
    jobs = [(s, arm, r) for s in settings for arm in ("none", "none+", os.environ["ARM"]) for r in rows(a.rows)[::a.every] if picked(r, a.only) if arm == os.environ["ARM"] or s not in kept]
    got = {}
    with mp.get_context("fork").Pool(int(os.environ.get("JOBS", os.cpu_count()))) as pool:
        for s, arm, key, row in pool.imap_unordered(one, jobs, chunksize=4):
            got.setdefault((s, arm), {})[key] = json.loads(json.dumps(row))
    for s in settings:
        kept.setdefault(s, got.get((s, "none")))
        kept.setdefault(s + "+", got.get((s, "none+")))
    if a.keep and not a.only:
        json.dump(kept, open(file, "w"))
    if a.json:
        json.dump({s: got[s, os.environ["ARM"]] for s in settings}, open(a.json, "w"))
    failed = 0
    kept = {s: {k: r for k, r in (kept[s] or {}).items() if k in got[s.rstrip("+"), os.environ["ARM"]]} for s in (*settings, *(s + "+" for s in settings))}
    for s in settings:
        mine = dict(sorted(got[s, os.environ["ARM"]].items()))
        bad, share, moved, left = judge(mine, kept[s], kept[s + "+"])
        print(f"RESULT {a.rows} {a.plant} {s}: runs left to main's rule {left['runs']}: past the margin of (1a) {len(left['1a'])}, (2) {len(left['2'])}, (3) {len(left['3'])},"
              f" at most {max((h[2] for r in ('1a', '2') for h in left[r]), default=0)} kWh; {left['first']} open their row, {left["first not main's"]} of them not main's to the digit")
        red, drawn = controls(dict(sorted(kept[s].items())))
        n = sum(len(r["runs"]) for r in mine.values())
        starts = [sum(x[1] for r in rs.values() for x in r["runs"]) for rs in (mine, kept[s])]
        print(f"RESULT {a.rows} {a.plant} {s}: rows={len(mine)} runs={n} moved={moved} starts={starts[0]} main={starts[1]} share={share:.2f}"
              f" house={min(r['least'] for r in mine.values()):+.2f}..{max(r['most'] for r in mine.values()):+.2f} K")
        for rule, hits in bad.items():
            most = max((abs(h[2]) for h in hits), default=0)
            print(f"RESULT {a.rows} {a.plant} {s}: rule ({rule}) {'holds' if not hits else f'FAILS in {len(hits)}, at most {most}'}")
            failed += bool(hits)
            if a.bad:
                for key, i, by in hits:
                    print("  BAD", rule, key, i, by, mine.get(key, {}).get("runs"), "main", kept[s].get(key, {}).get("runs"))
        print(f"RESULT {a.rows} {a.plant} {s}: controls red " + ", ".join(f"{k} {v} of {drawn[k]}" for k, v in red.items()))
        for what in ("cost", "flat"):
            diff = sorted((mine[k][what] - kept[s][k][what], k) for k in mine)
            own = {k: abs(kept[s + "+"][k][what] - kept[s][k][what]) for k in mine}
            null = sorted(own.values())
            p95 = null[min(len(null) - 1, int(0.95 * len(null)))]
            worse = [(k, round(d, 2), round(own[k], 2)) for d, k in diff if d > max(own[k], p95)]
            print(f"RESULT {a.rows} {a.plant} {s}: one number a row, {'the price moving' if what == 'cost' else 'one price'}, less main's: {diff[0][0]:+.2f}..{diff[-1][0]:+.2f},"
                  f" middle {diff[len(diff) // 2][0]:+.3f}; main's moves p95 {p95:.3f}, largest {null[-1]:.3f}; rows worse: {len(worse)}{f', most {worse[-1][1]}' if worse else ''}")
            failed += bool(worse)
            if a.bad:
                print("  WORSE", worse)
        failed += sum(v < drawn[k] for k, v in red.items())
    if {"mixed", "ten"} <= set(settings):  # what the one-number rule says of main itself, solved at another minute
        x, y, null = kept["mixed"], kept["ten"], kept["ten+"]
        for what in ("cost", "flat"):
            own = {k: abs(null[k][what] - y[k][what]) for k in y}
            other = {k: max(own[k], abs(x[k][what] - y[k][what])) for k in y}
            at = lambda v: sorted(v.values())[min(len(v) - 1, int(0.95 * len(v)))]  # noqa: E731
            print(f"RESULT {a.rows} {a.plant} main itself, mixed against ten, {what}: {sum(x[k]['runs'] != y[k]['runs'] for k in y)} rows move,"
                  f" {sum(x[k][what] - y[k][what] > max(own[k], at(own)) for k in y)} are worse by the same rule")
            for s in ("mixed", "ten"):
                over = {k: round(got[s, os.environ["ARM"]][k][what] - kept[s][k][what], 2) for k in y}
                print(f"RESULT {a.rows} {a.plant} {s} {what}: worse past main's own move at another solve minute too (p95 {at(other):.2f}):",
                      {k: v for k, v in over.items() if v > max(other[k], at(other))})
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
