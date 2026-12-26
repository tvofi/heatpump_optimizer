Sixteen reviewed groups of tools and tests in one pull request: checks that stayed green under the defect they are there for, and tools that answered wrongly without saying so. No file of the integration changes but for one comment, so no installation behaves differently.

Closes #4380
Closes #4507
Closes #4508
Closes #4509
Closes #4510
Closes #4511
Closes #4512
Closes #4513
Closes #4514
Closes #4515
Closes #4516
Closes #4517
Closes #4546
Closes #4550
Closes #4561
Closes #4562
Closes #4566
Closes #4567
Closes #4568
Closes #4572
Closes #4578
Closes #4598
Closes #4605
Closes #4613
Closes #4614
Closes #4615
Closes #4617
Closes #4618
Closes #4619
Closes #4620
Closes #4630
Closes #4638
Closes #4640
Closes #4641
Closes #4644
Closes #4700
Closes #4762
Closes #4792
Closes #4793

Refs #4557, which stays open for one shape of a swallowed failure. Refs #4386, #4391, #4393, #4396, #4397, #4542, for the parts that lie in this batch's files.

## Approval

Three changes are policy and need tvofi's approving review at this head. None is given yet.

- **A new refusal, `ledger-growth`** (`tools/policy/policy_lint.mjs`, D11-k3-5). An entry or a larger count in `dev/governance/config/policy_known_bad.json` that the merge base did not hold is refused: the finding is fixed. Two cases pass: a renamed policy file keeps its entry at the same or a smaller count, and with no readable merge base the check is skipped and prints a line saying so. Until now `--record-known-bad` could silence a new finding.
- **One sentence of `dev/governance/rules/defect-root-cause.md`**, with its two generated copies: a self-test step that is red at the same step of main is main's. The clause "others stay unowed" left to pay for it, since the same paragraph already says that a red outside the owed set blocks nothing.
- **An approval that carries** (R12-GOV-merge-classes; `CLAUDE.md` rule 2 and decision 0013). Both said that the approval must be on the head. It now also carries to a later head, when that head is git's own merge of the approved commit onto main and the pull request's patch is the same at both. The five gates that ask share one rule, `approval_carries` in `tools/policy/budget_raise_gate.py`; what cannot be read does not carry. Its body found no entry for the decision in `dev/programme/RULINGS.md`, so this review confirms it.

`.github/workflows/governance.yml` and `tools/ci/` change too, and need the same review as code-owned paths.

One question of R12-SEAM-test-gates-F is not decided by this merge (D9-s3-07). Two of the cycle lane's five scenarios measure another house than the one they are named for. The repair needs two values of `tests/cycle_budgets.json` recorded anew, which is a raise. It is held out, at `handoff-wip/r12-fix-test-gates-f-cycle-house`.

## What it holds

Each item was reviewed at the sha in the second column, and each verdict reads "merge". The findings, the alternatives, the proofs and the figures are in the item's own body.

| item | reviewed sha | its body | verdict |
|---|---|---|---|
| R12-SEAM-test-barriers | `7ed69ac4560c43b224eb30004fe4e8be448f05da` | `handoff-body/r12-seam-test-barriers-r4` at `85c455275cb0` | `probe/pre-test-barriers-r4-7ed69ac4-local` at `648bd20a7596` |
| R12-SEAM-test-gates-F | `41b7402ce68999070b5f4083db55e62280c4e9c6` | `handoff-body/r12-fix-test-gates-f` at `892d31aaecbc` | `probe/pre-test-gates-f-41b7402c` at `fd71b64a7b57` |
| R12-EVAL-REGRET-INSTALLS-F | `0eccfb377e2cdc5733d5462735bac680ea743da0` | `handoff-body/r12-fix-eval-regret-installs-f` at `8cda44b592a7` | `probe/pre-eval-regret-installs-f-0eccfb37-local` at `06f2280ea70a` |
| #4896 (R12-EVAL-COVERAGE) | `880f9721cfb99f4556ec90cf6282255bc3cfb77b` | `handoff-body/r12-merge-4896` at `b68eb0f145ad` | `probe/pre-4896-880f9721` at `f89bc8698020` |
| R12-GOV-selftest-policy | `e60a7d78d35299bff178e0c47d185e79e9274137` | `handoff-wip/r12-gov-selftest-policy-body` at `624869e70ea8` | `probe/pre-gov-selftest-policy-e60a7d78-local` at `d602b19ecb25` |
| R12-GOV-ledger-tools | `326e712f4ce452a5308a99227724ec0fd764050e` | `handoff-wip/gov-ledger-tools-body` at `64e30417bb97` | `probe/pre-gov-ledger-tools-326e712f-local` at `a73585d6c756` |
| R12-GOV-inherited-red | `35456b78f33bf9b38ccff489d4f4340f9d4c042f` | `handoff-wip/gov-inherited-red-body` at `35b06cb0050f` | `probe/pre-gov-inherited-red-35456b78-local` at `5450e3da9c1f` |
| R12-GOV-merge-classes | `98cee42b4de2b675a8c938daabc259512ce17c38` | `handoff-body/gov-merge-classes-r2` at `034d39145349` | `probe/pre-gov-merge-classes-98cee42b-local` at `8afa7a84e929` |
| R12-GOV-metrics | `13639a74debc342fb97a09054d04bde88fad80f6` | `handoff-body/gov-metrics-r2` at `2dc834831e07` | `probe/pre-gov-metrics-13639a74-local` at `6a4ad28a8b6d` |
| R12-EVAL-COVERAGE-READ | `a6e7e8371fcc3b5970d6455da8b58fd449b2c28d` | `handoff-wip/eval-coverage-read-r2-body` at `f0db0e9d4e3e` | `probe/pre-eval-coverage-read-a6e7e837-local` at `2dac3929ff8c` |
| R12-TEXT-tools-stable | `c49d43d02195ae016f9a3d0675a4a64aa84bce57` | `handoff-wip/text-tools-stable-r2-body` at `ff15e21bd3f7` | `probe/pre-text-tools-stable-c49d43d0-local` at `3e7ab7daa4c5` |
| R12-GOV-selftest-seat, part 1 | `7e9b1872065ec69f87e831337e06ea628af5601c` | `handoff-body/gov-selftest-seat` at `94f3e449fb6c` | `probe/pre-gov-selftest-seat-7e9b1872-local` at `b3a47ef82d2f` |
| R12-GOV-scan-coverage, part 1 | `fedb7f04fae3213cbeea0944badaad4ff467c5d8` | `handoff-body/gov-scan-coverage` at `dfff49f1392b` | `probe/pre-gov-scan-coverage-fedb7f04-local` at `d617e12775a4` |
| R12-LEDGERED-SURVIVORS, part 1 | `f4eb135aaa7fc5b9ad8fd68ad3d7ff7a51e33da5` | `handoff-body/r12-ledgered-survivors-p1` at `fc042a18ca97` | `probe/pre-ledgered-survivors-p1-f4eb135a-local` at `e504777e0a8e` |
| R12 root cause, no plan held back | `e6300cdf374c673ca632c0e1c419d9ae78100651` | `handoff-body/rca-no-plan-held-back` at `430f81a144b0` | `probe/pre-rca-no-plan-held-back-e6300cdf-local` at `0c0039979ef0` |
| R12-OWNER-BATCH-BUILDER | `fd9bd9adc473c064d94bf005fe0c3822371d86c2` | `handoff-body/owner-batch-builder` at `0851715617bc` | `probe/pre-owner-batch-builder-fd9bd9ad-local` at `51560bef6e5a` |

- **R12-SEAM-test-barriers.** Seven barriers of the test suite recognise every spelling their finding names. The one production edit is a comment.
- **R12-SEAM-test-gates-F.** Checks and lanes that stayed green under the defect they are there for go red with it.
- **R12-EVAL-REGRET-INSTALLS-F.** The regret oracle scores the ceiling on the warmer of two zones and the floor on the colder (D0-s3-04).
- **#4896 (R12-EVAL-COVERAGE).** Audit steps that one seat could not examine get the seats their universe needs. Its own pull request closes with this one.
- **R12-GOV-selftest-policy.** One live control for each documented refusal in the policy linter, the stamp, the push, comment and approval tools, the architecture gate, the hooks and the workflow scripts.
- **R12-GOV-ledger-tools.** The comment enumerator reads past a regular expression that holds a quote, and the register's merge driver reads the file its own writer leaves (D5-s8-10, D5-s6-01, D5-s6-09).
- **R12-GOV-inherited-red.** A self-test step that is red at the head and red at the same step of main counts as main's, not the pull request's (D13-s2-01).
- **R12-GOV-merge-classes.** An owner approval follows a pull request to a new head when the pull request's own diff has not changed (policy, see Approval).
- **R12-GOV-metrics.** The process metrics read what they name, and a reading that was not taken prints `n/a` with its reason. The verdict posters refuse a `blocked` class word the wave script does not teach, and the cloud reviewer's brief orders that check.
- **R12-EVAL-COVERAGE-READ.** `round_metrics.py report` prints each dimension's coverage, with the intake sweep's cells carried into a trimmed round as decision 0018 allows.
- **R12-TEXT-tools-stable.** Comments, docstrings and instrument pages of 18 tool files state what their code does. One string changes at run time: the plan page points to the group lanes above, not below.
- **R12-GOV-selftest-seat, part 1.** Every self-test under `tools/` and `dev/` that a tool names is started by a workflow, options that changed nothing are gone, and the refusals of `ci_priority.py` and `inherited_red.py` are pinned.
- **R12-GOV-scan-coverage, part 1.** The governance scanners read the whole scope they name. A mutant driver refuses a name that matches nothing, and a killed one restores its file.
- **R12-LEDGERED-SURVIVORS, part 1.** The 51 mutation sites of the scenario, room-source and process modules that had neither a check nor a verdict are all killed by a check.
- **R12 root cause, no plan held back.** A nightly check in real Home Assistant times each finished solve to its published plan, and the root cause of the fault v11.1.1 repaired is recorded. No product change.
- **R12-OWNER-BATCH-BUILDER.** A tracked tool, `tools/audit/seat/batch_build.py`, plans, builds and checks a batch of reviewed heads where that takes no judgement.

### Resolved in the join

- `tests/closures.json` and `tests/structure_budgets.json` were joined by their merge driver. The structure rows are the joined tree's measured ones, and none is above main's.
- `tests/features_frozen_budgets.json`: the line cap is the joined script's length, 105945.
- #4896 is taken at `5c977e21`, its reviewed head with main merged in.
- `tests/entities.py`: batch C, merged meanwhile, brought new spellings that the stricter barriers refused. The barriers now know the coordinator's measured-COP, accuracy and flow-lift tokens, the draw range's two waits and the experiment's interval. No barrier lost a rule.
- `tests/features.py`: the new list of refusal texts names six more of batch C, each with the script that asserts it.
- `tools/ci/selftest_closures.json`: ten steps recorded again on Linux at 99585f95, and `mutant-driver-anchors` at a99100dc, since both joined drivers import `mutant_guard.py`.
- With v11.1.1: `tests/entities.py` keeps this batch's list of fenced steps without the two that now run after the plan is published, and `tests/cycle_lane.py` keeps both sides' replay state.
- `tools/audit/seat/instruments/review_packet.py.md`: R12-TEXT-tools-stable's paragraph on refusals, with R12-GOV-inherited-red's clause that a step red at main's latest concluded job too does not refuse.
- With batch D's first part: `tests/entities.py` takes the renamed learner function beside this batch's fuller row for `_record_accuracy`, and `tests/plants.py` both imports.
- R12-GOV-selftest-seat with R12-GOV-scan-coverage: `r10_deeplink_mutants.py` and `r10_roster_sync_mutants.py` keep the first one's exit codes and self-test and the second one's selector and restore guard. Their self-test reads the selector's exit code as a number, checks that the guard is armed before a plant and only then, and stands in for the guard, so that it still answers in a modified tree. `r10_seat_selftests_mutants.py` keeps the shared selector.
- `tools/pr/ci_predict.py` selects the class N-finally-return for a changed JavaScript file, which its enumerator reads since this batch, and `tools/audit/seat/mutant_router.py` reads the mutation table's line for a mutant that does not parse. Without either, its self-test was red on the joined tree.
- `dev/audit/config/scopes.json`: `tools/release/**` moves from seat s10 to seat s1 of D5. s10 was at its cap with batch D's first part, and s5, which held it for a while, went over with the batch builder's two files. No cap moves.
- The batch builder is taken at `3bd8e73b`: its reviewed head `fd9bd9ad` with main at v11.1.1 merged in and main's structure file. Main's claim files and register came in with it, joined by their merge drivers; batch D's first part, its seven claimed fixtures under `claims-for: 11.1.1`, is on main since and stamped there at v11.2.0; merged with main this head claims none. Main at v11.2.0 is then merged in with the drivers; the claim files, the version files and the D6 register equal main's.

## Head

9cd84063b9e1374a75d9b33ff33722224c736f11

`9cd84063b9e1374a75d9b33ff33722224c736f11` is one commit on `7c9b851d86a3c764b2b44f85272e6134d5fb1b69`: `tests/closures.json` lists the three files `tests/entities.py` reads and the one `tests/features_cycle.py` reads, applied from the Linux recordings of run 51867148245; `tests/closure.py` moves `dev/audit/config/bugclasses.json` and `dev/governance/config/policy_known_bad.json` to `INERT_EXCEPT` and drops the name the previous commit put in `INERT`; the two `inert_reads` lines for them are removed.


`7c9b851d86a3c764b2b44f85272e6134d5fb1b69` is one commit on `33c99700d5764e059b58e93a7dda4eccb2647d99`: `tests/closure.py` names `dev/governance/config/policy_known_bad.json` in `INERT`, so its recorded read selects `tests/entities.py` on that file alone.

## Mutation proof

Each item's proof is in its own body, taken at the reviewed sha. The join's own edits are listed above; `tests/entities.py` shows every changed barrier refusing its planted fault.

## Null control

Each item's null control is in its own body. For the joined tree, the suites named under Figures are green with every new check in them.

## Figures

- **At 121a35d601, this head before main's v11.2.0 and the repair of four self-tests:** `entities.py` whole, 3401 checks, 0 failed; `harness_headers.py`, all 119; `agreement.mjs`, 0 divergent and 0 refused.
- **At d731a13c80:** `features.py`, `features_plan.py`, the card and the other node suites, the nightly check in Home Assistant, the remaining suites (`golden.py` rc 0, 57 scenarios, no unclaimed drift), `structure.py` with no row differing, the comment ratchet, the class ratchet, the typing ruler, `mypy`, the policy lint and the closures' recording pass.
- **Self-tests:** 146 of 150 ran at d731a13c80; the four that failed are named under Red checks.
- **At ac80e01d5c:** the raw-git check, the shard reader's self-test and `selftest_scope.py static` (144 gated steps) pass.
- **The mutation table** at 4bdbb6b4, merged with main at 381da76e: 420 unpinned places, against 474 at its base.
- **Ordered at ac80e01d5c, not in here:** the four repaired self-tests whole, the self-test steps not yet run (`batch_build_selftest.py` among them) and `doc_claims.py`.
- No budget is raised.

## Red checks

`tests / closures` at 7c9b851d86, job 160356731855, UNDER-SCOPED: `tests/entities.py` reads `dev/audit/config/bugclasses.json`, `dev/audit/rounds/round4/D6/claims.py` and `dev/governance/config/policy_known_bad.json`, `tests/features_cycle.py` reads `custom_components/heatpump_optimizer/plan_rows.py`, none listed. This batch's own: its closures were not measured on Linux before it opened. The autofix could not apply it, since two of the files were inert. Repaired at this head; `closure.py check` over that run's recordings and `closure.py selftest` (137 pins) pass. Cheaper detector: the closures part of the batch's box run, which this batch did not get before it opened.

At 7c9b851d86:

- `tests / fast` (3.14, 2/4), job 160356731861, `gate` with it: `tests/stress.py`, `winter/tariff+cycle` (214.8x against 207.3x) and `winter/tariff+pv+cycle` (215.1x against 212.0x), 3.6 % and 1.5 % over their limits on a slow runner (reference solve 45 ms against 29 ms); the same check passed at 33c99700d5 and e29a41435b, and nothing the check measures differs between 33c99700d5 and 7c9b851d86.
- `gate`: red while that run is not green; no cause of its own.
- `tests / coverage`, job 160356731837: cancelled at the time limit, no failing line; coverage of the product is unchanged, since the diff's only product change is one comment line in `thermal_model.py`.
- `tests / coverage-ratchet`, job 160389144759: the same, unread; it failed only because the coverage job left no artifact.
- `tests / nightly-status`: main's nightly lane, not this change.

`tests / fast` 1/4 at 33c99700d5, `tests/entities.py`, 2 of 3401, and `governance / instrument-self-tests` at 33c99700d5, `tools/pr/prepr.sh --self-test`, 3 failed of 632: every one is a probe for a diff that should select nothing. This batch's own, one cause: the `inert_reads` line for `dev/governance/config/policy_known_bad.json`, added at 33c99700d5, made every file under `dev/governance` select `tests/entities.py`. The head commit names the file in `INERT`. Cheaper detector: `tests/entities.py` whole on the committed head.

`tests / nightly-status` reads main's last Nightly (run 51696732058, on `dc1c2124`), which concluded failure in `mutation-ledger-push`; this branch does not run it.

`tests / closures` at e29a41435b, INERT READS, found on a Linux box run of the closures step while GitHub's job was still running: `tests/class_ratchet.py` reads `dev/audit/rca/r12-friction-keys/posted_verdicts.py`, and `tests/entities.py` reads `dev/audit/config/bugclasses.json` and `dev/governance/config/policy_known_bad.json`, none listed. This batch's own; the three entries are added at this head with the table's own writer, `tests/closure.py selftest` 137 pins passed. Cheaper detector: `tests/closure.py check` before the handoff.

`governance / instrument-self-tests` at e29a41435b: cancelled at its time limit in step 114, no step red. `gate`: red while that run was not green.

`tests/entities.py` at d731a13c80, 3 of 3401. This batch's own stricter checks met batch D's first part: a registry fact with no planted sibling, four planted faults naming a step list that part rewrote, and its zone watch's past-interval lookup missing from the covering list. Repaired in `tests/entities.py` at this head; the lookup is listed with a count of one and R12-SIMPLIFY-P02 bounds or removes it.

Four self-test steps at d731a13c80, all this batch's own, two members meeting, repaired at this head. The beat's job rows: `selftest_wiring.wired` returns a pair since one member and `beat_jobs.darwin_instruments` still read it as a set, so the Darwin row would have run no self-test. The raw-git check, and the pre-PR self-check's null control with it: two new harness sites built a repository without `tests/throwaway_git.py`. The shard reader: the governance cost script's fixtures name the fast job and its census did not list the file.

`CodeQL` at ac80e01d5c, `code-scanning alert 88 (py/redos)`, one new high alert: a regular expression in `tools/audit/seat/selftest_wiring.py` could backtrack exponentially. This batch's own text, not main's; replaced at this head by a word-by-word read (`hands_over`). Old and new agree on 479657 cases, 179657 of them prefixes of workflow lines; hostile strings up to 1000008 characters take under 36 ms; the file's self-test passes, 50 checks, 0 failed. The detector is CodeQL itself; no cheaper one runs on the branch.

`tests / fast` 4/4 at ac80e01d5c, `tests/closure.py selftest`: the batch builder listed unmerged files with a rename-detecting `git diff --name-only`. This batch's own; `--no-renames` added. Cheaper detector: that self-test, 5 s on a branch; the batch's box lists named the test scripts only, so no box ran it.

`tests / fast` 1/4 at ac80e01d5c, `tests/entities.py`, 1 of 3401: the `roster_lib.py` self-test, which refuses a round named in a default, on the shard reader list's `tools/audit/round4/D11/governance_cost.py` entry. This batch's own, added in ac80e01d5c, after the last box run of `entities.py` (at 121a35d601). The path is a fixed record of a file in round 4's directory, so it is listed as one in `ROUND_RECORDS`. Cheaper detector: `tools/audit/seat/roster_lib.py --self-test` on the committed head. `entities.py` whole on the last head was not in the box list.

`governance / instrument-self-tests` at ac80e01d5c, the beat's job rows, 1 of 377: the planted fault `darwin_wired_filter_dropped` searched for a line that ac80e01d5c had rewritten. This batch's own; the search text is the line as it is now, and the self-test passes here, 377 checks, 0 failed. Cheaper detector: `tools/audit/seat/beat_jobs.py --self-test` on the head that rewrote the line. That job ran out of its time limit during the pre-PR self-check's step, so the steps after it did not run there.

At 51500314: `closure.py selftest` 137 pins, `roster_lib.py --self-test` 135 checks, `shards.py --self-test` 28, `selftest_wiring.py --self-test` 51, and `config_flow_steps`, `solar_alignment`, `debug_collect`, `validate`, `plan_view`, `frontend` all pass; `entities.py` whole is not in here. One self-test check is added to `selftest_wiring.py`: a path after an interpreter's own argument is not started.

`tests/harness_headers.py` at d731a13c80, one check of 119: `sysid_estimator_frontier.py` used 255.4 s of processor time against a limit of 240. Not this batch's: the same script used 169.5 s on batch D's first head, and the package it runs differs by one comment. Run alone at 121a35d601 it used 216.0 s and passed.

`tests/features.py` at 99585f95, 6485 of 6486: the new list of refusal texts did not name six that batch C had brought. This batch's own, repaired with exactly those six, each with the script that asserts it.

The self-tests of `mutant_router.py` and `ci_predict.py` at 99585f95: neither knew a line that another item of this batch prints or reads. This batch's own, repaired as named under "Resolved in the join".

`closure.py check` over the recordings made at 99585f95 named 11092 inert files opened by `tests/entities.py`. Recorded again at d731a13c80 in a fresh clone it opens 12: the large count does not reproduce.

`governance / wave-script` at 5c977e21 (#4896's reviewed head with main merged in; jobs 159232451001 and 159231376291): main's, `UNRECORDED-BARRIER: N-instrument-locator` from the class-ledger step, repaired on main by #4904. No check of this batch's diff failed in it. Cheaper detector: none in the branch; the class's barrier check runs in main's own push run.

`tests / replay`, `cycle_cost`: main's since v11.1.1 (#4922), named there with its owner, R12-CLASS-CLOSE-PRODUCT.

## Forward-carry

- #4557 stays open for one shape. The ratchet's count skips a synchronous handler for a named operational error, such as `except OSError:` with no record. The finder's detector lists 4 such sites at round 3's head: `_read_reply`, `_read_stores`, `_bootstrap` and `run_worker`. Counting them lifts the recorded 54 in `dev/audit/config/class_ratchet.json`, a raise this group was told not to make. Carry: dismissed: kept on the open issue #4557 for the orchestrator's ruling
- Not built, no text of theirs being found on origin: D3-s1-01, D3-s3-02, D3-s3-03, D3-s3-04, D3-s3-05 and D9-s3-03, which the plan of record lists for this group. Carry: dismissed: no text on origin to build from
- `tests/cycle_budgets.json`: D9-s3-07 waits for the ruling asked above. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/stress.py`: D9-s3-02 needs a ruling: about 4 minutes on the pull-request lane, or an all-scenario mode run by the nightly, which is a workflow edit. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/cycle_lane.py`: D9-s3-05 stays open; a lower retained-memory floor first needs a reading with less noise than the leak it is to see. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/mutation_table.py`: the 201 recorded rows crediting the typing ruler, and nine pinned `CONST` mutants whose value is changed but not doubled (`2000000.0e6`), need a re-measuring drive. Carry: dismissed: not dropped, its owner R12-SEAM-test-gates-F is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `tests/closure.py`: the `orphan_files` docstring says "exactly one of four places"; the check tests at least one (lead 26). Carry: dismissed: not dropped, its owner R12-TEXT-comments-tests is a round-12 group and the audit reads the round-11 roster; the orchestrator folds it into the round-12 one
- `dev/audit/rounds/round12/finder-cut/README.md`: `seats.py` prints empty box, placement, model and window columns for a seat round 11 did not have, and exits 0; the runbook now says where each comes from. Control: a seat round 11 had prints every column. Carry: dismissed: landed in the runbook the dispatch reads
- `.claude/hooks/pre-bash.sh`: `git -C "" pull` in the orchestrator's checkout is allowed, because the parser drops the empty argument and `-C` takes `pull` as its directory. Git reads `-C ""` as no change of directory, so the checkout would move. The fix changes what the hook answers, which the approved note rules out here. Carry: dismissed: the checker cannot name a round-12 group until main holds that roster; meant for R12-CLASS-CLOSE-GOV and handed to the orchestrator with this handoff
- `tools/pr/prepr.sh` and `tools/pr/app_approve.sh`: the other self-tested scripts of `tools/pr` and `tools/policy` were not swept for refusals no row reaches. Carry: dismissed: the checker cannot name a round-12 group until main holds that roster; meant for R12-CLASS-CLOSE-GOV and handed to the orchestrator with this handoff
- `tools/pr/app_comment.sh`: a refusal added to the verdict arm takes its row through the self-test's `refused` helper. Carry: dismissed: already on the round-12 roster, whose metrics group names this file as shared and lands after this one
- The 18 long comments of `tests/card.mjs` listed in the body of R12-GOV-ledger-tools (`handoff-wip/gov-ledger-tools-body` at `64e30417bb97`), for `R12-TEXT-comments-tests`, which holds #4395. Carry: dismissed: the owner is a round 12 group, and the carry audit reads the round 11 roster until main holds round 12
- The 11 long comments of the shipped card listed in the body of R12-GOV-ledger-tools (`handoff-wip/gov-ledger-tools-body` at `64e30417bb97`), for `R12-TEXT-card`. Carry: dismissed: the owner is a round 12 group, and the carry audit reads the round 11 roster until main holds round 12
- `.github/workflows/governance.yml`, the comment above `instrument-self-tests`, says "merge base" where it should say main's latest concluded job; stale since CI-4. Carry: dismissed: its outcome (a step red on both sides is main's) is right after this diff, and an edit there forces the full gate for one word.
- `tools/audit/seat/topic_grammar.py`: `handoff/fix/<topic>` refs are joined to no merged pull request, 2 live lines. The approved note does not cover that spelling. Carry: dismissed: two stale refs, no reader acts on them
- `dev/audit/rounds/round5/D13/seat-a/dora_cfr.py`: matches exclusions by exact name. Carry: dismissed: round-5 evidence, stays as written
- `tools/pr/app_comment.sh`: its new refusal rows become one `refused` line each once R12-GOV-selftest-policy lands. Carry: dismissed: the two merge cleanly and both forms pass
- `dev/programme/triage/r12-friction-status.md`: the week of `carry-shadow.jsonl` is still to be read. Carry: dismissed: #3961 stays open and names it
- `dev/programme/triage/r12-friction-status.md`: whether a reviewer seat returns early is a policy question for tvofi. Carry: dismissed: #3656 stays open and holds the reading
- `tools/audit/seat/cloud_relay.sh`: three comments state what its page said wrongly: the header ("written only after push-verdict succeeded"), the levels published before the loops, and the confirm arm making no `gh` call. Carry: dismissed: owed to R12-TEXT-comments-tooling, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/audit/classes/n_silent_zero.py`: family C1 anchors `n_` with `$`, so no key that merely starts with it is found (3 of 3 planted keys missed). The text now says so; the pattern is unchanged. Carry: dismissed: owed to R12-GOV-scan-coverage, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/audit/classes/p11_write_record.py`: the rule accepts `number_reading(...)` compared with None as an availability guard, but an unavailable state returns an object. The text now says so; the rule is unchanged. Carry: dismissed: owed to R12-CLASS-CLOSE-GOV, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `dev/audit/harnesses/r10_plan_page_mutants.py`: the mutants `phases-cut-since` and `phases-discovered` match no source line at the base either, and the harness stops at each. Carry: dismissed: owed to R12-CLASS-CLOSE-GOV, to be landed on its roster row by the orchestrator; the carry check reads the round 11 roster until main holds round 12's
- `tools/pr/ci_predict.py`: `repairs()` prints the REF PRIVACY repair line for every `instrument` red that is no STEP REPLAY, so a SELFTEST SCOPE red is told to run `ref_privacy.py --check` too. Read in the code, not changed, since this group changes no behaviour. Carry: dismissed: no behaviour change in this group, for the orchestrator to route to a tooling group's roster row
- dev/audit/config/class_ratchet.json: the `reads` field of `N-finally-return` above is for the batch that taught the script to read JavaScript. Carry: dismissed: sent to the orchestrator for the tools-and-tests batch, because the carry audit still reads the round-11 roster
- dev/audit/harnesses/r10_hotfix_train_policy_mandate_mutants.py: with no name given, 1 of its 8 mutants is not as required, at the base and at the head. Carry: dismissed: sent to R12-GOV-selftest-seat through the orchestrator, because the carry audit still reads the round-11 roster
- tools/audit/prepare_baseline.sh: no CI step runs its `--strip-self-test`. Carry: dismissed: sent to R12-GOV-selftest-seat through the orchestrator, because the carry audit still reads the round-11 roster
- An armed heat-loss experiment awaits a step in the shared process worker between a finished solve and its publication, so a card what-if may hold that plan. Read, not measured; it is written down in `dev/audit/rca/R12-no-plan-held-back.md`, class search. Carry: dismissed: an unmeasured observation is not carried

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none






