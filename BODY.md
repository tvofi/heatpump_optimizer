R11-HOTFIX-TRAIN-SKIP-READMIT (proposal P-train-timeout-skip-readmit; owner ruling 11-28, an exception to the tooling freeze). On train 2 (11-28) `already_held` re-admitted a same-verdict skip only for HOLDER, BRANCH-POLICY and PRE-FLIGHT, so five green PRs skipped on the train's own CI-wait TIMEOUT or a read at a moved head (#3897, #3845, #3870, #3872, #3883) answered `ALREADY #N: skipped by this train at this same verdict` until the train exited.

## Re-cut

Round 5 (verdict 4f37e5e8 blocked 1ce14cde mutation-vacuous: R12). Arms that fire, in `tools/audit/seat/merge_train.py`:
- `HeadRed` whose only red is `["TIMEOUT"]` carries `CI_TIMEOUT`; the three approve-step stops at a moved head (`land`, the carried approval, the mandate approval) carry `HEAD_MOVED`; `READMIT_ON_GREEN = (CI_TIMEOUT, MAIN_MOVED, HEAD_MOVED)` joins `READMIT_SAME_VERDICT`, so `already_held` admits them at the same verdict.
- `add` re-reads such a skip in `Train.readmit_refusal`: `Train.live_classify` (`classify_cmd`, pull-request reading) must be GREEN and `review_carry.py <verdict> <live head> --main origin/<base> --verdict-only` must exit 0; otherwise `ADD REFUSED #N readmit: ...` rc 1, nothing spooled. A `Stop` out of the classify read is refused the same way, never raised out of `add`.
- `add --only` (`merge_train.py add`, `train.sh add`): a train the add starts runs the entry and spooled leftovers alone; `ready_batch` is not read.

This pass changes no production line. It extends one existing check in `_skip_readmit_self_test`, `skip readmit null: the live head RED, WAIT or APPROVAL-OWED, ...`, with a fifth null, `ra_add(HEAD_MOVED, green=4)`. A live head that classifies APPROVAL-OWED (rc 4) is `ADD REFUSED #9 readmit: ... not GREEN: APPROVAL-OWED ...` rc 1, nothing is spooled, and `review_carry.py` is never asked, the same as RED and WAIT. The `ra_add` stub's label table now covers rc 4. This kills R12 (`if code != 0:` -> `if code not in (0, 4):` in `Train.readmit_refusal`). The production line stays as it is: the live head must be GREEN.

Round 4's pass (9d692d26) added the `--only` CLI check (kills M17) and the classify-Stop refusal check (kills M18).

## Head

`1e374016384695f1c42f36fdc90780c03ce63689`, one commit on `1ce14cdedade21353eab5e6faba1abf7f0545e9a` (the reviewed head, which merges the authored head `9d692d260894960484f74ed3ac82522e7649cbe0`). The delta from 1ce14cde is `tools/audit/seat/merge_train.py` only, all in `_skip_readmit_self_test`. Merge base `81301a74629aaf6b23763caf75b6c8ba9398edb4`. Measured with origin/main at `b34a7a2386fce8a0d095fdcbfb2768c8f36d2356`, 2026-11-29. `git merge-tree --write-tree origin/main HEAD` rc 0.

## Mutation proof

R12 (this pass): the reviewer's driver `review/3949:evidence/muts.py`, run unchanged. Each mutant got its own detached worktree and ran the full `python3 tools/audit/seat/merge_train.py --self-test`:
- at 1ce14cde (failing first, the reviewer's run `review/3949:evidence/mutant_results.txt`): `R12_fourapproval rc=0 ... 854 checks, 0 failed`, so it SURVIVED.
- at 1e374016: `NULL rc=0 ... 854 checks, 0 failed`; `R12_fourapproval rc=1 ... 854 checks, 1 failed` (FAIL `skip readmit null: the live head RED, WAIT or APPROVAL-OWED, ...`), so it is KILLED. `R8_greenwait` (`code not in (0, 3)`, the same line) is still KILLED, by the same check.

M17 and M18 (round 4): `mutant_run.py` over the reviewer's spec gave `SURVIVED M17` and `SURVIVED M18` at dc3e3327, then `KILLED M17` and `KILLED M18` at 9d692d26. The reviewer re-ran them at 1ce14cde: both KILLED, and so were R1-R11 and R13 (`review/3949:evidence/mutant_results.txt`). The earlier `mut_driver.py` M1-M16 were all KILLED at 9d692d26.

## Null control

At dc3e3327 `merge_train.py --self-test` prints `852 checks, 0 failed`; at 9d692d26 and at 1e374016 it prints `854 checks, 0 failed`. The R12 null extends an existing check, so the count does not move. The new null asserts the refusal line's `not GREEN: APPROVAL-OWED` text and an empty review_carry call list. A refusal from the carry arm, or an admission, therefore reads false. Round 4's two checks each carry their own null: the CLI add without `--only` takes the stubbed ready set into the first batch (`[[9, 4]]` against `[[9]]` with it), so a check whose stub never reached `train_add` reads false; the Stop case asserts the refusal line carries the Stop's own why (`check-runs unreadable: 502`), so a refusal from another arm (unreadable head, RED) reads false. Under M18 the Stop escapes `add` and the check reads the exception as rc, not 1.

## Figures

- merge_train self-test: `python3 tools/audit/seat/merge_train.py --self-test` -> 854 checks, 0 failed at 1e374016 (852 at dc3e3327).
- train.sh self-test: `bash tools/audit/seat/train.sh --self-test` -> ok.
- gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 2 script(s) run, 32 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`); `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> ALL 445 checks PASSED; `PYTHONPATH=tests/hastub python3 tests/entities.py` -> ALL 2801 ENTITY CHECKS PASSED.
- structure ratchet: `python3 tests/structure.py` -> STRUCTURE RATCHET PASSED.
- architecture score: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` -> `Architecture score: dS +0.0000 NULL`.
- the finder's harness: none exists; the group is a proposal measured on train 2's log, not an audit finding.

- scoped prepr: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>` at 1e374016 -> `PRE-PR: 1e374016384695f1c42f36fdc90780c03ce63689 ... rc=0`; merged structure (HEAD merged with origin/main b34a7a23) STRUCTURE RATCHET PASSED; ci predict: no closures, fast, governance or instrument red predicted. The delta from 1ce14cde is self-test lines only.
- diff mutants (round 4): `PREPR_SKIP_CLOSURES=1 MUTANT_IN_PLACE=1 MUTANT_CMD="python3 tools/audit/seat/merge_train.py --self-test" bash tools/pr/prepr.sh <body>` at 9d692d26 -> `PRE-PR: 9d692d26... rc=0`, 8 SURVIVED, all in self-test code (below), none on a production line nor on a line this pass adds.

## Unpinned sites

The 8 survivors prepr's diff arm reads at 9d692d26 (line numbers at that commit): the `_skip_readmit_self_test(check)` registration in `_self_test` (`merge_train.py:7085`, CALL_DEL), and seven CONST_SWAPs in `_skip_readmit_self_test`'s fixtures (`:11373` `V7` length, `:11386` / `:11389` the stub `run`'s return codes, `:11388` the stub's CARRY text, `:11390` `Train(..., min_runs)`, `:11407` / `:11408` the drain fixture's `pr` and `next`). A mutant there changes what the self-test feeds the train, not what the train does, so no check can kill it; the registration's deletion moves the check count (854 at the head), which no instrument reads. Disposition: self-test scaffolding, no killing check owed; no ledger triage written, since `tests/mutation_ledger/survivor_triage/` holds per-module files for `custom_components/` only.

## Red checks

None of the three is this diff's. The diff touches `tools/audit/seat/merge_train.py`, `tools/audit/seat/train.sh` and `dev/programme/delivery/3949.md` only. For each one, main is the null control.

- `tests / fast (3.14, 1/4)`: red only at the old head 78d4d9d0 (job 141178996356, run 46180854614, merge ref against main b0a4ae22). `tests/entities.py` failed the features freeze: `tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records`. Null control: main's own b0a4ae22 has the same count, 105273 against 104695 (`git show b0a4ae22:tests/features.py | wc -l`). Main first went over at a59a1b0d (#3940, 104990 lines, job 141046932402). The diff touches neither file. Cause and fix belong to main: a baseline race between merges, analysed in #3946 (R11-HOTFIX-MAIN-FAST). #3946 re-recorded the manifest at 1059c04a; the merge base 81301a74 records 105273 against 105273. The same shard at the current head dc3e3327 passes (job 141246317296). Cheaper detector: for this diff, none exists, because it cannot reach `tests/features.py` or its manifest. The main-side detector and its countermeasure are #3946's.
- `tests / nightly-status` (not required): it grades main's scheduled nightly, run 46208530028 at main 6050fc1 (#3952's merge, before #3946). Causes in that run:
  - `mutation-ledger (1..4)` and `mutation-nightly` refuse because the baseline `tests/entities.py` is red, the same features freeze as above.
  - `slow`: 4 of 6328 feature checks fail (`D16-s3-02` null controls off/unload/remove; `null: with the switch off a fire suppresses discretionary hot water (#3862)`).
  - `nightly-ha (2025.2.0)` and `nightly-ha (stable)`: `a5:pages_ok raised=['grid:InvalidData']`.

  None of these is in a file this diff touches. Null control: the same check is red on #3958 (job 141241417481) and #3903 (job 141268937116). The owner is main, and the lane's own fix and proof (`gh workflow run nightly.yml --ref main`) are main's. Cheaper detector: for this diff, none exists.
- `code-scanning alert 69 (py/redos)`: the regex in `replay_timeout_minutes` (`tests/replay.py`) can backtrack exponentially. It came from f5b2950c (11-26), and this branch inherits it from merge base 81301a74. Main replaced it with a line-by-line read in #3941 (e041ac24), after this branch's merge base. The PR's merge ref 9bb49e08 and origin/main carry no such regex. Null control: the alert is open on `refs/heads/main` itself, with main's python analysis at e041ac24 reporting it at `tests/replay.py:989`. The diff touches neither `tests/replay.py` nor any regex. Cheaper detector: for this diff, none exists. The defect's detector was CodeQL on main, and #3941 carries its fix.

## Forward-carry

none

## Friction

none

