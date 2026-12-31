Fix done: 5857cebf8141252942b2d8038ba7706cd2dc5e31

Pushed to `handoff-wip/r13-records-5`, one commit on `7b9efb1e1efaad17b5d13b6e8643762a050389b1`; no merge of main (no conflict). No pull request.

## Note 1 (dev/programme/triage/r12-roundend.md)

Old: at its merge `c5f7feb5d6` the check reads `UNRECORDED-BARRIER` with the tree's own file and 0 violations with the base's; its parent reads 0 violations.

New: at its merge `c5f7feb5d6` the check reads `UNRECORDED-BARRIER` with the tree's own file and 0 violations with the base's; `9e8d9ab5f8`, the merge's first parent, reads 0 violations.

## Note 1 (dev/programme/triage/r12-roundend.md)

Old: Control: #4870's head reads red and its parent green.

New: Control: #4870's head `d9d013efae` reads red and `9e8d9ab5f8`, the first parent of its merge `c5f7feb5d6`, green; the head's own first parent `7160106b84` reads red.

## Note 2 (dev/programme/triage/r12-roundend.md)

Old: 104 s against 10 to 11 s. The first figure was taken under a profiler and the file does not say that the second was, so the true gain is smaller by an unknown amount.

New: 104 s against 10 to 11 s. The first figure was taken under a profiler and is not reproduced.

## Note 2 (dev/programme/triage/r12-roundend.md)

Old: output identical (about 40 %). Four runs each way at `112bd310b5`, with `ast`'s line splitter cached: 41.8 to 68.2 s against 28.4 to 36.8 s, output identical, median about 31 % less. Both are over the 20 % line and far from the register's first pair.

New: output identical (about 40 %). Four runs each way at `112bd310b5`, with `ast`'s line splitter cached: 41.8 to 68.2 s against 28.4 to 36.8 s, output identical, median about 31 % less. `ast` asks its splitter for a different number of lines for each node, so a cache keyed on the splitter's arguments mostly misses, which may explain the smaller figures. With each file split once and the lines kept, two runs each way: the review at `probe/pre-t-review-r13-records-4` took 9.3 and 9.1 s against 35.7 and 40.0 s as it is (about 76 % less), and a second measurement at `112bd310b5` took 21.8 and 21.2 s against 64.9 and 69.6 s (about 68 % less), output identical in both. All are over the 20 % line; the review's split-once times are at or under the register's 10 to 11 s.

## Note 3 (dev/programme/HANDOVER.md)

Old: its trial run is read; the third, #5048, reviewed merge at `bafd9cb66c` after a first build, `ad52e4eac4`, was blocked.

New: its trial run is read; the third, #5048, reviewed merge at `52fc2a7f85` (a merge of `main`; the verdict is carried from `bafd9cb66c`) after a first build, `ad52e4eac4`, was blocked.

## Note 4 (dev/programme/RULINGS.md)

Old: `pump-recipes`, `hot-water-device`; refused `typed-prices`; the rest later.

New: `pump-recipes`, `hot-water-device`; refused `typed-prices`; `calm-releases` is answered by the releases entry above; the rest later.

## Note 5 (dev/programme/triage/r12-roundend.md)

Old: the dead-member census in `tests/structure.py`, which keys classes by name;

New: the dead-member census in `tests/structure.py` (the lead said it keys classes by name; `_member_and_field_maps` keys by module, class and member);

## Evidence
- Note 1: `fold_ledger.py check` run at `d9d013efae`, `c5f7feb5d6` and `7160106b84`: 1 violation each; at `9e8d9ab5f8` and `0bd38e01a5`: 0; the three red ones with `9e8d9ab5f8`'s `tests/entities.py`: 0.
- Note 2: `p2_fact_twice.py` at `112bd310b5`, two runs each way, side by side on 4 cores: 64.9 and 69.6 s as it is, 21.8 and 21.2 s with `ast._splitlines_no_ff` splitting each source once; four outputs same sha256. The review's 9.3/9.1 and 35.7/40.0 s are quoted from its RESULT.md, not re-run on its box.
- Note 3: `gh api` at the time of the commit: #5048 open at `52fc2a7f85`. The brief said a delta review was running; it has since posted `Fix review: merge 52fc2a7f85` (16:12Z), approved at that head, carried from `bafd9cb66c`. `review_carry.py bafd9cb66c 52fc2a7f85` itself answers `FRESH-REVIEW`. The text states the posted verdict. #5050 is named nowhere in HANDOVER, so nothing changed for it.
- Note 4: `CARDS.json` holds 41 cards, `calm-releases` among them. That the releases ruling is its answer is taken from the brief.
- Note 5: `tests/structure.py` `_member_and_field_maps` read at the head.

`brief_lint.mjs` exit 0; `policy_lint.mjs` 0 errors, `--budgets` exit 0. The red history was not read here (boxlint).
