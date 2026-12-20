Fix review: merge b195a528215fa208185b63a43cdf04caa4075654

bus-nonce: e76e4b10ae34ce7c28c1d192f8b11a48

Round 3 is a delta review over the reviewed head c87b3f8b. The delta is the single commit b195a528, which changes four values in four `tests/closures_recorded/` files. None of it is under `custom_components/`, so the review does not widen.

## Findings

- none

## Evidence

- Head reviewed: b195a528215fa208185b63a43cdf04caa4075654 (ev/HEAD.txt). It equals REST `pulls/4336` `.head.sha` (ev/pr_rest.txt), and the body's `## Head` names it.
- Previous block (merge-lossy) is resolved. I ran `closure.recorded_table()` at the head against `git show <ref>:tests/closures.json`'s `recorded` (ev/recorded_check.py).
  - Against 346ae68d, the main the resolution merged, it printed `44 44 differ: []`.
  - Against current origin/main c5caddb8 it printed the same (ev/recorded_check.txt). No main commit since 346ae68d touches `tests/closures.json` or `tests/closures_recorded/`.
- Null control: the same check at the previous head c87b3f8b names exactly the four scripts the block listed: `tests/entities.py` rc 0 vs 1, `features_dhw.py` 3.3 vs 0.9, `features_plan.py` 1625.4 vs 769.7, and `golden.py` 1.8 vs 0.7 (ev/recorded_check_prev_head.txt). Reverting the delta therefore brings the difference back, so the check is not vacuous.
- The body's `## Head` states the four values and the `differ: []` check, and both match. Its 07742b6a paragraph now discloses that this merge kept the branch's values and that the next head corrects them.
- Merge: `git merge-tree --write-tree origin/main b195a528215fa208185b63a43cdf04caa4075654` exited 0 against main c5caddb8 (ev/merge_tree.txt), so there is no conflict.
- Role files: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. Nothing under `custom_components/` changed, so `--kernels`, the D12 matrix and the mutation proof of a production line do not apply. The delta is data and writes no code line.
- CI: `merge_train.py classify b195a528215fa208185b63a43cdf04caa4075654 --pr 4336` printed `GREEN b195a528215fa208185b63a43cdf04caa4075654 pending: none red: none` and exited 0 (ev/classify1.txt).
  - The packet digest shows `tests / nightly-status` failure, which is not in the set `merge_train.py owed-reds` prints (ev/owed_reds.txt). It is owed no answer and blocks nothing.
  - `gate` is a success at this head.
- Packet: review_packet.py refused `head-ready` only because its live-head read went through GraphQL (HTTP 403 in this container). I read the head over REST and classify instead.
- Finder's harness: the packet names none. This is a machinery part, so no finder harness applies.
