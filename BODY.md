R11-REPLAY-COST-CLASS-RULE, part p2 of the approved design (design.md at 6b3d598351, `Design review: approve` at df4a1d41d2), after p1 (#4315, on main). It lands without the harvest, under the owner's D3 (i) ruling: `tests/replay_cost_draws.tsv` is unchanged.

- (A) `fallback_budget(name, ref_ms)` borrows the nearest outer class: `fallback_class` returns the first keyed class under the lowest band and the last at or above the highest. It replaces the max over the class budgets, which cannot see a 2x cycle on the slowest class once the class spread passes 2x. A borrowed budget that cannot see a doubling is refused by name in `cost_offenders`, so the job goes red.
- (B) `superseded_jobs` applies bounded per-class supersession.
  - The anchor is the latest `from` of the `cuts` argument for the fixture.
  - The bound classes are cut from the pre-anchor jobs alone, through `_gap_groups`, the one class-cutting rule `cost_class_jobs` now shares.
  - A bound class's pre rows are superseded all together or not at all: only when the geometric midpoint of its post jobs' clean draws lies inside its projected pre span.
  - `derive_cost_classes` cuts `final_bands` over every ruler and centres budgets on kept rows. `draw_offenders` skips superseded rows.
  - The two partitions are named apart at every site: `bound_classes`/`bound_bands` and `final_bands`.
- (C) The 3a96a0182a synthetic `cpu_ratio` cut, factor 1.0912 (the box arm: no CI pair has a class span in [dc0facbae7^1, 3a96a0182a)). `COST_CLASS_BUDGETS` is re-derived by `derive_cost_classes`, not typed: the bands are unchanged, and every synthetic class budget is its base value x 1.0912.

No production code changes. `custom_components/**` and `www/**` are untouched, so no D12 axis is reached and no golden moves. Both claim files are byte-identical.

## Head

Round 1 repair of the fix review `blocked f8be1fd20f15 mutation-vacuous`. The only change is the constructed table behind `cycle_cost:supersession` in `tests/replay.py` `controls()`, plus one assertion in `cycle_cost:lane_prints_notice`. Authored head `f066ed62dec2ff5d8153c6458b442da62ad290d8`, merge base 7c4763c024278bf0069601d5aa0c47791942471e; the delta to review is `f8be1fd20f...f066ed62de`.

- The table now cuts five bound classes, each with its own post set: A (post {1.3, 1.9}, gone), B (kept), C (span 1.0-1.35, post {1.0, 1.8}: geometric midpoint 1.342 is inside, the arithmetic 1.4 and the pooled post's 1.378 are outside), E (span 1.0-1.5, post {1.5}: the midpoint is the span's top edge) and D (span 1.0-1.95, post {1.0}: the bottom edge; every job of D is superseded, so D keeps both and d2 = 1.95 sets the flat budget's top).
- The cut's factor is 2.0 (was 1.25) so projecting a pre row is exact and span edges are hit to the bit. q1 sits on C's lower band edge (35.5). Gap steps of exactly 2.0 (24|26, 26|28, 28|30) must split, asserted by the bands' borders 25, 27, 29.
- `1.0 < COST_DRIFT_NULL < COST_DETECTION` is asserted in `lane_prints_notice`: the drift null must be a real perturbation.
- The (C) derivation is untouched: `git diff f8be1fd20f...HEAD -- tests/replay.py` holds no hunk outside `controls()`; `class_rule` still reads green and red under cut-factor 1.09 and ref53 1.316 (rows below). `loop_cpu_ratio` work of R11-HOTFIX-REPLAY-CYCLE-COST is not touched.

## Mutation proof

`mutant_run.py --list --diff 7c4763c024...HEAD` draws no mutant, because it skips lines under `tests/` and `dev/`. Every changed line is therefore HAND-OWED.

Each mutant was applied to a `git archive HEAD` copy of `tests/replay.py`, and `controls()` was run there. The driver stays in scratch, as a reviewer's driver does (`fixer.md` step 18). Each row is the exact one-site replacement; red controls are listed by name:

| mutant | site, replaced by | red |
|---|---|---|
| (A) back to max | `fallback_budget`'s borrowed class -> the max over class budgets | `cycle_cost:runner_class_fallback` |
| (A) below -> last | `fallback_class`: `return names[0]` -> `names[-1]` | `cycle_cost:runner_class_fallback`, `cycle_cost:lane_prints_notice` |
| m1 inside always | `if vals and min(span) <= sqrt(..) <= max(span)` -> `if vals` | `cycle_cost:supersession` |
| m2 bound over every job | `_gap_groups(pre, ..)` -> `_gap_groups(jobs, ..)` | `cycle_cost:supersession` |
| m3 per row | class-wide `out |= {..g}` -> rows within the gap of a post ruler | `cycle_cost:supersession` |
| m4 final bands from kept | `final_bands` cut after the skip, kept jobs only | `cycle_cost:supersession` |
| m5 module anchor | `[c for c in cuts ..]` -> `COST_CUTS` | `cycle_cost:supersession` |
| m7 post strict | `created >= anchor` -> `>` | `cycle_cost:supersession` |
| m7 pre inclusive | `created < anchor` -> `<=` | `cycle_cost:supersession` |
| (B) derive keeps all | `if j not in gone` -> `if True` | `cycle_cost:supersession` |
| (B) offenders keep all | drop `or job in gone[fixture]` | `cycle_cost:supersession` |

The unmutated copy reads `RED []`. The span-unprojected mutant (cost_draws projecting nothing) was run by the implementing pass: `class_rule`, `draws`, `lane_prints_notice` and `supersession` go red.

Every (B) kill runs on the constructed table inside `cycle_cost:supersession`, never on the committed table, which holds no post-anchor row (verdict note b-kills-under-d3i).
- That table has five bound classes (A-E, see `## Head`). A {a1, a2} spans 1.0-1.6 and its post midpoint is sqrt(1.3 x 1.9) = 1.57, so A is superseded. B {b1, b2} spans 1.0-1.1 and its midpoint is 1.8, so B is kept.
- The cut's anchor, 2030-01-01, is later than every module cut, which is what kills m5. Its factor is 2.0, which kills the unprojected-span mutant.
- p1, created at the anchor itself, decides A: m7 either way drops it from the post side, or moves it to the pre side.

Round 1 repair, same driver (the reviewer's `ev/mutant_driver.py` and `ev/controls_driver.py` of `verdict/4317`, run at this head; unmutated head `RED []`, cycle_cost 20 of 46 controls). Every named mutant:

| mutant | red |
|---|---|
| B-band-all (`vals` over every post job) | `cycle_cost:supersession` (C flips: pooled midpoint 1.378 is outside 1.0-1.35) |
| B-mean (arithmetic midpoint) | `cycle_cost:supersession` (C: 1.4 outside) |
| derive-fallback-empty | `cycle_cost:supersession` (flat top 1.9, not 1.95) |
| B-lo-strict / B-hi-strict | `cycle_cost:supersession` (D's and E's midpoints sit on the span edges, exact under factor 2.0) |
| B-band-lo-incl | `cycle_cost:supersession` (q1 on C's lower band edge 35.5) |
| gap-ge-gt | `cycle_cost:supersession` (borders 25, 27, 29) |
| drift-null-1 | `cycle_cost:lane_prints_notice` |
| every earlier row (A-max, A-below-last, B-inside-always, B-never, B-bound-all, B-module-anchor, B-earliest-anchor, B-post-strict, B-pre-incl, B-metric-fixed, derive-keep-all, offenders-keep-all, bands-widen, cut-factor, budget-ref53, notice-class) | unchanged; A-above-strict and A-above-none crash with `KeyError: 'cpu_ratio'`, counted killed |

Survivors, each `RED []`, judged equivalent: A-below-lte (`runner_class` owns ref == lo, so `fallback_class` never sees an edge ruler), centre-nosqrt2 (`COST_DETECTION = 2.0`, `sqrt(2 * x) * 1.0` is the same expression), cut-drop (the driver adds an unread key, not a code mutant). Carry: dismissed: equivalent mutants, no defect

Null control for the new rows: the unmutated head reads `RED []` and each row above reads red under its own mutant; had the table not distinguished a pair, the mutant would have read `RED []` as the reviewer's did at f8be1fd20f.

An earlier draft had two survivors, and both were repaired before this head:
- The added hole check survived its own null. `class_rule`'s exact re-derivation already implies every band is keyed, because the rule keys a metric for every class or for none. The check was deleted.
- `>=` -> `>` survived while p2 alone gave A the same verdict. p2 now reads 1.9.

## Null control

- The brief's null, from the committed table, inside `cycle_cost:lane_prints_notice`. Job 127046649273 (ruler 50.07, class ref47, budget 2.3121) is graded through `job_cost`:
  - as drawn, 1.5604: passes;
  - x `COST_DRIFT_NULL` (14601119 / 13179513, the cProfile drift 7a8e1c659a -> dc0facbae7^1), 1.729: passes;
  - x 2, 3.121: over its budget.
- Moving that job under every band borrows ref23 and prints the notice, and the job is held. A ref53 job (124414072168) moved under every band is refused, "cannot see a 2x cycle".
- At the merge base the same controls read green on the base tables. Base `lane_prints_notice` demanded a pass on the max fallback; the spike's table turned it red (`BLOCKED.md` of 0a21e68315).
- Goldens: no production file changed, so `GOLDEN_MODE=drift` has nothing to read. Both claim files are byte-identical: `git diff 7c4763c024...HEAD -- tests/golden/` prints nothing.

## Figures

- Finder's harness, both ends: `python3 -I dev/audit/harnesses/r11_replay_cost_class_rule.py <checkout> <union.tsv>` (harness sha1 2ae2301d1bbe). The union is the base table plus d1848e39fa's (986 rows, sha1 7a78ca3936cb), built by the harness docstring's command. Each end derives the tables under its own rule, with the 3a96a0182a cut declared.
  - base 7c4763c024:
    - blind 19 (ref30 8/105, ref53 11/11; a class's clean draws, its jobs moved outside every band, refused "cannot see a 2x cycle");
    - `draw_offenders` 10;
    - ref47 budget 2.5006.
  - head:
    - blind 2 (ref30 2/105, ref53 0/11);
    - `draw_offenders` 8;
    - budgets ref30 2.4709, ref38 2.3918, ref40 2.9145, ref47 2.7567, ref53 1.4361. These are the design's figures.
    - The 2 blind draws are ref30's own old ref31 rows (clean 1.218 and 1.229): the residual the 8 offenders already name.
  - The brief's null at both ends reads pass / pass / caught (x2 3.121 over 2.501 at base, over 2.757 at head).
- Live lane under D3 (i): the committed head tables grade the union's 72 post-anchor synthetic jobs through `job_cost`, and 28 read over.
  - `cpu_ratio`: ref28 8 and ref31 8. These are the design's 16.
  - `loop_cpu_ratio` over the flat 0.1527: ref23 12, ref28 2 and ref31 1 offender lines, 28 jobs in all. The design did not measure these: the cut is `cpu_ratio` only, so loop creep stays visible, as ruled. See Forward-carry.
  - The command is an inline `job_cost` loop over `cost_draws(union)` with `created >= 2026-12-13T12:23:15Z`.
- cProfile re-measure: `python3 -m cProfile -s ncalls tests/replay.py --one tests/replay/synthetic-dhw-only.json` on `git archive` copies, total function calls:
  - 7a8e1c659a 13207471;
  - dc0facbae7^1 (edae518476) 14621019, so x1.1070 (recorded 1.1079);
  - d6c5338c25 14708647;
  - 3a96a0182a 15589780, so x1.0599: the +6.0 % step.
  - Both drift readings pass the null: 1.5604 x 1.1079 = 1.729 < 2.3121.
- Controls: `controls()` in `tests/replay.py`, run at the head with `PYTHONPATH=tests/hastub`: 0 red, 20 `cycle_cost` controls green.
- Gate scope: `python3 tests/closure.py select --diff 7c4763c024` prints `MODE: SCOPED -- 4 script(s) run`.
  - `tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`.
  - `tests/doc_claims.py`: `ALL 473 checks PASSED`, after the 40-word comment ratchet refused two sentences at an earlier commit.
  - `tests/entities.py`: `ALL 3108 ENTITY CHECKS PASSED`.
  - `tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED`, rc 0.
  - `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `node tools/policy/field_coverage.mjs --only replay_cuts`: `read=5 ignored=1 ... refused=0`, `FIELD COVERAGE ok` at the head, with two synthetic cuts declared. This is the arm p1 left to p2. The grader is unchanged: the perturbation leaves `from` alone, so its anchor is the module's.
- `python3 tools/pr/ci_predict.py --apply-inert`: applied the harness's inert read, then `no closures, fast, governance or instrument red predicted`.
- Class enumeration (step 8): `grep -n "cycle_cost\|cpu_ratio\|fallback" tests/replay.py` returns 160 lines at the head. Dispositions:
  - fallback rule (`fallback_class`, `fallback_budget`, `class_budget`, `runner_notice`): closed by (A).
  - class tables, `COST_CUTS` and `COST_BUDGETS`: (C) re-derived; flat budgets unchanged.
  - grading through `job_cost`, `pooled_figures`, `draw_offenders` and the lane's `grade` path: these inherit (A) through `class_budget`, and (B) in `draw_offenders`.
  - the `cycle_cost:*` controls: changed as above, the rest unchanged and green.
  - `REPLAY_SIZING_DRAW` reads install-away's flat `cpu_ratio`, which is unchanged.
  - `KERNEL_ARMS`' "fallback": the process-worker fallback, another concept; no seam of this class.
- `Architecture score: dS +0.0000 NULL` (`tools/audit/archscore/score.py --diff 7c4763c024`): the scorer reads no `tests/` or `dev/` file.

## Raise justification

The synthetic class budgets rise x 1.0912, in `tests/replay.py`, not in a `*_budgets.json`, so `budget-raise-gate` does not key on them.
- The rise is the 3a96a0182a cut alone. #4183's intended all-off arm is attributed by the cProfile step (x1.0599, above) and by the box arm 980d2c9e39 -> 3a96a0182a (1.0912).
- (B) supersedes nothing at this table, so no unattributed share is absorbed.
- Under the harvest, the design measured ref23 x1.281 and ref47 x1.105, each inside its own projected pre span. ref28, ref31 and ref40 absorb nothing.

Payments tried: a cost cut for 3a96a0182a with no budget move, refused by the brief because it turns `lane_prints_notice` red; a synthetic window cut for the drift, refused because no step attributes it; the change is in `tests/replay.py` alone, so no production code exists to pay with.

Architecture score: dS +0.0000 NULL

## Red checks

- `tests / coverage-ratchet` at f8be1fd20f (run 49877014233): its log ends `Unable to download artifact(s): Artifact not found for name: coverage-json`, because `tests / coverage` of the same run was cancelled and never uploaded it. The ratchet read no coverage; the diff is `tests/replay.py` alone. Cheaper detector: none, since the failing step is the ratchet's own artifact download after an upstream cancel, and a re-run of the coverage lane at the new head produces the artifact. Standing cost of a countermeasure: none built. Carry: dismissed: cancelled upstream job, not this pull request's defect

## Forward-carry

- Under D3 (i), the live lane reads 12 ref23 synthetic jobs (2026-12-13..16, the union above) over the flat `loop_cpu_ratio` 0.1527. ref28 and ref31 read over on `cpu_ratio`. The design measured only the `cpu_ratio` residual. The bisect that attributes the ref28/ref31 residual must also take the loop-thread share. It must not re-record the flat loop budget without an attributing step (the 2026-12-16 ruling). Re-measure with the harness above, at that stage's merge base. Lands in `dev/programme/rosters/wave-r11-groups.json`, group R11-HOTFIX-REPLAY-CYCLE-COST's `brief`. Carry: R11-HOTFIX-REPLAY-CYCLE-COST

Carry 0 (item 1fc501c0): p2 of the approved design, (A) + (B) + (C) and the controls, without the harvest. Its (B) kills run on a constructed table and the partitions are named apart. Carry: dismissed: built in this pull request
Carry 1 (item c3016add): fixer-step-5, p2 carried to its own group rather than held as WIP; this pull request is that dispatch. Carry: dismissed: built in this pull request

## Friction

- fixer-step-5: contradiction: `refs/heads/handoff-wip/r11-replay-cost-class-rule` still held p1's BLOCKED commit 5161cb8d1a, which is not an ancestor of a branch cut from main. The brief's "fast-forward only" step pushes could not land there, and auto mode refused deleting the stale ref. Steps were not step-pushed; the return went to `handoff/` directly, which fast-forwards from p1's merged head. Carry: dismissed: one-off; p1's merge left the stale ref, and the relay deletes it with this return

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

