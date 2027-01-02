Fix done: 387f073caf9c9e6bc56fbd9117f550cf445e0aee

R13-CHECKS-SAY-RED, on `refs/heads/handoff-wip/r13-checks-say-red`, seven commits over main 33fe6194ce6a. `BODY.md` and `TITLE.txt` beside this file are the pull request's.

## Commit ranges, in the architect's order

1. `d533e392ec8f` Delete six seat programs nothing starts (the six deleted tools)
2. `f54e215981de` A required job that did nothing, or lost its status in a pipe, is red (pipefail and a decision for each required job)
3. `edd4f7c31f5f` One wrapper refuses a self-test that shows no tally (one wrapper that wants a tally)
4. `ae49996b9dea` A refusal's test asks for the refusal's words, not for any red (a refusal test names its reason)
5. `ae7b5356f50f` One table drives each policy and plan refusal through the program's command line (exit status from one table)
6. `c0488a3b2979` A touched refusal needs a self-test that misses it, and the old untested ones may only fall (touched refusals and the falling list)
7. `387f073caf9c` Checks that read what they claim to read (instruments and carries)

Each part was run on its own tree: `tests/entities.py`, `selftest_scope.py static`, `selftest_wiring.py --check`, `tests/layout.py`. All four rc 0 on each of the seven.

## Checks at the head

- The full gate (`GATE_SCOPE=auto`, which read MODE: FULL since the diff changes the gate) rc 0, 45 script runs, at `0dc2f72d68`. What moved after it: the two points of the second reader, tallies, the falling list's form and the merge of main. Each script those touch was run again at the head: `tests/entities.py`, `tests/config_flow_steps.py`, `tests/structure.py`, `tests/layout.py`, `tests/doc_claims.py`, `tests/closure.py no-copies`; `tests/harness_headers.py` and `tests/class_ratchet.py` ran at 7401df8fb9dd, where their inputs are the same.
- Pins: `mutation_table.py --scope changed --pin-killed` and `--max 0` rc 0. No production file changes.
- `refusal_sites.py check --base origin/main` rc 0. `prepr.sh` scoped over `BODY.md` rc 0, its code steps skipped as told. `prepr.sh --self-test` 637 ok, 0 failed at an earlier tree with the same `prepr.sh`.
- Archscore: dS +0.0000 NULL.
- The finders' harnesses at both ends and the seconds before and after: in `BODY.md`.
- The second reader's findings 1 to 4 (`probe/pre-t-par-c-checks-say-red`) are built; 5 and 6 are named below or in the body. The control for "no version edit" that finding 6 misses is on main, `tools/pr/prepr.sh` line 3224. Of finding 1, `11/12 passed` at exit 0 still reads as a tally.

## Not done, or not as asked

- The group's entry carries no `fitness` field in either roster, so no fitness check of its own was run; archscore reads `dS +0.0000 NULL`.
- `untested_refusals.json` holds 991 refusals. The plan said about 950. 502 were driven here, 364 come from the finders' own runs by line text, and 125 lie in tools whose self-test takes minutes and were never driven.
- #5497 stays open: no cause of the eight red heads was established. #4731 and #4737 stay open for #4625.
- The carries not met, with reasons and a destination each, are in the body under Forward-carry. This seat wrote nothing into a roster.
- `selftest_scope.py precheck` ran out of memory on this box beside the other runs, so the changed steps were recorded under trace instead. The `prepr` step alone was not traced again; main's drift step reads it.

## For whoever opens the pull request

- The owner's review is needed for the code-owned paths the body lists.
- `hpo-runs.pem` and `hpo-runs.appid.txt`, a throwaway test key made by an emptied guard, lie in the root of this box's file system; removing them was refused by a safety check. The tool now refuses to write outside its private directory.
