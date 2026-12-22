#!/usr/bin/env python3
"""Per dimension, the least examined / universe over the steps its finder reports carry (a lead for 0018's `coverage`).

Usage: python3 -I dev/audit/rounds/round12/evaluation/coverage_read.py --repo . --ref <graded sha> --round 11 [--steps]
Reads every dev/audit/rounds/round<N>/reports-B*.json at --ref (git only). Each report's `coverage` rows carry `step`,
`examined`, `universe`, `not_reached` and the `enumerator` that printed the universe (COMMON.md's denominator rule). A step's
figure is the sum of examined over the sum of universe across the rows that report it. A step reported by two seats over
one universe sums to no union, so the row count is printed beside any step reported more than once.
One line per dimension: the least step figure, the step count, and each step below 1.
With --steps, every step dev/audit/config/rotation.json lists at --ref (the brief's numbered method steps, which
tools/policy/check-wave-script.mjs holds equal to the briefs) is counted, and a step no row reports prints `(no row)` and
counts 0, as 0018 section 2 counts a step reporting none and a dimension not run.
A lead, never the term: no tracked enumerator of 0018 aggregates the rows, and the planted-defect control that the declared
universe is the natural one is not read here.
Null control: a report set whose every row has examined equal to universe prints least=1.000 for every dimension.
"""
import argparse, collections, json, re, subprocess


def git(repo, *a):
    r = subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def step_key(st):
    m = re.search(r"\.M(\d+)$", st)
    return int(m.group(1)) if m else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--ref", default="HEAD")
    ap.add_argument("--round", type=int, required=True)
    ap.add_argument("--steps", action="store_true")
    a = ap.parse_args()
    base = f"dev/audit/rounds/round{a.round}/"
    files = [f for f in (git(a.repo, "ls-tree", "-r", "--name-only", a.ref, base) or "").split()
             if re.fullmatch(re.escape(base) + r"reports-B\d+\.json", f)]
    agg = collections.defaultdict(lambda: [0, 0, 0, 0])
    for f in sorted(files):
        j = json.loads(git(a.repo, "show", f"{a.ref}:{f}"))
        reps = j if isinstance(j, list) else j.get("reports", j)
        reps = list(reps.values()) if isinstance(reps, dict) else reps
        for r in reps:
            for c in r.get("coverage") or []:
                d = c["step"].split(".")[0]
                s = agg[(d, c["step"])]
                s[0] += c.get("examined") or 0
                s[1] += c.get("universe") or 0
                s[2] += len(c.get("not_reached") or [])
                s[3] += 1
    by = collections.defaultdict(dict)
    for (d, st), v in agg.items():
        by[d][st] = v
    if a.steps:
        rot = json.loads(git(a.repo, "show", f"{a.ref}:dev/audit/config/rotation.json") or "{}")
        for d, entry in rot.items():
            if d.startswith("_") or not isinstance(entry, dict):
                continue
            steps = entry.get("steps") or []
            if not steps:
                print(f"{d}\tsteps unread")
                continue
            by.setdefault(d, {})
            for m in steps:
                by[d].setdefault(f"{d}.{m}", [0, 0, 0, 0])
    ratio = lambda v: v[0] / v[1] if v[1] else 0.0
    order = sorted(by, key=lambda x: (len(x), x))
    for d in order:
        least = min(ratio(v) for v in by[d].values())
        below = [f"{st} {v[0]}/{v[1]}" + (f" ({v[3]} rows)" if v[3] > 1 else "") + (" (no row)" if v[3] == 0 else "")
                 for st, v in sorted(by[d].items(), key=lambda kv: step_key(kv[0])) if v[0] < v[1] or not v[1]]
        twice = [st for st, v in by[d].items() if v[3] > 1]
        print(f"{d}\tleast={least:.3f}\tsteps={len(by[d])}\tbelow_1: {'; '.join(below) or '-'}"
              + (f"\treported_twice: {','.join(sorted(twice, key=step_key))}" if twice else ""))
    print(f"DIMENSIONS {len(order)} ROWS {sum(v[3] for d in by for v in by[d].values())}")


if __name__ == "__main__":
    main()
