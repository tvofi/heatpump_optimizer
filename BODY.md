Join `R13-LEARNER-LAWS` (`7103de04b50fc025e2bbeb0b1e0849c5f6d9558c`, `refs/heads/handoff-wip/r13-learner-laws-2`) onto `refs/heads/handoff-wip/r13-write-door-joined` (`af587d87d7a325a82ed59e7513e053f143ff5c0d`) with no new behaviour. Two content conflicts (`coordinator.py`, `drift.py`) were resolved keeping both sides' behaviour, and `tests/structure_budgets.json` and `tests/closures.json` were ledger-merged with every budget exact at its measured value.

## Head

062c53816ef9ae011ab10dffe1b2dd861d58118d

## Mutation proof

No new production logic was introduced by this join; every site in the joined tree agrees with the committed ledger:
- `python3 -u tests/mutation_table.py --scope changed --base origin/main --max 0`: EXIT=0, 0 unpinned site(s) of 13616 candidate sites (`8e8e37da242ca624f510ee9381482187c02f72ae`), `MUTATION TABLE PASSED (empty pool)`.
- `python3 -u tests/mutation_table.py --scope changed --base af587d87d7a325a82ed59e7513e053f143ff5c0d --max 0`: EXIT=0, 0 unpinned site(s) of 13616 candidate sites, `MUTATION TABLE PASSED (empty pool)`.
- `python3 -u tests/mutation_table.py --scope changed --base 7103de04b50fc025e2bbeb0b1e0849c5f6d9558c --max 0`: EXIT=0, 0 unpinned site(s) of 13616 candidate sites, `MUTATION TABLE PASSED (empty pool)`.

## Null control

`git diff --stat af587d87d7a3..062c53816ef9` matches `f04a62f592d0..7103de04b50f` (256 files changed, 2800 insertions, 856 deletions) and `git diff --stat 7103de04b50f..062c53816ef9` matches `f04a62f592d0..af587d87d7a3` (652 files changed, 12469 insertions, 3908 deletions). Conflict hunks in `coordinator.py` (both `_best_effort_cycle_step` calls kept) and `drift.py` (both `date` and `lru_cache` imports kept) were read back against both parents. All eight whole verification scripts ran at `062c53816ef9ae011ab10dffe1b2dd861d58118d` with `EXIT=0`:
- `python3 -u tests/features.py`: `ALL 6454 FEATURE CHECKS PASSED` (EXIT=0)
- `python3 -u tests/features_model.py`: `ALL 1291 FEATURE CHECKS (MODEL SEAM) PASSED` (EXIT=0)
- `python3 -u tests/features_surface.py`: `ALL 1463 FEATURE CHECKS (surface) PASSED` (EXIT=0)
- `python3 -u tests/entities.py`: `ALL 3530 ENTITY CHECKS PASSED` (EXIT=0)
- `python3 -u tests/doc_claims.py`: `ALL 493 checks PASSED` (EXIT=0)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (EXIT=0; `class_excess_loc=13866`, `max_class_loc=5344`, none raised)
- `python3 -u tests/finite_boundary.py`: `ALL 168 FINITE BOUNDARY CHECKS PASSED` (EXIT=0)
- `python3 tests/guard_pins.py`: `ALL 1248 GUARD PIN CHECKS PASSED` (EXIT=0)

## Figures

none

## Architecture score

`python3 tools/audit/archscore/score.py --diff af587d87d7a325a82ed59e7513e053f143ff5c0d HEAD`: Architecture score: dS +0.0007 IMPROVES (`coord_footprint 2102 -> 2101  +0.0007`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
