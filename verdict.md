Fix review: blocked 66417391a7c5090f720fcab5edc86dc271ef2dcd class-open: axis an entity's state unenumerated (e.g. SetupPage.solarFallback)
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 1 of 4, round 1. Base 3d8f8bb614fb8ea0a2c2f3b96d02f59e549e8411. Design d7b6d60b4246.
What the part changes is sound: no pixel, text or markup moved in anything measured below. One copy of the rule it claims to have closed is still open.

## Blocking

1. **`SetupPage.solarFallback` still reads an entity's state by hand** (card line 21211 at the head). It takes the plan sensor's state object, runs `Number(st.state)` and gives null when that is not finite: this is `stateNumber`. The body says an entity's state is read in one place. The design's `rules.py` finds a state reader only by the words "unavailable" and "unknown", so it cannot see this one, and neither the design's reasons nor the body names it.
   Measured: with `stateNumber(st)` in its place, 48 of 48 inputs (12 states, 4 attribute sets, 9 distinct answers) are equal.
   The new block in `tests/card.mjs` passes with and without the copy, so no check holds it.
   To clear: call `stateNumber` there.
   Carry: R12-MOVE-M5-CARD-SPLIT
2. **Two more readers need a stated reason or the owner.** They are not equal to the owners, so leaving them may be right, but no list names them:
   - `processNumber` (line 19336), a state as a number by `parseFloat`: "" is null there and 0 in `stateNumber`; "12abc" is 12 there and null in `stateNumber`.
   - `healthInputsHtml` (lines 15031 to 15034), `age_minutes` and `max_age_minutes` as finite and not null: by reading, it differs from `readNumber` on "" alone.
   To clear: one line each in the body, or the owner.
   Carry: R12-MOVE-M5-CARD-SPLIT

## Notes

- Note: body-claim: the body says a null history row "logs a hole where it threw". It still throws at the head, in `absorb`, on `row.last_updated` instead of `row.state`. The card cannot be handed such a row today, so nothing a user sees depends on it.
  Carry: dismissed: wording of the body only, corrected with the next push
- Note: brief-count: the brief says five files; the commit changes three: the card, `tests/card.mjs`, `tests/ci_budgets.json`.
  Carry: dismissed: a count in the dispatch, not in the change

## Measured by this reviewer

The harnesses are this reviewer's own unless named; they are not committed.

- State matrix, base card against head card on the repository's rig: 1780 cases (two cards, one published state or attribute changed at a time, four topologies, English, Swedish and German, the tile, five dialog pages and the open picker). 0 differ.
- Its controls, one wrong owner each, on a part of the matrix: "unavailable" live, one plan kind for all, no layout, no input-problem attributes, "unknown" live, "" read as 0 and an empty state read as null all move cases. Undefined counted as set moves none of the 446 cases read; only the unit pin refuses it.
- Chromium: 224 cells (8 states, tile, five pages and the process card, light and dark, 375 and 1280 px). 0 differ in pixels, 0 in text. Control, "unknown" live: 5 of 45 cells differ. The pictures were compared by machine, not looked at one by one.
- History rows through `HistorySource.absorb`: 616 combinations, 0 differ; control 8 differ.
- Mutation proof: the new test block on the base card refuses 9, as the body says; 8 of 8 wrong owners refused; the head passes.
- `tests/card.mjs`: 2317 ok, 0 fail at the head; 2307 ok, 0 fail at the base.
- `tests/card_drift.mjs 3d8f8bb6`: identical in all 50 states. Golden and claim files, `VERSION`, the manifest and the release notes are untouched.
- `score.py --diff 3d8f8bb6`: dS +0.1844, card_clone_copies 99 -> 87, card_rule_copies 67 -> 39, no other metric. `tests/ci_budgets.json` records 87 and 39, both lower. The movement comes from calls to shared owners.
- The design's `rules.py` at the head: no open copy it can see for this part's seven owners.

## Not run here

- The gate, `tests/card_browser.mjs` and the closing `carry_audit.py check` (no review packet came with this dispatch).
- `tests/entities.py`: the three reds the brief gives to the base were not re-measured.
- The red history of the commits below this one.
