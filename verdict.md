Fix review: merge 3576a09334635f82c076698e7246c9ea6204d696

bus-nonce: 48c025949f6488030bbf48389a2eb2f7
pending-ci: gate

Note: body-head: the body's `## Head` names 994267e94c526013d8ecf5930ddb38a183150fe9; the head is now 3576a09334635f82c076698e7246c9ea6204d696, three `ci: merge main` commits past it. Paperwork, not a block (C5). Carry: dismissed: a body refresh at merge settles it

Round 3 of this PR's review: a delta round over the reviewed head 994267e94c526013d8ecf5930ddb38a183150fe9 (packet `## Review scope: delta`). Measured from a detached worktree at 3576a09334635f82c076698e7246c9ea6204d696; merge base 33cc7ca00a1a8a258b84ef89c43b8a83118f4ac6.

## Findings

- Previous verdict's one finding (the round-1 M11 correction) carried with `Carry: dismissed`. Nothing left to resolve; at this head the row still kills the mutant it covers (M1 below). Carry: dismissed: already settled at the previous head, re-measured here

## Evidence

- Delta: the three commits 994267e9..3576a093 are all `ci: merge main` (first-parent). `review_carry.py 994267e9 3576a093` prints `FRESH-REVIEW` ("the branch's own diff differs"). Compared per file, the PR's own diff against its merge base (dc0facba..994267e9, then 33cc7ca0..3576a093) has byte-identical +/- lines in every file but `tests/closures.json`. That file differs only in `"seconds"` re-timings: three moved values and one timing pair main already holds (`ev/own_diff_delta_closures.txt`). No closure membership, production line, test or body-cited instrument changed (`ev/review_carry.txt`).
- Scope not widened (step 12): main's merged production delta touches `coordinator.py` in `_observe_heat_energy`, the solve-record duty field, the hot-water cooling-rate setter and diagnostics, and the hot-water learner call. It adds `dhw_approach` domains to `store.py`'s `duty_switch` table. None of these touches the PR's slab-keep path: `coordinator.py`'s unsensed-slab block near :6692, `slab_seed.kept`, `slab_keep.py`, the `slab_state` store domain, or the `async_unload_entry` flush. `store.py`'s two additions are separate `DOMAINS` keys. No non-obvious risk, so the review stays the delta.
- RESULT mutation (own mutants at this head; each run against `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, file restored after each; `ev/mutants.txt`):
  - M1: the absent-path `state.lower_floor_temperature = state.room_temperature` (coordinator.py:6692) replaced by `pass`. KILLED (1 of 681 failing, the row "two zones with no lower-floor thermometer", slab `[21.0, 24.97872345455446, 24.408575155864845]`).
  - M3: `slab_seed.kept`'s zone always the room. KILLED (2 of 681).
  - M4: `slab_seed.kept`'s zone always the lower floor. KILLED (1 of 681).
  - The unmutated head prints `ALL 681 FEATURE CHECKS (surface) PASSED`. The previous head printed 672, and main's merges add the other checks.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 5 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_surface_tail.txt`).
- RESULT step 13: `git merge-tree --write-tree origin/main 3576a093` exits 0 against origin/main 34f1196f9e (`ev/merge_tree.txt`). No conflict.
- RESULT steps 4 and 5: the PR's own diff touches no claim file, no `VERSION`, no manifest and no `RELEASE_NOTES.md` heading.
- RESULT role contract: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT step 11 / CI: `merge_train.py owed-reds` prints `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing` and `validate / validate-hacs`. The REST `check-runs` API at 3576a093 shows no failure. These were still queued or in progress at the last read: tests / arch-instrument, browser, closures, coverage, fast 2/4 to 4/4, mutation and replay (`ev/check_runs.txt`). `merge_train.py classify 3576a093 --pr 4251` read WAIT from 19:02 to 19:32 UTC. Last line: `WAIT 3576a09334635f82c076698e7246c9ea6204d696 pending: gate red: none` (`ev/classify.log`). That is why the verdict carries `pending-ci`.
- Packet: rendered with REFUSE head-ready (classify unreadable over GraphQL at render time). The live head was confirmed over REST (`pulls/4251` head.sha = 3576a093).
- Comms: `seat_comms.sh` init, ckpt and inbox ran. No orchestrator command was received.
