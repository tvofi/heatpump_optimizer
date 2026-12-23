Fix review: merge cd003e1e1c1aab8ba06b938950b0c953298f9a32

bus-nonce: 573e5d853bcee54e1d0611f067e03703
pending-ci: gate

Delta review of 6e8539285c92..cd003e1e1c1a, one merge of main 114a0cb4, which now holds #4852, #4842 and #4853. It replaces the verdict on `probe/pre-4851-ba78dc5a-local`, whose head was dropped. This reviewer's merge verdict at fbebb2f2 (`probe/rev-4851-a992e1c5`) covered the product change, which is on main already.

## What is left (`ev/delta.txt`)

- **Against main the pull request is one added file of six lines**, the mutation row for `PredictiveInsightSensor.native_value`. No production code, test, budget, golden or claim file differs from main.
- The merge conflicts in three ledger rows that both sides added. The head takes main's version of each, and equals git's automatic merge everywhere else.
- The row clears what it is for: `sensor.py:1411` is unpinned on main and pinned here. Unpinned sites go from 559 to 558, none added.
- The row names the line that is in the source, a final `return None` in a method annotated `-> str | None`.

## Not run

- The kill itself was not reproduced. The row rests on the mypy count in `tests/typing_ruler.py`, which only the pinned typing toolchain runs. Without it the script skips the count and is rc 0 with and without the line. By reading, strict mypy reports a missing return statement for this edit. The row records the kill as measured at d1924d8e.
- Any other test script at this head, and the full gate. pending-ci: gate

## Findings

- Note: docs-stale, from the verdict at fbebb2f2: `docs/configuration.md` lines 1118, 1123 and 1179 (at this head) still name the duty verdict *unknown*. Carry: R12-TEXT-docs-mechanics
