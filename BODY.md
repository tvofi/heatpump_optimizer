The selftest-absorb job (`.github/workflows/selftest-absorb.yml`): main's push runs measured self-test reads `tools/ci/selftest_closures.json` misses, and this pull request commits them -- 16 read(s) added to 7 step(s), absorbed from run(s) 48637373482,48501815461,48432464983 by the parent's own `selftest_scope.py absorb`. The diff is that table alone, which is outside code ownership (`.github/CODEOWNERS`, owner ruling 2026-11-29 D1); the job merges it once `selftest_absorb.py`'s automerge guard and `verify` pass at the head (D2).

## Head

`9e752a42fd8e5f8cb4219ed151d91ea761d1e42c`: a merge of `origin/main` at `dc0facbae733e874449a7733d8f349964c8c68a0` (2026-12-12T11:53Z) into `50fb5520ef79024ee176194ed618c190716d9165`, which carries the self-test table unchanged; the merge repairs `tests / closures` (Red checks).

## Mutation proof

n/a: generated data only -- the one file is `tools/ci/selftest_closures.json`, written by `selftest_scope.py absorb`; there is no code here to mutate.

## Null control

n/a: no quantified claim beyond the review below, whose control is the regeneration it runs.

## Figures

- `git diff --stat origin/main HEAD` at the head: `tools/ci/selftest_closures.json` alone (20+, 3-); `tests/closures.json` and `tests/closure.py` are byte-identical to `origin/main` at dc0facba.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL` (the table changes the gate itself), so the suite is CI's, not reproduced here (fixer.md step 5).
- `python3 tests/closure.py record tests/entities.py` and `record tests/features_cycle.py` at the head (both rc 0; `tests/entities.py` 11:53Z to 12:29Z), then `python3 tests/closure.py check --in-dir <that dir> --partial`: rc 0, `committed closures cover every file this run touched`. Null control, the same recordings' `files` set minus each table's closure for the script: at 50fb5520, `tests/entities.py` misses `tools/audit/seat/verify_eight.py` (plus three `translations/{da,fi,nb}.json` main added since) and `tests/features_cycle.py` misses `custom_components/heatpump_optimizer/heat_price.py`, the CI reds; at the head, both miss nothing.
- `python3 tests/structure.py`: rc 0, `STRUCTURE RATCHET PASSED`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: rc 0; its `ci predict` reads `no closures, fast, governance or instrument red predicted against dc0facbae733`.
- the review, re-run at the head: `python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 50fb5520ef79024ee176194ed618c190716d9165` -- the head changes the table alone, a regeneration at its parent over its runs is byte-identical, and `selftest_scope.py grows` finds no read of the parent's table dropped.

## Red checks

- `tests / closures` (job 149563526089, at 50fb5520): `UNDER-SCOPED` for `tests/entities.py` (misses `tools/audit/seat/verify_eight.py`) and `tests/features_cycle.py` (misses `custom_components/heatpump_optimizer/heat_price.py`). Cause: inherited, not this diff's: 50fb5520's parent 3fe682eb predates main's 36bd116a38 (verify_eight.py moved to `INERT_EXCEPT` and into `tests/entities.py`'s closure) and main's own re-recording of `tests/features_cycle.py`. Repair: merge `origin/main`. A `./tests/derive_closures.sh --single tests/entities.py` at 50fb5520 refused with `files on the INERT list are actually read by tests: tools/audit/seat/verify_eight.py`, the pair 36bd116a38 already resolves on main, so main's fix is taken rather than copied; `--single tests/features_cycle.py` added exactly main's line (commit 3bdce0ca23, now identical to main). Cheaper detector: prepr's closures step (`tools/pr/prepr.sh` without `PREPR_SKIP_CLOSURES`) traces the same scripts locally; its standing cost is the trace, measured here at 38 min for `tests/entities.py` alone (11:13:44 to 11:52:04Z under strace), which is why the owner's ruling runs prepr with `PREPR_SKIP_CLOSURES=1`. No countermeasure: on a bot-authored, data-only pull request whose base predates main's repair, the cheapest detector is the CI lane that caught it, and merging main is the repair.
- `pr-contract / pr-contract`: `tests / closures` was not named here; named above.
- `gate`: the roll-up of the two above.

## Forward-carry

none

## Friction

- `tools/audit/seat/selftest_absorb.py`: `unclear`: `verify --head HEAD` refuses this merge head (`VERIFY-REFUSED HEAD changes [...] not tools/ci/selftest_closures.json alone`): it diffs the head against its first parent, so main's merged files count as the head's; at 50fb5520 it reads `VERIFIED` (Figures). The job's automerge guard (D2) therefore cannot pass at this head; it merges through the train like any other pull request. Carry: dismissed: the diff against `origin/main` is still the table alone, and the relay merges by the train
- `dev/governance/rules/defect-root-cause.md`: `contradiction`: the brief asked for an answer to `tests / closures-autofix` too; it is not in the set `merge_train.py owed-reds` prints, and the seat rule says a red outside it is neither answered nor a block, so it is not answered above. Carry: dismissed: outside the owed-reds set (defect-root-cause.md)

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

