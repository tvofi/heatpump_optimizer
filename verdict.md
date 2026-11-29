Fix review: merge 8cd47bdde5abdef26f961447aa12fed763eaeee3

bus-nonce: 7aa69c53fffca9011778fb9c8b718c19
pending-ci: tests / arch-instrument, tests / closures, tests / coverage, tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 4/4), tests / mutation-pins (1), tests / mutation-pins (2), tests / mutation-pins (3), tests / mutation-pins (4), tests / mutation-pins (5), tests / mutation-pins (6), tests / mutation-pins (7), tests / mutation-pins (8), tests / mutation-pins (9), tests / mutation-pins (10), tests / mutation-pins (11), tests / mutation-pins (12), tests / replay

## Findings

- Note: figure: the body's mutation counts disagree with each other. `## Mutation proof` says "27 hand mutants ... 26 KILLED". `## Figures` says "25 targets, 24 red, 1 survivor". The table lists 25 rows, so the two extra hand mutants are probably case8a and case8b, which are named only in prose. Paperwork, not a block (fix-review.md C5). This seat re-drove case8a at the head (below). Carry: dismissed: paperwork in a body; the reviewed code and tests are unaffected
- Note: round: this is at least the eighth review of #3907. fix-review.md owes a re-cut from the fourth round. The earlier verdicts already record this, and it is the orchestrator's dispatch decision, not this seat's. Carry: dismissed: dispatch decision, already recorded in the fifth verdict (probe/rev-3907-a67098cf)
- Note: ledger: the body says 5 pins that survived the span runs, plus 35 HDR-span pins not yet driven, still name `tests/features.py`, although their checks moved to `tests/features_plan.py`. Those pins may print `PIN NOT REPRODUCED`, which reports and does not fail. This seat did not re-derive the 5 or the 35. It did confirm that the 36 re-pointed pins are exactly the 36 ledger files in the delta, each now naming `tests/features_plan.py`. Carry: dismissed: the mutation-pins lane reports a non-reproduced pin on every run, and no code or test is wrong

## Evidence

- Head measured: 8cd47bdde5abdef26f961447aa12fed763eaeee3 (`ev/HEAD.txt`). It is the body's `## Head` SHA, a merge of authored code head 101d8b7266 into 9b009b7453 (CI's `ci: re-record closures` on 2e095242e2).
- Roles drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Round and scope: this is a later round. The last `merge` verdict was at 93ec047a1b (probe/rev-3907-a67098cf). `review_carry.py 93ec047a1b 8cd47bdde5` prints `FRESH-REVIEW` (`ev/review_carry.txt`), so the round covers the delta: 06491443d5 and 2e095242e2 are automatic merges of main, 9b009b7453 is CI's closure re-record, 8c774127a2 moves the spans, and 101d8b7266 re-cuts the scopes.
- Delta contents: `git diff 2e095242e2 101d8b7266` touches no `custom_components/` and no `.github/` file (`ev/delta.txt`). Step 12 does not widen.
- Prior block resolved: verdict/3907 at 4eb26dc4af blocked on `introduced-red`, the features.py freeze.
  - `features_freeze.py --check` at the head reads `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc 0 (`ev/freeze_head.txt`).
  - `tests/features.py` is 105800 lines.
  - `tests/features_frozen_budgets.json` is byte-identical to origin/main's merge base b34a7a2386; the three-dot diff is empty.
  - The raise that d66973b406 took is gone.
- The move is faithful (line multiset, `git diff 2e095242e2 101d8b7266`). Every line removed from `tests/features.py` reappears in `tests/features_plan.py`, with two exceptions:
  - The duty-switch commit-stage fixture is re-spelled `_hdr_st_*` / `_hdr_dsp_solve`. It uses the same install (750 l buffer, `mixing_valve_mode` none, 1.5 to 5.5 kW, cycling_cost 0.3, pair (1.0, 0.0), off (501.0, 0.0), unlatched (False, False)), the same price phase 30, the same initial state (legionella 20 h) and the same outdoor curve as the original `_dsp_solve(_DSP_PAIR, _DSP_OFF)`. The two check strings are verbatim.
  - The `_dsp_days` dictionary is narrowed to `_dsp_cold`, with arms both and no operand at -1 degC. These are the only keys any check read (`grep _dsp_days` at 2e095242e2 finds the cold-day both and no-operand reads only).
- Seam run: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head reads `ALL 91 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0, in 69 s (`ev/features_plan_head.txt`).
- Hand mutants: each was applied to a git-archive copy of the head, then the whole `tests/features_plan.py` was run (`ev/mut_*.txt`, full logs in `ev/mut_*_full.txt`).
  - M4, `optimizer.py:348` `received = space if descent else runs.received(` replaced by `received = runs.received(`: `1 of 91 ... FAILED` ("the true objective's received draw is runs.received of the shipped plan ...").
  - case8a, `coordinator.py:6314` `approach=draw_range.solve_approach(...)` replaced by `approach=None`: `1 of 91 ... FAILED` ("the scheduled solve record and the what-if scratch solve hand the optimizer the approach ...").
  - SHIPMIN, `optimizer.py:710` `_commit_runs` `key=lambda c: c[0]` replaced by `key=lambda c: 0` (ships the first descent): `1 of 91 ... FAILED`. The moved commit-stage check "a solve that prices a stop commits both descents and ships the lower" kills it in its new home.
  - Re-pointed pin `dhw_charges.py <module> CONST 805aff0a`, `_STORE_MARGIN_K = 0.02` replaced by `0.04`: `3 of 91 ... FAILED`, so the ledger's new `killed_by: tests/features_plan.py` reproduces.
- Re-pointed pins: the delta has 36 ledger files, and each `+ "killed_by"` line names `tests/features_plan.py`. This matches the body's 36.
- Scopes re-cut: `python3 -I tools/audit/check_scopes.py --repo .` at the head exits rc 0 with `ok D5 ... s7:1f/0loc/4402u ... s9:70f/0loc/4077u`, which matches the body (`ev/check_scopes_head.txt`). `tests/features_plan.py` falls to D5 seat s9 (`rest`), so the re-cut orphans no file.
- Structure: `PYTHONPATH=tests/hastub python3 tests/structure.py` at the head reads `RESULT module_excess_loc=21647` and `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure_head.txt`).
- Budget raises: `budget_raise_gate.py --base b34a7a2386 --head 8cd47bdde5` lists one raise, `module_excess_loc: 21598 -> 21647`. That is #3805's +49, approved in owner reviews 6098407582 and 6101228622 at earlier heads. It still owes an approval at this head (`REFUSED: tvofi's approval is on 4eb26dc4af60, not this head`, `ev/budget_raise_gate.txt`). The other moved rows only lower.
- Merge with main: `git merge-tree --write-tree origin/main 8cd47bdde5` exits 0 at origin/main 456613c0cf (`ev/merge_tree.txt`). It prints no MERGE-CLAIM marker.
- Version and claim files:
  - `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched in the three-dot diff from b34a7a2386.
  - `tests/golden/claimed_drift.txt` differs three-dot only by #3805's `cycling_cost` and `everything_on` claims and the matching may-drift suspensions. #3805 is not on main (`git merge-base --is-ancestor d74d12dd22 origin/main` is false), and its code is stacked in this branch.
  - The claim file is unchanged across the delta (2e095242e2 to the head).
  - CI's golden lane grades the drift. This seat did not re-run `env_drift.py --all`.
- Not re-derived by this seat (a delta round with no production change does not reopen them): the harness-arm figures, the axis grep counts, the architecture-score dS and the closures counts. CI's `arch-score` and `tests / closures` at this head grade the last two.
- CI: `merge_train.py classify 8cd47bdde5 --pr 3907` was polled in the background every ~62 s from 15:25Z to 15:55Z (`ev/classify_poll.txt`). Every run read `WAIT 8cd47bdde5abdef26f961447aa12fed763eaeee3 pending: gate red: none`, so the verdict returns with `pending-ci`.
  - Still queued or running at 15:55Z (`ev/pending_checks.txt`): `tests / fast` 1/4, 2/4 and 4/4, `coverage`, `closures`, `replay`, `arch-instrument`, and `mutation-pins` (1) to (12).
  - Concluded `success`: `arch-score`, `codeql` (python, javascript-typescript, actions), `hassfest`, `validate-hacs`, `tests / briefs`, `tests / closure-scope` and `governance / wave-script`.
- Owed reds (`ev/owed_reds.txt`: `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`):
  - `tests / mutation` (job 141394139029) is red at this head with `MUTATION TABLE REFUSED -- 1487 unpinned site(s) against 1391 at the ratchet base 456613c0cf, 96 of them added by this diff`, the ADDED UNPINNED class (`ev/ci_mutation_job_tail.log`). Under ci-autofix.md, `mutation-autofix` repairs it. The body's `## Red checks` answers it by naming it, with `ci_predict.py` as the cheaper detector, so it is answered.
  - The body's `## Unpinned sites` lists 93 sites from `prepr.sh` step 7d, against CI's 96. That is a figure from an earlier head, paperwork only.
  - No other owed red is concluded red at this head.
- Other reds, not owed:
  - `budget-raise-gate` is the approval this verdict precedes (#3805's +49).
  - `tests / nightly-status` grades main.
  - `gate` (job 141395081210) concluded failure, but classify reads its gate-red set as none, as the fifth verdict also recorded.
