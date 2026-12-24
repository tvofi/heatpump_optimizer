Fix review: merge 33d65a1306fba8195690ca7d587af126e0b95019

bus-nonce: a1808f1d02bcac9edc01873f1f9fb9d4
pending-ci: gate

One commit on main 9e8d9ab5, one file: `dev/programme/RULINGS.md`, 42 lines added and 4 removed. The whole change was read.

- The quote on the 42 open pull requests is complete and matches the session record word for word.
- The current-mandate entry names 7995383668 and its end, 2027-01-15T06:14Z; the two earlier mandates are listed as expired and superseded.
- Entries without a verbatim source say "as recorded", and the two readings are marked as readings.
- No private text in the added lines; the content guard passes and `git diff --check` is clean.

## Not run

- The gate and the policy lanes. No code or test changes here. pending-ci: gate

## Findings

- Note: drain-order-twice: the entry "as recorded, from 09:21Z: the drain order" repeats the full quote two entries above it. Carry: dismissed: harmless repetition, not worth a new head
