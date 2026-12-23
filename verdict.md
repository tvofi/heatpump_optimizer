Fix review: merge b6ae1692a59507d1426798e013fef67c1629325e

pending-ci: gate

A delta from 5bcf50b61eacf662cb68c51e2ab51158c5d854ee, the head of the last verdict (merge, `probe/pre-4878-5bcf50b6`). Another reviewer wrote that one, its ruling on the P1 record included; I read it and re-ran none of it. When this was published the pull request still stood at 5bcf50b61eac; the verdict holds once this exact commit is pushed to it.

## What changed

- 3eee22b7d528 merges #4830 at fc812189c61a, now on main. One conflict, in `class_ratchet.json`, on `measured_at` alone; the resolution keeps this branch's value.
- 008d4507dd23 adds `reads` to the three classes this pull request brings.
- b6ae1692a595 changes the self-test of `review_packet.py` only: the class digest is checked on a fixed sample of classes, no longer on the live register.

## Why the last commit was needed

On main the self-test asks for `N-unreleased-hold` as the first open class of the live `bugclasses.json`. This pull request marks that class barriered, so without the commit it turns `review_packet.py --self-test`, and `bus.sh --self-test` with it, red. The combined test 988c80f81bb7 showed both reds.

## Checked on this head merged with main 957fc661c1da

- The merge is clean, and no class of `class_ratchet.json` is left without `reads` (21 classes).
- The entries say what the scans read. Under `ci_predict.py`'s own read hook, `N-registry-leak` and `P7` opened 131 tracked files each and `N-unreleased-hold` 130; a change to any of them selects its class, and no entry names a path that nothing opened. Control: with `reads` set to `VERSION` alone, 130 of the first class's files do not select it.
- `tests/class_ratchet.py`, run for each of the three: exit 0, failed=0.
- The fixed sample pins the order. Ten mutants of `open_class_digest`, all killed by the sample's four checks: the seam hit ignored, the total ignored or ascending, the maximum ignored, no sort, seven or nine rows, the status or the kind not read, ties in reverse.
- The wrong-order control works: with two classes' counts swapped the digest lists the same classes in another order, and the check refuses it.
- Self-tests: `review_packet.py` 166 checks, 0 failed; `ci_predict.py`'s class-ratchet arm 0 failed.
- `bus.sh --self-test` did not finish on the loaded machine used here, and its packet check had not run. Three of its other checks fail there, and the same three fail on plain main; this pull request does not change `bus.sh`. The packet check runs the `review_packet.py` self-test that passed above. The cloud test owes the full run.

Not run: `tests/class_ratchet.py` over all classes at once, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, the full gate.

## Notes

- Note: merge-order: this head conflicts in `class_ratchet.json` with #4870 at f4351f9564a9 and with #4876 at 6ba90174d5cb. Of the three, each one after the first needs a hand resolution that keeps both sides, and a new verdict. Carry: dismissed: git refuses the merge itself, so it cannot pass unseen
- Note: the last verdict's notes on P1's false hits and on the unread annotations stand unchanged. Carry: #3757
