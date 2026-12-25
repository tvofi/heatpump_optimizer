Fix review: merge d731a13c80846eefca38470371d63e41a70608d5
pending-ci: gate

Closing verdict of the tools batch: the change from 4bdbb6b4 to this head. The earlier parts are judged in `probe/pre-batch-tools-21796090-local` and `probe/pre-batch-tools-4bdbb6b4-local`. By reading and comparison; the reviewer ran no suite, no self-test and no ratchet.

## What came in

- 4acb2bad merges the root cause "no plan held back" (e6300cdf, own `merge` verdict). No hand edit. The functions that the new nightly check replaces exist in the joined coordinator.
- 4a1494e6 merges the batch builder at 3bd8e73b. No hand edit. The builder, its self-test and its page are byte-equal to fd9bd9ad, which has its own `merge` verdict. 3bd8e73b adds main at v11.1.1 to it, with main's structure file. The version, manifest and release notes are main's.
- a99100dc moves `tools/release/**` from D5 seat s5 to s1, with the steps M1 to M4 it had before. Nothing leaves the examined set.
- d731a13c changes `tools/ci/selftest_closures.json` only. The file is byte-equal to the one the recording run at a99100dc left (`ciproxy/tb-scope-a99100dc` at 0336c8f9e77f, exit code 0). Parsed, one step differs: `mutant-driver-anchors` now names `dev/audit/harnesses/mutant_guard.py` and its directory. `dev-controls` was recorded again and came out the same.

The head contains main at 381da76e, and merges with it without a conflict.

## Findings

Both notes of the verdict at 4bdbb6b4 are settled: the two steps are recorded again, and the body names both limits of `ledger-growth`.

No new finding.

## Not run or not seen at this head

- `tests/entities.py`, `tests/features.py`, the other suites, the nightly check in real Home Assistant, the instruments' self-tests (that of `batch_build.py` among them), `structure.py`, `class_ratchet.py`, `check_scopes.py` and the closures recording. No result of the ordered boxes for these was seen. The merge waits for them.
- The 11092 inert reads from 99585f95 stay open until the closures box at this head is green.
  Carry: R12-CLASS-CLOSE-GOV

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
