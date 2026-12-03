Fix review: merge dc7cb92eb193c48b5d5c4cf371c2aacade2618aa

bus-nonce: 9c3611d4bd86d895c155d98ccc7d3809
pending-ci: gate, governance / instrument-self-tests, tests / closures, tests / coverage, tests / fast (3.14), tests / mutation-pins, tests / replay

## Evidence

- Round: first (no prior verdict on this PR). Roles diff `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty: the contract is current.
- Head reviewed: `dc7cb92eb193c48b5d5c4cf371c2aacade2618aa` (`ev/HEAD.txt`), the PR's live head (pulls API). Merge base with origin/main `1951a954a9f008194ce10c6b527b8447c436ec71`.
- Merge with main: `git merge-tree --write-tree origin/main <head>` rc=0, tree `5d0dbbe5eb`, no conflict (`ev/merge-tree.txt`).
- Defect reproduced at the merge base. Reviewer-built harness, not the finder's: the head's `tests/plan_view.py` cut before the predicate-grid block, with its one `_build_plan_views` call reverted to the base signature, run at `1951a954a9`. 4 of 6 rows part: `past the boundary, step 1 on`, `space boost on an off step`, `hot-water step` and `fixed comfort mode on an off step` each print `('heating', False, False)`. The null rows `solve instant, step 0 off` and `past the next boundary, off again` agree (`ev/plan_view.base_rows.log`). At the head, all 6 rows match (`ev/plan_view.head.log`). This reproduces the body's `rows 6 mismatched 4` -> `0`. The body's own rows harness, `status_pill_rows.py`, is out of tree and was not available; this run is the equivalent.
- Figures re-derived at the head with `PYTHONPATH=tests/hastub python3 tests/plan_view.py` (rc 0): `status pill grid: actions 240 climate heating 144 residual ... 54 parted 0` and `status pill census: steps 96 heating steps 39 parted []`. Both equal the body. `node tests/card.mjs`: `ALL CARD CHECKS PASSED`, with 7 `OWNER-STATUS-PILL` checks (`ev/card.head.log`).
- Mutation proof, reviewer's own driver (`ev/mutants.log`): command `plan_view.py` then `card.mjs` at the head. NULL is clean. 11 of 11 mutants are KILLED:
  - R1: the fix deleted (`_build_data_dict` passes no action). Kills plan_view and card, as the body's mutation proof states.
  - R2: space `active_now` back on the step-0 rule.
  - R3: DHW `active_now` reads the space channel.
  - R4: `channel_heating_steps` ignores `runs`.
  - R5: `runs=[True]`.
  - R6, R7: `action_heating` drops either arm.
  - R8: the climate keeps a rule of its own.
  - R9: `_next_slot_start` reads `active_now`.
  - R10: next slot is always slot 0.
  - R11: the split's keys swapped.
  - Survivors: none.
- Class (step 6): ran the body's rule, `git grep -n "active_now" -- custom_components ':!*.md'` plus `git grep -nE "hvac_action|action_heating"` (`ev/seam_active_now.txt`). Every hit is in the diff or dispositioned in the body: `sensor.py:1572` native_value, `sensor.py:1659`, `diagnostics.py:278`, the `payload.py` types, `card.js:10222`, and `inputs.py`/`replay_doc.py` (other entities' `hvac_action`). No open seam.
- Publish paths checked: the only publish that skips `_build_data_dict` is the diagnosis republish at `coordinator.py:10432`, `{**self.data, "insight": ...}`. It carries the old payload's `current_action` and plan views together, so the climate and the pill still read one action. Nothing mutates a published `current_action` in place.
- Idle fallback: `optimizer._idle_action` publishes `power = min_electrical_power` with `heat_pump_on False` and no `power_normalized`, so `action_heating` is False and `action_heating_channels` gives `(False, False)`. The `runs` gate holds.
- Ratchet: `python3 tests/structure.py` rc 0 at the head (`ev/structure.head.log`). `class_excess_loc` 17049, `max_class_loc` 7633, `functions_cc_over_25` 6 and `module_excess_loc` 21801 each equal the re-recorded budget. Every move is downward; no raise.
- Step 5: `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and both claim files are untouched (three-dot `--stat` is empty).
- Step 14: the four deleted `killed_by` pins anchor on lines this diff removes (`climate.py` `power_norm` test, both `_build_plan_views` `active_now` BOOLOPs, the `sensor.py` `active_now` branch). That is earned by the change, not by the instrument.
- Architecture score: not re-run here; this cites CI's `arch-score` at the head (fix-review step 11, heavy runs are cited).
- Red checks: `owed-reds` includes `tests / mutation` (`ev/owed-reds.txt`). The body answers it under `## Red checks`: predicted by `prepr.sh` step 6d, with `mutation-autofix` to pin the seven unpinned sites (ci-autofix.md).
- CI at the head: see `ev/classify.log`.

## Findings

- Note: figure: the body's `module_excess_loc 21808 -> 21806` was measured at the older merge base `7c9ffb609dca`. At the current base `1951a954a9` the budget moves 21803 -> 21801. The delta is the same -2, and the measured 21801 equals the recorded budget. Carry: dismissed: paperwork, re-derived at the current base, no code consequence
- Residual: the climate reports heating while the pill reads Idle in one case: `heat_pump_on` is True and both shares are at or under `CHANNEL_ACTIVE_KW`, which a boost block on both channels can produce (`boost._zero_blocked`). The body states this, and the grid pins its count (54 of 240). No duty is served there, so Idle is the truthful channel reading. Carry: dismissed: residual stated and pinned in the PR, no duty served, no later stage depends on it

## Red checks

- `tests / mutation` (job 143954459275, owed): `MUTATION TABLE REFUSED -- 1106 unpinned site(s) against 1104 at the ratchet base 1951a954a9, 7 of them added by this diff`. The 7 `ADDED UNPINNED` sites are exactly the seven listed under the body's `## Unpinned sites`. The body answers the trigger: `prepr.sh` step 6d predicted the red before the handoff, and `mutation-autofix` owns the repair (ci-autofix.md). My R1–R11 kill the same lines with `tests/plan_view.py` (`ev/mutation-job-tail.log`).
- `gate` (jobs 143963239222, 143963331106, owed): `FAIL run(s) [47018247999] at this head are still being judged; their gate decides`. This is an aggregate over in-progress runs, not a defect of its own.
- `tests / nightly-status`: red, not in `merge_train.py owed-reds` (`ev/owed-reds.txt`), so not owed an answer.
- `governance / instrument-self-tests`: still in progress at the verdict (the packet's `introduced-red: unreadable` refusal). Not concluded, so not judged here.
- classify printed `WAIT ... pending: gate red: none` from 02:21Z to 02:51Z (`ev/classify.log`), naming no context, so the `pending-ci` contexts are the in-progress ones in the live check runs (`ev/check-runs.txt`).
