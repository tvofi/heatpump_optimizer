Fix review: merge 5a2ef0c7425e58ae05d87b8e591127ca22b391b1

bus-nonce: 4f082c92a66642d54cf747fd2b5e80df
pending-ci: gate

## Review

Round 6: a delta review over the reviewed head efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f (packet `## Review scope: delta`). `review_carry.py efe8d7f5cc 5a2ef0c742` prints `FRESH-REVIEW` (67c89d5a2a is not the automatic merge of its parents), so the delta was read rather than carried. From the fourth round a re-cut is owed (fix-review.md); this delta is main merges plus a locale repair, and gives no reason to widen.

The PR's own three-dot diff (merge base 3fe682eb28 at the reviewed head, dc0facbae7 at this head) changes in eight files and nowhere else. I compared the +/- lines file by file.
- `translations/da.json`, `fi.json`, `nb.json` gain the COP-sensor and COP-learning keys (`cop_learning_enabled`, `heat_pump_cop_entity`, `heat_pump_cop_source`, `heat_pump_cop_sees_dhw`, `cop_entity_needs_power`) that en, sv and de already carried.
- The card's fi, nb and da dictionaries gain `health.input_heat_pump_cop_entity` and `health.cop_reason_{sensor,sensor_estimate,no_cop_reading,cop_learning_off}`.
- `tests/features_inputs.py` no longer deletes main's `InputReader as _InReader` import, which main's part-E section uses (lines 1413 and 1417).
- `tests/features_model.py` gains one blank line.
- `tests/closures.json` is re-recorded.
- `tests/structure_budgets.json` rows are rebased onto main with the same deltas: class_excess_loc -99, max_class_loc +2, module_excess_loc +35.

The production delta is string data only: locale JSON and card dictionary entries. It changes no logic, so no reviewed functionality is at non-obvious risk, and the review is not widened.

## Evidence

- Previous verdict (merge at efe8d7f5cc, `pending-ci: gate`) carried no findings to resolve.
- Locale parity at the head: every key path of en.json is present in sv, de, da, fi and nb, with none missing and none extra (flattened key-set compare).
- Mutant 1 (card): I deleted fi's `"health.cop_reason_sensor"` line from heatpump-optimizer-card.js. `node tests/card.mjs` (after `tests/plan_view.py`, `PYTHONPATH=tests/hastub`) then fails 2 checks, `every card language is key-for-key with en and keeps en's placeholders` and its planted-key null control (ev/mutant_card_fi_line.txt). Restored, it prints `ALL CARD CHECKS PASSED` (ev/card_at_head.txt).
- Mutant 2 (translations): I deleted da.json's `cop_entity_needs_power`. `tests/entities.py` then prints `FAIL da.json has exactly strings.json's keys [options.error.cop_entity_needs_power]` (ev/mutant_da_translation.txt). The run was cut at my 220 s timeout after that line. The other FAIL lines around a3 in that log are planted-control subchecks, not this mutant. Restored.
- `tests/features_inputs.py` and `tests/features_model.py` compile at the head.
- Vacuous probe (round note) at the head against dc0facbae7: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)`.
- `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- Merge with main: `git merge-tree --write-tree origin/main 5a2ef0c742` exits 0 and reports no conflict.
- `VERSION`, the manifest version and the RELEASE_NOTES heading are untouched by the PR's three-dot diff.
- The claim files are unchanged by the delta: they are absent from the per-file comparison above.
- D12: the delta adds no behaviour, so it reaches no D12 axis.
- Red checks: the body's `## Red checks` answers the branch's fast shard-4/4 red on the fi/nb/da card keys. It names the cheaper detector `node tests/card.mjs`, which already exists, and discloses that the main merges were pushed unrun. It also answers `budget-raise-gate` (the expected red, approval owed under the mandate), `tests / mutation`, `tests / closures`, `arch-score` and `gate`. Live at the head: `budget-raise-gate` concluded failure, the expected approval red. One `gate` run concluded failure at 12:37Z; it is the roll-up the body answers. A fresh `gate` run has been queued since 13:36Z.
- CI: from 13:37Z to 14:09Z, `merge_train.py classify 5a2ef0c742 --pr 4206` printed only `WAIT 5a2ef0c7425e58ae05d87b8e591127ca22b391b1 pending: gate red: none` (ev/classify.txt). Hence the `pending-ci: gate` line.
- The review packet's `head-ready` and `required-red` refusals come from its internal classify, which uses GraphQL, unreachable from this session. classify run directly over REST worked, as above.
- I did not re-run the gate or the mutation table: CI is cited. The production delta is string data, and I killed its two sampled mutants myself.
