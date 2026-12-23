#!/usr/bin/env python3
"""D13.M3, the red half: which `blocked` verdicts were spent on a red check that main already carried.

Metric: `blocked` verdicts whose class statsHistogram keys `ci-red` or `introduced-red`, split by the check runs of
  the verdict's head, never by its words: `inherited` when every failed leaf check of the head, as last concluded
  before the verdict, was also failing on main, as last concluded there before the verdict.
Key of the count: a check run's name, conclusion and completion time from the API, against the verdict's time; the
  verdict's text decides only the class. Leaf = every check but the aggregates, which repeat another check's red or
  read the pull request's own body (AGG). `*_step` holds the same failed step name on both sides too, where the job
  API still serves steps: the strict arm.
Hooks: tools/audit/seat/head_ready.py class_red, the production classifier of a head's red against main's; decide, whose
  row "inherited-named" at stage `verdict` is what card C8 grades a merge verdict on, read from the baseline commit
  and from the tree; tools/policy/policy_lint.mjs --verdict-aliases (blockClassAliases) for the class word.
Population: window.json and checks.json (collect.py, collect_checks.py), merges first-parent in v10.0.0..3b7bae2f98.
Null control: the same split over the blocked verdicts of every other class.
Run (repository root): python3 dev/audit/rounds/round12/D13/s2/red_blocks.py [--perturb main-green]
  main-green: every main run reads success; inherited goes to 0.
Expected (exact): red_blocks 115, strict_inherited 20, null_other_classes_inherited_step 9. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, linux x86_64.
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

sys.path.insert(0, str(ROOT / "tools/audit/seat"))
import head_ready as HR  # noqa: E402

BASE = "3b7bae2f984dbdc4b29666e326816db30af4c2ce"


def row_r(mod):
    h = "a" * 40
    d = mod.decide(mod.Facts(h, h, required_reds={"tests": mod.INHERITED}, named=frozenset({"tests"})), "verdict")
    return f"{d.answer}/{d.cause}"


def at_baseline():
    """head_ready.py as the baseline commit holds it: the tree's tools/audit/ is main's copy by the round's set-up."""
    import types
    src = subprocess.run(["git", "show", f"{BASE}:tools/audit/seat/head_ready.py"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    mod = types.ModuleType("head_ready_base")
    sys.modules[mod.__name__] = mod
    mod.__file__ = HR.__file__
    exec(compile(src, "head_ready_base", "exec"), mod.__dict__)
    return mod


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
        red = bool(m) and HR.class_red(name, "failure", {name: "red" if m[1] else "green"}) == HR.INHERITED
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
strict = [r for r in red if kind(r[4], 2) == "inherited"]
own = {(p["pr"], v["at"]): p["verdicts"][i + 1:] for p in W["prs"] for i, v in enumerate(p["verdicts"])}
after = [next(iter(own[r[0], r[1]]), None) for r in strict]
print(f"RESULT strict_inherited={len(strict)} count\nRESULT strict_inherited_prs={len({r[0] for r in strict})} count")
print(f"RESULT strict_share_of_red={len(strict) / len(red):.3f} ratio")
print(f"RESULT strict_next_verdict_merge={sum(bool(a) and ' merge ' in a['first'] for a in after)} count")
print(f"RESULT strict_next_verdict_same_head={sum(bool(a) and r[3] in a['first'] for a, r in zip(after, strict))} count")
sd = Counter(r[1][:10] for r in strict)
print(f"RESULT strict_days={len(sd)} count\nRESULT strict_drop_largest_day={len(strict) - max(sd.values(), default=0)} count")
print(f"  strict by day: {dict(sorted(sd.items()))}")
print(f"RESULT named_inherited_at_verdict_baseline={row_r(at_baseline())} answer")
print(f"RESULT named_inherited_at_verdict_tree={row_r(HR)} answer")
print(f"RESULT inherited_prs={len({r[0] for r in inh})} count")
print(f"RESULT inherited_share_of_blocked={len(inh) / len(rows):.3f} ratio")
print(f"RESULT inherited_by_class={dict(Counter(r[2] for r in inh))} count")
print("inherited, by check:", dict(Counter(x[0] for r in inh for x in r[4]).most_common(12)))
print("no leaf red, pull requests:", " ".join(f"#{r[0]}" for r in red if not r[4]))
day = Counter(r[1][:10] for r in inh)
print(f"RESULT inherited_days={len(day)} count\nRESULT inherited_drop_largest_day={len(inh) - max(day.values(), default=0)} count")
for r in inh:
    print(f"  #{r[0]} {r[1]} {r[2]} {[x[0] for x in r[4]]}")
print(f"RESULT thread_factor={(time.process_time() - t0 + 1e-9) / (time.thread_time() - c0 + 1e-9):.2f} ratio")
print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
