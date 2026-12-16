# Review packet #4317
head: f8be1fd20f15cd2b0fd1ec0ef121188c5df45a7d
base: 7c4763c024278bf0069601d5aa0c47791942471e

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=153703128821 success
arch-score / arch-score id=153703377383 success
budget-raise-gate / budget-raise-gate id=153703377092 success
cancel-superseded id=153702332676 success
codeql id=153703379943 skipped
codeql / Analyze (actions) id=153702934495 success
codeql / Analyze (javascript-typescript) id=153702934359 success
codeql / Analyze (python) id=153702934520 success
gate id=153704957950 failure
governance id=153703380540 skipped
governance / env-matrix id=153702934515 success
governance / instrument-self-tests id=153702934641 success
governance / policy-docs id=153702934559 success
governance / record id=153702938232 skipped
governance / wave-script id=153702934617 success
hassfest id=153703380887 skipped
hassfest / hassfest id=153702934452 success
kernel-points id=153703380535 skipped
pr-contract id=153704960516 skipped
prelude id=153702333321 success
sweep-self id=153706074657 skipped
tests id=153703380620 skipped
tests / arch-instrument id=153703629476 success
tests / briefs id=153702934720 success
tests / browser id=153703629600 success
tests / claims-autofix id=153720352015 skipped
tests / closure-scope id=153702934649 success
tests / closures id=153703629425 success
tests / closures-autofix id=153738953067 skipped
tests / coverage id=153703629560 in_progress
tests / fast (3.14, 1/4) id=153703629650 success
tests / fast (3.14, 2/4) id=153703629471 success
tests / fast (3.14, 3/4) id=153703629520 success
tests / fast (3.14, 4/4) id=153703629428 success
tests / mutation id=153702934631 success
tests / mutation-autofix id=153704192247 skipped
tests / mutation-pins id=153704190547 skipped
tests / nightly-ha id=153703632832 skipped
tests / nightly-status id=153702934699 failure
tests / replay id=153703629431 success
tests / typing id=153703629246 success
validate id=153703380853 skipped
validate / validate-hacs id=153702934518 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4317's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at f8be1fd20f15cd2b0fd1ec0ef121188c5df45a7d (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4317's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 645c8049: R11-HOTFIX-REPLAY-CYCLE-COST: R11-HOTFIX-REPLAY-CYCLE-COST resolved on origin/handoff/audit-r11-roster
NOTE body item a796b4b6: dismissed:built in this pull request
NOTE body item a796b4b6: dismissed:built in this pull request
NOTE body item 47e27e22: dismissed:one-off; p1's merge left the stale ref, and the relay deletes it with this return
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified - blind 19 (ref30 8/105, ref53 11/11; a class's clean draws, its jobs moved outside every band, refused "cannot see a 2x cycle");
             no segment of this names a program this check knows
  unverified - `draw_offenders` 10;
             no segment of this names a program this check knows
  unverified - ref47 budget 2.5006.
             no segment of this names a program this check knows
  unverified - blind 2 (ref30 2/105, ref53 0/11);
             no segment of this names a program this check knows
  unverified - `draw_offenders` 8;
             no segment of this names a program this check knows
  unverified - budgets ref30 2.4709, ref38 2.3918, ref40 2.9145, ref47 2.7567, ref53 1.4361. These are the design's figures.
             no segment of this names a program this check knows
  unverified - The 2 blind draws are ref30's own old ref31 rows (clean 1.218 and 1.229): the residual the 8 offenders already name.
             no segment of this names a program this check knows
  ok         python3 -I dev/audit/harnesses/r11_replay_cost_class_rule.py <checkout> <union.tsv>
             `dev/audit/harnesses/r11_replay_cost_class_rule.py` is in the tree at this head
  unverified python3 -m cProfile -s ncalls tests/replay.py --one tests/replay/synthetic-dhw-only.json
             python3 runs an inline script rather than a file
  unverified git archive
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/replay.py
             `tests/replay.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 7c4763c024
             `tests/closure.py` is in the tree at this head
  ok         tests/debug_collect.py
             `tests/debug_collect.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         node tools/policy/field_coverage.mjs --only replay_cuts
             `tools/policy/field_coverage.mjs` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py --apply-inert
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         tools/audit/archscore/score.py --diff 7c4763c024
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 11 resolved, 9 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/r11_replay_cost_class_rule.py b/dev/audit/harnesses/r11_replay_cost_class_rule.py
new file mode 100644
index 0000000000..189d14f9ba
--- /dev/null
+++ b/dev/audit/harnesses/r11_replay_cost_class_rule.py
@@ -0,0 +1,67 @@
+"""R11-REPLAY-COST-CLASS-RULE harness: the cost-class rule of a checkout applied to a
+draws table with post-anchor rows (the d1848e39fa harvest unioned with the checkout's
+own table), with the 3a96a0182a cut declared.
+
+    python3 dev/audit/harnesses/r11_replay_cost_class_rule.py <checkout> <union.tsv>
+
+Prints, under that checkout's own derive_cost_classes / fallback / job_cost:
+  bands, synthetic class budgets, draw_offenders count;
+  blind: per class, its clean draws graded with the job ruler moved under every band
+         (first class's jobs) or past every band (all others), counting those refused
+         "cannot see a 2x cycle" -- the max fallback's blindness (design 0dd3bbc59a s1);
+  null:  job 127046649273 at its own ruler, clean as drawn, x 14601119/13179513 (the
+         cProfile drift), x 2: its clean offenders.
+Build the union: (git show 7c4763c024:tests/replay_cost_draws.tsv; git show
+d1848e39fa:tests/replay_cost_draws.tsv | tail -n +2) | awk '!seen[$0]++'."""
+import inspect, sys
+sys.path[:0] = [f"{sys.argv[1]}/tests", f"{sys.argv[1]}/tests/hastub"]
+import replay as R
+from pathlib import Path
+
+TSV = Path(sys.argv[2])
+SYN = "synthetic-dhw-only.json"
+CUT = {"commit": "3a96a0182a", "fixture": SYN, "metric": "cpu_ratio",
+       "from": "2026-12-13T12:23:15Z", "factor": 1.0912, "evidence": "#4183"}
+cuts = tuple(R.COST_CUTS) + (() if any(c["commit"] == "3a96a0182a" for c in R.COST_CUTS) else (CUT,))
+R.COST_CUTS = cuts
+draws, created = R.cost_draws(TSV, cuts=cuts), R.cost_draw_created(TSV)
+kw = ({"created": created, "cuts": cuts}
+      if "created" in inspect.signature(R.derive_cost_classes).parameters else {})
+fixtures = sorted({f for _, f in draws})
+R.COST_RUNNER_CLASSES.clear()
+for f in fixtures:
+    bands, keyed, flat = R.derive_cost_classes(draws, f, **kw)
+    if keyed and any(keyed.values()):
+        R.COST_RUNNER_CLASSES.update(bands)
+        R.COST_CLASS_BUDGETS[f] = keyed
+    else:
+        R.COST_CLASS_BUDGETS.pop(f, None)
+    R.COST_BUDGETS[f] = {**R.COST_BUDGETS.get(f, {}), **flat}
+print("bands", {c: R.COST_RUNNER_CLASSES[c] for c in sorted(R.COST_RUNNER_CLASSES)})
+print("synthetic budgets", {c: b.get("cpu_ratio") for c, b in sorted(R.COST_CLASS_BUDGETS.get(SYN, {}).items())})
+off = (R.draw_offenders(draws, created, cuts)
+       if "created" in inspect.signature(R.draw_offenders).parameters else R.draw_offenders(draws))
+print("draw_offenders", len(off))
+rulers = R.draw_rulers(draws)
+lo = min(a for a, _ in R.COST_RUNNER_CLASSES.values())
+hi = max(b for _, b in R.COST_RUNNER_CLASSES.values())
+first = min(R.COST_RUNNER_CLASSES, key=lambda c: R.COST_RUNNER_CLASSES[c][0])
+blind = {}
+for (job, f), runs in sorted(draws.items()):
+    if f != SYN or "clean" not in runs:
+        continue
+    c = R.runner_class(SYN, rulers[job][0])
+    if c is None:
+        continue
+    moved = lo / 2 if c == first else hi * 2
+    lines = R.job_cost(SYN, runs["clean"], {}, (moved, rulers[job][1]))["clean"]
+    n, b = blind.get(c, (0, 0))
+    blind[c] = (n + 1, b + any("cannot see" in o for o in lines))
+print("blind (clean draws, refused 'cannot see') per class moved outside:",
+      {c: f"{b}/{n}" for c, (n, b) in sorted(blind.items())},
+      "total", sum(b for _, b in blind.values()))
+nj, nr = draws[("127046649273", SYN)]["clean"], rulers["127046649273"]
+print("null 127046649273 ruler", round(nr[0], 2), "class", R.runner_class(SYN, nr[0]))
+for x in (1.0, 14601119 / 13179513, 2.0):
+    o = R.job_cost(SYN, {**nj, "cpu_ratio": nj["cpu_ratio"] * x}, {}, nr)["clean"]
+    print(f"  x{x:.4f} cpu {nj['cpu_ratio'] * x:.4f}: {'CAUGHT ' + str(o) if o else 'passes'}")
diff --git a/dev/programme/delivery/4317.md b/dev/programme/delivery/4317.md
new file mode 100644
index 0000000000..be4ff4e79d
--- /dev/null
+++ b/dev/programme/delivery/4317.md
@@ -0,0 +1 @@
+- [#4317](https://github.com/tvofi/heatpump_optimizer/pull/4317) — **open**, replay cost: the nearest outer class, bounded per-class supersession and the 3a96a0182a cut (class rule p2) (R11-REPLAY-COST-CLASS-RULE)
diff --git a/tests/closures.json b/tests/closures.json
index b37f0db0c2..7b75d83ae8 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6669,6 +6669,7 @@
    "dev/audit/harnesses/r11_prompt_cache_prefix.py",
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
    "dev/audit/harnesses/r11_relay_3358_skip.py",
+   "dev/audit/harnesses/r11_replay_cost_class_rule.py",
    "dev/audit/harnesses/r11_seam_config_silent_prefill.py",
    "dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py",
    "dev/audit/harnesses/r11_seam_docs/comment_texts.py",
diff --git a/tests/replay.py b/tests/replay.py
index b9ee80957b..5e76f4334b 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -552,7 +552,14 @@ COST_BUDGETS: dict[str, dict[str, float]] = {
 #: ``cycle_cost:class_rule`` control refuses a table the rule does not
 #: return: a hand-set band or budget is red. The bands are contiguous, half
 #: open, ``[lo, hi)``; a job ruler outside all of them is graded on
-#: ``fallback_budget`` and ``runner_notice`` prints it loudly.
+#: ``fallback_budget`` and ``runner_notice`` prints it loudly. The fallback is
+#: the nearest outer class (``fallback_class``), and a borrowed budget that
+#: cannot see a 2x cycle is refused by name. The rule's bands are cut over
+#: every job's ruler; its budgets are centred on the jobs that ``superseded_jobs``
+#: leaves. The bound classes are cut from the jobs before the latest declared cut
+#: alone; a bound class's pre jobs are all superseded, or none, and all only when
+#: the geometric midpoint of its post jobs' clean draws lies inside its own
+#: projected pre span. A class with no post draw keeps its rows.
 COST_RUNNER_CLASSES: dict[str, tuple[float, float]] = {
     "ref23": (19.36, 25.63),
     "ref28": (25.63, 29.17),
@@ -565,14 +572,17 @@ COST_RUNNER_CLASSES: dict[str, tuple[float, float]] = {
 
 #: Per fixture and runner class, the budgets that differ by class, from the
 #: same rule: sqrt(2) x the geometric midpoint of the class's clean draws.
+#: Re-derived by ``derive_cost_classes`` over ``cost_draws()`` for 3a96a0182a's
+#: synthetic cut (``COST_CUTS``): the bands are unchanged and every synthetic
+#: ``cpu_ratio`` budget is its base value x 1.0912, none typed by hand.
 COST_CLASS_BUDGETS: dict[str, dict[str, dict[str, float]]] = {
-    "synthetic-dhw-only.json": {"ref23": {'cpu_ratio': 2.3796},
-                                "ref28": {'cpu_ratio': 2.0215},
-                                "ref31": {'cpu_ratio': 2.0841},
-                                "ref38": {'cpu_ratio': 2.192},
-                                "ref40": {'cpu_ratio': 2.5112},
-                                "ref47": {'cpu_ratio': 2.1188},
-                                "ref53": {'cpu_ratio': 1.316}},
+    "synthetic-dhw-only.json": {"ref23": {'cpu_ratio': 2.5966},
+                                "ref28": {'cpu_ratio': 2.2059},
+                                "ref31": {'cpu_ratio': 2.2742},
+                                "ref38": {'cpu_ratio': 2.3918},
+                                "ref40": {'cpu_ratio': 2.7402},
+                                "ref47": {'cpu_ratio': 2.3121},
+                                "ref53": {'cpu_ratio': 1.4361}},
 }
 #: Every CI draw on record: one row per job, fixture and run (``clean`` or a
 #: doubled arm) with its rulers and figures, harvested from the ``tests /
@@ -665,12 +675,35 @@ COST_CUTS: tuple[dict, ...] = (
                   "of the DHW path refines two more starts (_dhw_space_starts: the "
                   "reference thermostat's energy at 0.35x and 0.20x); warm solves keep "
                   "one start. A code cost, not a runner's: the box bounds it as CI would"},
+    {"commit": "3a96a0182a", "fixture": "synthetic-dhw-only.json", "metric": "cpu_ratio",
+      "from": "2026-12-13T12:23:15Z", "factor": 1.0912,
+      # #4183's merge (R11-HOTFIX-REPLAY-CYCLE-COST). ``from`` is the merge's
+      # time: the table's one draw before it on the new rows is main's nightly
+      # (job 150873224933). No CI pair qualifies: the pre side holds one draw
+      # in [dc0facbae7^1, 3a96a0182a), job 150873224933, not a class span. So
+      # the factor is the box arm 980d2c9e39 -> 3a96a0182a on one 4-core Linux
+      # box, as b392e366cd's. Command: `replay_draws.py interleave --pre
+      # 980d2c9e39 --post 3a96a0182a --pairs 8`. Cycle CPU (cpu_ratio x ref_ms)
+      # medians read 83.9 -> 91.6 ms. CI's ref47 reads 1.8271 before and
+      # 1.8963-2.0037 after.
+      "evidence": "the DHW solve runs the undescended all-off arm through every stage "
+                  "call, the hot-water re-plans and its published walk (_lowest_arm, "
+                  "arm_through; D0-s3-02): cProfile of the synthetic --one at "
+                  "d6c5338c25 against 3a96a0182a, arm_through and _co_optimize 48 -> 96 "
+                  "calls, simulate_step 32303 -> 46127, _dhw_build 53 -> 58; the same "
+                  "replay at 18a60ea5f6 against 689f33e265 (#3736) reads 1.0062 on the "
+                  "box, so no synthetic cut is declared for it"},
 )
 #: A class border is a gap of at least this between two consecutive job
 #: rulers. On the draws of ``COST_DRAWS`` the largest step the rule leaves
 #: inside a class is 1.70 ms (job 126631977357 to 127046649273) and the
 #: smallest it cuts is 2.10 (127046649273 to 125051003592).
 COST_CLASS_GAP_MS = 2.0
+#: The cost of the code between 7a8e1c659a and dc0facbae7^1 as one measurement:
+#: cProfile total calls of ``tests/replay.py --one tests/replay/synthetic-dhw-only.json``
+#: at dc0facbae7^1 over 7a8e1c659a, 14601119 / 13179513. Read only by
+#: ``cycle_cost:lane_prints_notice``'s null: a reading scaled by it must pass.
+COST_DRIFT_NULL = 14601119 / 13179513
 #: Fixtures the lane replays once, clean, without the three doubled-cost
 #: arms: each arm is a whole replay, and a fixture whose replay costs a large
 #: share of the lane's job time cannot be run four times inside it (the
@@ -813,16 +846,32 @@ def runner_class(name: str, ref_ms: float) -> str | None:
                  if lo <= ref_ms < hi and c in keyed), None)
 
 
-def fallback_budget(name: str) -> dict[str, float]:
-    """The budget of a ruler in no band: each metric keyed by class at its
-    largest class budget, every other metric at its one ``COST_BUDGETS``
-    value (``cycle_cost:class_rule`` refuses a metric keyed both ways). It
-    holds every clean draw of the classes, and sees a doubling of any reading
-    above half of it (``cost_offenders`` refuses a lower one by name)."""
-    keyed = COST_CLASS_BUDGETS[name]
+def fallback_class(name: str, ref_ms: float) -> str | None:
+    """The class whose budget a ruler in no band borrows: the nearest outer
+    one, the first keyed class under the lowest edge and the last at or above
+    the highest. None for a ruler inside the range but in no keyed band (a
+    hole, which ``cycle_cost:class_rule`` refuses) and for a fixture with no
+    keyed class."""
+    keyed = COST_CLASS_BUDGETS.get(name, {})
+    names = sorted((c for c in COST_RUNNER_CLASSES if c in keyed),
+                   key=lambda c: COST_RUNNER_CLASSES[c][0])
+    if not names:
+        return None
+    if ref_ms < COST_RUNNER_CLASSES[names[0]][0]:
+        return names[0]
+    return names[-1] if ref_ms >= COST_RUNNER_CLASSES[names[-1]][1] else None
+
+
+def fallback_budget(name: str, ref_ms: float) -> dict[str, float]:
+    """The budget of a ruler in no band: the nearest outer class's
+    (``fallback_class``), every other metric at its one ``COST_BUDGETS``
+    value (``cycle_cost:class_rule`` refuses a metric keyed both ways). A
+    borrowed budget that cannot see a doubling at the job's reading is refused
+    by name (``cost_offenders``); a hole has no class budget, so the keyed
+    metrics have none and ``cost_offenders`` refuses the job."""
+    borrowed = fallback_class(name, ref_ms)
     return {**COST_BUDGETS.get(name, {}),
-            **{k: max(b[k] for b in keyed.values() if k in b)
-               for b in keyed.values() for k in b}}
+            **(COST_CLASS_BUDGETS[name][borrowed] if borrowed else {})}
 
 
 def class_budget(name: str, ref_ms: float) -> tuple[dict[str, float] | None, list[str]]:
@@ -838,7 +887,7 @@ def class_budget(name: str, ref_ms: float) -> tuple[dict[str, float] | None, lis
                       "no budget is assumed"]
     runner = runner_class(name, ref_ms)
     if runner is None:
-        return fallback_budget(name), []
+        return fallback_budget(name, ref_ms), []
     return {**COST_BUDGETS.get(name, {}), **keyed[runner]}, []
 
 
@@ -918,6 +967,26 @@ def cost_draw_created(path: Path = COST_DRAWS) -> dict[str, str]:
     return {r["job"]: r["created"] for r in _draw_rows(path)}
 
 
+def _gap_groups(items: list, ruler, gap_ms: float) -> list[list]:
+    """``items`` sorted by ``ruler`` and split at every gap of at least
+    ``gap_ms`` between consecutive rulers: the one class-cutting rule."""
+    items = sorted(items, key=ruler)
+    groups = [[items[0]]]
+    for prev, cur in zip(items, items[1:]):
+        if ruler(cur) - ruler(prev) >= gap_ms:
+            groups.append([])
+        groups[-1].append(cur)
+    return groups
+
+
+def _group_bands(rs: list[list[float]]) -> list[tuple[float, float]]:
+    """The bands of classes whose sorted job rulers are ``rs``: a border is
+    the gap's midpoint, the outer edges the extreme rulers widened 5 %."""
+    edges = ([rs[0][0] * 0.95] + [(a[-1] + b[0]) / 2 for a, b in zip(rs, rs[1:])]
+             + [rs[-1][-1] * 1.05])
+    return [(round(lo, 2), round(hi, 2)) for lo, hi in zip(edges, edges[1:])]
+
+
 def cost_class_jobs(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_MS,
                     ) -> list[tuple[str, list[tuple[str, tuple[float, float], dict]]]]:
     """``name``'s jobs of ``draws`` holding a clean run, sorted by job ruler
@@ -925,14 +994,52 @@ def cost_class_jobs(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_MS,
     ``gap_ms``: (class name, [(job, rulers, runs)]), a class named ``ref`` +
     its median job ruler."""
     rulers = draw_rulers(draws)
-    jobs = sorted(((j, rulers[j], a) for (j, f), a in draws.items()
-                   if f == name and "clean" in a), key=lambda t: t[1][0])
-    groups = [[jobs[0]]]
-    for prev, cur in zip(jobs, jobs[1:]):
-        if cur[1][0] - prev[1][0] >= gap_ms:
-            groups.append([])
-        groups[-1].append(cur)
-    return [(f"ref{round(statistics.median(r for _, (r, _), _ in g))}", g) for g in groups]
+    jobs = [(j, rulers[j], a) for (j, f), a in draws.items() if f == name and "clean" in a]
+    return [(f"ref{round(statistics.median(r for _, (r, _), _ in g))}", g)
+            for g in _gap_groups(jobs, lambda t: t[1][0], gap_ms)]
+
+
+def cost_centre(vals: list[float]) -> float:
+    """sqrt(COST_DETECTION) x the geometric midpoint of ``vals`` (4 decimals):
+    the centring rule of every budget."""
+    return round(math.sqrt(COST_DETECTION * min(vals) * max(vals)), 4)
+
+
+def superseded_jobs(draws: dict, name: str, created: dict[str, str],
+                    cuts: tuple[dict, ...], gap_ms: float = COST_CLASS_GAP_MS) -> set[str]:
+    """The jobs whose rows of ``name`` a declared cut supersedes, bounded per
+    class. The anchor is the latest ``from`` of ``cuts`` for ``name``, its
+    metric the anchor cut's. The bound classes are cut (as
+    ``derive_cost_classes`` cuts) from the jobs created before the anchor
+    alone; a job created at or after it belongs to the bound class whose bound
+    band holds its ruler. A bound class's pre jobs are all superseded, or none
+    are: all, when the geometric midpoint of its post jobs' clean metric draws
+    lies inside [min, max] of its pre jobs' (``draws`` are already projected by
+    every cut). A class with no post draw keeps its rows. Job rulers are taken
+    over every row, before any skip."""
+    named = [c for c in cuts if c["fixture"] == name]
+    if not named:
+        return set()
+    anchor = max(named, key=lambda c: c["from"])
+    rulers = draw_rulers(draws)
+    jobs = [(j, rulers[j], a) for (j, f), a in draws.items() if f == name and "clean" in a]
+    pre = [t for t in jobs if created[t[0]] < anchor["from"]]
+    post = [t for t in jobs if created[t[0]] >= anchor["from"]]
+    if not pre or not post:
+        return set()
+    bound_classes = _gap_groups(pre, lambda t: t[1][0], gap_ms)
+    bound_bands = _group_bands([[t[1][0] for t in g] for g in bound_classes])
+
+    def value(t: tuple) -> float:
+        return pooled_figures(t[2]["clean"], t[1][1])[anchor["metric"]]
+
+    out: set[str] = set()
+    for g, (lo, hi) in zip(bound_classes, bound_bands):
+        vals = [value(t) for t in post if lo <= t[1][0] < hi]
+        span = [value(t) for t in g]
+        if vals and min(span) <= math.sqrt(min(vals) * max(vals)) <= max(span):
+            out |= {t[0] for t in g}
+    return out
 
 
 def level_shift_offenders(draws: dict, created: dict[str, str], name: str,
@@ -975,7 +1082,9 @@ def level_shift_offenders(draws: dict, created: dict[str, str], name: str,
 
 
 def derive_cost_classes(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_MS,
-                        metrics: tuple[str, ...] = ("cpu_ratio", "loop_cpu_ratio")):
+                        metrics: tuple[str, ...] = ("cpu_ratio", "loop_cpu_ratio"),
+                        created: dict[str, str] | None = None,
+                        cuts: tuple[dict, ...] | None = None):
     """The rule ``COST_RUNNER_CLASSES``, ``COST_CLASS_BUDGETS`` and the class-free
     budgets are cut by, over ``name``'s jobs of ``draws``:
 
@@ -987,19 +1096,20 @@ def derive_cost_classes(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_M
       the largest under ``COST_DETECTION`` x the smallest -- takes one budget;
       any other is keyed by class;
     * every budget is sqrt(COST_DETECTION) x the geometric midpoint of the
-      clean draws it holds (4 decimals), the centring rule of ``COST_BUDGETS``.
+      clean draws it holds (4 decimals), the centring rule of ``COST_BUDGETS``;
+    * the bands are cut over every job's ruler, and the budgets are centred on
+      the jobs ``superseded_jobs`` leaves (a class with none keeps all): a
+      declared cut absorbs only what its own projected pre span already read.
 
-    Returns (bands, class budgets, class-free budgets)."""
+    Returns (final bands, class budgets, class-free budgets)."""
+    created = cost_draw_created() if created is None else created
+    cuts = COST_CUTS if cuts is None else cuts
     classes = cost_class_jobs(draws, name, gap_ms)
     names = [n for n, _ in classes]
-    groups = [[(r, a) for _, r, a in g] for _, g in classes]
-    rs = [[r for (r, _), _ in g] for g in groups]
-    edges = ([rs[0][0] * 0.95] + [(a[-1] + b[0]) / 2 for a, b in zip(rs, rs[1:])]
-             + [rs[-1][-1] * 1.05])
-    bands = {n: (round(lo, 2), round(hi, 2)) for n, lo, hi in zip(names, edges, edges[1:])}
-
-    def centre(vals: list[float]) -> float:
-        return round(math.sqrt(COST_DETECTION * min(vals) * max(vals)), 4)
+    final_bands = dict(zip(names, _group_bands([[r for _, (r, _), _ in g] for _, g in classes])))
+    gone = superseded_jobs(draws, name, created, cuts, gap_ms)
+    groups = [[((r, lr), a) for j, (r, lr), a in g if j not in gone]
+              or [((r, lr), a) for _, (r, lr), a in g] for _, g in classes]
 
     def clean(group: list, key: str) -> list[float]:
         return [pooled_figures(a["clean"], lr)[key] for (_, lr), a in group]
@@ -1009,11 +1119,11 @@ def derive_cost_classes(draws: dict, name: str, gap_ms: float = COST_CLASS_GAP_M
     for key in metrics:
         every = [v for g in groups for v in clean(g, key)]
         if max(every) < COST_DETECTION * min(every):
-            flat[key] = centre(every)
+            flat[key] = cost_centre(every)
         else:
             for n, g in zip(names, groups):
-                keyed[n][key] = centre(clean(g, key))
-    return bands, keyed, flat
+                keyed[n][key] = cost_centre(clean(g, key))
+    return final_bands, keyed, flat
 
 
 def draw_rulers(draws: dict) -> dict[str, tuple[float, float]]:
@@ -1024,13 +1134,18 @@ def draw_rulers(draws: dict) -> dict[str, tuple[float, float]]:
     return {job: job_rulers(costs) for job, costs in runs.items()}
 
 
-def draw_offenders(draws: dict) -> list[str]:
+def draw_offenders(draws: dict, created: dict[str, str] | None = None,
+                   cuts: tuple[dict, ...] | None = None) -> list[str]:
     """Every job of ``draws`` graded as the lane grades it (``job_cost``): its
-    clean run within budget, and each doubled arm over it on its own metric."""
+    clean run within budget, and each doubled arm over it on its own metric.
+    A (job, fixture) row ``superseded_jobs`` names is not graded."""
     keys = {"cpu": "cpu_ratio", "memory": "peak_kib", "loop": "loop_cpu_ratio"}
+    created = cost_draw_created() if created is None else created
+    cuts = COST_CUTS if cuts is None else cuts
+    gone = {f: superseded_jobs(draws, f, created, cuts) for f in {f for _, f in draws}}
     out, rulers = [], draw_rulers(draws)
     for (job, fixture), runs in sorted(draws.items()):
-        if "clean" not in runs:
+        if "clean" not in runs or job in gone[fixture]:
             continue
         arms = {k: v for k, v in runs.items() if k != "clean"}
         got = job_cost(fixture, runs["clean"], arms, rulers[job])
@@ -1048,8 +1163,9 @@ def runner_notice(name: str, ref_ms: float) -> str | None:
             or runner_class(name, ref_ms) is not None:
         return None
     return (f"WARNING runner class unknown: {name} ref_ms {ref_ms:.4g} lies in no band "
-            f"of COST_RUNNER_CLASSES; graded on the FALLBACK budget {fallback_budget(name)} "
-            "(the largest class budget); append this job's rows to COST_DRAWS "
+            f"of COST_RUNNER_CLASSES; graded on the FALLBACK budget "
+            f"{fallback_budget(name, ref_ms)} (borrowed from class "
+            f"{fallback_class(name, ref_ms)}); append this job's rows to COST_DRAWS "
             "(tools/audit/seat/replay_draws.py) and re-derive the tables to admit it")
 
 
@@ -1355,16 +1471,20 @@ def controls() -> list[tuple[str, bool, str]]:
     # non-finite ruler has no budget.
     lo_all = min(lo for lo, _ in COST_RUNNER_CLASSES.values())
     hi_all = max(hi for _, hi in COST_RUNNER_CLASSES.values())
-    fb = fallback_budget(syn)
-    keyed_cpu = [b["cpu_ratio"] for b in COST_CLASS_BUDGETS[syn].values()]
+    by_lo = sorted(COST_CLASS_BUDGETS[syn], key=lambda c: COST_RUNNER_CLASSES[c][0])
+    first_b, last_b = (COST_CLASS_BUDGETS[syn][by_lo[0]]["cpu_ratio"],
+                       COST_CLASS_BUDGETS[syn][by_lo[-1]]["cpu_ratio"])
     some = next(a for (_, f), a in draws.items() if f == syn)["clean"]
     lines = job_cost(syn, some, {}, (lo_all / 2, some["loop_ref_ms"]))["lines"]
     banded = job_cost(syn, some, {}, (some["ref_ms"], some["loop_ref_ms"]))
+    fb = {x: fallback_budget(syn, x) for x in (lo_all / 2, hi_all, hi_all * 2)}
     res.append(("control:cycle_cost:runner_class_fallback",
-                all(class_budget(syn, x) == (fb, []) and runner_notice(syn, x)
-                    for x in (lo_all / 2, hi_all, hi_all * 2))
-                and fb["cpu_ratio"] == max(keyed_cpu)
-                and fb["loop_cpu_ratio"] == COST_BUDGETS[syn]["loop_cpu_ratio"]
+                all(class_budget(syn, x) == (fb[x], []) and runner_notice(syn, x)
+                    for x in fb)
+                and fb[lo_all / 2]["cpu_ratio"] == first_b
+                and fb[hi_all]["cpu_ratio"] == fb[hi_all * 2]["cpu_ratio"] == last_b
+                and first_b != last_b
+                and fb[hi_all]["loop_cpu_ratio"] == COST_BUDGETS[syn]["loop_cpu_ratio"]
                 and class_budget(syn, float("nan"))[0] is None
                 and any(ln.startswith("WARNING runner class unknown") for ln in lines)
                 and not any(ln.startswith("WARNING") for ln in banded["lines"]),
@@ -1393,12 +1513,91 @@ def controls() -> list[tuple[str, bool, str]]:
 
     held, over, under = (lane("127046649273", None), lane("127046649273", border + 1.0),
                          lane("127046649273", lo_all / 2))
+    # A borrowed budget that cannot see a 2x cycle is refused by name: a ref53
+    # job (kept span 0.9987-1.0325) moved under every band borrows the first
+    # class's budget, which twice its reading is under.
+    ref53_job = next(j for (j, f), _ in sorted(draws.items()) if f == syn
+                     and runner_class(syn, draw_rulers(draws)[j][0]) == "ref53")
+    loose = lane(ref53_job, lo_all / 2)
+    # The null: job 127046649273 graded through ``job_cost`` on its committed
+    # row (ruler ~50.07, class ref47). As drawn, and scaled by the cProfile
+    # drift ``COST_DRIFT_NULL``, it passes; doubled it is over.
+    nj = draws[("127046649273", syn)]["clean"]
+    nr = draw_rulers(draws)["127046649273"]
+    null = [job_cost(syn, {**nj, "cpu_ratio": nj["cpu_ratio"] * x}, {}, nr)["clean"]
+            for x in (1.0, COST_DRIFT_NULL, 2.0)]
     res.append(("control:cycle_cost:lane_prints_notice",
                 held[0] == 0 and "WARNING" not in held[1] and over[0] > 0
-                and under[0] == 0 and "WARNING runner class unknown" in under[1],
+                and under[0] == 0 and "WARNING runner class unknown" in under[1]
+                and f"borrowed from class {by_lo[0]}" in under[1]
+                and loose[0] > 0 and "cannot see" in loose[1]
+                and not null[0] and not null[1]
+                and any("cpu_ratio" in o and "over its budget" in o for o in null[2]),
                 f"failures held {held[0]}, over the ref53 border {over[0]}, unbanded "
                 f"{under[0]}; unbanded notice printed "
-                f"{'WARNING runner class unknown' in under[1]}"))
+                f"{'WARNING runner class unknown' in under[1]}; ref53 job {ref53_job} "
+                f"unbanded {loose[0]} failures, refused by name "
+                f"{'cannot see' in loose[1]}; null as drawn/x{COST_DRIFT_NULL:.4f}/x2 "
+                f"{null}"))
+    # Bounded per-class supersession, on a CONSTRUCTED table (the committed
+    # rows are all before the anchor, so a check on them would be vacuous).
+    # The cut's anchor is later than every ``COST_CUTS`` entry, so reading the
+    # module's cuts instead of the argument finds another anchor. The pre rows
+    # alone cut two bound classes: A {a1, a2} (span 1.0-1.6, border 25.5) and
+    # B {b1, b2} (span 1.0-1.1). A's post midpoint is sqrt(1.3 x 1.9) = 1.57,
+    # inside its span, so A is superseded. B's is 1.8, outside, so B is kept.
+    # p1, created at the anchor itself, is post: without it A's midpoint is
+    # 1.9, outside. a1 is a loop outlier, so budgets centred on it would key
+    # ``loop_cpu_ratio`` by class.
+    anchor = "2030-01-01T00:00:00Z"
+    cut = {"commit": "ctl", "fixture": syn, "metric": "cpu_ratio", "from": anchor,
+           "factor": 1.25, "evidence": "constructed"}
+    rows = [("a1", "2029-12-01T00:00:00Z", 20.0, 1.00, 0.5), ("a2", "2029-12-01T00:00:00Z", 21.0, 1.60, 0.1),
+            ("b1", "2029-12-01T00:00:00Z", 30.0, 1.00, 0.1), ("b2", "2029-12-01T00:00:00Z", 31.0, 1.10, 0.1),
+            ("p1", anchor, 22.5, 1.30, 0.1), ("p2", "2030-01-02T00:00:00Z", 24.0, 1.90, 0.1),
+            ("p3", "2030-01-02T00:00:00Z", 26.0, 1.80, 0.1), ("p4", "2030-01-02T00:00:00Z", 28.0, 1.80, 0.1)]
+    with tempfile.TemporaryDirectory() as td:
+        tsv = Path(td) / "draws.tsv"
+        tsv.write_text("\n".join(["\t".join(("job run event created jobname fixture arm ref_ms "
+                                              "loop_ref_ms cpu_ratio peak_kib loop_cpu_ratio").split())]
+                                 + ["\t".join(map(str, (j, 1, "push", c, "replay", syn, "clean", r,
+                                                        100.0, (v / 1.25 if c < anchor else v),
+                                                        2000.0, lv)))
+                                    for j, c, r, v, lv in rows]) + "\n")
+        sdraws, screated = cost_draws(tsv, cuts=(cut,)), cost_draw_created(tsv)
+    sup = superseded_jobs(sdraws, syn, screated, (cut,))
+    sbands, skeyed, sflat = derive_cost_classes(sdraws, syn, created=screated, cuts=(cut,))
+    sval = {j: sdraws[(j, syn)]["clean"]["cpu_ratio"] for j, *_ in rows}
+    kept = ("p1", "p2", "p3", "p4", "b1", "b2")
+    saved = (dict(COST_RUNNER_CLASSES), COST_CLASS_BUDGETS.get(syn), COST_BUDGETS.get(syn))
+    COST_RUNNER_CLASSES.clear()
+    COST_RUNNER_CLASSES.update(sbands)
+    COST_CLASS_BUDGETS[syn] = skeyed
+    COST_BUDGETS[syn] = {**saved[2], **sflat}
+    try:
+        graded = draw_offenders(sdraws, screated, (cut,))
+        outlier = {k: {**a, "clean": {**a["clean"], "loop_cpu_ratio": 0.5}} if k == ("b2", syn)
+                   else a for k, a in sdraws.items()}
+        named = draw_offenders(outlier, screated, (cut,))
+        ungated = draw_offenders(sdraws, screated, ())
+    finally:
+        COST_RUNNER_CLASSES.clear()
+        COST_RUNNER_CLASSES.update(saved[0])
+        COST_CLASS_BUDGETS[syn], COST_BUDGETS[syn] = saved[1], saved[2]
+    _, _, with_a1 = derive_cost_classes(sdraws, syn, created=screated, cuts=())
+    res.append(("control:cycle_cost:supersession",
+                sup == {"a1", "a2"}
+                and any(lo <= 20.0 < hi for lo, hi in sbands.values())
+                and sflat["cpu_ratio"] == cost_centre([sval[j] for j in kept])
+                and "loop_cpu_ratio" in sflat and "loop_cpu_ratio" not in with_a1
+                and not any(skeyed.values())
+                and not graded and not any(j in o for o in named for j in ("a1", "a2"))
+                and any("job b2 " in o for o in named)
+                and any("job a1 " in o for o in ungated)
+                and superseded_jobs(sdraws, syn, screated, ()) == set(),
+                f"superseded {sorted(sup)}; bands {sbands}; flat {sflat}, flat without the "
+                f"cut {with_a1}; graded {graded}; kept outlier named {named[:1]}; "
+                f"no anchor names a1 {ungated[:1]}"))
     # Confirmation: single CPU/loop ceiling spike recovers; persistent 2x regression fails.
     # Non-spike failures, clean passes, short doublings, zero counts, and skipped arms never confirm.
     def confirm_run(first_clean: dict, second_clean: dict | None, *,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
