Fix review: merge 4a209f5590012e7657e1c52c3040cc86f4211257

bus-nonce: ad3dda41ec1b35e8febca05cd6d59e95

## Round

First round at this head (review_packet: `Review scope: full (first round: no --reviewed-head)`). Measured at 4a209f5590012e7657e1c52c3040cc86f4211257, the PR's live head read by REST at review time; the body's `## Head` names the same SHA.

## Evidence

- RESULT roles: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the role contract read is current.
- RESULT merge: `git merge-tree --write-tree origin/main 4a209f5590` exits 0 against origin/main f6ac703681, and stderr prints `LEDGER-MERGE: resolved tests/closures.json`. There is no conflict (ev/reruns.txt).
- RESULT CI: `merge_train.py classify 4a209f5590 --pr 4115` prints `GREEN 4a209f5590012e7657e1c52c3040cc86f4211257 pending: none red: none` and exits 0. The REST check-runs at the head show 55 runs, all success or skipped (ev/check-runs.txt). review_packet's head-ready refusal was a GraphQL 403 inside the packet renderer. It was not a red at the head: classify run directly read the head.
- RESULT owed reds: `merge_train.py owed-reds` prints coverage-ratchet, fast (3.14), mutation, typing and validate-hacs. The only red in the range is `tests / fast (3.14, 2/4)` at 736c71fe20. The body's `## Red checks` answers it with a cause, a cheaper detector and process state (c). Nothing is unanswered.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT self-tests at the head: orchestrator_tick 424/0 failed, proof_watch 52/0, ledger 133/0, head_ready 13/0, open_driver 116/0, merge_train 925/0. `tests/structure.py` prints STRUCTURE RATCHET PASSED. All of these match the body except merge_train: the body says 889 checks, measured at fcae99ce15 (before the main merge), and the head has 925. The body names the SHA for that figure, so it is not a discrepancy.
- RESULT mutation proof (my own mutants, built by me and not by the fixer). Each was applied in a detached worktree at the head, run, then restored (ev/mutants-1.txt, ev/mutants-2.txt). Every one is killed:
  - open_driver `|| s=$?` dropped is killed by open_driver's self-test: `FAIL launch: a failing opener's rc file reads its status 3`.
  - open_driver `echo $s` changed to `echo 0` is killed by the same check.
  - ledger mergeword made always-true is killed by ledger's and the tick's self-tests (`part E: an UNSTABLE merge-verdicted head whose merge stage is not ready ...`, `part E level: a required red, main unread: MERGE-READY absent`).
  - ledger mergeword default changed to `"pending"` is killed by the ledger self-test.
  - ledger review_level approval cause mis-spelled is killed by the ledger self-test.
  - proof_watch `not-ready` abort set to `if False` is killed: `(g5) part E inherited, today's table: aborts`.
  - proof_watch `ready` widened to `!= "not-ready"` is killed: `(g3) the deferral waits one poll` and `(l)`.
  - proof_watch stage `merge` changed to `review` is killed: `(g5) part E inherited, the merge cell admitted: merges`.
  - head_ready named_in made to search the whole body is killed: `named_in: a name under ## Red checks is named ...`.
  - merge_train `named=frozenset()` is killed: `part E classify --stage: an inherited red the body's ## Red checks names is Facts.named`.
  - merge_train `main_at = None` is killed by merge_train's self-test and by the tick's (`part E one_pr ... #79 NOT REVIEWABLE causes`).
  - merge_train `row` always re-read is killed by the tick's self-test (`P345 PRS #3045 shape`, `part E one_pr`).
- RESULT errexit repair: at the head, `PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/entities.py --sample` exits 0. Its countermeasure B line is `ok every bash -c / sh -c a check runs carries errexit ...`. With `-e` dropped from `launch`'s argv, the same run exits 1 and prints `FAIL every bash -c / sh -c ... (countermeasure B) ... without errexit=['tools/audit/seat/open_driver.py:launch']` and `1 of 2896 ENTITY CHECKS FAILED` (ev/mutant-errexit.txt). That is the CI red reproduced, and the repair kills it.
- RESULT the fix's tests fail without the fix: the proof_watch stage mutant, the merge_train `named`/`main_at` mutants and the tick's memo/main-read mutants each turn a part E check red. So no pinned part E check passes with the production change reverted at the site it names. The body's base-splice runs report the same thing; I did not re-run those splices myself.
- RESULT claim files and versions: `git diff 004f30d3f5...HEAD -- VERSION custom_components www RELEASE_NOTES.md tests/golden` is empty. No fixture moved and no claim was made. The manifest version is untouched.
- RESULT D12 (owner order): the diff touches nothing under `custom_components/` or `www/`, so no D12 axis is reached and no matrix is owed.
- RESULT per-pass memo: `_ready`, `_bodies` and `_main_sha` live on a Tick that `main()` builds once per process (orchestrator_tick.py:6118). There is no loop reusing a Tick, so a memo cannot outlive its pass.
- RESULT figures I did not re-derive: the archscore `dS +0.0000 NULL`, the base-splice FAIL counts, the closure growth 629 to 991 under `derive_closures.sh --single`, and the per-file `wc -l` sizes. They are not verified by me. They are quoted from the body.

## Findings

- Follow-up: `head_ready.named_in` matches by substring inside the `## Red checks` section. A body naming only `tests / mutation` therefore names `tests` too, and `tests / fast (3.14)` names `fast` (ev/named_in-substring.txt: `['tests', 'tests / mutation']`, `['fast', 'tests']`). This has no effect at this head, because row R (`inherited-named`) is NOT_READY at every stage in `head_ready.TABLE`. Once the row R ruling flips a cell, an inherited red could be read as named because a longer context name contains it. The precondition for the flip is that the match is a whole-context-name match, demonstrated by a null with one name a prefix or substring of another. Carry: dismissed: inert while row R refuses at every stage; no live roster group owns the row R flip, and the flip's own pull request re-opens named_in under review

## Notes

- Note: figure: the body's merge_train self-test count (889) is from fcae99ce15. At this head it is 925, 0 failed.
