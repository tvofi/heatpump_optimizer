Fix review: blocked 60783008d5dbf05132cd9b06913f2380156e4906 class-open: axis an entity's state unenumerated (e.g. processOn)
pending-ci: gate

R12-MOVE-M5-CARD-SPLIT, part 1 of 4, round 2, read as the delta 66417391a7c5..60783008d5db (one commit, the card and `tests/card.mjs`). Base 3d8f8bb614fb8ea0a2c2f3b96d02f59e549e8411. Design d7b6d60b4246. Body read at f9eb114c, which is still the live one and was not updated for this head.
The repairs asked for in the code are made and are sound. The search by shape finds one more reader of an entity's state, and the new check cannot see it.

## Blocking

1. **`processOn` (card line 19338) turns an entity's state into a number by itself, and nothing names it.** After its on and off words it runs `parseFloat` on the lowered state text and gives null when that is not finite. This is `processNumber`, the function directly above it.
   Measured: over 13 states ("0", "1", "2.5", "-1", "", "12abc", "abc", "unknown", "unavailable", "Infinity", null, undefined, 3) `processOn` equals `processNumber(st) > 0`, null kept as null, 13 of 13. It differs from `stateNumber` on "", "12abc" and null.
   The new check in `tests/card.mjs` says an entity's state becomes a number in `stateNumber` and three named readers, and its comment says "every function". It passes only because the state goes through the local `s` first: with `parseFloat(st.state)` in that line the same check refuses, and names `processOn`. The design, the body and the verdict before this one do not name it either; the last is this review line's own miss.
   The same gap lets a repaired copy return: `solarFallback` written as `const raw = st.state, v = Number(raw)` passes the check.
   To clear: let `processOn` call `processNumber` for its number, or name it with its reason in the check's list. Let the check follow a state through one local, or say in its comment that it reads direct conversions only.
   Carry: R12-MOVE-M5-CARD-SPLIT

## The findings of d67b09da

- `SetupPage.solarFallback` calls `stateNumber`: **resolved**. Old against new, 104 inputs, 15 distinct answers, 0 differ.
- The block fails with the copy put back: **resolved** for the copy as it stood, and for a unary plus. Not for a copy through a local (finding 1).
- `processNumber`: **resolved**. Its reason is in the card's comment and the check's; the body has none. The reason is right for "", and leaves out "12abc", which is 12 there.
- `healthInputsHtml`: **resolved** by calling `readNumber`, so no reason is owed. Over 625 pairs it moves only where a value is "".
- The list of readers by shape: **open**, finding 1. The other readers found are `stateNumber`, `absorb`, `advisorRow` and `processNumber`, all in the check's list. `onePrecision` at line 21195 rounds the text it shows and answers no number; three sites read a state as a date.
- The body's sentence on a null history row: **open**, note below.

## Notes

- Note: body-claim: the body still says a null history row "logs a hole where it threw". It throws at the base and at this head, for a sensor row and for an action row, on reading `last_updated` of null (at the base the action row threw one step earlier, on `state`). A row whose state is null logs a hole at both.
  Carry: dismissed: wording of the body only, owed with the next push
- Note: body-stale: the body names 66417391a7c5 as its head and 2317 checks; this head has 2319. Its list of inputs that read differently lacks this commit's: "" as a price, a chart point, a tank temperature or minimum, or an input's age is now missing where it was 0; a null tank temperature no longer reads as 0.0 degrees; a minimum given as text prints as a number.
  Carry: dismissed: paperwork, owed with the next push
- Note: missing-as-zero: some number formatters still have no test for null, so null would read as 0 there, for example `num` at line 14411 and `processMaxTemp` at 20181. They are not copies of `readNumber` and this commit does not touch them. Whether the backend can publish null to them was not traced.
  Carry: dismissed: outside this delta and not shown reachable

## Measured by this reviewer

The harnesses are this reviewer's own unless named; they are not committed.

- Old against new functions, a cross of 25 odd values, the previous head against this one: `priceNow` 625 cases, 32 differ, all with a "" price; the chart point 25 cases, 1 differs, ""; the tank line 625 cases, 51 differ. Of those, the ones read were a null or "" temperature or minimum, or a minimum that is not a number type.
- What the backend sends, by reading: prices and ages are rounded floats or None, so the "" cases are out of its reach. The published hot-water minimum was not traced to its writer.
- The two new checks alone, on nine versions of the card: this head passes; the previous head is refused by both; the copies of `solarFallback` (two spellings), `healthInputsHtml`, `priceNow` and `buildSeries` are refused; `processOn` without its local is refused; `solarFallback` through a local passes.
- `tests/card.mjs`: exit 0 on all three trees; 2319 ok here, 2317 at the previous head, 2307 at the base.
- `tests/card_drift.mjs` against 3d8f8bb6 and against 66417391: identical in all 50 states.
- `score.py --diff 3d8f8bb6`: dS +0.1844, card_clone_copies 99 -> 87, card_rule_copies 67 -> 39. Against 66417391: dS 0, no metric moves. `tests/ci_budgets.json` records 87 and 39, both lower, and this commit does not touch it.
- Base to head changes three files: the card, `tests/card.mjs`, `tests/ci_budgets.json`. No claim file, golden, `VERSION`, manifest or release note.

## Not run here

- The gate, `tests/card_browser.mjs`, `tests/entities.py` and the closing `carry_audit.py check` (no review packet came with this dispatch).
- Pixels in Chromium were not taken again for this delta; the round before measured them.
- The whole of `tests/card.mjs` on the mutated cards: only its two new checks were run there.
- The red history of the commits below this one.
