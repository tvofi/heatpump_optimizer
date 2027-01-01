# D11-s3, audit round 13: perturbation (M4) and mechanise first (M5)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`.

## Method

inventory.py lists the mechanisms (programs of tools/, hooks, gate scripts, workflow jobs) and the refusal statements of each program. Every refusal was emptied on disk in a private clone and the program's own self-test run on it; what that missed was put to every other CI self-test step that reads the program. Programs with no self-test were emptied whole, and so was each workflow job, against the controls whose measured read set holds the file. sandbox.sh ran each case with no network, no credential and a read-only host, since an emptied guard of a push or merge tool must reach nothing. operations.py lists what the policy tells a seat to do by hand, for M5.

A run the box ended (memory, time) is no verdict and was taken again. Each run ends at its first new failing line.

## Findings

### D11-s3-01 (medium): The 'tests / briefs' job lints none of the five live wave rosters

`node tools/policy/brief_lint.mjs`, the command of the job step 'Lint every wave roster's citations', reports on 0 of the 5 rosters under dev/programme/rosters/ (1180 groups), and exits 0 when one of them names a group that does not exist in `after:`.

main() builds its no-argument list with workflowFiles(ROSTER_FILE_RE), which reads .claude/workflows; the rosters live in ROSTERS_DIR (dev/programme/rosters). rosterIssues() was taught the new directory, main() was not. roster_edit.py --push lints the one roster it writes, by name, so a roster that reaches main another way is read by no gate. Named on the command line, the five hold 26 errors at the baseline.

Measured: `python3 dev/audit/rounds/round13/D11/s3/roster_lint.py` gives 0 rosters linted of 5. Perturbation: roster_lint.py --perturb: main()'s default list also reads ROSTERS_DIR; observed: linted 5, clean_default_rc 1, planted_default_rc 1. Null control: 1 (the same planted file, named on the command line, is refused: rc 1).

Fix: main()'s default list reads ROSTERS_DIR as rosterIssues() does; the 26 standing errors are repaired or their rosters archived first; an acceptance that the default run names every roster file

### D11-s3-02 (medium): Three of policy_gate's five refusals can go without the merge train's self-test noticing

Of the 5 refusal statements in merge_train.py:Train.policy_gate, 3 can be emptied with `merge_train.py --self-test` still at exit 0, and with 2 of those emptied the function returns for a policy head whose cited mandate has expired, or could not be read.

No self-test arm drives an owner approval that cites a mandate by its comment link (which budget_raise_gate.approval() counts as the owner's own) while the mandate is not in force, nor a read that raises. Lines 3698, 3713 and 3718 are never executed. At the baseline the gate itself refuses both cases; what is missing is the control, and an emptied refusal there returns None, the value that means no policy file changed.

Measured: `$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/train_mandate.py` gives 3 refusals of 5. Perturbation: add one self-test arm in which the owner approval links an expired mandate; observed: lines 3702 and 3708, which have an arm, give self-test rc 1; lines 3713 and 3718 emptied deliver ADMITTED. Null control: 0 (the unedited copy is green and admits a live mandate; emptying line 3702 or 3708 turns the self-test red).

Fix: three self-test arms: reviews unread, a linked mandate expired, a mandate read that raises

### D11-s3-03 (medium): 41 of 146 CI self-test steps stay green when the program they test does nothing

With every program a step starts replaced by a file that exits 0 and prints nothing, 41 of the 146 gated steps of governance.yml's instrument-self-tests job still exit 0; each of them reads only the exit status.

The other 105 steps pipe the self-test into tee and grep its tally (`N checks, 0 failed`), and all 105 go red. The 41 have no such line, so an early return, a main() no longer called or an emptied file passes as a test. Among them: the merge launcher, app_push.sh, app_approve.sh, app_comment.sh, prepr.sh, stamp.py, bus.sh and policy_lint_mutants.mjs. Resembles known open D11-s3-03, which is policy_lint --hooks; these are other seams.

Measured: `$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/tally.py --clones DIR` gives 41 steps of 146. Perturbation: give one of the steps the `| tee FILE; grep -Eq '<tally>' FILE` form its neighbours have; observed: all 105 steps that read a tally are red under the same replacement. Null control: 0 (blind steps among the 105 that grep a tally).

Fix: one shared step wrapper (tools/ci/selftest_step.sh already wraps each step) that refuses a self-test with no tally line, in place of 41 greps

### D11-s3-04 (medium): At least 945 refusals of the governance programs can be emptied with every control green

Of 2965 refusal statements (a nonzero exit or return, a raise, a die, an appended error) driven one at a time in the programs that have a self-test, 945 in 142 programs can be emptied without that self-test or any other CI self-test step that reads the program by name changing its verdict; 761 of them are never executed by their own self-test.

The self-tests drive the answers a tool gives and seldom the reads that fail: an unread API page, a missing tool, an unresolvable ref. A further 308 survivors are held open until each is run alone at a step that saw its program's group. Among the unpinned: app_approve.sh's check that the posted review reads back as APPROVED at the head (line 827), ruleset_cutover.py's check that the ruleset did not change before the PUT (282, 423), content_guard.py's five unread-object refusals. Many are environment arms (no mktemp, no repository root) whose loss costs little, which is why this is one finding and not one per tool.

Measured: `$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/unpinned.py` gives 945 refusals of 2965. Perturbation: add a self-test arm that drives one listed refusal (one printed by unpinned.py --list); observed: 1701 refusals that do have a control turned it red under the same edit. Null control: 1 (the same controls over a comment-only edit: red only for always-fails.sh, which is built to fail).

Fix: not one arm per refusal: land perturb.py's probe as a check that a diff adding or editing a refusal reaches it in the program's self-test, and drive first the arms on the merge, approve and push path

### D11-s3-05 (medium): 9 workflow jobs can be emptied with every control that reads their file green

With each `run:` step of the job replaced by `true`, the jobs dependabot-automerge.yml:arm, dependency-graph.yml:check, dependency-graph.yml:submit, governance.yml:wave-script, ha-typing-bump.yml:check, hassfest.yml:hassfest, kernel-points.yml:kernel-points, nightly.yml:nightly-gate, nightly.yml:nightly-gate-record change the verdict of no self-test step, gate script or lint whose measured read set holds their workflow file.

tests/entities.py states the shape of most jobs by name and misses these. An emptied job ends green, and the CI gate reads a green job as judged. CODEOWNERS puts workflows under the owner's review, the one reader left.

Measured: `$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/jobs_entities.py --clones DIR --arm empty` gives 9 jobs of 54 decided. Perturbation: state in tests/entities.py that the job's step runs its program; observed: 44 jobs of the same universe are noticed under the same edit. Null control: 43 (jobs of the same universe whose emptied form is noticed).

Fix: one table in tests/entities.py, job to the program its step must run, over every job of .github/workflows

### D11-s3-06 (low): The mutation lane of a pull request is green when it evaluated no mutant

For each of 4 red baselines (a failing check, a timeout with and without a green recording, both) mutation_table.py:baseline_refusal prints MUTATION TABLE INCONCLUSIVE and exits 0 at the scope the pull-request job passes; nothing but fix-review.md's instruction to read the lane's log tells it from a pass.

The exit is deliberate (#1120): a failing check is red on `fast` too. A timeout is not, as the function's own text says (RCA-1565), so there nothing on the pull request is red. mutation-pins still asks for a kill of each added site, which bounds the cost. The obligation is mechanical and recurring, so D11.M5's rule makes it an instrument's: the lane can end neutral or state the word in its summary, in one line of the job.

Measured: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/mutation_green.py` gives 4 red baselines of 4. Perturbation: --scope full, or a timeout returning 1; observed: 0. Null control: None (a green baseline returns None and the lane goes on to its mutants).

Fix: the timeout arm returns 1, or the job writes the INCONCLUSIVE line to its summary and fails its own step; the reading duty then leaves fix-review.md

### D11-s3-07 (low): fixer.md's size of a group, about 400 production lines, is passed by 42 of 100 merges and read by no check

Of the newest 100 merges of main that touch production, 42 move more than 400 product lines as machinery_ratchet.py counts them (median 226.5, largest 7195), and a planted 401-line merge is refused by nothing.

The limit stands in prose only; cloud_dispatch.py splits carries by five and batch_build.py caps a batch at other numbers. machinery_ratchet.py:diff_stats already computes the quantity for every merge, so reporting it on the pull request costs no new reader. A merge that carries several groups counts as one here, so the share is an upper bound of the groups past the limit.

Measured: `python3 dev/audit/rounds/round13/D11/s3/group_size.py --window 100` gives 42 merges of 100. Perturbation: group_size.py --plant: one 401-line production merge added beside the 100; observed: 43. Null control: 0 (no merge passes an unreachable limit).

Fix: machinery_ratchet.py prints the size in its pull-request report, or the sentence states what the programme does

## Non-findings

- known open D11-s3-03 still reproduces: policy_lint --hooks accepts pre-edit.sh replaced by `exit 0`: hooks_neutered_rc=0 (`python3 dev/audit/rounds/round13/D11/s3/known_open.py`)
- known open D11-s3-01 does not reproduce: a version heading added to RELEASE_NOTES.md by MultiEdit is refused: pre_edit_MultiEdit_rc=2 (`python3 dev/audit/rounds/round13/D11/s3/known_open.py`)
- each program with a self-test is green over a comment-only edit, always-fails.sh apart, which is built to fail: 199 green, 1 red (`$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/perturb.py --clones DIR --null`)
- refusals that do have a control: emptied, they turn it red: 1701 red (`$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/summary.py sites`)
- every self-test step that reads a tally notices a program that does nothing: 105 of 105 red (`$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/tally.py --clones DIR`)
- workflow jobs whose emptied form a control notices: 45 of 54 decided (`$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/jobs_entities.py --clones DIR --arm empty`)
- a homeassistant import added to optimizer.py is refused by tests/entities.py (the HA boundary of architecture.md), so fixer.md 17 is held by a check: 1 refusal: architecture.md's HA boundary names exactly the module-level importers (`$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/plants.py --clone DIR --arm optimizer`)
- no gate script run here left a rewritten file of dev/audit/rounds/round4/D6/ in its clone: claims.py writes back equal bytes at the baseline: 0 files (`git status --porcelain after tests/entities.py, harness_headers.py and doc_claims.py`)

## Coverage

- D11.M4: 299 of 347 (`$HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s3/inventory.py`). inventory.py prints the mechanisms from the tree; --sites their refusals. 2965 refusals emptied one at a time (results_sites.jsonl), programs without a self-test emptied whole (results_orphans.jsonl, results_jobs_entities.jsonl), every workflow job emptied (results_jobs_entities.jsonl, results_jobs.jsonl). known open D11-s3-03 met and still there; D11-s3-01 no longer reproduces.
- D11.M5: 146 of 146 (`python3 dev/audit/rounds/round13/D11/s3/operations.py`). 146 recurring operations of CLAUDE.md, the rules, the role contracts and the steward skill: 109 held by a named instrument, 27 judgement, 10 a script could check; the two with a number are findings 06 and 07, the other candidates are in REPORT.md with the reason none was costed in.

Helper boxes ran cells of tools/pr/prepr.sh with this harness; take_rows.py takes a row only where cell, source line and exit status agree with this tree. One of their rows was run again here (prepr.sh:97:25, red both times).

Jobs set never to run (`if: false`) were read only all together: tests/entities.py notices some, doc_claims.py and harness_headers.py none. tools/ci/gate.py fails a required job that was skipped, so that arm was not split by job.

Gate scripts with no self-test, emptied whole and not noticed by tests/entities.py: tests/arch_score.py, tests/card_browser.mjs.

## Programs no control notices when all their refusals are gone

- tools/audit/operation_runner.py
- tools/audit/prepare_baseline.sh
- tools/audit/prose_counts_census.py
- tools/audit/seat/a1_dispatch_arms.sh
- tools/audit/seat/ancestry_calls.sh
- tools/audit/seat/autofix_statuses.sh
- tools/audit/seat/beat_jobs_selftest.py
- tools/audit/seat/nightly_ha_local.sh
- tools/audit/seat/outside_intake_selftest.py
- tools/audit/seat/r10_bash_kill_hook_drive.py
- tools/audit/seat/r9_rc_bus_fetchhead.sh
- tools/audit/seat/remerge_main.sh
- tools/audit/seat/round_metrics_selftest.py
- tools/audit/seat/scorecard_selftest.py
- tools/audit/seat/toolchain_selftest.py
- tools/audit/seat/verify_eight.py
- tools/ci/nightly_gate.py
- tools/merge/d6_register.py
- tools/policy/check-wave-script.mjs
- tools/policy/policy_lint_envmatrix.mjs

## M5: what a script could check and none does

- dev/governance/rules/ci-autofix.md:81 | A pin stales the body's ## Red checks mutation line; the reviewer re-checks it. | candidate | stale body line after a bot pin
- dev/governance/rules/comment-readback.md:66-67 | read those back by fetching them and comparing, and say in the pull request that you did | candidate | read-back of a review body has no wrapper
- dev/governance/rules/delivery-status-tracking.md:16 | Every PR the programme has opened ... is read from the pull-request list | candidate | the list is read to a bounded window, never checked complete
- dev/governance/rules/ratchet-budgets.md:65-66 | check corpus_tokens and every roles cap stayed flat in the same diff | candidate | flat corpus beside a lowered floor
- dev/governance/roles/fix-review.md:67-68 | read the lane's log" (GREEN mutation may have evaluated nothing) | candidate | a green mutation lane that evaluated nothing
- dev/governance/roles/fixer.md:3-4 | at most five findings, at most about 400 production lines | candidate | size of a group
- dev/governance/roles/fixer.md:9-10 | Rotate to a fresh context ... by ~150 k tokens | candidate | context rotation by token count
- dev/governance/roles/root-cause.md:67-68 | shows its refusal count on the last 20 healthy heads (a shadow run) | candidate | shadow run on 20 healthy heads
- dev/governance/roles/standing.md:7-10 | wait in a run_in_background shell loop that touches your alive file ... every 25 s | candidate | the alive-file wait loop is typed by each seat
- dev/governance/roles/standing.md:40 | once your context passes about 150k tokens or you have run 4 h | candidate | context rotation by token count

Findings 06 and 07 carry a number. The others recur too seldom, or need a reader of a session's own context, for an instrument at the cost D11.M5 sets.

## Unfinished

- D11.M4: not reached: each needs tests/entities.py (25 to 39 minutes a run here, 1.8 GB, three at a time; seven at once were killed for memory and taken again) or prepr.sh (about an hour a run), and the lead closed the seat before they ended. The commands are in results/todo.txt and results/todo2.txt. Items: audit-tool tools/audit/repo_root.mjs; audit-tool tools/audit/repo_root.sh; gate-script tests/card_drift.mjs; gate-script tests/coverage_ratchet.py; gate-script tests/delivery_status.py; gate-script tests/derive_closures.sh; gate-script tests/doc_claims.py; gate-script tests/env_drift.py; gate-script tests/features.py; gate-script tests/finite_boundary.py; gate-script tests/gate_lock.py; gate-script tests/ha_contract.py; gate-script tests/harness.py; gate-script tests/harness_headers.py; gate-script tests/issue996_count.py; gate-script tests/mutation_table.py; gate-script tests/nightly_ha.py; gate-script tests/nightly_status.py; gate-script tests/plan_view.py; gate-script tests/replay.py; gate-script tests/run.sh; gate-script tests/stress.py; gate-script tests/structure.py; gate-script tests/typing_ruler.py; policy-tool tools/policy/brief_lint.mjs; pr-tool tools/pr/hunks.py; pr-tool tools/pr/lang_subsets.py; pr-tool tools/pr/preflight.sh; pr-tool tools/pr/prepr.sh; workflow-job tests.yml:briefs; workflow-job tests.yml:browser; workflow-job tests.yml:ci-ratchet; workflow-job tests.yml:claims-autofix; workflow-job tests.yml:closure-scope; workflow-job tests.yml:closures; workflow-job tests.yml:closures-autofix; workflow-job tests.yml:coverage-ratchet; workflow-job tests.yml:graders-head-copy; workflow-job tests.yml:lane-proofs; workflow-job tests.yml:mutation; workflow-job tests.yml:mutation-autofix; workflow-job tests.yml:mutation-pins; workflow-job tests.yml:nightly-ha; workflow-job tests.yml:nightly-status; workflow-job tests.yml:replay; workflow-job tests.yml:setup-outcomes; workflow-job tests.yml:typing; workflow-job validate.yml:validate-hacs
- D11.M4: 308 surviving refusals whose program's group changed the verdict of another self-test step are not yet run there one by one (unpinned.py, open)

## Exposure

the repository's git history (first-parent merges, for finding 07); no GitHub record, issue or pull-request text was read. Three helper agents located and quoted tree text; eight helper boxes ran cells of tools/pr/prepr.sh with this seat's harness (rows marked box: helper).
