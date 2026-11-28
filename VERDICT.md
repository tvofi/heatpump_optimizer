Fix review: blocked 614cc5f1087f924b8dcdeae669be91d24e08adb0 tests-frozen: tests/features.py gains 365 lines in a file frozen in this head's base (62d50e9990), and tests / fast (3.14, 1/4) is red on it at this head

bus-nonce: 904295aaf5308e7a792c51bf6c2233ab

Round: first verdict on this PR (the packet's `## Review scope: full`; no verdict names the reviewed head 9317c26b47). The delta 9317c26b47..614cc5f108 is one main merge (`review_carry.py` prints CARRY). I still reviewed the whole three-dot diff because the scope is full.

## Block

- The diff adds `368 3` lines to `tests/features.py`, a net +365 (`git diff --numstat b0a4ae22de...614cc5f108 -- tests/features.py`). The freeze commit 62d50e9990 is an ancestor of this head (`git merge-base --is-ancestor 62d50e9990 614cc5f108` exits 0). It came in with the latest main merge, so the body's Carry 1 precondition ("not in this head's base") no longer holds at this head.
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check` at the head reads `lines: tests/features.py has 105638 lines, above the 104695 tests/features_frozen_budgets.json records` and `FEATURES FREEZE: REFUSED` (ev/features_freeze_head.txt).
- CI at this head: `tests / fast (3.14, 1/4)` completed failure (job 141104853731). It reads `3 of 2801 ENTITY CHECKS FAILED`: the freeze check and its two null controls, `105638 lines` (ev/fast_1of4_freeze_excerpt.txt). `tests / fast (3.14)` is in the `owed-reds` set.
- Main alone (b0a4ae22de, 105273 lines) is red on the same check, so part of this red is inherited. But this diff's +365 lines stay over any cap that main's hotfix records at main's own count. The head therefore cannot go green without the port: move the 12 fabric checks and the 6 #3795 checks to the seam scripts `features_freeze.py --seam` names, then re-pin them. That port is a tests change, owed in this PR before the merge.

## Findings

- Follow-up: the port of this diff's new `tests/features.py` spans to their seam scripts (the body's Carry 1) is now due at this head, not after a later main merge: the freeze is in this head's base. Re-dispatch review after the port, or after the hotfix plus the port if the orchestrator rules that order. Carry: dismissed: this is the block above, owed by this PR's fixer before merge, not a carry to another stage
- Follow-up: `dev/audit/rounds/round10/study-reseed/reseed_rolling.py:300` perturbs by setting `coord_mod._LEARNER_TRUST_REGION`. After this cut, the house fold reads `fabric_learning.LEARNER_TRUST_REGION`, so that perturbation no longer reaches the house heat-loss step at trees from this merge on. Carry: dismissed: archived round-10 study harness, not cited by any live rule or test; its recorded results predate the cut

## Evidence

- Head reviewed: 614cc5f1087f924b8dcdeae669be91d24e08adb0 (ev/HEAD.txt), merge base b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba (= origin/main at review time). `git merge-tree --write-tree origin/main 614cc5f108` exits 0, tree 96bd308dfd (ev/merge_tree.txt). Roles under dev/governance/roles/ are unchanged between the merge base and main.
- Production equivalence, read by hand: each moved fold keeps its operands and order. The buffer fold drops the start-difference gate; past `buffer_temp > previous_temp` the start difference is at least the end difference, NaN inputs included (both reach the finite gate), so the end gate decides alone. Gains: the old code seeded the profile before the finite gate; the new code returns the seeded copy, which is equivalent. Re-anchor: the void, both resets, the log arguments and the write-back match the old in-place writes. `flake8 --select=F821,F822,F823,F401` over coordinator.py, fabric_learning.py and price_model.py prints nothing. `fabric_learning.py` has no `homeassistant` import.
- Design departure, constants not imported back (design 221c246ece §2 says "imported back ... so no other reader changes"): disclosed in the body; readers repointed. A grep for removed coordinator names in tests/, tools/ and dev/audit/harnesses/ finds only aliases still kept (`_house_loss_terms`, `_zone_capacity`) and the r10 harness's guarded fallback. I read it as not architecture-unsound; the ruling on the note is the orchestrator's.
- My mutants, 10 on fabric_learning.py with the new block's command (`features_block.py "# -- fabric_learning: the fabric folds" "# -- \`_record_quiet_comfort_period\`"`, control `ALL 12 FEATURES BLOCK PASSED`): all KILLED (ev/mutants_fabric.txt). They are: gains in-place write, end gate off, alpha flip, void zeroing off, ratio reset count, anchor ratio dropped, confidence `max` dropped, gains finite gate off, old scale returned, unseeded gate return.
- My mutants on the full `tests/features.py`, 3 on coordinator.py and 4 on price_model.py: all KILLED (ev/mutants_coord.txt, ev/mutants_price.txt). They are: re-anchor counter write-back dropped, gains assignment dropped, buffer applies `observed`, fold prune off, restore prune off, `_newest_days` keeps the oldest, `if learned` false.
- `tests/features.py` at the head: `ALL 6353 FEATURE CHECKS PASSED` (ev/features_head.txt). I did not re-derive the body's base/head ok-name `comm -23`.
- Finder's probe `probe_price_days.py`: `retained_keys_slope=2.00` at b0a4ae22de, `0.00` at the head; `--null` 0.00 at both ends (ev/probe_*.txt).
- `r11_fabric_alpha_tie.py`: `RESULT tie_max_ulps=1`, `RESULT nonties_differing=0`, matching the body. Ties differing read 2455 here, against the body's 2457 (the body's run was on darwin; libm-dependent, as the triage says) (ev/alpha_tie.txt).
- `r10_dead_rate_limit.py`: `binds=0` over 181440 points, digest 3187402b35, as the body says (ev/r10.txt).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. Budgets only fall (`class_excess_loc`, `functions_cc_over_15`, `max_class_loc`, `module_excess_loc`); no `*_budgets.json` rises.
- `score.py --diff b0a4ae22de`: `Architecture score: dS +0.0270 IMPROVES`, `coord_footprint 2533 -> 2486` (ev/archscore.txt).
- VERSION, the manifest, RELEASE_NOTES.md and both claim files are unchanged against the merge base (an empty three-dot diff).
- CI: `merge_train.py classify ... --pr 3947` printed `WAIT 614cc5f1087f924b8dcdeae669be91d24e08adb0 pending: gate red: none` on every poll from 20:07 to 20:54 UTC (ev/classify-log.txt). The check-runs API at this head shows `tests / fast (3.14, 1/4)` failure and `tests / nightly-status` failure (main-graded, not in owed-reds). `tests / mutation`, `tests / coverage`, `tests / closures` and `tests / arch-instrument` were still in progress. The block rests on the freeze red, which I re-derived locally, not on classify.

## Red checks

- `tests / fast (3.14, 1/4)`: the body answers it as main's freeze cap, with no cheaper detector on this branch. That answer described 9317c26b47. At this head the freeze is in the base, so the cheaper detector is `features_freeze.py --check`, which takes seconds after the merge of main. Note: root-cause-detectable: `dev/audit/harnesses/features_freeze.py --check` after the merge that brought 62d50e9990 in.

## Friction

- With three full `tests/features.py` runs at once on this 4-core host, each took about 15 minutes, so the first driver's 900 s timeout fired. I re-ran with an early exit on the first FAIL line (ev/drive2.py).
