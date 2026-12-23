#!/usr/bin/env python3
"""D13.M3, the red half: which `blocked` verdicts were spent on a red check that main already carried.

Metric: `blocked` verdicts whose class statsHistogram keys `ci-red` or `introduced-red`, split by the check runs of
  the verdict's head, never by its words: `inherited` when every failed leaf check of the head, as last concluded
  before the verdict, was also failing on main, as last concluded there before the verdict.
Key of the count: a check run's name, conclusion and completion time from the API, against the verdict's time; the
  verdict's text decides only the class. Leaf = every check but the aggregates, which repeat another check's red or
  read the pull request's own body (AGG). `*_step` holds the same failed step name on both sides too, where the job
  API still serves steps: the strict arm.
Hooks: tools/policy/policy_lint.mjs --verdict-aliases (blockClassAliases) for the class; bus/merge rule C8 is the
  rule that turns the red into `blocked`.
Population: window.json and checks.json (collect.py, collect_checks.py), merges first-parent in v10.0.0..3b7bae2f98.
Null control: the same split over the blocked verdicts of every other class.
Run (repository root): python3 dev/audit/rounds/round12/D13/s2/red_blocks.py [--perturb main-green|drop-<class>]
  main-green: every main run reads success; inherited goes to 0.
Expected: exact, counts only; see REPORT.md. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, linux x86_64.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import json, re, subprocess, sys, time
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
W = json.loads((HERE / "window.json").read_text())
C = json.loads((HERE / "checks.json").read_text())
ALIASES = json.loads(subprocess.run(["node", "tools/policy/policy_lint.mjs", "--verdict-aliases"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
ARM = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
BLOCKED = re.compile(r"^Fix review:\s+blocked\s+([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*)\s*:)?")
AGG = re.compile(r"^(gate|pr-contract.*|budget-raise-gate.*|.*nightly-status|review-gate.*)$")
RED = ("ci-red", "introduced-red")
BAD = ("failure", "timed_out")

main = defaultdict(list)  # check name -> [(completed, red, steps)]
for rs in C["main"].values():
    for name, concl, at, steps in rs:
        main[name].append((at, concl in BAD and ARM != "main-green", steps))
for v in main.values():
    v.sort(key=lambda r: r[0])


def main_state(name, at):
    rows = main.get(name, [])
    i = bisect_right([r[0] for r in rows], at)
    return rows[i - 1] if i else None


def split(head, at):
    """The head's failed leaf checks before `at`, each with whether main carried it."""
    last = {}
    for name, concl, t, steps in C["heads"].get(head, []):
        if t <= at and not AGG.match(name) and (name not in last or t > last[name][0]):
            last[name] = (t, steps)
    out = []
    for name, (_t, steps) in last.items():
        m = main_state(name, at)
        red = bool(m and m[1])
        same = red and (steps is None or m[2] is None or bool(set(steps) & set(m[2])) and set(steps) <= set(m[2]))
        out.append((name, red, same))
    return out


rows = []
for p in W["prs"]:
    for v in p["verdicts"]:
        m = BLOCKED.match(v["first"])
        if m:
            word = m[2] or "other"
            rows.append((p["pr"], v["at"], ALIASES.get(word, word), m[1], split(m[1], v["at"])))


def kind(sp, i=1):
    return "no_leaf_red" if not sp else "inherited" if all(x[i] for x in sp) else "mixed" if any(x[i] for x in sp) else "own"


red = [r for r in rows if r[2] in RED]
rest = [r for r in rows if r[2] not in RED]
t0, c0 = time.process_time(), time.thread_time()
for name, pop in (("red", red), ("null_other_classes", rest)):
    k, s = Counter(kind(r[4]) for r in pop), Counter(kind(r[4], 2) for r in pop)
    print(f"RESULT {name}_blocks={len(pop)} count")
    for x in ("inherited", "mixed", "own", "no_leaf_red"):
        print(f"RESULT {name}_{x}={k[x]} count")
    print(f"RESULT {name}_inherited_step={s['inherited']} count")
inh = [r for r in red if kind(r[4]) == "inherited"]
print(f"RESULT inherited_prs={len({r[0] for r in inh})} count")
print(f"RESULT inherited_share_of_blocked={len(inh) / len(rows):.3f} ratio")
print(f"RESULT inherited_by_class={dict(Counter(r[2] for r in inh))} count")
print("inherited, by check:", dict(Counter(x[0] for r in inh for x in r[4]).most_common(12)))
print("no leaf red, pull requests:", " ".join(f"#{r[0]}" for r in red if not r[4]))
week = Counter(r[1][:7] + ("a" if r[1][8:10] < "16" else "b") for r in inh)
print("inherited by half month:", dict(sorted(week.items())))
if len(week) >= 1:
    print(f"RESULT inherited_drop_largest_half_month={len(inh) - max(week.values())} count")
day = Counter(r[1][:10] for r in inh)
print(f"RESULT inherited_days={len(day)} count\nRESULT inherited_drop_largest_day={len(inh) - max(day.values(), default=0)} count")
for r in inh:
    print(f"  #{r[0]} {r[1]} {r[2]} {[x[0] for x in r[4]]}")
print(f"RESULT thread_factor={(time.process_time() - t0 + 1e-9) / (time.thread_time() - c0 + 1e-9):.2f} ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
