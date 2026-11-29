R11-HOTFIX-TRAIN-SKIP-READMIT (proposal P-train-timeout-skip-readmit; owner ruling 11-28, an exception to the tooling freeze). On train 2 (11-28) `already_held` re-admitted a same-verdict skip only for HOLDER, BRANCH-POLICY and PRE-FLIGHT, so five green PRs skipped on the train's own CI-wait TIMEOUT or a read at a moved head (#3897, #3845, #3870, #3872, #3883) answered `ALREADY #N: skipped by this train at this same verdict` until the train exited.

## Re-cut

Round 4 (verdict 70341304 blocked dc3e3327 mutation-vacuous: M17, M18). Arms that fire, in `tools/audit/seat/merge_train.py`:
- `HeadRed` whose only red is `["TIMEOUT"]` carries `CI_TIMEOUT`; the three approve-step stops at a moved head (`land`, the carried approval, the mandate approval) carry `HEAD_MOVED`; `READMIT_ON_GREEN = (CI_TIMEOUT, MAIN_MOVED, HEAD_MOVED)` joins `READMIT_SAME_VERDICT`, so `already_held` admits them at the same verdict.
- `add` re-reads such a skip in `Train.readmit_refusal`: `Train.live_classify` (`classify_cmd`, pull-request reading) must be GREEN and `review_carry.py <verdict> <live head> --main origin/<base> --verdict-only` must exit 0; otherwise `ADD REFUSED #N readmit: ...` rc 1, nothing spooled. A `Stop` out of the classify read is refused the same way, never raised out of `add`.
- `add --only` (`merge_train.py add`, `train.sh add`): a train the add starts runs the entry and spooled leftovers alone; `ready_batch` is not read.

This pass adds two self-test checks to `_skip_readmit_self_test` and changes no production line: `main(["add", "9", <verdict>, ..., "--only"])` through the CLI parse starts a train over the entry alone (kills M17), and a `live_classify` raising `Stop` is `ADD REFUSED #9 readmit:` rc 1 naming the head and the Stop's why, nothing spooled, `review_carry.py` never asked (kills M18).

## Head

`9d692d260894960484f74ed3ac82522e7649cbe0`, one commit on `dc3e332703d48ce3134bc4ea87a7d1d2aba3eef7`; merge base `81301a74629aaf6b23763caf75b6c8ba9398edb4`; measured with origin/main at `d33d125f6d4c12a100041afb96dec3a21d8f1a81`, 2026-11-29T07:24Z. `git merge-tree --write-tree origin/main HEAD` rc 0.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'python3 tools/audit/seat/merge_train.py --self-test'`, spec = the reviewer's M17 (`front=a.front, only=a.only)` -> `front=a.front)`) and M18 (`except Stop as s:` / `code, line = None, s.why` -> `except KeyError as s:` / `code, line = None, str(s)`), copied verbatim from `review/3949:evidence/mut_driver_round2_items.py`:
- at dc3e3327 (failing first): `SURVIVED NULL`, `SURVIVED M17`, `SURVIVED M18`.
- at 9d692d26: `SURVIVED NULL`, `KILLED M17`, `KILLED M18`.

The reviewer's driver `review/3949:evidence/mut_driver.py` (sha1 44cf0bc4a40f1a53590fa89a930f6ab789e54c1b), run unchanged at 9d692d26 in a separate worktree, full self-test per mutant, file restored: all 16 KILLED (M1–M16, each `854 checks, N failed` with N from 1 to 6), `restored: True`; the M17/M18 kills above are the two this verdict blocked on.

## Null control

At dc3e3327 `merge_train.py --self-test` prints `852 checks, 0 failed`; at 9d692d26 `854 checks, 0 failed`, the two added checks. Each carries its own null: the CLI add without `--only` takes the stubbed ready set into the first batch (`[[9, 4]]` against `[[9]]` with it), so a check whose stub never reached `train_add` reads false; the Stop case asserts the refusal line carries the Stop's own why (`check-runs unreadable: 502`), so a refusal from another arm (unreadable head, RED) reads false. Under M18 the Stop escapes `add` and the check reads the exception as rc, not 1.

## Figures

- merge_train self-test: `python3 tools/audit/seat/merge_train.py --self-test` -> 854 checks, 0 failed (852 at dc3e3327).
- train.sh self-test: `bash tools/audit/seat/train.sh --self-test` -> ok.
- gate scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 2 script(s) run, 32 scoped out.` (`tests/doc_claims.py`, `tests/entities.py`); `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> ALL 445 checks PASSED; `PYTHONPATH=tests/hastub python3 tests/entities.py` -> ALL 2801 ENTITY CHECKS PASSED.
- structure ratchet: `python3 tests/structure.py` -> STRUCTURE RATCHET PASSED.
- architecture score: `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` -> `Architecture score: dS +0.0000 NULL`.
- the finder's harness: none exists; the group is a proposal measured on train 2's log, not an audit finding.

- diff mutants: `PREPR_SKIP_CLOSURES=1 MUTANT_IN_PLACE=1 MUTANT_CMD="python3 tools/audit/seat/merge_train.py --self-test" bash tools/pr/prepr.sh <body>` at 9d692d26 -> `PRE-PR: 9d692d26... rc=0`, 8 SURVIVED, all in self-test code (below), none on a production line nor on a line this pass adds.

## Unpinned sites

The 8 survivors prepr's diff arm reads at 9d692d26 (line numbers at that commit): the `_skip_readmit_self_test(check)` registration in `_self_test` (`merge_train.py:7085`, CALL_DEL), and seven CONST_SWAPs in `_skip_readmit_self_test`'s fixtures (`:11373` `V7` length, `:11386` / `:11389` the stub `run`'s return codes, `:11388` the stub's CARRY text, `:11390` `Train(..., min_runs)`, `:11407` / `:11408` the drain fixture's `pr` and `next`). A mutant there changes what the self-test feeds the train, not what the train does, so no check can kill it; the registration's deletion moves the check count (854 at the head), which no instrument reads. Disposition: self-test scaffolding, no killing check owed; no ledger triage written, since `tests/mutation_ledger/survivor_triage/` holds per-module files for `custom_components/` only.

## Red checks

none

## Forward-carry

none

## Friction

none
