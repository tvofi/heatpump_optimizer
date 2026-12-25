Fix review: merge 121a35d6012e767ff523e4fb3749197b49ee0eb5
pending-ci: gate

The change from d731a13c (verdict: `probe/pre-batch-tools-d731a13c-local`) to this head: one commit, `tests/entities.py` only, 19 lines added and 10 removed. The earlier verdicts stand for the rest.

## What it repairs

`tests/entities.py` ran whole at d731a13c (`ciproxy/tb15-entities`): 3 of 3401 checks failed, all three from joining this batch's stricter barriers with batch D1's code. The commit answers exactly those three.

- `P2 owners: every registry fact has a null-control plant`: D1's fact `dso_product_write` had no plant. It has one, a second caller of `apply_catalog`.
- `each P2 fact fails on a new sibling outside its owner`: four plants named the old step tail. They now name D1's `run_writers` list. The check still requires each anchor to stand exactly once in the coordinator.
- `R10 N-no-expiry barrier`: `zone_learning.py`, `_rows`, is listed with a count of one. The reason is true: an interval starts at one of the record's own cycles and one longer than `_longest_h` is refused. The reviewer drove it at 32ae616b: after a six-hour hole the first cycle teaches nothing, and reversing the calling held across the hole changes nothing.

## What the reviewer ran

The P2 owner block and the R10 barrier, cut out of `tests/entities.py` at this head, on this head's package:

- head: all green;
- the new plant dropped: the first check red, alone, naming `dso_product_write`;
- the rule for `apply_catalog` made blind: the fact's own check and the null-control check red;
- the valve writer in the real list without its fence: `fenced_cycle_step` red, naming the line in `_async_step_tail`, and the null-control check red;
- a second lookup of the same kind added to `zone_learning.py`: the R10 barrier red, naming it. The entry lets through one site, not the file.

The head merges with main at v11.2.0 without a conflict.

## Findings

1. Note: entry wording: the list entry ends "R12-SIMPLIFY-P02 bounds or removes it". The review of that lookup found that no bound is needed, so the reason alone carries it.
   Carry: dismissed: half a sentence in a test's list, true until that group lands

## Results of the boxes at d731a13c, as far as they were read

- Green: `tests/features.py` (6486 checks), the nightly check in real Home Assistant (72 checks), the suites of `ciproxy/tb15-suites` (`tests/golden.py` on its second run; the first found no merge base).
- `tests/harness_headers.py`: 1 of 119 red. `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py` used 255.4 s of processor time against 240. That file is main's, and the package differs from main at v11.2.0 only in one comment, apart from the version, so the batch does not cause it.
- `tools/policy/agreement.mjs`: refused, because the box gave it text where it reads JSON. No reading of the tree; it is owed again.
- Self-tests: 70 of 150 ran, none red. The rest, that of `batch_build.py` among them, did not run.

## Still owed before the merge

- `tests/entities.py` whole at this head, the other 80 self-tests, the agreement check, and the closures recording.
- The 11092 inert reads from 99585f95 stay open until the closures recording is green.
  Carry: R12-CLASS-CLOSE-GOV

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
