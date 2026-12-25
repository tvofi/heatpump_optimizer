Fix review: blocked 4874e2b04eb84935685773d1d1e8d014b85ab97a mutation-vacuous: the #4508 retry classification in tools/policy/policy_lint.mjs:3527 and tools/policy/policy_lint.mjs:3531 can be undone with every check green
pending-ci: gate

Round 1 of R12-GOV-metrics, at the handoff head above, merge base `771c3df737`. The code behaves as the body says everywhere it was measured. The block is for one missing test, and the repair is a fixture.

## Blocking

1. **The retry of #4508 is tested only behind a label the fixture supplies itself.** The rows in `assertAcceptance` hand `ghGet` answers that already carry `transient`. The lines that decide it, in `curlGet`, are reached by one check, the failed-enumeration arm of `tests/entities.py`, whose stub answers 502 only. Three single edits survive:
   - `tools/policy/policy_lint.mjs:3527`, `transient: true` to `false`: a curl failure is no longer asked again, which is half of what the body's #4508 row states.
   - `tools/policy/policy_lint.mjs:3531`, `/^5\d\d$/` to `/^[45]\d\d$/`: a 404 is asked twice. The approved design names "a 404 is asked once" as the control.
   - `tools/policy/policy_lint.mjs:3531`, the test narrowed to `code === '502'`: a 503 or 504 voids the window.

   Each was run against `node tools/policy/policy_lint.mjs` (rc 0, 311 pins hold) and against the failed-enumeration checks lifted from `tests/entities.py` (green). The full `tests/entities.py` was not run on the mutants: its other stub on this path (`_FETCH_BIN`) answers 200 to everything, so it cannot tell them apart. `policy_lint_mutants.mjs` names neither function.

   They are not equivalent. `--stats` over a one-merge window, a stub `curl` first on PATH:

   | tree | first answer | requests | `retries=` | window |
   |---|---|---|---|---|
   | head | curl exit 28 | 8 | 4 | read |
   | 3527 mutant | curl exit 28 | 1 | 0 | UNCHECKED |
   | head | 404 | 1 | 0 | UNCHECKED |
   | 3531 widened | 404 | 2 | 1 | UNCHECKED |
   | head | 503 | 8 | 4 | read |
   | 3531 narrowed | 503 | 1 | 0 | UNCHECKED |

   The first mutant brings #4508 back for a dropped connection. Deleting the 5xx test outright (`false`) is red, in `tests/entities.py` alone, so the body's "the 5xx test" holds for that edit. Repair: drive `curlGet` itself, or `ghGet` over a stub `curl`, with an exit code, a 404 and a 5xx other than 502.
   Carry: R12-GOV-metrics

## Non-blocking notes

2. Note: a first-parent commit whose `(#N)` names an issue gets a 404 from `/pulls/N`, reads `unread` and voids the window, although a 404 is an answer. From reading the code, not run.
   Carry: dismissed: the approved design keeps unread fail-closed, and the reason is printed
3. Note: on a loaded box one unrelated `bus.sh --self-test` row, "a dead holder's lock is taken over and released (P354)", failed once under a mutant that does not touch locks. It passed in the unedited run and under another mutant.
   Carry: dismissed: seen once under load, not in code this diff changes

## Finders' harnesses, base then head

| finding | base | head |
|---|---|---|
| #4511 `block_classes.mjs`, untaught of 421 | 72 | 40 |
| #4512 `m6_role_guard.mjs`, filed under a missing path | 7 | 0 |
| D13-s1-01 `rereview.py`, `measure_rereview` | 158 | 18 |
| D13-s3-01 `m4_reach.py`, window merges reached | 0 of 128 | 128 of 128 |
| D14-s1-82, live `bus.sh orphans` | 93 stranded | 43 stranded, 52 no-pr-owed |
| D14-s1-83 `lost_ledger.py` | 3729.25 min | 0 |
| D14-s1-84 `umbrella_names.py`, reddened and unproven | 8 and 39 | 7 and 36 |

- `rereview.py` ran at the head with one line ported by this reviewer: its memo is keyed on the old base argument. `m4_reach.py` ran at the head with the four window variables now required.
- The live orphan runs read no merged pull request at either end (`merged-pr=0`), so they show the topic rule and not the body's "2 of 14". Over the finder's 69 recorded lines, `owes_pr` keeps 19.
- `m5_ci_cost.py` reads 0.184 at the base and stops at the head, whose reads it does not stub. **D13-s3-05's 0.265 to 0.825 was not re-derived**, nor were the finders' readings for #4507, #4509, #4510, #4605 and #4513 to #4517. Those rest on the self-tests and mutants below.

## Own mutants

33 further single edits, all red where the unedited files are green: 17 on rates, cost, re-reviews, names, topics, the week and the early-red replay; 9 on the lint, the class words and `app_comment.sh`; 3 on the arms of a failed enumeration; 3 on `bus.sh`; 1 on the relay.

## Checks at the head

- `tests/entities.py`: all 3341 passed. `tests/structure.py`: passed, and passed on this head merged with main `88b4b39842`. The merge is clean; both ledger files were resolved by their driver.
- Budget: `inherited_excess_loc` 811 to 810 is a cap going down. No budget is raised.
- Self-tests, none failed: `bus.sh` 289, `cloud_relay.sh` 601, `cloud_dispatch.py` 272, `app_comment.sh` 81, `ledger.py` 135, `flow_metrics.py` 21, `d11lib.py` 12, `dora_keys.py` 19, `governance_cost.py` 19, `r12_d14_gh_inputs.py` 63, `r12_early_red_replay.py` 14, `friction_issues.mjs` 128, `check-wave-script.mjs` 315; `merge_train.py`, `review_strength.py`, `topic_grammar.py` and `agreement_py.py --run` rc 0.
- `policy_lint_envmatrix.mjs`, this matrix over the head's programs: 16 outcomes held, 0 did not.
- Class: every literal class word that `tools/`, `dev/governance/` and the wave script put after `blocked <sha>` passes `--verdict-class`, but for the two planted ones (`zz-word`, `test-gap`).
- Version, notes and claim files are untouched. The red history was not read here.

Policy text in the diff: a dated correction in `dev/programme/RULINGS.md`, `dev/governance/config/cfr_exclusions.json`, and the reviewer brief in `cloud_dispatch.py`. The code-owned files are the ones the body lists. All need tvofi's review.
