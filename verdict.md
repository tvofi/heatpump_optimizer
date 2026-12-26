Fix review: merge cd26e81cee22e81ae2d9e7a8e0e7f8adc3568bb1
pending-ci: gate

Delta review of one commit on 951e33a9c2d8 (merge: `probe/pre-records-4898-rulings-2-951e33a9-local`), `dev/programme/RULINGS.md` alone.

- The new entry of 2026-12-26 on bug causes, finder pairs and setup tests stands with the others of that day, names its three groups, and is a quote with nothing added. It reads as the coordinator's note of the day has it.
- The earlier note two-timings is resolved in this file: both November entries now point to the ruling of 2026-12-26. Their quoted words are unchanged; only the text outside the quotes is. `proposal-triage.md` still needs the new timing.
  Carry: R12-CLASS-CLOSE-GOV
- The head merges with main 959b258ff49d without a conflict.

## Notes

- Note: heading: the section's title still ends at 2026-12-25, as noted at 951e33a9.
  Carry: R12-OWNER-STATELESS-DOCS-P2-MOVES
- Note: group-rows: the round 12 roster at b337a40681d has no row yet for R12-OWNER-BUG-CAUSE, R12-OWNER-FINDER-PAIRS, R12-OWNER-SETUP-TESTS and R12-OWNER-PROPOSAL-BUILD.
  Carry: dismissed: a roster write, asked of the dispatch seat

## Run on this head

tests/md_tables.mjs passes.

## Not run

`brief_lint.mjs` and `policy_lint.mjs`: neither has completed since 739ec911, where both passed. tests/entities.py and the rest of the gate. No body for this head was read.
