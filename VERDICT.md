Fix review: merge e8a768e2b0082354bc4576a1c7d11cafcfd680bc

bus-nonce: 01e9a08cff509bdc194df3f2c0500c74
pending-ci: gate

## Round

Round 3, a delta review (fix-review.md step 12; owner ruling 11-09). The previous verdict was `merge` at ff96d1b6d9 (probe/rev-4013-8a6e56d5). Its head was followed by 051d0440bf (`ci: pin killed mutants`, the mutation-autofix bot), which is the head this dispatch names as reviewed. `review_carry.py 051d0440bf e8a768e2b0` prints FRESH-REVIEW, because merge 566dcf9e57 resolves `tests/golden/claimed_drift.txt` to something other than the union of its parents (ev/review_carry.txt). The review packet reads `Review scope: full`, because no verdict ref names 051d0440bf. This review keeps the dispatch's delta scope and does not widen it. The reason is that the PR's own three-dot diff is unchanged between the two heads, apart from hunk offsets and one closures.json token. The details are under Evidence.

## Evidence

- RESULT delta: `git diff 051d0440bf e8a768e2b0` is 271 files, all from five merges of origin/main (ev/delta-stat.txt). I compared the PR's own three-dot diff at both heads (ev/own-diff-compare.txt). It differs only in hunk line offsets and in one `tests/closures.json` closure string, which gains `entry_config` (a module main added). No `custom_components/` line of the PR's own diff changed, so no production delta widens the scope.
- RESULT claim file: the merge resolution that review_carry flags drops pre-stamp claims. Main's v10.1.17 stamp emptied the list, and the branch restates only its own `config_flow` claim under `claims-for: 10.1.17`, which equals `VERSION` 10.1.17. Three-dot, the only golden the PR moves is `tests/golden/config_flow.json`, and that is the one fixture it claims. I did not run `env_drift.py --all` (the solver goldens are CI's heavy run); the PR moves no value-bearing fixture.
- RESULT prior findings: I re-applied the seven round-1 survivors at this head with the round-2 driver (ev/mutants.py, PATH pointed at venv-ci). All 7 were KILLED by `tests/features_model.py`, and production was restored (ev/mutants-head.txt). `features_model` at the head prints `ALL 31 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/head-features_model.txt). The round-2 residuals (the example-map copy and the near-equivalent `_row_values` isfinite) are unchanged, as the diff comparison shows, and keep their dismissals below.
- RESULT merge: `git merge-tree --write-tree origin/main e8a768e2b0` exits 0 (ev/merge-tree.txt). The merge base is 17c0fdfc79, origin/main's tip, so the head is not behind main.
- RESULT version: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched three-dot against 17c0fdfc79.
- RESULT structure: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` with duplication_copies=5, max_class_loc=7635 and module_excess_loc=21854, which match the raised caps (ev/structure-head.txt).
- RESULT architecture score: I ran `tools/audit/archscore/gate.py --base 17c0fdfc79 --head e8a768e2b0 --body <PR body>` from a 17c0fdfc79 worktree. It prints `dS -2.0104 WORSENS (duplication_copies 11->13; literal_clone_copies 114->116)` and `PASS: every rise explained in the body` (ev/archscore.txt). That is the body's `Architecture score: dS -2.0104` line, re-derived at the current merge base and not only at the body's fb945c1b0a.
- RESULT raise, hunt for a missed payment (step 14): I diffed the clone listings at base and head. Each metric rises from exactly one new group:
  - The structure and archscore duplication groups are both `cop_law.carnot_ratio` lines 168-171 against `ThermalModel.flow_lift_factor` 3447-3449 and `ThermalModel._batch_cop` 4525-4528, all spelling the inline Carnot ratio `(t + 273.15) / max(t + 273.15 - t_out, 1.0)`. Sharing it was tried and reverted, as the body's payment 3 says: `tests/stress.py` refused the per-step call at 1.087x and 1.056x against its 1.05x allowance. Moving the nameplate law into `cop_law` would carry the same call cost. Importing `thermal_model` from `cop_law` would reverse the dependency direction the PR chose. Neither is a sound payment.
  - The literal clone is the second `selector.TextSelector(TextSelectorConfig(type=TEXT, multiline=True))`, at config_flow.py:1854 beside the grid-fee field at :1929. The body states that the metric reads a hoisted constant or a zero-argument helper as the same spec. I did not plant that respelling to confirm it. Its weight is -0.0249 of the dS.
  - The LOC rises (class_excess_loc +39, max_class_loc +5, module_excess_loc +56) are the map's dispatch left in `ThermalModel`, after payments 1, 2 and 4 moved the law, the anchor, the scale admission and the payload view into `cop_law`. The previous rounds judged these, and the own diff is unchanged.
  - I found no unlisted payment that improves the code and that archscore would not read as worse. The body lists four payments with outcomes and carries the `Architecture score: dS` line.
- RESULT CI: `merge_train.py classify e8a768e2b0 --pr 4013` printed `WAIT e8a768e2b0082354bc4576a1c7d11cafcfd680bc pending: gate red: none` (rc 3) at every run from 17:18 to 17:47 UTC (ev/classify.log): gate red: none, so the head's verdict is returned with `pending-ci: gate`.

## Red checks

Owed set: ev/owed-reds.txt. Live check runs at the head: ev/checks.txt; summary lines: ev/red-lines.txt.
- `budget-raise-gate / budget-raise-gate` prints the six RAISE lines the body lists, then `REFUSED: no decisive review by tvofi (id 70032254) on this pull request`. This is the approval owed for the raise under mandate 6893738184, and the body answers it.
- `tests / mutation` prints `MUTATION TABLE REFUSED -- 1070 unpinned site(s) against 1050 at the ratchet base 17c0fdfc79, 20 of them added by this diff`. This is the unpinned-site refusal that mutation-autofix repairs (`ci-autofix.md`); the body's `## Unpinned sites` disposes of the 20, and the refusal names no survivor.
- `gate` mirrors these two reds. `tests / nightly-ha (stable)` and `tests / nightly-status` are not in the owed set.
- Note: figure: the body's `## Red checks` quotes the lanes at 051d0440bf (1135 against 1115 at 7c9ffb609d), and its Raise justification measures at fb945c1b0a against 69c36b4448. At this head the mutation lane reads 1070 against 1050 at 17c0fdfc79. The added count (20), the six RAISE rows and the dS (-2.0104) are unchanged, as re-derived above.

## Findings

- Residual: `tests/features_model.py` holds a copy of the guide's example map rather than reading `docs/configuration.md`, so a later edit to the guide's example would not be re-checked by this test (carried from round 2, unchanged). Carry: dismissed: the copy is verbatim at this head, and the doc-claims lane owns the guide's text
- Residual: `cop_law._row_values`'s `np.isfinite` refusal is near-equivalent: the range rule still refuses a nan or inf token, under another key (carried from rounds 1 and 2). Carry: dismissed: near-equivalent mutant, refused by the range rule under another key
