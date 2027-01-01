# D11-s7, round 13: .github and tools/pr, tools/ci under perturbation (M4) and mechanise first (M5)

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Five findings, 11 non-findings.

## Method

- M4, tools. `mechanisms.py` lists 612 refusal sites. Each was neutralised in a private copy of the tree and the tool's own control run. prepr.sh's self-test takes over an hour here, so it ran by section; a marked run first recorded which sites each section executes.
- M4, jobs. Each of 74 jobs was emptied in a private copy and the checks that read workflows run over it: the workflow checks of tests/entities.py (`ent_slice.py --taint`), policy_lint.mjs, selftest_scope.py, stamp.py, selftest_absorb.py, the agreement lane, field_coverage.mjs; then the whole of tests/entities.py with the remainder emptied together. Fourteen more checks stayed green with all 74 jobs emptied and were dropped.
- M4, steps. `step_fail.py` runs each step's text with stubbed commands and fails one command at a time.
- M5. `handops.py` lists the lines that hand work to a person and the text repeated across workflow steps; each line was judged, each repeat had a line deleted from one copy.

## Findings

### D11-s7-01 (medium, bug, I3): A crashed nightly gate ends green, runs no lane, and the next night calls the sha proven

When `nightly_gate.py decide` crashes, the nightly-gate job concludes success with no outputs, all 6 lanes skip, nightly-gate-record writes the sha as proven, and the next night at that sha skips all 6 as unchanged although every one's inputs moved.

The `decide` step pipes the program into `tee` under GitHub's default `bash -e` (no pipefail), so the program's exit status is lost; each lane's `if:` then compares an empty output with 'true'. nightly-gate-record reads 'success' and 'skipped' alone, so it records the sha with no lane run; `decide` answers `unchanged` for every lane when sha and HA version equal the record's. The program's header promises the opposite: 'Fails open to running, never to skipping'. tests/nightly_status.py reports the lanes MISSING after the first night; the second night's notice names the old runs, which it accepts. nightly-gate-record's own `record | tee` and tests.yml closure-scope's `git diff | git hash-object` lose a failure the same way.

- Measured: 6 lanes, `python3 dev/audit/rounds/round13/D11/s7/nightly_fail_open.py`
- Metric: lanes with moved inputs that did not run the night decide crashed and that the next night at the same sha skips as unchanged
- Perturbation: `set -o pipefail` in front of the decide step's text (--pipefail) -> 0
- Null control: `python3 dev/audit/rounds/round13/D11/s7/nightly_fail_open.py --nofault` -> 0 (no fault: the gate runs all 6 lanes and records them)
- Property: A step whose program decides or records what runs goes red when that program fails; no failure of it reads as a decision.
- Seams: diff the `swallowed` rows of `python3 dev/audit/rounds/round13/D11/s7/step_fail.py --out A` and `python3 dev/audit/rounds/round13/D11/s7/step_fail.py --pipefail --out B`: a row only in A is a failure lost in a pipeline
- Fix scope: pipefail on the three steps; `new_record` or the record step refuses a night on which no lane ran and the gate printed no decision

### D11-s7-02 (medium, hygiene, I1): 237 of 612 refusals in tools/pr and tools/ci can be deleted with their own control green

Of the 612 refusal sites in tools/pr and tools/ci, 237 can be neutralised one at a time and the tool's own self-test still exits 0.

The self-tests drive the decisions and leave the refusals around them: unreadable input, a refused call, a read-back that differs. Most free sites: tools/pr/prepr.sh 78 of 142; tools/pr/app_approve.sh 22 of 58; tools/ci/ruleset_cutover.py 19 of 40; tools/pr/push.sh 18 of 26; tools/ci/ha_typing_bump.py 13 of 31; tools/pr/app_push.sh 10 of 69; tools/pr/figure_block.py 8 of 12. Among them app_approve.sh's fail-closed CODEOWNERS read (line 755), its file-list read (757) and 'the review POST was refused' (822), ruleset_cutover.py's refused PUTs and readbacks in --disable, --enable and --rollback (313, 432, 435, 461, 467), and every exit code of push.sh's main path. In prepr.sh, 22 of 26 `step "name" $?` statuses can be replaced by 0, policy_lint, machinery ratchet, pinned graders and pr-body among them, so the script would report a red step as passed (the seam of D11-s3-04, which C89 names). With all 159 free sites outside prepr.sh deleted at once, seven outside checks and the whole of tests/entities.py add one red, over one tool (merge_main_bot.py).

- Measured: 237 sites, `python3 dev/audit/rounds/round13/D11/s7/mutate.py --out R.tsv, and for prepr.sh python3 dev/audit/rounds/round13/D11/s7/prepr_sections.py --out P.tsv`
- Metric: refusal sites whose deletion leaves the tool's own control at exit 0 (survived, or executed by no row)
- Perturbation: each refusal replaced by a pass-through (python `pass`, shell `exit|return N` -> 0, `die` -> `:`, a prepr step's status -> 0) is the measurement. The number follows the rows: with approve_held_runs.sh's control emptied (--control true --only tools/pr/approve_held_runs.sh) its free sites go from 0 to 11 -> 0 -> 11 for that tool
- Null control: `python3 dev/audit/rounds/round13/D11/s7/mutate.py --out N.tsv --null; python3 dev/audit/rounds/round13/D11/s7/prepr_sections.py --null` -> 0 (unedited copies: every control exits 0)
- Property: Every refusal of a tool that pushes, approves, merges or grades has a self-test row that goes red when the refusal is deleted.
- Seams: python3 dev/audit/rounds/round13/D11/s7/mechanisms.py --sites, each site judged by mutate.py (prepr.sh: prepr_sections.py)
- Fix scope: rows for the free sites that guard a write (app_approve.sh, ruleset_cutover.py, push.sh) first; the rest as the files are touched

### D11-s7-03 (medium, hygiene, I3): 16 of 74 workflow jobs, 6 of them required checks, can be emptied with every check green

Replacing every command of a workflow job by `true` leaves every repository check that reads the workflows green for 16 of 74 jobs, 6 of which the gate requires (arch-score.yml:arch-score, hassfest.yml:hassfest, tests.yml:browser, tests.yml:briefs, tests.yml:typing, validate.yml:validate-hacs).

tests/entities.py, policy_lint.mjs, field_coverage.mjs, the agreement lane and the self-tests pin 58 jobs by their text. The rest hold no pin, and `gate` reads a job's conclusion: an emptied job concludes success. What stands between such an edit and main is the code owner's reading of the diff.

- Measured: 16 jobs, `python3 dev/audit/rounds/round13/D11/s7/jobs_empty.py --uses --out J.tsv --control <each detector named in REPORT.md>`
- Metric: workflow jobs whose emptied text leaves every detector's exit status as on the unedited tree
- Perturbation: the job's run steps (and the action steps that are the check) become `true`, which is the measurement. A pin moves it: tests.yml:typing with the control `grep -q 'tests/typing_ruler.py --mypy' .github/workflows/tests.yml` is noticed -> 1 -> 0 for that job
- Null control: `python3 dev/audit/rounds/round13/D11/s7/jobs_empty.py --null --out N.tsv` -> 0 (the unedited tree: every detector green (the entity slice against its recorded known rows))
- Property: A required job whose check command is removed turns some check red on the pull request that removes it.
- Seams: python3 dev/audit/rounds/round13/D11/s7/mechanisms.py --jobs, each through jobs_empty.py; the required ones are tools/ci/gate.py REQUIRED
- Fix scope: one table in tests/entities.py: each REQUIRED job and the command its text must run

### D11-s7-04 (low, hygiene, I5): The record job's summary says a refusal fails the job; the job ends green

On a window with an undispositioned merge the record job's run summary says 'REFUSED fails this job (D11-04)' while the job concludes success.

Card C5 (tvofi 2026-11-05) made the disposition step `continue-on-error: true`. The summary line, the comment above the step ('No `continue-on-error`') and the list of steps that can redden the job were left. One entities.py check pins the step green and another pins the sentence that says it is red.

- Measured: 1 count, `python3 dev/audit/rounds/round13/D11/s7/record_summary.py`
- Metric: 1 when the summary the job writes says a refusal fails the job and the job's conclusion on a refusal is success
- Perturbation: drop the step's continue-on-error (--no-coe) -> 0
- Null control: `python3 dev/audit/rounds/round13/D11/s7/record_summary.py --no-coe` -> 0 (the job is then red, as the summary says)
- Property: What a job tells its reader about its own conclusion is what its conclusion is.
- Seams: grep -nE 'fails this job|redden|continue-on-error' .github/workflows/governance.yml
- Fix scope: reword the summary, the two comments and the quoted citation to the ruling

### D11-s7-05 (medium, hygiene, N-duplicated-rule): The held-run approver is kept as four inline workflow copies no check compares or drives

Five one-token faults planted in each of the four inline copies of the held-run approver leave the checks over those workflows green in 20 of 20 cells; the tool that does the same operation catches all 4 of the faults that apply to it.

tests.yml's closures-, claims- and mutation-autofix jobs carry the same 65-line run of text and merge-main.yml a variant; tools/pr/approve_held_runs.sh, with a 42-check self-test, is called by no workflow. tests/entities.py asserts only the step order and the approved_head output. More widely, 11 of the 19 runs of six or more lines held in two or more workflow steps can lose a line in one copy with every check green, five of them lists of the files a job restores from the base.

- Measured: 20 cells, `python3 dev/audit/rounds/round13/D11/s7/copy_drift.py`
- Metric: (copy, fault) cells where a one-token fault in the inline step leaves every check over that workflow green
- Perturbation: the five faults; the same faults in tools/pr/approve_held_runs.sh are the control arm (4 of 4 noticed). One shared script with that self-test moves the inline count -> 20
- Null control: `python3 dev/audit/rounds/round13/D11/s7/copy_drift.py` -> 0 (its four `null (unedited)` rows and the tool's: green, 0 noticed)
- Property: An operation more than one workflow step performs is one tested program they call, or a check holds the copies equal.
- Seams: python3 dev/audit/rounds/round13/D11/s7/handops.py --copy, each group judged by copy_groups.py
- Fix scope: mechanisation proposal: one script under tools/pr the four steps call from the base checkout, its faults in the self-test; removes about 250 workflow lines, costs no time per merge. The restore lists: one file both read

## Refusal sites per tool

| tool | held | free |
|---|---|---|
| tools/ci/alert_list.py | 6 | 4 |
| tools/ci/alert_list_mutants.sh | 0 | 3 |
| tools/ci/codescan_wait.py | 7 | 4 |
| tools/ci/gate.py | 16 | 4 |
| tools/ci/ghapi.py | 1 | 4 |
| tools/ci/ha_typing_bump.py | 18 | 13 |
| tools/ci/nightly_gate.py | 1 | 0 |
| tools/ci/prelude.py | 8 | 6 |
| tools/ci/ruleset_cutover.py | 21 | 19 |
| tools/ci/selftest_scope.py | 22 | 4 |
| tools/ci/selftest_scope_mutants.sh | 0 | 2 |
| tools/ci/shards.py | 2 | 3 |
| tools/ci/sweep.py | 9 | 3 |
| tools/pr/app_approve.sh | 36 | 22 |
| tools/pr/app_comment.sh | 25 | 1 |
| tools/pr/app_mint.sh | 2 | 5 |
| tools/pr/app_push.sh | 59 | 10 |
| tools/pr/approve_held_runs.sh | 11 | 0 |
| tools/pr/cancel_superseded.py | 2 | 2 |
| tools/pr/ci_predict.py | 10 | 5 |
| tools/pr/codeql_scope.py | 5 | 2 |
| tools/pr/dependabot_merge.py | 4 | 2 |
| tools/pr/depgraph.py | 2 | 3 |
| tools/pr/figure_block.py | 4 | 8 |
| tools/pr/gh_comment.py | 1 | 2 |
| tools/pr/head_note.py | 1 | 2 |
| tools/pr/hunks.py | 0 | 1 |
| tools/pr/lang_subsets.py | 0 | 2 |
| tools/pr/local_alerts.py | 0 | 1 |
| tools/pr/merge_main_bot.py | 1 | 4 |
| tools/pr/outside.py | 26 | 0 |
| tools/pr/prepr.sh | 64 | 78 |
| tools/pr/prepr_receipt.py | 3 | 0 |
| tools/pr/push.sh | 8 | 18 |

## Jobs that can be emptied unnoticed

arch-score.yml:arch-score, dependabot-automerge.yml:arm, dependency-graph.yml:check, dependency-graph.yml:submit, ha-beta.yml:nightly-ha-beta, ha-typing-bump.yml:check, hassfest.yml:hassfest, kernel-points.yml:kernel-points, nightly.yml:nightly-gate, nightly.yml:nightly-gate-record, tests.yml:browser, tests.yml:briefs, tests.yml:typing, tests.yml:setup-outcomes, tests.yml:lane-proofs, validate.yml:validate-hacs

## Non-findings

- Every control of controls.tsv is alive: unedited, each exits 0: 34 controls, 0 red (`python3 dev/audit/rounds/round13/D11/s7/mutate.py --null --out N.tsv`)
- The other refusals are held by their tool's own self-test: 375 of 612 sites killed (`python3 dev/audit/rounds/round13/D11/s7/mutate.py --out R.tsv`)
- outside.py, approve_held_runs.sh and prepr_receipt.py hold every refusal: 26 of 26, 11 of 11, 3 of 3 sites killed (`the same`)
- 58 of 74 workflow jobs cannot be emptied unnoticed: 58 noticed (`python3 dev/audit/rounds/round13/D11/s7/jobs_empty.py`)
- No other step loses the failure of a check it runs: the rest of the swallowed invocations are reads, caches, summaries and best-effort writes whose failure the step handles: 384 steps: 218 invocations red, 66 swallowed, 3 of them finding 01's; 174 in steps already red when their commands print nothing (`python3 dev/audit/rounds/round13/D11/s7/step_fail.py --out S.tsv`)
- The harness kernel-points pipes into tee returns no verdict; the workflow says it is a measurement, never required: no REQUIRED row names it (`python3 dev/audit/rounds/round13/D11/s7/step_fail.py --only kernel-points.yml`)
- 8 of 19 repeated runs of workflow text are held: losing a line in one copy turns a check red: 8 noticed, 11 not (finding 05) (`python3 dev/audit/rounds/round13/D11/s7/copy_groups.py --out G.tsv`)
- The 97 lines that name a hand operation leave no other mechanisation due: 9 are kept by hand for a stated reason (cost of the run, or a judgement), 18 are fail-closed fallbacks, 69 name no open operation, 1 is stale: 97 judged; rows and reasons in m5_judged.tsv (`python3 dev/audit/rounds/round13/D11/s7/m5_judge.py`)
- tests.yml's comment that check-wave-script.mjs runs by hand only is stale; the operation is mechanised in governance.yml's wave-script job: wave_script_in_ci=1 (`python3 dev/audit/rounds/round13/D11/s7/m5_judge.py`)
- The inventory's tools with no self-test of their own are driven by tests/entities.py or prepr.sh: ha_typing_bump.py, nightly_gate.py, app_mint.sh, lang_subsets.py: 4 controls, 0 red (`python3 dev/audit/rounds/round13/D11/s7/mutate.py --null`)
- app_push.sh's two rows that count live processes ('leaves none of prepr's tree alive') are red on the unedited tool on this box in some runs, so no kill here rests on them; whether they fail on a hosted runner was not tested: self-test 2 failed in 2 of 4 unedited runs; every other row green (`bash dev/audit/rounds/round13/D11/s7/app_push_control.sh`)

## Coverage

M4: 686 of 686. M5: 116 of 116. 612 tool sites (mutate.py; prepr.sh by section in prepr_sections.py, its 26 `step` status sites included, 22 of them free) and 74 jobs (jobs_empty.py, step_fail.py). C1 to C3 and C6 to C22 lie in cells of seats s3, s4 and s6, so they are not_reached here. C89 and C91 mix cells: this seat's part is done in full (every pr-tool and ci-tool row, every prepr.sh `step` site, every app_approve.sh and app_push.sh site); the seat instruments, policy and plan tools they name are other seats'. A whole prepr.sh self-test takes over an hour here, so it ran by section, each green unedited.

Known open D11-s3-01 and D11-s3-03 concern files outside these cells and were not met.

## Exposure

Workflow files, tool sources, their comments and tests/entities.py, which quote earlier findings' ids and rulings. git log of .github/workflows/governance.yml (three commits). No GitHub API call, no earlier round's register or report opened.

## Harnesses

- dev/audit/rounds/round13/D11/s7/copy_drift.py
- dev/audit/rounds/round13/D11/s7/copy_groups.py
- dev/audit/rounds/round13/D11/s7/ent_slice.py
- dev/audit/rounds/round13/D11/s7/handops.py
- dev/audit/rounds/round13/D11/s7/jobs_empty.py
- dev/audit/rounds/round13/D11/s7/m5_judge.py
- dev/audit/rounds/round13/D11/s7/mechanisms.py
- dev/audit/rounds/round13/D11/s7/mutate.py
- dev/audit/rounds/round13/D11/s7/nightly_fail_open.py
- dev/audit/rounds/round13/D11/s7/prepr_sections.py
- dev/audit/rounds/round13/D11/s7/record_summary.py
- dev/audit/rounds/round13/D11/s7/show_step.py
- dev/audit/rounds/round13/D11/s7/step_fail.py
- dev/audit/rounds/round13/D11/s7/survivors_outside.py

## Leads

- tests/entities.py 'and is accepted when it does': the scoped-path check is red on the unedited baseline on this box (1 of 3527); not traced: box or tree

## Token rows

published (token_ledger.py publish-cloud, exit 0)
