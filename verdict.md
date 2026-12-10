Fix review: blocked f362b91942eb3423ae51048ec2b73bdab21a69a1 ci-red: tests / fast (3.14) 2/4 and 4/4 red at the head: merged with main 2ebc53eb, fi/nb/da lack main's house-flow-meter keys (entities.py, card.mjs)

bus-nonce: 5aa87d514e1e4e15b19fede2a9ef4929
pending-ci: gate

## Block

- `tests / fast (3.14, 2/4)` (job 149365625723) and `tests / fast (3.14, 4/4)` (job 149365625614) concluded `failure` at the head. `tests / fast (3.14)` is in the set `merge_train.py owed-reds` prints (ev/owed_reds.txt), so the head is still red on a required check and takes no merge verdict (C8).
  - 2/4: `9 of 3068 ENTITY CHECKS FAILED`. The nine are "fi.json / nb.json / da.json has exactly strings.json's keys", missing `options.error.house_flow_meter_direct_slab`, `options.error.house_flow_meter_needs_probes`, `options.step.entities_metering.sections.compressor.data.house_flow_meter_entity` and its siblings. The other six are "every flow field has a label / a description where the frontend looks, in fi/nb/da.json", each `3 of 388 render the raw key`.
  - 4/4: `node tests/card.mjs` prints `2 CARD CHECK(S) FAILED`: "every card language is key-for-key with en ..." names `fi: missing health.input_house_flow_meter_entity`, `health.input_house_supply_temp_entity` and `health.input_house_return_temp_entity`, and the same three for nb. Its planted-controls companion also fails.
- Cause: CI builds the head merged with main `2ebc53eb`. Main's `a1ebaf5778` (R11-OWNER-FLOW-METER-HEAT-P2, merged after this branch's merge base `6ece58f6`) added the house flow meter's keys to `strings.json`/en, sv and de, and to the card's en, sv and de. This branch's fi, nb and da do not carry them. This is the same kind of semantic merge as `10b4e43839`'s wood keys, one main merge later. `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge_tree.txt), so there is no textual conflict.
- Reproduced here: on the head merged with origin/main `2ebc53eb` (local merge `9603adbb`), `node tests/card.mjs` prints the same `2 CARD CHECK(S) FAILED` with the same six missing keys (ev/merged_card.txt). At the unmerged head it prints `ALL CARD CHECKS PASSED` (ev/head_card.txt).
- Remedy: merge main, and add fi, nb and da translations for every key main added to `strings.json` (the `options.error.house_flow_meter_*` keys, and the `entities_metering` compressor section's three fields with their labels and descriptions) and to the card's `health.input_house_*` keys. Then show `tests/entities.py` and `tests/card.mjs` green on the merged tree.

## Findings

- The re-wording of `savings.wood_note` in fi, nb and da (`10b4e43839`, which adds en's reason clause) has no killing check. Reverting all three values to their `0c10be54` text prints `ALL CARD CHECKS PASSED` (ev/mutant_wood_note.txt). The body states this: no parity check reads values. The reverted text is still correct, in the right language, for the only state that shows it (`cost === "not_counted"`, card.js:13690). Translation value fidelity has no checker for en, sv or de either. Carry: dismissed: value-level translation fidelity is unchecked repo-wide; the reverted text stays true for the one state that shows it, so this is not a defect of this delta

## Evidence

- RESULT round: round 4 of review for this PR, a later round over the reviewed head `15636000`. `review_carry.py 15636000 f362b919` prints `FRESH-REVIEW`. Scope: delta. The PR's own commits are `8c1d5df9cc` (tests/features_surface.py), `10b4e43839` (card fi/nb/da wood strings) and the merges `13ead2cb94`, `0c10be5483` (origin/main `6ece58f6`) and `f362b91942`. `git show --remerge-diff` prints 0 lines for `0c10be5483` and for `f362b91942`, so neither merge was resolved by hand. The ledger driver resolved `tests/closures.json` and the D6 claims files.
- RESULT head: the PR's live head is `f362b91942eb3423ae51048ec2b73bdab21a69a1` (REST pulls API), which is the head measured here.
- RESULT previous block resolved (mutation-vacuous on the `_FI`/`_NB`/`_DA` lower-floor layout entries), measured at the head with the reviewer's driver ev/mut_layout.py (whole-entry deletions, `PYTHONPATH=tests/hastub python3 tests/features_surface.py`):
  - At the unmutated head: `ALL 639 FEATURE CHECKS (surface) PASSED` (ev/head_surface.txt).
  - All 15 entries removed: `2 of 639 FEATURE CHECKS (surface) FAILED` (ev/mutant_layout_all.txt).
  - Each of the 15 entries removed alone: 15 of 15 red (ev/mutants_singles.txt). The labels fail "each emitter-named layout is named by the answers (192 rows)" (2 of 639). The description, the shunt note and the requirement fail "every language's label, description and requirement is translated" (1 of 639). These match the body's account. Its 617 is the count at `8c1d5df9`; main's merges since added checks.
  - The null control, the same mutant passing at `15636000` (`ALL 616 ... PASSED`), is the previous round's evidence and is not re-taken.
- RESULT `10b4e43839` mutants (node tests/card.mjs after tests/plan_view.py, ev/mutants_card.txt): fi `savings.wood_not_counted` deleted gives `2 CARD CHECK(S) FAILED`, and so does nb `savings.wood_estimated` deleted. At the head: `ALL CARD CHECKS PASSED`.
- RESULT vacuous probe (`--base 6ece58f6`): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT merge-tree: `git merge-tree --write-tree origin/main f362b919` exits 0 at origin/main `2ebc53eb` (ev/merge_tree.txt).
- RESULT classify: `merge_train.py classify --pr 4192` printed `WAIT f362b919... pending: gate red: none` (rc 3) on every poll from 17:39 to 18:06 UTC (ev/classify_final.txt). The shard failures that block were concluded at the read; `tests / fast (3.14, 3/4)` was still in progress at the read, so classify had not yet graded the `tests / fast (3.14)` context.
- RESULT live checks (REST check-runs, ev/head_checks_live.txt): `tests / fast (3.14, 2/4)` and `(3.14, 4/4)` failed (the block). `tests / nightly-status` failed; it is not in the owed set and grades main. `gate` failed, the aggregate. `instrument-self-tests`, `closures`, `coverage`, `fast 3/4` and `replay` were still in progress at the read. Every other check concluded success or skipped. ev/classify.txt holds the merge_train.py classify poll.
- VERSION, manifest.json, RELEASE_NOTES.md, tests/golden and tests/structure_budgets.json are untouched between the merge base `6ece58f6` and the head.
- D12: the delta adds text only (catalog-test languages, card wood strings) and adds no axis. The catalog matrix now covers all six languages over its 192 rows.
- Not re-derived: the body's `MODE: SCOPED -- 31 script(s)` and the `comment_ratchet` long units at `8c1d5df9`.
