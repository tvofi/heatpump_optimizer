Fix review: blocked b719ac416be9c6d197028e04297ebef3a5400b5b conflict: tests/features_dhw.py conflicts with origin/main df1b732a1bc4

Round 9 delta fix review of `refs/heads/handoff/r12-owner-disinfection-cycle` (`b719ac416be9c6d197028e04297ebef3a5400b5b`, body `fc84016df1a3f2da4a41b9082f6b9969188c14fa`, prior reviewed head `28ae9ef83616a9c785d73d1e131ccf47afb8cb9f`, carried probe `3c8a6be231b2377c3606e7dcccbac69ee9175018`, merge base `d8f38327b87267b91f14ac81d5583ce166e986e0` `v11.3.1`, live `origin/main` `df1b732a1bc45d6b2878ac481414872bb517ddec` after PR #4948). From round 4 onward, a re-cut is owed.

## Blocking findings

- **Finding (blocker, `conflict`, `fix-review.md` step 13)**: `git merge-tree --write-tree origin/main b719ac416be9c6d197028e04297ebef3a5400b5b` exits `1` with `CONFLICT (content): Merge conflict in tests/features_dhw.py` (`LEDGER-MERGE` resolved `tests/closures.json`). PR #4944 (`60032bc8ebd` / `24e881b9640`) landed on `origin/main` after `3c8a6be231b2` was reviewed at `cc12b094e7bc`, appending `R.section("Ledgered survivors, dhw seam: ...")` at `tests/features_dhw.py:707`, the same insertion point modified on this branch. Because the head is `DIRTY` against `origin/main`, GitHub Actions CI (`tests / mutation`, `mutation-autofix`, `closures-autofix`) will not run until `origin/main` is merged and `tests/features_dhw.py` is resolved.
  Carry: R12-OWNER-DISINFECTION-CYCLE

## Prior findings and delta checks verified

- **Delta diff (`28ae9ef83616..b719ac416be9`)**: `git diff --name-status 28ae9ef83616..b719ac416be9` ONLY deletes the 6 stale `tests/mutation_ledger/killed_by/*` JSON files named in `3c8a6be231b2:verdict.md` (`comfort_floor.py/raised_floor.CLAMP_DROP.cadeec82.json`, `comfort_floor.py/raised_floor.RETURN_DEL.7cb5653d.json`, `legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.50f376ab.json`, `legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.15c20401.json`, `legionella.py/LegionellaGuard.async_track_cycle.GUARD_OFF.50f376ab.json`, `optimizer.py/HeatPumpOptimizer._build_comfort_bounds.RETURN_DEL.248b0b04.json`), with zero production, test, version, or budget changes. All unchanged findings from carried review `3c8a6be231b2` remain valid.
  Carry: dismissed: stale ledger pins deleted with zero other diff
- **Mutation ledger completeness (`tests/mutation_table.py`)**: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` now passes `completeness_problems` with 0 stale ledger pins (`the ledger disagrees with the deterministic inventory` no longer fires).
  Carry: dismissed: prior blocker resolved (0 stale ledger pins)
- **Fast hygiene and policy checks at `b719ac416be9`**:
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: exit `0` (`claims hygiene: origin/main ok`).
  - `python3 -I tools/audit/seat/ref_privacy.py guard --ref HEAD --commits HEAD --over origin/main --strict`: exit `0`.
  - `python3 dev/audit/harnesses/features_freeze.py --check`: exit `0` (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
  - `node tools/policy/policy_lint.mjs`: exit `0` (`TOTAL: 0 error(s) across 58 policy file(s)`).
  - `python3 -I tools/audit/seat/tmp_paths.py --check`: exit `0` (`tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since d8f38327b872`).
  Carry: dismissed: all hygiene and policy checks pass

## Non-blocking notes

- **Note: mutation-unpinned-sites**: With the 6 stale `killed_by` pins removed, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` advances to the unpinned-sites ratchet and exits `1` with `MUTATION TABLE REFUSED -- 951 unpinned site(s) against 405 at the ratchet base d8f38327b87267b91f14ac81d5583ce166e986e0, 550 of them added by this diff.` (against `b9807ffb918`, `951` vs `1690`, `98` added). Once `tests/features_dhw.py` is resolved against `origin/main` so the PR is not `DIRTY`, `.github/workflows/tests.yml` triggers `mutation-pins` and `mutation-autofix` on that message (`ci-autofix.md`), or `--pin-killed` can be run prior to handoff.
  Carry: R12-OWNER-DISINFECTION-CYCLE
