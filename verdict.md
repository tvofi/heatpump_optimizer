Fix review: merge 3c93ce3c61a6594f79f002226f33bf55c6341181

bus-nonce: bee5488efc3f980e5aa5aa9c95467355
pending-ci: gate

Round 3 (a later round over the reviewed head 7fc9bb2231515828133c35b811283590240c69a8; packet `## Review scope: delta`).

## Findings

None.

## Evidence

- Delta (fix-review.md step 12): `git diff 7fc9bb22 3c93ce3c` is one commit, 3c93ce3c `Merge remote-tracking branch 'origin/main' into fix/r11-mutpin-comfort-band`, with parents 7fc9bb22 and e6591256 (origin/main, which includes #4238). `review_carry.py 7fc9bb22... 3c93ce3c...` prints `CARRY` (0 of 1 branch-only commits are non-merge). The head tree 9b481ff0 matches `git merge-tree --write-tree 7fc9bb22 e6591256`, so the merge is git's own resolution with no hand edits (`ev/delta_checks.txt`).
- Scope not widened: the production part of the delta is main's own (button.py, const.py, coordinator.py, external_heat.py, inputs.py, optimizer.py, silent_mode.py, sysid.py, thermal_model.py, valve_store.py, translations, card). None of it touches `comfort_band.py`, `config_flow.py` or `tests/config_flow_steps.py` (`ev/delta_checks.txt`). CI runs the pinned tests against the merged tree, so the delta puts no reviewed code at risk that CI would not detect.
- Previous verdict's findings:
  - ci-red (inherited `tests/features.py` freeze breach): resolved. #4238 is in the head's history (1a856f00), and `tests / fast (3.14, 3/4)` and `(4/4)` are green at this head. 1/4 and 2/4 were still running at the last read.
  - Note root-cause-unanswered: resolved. The body's `## Red checks` now names `gate` and `tests / fast (3.14, 1/4)` as inherited from main and repaired by #4238.
- Step 1, mutation proof re-taken at this head (detached worktree at 3c93ce3c, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`):
  - NULL: rc=0, `ALL 837 checks PASSED` (`ev/null_run.txt`).
  - Sample mutants, all KILLED: 139 CMP_BOUND `pair_night >= pair_day` (3 failed), 148 CMP_BOUND `pair_start > pair_end` (1), 215 GUARD_OFF `if False:` (3), 246 CMP_BOUND `day >= maximum` (3). Each count matches its ledger row's `failed=` (`ev/mutants_head.txt`).
  - Worktree restored clean.
  - The full set of 13 was re-taken in round 2 at 7fc9bb22, and the delta does not touch the mutated file or the test, so that proof carries.
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Steps 4/5/6/14: the three-dot PR diff (`e6591256...3c93ce3c`) is `tests/config_flow_steps.py` (+60), 9 `killed_by` ledger rows and `dev/programme/delivery/4231.md`. It has no golden, claim file, budget, closures, `VERSION`, manifest or notes heading, and no `custom_components/` or `www/` line. No D12 axis is reached. The `VERSION` and notes changes in the two-dot delta are main's v10.3.1 stamp, not the branch's.
- Step 13: `git merge-tree --write-tree origin/main 3c93ce3c` rc=0. origin/main e6591256 is the head's second parent.
- Roles diff `merge-base...origin/main -- dev/governance/roles/`: empty.
- Live checks (REST `check-runs`, last read about 09:25 UTC, `ev/check_runs.txt`):
  - `gate` concluded failure, as in round 2's placeholder; `merge_train.py classify` reads it as `red: none` and pending.
  - `tests / nightly-status` concluded failure. It is not in the owed set, so no answer is owed.
  - Still running: `tests / fast (3.14, 1/4)`, `(2/4)`, `tests / closures`, `tests / coverage`, `tests / arch-instrument` and `governance / instrument-self-tests`.
  - `merge_train.py classify 3c93ce3c... --pr 4231` printed `WAIT ... pending: gate red: none` on every poll from 09:03 to 09:30 UTC (`ev/classify.log`), so this verdict carries `pending-ci: gate` for the relay.
- The review packet's `head-ready` refusal comes from its GraphQL read, which is unavailable in this session. The live state was read over REST instead.
- Finder's harness: none named (mutation-debt group). No heavy CI run was repeated.
- seat_comms: the heartbeat ran; the inbox printed no commands.
