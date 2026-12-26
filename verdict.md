Fix review: merge 739ec911fb80cb8a5e69454b8692698916c37de5
pending-ci: gate

This verdict is on the join of two records heads, each with a merge verdict at exactly this commit: f2fe77c0 (`probe/pre-records-rulings-f2fe77c0-local`) and 6c98f7ff (`probe/pre-stateless-records-rulings-6c98f7ff-local`).

## The hand resolution of `dev/programme/RULINGS.md`

It is right, compared line by line with both parents:

- Against 6c98f7ff the join adds lines and removes none. The added lines are f2fe77c0's, the same words in the same order.
- f2fe77c0 removed nothing from its own base, so nothing of it is lost.
- Every line 6c98f7ff cut from the file is in `dev/archive/rulings-spent-2026-12.md` here.
- The new section stands before "Superseded, spent or expired" and its two spent entries stand under that heading, as on f2fe77c0.
- No other file differs from 6c98f7ff.

The join merges without a conflict with main 5b44b10d9568 and with the tools batch 25e21cba, which also edits `dev/archive/README.md`.

## Run on this head

`brief_lint.mjs`, `policy_lint.mjs`, tests/layout.py, tests/md_tables.mjs and `rules_sync.mjs --check`: all pass.

## Findings

- Note: pointer: the closing section says entries retired up to 2026-12-26 are in the archive and a later one is listed there. The two entries under it were retired on 2026-12-24 and 2026-12-25. Moving them to the archive file, or changing the sentence, makes it true. No ruling is affected.
  Carry: R12-OWNER-STATELESS-DOCS-P2-MOVES
- Note: carry-stale: 6c98f7ff's first note stands, and its new line numbers hold here too: the new section comes after all six permanent rulings.
  Carry: R12-CLASS-CLOSE-GOV

## Not run

tests/entities.py and the rest of the gate. No body for this head was read.
