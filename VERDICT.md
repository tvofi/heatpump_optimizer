Fix review: blocked 7aa7a9a41683d30601b68b3d404511b592a090f9 architecture-unsound: the panel's +1 h re-blocks a channel the user freed, against the design's extend adds to every live channel's block

bus-nonce: ab7eb6c6d0bcbbe9b46561dad6f25b0e

Round 1 of this PR's review (no reviewed head before).

## Block

The approved design `design/r11-owner-heat-block` c8db6534 (`design.md` line 26) says that, for `{channel: all, block: true}`, "`extend` adds to every live channel's block". At 7aa7a9a4, `boost.set_block` calls `held.set(..., extend=...)` for every channel the entry has. `BoostState.extend` then starts a fresh block of `delta` on any channel whose block is not live (`if start is None or not live: self.set(channel, True, now, block=block, duration=delta)`).

The case that departs from the design: a panel block is running and the user switches `block_dhw` off. The card then shows "Hot water is not blocked". If the user then presses +1 h, the card sends `{channel: all, block: true, extend: 60}`, and hot water is blocked again for one hour. That makes a full block again, so the supply is written OFF, over cooling too. The same happens with the channels swapped. Measured: `ev/extend_freed_channel.txt` (space 16:00 -> 17:00, dhw absent -> a new 1 h block ending 15:00). Null control: with both channels live, both are extended by one hour, the start kept. `tests/boost_duration.py`'s check names the design's rule ("adds an hour to every live channel's block"), but it only drives the both-live case, so nothing pins the freed-channel side.

The body does not disclose this departure; it discloses only the learner one. Fix: under `CHANNEL_ALL` with `extend`, skip a channel whose block is not live. Add a check where one channel is freed and then extended, with the both-live case as its null control.

## Evidence

- RESULT head: the PR head re-read via the API is 7aa7a9a41683d30601b68b3d404511b592a090f9, the head measured. `git merge-tree --write-tree origin/main <head>` (origin/main 9c5cb569) exits 0, so the head merges cleanly. The merge base is 37086c73.
- RESULT CI: `merge_train.py classify 7aa7a9a4... --pr 4097` printed `GREEN 7aa7a9a41683d30601b68b3d404511b592a090f9 pending: none red: none` twice (`ev/classify.txt`). The review packet listed no refusals, and its carry_audit reported 0 items. With no red check, no `## Red checks` answer is owed.
- RESULT mutation: I ran 22 targeted mutants of my own (`ev/mutants_driver.py`, a git-archive copy, `tests/block_duty.py` then `tests/boost_duration.py`), and all 22 were KILLED (`ev/mutants.txt`). They covered the full-block `heat_pump_on`/idle write, `block_in_force` ignoring `held_off`, `supply_link`'s OFF, mark, ON-once and mark-clear, `hold_off`'s minimum and its since-stamp, the `CHANNEL_ALL` expansion, the tankless channel set, the learner freeze, `block_link`'s persist, the `cool_off` store and restore, the restored block length, `_block_ended`'s settle, `step_supply`'s full-block test, the switch's `block_release`, the ECL minimum, the extend cap and `_refuse_block_shape`. CI's `tests / mutation` is green, and I did not re-run it.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/block_duty.py` ran SkylakeX, Haswell, Sandybridge and Nehalem and was red on none. Both scripts are green at the head: `ALL 248 BLOCK DUTY CHECKS PASSED`, `ALL 63 BOOST DURATION CHECKS PASSED`.
- RESULT claims: `env_drift.py --all 37086c73` printed NO UNCLAIMED DRIFT over 56 scenarios and NO STALE FIXTURE over 56 fixtures (`ev/env_drift_tail.txt`). `VERSION`, the manifest, `RELEASE_NOTES.md` and both claim files are untouched in the three-dot diff.
- RESULT structure: `tests/structure.py` printed STRUCTURE RATCHET PASSED. `module_excess_loc` measured 21675 against a budget of 21675, which is down from main's 21676. Only `recorded_at` and that row moved, and no row was raised.
- RESULT archscore: `score.py --diff 37086c73` printed dS +0.0006 IMPROVES, coord_footprint 2472 -> 2471. The body's 2475 -> 2474 was measured at an earlier base; the delta is the same.
- `node tests/card.mjs` and `card_drift.mjs` were not run here: they need `tests/plan_view.py`'s payload. CI's `tests / browser` is green at the head, and I cite that.
- The body's PROOF line numbers (for example `pump_arbiter.py:1426`, `coordinator.py:7495`) are those of the 115bc978..c0c409bf tree, as the body says. At this head those lines read differently. I did not use them; I re-took my mutants by text at this head.
- The disclosed learner departure is judged sound. `space_learning_frozen` freezes on a space block's presence in `blocked`, including a held-off interval, where the design reads "present-in-`blocked` and in force". The boost's own rule is presence (`CHANNEL_SPACE in held.until`), and the design says "frozen like a boost". Freezing more is the fail-closed side that the function's docstring names. M10 shows that the presence term is pinned.
- Step 16, the cooling OFF write: the block's end (expiry within `BOOST_MAX`, or a cancel) releases it with an ON written once. The mark persists across a restart (`block_cool_off`, store and restore driven in `tests/boost_duration.py`; M12 and M13 killed). Only a switch read ON is marked, and that is pinned.
- Step 6: no finder harness and no enumeration rule are named, because this is an owner feature item. The design's D12 rows (`tests/block_duty.py`) are the topology attack, and they pass.
