Fix review: merge e57d861c284db319c4f46b6bc90dd36277d0c628

bus-nonce: 26d88550ac240f554fb28d430ff70aa1
pending-ci: gate

## Scope

Round 1 review of PR #4042 (R11-OWNER-STATUS-PILL) at head `e57d861c284db319c4f46b6bc90dd36277d0c628`, from a detached worktree at that SHA. Merge base with origin/main: `0cb4942b935bb4e13c99bc8e07aaa14f2a326291`. The body measured against `7c9ffb609dca`; the autofix bot's `ci: merge main` moved the base, and the three-dot diff over `custom_components/` holds only the five files the body describes. The role contract has not changed on main since the merge base (`git diff <mb>...origin/main -- dev/governance/roles/fix-review.md` is empty).

## Findings

- Residual: a boost block on both channels (`boost._zero_blocked` zeroes both draws and leaves `heat_pump_on` set) still shows the pill Idle while the climate reads heating. The body states this residue and counts it: the grid's 54 rows, which I re-derived as 144 x 2/4 x 3/4. The `action_heating_channels` docstring says the pill and the climate "cannot disagree", which overstates it. No duty is served in that state, so the open question is whether `hvac_action` should read heating at all; that belongs to the climate's rule, not this fix. Carry: dismissed: residue stated and counted in the body; no stage brief depends on it
- Note: harness: the both-ends rows harness `status_pill_rows.py` is out of tree (a seat scratch file, sha1 given in the body). The committed `tests/plan_view.py` cannot run against base production: it fails with `TypeError: _build_plan_views() takes 2 positional arguments but 3 were given` (ev/base_prod_head_tests.log). So I could not re-derive the base-end figure `rows 6 mismatched 4`. As a substitute I deleted the fix (M1), which fails exactly the four parting rows and keeps the two null rows passing. That is not the base's step-0 rule, so it is no proof of the base figure. Carry: dismissed: head end committed and re-run; base-end figure disclosed as not re-derived
- Note: code: `_build_plan_views(result, action=None)` defaults to no action, and with no action `active_now` is False on both channels. Its one production caller (`_build_data_dict`, coordinator.py:8049) passes `self._current_action`. A future caller that leaves the argument out would silently publish idle. Carry: dismissed: nit, single caller, M1 kills the omission there

## Evidence

- RESULT mutation proof: I deleted the fix (M1: `self._build_plan_views(result, self._current_action)` -> `self._build_plan_views(result)`). `tests/plan_view.py` then exits 1 on the four rows named in the body, and `tests/card.mjs` prints `4 CARD CHECK(S) FAILED`, failing the same four OWNER-STATUS-PILL parity rows. The two null rows (`solve instant, step 0 off`, `past the next boundary, off again`) stay ok (ev/mut_M1.*.log).
- RESULT mutants, my own, under `PYTHONPATH=tests/hastub python3 tests/plan_view.py` and `node tests/card.mjs` (ev/mutants_summary.txt). All 9 are KILLED: M1; M2 `runs = [True]`; M3 `channel_heating_steps` ignores `runs`; M5 `action_heating` on the switch alone; M7 `> 0.1` -> `>= 0.1`; M9 `len(slots) > opens` -> `>=`; MX_space_only, where hot water never heats (card also fails 1); MX_gt_zero, where space reads `space > 0` instead of the share line; MX_nextslot_old, where `_next_slot_start` reverts to reading `active_now`. There are no survivors.
- RESULT head runs: `tests/plan_view.py` rc=0 (ev/plan_view_head.log); `tests/card.mjs` rc=0, `ALL CARD CHECKS PASSED` (ev/card_head.log).
- RESULT figures re-derived at the head:
  - `status pill grid: actions 240 climate heating 144 residual (heating, no channel over the share) 54 parted 0`. I checked these by hand: 3x5x4x4 = 240; heating = 80 rows (switch True) + 64 rows (switch not True, power_normalized 0.11 or 1.0) = 144; residual = 144 x 2/4 x 3/4 = 54.
  - `status pill census: steps 96 heating steps 39 parted []` matches the body.
- RESULT the `_next_slot_start` equivalence at the solve instant holds by construction. Slot starts and forecast `t` are both `timestamps[i].isoformat()`, and `plan_slots` merges on the same `channel_heating_steps` that the old `active_now` read at step 0.
- RESULT class enumeration, re-run in the worktree:
  - `git grep -n "active_now" -- custom_components ':!*.md'` returns coordinator.py:4885/4902 (the fix), diagnostics.py:278 (echo), payload.py:749/758 (types), sensor.py:1513 (`_next_slot_start`), sensor.py:1572 (`native_value` "heating now") and :1659 (attribute), and the card's `heatpump-optimizer-card.js:10222` (reads the attribute).
  - `git grep -nE "hvac_action|action_heating"` adds climate.py:180, which now calls `action_heating`, and inputs.py/replay_doc.py, which read other entities.
  - Every seam is either in the diff or dispositioned in the body. The class is not open.
- RESULT `python3 tests/structure.py` rc=0 at the head (ev/structure.log). The budget moves are all downward, and they come from deleting the climate's inline rule and the coordinator's two step-0 blocks, which is the change itself (step 14).
- RESULT `python3 tools/audit/archscore/score.py --diff 0cb4942b935b HEAD` prints `Architecture score: dS +0.0000 NULL` (ev/archscore.log).
- RESULT claims (step 4): the diff touches no golden fixture and no claim file. Step 5: `VERSION`, the manifest and RELEASE_NOTES are untouched.
- RESULT step 16 does not apply: the diff adds no actuator write path. It is read-side only.
- RESULT merge with main: `git merge-tree --write-tree origin/main e57d861c` against origin/main `2fb41cbbe3af` exits 0, with `LEDGER-MERGE: resolved tests/closures.json` (ev/mergetree.log).
- RESULT owed reds (`merge_train.py owed-reds`, ev/owed.txt): `tests / mutation` and `tests / closures` were red at earlier heads dc7cb92 and c4c95c2, and both are in the set. The body's `## Red checks` answers both: the mutation pins by `mutation-autofix`, and `UNDER-SCOPED` named and repaired by `closures-autofix`, with the cheaper detector `derive_closures.sh --single` named. `tests / nightly-status` is red but outside the owed set: it grades main.
- RESULT forward-carry: the body says none, and nothing found here needs one.
- RESULT CI on this head: I polled `merge_train.py classify e57d861c284db319c4f46b6bc90dd36277d0c628 --pr 4042` every ~78 s from 08:26 to 08:56 UTC. Every run printed `WAIT e57d861c284db319c4f46b6bc90dd36277d0c628 pending: gate red: none` (exit 3), and the full log is ev/classify.log. At render time the packet's digest read `gate` failure, together with `tests / closures`, `tests / coverage` and `tests / replay` in progress, while classify read WAIT; classify decides. I verdicted on a pending head, so the `pending-ci:` line above names `gate`.
