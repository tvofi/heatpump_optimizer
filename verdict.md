Fix review: blocked 24e881b9640683a1f26765c9f97c1ef37195ed7f test-copies-formula: tests/features_model.py `_sm_loss` is a copy of StandbyCooling.async_learn's loss formula, and one check asserts against that copy
pending-ci: gate

Round 1. Group R12-LEDGERED-SURVIVORS part 2, read from batch D1 `2a8916ad`. Everything else asked for holds; the block is one check, and a delta review of it is enough.

## The blocking finding

1. `tests/features_model.py`, `_sm_loss(start, end, hours)` returns `-np.log(end / start) / hours * _sm_dl.DHW_COOLING_REFERENCE_DELTA`. That is production's own computation (`StandbyCooling.async_learn`: `-np.log(end_delta / start_delta) / dt_h`, then `* DHW_COOLING_REFERENCE_DELTA`), reading the same constant. "a faster loss moves the rate by 2 %" then asserts the learned rate equals `0.98 * 0.4 + 0.02 * _sm_loss(30.0, 29.0, 1.0)`. `tests/README.md`, "A test must never re-implement what it is testing", forbids a copy of a production formula that the test asserts against.
   Measured: with `DHW_COOLING_REFERENCE_DELTA` at 1.5 times its value the learned rate moves from 0.408951 to 0.417426, and this check stays green, because the copy moves with it. What the check does pin: its survivor (`DHW_COOLING_ALPHA_UP` doubled), the alpha branch, and the logarithm all turn it red, so it is not vacuous.
   Fix: assert the value, `0.40895077583784073`, in place of the expression. `_sm_at` may keep the helper: it only searches for an input that lands on a bound, and its check asserts what production did with it.
   Carry: R12-LEDGERED-SURVIVORS

## Notes, none blocking

2. Note: mutation-pins: the ratchet half of `mutation_table.py --scope changed --base origin/main` passes on the head (328 unpinned, 474 at main; "the ledger agrees with the deterministic inventory"). The head contains main's tip, so head merged with main is the head's own tree. The drive of its 10 sampled mutants, all in D1's production lines, had not ended when this was published, so its final rc is NOT confirmed here. Read it from CI's `mutation` lane.
   Carry: R12-LEDGERED-SURVIVORS
3. Note: entities: `tests/entities.py` was cut by this review's 1500 s limit while other runs shared the box. The `FAIL` lines printed up to there sit in the self-test blocks that plant failures; I read them by their neighbouring `ok` lines, not one by one, and the end was not reached. The seam freeze check it holds, run alone (`features_freeze.py --check`), holds with 0 refusals. Read the script's result from the gate.
   Carry: dismissed: the gate runs the whole script on the pull request
4. Note: twin-pin: `dhw_learning.py` `StandbyCooling.async_learn` CMP_BOUND 08ecedb1 is recorded as killed though one of its two mutants (start_delta) is equivalent. The row and the body both say so, and the proof holds: the end is never above the start, so a start at the minimum either ends below it or measures a loss of 0.
   Carry: dismissed: disclosed in the row and in the body

## What was checked

- Mutation proof, my own driver (`ev/mut.py`, sites from the inventory, scripts cut at the end of the new section): 143 mutants under 131 anchors. Under the 92 `killed_by` anchors, 100 of 102 turn a check of the new section red; the other two are the start_delta twin and the `_DAY_BITS` syntax error, both as the body states. All 41 under the 39 `equivalent` anchors stay green. The unmutated scripts are green, and no mutant turned an earlier check red first. Per mutant: `ev/mutants.tsv`. The scripts were cut, not run whole.
- `_DAY_BITS`: its generated mutant is no program, so I drove two real ones (bit 0 added, bit 7 dropped). Both turn the day-bitmap check red (`ev/extra_mutants.txt`).
- Equivalence: the 39 reasons were read against the source and hold on the values the code can reach. The schedule, defrost clamp and interpolation, blend and price-model claims were also driven, original against mutant, on random and boundary input, stored payloads included: 0 differences (`ev/equivalence.py`). The others rest on reading.
- Other checks of the five sections call production and compare with values. No other formula copy found.
- `git diff 2a8916ad HEAD -- custom_components` is empty: no production line changed, for a mutant or otherwise. No budget, golden, claim, closure or version file changed; `structure.py` passes and `class_ratchet.py` exits 0.
- Register: 366 rows to 239, 127 gone, none added or altered; each gone row has a new ledger row, and the four extra anchors are the ones the body names. No row of the thirteen modules is left.
- Class rule: the modules are a stated list, and the register holds no remaining row for them. Steps 2, 3, 4, 6 (D12), 16 and 17 have no object here, as the product is byte-identical.
- Merge with main is clean. The red history was not read here. No review packet was dispatched, so its closing self-audit was not run.
