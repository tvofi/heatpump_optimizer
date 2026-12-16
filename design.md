# Design: R11-REPLAY-COST-CLASS-RULE — the replay cycle-cost class rule

Base `ed8258cbcfa9aec655f749244a0d218d11e0afd2` (no predecessor: `After: none`). Measured on the stopped fixer's
spike head `d1848e39fa` (reached from `0a21e68315`), which is base + the 3a96a0182a cut + 73 CI jobs of
2026-12-13..16; second stop `213c43c3ed`. The spike scripts are not committed. They are reproduced below by the
commands the fixer re-runs.

## 1. Cause (measured at d1848e39fa)
- **The fallback is blind on slow classes.** `fallback_budget` grades a ruler outside every band on the largest class
  budget. Classes exist because synthetic `cpu_ratio` spans more than 2x across runners. Once the spread between class
  budgets passes 2x, the largest budget can no longer see a 2x cycle on the lowest classes. At the spike tables (ref24
  3.3251 … ref53 1.4361):
  - every class's jobs graded on the max fallback: ref47 35/69 and ref53 11/11 clean draws read "cannot see a 2x cycle";
  - this is `control:cycle_cost:lane_prints_notice` red. Job 127046649273 has clean 1.5604, under the floor 1.6626.
  This is not drift: no single budget can do the job once the spread is over 2x.
- **The gap rule merges classes when old draws stay.** Base rows ∪ spike rows (986 rows, 248 jobs) under the
  unchanged rule merge ref23/28/31 into ref30 (19.36–35.81), and `draw_offenders` reads 10 (job 124914706691 …). The
  fixer's way out was to retire "pre-2026-11-12 rows of classes below 35.81 ms". That date and that ruler cut-off were
  set by hand, so `cycle_cost:class_rule` cannot re-derive them.

## 2. Owning seam
`tests/replay.py` owns the whole rule: tables, `cost_draws`, `derive_cost_classes`, `fallback_budget`,
`class_budget`, `runner_notice`, `draw_offenders` and the `cycle_cost:*` controls. It is the only owner.
`tests/seam_map.json` maps coordinator units only, so it names no seam here.

The callers only read the rule:
- `tools/audit/seat/replay_draws.py`: `grade`, `shift`, `window_grade`;
- `tools/policy/field_coverage.mjs`: the verdict of `REPLAY_CUTS`.

No production code changes. `custom_components/**` and `www/**` are untouched, so no D12 axis is reached. Null
control: the goldens are byte-identical.

## 3. Shape
**(A) Fallback = the nearest outer class.**
- Signature change: `fallback_budget(name, ref_ms)`. Bands are contiguous, so a ruler in no band lies either under the
  lowest edge or at or above the highest. Under the lowest edge it takes the first class's budget; at or above the
  highest it takes the last class's.
- `class_budget` passes the ruler through. `runner_notice` keeps its WARNING and names the borrowed class instead of
  "the largest class budget".
- Invariant: an unbanded job is graded on the class whose figures sit next to its ruler. When the borrowed budget
  cannot see 2x, `cost_offenders` refuses it by name ("cannot see a 2x cycle"). The run goes loud and red; it never
  passes quietly.

**(B) Superseded draws leave the derivation by rule.**
- `COST_DRAWS` stays append-only.
- The anchor for each fixture is the latest `from` in that fixture's `COST_CUTS`.
- A (job, fixture) row created before its anchor is *superseded* when some clean job of the same fixture created at or
  after the anchor has a job ruler less than `COST_CLASS_GAP_MS` from its own.
- `derive_cost_classes` and `draw_offenders` skip superseded rows. They compute job rulers **before** skipping, over
  every row of the job (`draw_rulers` on the full map). Skipping first, at spike d1848e39fa, rules job 125652838863 on
  its owner run alone and adds a loop offender (control below).
- `cost_draws` keeps its return shape, and `cost_draws(cuts=())`, which `level_shift_offenders` reads, stays the table
  as recorded.
- The anchor is read from the module's `COST_CUTS`.

Effect: draws re-centre only once an attributed cut is declared. A drift with no attributing step moves nothing until
a bisect attributes something, which is the owner's 2026-12-16 condition applied by the code. The rows a cut does not
supersede are still projected by its factor.

**(C) The 3a96a0182a cut** (synthetic-dhw-only.json, `cpu_ratio`, `from` = the merge time 2026-12-13T12:23:15Z). The
factor follows the precedent rule: CI's own geometric-midpoint ratio in a class drawn on both sides of `from` (the
2c84a85c8c/689f33e265/8a3ed5e2e8 method, over harvested main nightly draws). The box interleave (`replay_draws.py
interleave`, 1.0912) is used only where CI has no pair, as for b392e366cd. The commit message states which one applies.

**Data flow.** Before: rows → projected by every cut → gap classes → budgets; unbanded → max. After: rows → projected →
superseded rows skipped (rulers taken over all rows) → gap classes → budgets; unbanded → the adjacent outer class.

**Measured result of (A)+(B), applied to both fixtures at the spike** (sel 92 jobs):
- bands ref24 ref31 ref34 ref38 ref41 ref46 ref50 ref53;
- synthetic budgets 3.3251 3.2578 3.0025 2.3918 3.1879 2.7567 2.2067 1.4361;
- install-away flat `cpu_ratio` 1050.4062, `loop_cpu_ratio` 0.2501;
- `draw_offenders` 0 and `level_shift_offenders` 0;
- edge classes moved outside the bands (ref24 to lo/2, ref53 to 2·hi): 0 blind under (A), 11/11 for ref53 under max.

Single-job classes (ref41, ref50) are what the rule returns, so they are not tuned. Their margin is exactly √2 each way.

## 4. Null control the brief names (lands in `control:cycle_cost:lane_prints_notice`)
Job 127046649273 (ruler 50.07, class ref50 after (B); ref47 at the spike):
- as drawn: passes;
- clean × the measured drift: passes;
- clean × 2: `cpu_ratio 3.121 over its budget 2.207`.

At the spike's tables the result is the same against ref47's 2.5006.

The drift factor is a recorded measurement, not a budget. It is the cProfile total-call ratio 14601119 / 13179513 =
1.1079 (7a8e1c659a → dc0facbae7^1, `tests/replay.py --one tests/replay/synthetic-dhw-only.json`), committed with its
two commits and the command. It feeds only this null.

The control's other legs:
- held at its own ruler;
- moved over the ref53 border: red (unchanged);
- the first class's jobs moved under the lowest edge and the last class's moved to the highest edge: notice printed,
  clean held, every doubled arm over;
- 127046649273 moved under every band: **refused by name** ("cannot see a 2x cycle"), never green.

That last leg replaces the old demand that a ref47 reading pass on a ref24-class fallback. No budget meets that demand
once the spread is over 2x (§1).

`control:cycle_cost:runner_class_fallback` changes from "fb == max" to "below → first class's budget, at or above the
highest edge → last class's". `control:cycle_cost:draws` grows a supersession null: the same table with every row
treated as unsuperseded must reproduce the merged ref30 and its 10 offenders.

## 5. Alternatives, and why they lost
1. **Keep the max fallback.** It is provably blind (§1), and the spread over 2x that makes it blind is the reason
   classes exist.
2. **Refuse any unbanded ruler.** CI does draw rulers outside the bands (round 2; outer edges are widened 5 % for
   them). Refusing turns a known runner just past an edge into a red with no budget, where (A) grades it.
3. **Pick the class from the clean reading.** This is circular: a clean regression picks a looser class and passes.
4. **A synthetic window cut for the drift (stop option c).** The brief refused it: no attributing step.
5. **The fixer's hand retirement.** A hand-set date and ruler threshold, which `class_rule` cannot re-derive.
6. **Retire every pre-cut row.** Classes with no fresh draws (ref38, ref53) vanish into unbanded. The fixer measured
   install-away's loop going class-keyed with 1 offender (152496038412).

## 6. Sibling sites (command: `git grep -nE 'fallback_budget|class_budget\(|derive_cost_classes|cost_draws\(|draw_offenders|draw_rulers|runner_notice|COST_RUNNER_CLASSES|COST_CLASS_BUDGETS' -- '*.py' '*.mjs' ':!dev/**'`)
- `tests/replay.py`: every hit is covered by (A)/(B)/§4.
- `tools/audit/seat/replay_draws.py`:
  - `grade` and `window_grade` grade through `job_cost` and so inherit (A). `window_grade` reports per class; it gains
    nothing new.
  - `shift` reads `cuts=()`, which is unchanged.
- `tools/policy/field_coverage.mjs` (`REPLAY_CUTS`, verdict at :229): **broken by any second synthetic cut, with or
  without this design.** The verdict derives with `cuts=(perturbed cut 0,)` alone. It reads `green` at base and `red`
  on the **unperturbed** object at d1848e39fa, for both cut 0 and the new cut. The fix: substitute the perturbed cut
  into the full `COST_CUTS`, then compare. (B) runs inside `derive_cost_classes` with the module anchor, and the
  perturbation (`evidence: ''`) leaves `from` unchanged, so the verdict needs no new keyword argument.
- Closures that read `tests/replay.py` or the draws table: `tests/debug_collect.py`, `tests/doc_claims.py`,
  `tests/entities.py`, `tests/features.py`. Run them scoped.
- Bug-class checks (`bugclasses.json`) over this seam: the fixer runs the class sweep on `tests/replay.py` and reports
  it. No production call is added.

## 7. Evidence plan, by file
- **Failing test first (`tests/replay.py`).** At the spike, `lane_prints_notice` is red with the max fallback
  (recorded in `BLOCKED.md` of 0a21e68315). Add the §4 legs and the drift null, and show them red on (A) reverted. Add
  the supersession null and show it red on (B) reverted, as the merged ref30 with 10 offenders.
- **Finder's harness, both ends:** `PYTHONPATH=tests/hastub python3 tests/replay.py`, controls only. Also
  `replay_draws.py shift` and the `field_coverage.mjs` run.
- **Goldens:** none move. No claim file is touched, so both stay byte-identical.
- **Mutation-proof targets:**
  - (A)'s edge choice: below → last, or back to max;
  - (B)'s predicate: `<` gap → `<=`, `>=` anchor → `>`, and rulers taken after the skip instead of before;
  - the verdict's cut substitution.
  - Each mutant must turn a named control red for the reason stated (`fixer.md` step 2). Run `vacuous_probe.py` per the
    round note.
- **Budgets:** the class budgets rise (e.g. ref23 2.3796 → ref24 3.3251, a change of classes as well as level). The
  body needs a `## Raise justification` with the bisect: #4183 attributed; the 10.8 % drift absorbed only through
  (B)'s supersession at that attributed cut. It also needs an `Architecture score: dS` line from `score.py --diff`.
  `tests/structure.py` must pass.

## 8. Hot files, order, carries
- **Hot files:** `tests/replay.py`, `tests/replay_cost_draws.tsv`, `tools/policy/field_coverage.mjs`.
- **Order:** no `after` edges. The groups this resumes are R11-HOTFIX-REPLAY-CYCLE-COST and the nightly-1216 hotfix,
  both stopped. One fixer takes both; the brief assigns the dispatch.
- **p1/p2:** if `field_coverage.mjs` is a base-pinned grader in a restoring job, CI runs the base's copy, and that copy
  reads red on any tree with two synthetic cuts.
  - p1: the verdict's full-cut substitution alone. It is green at base by construction, because base has one synthetic
    cut.
  - p2: (A)+(B)+(C), the appended draws, and the controls.
  The fixer confirms whether the grader is pinned from the CI pin list before cutting the split.
- Carry: none outward. The 0a21e68315 question (c)/(d) is answered here as (d), owned by this group.
