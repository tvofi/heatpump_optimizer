"""R11-REPLAY-COST-CLASS-RULE harness: the cost-class rule of a checkout applied to a
draws table with post-anchor rows (the d1848e39fa harvest unioned with the checkout's
own table), with the 3a96a0182a cut declared.

    python3 dev/audit/harnesses/r11_replay_cost_class_rule.py <checkout> <union.tsv>

Prints, under that checkout's own derive_cost_classes / fallback / job_cost:

  bands, synthetic class budgets, draw_offenders count;

  blind: per class, its clean draws graded with the job ruler moved under every band
         (first class's jobs) or past every band (all others), counting those refused
         "cannot see a 2x cycle" -- the max fallback's blindness (design 0dd3bbc59a s1);

  null:  job 127046649273 at its own ruler, clean as drawn, x 14601119/13179513 (the
         cProfile drift), x 2: its clean offenders.
Build the union: (git show 7c4763c024:tests/replay_cost_draws.tsv; git show
d1848e39fa:tests/replay_cost_draws.tsv | tail -n +2) | awk '!seen[$0]++'."""
import inspect, sys
sys.path[:0] = [f"{sys.argv[1]}/tests", f"{sys.argv[1]}/tests/hastub"]
import replay as R
from pathlib import Path

TSV = Path(sys.argv[2])
SYN = "synthetic-dhw-only.json"
CUT = {"commit": "3a96a0182a", "fixture": SYN, "metric": "cpu_ratio",
       "from": "2026-12-13T12:23:15Z", "factor": 1.0912, "evidence": "#4183"}
cuts = tuple(R.COST_CUTS) + (() if any(c["commit"] == "3a96a0182a" for c in R.COST_CUTS) else (CUT,))
R.COST_CUTS = cuts
draws, created = R.cost_draws(TSV, cuts=cuts), R.cost_draw_created(TSV)
kw = ({"created": created, "cuts": cuts}
      if "created" in inspect.signature(R.derive_cost_classes).parameters else {})
fixtures = sorted({f for _, f in draws})
R.COST_RUNNER_CLASSES.clear()
for f in fixtures:
    bands, keyed, flat = R.derive_cost_classes(draws, f, **kw)
    if keyed and any(keyed.values()):
        R.COST_RUNNER_CLASSES.update(bands)
        R.COST_CLASS_BUDGETS[f] = keyed
    else:
        R.COST_CLASS_BUDGETS.pop(f, None)
    R.COST_BUDGETS[f] = {**R.COST_BUDGETS.get(f, {}), **flat}
print("bands", {c: R.COST_RUNNER_CLASSES[c] for c in sorted(R.COST_RUNNER_CLASSES)})
print("synthetic budgets", {c: b.get("cpu_ratio") for c, b in sorted(R.COST_CLASS_BUDGETS.get(SYN, {}).items())})
off = (R.draw_offenders(draws, created, cuts)
       if "created" in inspect.signature(R.draw_offenders).parameters else R.draw_offenders(draws))
print("draw_offenders", len(off))
rulers = R.draw_rulers(draws)
lo = min(a for a, _ in R.COST_RUNNER_CLASSES.values())
hi = max(b for _, b in R.COST_RUNNER_CLASSES.values())
first = min(R.COST_RUNNER_CLASSES, key=lambda c: R.COST_RUNNER_CLASSES[c][0])
blind = {}
for (job, f), runs in sorted(draws.items()):
    if f != SYN or "clean" not in runs:
        continue
    c = R.runner_class(SYN, rulers[job][0])
    if c is None:
        continue
    moved = lo / 2 if c == first else hi * 2
    lines = R.job_cost(SYN, runs["clean"], {}, (moved, rulers[job][1]))["clean"]
    n, b = blind.get(c, (0, 0))
    blind[c] = (n + 1, b + any("cannot see" in o for o in lines))
print("blind (clean draws, refused 'cannot see') per class moved outside:",
      {c: f"{b}/{n}" for c, (n, b) in sorted(blind.items())},
      "total", sum(b for _, b in blind.values()))
nj, nr = draws[("127046649273", SYN)]["clean"], rulers["127046649273"]
print("null 127046649273 ruler", round(nr[0], 2), "class", R.runner_class(SYN, nr[0]))
for x in (1.0, 14601119 / 13179513, 2.0):
    o = R.job_cost(SYN, {**nj, "cpu_ratio": nj["cpu_ratio"] * x}, {}, nr)["clean"]
    print(f"  x{x:.4f} cpu {nj['cpu_ratio'] * x:.4f}: {'CAUGHT ' + str(o) if o else 'passes'}")
