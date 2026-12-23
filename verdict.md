Fix review: merge 0dd25df493cfeddc77f0f9a4dae345c644d02ff3

Round 2 of #4856, a delta review: `git diff e5c4b698 0dd25df4` and the findings of the block at e5c4b698388835c8d61dc94f3823ba46e92f1ef6 (`probe/rev-4856-3f9e5633`). All three are resolved. The delta changes two harness files and nothing else.

pending-ci: gate. The CI runs at this head (51385236978, 51385266894) were queued when I read them.

## Prior findings

- B1 resolved: the flow self-test crashed on `_MENU_LABELS`. The page list now comes from `_OPTION_PAGES`. At this head: 24 checks, 0 failed. Carry: dismissed: resolved at this head
- B2 resolved: `prefill_placeholders` measured its own fixture. The probe now seeds one registry entity and makes both submits, so production stores the notes. It reads 0 as shipped and 4 under the perturbation, the values the last review expected, and the false "live baseline finding" is gone from the body. Carry: dismissed: resolved at this head
- B3 resolved: the four surviving mutants are killed, each by the check written for it. Carry: dismissed: resolved at this head

## Evidence

- RESULT mutants at this head, 6 of 6 killed and the null edit passes (`ev/reviewer_mutants.txt`): `_MENU_LABELS` again, the hand-written notes put back, `_refuse_token` returning None, sections never packed, `unreachable_labels` always empty, `climate` dropped from `PLATFORMS`.
- RESULT self-tests at this head: flow 24 checks and coordinator 32 checks, 0 failed (`ev/head_flow.txt`, `ev/head_coordinator.txt`).
- RESULT merged with main ed93672c0413, which is newer than the main the body used and brings #4808's changes to `config_flow.py` and `coordinator.py`: flow 24 and coordinator 32, 0 failed (`ev/merged_flow.txt`, `ev/merged_coordinator.txt`). This is the check the last round's crash called for.
- RESULT `git merge-tree --write-tree` against that main: exit 0, with `tests/closures.json` resolved by the ledger driver.
- Golden harness: its file is unchanged since the last review, which ran it green (28 checks). My run on the merged tree was cut at 100 s on a loaded machine and gave no result.
- No `custom_components/`, golden fixture, `VERSION` or notes change.
- Not run: `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py`, `tests/structure.py`, `ci_predict.py`, the gate. The body has no `tests/entities.py` result at this head either, so that one rests on the cloud test.

## Findings

Note: self-tests-outside-ci: no CI lane runs these self-tests, which is how the crash of the last round reached the branch unseen. The next change to `_OPTION_PAGES` or the prefill flow can do the same. Carry: dismissed: a D6 finder runs the self-test before using the harness, and a crash there is loud
