Hotfix for main's required red `tests / fast (3.14, 2/4)` (main push run 46297756318, job 141456163018). The check in tests/entities.py "RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it (U5, null control)" drives dev/audit/harnesses/r10_ci_layout_u5/run_part.py, which handed its stub-PYTHON tests/run.sh the inherited `HPO_FAST_SHARD`; under shard 2/4 nothing routed ("ran []"). run_part.py now drops `HPO_FAST_SHARD` and `HPO_CI_EVENT` (the other routing env run.sh reads) from the child env. Test-harness change only; no production code.

## Head

857cb27a3076c96cad936d6dba55fe1a9175d6d5

## Mutation proof

Harness's own mutant (drops the fast skip) under HPO_FAST_SHARD=2/4: `MUTANT KILLED: refused ['fast: the pair is skipped by name, and nothing else moves']`. Reverting the scrub reproduces the red: `HPO_FAST_SHARD=2/4 python3 dev/audit/harnesses/r10_ci_layout_u5/run_part.py` gives `RESULT FAIL (2 failed)` (unset: ran 0 script(s); arch: ran []).

## Null control

Before (origin/main 14c2dbc9fb), HPO_FAST_SHARD=2/4: RESULT FAIL (2 failed). With HPO_FAST_SHARD unset, before and after: RESULT PASS (0 failed). After, HPO_FAST_SHARD=2/4: RESULT PASS (0 failed), unset ran 37, fast ran 35, arch ran the pair.

## Figures

none

## Red checks

`tests / fast (3.14, 2/4)` on main: the defect this PR fixes. Root cause, state (d): the shard plan moved tests/entities.py into shard 2/4 at the #3964/#3968 merges, so the harness first ran under HPO_FAST_SHARD there. Cheaper detector: none beyond the sharded run itself; a local run never sets HPO_FAST_SHARD.

## Forward-carry

none

## Friction

none
