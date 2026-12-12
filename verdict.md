Fix review: merge 994267e94c526013d8ecf5930ddb38a183150fe9

bus-nonce: e3df86ec7c6e20280d9d18fa97c97dcf
pending-ci: gate

Round 2 of this PR's review: a delta round over the reviewed head 38c1f10d2c85585abee1eda7ec1ec22db026b36e (packet `## Review scope: delta`). Reviewed at 994267e94c526013d8ecf5930ddb38a183150fe9 from a detached worktree; merge base dc0facbae733e874449a7733d8f349964c8c68a0.

## Findings

- Correction to the round-1 verdict's note on M11. Round 1 called that mutant equivalent because of the assignment at `coordinator.py:6533`. That assignment runs only under `elif floor_return.ok:`, so it does not fire on the unsensed row. M11 survived round 1 because the rig's room, 21.0, equals the model's default lower floor. At this head, with row 11b's room at 20.0, M11 is KILLED (`ev/mutants.txt`, M2). The body already states this. Carry: dismissed: the round-1 verdict's own note, corrected here; the PR's row now covers it

## Evidence

- Head: the PR's live head is ad173e9f5aca3805fa9008bc797a301a096d03aa, one `ci: merge main` commit past the dispatched head. `review_carry.py 994267e9 ad173e9f` prints `CARRY` ("0 of 1 branch-only commit(s) are non-merge"), so this verdict carries to it under step 12. The body's `## Head` names 994267e94c526013d8ecf5930ddb38a183150fe9, the head I measured (step 7).
- Setup: `cloud-setup.sh --check` OK. The role contract is current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty. The review packet was rendered with REFUSE head-ready (classify was unreadable over GraphQL at render) and REFUSE moved-head (see above). I re-read the checks with the REST `check-runs` API and `merge_train.py classify`.
- Round-1 block resolved: `class-open: axis d12 unenumerated (e.g. row 11 two zones with the lower-floor sensor absent)`. `tests/features_surface.py` adds the row "two zones with no lower-floor thermometer". It covers none saved, 2 min and 60 min, with the room at 20.0, and it is listed as row 11b in the body's D12 matrix. The round-1 finding on the unstated behaviour change is now in the body ("Behaviour change at a later unsensed cycle").
- RESULT mutation, my own mutants on the delta (`ev/mutant_driver.py`, each run against `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, file restored after each; `ev/mutants.txt`):
  - M1: the absent-path `state.lower_floor_temperature = state.room_temperature` (coordinator.py:6692) replaced by `pass`. KILLED; only the new row fails, with `slab [21.0, 24.97872345455446, 24.408575155864845]`, which matches the body.
  - M2: the round-1 M11, that assignment moved after the slab restore. KILLED by the new row.
  - M3: `kept()` takes its zone from the room always. KILLED.
  - M4: `kept()` takes its zone from the lower floor always. KILLED.
  - The unmutated head prints `ALL 672 FEATURE CHECKS (surface) PASSED`.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 5 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT production delta: the only production line changed is `slab_seed.kept`'s annotation `zone_c: float`. It has no runtime effect, so the review is not widened. mypy on `slab_seed.py` with `--warn-return-any` reports no issues (`ev/mypy_slab_seed.txt`). Local mypy is 2.3.1; the body cites CI's pin, 2.4.1. CI's `tests / typing` is the authority here.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_surface.txt`).
- RESULT audit scopes delta: `dev/audit/intake/**` is classified as coverage-excluded, and static for D5 and D6, as `dev/audit/rounds/**` already is. `check_scopes.py --self-test` prints `SELF-TEST passed (every perturbed scope refused)`. `check_scopes.py --ref HEAD` prints `ok coverage tracked=20491 in_universe=1955 excluded=18536 unclassified=0`. `owner_only_channel.py` prints `RESULT arms=48 failed=0` and `OWNER-ONLY CHANNEL HELD` (`ev/scopes.txt`). Step 14: the exclusion classifies the four new evidence files and excludes no code, so the movement is earned by classifying a new directory.
- RESULT closures delta: the two added `slab_keep.py` lines are the UNDER-SCOPED repair named by `ci-autofix.md`. The rest are rc and seconds re-timings from the bot's `ci: re-record closures` commit; no closure membership moved for any other script.
- RESULT step 5: `VERSION`, the manifest and the `RELEASE_NOTES.md` heading are untouched; the delta does not touch them. RESULT step 4: no claim file is in the delta.
- RESULT step 13: `git merge-tree --write-tree origin/main 994267e9` exits 0 against origin/main 15612092bf (`LEDGER-MERGE: resolved tests/closures.json`; `ev/merge_tree.txt`). No conflict.
- RESULT step 11 / CI: `merge_train.py owed-reds` prints `tests / mutation`, `tests / typing` and `validate / validate-hacs`. The dispatched head 994267e9 has no check runs: the `check-runs` API reports total_count 0, because CI was superseded by ad173e9f, where `prelude` and `cancel-superseded` are queued (`ev/check_runs.txt`). Last classify line: `WAIT 994267e94c526013d8ecf5930ddb38a183150fe9 pending: gate red: none` (WAIT for about 30 minutes, 15:47 to 16:16 UTC) (`ev/classify_poll.log`). The previous head's reds (typing, closures, instrument-self-tests, gate) are each answered under the body's `## Red checks`. `typing` is the only owed one, and it is answered with its cheaper detector.
