Fix review: merge feae23286e690b65e753cc9f2f0a34cee622cc12

pending-ci: gate

A delta from b6ae1692a59507d1426798e013fef67c1629325e, which I gave merge (`probe/pre-4878-b6ae1692`). When this was published the pull request stood at 5bcf50b61eac; the verdict holds once this exact commit is pushed to it.

This head contains #4876 at ce0ff526dd79, which contains #4870 at db8872358a83. Merge #4870 first, then #4876, then this one: otherwise this pull request brings their changes to main with it.

## What changed

- 0607c41b1438 merges #4876's head ce0ff526dd79. It has one hand resolution, `dev/audit/config/class_ratchet.json`. Every other file is as git and the repository's own merge driver make it.
- feae23286e69 lowers P1's count from 80 to 75 and moves `measured_at` to that merge. Nothing else.

## The hand resolution

I compared it by content: each of the file's 298 values against both sides and their common ancestor. All 298 are what a three-way merge should give; none was lost, added or changed on both sides.

## P1 at 75

- The enumerator reads 75 at this head and 80 at b6ae1692a595.
- I compared the two lists of seams. Five are gone: `wood_fuel_ready`, `silent_cap_kw`, `pull_prices`, `GridFeeSchedule.from_config` and `hybrid_source._available_step`, the five the commit names. No seam is new, so the lower count hides none.
- Both of P1's planted cases are still flagged.

## Other checks on this head

- No class of `class_ratchet.json` is left without `reads` (27 classes).
- The twelve classes that differ from main f9d635d981b8 ran under `ci_predict.py`'s own read hook: no tracked file is opened that would not select its class. Control: with `reads` set to `VERSION` alone, 432 of `I2`'s files do not select it.
- `tests/class_ratchet.py --only`, one at a time for those twelve: each exits 0, failed=0.
- `review_packet.py --self-test`: 166 checks, 0 failed.

Not run: `tests/class_ratchet.py` over all classes at once, `bus.sh --self-test`, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the closure derivation, the full gate.

## Notes

- Note: the earlier notes on P1's false hits and on the unread annotations stand unchanged. Carry: dismissed: already carried by the verdict on b6ae1692a595
