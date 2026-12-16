Design review: revise 0dd3bbc59a4c13b100d9982ee33490f2bae2b134 harness

Seat design-reviewer-r11-replay-cost-class-rule; design.md at 0dd3bbc59a (detached worktree); base ed8258cbcfa9aec655f749244a0d218d11e0afd2. Nothing re-run: there is no code. vacuous_probe.py not run: the commit carries design.md only, no code diff for rules A/B/C to read.

## Revise points

1. design.md:60-63 (C), against design.md:68-73 -- harness: the factor rule the design prefers puts the unattributed drift inside the "attributed" cut. The precedent it names (689f33e265/8a3ed5e2e8) takes the pre side as the draws between the fixture's previous cut and `from`. For synthetic that is 17bb738485's 2026-11-08 to 2026-12-13. The table's last synthetic draw is 2026-11-11T00:48:46Z (ed8258cb tests/replay_cost_draws.tsv), and the drift window 7a8e1c659a -> dc0facbae7^1 (+10.8 %, no step; BLOCKED.md at 213c43c3ed) lies wholly inside that span. So the CI midpoint ratio measures about 6.0 % + 10.8 %, not #4183's step. That is the window cut the brief refused, under the label of an attributed cut, and it is a factor the brief forbids hand-setting in effect. It also lifts every class (B) does not supersede. In addition, the measured result in section 3 was made with the box factor, not with the rule (C) prefers: ref38 2.3918 = 2.192 x 1.0912 and ref53 1.4361 = 1.316 x 1.0912 (base tests/replay.py:568-575). Fix wanted:
   - The (C) factor is the measurement of #4183's step alone. A CI pair counts only when its pre side is code at or after dc0facbae7^1 (the drift window's end). Failing that, use the box interleave 980d2c9e39 -> 3a96a0182a (1.0912), cross-checked against the cProfile step d6c5338c25 -> 3a96a0182a (+6.0 % calls).
   - Restate section 3's figures under the factor that rule returns.
   - The commit message names the window.
2. design.md:150-157 (section 8) -- architecture-unsound (step 2, a grader changed inside the PR that relies on it): the tree already answers the conditional "the fixer confirms whether the grader is pinned".
   - ed8258cb .github/workflows/governance.yml:241-242: field coverage "runs only once the base carries it, so it is always the base's pinned copy".
   - governance.yml:262: a diff touching `tools/policy` runs it.
   - So one PR carrying the verdict fix and the second synthetic cut is graded by the base's verdict, which section 6 measures red on two synthetic cuts.
   Fix wanted: state the split as required, not contingent: p1 (the REPLAY_CUTS verdict's full-cut substitution, tools/policy/field_coverage.mjs:229-233) merges first; p2 = (A)+(B)+(C) + draws + controls, after p1. Strike "no `after` edges" (design.md:150). The roster edge is `decision: orchestrator`, below.

## Decisions routed (no revise points; open until ruled, and no fixer is dispatched before each ruling is quoted on the verdict)

- decision: owner -- (B) re-centres every class that has a fresh draw on post-anchor rows, so the unattributed +10.8 % is absorbed once any attributed cut is declared. design.md:145 says so ("the 10.8 % drift absorbed only through (B)'s supersession at that attributed cut").
  - As a standing rule, the next attributed cut of any size absorbs whatever unattributed residual has built up since the classes' last draws. Nothing bounds that residual.
  - The 2026-12-16 ruling, as the brief quotes it, allows a re-record "only where a bisect attributes the creep to intended merged behaviour".
  - The brief's own null ("the measured drift alone is not [caught]") presupposes the drift is tolerated.
  - The owner rules either way: whether a declared cut may carry the unattributed residual, or supersession is bounded to rows whose superseding draw lies inside the cut's projected band, with the residual left visible.
- decision: orchestrator -- the p1 -> p2 `after` edge (revise point 2). Also the order against open PR #4296 (fix/r11-zero-power-builds-t3). It changes synthetic-dhw-only's solve path (optimizer.py: descended arms skip `_co_optimize`), and its body reports `tests / replay` red on `synthetic-dhw-only.json: cycle_cost`. If it merges inside the harvest window or the (C) factor window, it is another level shift under those draws.

## Checked, no point
- Step 1, seam: tests/replay.py owns the rule (base :539-589, :789-1053). replay_draws.py (:182, :186, :213-216, :336-338) and field_coverage.mjs (:216-234) only read it. No production path is touched, so the D12 matrix is not reachable.
- Step 3, sibling sites: `git grep -nE 'fallback_budget|class_budget\(|derive_cost_classes|cost_draws\(|draw_offenders|draw_rulers|runner_notice|COST_RUNNER_CLASSES|COST_CLASS_BUDGETS|COST_CUTS'` over `*.py *.mjs *.sh *.yml` outside dev/, and `largest class budget|FALLBACK budget|runner_class_fallback|lane_prints_notice` tree-wide. Every live hit is in section 6. The rest are dev/ records.
- Step 5, D7 and designs in flight: of the design/* refs naming tests/replay.py, none claims the cost-class rule as a seam. #4296 overlaps by measurement only (decision above).
- Step 6, cost: size L. The hot files are tests/replay.py, tests/replay_cost_draws.tsv and tools/policy/field_coverage.mjs, split in two parts. That fits L.

## Notes for the fixer
- (B) reads its anchor from the module's COST_CUTS, while `cost_draws` projects by its `cuts` argument. A caller that passes a different cut set gets two cut sets in one derivation. Take the anchor from the cuts used for the projection, or refuse a mismatch. Carry: R11-REPLAY-COST-CLASS-RULE (item b-anchor)
- (A) assumes "a ruler in no band lies under the lowest edge or at/above the highest" (design.md:36). `runner_class` also requires `c in keyed` (base tests/replay.py:812-814), so a band that is not keyed for a fixture is a hole inside the range. Assert full keying in `class_rule`, or grade a hole explicitly. Carry: R11-REPLAY-COST-CLASS-RULE (item a-holes)
- (C) `from` is the merge time, 2026-12-13T12:23:15Z. The precedent at base tests/replay.py:589-594 uses the commit's own time unless no PR draw carries the branch's code earlier (2c84a85c8c's note). Check the harvested rows for #4183 branch draws before the merge and state the result. Carry: R11-REPLAY-COST-CLASS-RULE (item c-from)
- After (B), 127046649273 is the single job of ref50, whose budget is sqrt(2) x its own clean (2.2067 = 1.5604 x 1.4142). The brief's null on it therefore holds for any drift under 1.414 and does not move under (A) or (B) reverted. The mutants of (A) and (B) must be killed by the edge legs and by the supersession null, as section 7 lists, never by this leg. Carry: R11-REPLAY-COST-CLASS-RULE (item null-selfref)
- The roster's `files` names tests/replay_budgets.json, which does not exist at ed8258cb. The budgets live in tests/replay.py, so budget-raise-gate (*_budgets.json) does not key on this raise. The `## Raise justification` the brief requires is still owed. Carry: R11-REPLAY-COST-CLASS-RULE (item roster-files)

TOKENS input_tokens=48 output_tokens=22983 cache_creation_input_tokens=89530 cache_read_input_tokens=2217338 turns=24 (at drafting)
