RESULT m4-records: ready to merge after the join; one product defect found on main

Branch handoff/r12-m4-records on 42298b1bd5, four commits. No pull request opened, nothing under tests/ or in integration code changed, roster untouched.

## Needs a decision or a fix before v12.0.0

1. PRODUCT DEFECT on main and in the join. Two repair notices are still raised but have had no text since #5023: `return_sensor_shared` (setpoint_check.py, `_return_shared`) and `floor_return_implausible` (slab_seed.py, `judge`). v11.3.5 has both texts in strings.json; origin/main and a5b4956115 have neither. The user gets a notice without title or explanation. Repair: restore the texts in all languages, or stop raising the two where the set-up check replaces them. Not repaired here: outside this job.
2. The ledger passes, but the causes are not established. See item 1 below. Decide whether v12.0.0 may close on them.
3. pending owner confirmation: the job asks for notes under `## v12.0.0`; CLAUDE.md rule 4 says "Never touch `VERSION`, the manifest version, or the `RELEASE_NOTES.md` heading in a branch." The draft is therefore not in the branch. It is v12.0.0-notes-draft.md on refs/heads/probe/pre-t-m4-records, for whoever stamps to paste. stamp.py allows RELEASE_NOTES.md as the one uncommitted file.

## 1. Bug causes

- `loop_ledger.py --require-recorded --round 12` with roster 5d6f3f166d: main 5f85c2f174 gives 371 refusals, rc 2 (370 for the missing file, 1 for PROCESS-FLOW). The base 42298b1bd5 already held the file: 0 refusals, rc 0. This branch: 0, rc 0.
- The file claimed more than the tree supports and is rewritten. The ledger tests only that a file of that name exists.
  - No reviewer confirmed the 370 rows; each names the file itself as its confirmation.
  - All 57 groups with several bugs give every bug the same cause.
  - 117 causes come from file history, not from lines.
  - 17 cannot be right: the pull request merged after the tree the finding was measured on.
- Roster proposals (not made):
  - D4-s1-01, D4-s1-02, D4-s3-03: `caused_by` #4821 -> #4359, the only candidate old enough.
  - The 14 bugs of R12-GOV-metrics that name #4883: back to unread, or a reviewer reads them. Candidates #1433 #1919 #2629 #2673 #2954 #3285 #900.
- R12-OWNER-PROCESS-FLOW-OVERHAUL `caused_by`: keep #4359. The roster at 5d6f3f166d already has it. Evidence: r11-process-flow-shipped-defect.md puts the strokes, routing and clipped labels in the view #4359 added; the unconnected pump goes back to #4331.
  - Why main refuses it: the ledger wants the record to declare the group as its subject. The base deletes one blank line in that record, which joins the paragraph naming the group to the header the ledger reads. That commit must be part of the merge; do not restore the line.

## 2. Delivery rows

#5023 to #5028, written by record_row.py. `delivery_status.py --require-rows`: 6 pending before, 6 rowed and 0 pending after.

## 3. State documents

Regenerated at roster 5d6f3f166d: 233 groups, 48 open, 185 done. Edited afterwards so that they hold no running state: the open pull requests, the seat worktree list (it named a branch that no longer exists, fix/r12-batch-g) and the copy of the round 13 index are now pointers. HANDOVER.md is unchanged; its ten round 13 branches exist at the shas it gives. Its round 13 section names files outside the repository (scratch bundles, a bridge folder), which a new session cannot open.

## 4. Notes draft

Names #5023 to #5028 and #5029. stamp.py's own rule 4 accepts it for the window v11.3.5..5f85c2f174; with #5024 taken out it refuses, naming #5024. Marked places: the engine batch, the late repairs of #5016 #4967 #4962 #5006, this pull request. It says nothing about the card showing zone groups. The code on main does draw group names and temperatures in the set-up picture (`setupSvgHtml`, `zoneFacts`); I did not look at it rendered.
The #5029 line describes the join; the pull request's head was 7444da3276, without the join, when read.

## 5. README

Owed, and a real correction. No record states the sentence; it was found from the code. README.md:505 counted twenty-one disabled entities and named the finalize-debug button among them. #5026 stopped shipping that button disabled. The constructed entity set of an install with hot water has 84 entities, 20 disabled: nineteen sensors and the wood binary sensor. The join corrects the button's table row, not this count.

## Claim lists (not emptied)

- tests/golden/claimed_drift.txt: claims-for 11.3.5, one entry, `config_flow` (R12-BATCH-Q-AG).
- tests/golden/card_claimed_drift.txt: claims-for 11.3.5, no entries.
- Both the same on main and in the join.

## Checks

| check | base | this branch |
|---|---|---|
| tests/entities.py, whole | rc 0, 3497 passed | rc 0, 3497 passed |
| tests/doc_claims.py | rc 1, 2 of 494 failed | rc 1, the same 2 |
| tests/doc_claims.py, branch merged with a5b4956115 | - | rc 0, 494 passed; merge clean |
| policy_lint.mjs / --budgets | rc 0 / rc 0 | rc 0 / rc 0 |
| brief_lint.mjs | rc 0 | rc 0 |
| rules_sync.mjs --check | rc 0 | rc 0 |
| codeowners_gap.py --check | not run | rc 0 |
| check_scopes.py --round 13 | 2 gaps | rc 1, the same 2 gaps |

- The 2 doc_claims failures are the set-up flow picture and the button's table row. The join repairs both, so this branch must land after it.
- The 2 scope gaps: OBJECTIVE.json (round 12) has a term, coverage, whose enumerator names no tracked script; round13/EVALUATION.json does not exist yet.
- `stamp.py --round-close 12 --dry-run`, from this branch: rc 2, rule 1 (not main). On a clean main with the draft notes, with --no-flush: rc 2, rule 2, main's product run is red. With --allow-red: rc 2, the six rows are missing on main. With --allow-red --allow-rowless: rc 0, through to the v12.0.0 commit and tag, nothing written.
- The red history was not read here; no body lint was run.

VERDICT: COMPLETE
