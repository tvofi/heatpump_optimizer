Fix review: blocked c31f470809dc10858b460e9c1c599987a45cb2a8 mutation-vacuous: M6 carried-approval head-moved class, M7 mandate-approval head-moved class

bus-nonce: 4820e30aa9ca0cac00648611b6981aaa

## Block

- mutation-vacuous: the body says that "the three approve-step stops at a head the branch moved off (`land`, the carried approval, the mandate approval) carry `HEAD_MOVED`". At this head, removing `cls=HEAD_MOVED` from the carried-approval stop (`tools/audit/seat/merge_train.py:2917`) or from the mandate-approval stop (`:3110`) leaves `merge_train.py --self-test` at `850 checks, 0 failed` (ev/mutants.txt, M6 and M7). The body says it leaves these two unpinned. But each one is a production line that this fix changes and claims, and no check fails when it is deleted. `land`'s marker is pinned by the check `skip classes: \`land\` at a head the branch moved off stops [HEAD-MOVED]` (M5 KILLED). The same kind of check, one driving the carried-approval path and one driving the mandate-approval path at a moved head and asserting `Stop.cls == HEAD_MOVED`, would kill both. Survivors (driver ev/mut_driver.py at this head): M6 carried-approval head-moved class; M7 mandate-approval head-moved class.

## Findings

none

## Evidence

- HEAD reviewed: c31f470809dc10858b460e9c1c599987a45cb2a8 (ev/HEAD.txt); round 1 (first round, full scope). The PR body's `## Head` names this SHA.
- Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- CI: `merge_train.py classify c31f4708... --pr 3949` -> rc 0 `GREEN c31f470809dc10858b460e9c1c599987a45cb2a8 pending: none red: none` (ev/classify.txt). `tests / nightly-status` failure is not in the `owed-reds` set (ev/owed-reds.txt), so no answer is owed.
- Merge with main: `git merge-tree --write-tree origin/main c31f4708...` rc 0, no conflict.
- VERSION, the manifest and RELEASE_NOTES are untouched: the three-dot diff touches only dev/programme/delivery/3949.md, tools/audit/seat/merge_train.py and tools/audit/seat/train.sh. No claim files are touched, so there is no drift to compare.
- Self-tests at the head: `merge_train.py --self-test` -> `850 checks, 0 failed`, matching the body. `train.sh --self-test` -> ok (ev/train-sh-selftest.txt). I did not re-take the base figure of 841.
- Mutants (ev/mutants.txt; each run with the full merge_train self-test, file restored afterwards and `git status` clean): KILLED M1 (READMIT_ON_GREEN out of READMIT_SAME_VERDICT), M2 (GREEN test dropped), M3 (carry result ignored), M4 (HeadRed TIMEOUT class), M5 (land HEAD_MOVED), M8 (--only ignored), M9 (fetch dropped), M10 (readmit_refusal not called), M11 (unreadable head), M12 (live_classify on_main True), M13 (pre-flight park branch dropped), M14 (verdict-mismatch guard dropped). SURVIVED M6 and M7 (see Block).
- Class enumeration: I ran the body's grep over the production lines (ev/seams.txt). It returns the three `Stop("approve", "head moved...")` sites, the two `raise HeadRed(` sites and `settle`'s `"TIMEOUT" in red`, matching the body's disposition. The proof-level `Stop("proof", ...)` stops the batch and is not a per-entry skip.
- Finder's harness: the body says none exists (the group is a proposal, not an audit finding). The self-test `_skip_readmit_self_test` is the fixer's instrument.
- Design observation: `readmit_refusal` (a `classify` network read, a `git fetch` and `review_carry.py`) runs inside `train_add`'s `queue_lock`, the same place as the pre-flight re-read it absorbed. A slow read delays a live train's `queue_take` for that long. The precedent existed already, so this is not a block. Carry: dismissed: evidence, not a finding
