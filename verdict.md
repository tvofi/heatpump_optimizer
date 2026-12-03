Fix review: merge e79d7fdf465fbc94c090977a8d42ea4c61576ceb

bus-nonce: 1b733e4ac0619159b6ea5024231e2a61
pending-ci: gate

Re-fire of the earlier review. That verdict was on probe/rev-4024-rev4024- (3baf3bb19eab), reviewed head 346bf825236dc86508d668b3adc3a95d3e30cf5e, and was not relayed because its nonce was malformed. It is copied as ev/prior_verdict.md. This review covers `git diff 346bf825 e79d7fdf` and whether the earlier findings are resolved.

## Evidence

- RESULT: the delta from 346bf825 to e79d7fdf is two first-parent commits. e7f1fab073 is a bot commit, `ci: re-record closures`, adding one line to `tests/closures.json` (`dev/audit/rounds/round11/D3/pins-inputs/run.sh`). e79d7fdf46 merges origin/main 7c9ffb609d (#4006, #4012, the v10.1.16 stamp). The PR's own three-dot diff at this head is the one at 346bf825 plus that closures line and nothing else (ev/own_diff_delta.txt). No production file, budget, claim file, VERSION or notes heading is in the PR's own diff.
- RESULT: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at e79d7fdf printed `ALL 409 GUARD PIN CHECKS PASSED` (ev/guard_pins_head.txt). The pins still hold over main's merged coordinator and supply_hold changes.
- RESULT: the mutation proof re-ran at this head. `bash dev/audit/rounds/round11/D3/pins-inputs/run.sh` gave guard_pins `SURVIVED NULL` + 22/22 KILLED and ledger_guard_pins `SURVIVED NULL` + 23/23 KILLED, rc=0, with no non-NULL survivor (ev/head_run.txt). The 21 killed_by ledger rows remain earned.
- RESULT: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- RESULT: `closure.py select --diff <merge-base>` printed `MODE: SCOPED -- 3 script(s) run, 35 scoped out.` (ev/closure_mode.txt). The earlier review saw 34 scoped out; the extra script comes from main, and the 3 run are unchanged.
- RESULT: `git merge-tree --write-tree origin/main e79d7fdf` returned rc=0, tree 706a34b56f, no conflict (ev/merge_tree.txt).
- RESULT: earlier findings. The prior verdict's `## Red checks` entry for `governance / policy-docs` (an inherited machinery_ratchet target FAIL) no longer applies: no check run at this head other than `gate` is red, and main's #4012 re-anchored that target. The prior note on the stale `R11-CARRY-TICK-OWED` label is unresolved and carried below.
- CI at this head: `merge_train.py classify e79d7fdf... --pr 4024` printed `WAIT e79d7fdf465fbc94c090977a8d42ea4c61576ceb pending: gate red: none` from 01:58 to 02:31 UTC, about 33 min of polling (ev/classify_last.txt). The `CI code` workflow run was still queued at this head. Hence `pending-ci: gate`.

## Notes

- Note: stale-record: the PR title is still `R11-CARRY-TICK-OWED: carries`, and `dev/programme/delivery/4024.md` names `R11-CARRY-TICK-OWED`. The work is R11-D3-PINS-inputs. This is paperwork, not a block. Carry: dismissed: a title and record-row label on this PR for the orchestrator to correct; it changes no later stage
