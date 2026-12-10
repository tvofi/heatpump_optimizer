Fix review: merge 78ad8f4d40fb12983db645ce1b3a071c8f56d74e

bus-nonce: 9a372ad485aab6e3e6c3375d4b6b54e9
pending-ci: gate

## Review

Round 3. The review scope is `delta` over the reviewed head 22cf2576f590139f11cb6e6973a7e020fd7e55a0, and this verdict covers only that delta plus the previous verdict's one finding.

The previous block was mutation-vacuous: 35 rule-C line reverts were unanswered in the body. It is resolved. The body's `## Mutation proof` now gives one per-line `LINE_REVERT: killed by` entry for each of the 35. At this head, the probe run against the live body prints C 0. I re-ran all 35 myself and each one is killed, as the Evidence below shows.

The delta 22cf2576f5..78ad8f4d40 is one merge of origin/main 6ece58f66e, made through 9463956da5, and has no authored non-merge commit. Its only hand resolution is in docs/automations.md: the monthly_receipt row takes main's `saving_wood_cost` text, and the comfort_at_risk row keeps the branch's `peak_guard_suppressing` text. This matches the body's `## Head` account. The delta's production changes are all main's already-merged code, with no hand resolution under custom_components/, so it puts no reviewed code at non-obvious risk and the scope is not widened.

## Findings

(none)

## Evidence

- RESULT head: REST `pulls/4206 .head.sha` reads 78ad8f4d40fb12983db645ce1b3a071c8f56d74e, the head I measured (ev/HEAD.txt). The body's `## Head` names it (ev/body.head.md).
- RESULT probe: `vacuous_probe.py --head 78ad8f4d40fb12983db645ce1b3a071c8f56d74e --base 6ece58f66e` (the merge base) against the live body prints `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (35 line revert(s), 0 hand-owed)` (ev/vacuous_probe.mergebase.log).
- RESULT mutants: the probe's own `--spec-out` (ev/spec.json) was split by the body's three commands and run with `tools/audit/seat/mutant_run.py` in a worktree at this head. Every run printed `SURVIVED NULL` first, so the unmutated tree is green under each command.
  - config_flow_steps.py: 3 of 3 killed (ev/mut.cf.log).
  - features_plan.py: 4 of 4 killed (ev/mut.opt.log).
  - features_inputs, features_actuation and features_model together: 28 of 28 killed (ev/mut.rest.log).
  - 35 of 35 in total, which matches the body. I did not check which of the three chained scripts kills each of the 28; the body names them as a group.
- RESULT merge: `git merge-tree --write-tree origin/main 78ad8f4d40fb12983db645ce1b3a071c8f56d74e` exits 0, so there is no conflict (ev/merge_tree.log).
- RESULT resolution: `git show --remerge-diff 9463956da5 -- docs/automations.md` (ev/resolution.docs.diff). The budget file, closures and claim file were resolved by the merge drivers.
- RESULT ratchet: `python3 tests/structure.py` at this head prints `STRUCTURE RATCHET PASSED` (ev/structure.head.log). Against the merge base 6ece58f66e, the budget file moves `class_excess_loc` 16973->16875, `max_class_loc` 7587->7590 and `module_excess_loc` 21516->21552. These are the body's deltas of -98, +3 and +36. The raise is under the mandate the body names, and the delta adds no raise beyond them.
- RESULT claims: the three-dot diff `git diff 6ece58f66e...78ad8f4d40 -- tests/golden/claimed_drift.txt` adds one line, the `config_flow` claim, which the earlier rounds reviewed. VERSION, the manifest and RELEASE_NOTES.md are untouched three-dot.
- RESULT CI: `merge_train.py classify 78ad8f4d40fb12983db645ce1b3a071c8f56d74e --pr 4206` read `WAIT ... pending: gate red: none` on all 21 runs from 11:14Z to 11:46Z (ev/classify.trail), so this verdict carries `pending-ci: gate`.
- RESULT packet: `review_packet.py` reported `head-ready` as unreadable because it reaches classify over GraphQL, which this session refuses. I ran classify directly over REST instead (ev/classify.trail).
- Not re-run, because each is outside the delta scope (fix-review.md step 12): steps 2-4, 6 and 14 over the four heads' own code.
