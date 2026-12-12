Fix review: merge 42e3dcb660e00b6ba02b0deb067442390b7d3e45

bus-nonce: 31ae45e54d042ba800ac14edcd60cdcf
pending-ci: gate

Round: 4, the delta over round 3's `merge` at 5c03be994f. Rounds 1 and 2 blocked and round 3 approved, so this round is a delta and not a re-cut. `review_carry.py 5c03be994f 42e3dcb660` prints `FRESH-REVIEW`, because `252355b59b` is not the automatic merge of its parents, so the verdict does not carry. The PR's own three-dot diff against its merge base matches round 3 line for line in `custom_components/`, `dev/audit/`, `tests/features.py`, `tests/features_inputs.py`, `tests/features_model.py` and `tests/guard_pins.py` (sha1 of the +/- lines). The delta is main's history (merge base c9ec8f16 -> dc0facbae7), plus three things: `tests/closures.json` (a `features_inputs.py` closure entry and re-recorded seconds), `tests/structure_budgets.json` (`class_excess_loc` merged to 16855 by the ledger driver), and `owner`/`due` fields on the three `UnflaggedCharge` CMP_BOUND survivor-triage rows. There is no production delta, so the review is not widened.

## Findings

- Follow-up: round 3's short-interval `end()` arm finding (`dt_h <= 0.02`, no check of its own) is unchanged at this head, because the production diff is identical. Carry: dismissed: round 3 dismissed it on the same diff (one branch and one call, its gap side pinned, a resample within 72 s)

## Evidence

- Head re-read over REST: `pulls/4173 .head.sha` = 42e3dcb660e00b6ba02b0deb067442390b7d3e45 (`ev/head_reread.txt`), measured in a detached worktree at that SHA. The body's `## Head` names the same SHA.
- Roles current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- Merge resolution: the head differs from `git merge-tree --write-tree 5c03be994f dc0facbae7` only in `tests/closures.json` (one recorded seconds value) and `tests/features_inputs.py`. In `tests/features_inputs.py` the conflict between this PR's `UnflaggedCharge` block and main's #4001 part E block was resolved as a union that keeps both blocks, with no conflict markers left. The head runs 69 checks, 55 from this PR and part E's from main.
- Merge with main: `git merge-tree --write-tree origin/main 42e3dcb660` rc 0 (origin/main = dc0facbae7, the head's own merge base).
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` at head: `ALL 69 FEATURE CHECKS (inputs) PASSED` (`ev/features_inputs.head.out`). Under every kernel: `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none` (`ev/kernels.out`).
- Mutation at head, reviewer's hand mutants (`ev/mutants.out`). Each of these fails the `_uf_cut` check ("a real 4 K draw whose unflagged charge holds a plant-frozen sample ... books ..."): delete the plant-freeze `end()` (:623), delete the gap `end()` (:634), drop `cleared or` (:673; it also fails the coarse-counter check), and `end()` returns `[]`. Reverting `custom_components/` to the merge base reds the script (AttributeError: `DhwProfileLearner` has no `standby`).
- Vacuous probe (`proto/vacuous-probe`, base dc0facbae7): `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (13 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.out`).
- Structure at head: `ok   class_excess_loc 16855 <= 16855`, `STRUCTURE RATCHET PASSED` (`ev/structure.out`). The budget moves down from main's 16946, and no `*_budgets.json` leaf rises.
- Survivor-triage delta: the three CMP_BOUND rows (`_joins` 98274c5c, `step` 69f247d5, `step` 79f82f21) gain `owner: debt:D3-s3` and `due: 2027-01-11`. Their reasons and `old` lines are unchanged from round 3, and these are float-equality boundaries.
- Untouched (three-dot against dc0facbae7): VERSION, manifest, RELEASE_NOTES, `claimed_drift.txt`, `card_claimed_drift.txt` (`ev/untouched.out`, empty).
- Red outside the owed set: `tests / replay` concluded failure at head with `2 of 206 replay checks FAILED`, both `cycle_cost` cpu_ratio (owner-2026-10-30-away 600.7 over 589.7; synthetic-dhw-only 2.195 over 2.022). It passed at 5c03be994f on the same production diff. `tests / replay` is not in `merge_train.py owed-reds`, so it owes no answer and blocks nothing. To check for a regression anyway, I ran interleaved `replay.py --one synthetic-dhw-only.json` at head against main dc0facbae7 on this machine: head 2.357/2.315/2.543, main 2.334/2.446/2.388, medians 2.357 against 2.388, so there is no rise from the PR (`ev/replay_interleaved_dhw_only.out`).
- CI: `merge_train.py classify 42e3dcb660... --pr 4173` read `WAIT ... pending: gate red: none` (rc 3) on every poll from 13:20 to 13:51 UTC (`ev/classify.out`). The lanes still running at the last read were `tests / coverage-ratchet`, `tests / graders-head-copy` and `tests / lane-proofs`. The review is complete, so I am returning it with `pending-ci: gate`.
- Finder's harness (`m5_tankfall.py`) and companion: not re-run, because the production delta is empty and round 3 measured them on this diff. Heavy `tests / mutation` is cited from CI (success at head).
