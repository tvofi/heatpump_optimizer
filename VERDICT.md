Fix review: blocked 3c93ce3c61a6594f79f002226f33bf55c6341181 ci-red: required gate red at this head in check suite 131782980252 (CI code run 48748869938), whose stale pr-contract failure on the earlier body was never re-run; code, tests and mutation proof pass at this head, so re-running that run's failed jobs and a green classify make this a merge on an unchanged diff

bus-nonce: 198eedcc15d74e464d9daad7244474e4

Round 3. This is a later round over the reviewed head 7fc9bb2231515828133c35b811283590240c69a8 (packet `## Review scope: delta`).

## Block

`merge_train.py classify 3c93ce3c... --pr 4231` prints `RED 3c93ce3c61a6594f79f002226f33bf55c6341181 pending: none red: gate` and exits 1 (`ev/classify.log`). `gate` is in the `merge_train.py owed-reds` set. There are three `gate` check runs at this head (`ev/check_runs.tsv`):
- suite 131782980252, run 48748869938 (CI code): job 149907277230, failure. It printed `FAIL pr-contract / pr-contract: failure (this run)` (`ev/gate_149907277230_tail.txt`).
- suite 131783006614, run 48748879818 (CI edit, attempt 2): job 149911075316, failure. It printed `FAIL pr-contract / pr-contract: failure (run 48748869938)`.
- suite 132378861730, run 48966966287 (CI edit, 2026-12-12): job 150610561350, success. Its `pr-contract / pr-contract` (150609945808) also succeeded.

`latest_runs` keeps the worst of each suite's latest `gate` (A5), so the newer green does not cover the older red. The code suite's `pr-contract` job 149904407278 failed only on the body at that time: `check tests / closures is red and ## Red checks does not name it` (`ev/pr_contract_149904407278_tail.txt`). The current body names it under `## Red checks`, and the 2026-12-12 `pr-contract` is green. Every other job in the code suite concluded success. That includes `tests / fast (3.14, 1/4..4/4)`, `tests / mutation`, `tests / closures`, `tests / coverage` and `tests / typing`. `tests / nightly-status` is red but outside the owed set, so it is not answered here. A head with a red required check takes no merge verdict (C8).

To clear this block, re-run the failed jobs of run 48748869938 (`gh api -X POST repos/tvofi/heatpump_optimizer/actions/runs/48748869938/rerun-failed-jobs`), and run 48748879818 too if its suite still reads red. Once classify prints GREEN at this unchanged head, the review below carries.

At about 11:58 UTC, one classify read printed `WAIT ... pending: gate` (`ev/classify.log` holds the later read). No new run or attempt appeared at this head (`actions/runs?head_sha=`: 48748869938 is still attempt 1). The next read was RED again, so I read that WAIT as transient.

## Findings

- None open. The previous verdict's block was main's tests/features.py freeze breach, repaired by #4238. That repair is in this head's history (1a856f0080, merged through e6591256), and `tests / fast (3.14)` is green at this head. The previous root-cause note is resolved: the body's `## Red checks` now names `tests / closures` (UNDER-SCOPED) and the inherited `gate`/`tests / fast` features-freeze red.

## Evidence

- Delta (step 12): `git log 7fc9bb22..3c93ce3c` has one branch-only commit, 3c93ce3c, `Merge remote-tracking branch 'origin/main' into fix/r11-mutpin-comfort-band`, at parents 7fc9bb22 and e6591256. `review_carry.py 7fc9bb22... 3c93ce3c...` prints `CARRY`. The head's tree 9b481ff036 is the same tree `git merge-tree --write-tree 7fc9bb22 e6591256` writes, so git resolved the merge with no hand edits (`ev/delta_checks.txt`). The delta's production changes are main's own: optimizer.py, sysid.py, valve_store.py, silent_mode.py, thermal_model.py, translations, and const.py's `INPUT_RANGE_TEMPERATURE_ONLY`. None of them touches `comfort_band.py`, `config_flow.py` or `tests/config_flow_steps.py`. CI runs this PR's checks over all of them, so the scope was not widened.
- Step 1, mutation proof re-taken at this head. I ran my own driver `ev/mut.py`, with cmd `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, in a detached worktree at 3c93ce3c, one mutant at a time. The unmutated run (NULL) gives rc=0 and `ALL 837 checks PASSED`. All 13 named mutants are KILLED (`ev/mutants_head_first.txt`, `ev/mutants_head_rest.txt`): 139_CMP, 148_CMP, 157_CMP_lo/hi, 167_CMP_lo/top, 169_CMP, 169_GUARD, 215_GUARD, 246_CMP_lo/hi and 255_CMP_lo/top. Each one fails a `comfort band edge:` or `comfort band:` probe that names the rule the mutant moves. The worktree was restored to a clean `git status`.
- vacuous_probe (round note): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Step 13: `git merge-tree --write-tree origin/main 3c93ce3c` gives rc=0 at origin/main dc0facba.
- Steps 4/5/6/14: the PR diff (`merge-base...head`) is `tests/config_flow_steps.py` (+60), 9 `killed_by` ledger rows and `dev/programme/delivery/4231.md`. It has no golden, claim file, budget, closures, VERSION, manifest or notes heading, and no `custom_components/` or `www/` line. No D12 axis is reached.
- Roles diff `merge-base...origin/main -- dev/governance/roles/`: empty.
- The review packet's `head-ready` refusal comes from its GraphQL read, which is unavailable in this session. I read the live state over the REST `check-runs` API instead. Finder's harness: none named. No heavy CI run was repeated.
