Fix review: blocked 2513cf10b13a8fd16e749a99a72d9acb2912690e main-conflict: merged with origin/main cf026a6036 the head fails golden config_flow and config_flow_steps (has_lever is a when-predicate #4244's census does not flip)

bus-nonce: b9b3210ecaf96a667dc12d148164f659

## Scope

This is round 6 of this PR's review, a later round over the reviewed head 00ee011b5b4fd8215da293cdc90757f51bdfd879 with scope `delta` (packet `## Review scope`, fix-review.md step 12). `review_carry.py 00ee011b5b 2513cf10b1` prints `FRESH-REVIEW`: 563c941a41 resolves `tests/golden/claimed_drift.txt` by hand. The delta is two merges of main (563c941a41 and 2513cf10b1) plus 015efcaa82, which merges the first.

The PR's own lines, each head against its own merge base (cd983524fb and 0670a3b6a6), differ only in `tests/structure_budgets.json`. That file was re-based onto main's values with the same movement as before: `class_excess_loc` and `max_class_loc` -7, `module_excess_loc` -6 (ev/own_lines_compare.txt, 12 lines). `custom_components/`, `dev/`, `tools/` and `docs/` have 0 differing lines. Main's production changes in the delta touch no peak-guard, `power_guard`, `has_lever` or `grid_connection` line, so nothing widens the scope.

## Block

- Block (semantic conflict with main, tests): `git merge-tree --write-tree origin/main 2513cf10b1` (origin/main cf026a6036, i.e. #4256/#4244 on top of the v10.4.4 stamp) exits 1. The only textual conflict is `tests/golden/claimed_drift.txt`, and the claim driver prints `MERGE-CLAIM: refused` because the claims are filed under different `claims-for:` stamps (branch 10.4.3, main 10.4.4). Resolving only that file is not enough. I merged in a worktree and kept this branch's `config_flow` claim line, dropping #4244's line, which was released in v10.4.4. Two checks then fail on the merged tree, and both pass on origin/main alone:
  - `tests/config_flow_steps.py`: `1 of 876 checks FAILED`, namely `FAIL the pairs flip every when-predicate the registry carries (none unflipped)  [unflipped 1 of 9]` (ev/merged_config_flow_steps.txt). Main reads `ALL 875 checks PASSED` (ev/main_config_flow_steps.txt). The registry's when-predicates go from 8 on main to 9 merged, and the added one is `power_guard.has_lever` (ev/when_predicates.txt). #4244's `_PREDICATE_PAIRS` has no pair that flips it: its `curve sink` pair leaves hot water on, so `has_lever` holds on both sides.
  - `tests/golden.py --only config_flow`: `1 of 1 GOLDEN SCENARIOS CHANGED` on `find_setting.setting.config.options` (ev/merged_golden_config_flow.txt). Main reads `ALL 1 GOLDEN SCENARIOS UNCHANGED` (ev/main_golden_config_flow.txt). The auto-merged fixture still lists `grid_connection/peak_guard_enabled` and `grid_connection/peak_guard_margin_kw` among #4244's find options. This PR's `has_lever` predicate hides both rows on the fixture's lever-less install, which is the PR's intended behaviour, so the fixture itself is stale.
  - Owed (the fixer's, after merging main): add a `_PREDICATE_PAIRS` row that flips `has_lever` (for example hot water off with no curve sink, against hot water on), so the census and the index, text and find views cover the peak-guard rows. Then re-record `config_flow` and restate one combined `config_flow` claim under `claims-for: 10.4.4` describing both moves. A hand-resolution of the claim file alone, as the previous round's note directed, would turn the train red on these two checks.

## Findings

- Friction: `review_packet.py` refuses `head-ready ... classify unreadable` because GraphQL is unavailable in cloud sessions. `merge_train.py classify` reads the head over REST and was used instead. Carry: dismissed: known cloud-session instrument noise, recorded in earlier rounds; no change owed by this PR

## Evidence

- RESULT previous verdict at 00ee011b5b: `merge`, with `pending-ci: gate`. Its claim-conflict note is superseded by the block above: main has since moved to 10.4.4 and #4244. Its one Friction was dismissed and owes nothing.
- RESULT mutation at the head, in a worktree: `tests/features_actuation.py` unmutated prints `ALL 153 FEATURE CHECKS (ACTUATION SEAM) PASSED` (ev/features_actuation_head.txt). With `has_lever` changed to `return True` it prints `6 of 153 FEATURE CHECKS (ACTUATION SEAM) FAILED`, among them the 20-row and 16-row D12 matrices and the reviewer's row (ev/features_actuation_mutant_has_lever_true.txt). The mutant was restored.
- RESULT vacuous probe (round note), at the head against 0670a3b6a6: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT merged tree: `env_drift.py` (five sensitive fixtures) prints `NO UNCLAIMED DRIFT: 5` and `NO STALE FIXTURE: 5` (ev/merged_env_drift.txt). This does not cover `config_flow`, which the strict golden comparison above reads.
- RESULT VERSION, manifest version and RELEASE_NOTES.md heading: the three-dot diff is empty (ev/version_untouched.txt, 0 bytes).
- RESULT D12: the delta reaches no new axis.
- RESULT head: the PR API reports head 2513cf10b13a8fd16e749a99a72d9acb2912690e and `mergeable_state: dirty` (ev/HEAD.txt).
- RESULT CI at the head: the check-runs API reads `gate` completed failure (job 150942069506, 05:11 UTC), with `tests / closures`, `tests / coverage` and `tests / mutation` still in progress. `merge_train.py classify --pr 4155` printed `WAIT 2513cf10b13a8fd16e749a99a72d9acb2912690e pending: gate red: none` (rc 3) at each poll (ev/classify.log). This block does not rest on CI.
