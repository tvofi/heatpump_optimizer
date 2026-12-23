# D11-s3, round 12: steps D11.M4 (perturbation) and D11.M5 (mechanise first)

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Universe: 330 mechanisms (`mechanisms.py`). M4 examined 242 and left 88 not reached. M5 examined all 330.

## Method

M4 asks of each mechanism: when its check is emptied, does its own control go red?

- **Tools.** `refusal_sites.py` lists each statement that refuses (a non-zero return or exit, a raise or throw, an append to a problem list),
  leaving out self-test code and usage errors. `refusal_live.py` makes one of them pass at a time and runs the tool's own control. An identity
  arm (a trailing comment) comes first and must be green. In rows with no such statement, whole functions are emptied instead.
- **Gate scripts.** `gate_perturb.py` applies a one-line edit of the behaviour the script asserts (`gate_edits.json`).
- **Lint classes.** `policy_lint_mutants.mjs`, and a direct edit for the two classes it does not drive (`citations`, `no-gh`).
- **M5.** `wiring.py` finds what starts each file: a machine, only a policy sentence, or neither. Docstrings, comments and files that only
  list tools do not count as a start.

Every mutant ran in `box.sh`: a fresh overlay of a throwaway clone with a read-only root, no network and no credentials. Nothing was run
against `main`, the live ruleset or a pull request.

## Findings

### D11-s3-01 (medium, hygiene, I1): 477 of 1067 refusals have no live control

With one refusing statement at a time made to pass, the tool's own CI-run control still exits 0 for 477 of the 1067 refusals driven in 135 tools under tools/, and 109 of those tools have at least one such refusal. A self-test asserts the accepted cases and a few refusals; nothing compares the refusals a tool contains with those its self-test drives, so a refusal added without an arm, or later broken, stays invisible. Most of the uncovered ones guard an unreadable input or a failed command; others are the rule itself, such as merge_pr.sh:519 (the merge stops when the pull request's head is not the reviewed one) and 10 of the 13 setting rules in ci_priority.py.

Perturbation: In tools/audit/seat/ci_priority.py's _self_test add an arm asserting that check_setting([]) raises SettingError, then rerun with --only tools/audit/seat/ci_priority.py: 10 -> 9.

The count holds every refusal alike, and an unreadable-input guard matters less than a rule. In a random sample of 30 survivors read by hand,
28 were real refusals, one was a fixture's and one a failed `mktemp`. The fifteen tools with the most:

| tool | without a live control | driven |
|---|---|---|
| `tools/pr/push.sh` | 18 | 26 |
| `tools/audit/seat/roster_sync.py` | 17 | 23 |
| `tools/audit/seat/ledger.py` | 16 | 28 |
| `tools/audit/seat/plan_audit.py` | 15 | 55 |
| `tools/audit/seat/review_packet.py` | 15 | 35 |
| `tools/audit/seat/agy_cloud_dispatch.py` | 15 | 21 |
| `tools/policy/figure_lint.mjs` | 14 | 25 |
| `tools/audit/seat/roster_queue.py` | 13 | 24 |
| `tools/audit/seat/body_push.sh` | 13 | 14 |
| `tools/audit/seat/cloud_dispatch.py` | 12 | 57 |
| `tools/policy/agreement.mjs` | 11 | 13 |
| `tools/audit/seat/ci_priority.py` | 10 | 13 |
| `tools/audit/seat/proof_watch.py` | 10 | 22 |
| `tools/audit/seat/handoff_push.sh` | 10 | 12 |
| `tools/audit/seat/review_carry.py` | 9 | 10 |

### D11-s3-02 (medium, bug, I3): five controls nobody runs, unseen by the wiring check

selftest_wiring.py reports 174 of 174 self-tests wired while five control files under tools/ are started by no workflow and no other file, among them the only one of 12 controls driven that goes red when remerge_main.sh stops failing on a refused push. selftest_wiring.py finds a self-test by the text `--self-test` in the file. remerge_main_selftest.py is a control in a file of its own and never contains it, and neither do three r10 mutation proofs and the kill-hook drive, so the rule neither lists nor refuses them.

- With the push-failure exit of `remerge_main.sh` made 0, 11 CI-run self-tests that name the script stay green, and
  `remerge_main_selftest.py` goes red (`results_gates.json`, the `remerge_main.sh via ...` rows).
- `stale_plants.py`: in the four `r10_*` proof scripts whose self-test a workflow runs, 0 of 195 plants are stale. In the three no workflow
  runs, 20 of 276 are.

Perturbation: Add the line `python3 -I tools/audit/seat/remerge_main_selftest.py` to the wiring step's run block in .github/workflows/governance.yml: 5 -> 4.

### D11-s3-03 (medium, bug, I1): the self-test step wrapper can stop stopping

With `-e` dropped from the untraced branch of tools/ci/selftest_step.sh, the shell of every step of the instrument-self-tests job, all four CI-run controls that read the file exit 0, while a step whose first command fails then exits 0. The job sets the wrapper as its shell, so the wrapper alone decides whether a failed command fails the step. selftest_scope.py drives the traced branch over a failing script and never the untraced one, which every run with SELFTEST_TRACE empty takes. 105 of the job's steps run more than one command and depend on it.

Perturbation: Add to selftest_scope.py's self_test a check that the wrapper, with SELFTEST_TRACE unset, exits non-zero on a script `false; true` (step_errexit.py --with-arm): 4 -> 2.

## Ranked changes

Costs are estimates, not measurements.

| change | finding | standard it moves | cost |
|---|---|---|---|
| Check the untraced wrapper branch | 03 | a detector has a live control (D11's severity table) | about 5 lines, under 1 s per run |
| Run `remerge_main_selftest.py`; list controls by file name too; delete the stale proofs | 02 | the same | about 10 lines, about 5 s per run |
| Diff-scoped emptying of refusals under `tools/` | 01 | the same, for new code only | one new CI step; its seconds are the changed tool's self-test times the refusals changed |

## Non-findings

- Each of the 44 gate scripts driven goes red when the behaviour it asserts is broken by a one-line edit. (44 of 44; golden.py (56 to 57 scenarios changed), entities.py (three new FAIL lines) and stress.py (five) cannot be green in this container and are read by what the edit adds)
- Every policy_lint check class turns the acceptance red when it is emptied. (19 of 19 classes)
- In the rows whose refusals are computed values, emptying a whole function reddens their own self-test for most functions; those left green are named and were not triaged. (161 of 193 functions; the 32 that stay green are in results_functions.json)
- M5: 245 mechanism files, of which 208 are started by a workflow, hook, beat job, gate runner or another tool, 2 only by policy text and 35 by neither. Judged one by one from their headers and callers: (a) alert_list_mutants.sh, selftest_scope_mutants.sh, round_metrics_selftest.py and always-fails.sh are in fact run by a workflow or by their parent, which the census misses; (b) five are D11-s3-02; (c) r10_ledger, r10_mandate_guard, r10_roster_ops and r10_stamp_round are one-shot mutation proofs whose self-test a workflow runs; (d) a1_dispatch_arms.sh, ancestry_calls.sh, autofix_statuses.sh, ci_predict_replay.sh, codeql-triage-poll.sh, r9_rc_bus_fetchhead.sh, replay_draws.py, row_position.py, run_twins.py, verify_eight.py, probe_bridge.py, figure_census.mjs and agy_capacity_sample.py answer one question once, so they are one-shots and need no start; (e) agy_cloud_admin_merge.py, closeout.py, finder_overlap.py, flow_metrics.py, session_yield.py, hooks_setup.py, nightly_ha_local.sh and ci-watch.sh start on a person's or orchestrator's decision, which no trigger in the tree expresses; (f) gantt_drift.py, ci_supersede.sh and wt_sync.sh have the shape of a beat job and beatd.jobs.json starts none of them. Whether a host outside the tree does is not visible from here, so (f) is not claimed as a finding. (208 wired, 2 seat-run, 35 undirected; 4 of those 37 are census misses)
- M5: all 66 workflow jobs are started by an event or by a workflow that is, and all 19 lint classes by the policy-docs job. (20 of 20 workflows; 85 of 85 rows)
- tests/debug_collect.py names the format hpo-replay/1 but compares the document with the constant it was built from, so a changed constant passes; the script is live on other edits. (exit 0 on the changed constant, 1 on an emptied price-entity list)
- The self-test failures first seen in app_push.sh, mutant_run.py, merge_train.py, cloud_relay.sh and bus.sh were the harness's own: process 1 of the box reaped no orphan, and newer instruments were overlaid on the baseline. With both corrected every one is green. (0 of 5 red)
- dependabot_contract.mjs is live under policy_lint.mjs: four of its five refusals redden it when emptied; the empty changed-path list does not. (4 of 5)

## Mechanisms perturbed by hand-written edits

Exit code unmodified, then under each edit. `golden.py`, `entities.py`, `stress.py` and `policy_lint_envmatrix.mjs` cannot be green in this
container (other BLAS build, the box, a baseline that is HEAD itself, no network) and are read by the failures an edit adds.

| mechanism | unmodified | edited |
|---|---|---|
| `lint-class citations and no-gh` | 0 | 1, 1 |
| `remerge_main.sh via remerge_main_selftest.py` | 0 | 1, 1 |
| `remerge_main.sh via tools/audit/seat/bus.sh` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/ci_pause.py` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/ci_rerun.py` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/merge_train.py` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/pr_args.sh` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/tmp_paths.py` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/toolchain.py` | 0 | 0 |
| `remerge_main.sh via tools/audit/seat/train.sh` | 0 | 0 |
| `remerge_main.sh via tools/policy/policy_lint.mjs` | 0 | 0 |
| `remerge_main.sh via tools/pr/app_approve.sh` | 0 | 0 |
| `remerge_main.sh via tools/pr/app_push.sh` | 0 | 0 |
| `tests/arch_score.py` | 0 | 1 |
| `tests/arch_score_head.py` | 0 | 1 |
| `tests/assistant.py` | 0 | 1 |
| `tests/backtest.py` | 0 | 0, 1 |
| `tests/block_duty.py` | 0 | 1 |
| `tests/boost_drift_replay.py` | 0 | 0, 1 |
| `tests/boost_duration.py` | 0 | 1 |
| `tests/card.mjs` | 0 | 1 |
| `tests/card_drift.mjs` | 0 | 1 |
| `tests/class_ratchet.py` | 0 | 1 |
| `tests/config_flow_steps.py` | 0 | 1 |
| `tests/cycle_lane.py` | 0 | 1, 0 |
| `tests/debug_collect.py` | 0 | 0, 1 |
| `tests/deployment_shape.py` | 0 | 1 |
| `tests/doc_claims.py` | 0 | 1 |
| `tests/edge.py` | 0 | 0, 1 |
| `tests/entities.py` | 1 | 3 more FAIL lines |
| `tests/env_drift.py` | 0 | 1 |
| `tests/features.py` | 0 | 1 |
| `tests/features_actuation.py` | 0 | 0, 1 |
| `tests/features_cycle.py` | 0 | 1 |
| `tests/features_dhw.py` | 0 | 1 |
| `tests/features_inputs.py` | 0 | 1 |
| `tests/features_model.py` | 0 | 1 |
| `tests/features_plan.py` | 0 | 1 |
| `tests/features_surface.py` | 0 | 1 |
| `tests/finite_boundary.py` | 0 | 1 |
| `tests/frontend.py` | 0 | 1 |
| `tests/golden.py` | 1 | 57 of 57 scenarios changed, against 56 of 57 |
| `tests/guard_pins.py` | 0 | 1 |
| `tests/ha_contract.py` | 0 | 1 |
| `tests/harness_headers.py` | 0 | 1 |
| `tests/layout.py` | 0 | 1 |
| `tests/manual_plan.py` | 0 | 1 |
| `tests/md_tables.mjs` | 0 | 1 |
| `tests/open_meteo.py` | 0 | 1 |
| `tests/optimality.py` | 0 | 1, 1 |
| `tests/plan_view.py` | 0 | 0, 0, 1 |
| `tests/solar_alignment.py` | 0 | 1 |
| `tests/stress.py` | 1 | 5 more FAIL lines |
| `tests/structure.py` | 0 | 1 |
| `tests/typing_ruler.py` | 0 | 1 |
| `tests/validate.py` | 0 | 0, 1 |
| `tests/wood_advisor.py` | 0 | 1 |
| `tools/ci/alert_list_mutants.sh` | 0 | 1 |
| `tools/ci/selftest_step.sh` | 0 | 0, 1 |
| `tools/ci/selftest_step.sh via selftest_scope.py` | 0 | 0, 1, 1 |
| `tools/ci/selftest_step.sh via selftest_scope_mutants.sh` | 0 | 0, 1, 1 |
| `tools/ci/selftest_step.sh via selftest_wiring.py` | 0 | 0, 0, 0 |
| `tools/ci/selftest_step.sh via shards.py` | 0 | 0, 0, 0 |
| `tools/policy/dependabot_contract.mjs via policy_lint.mjs` | 0 | 1, 1, 0, 1, 1 |
| `tools/policy/figure_census.mjs` | 0 | 2, 2, 1, 0, 0 |
| `tools/policy/policy_lint_envmatrix.mjs` | 1 | 2 more failing rows |
| `tools/pr/preflight.sh via tests/entities.py` | 1 | 1 and 2 more FAIL lines naming preflight.sh |

## Unfinished

- D11.M4: 66 workflow jobs: a job runs only on the hosted runners, and an edited workflow would have to be pushed to be driven. 22 files: tools/policy/agy_hook_bridge.py, tools/policy/brief_lint.mjs, tools/policy/counts.mjs, tools/pr/prepr.sh, tools/ci/nightly_gate.py, tools/audit/seat/a1_dispatch_arms.sh, tools/audit/seat/ancestry_calls.sh, tools/audit/seat/autofix_statuses.sh, tools/audit/seat/ci_predict_replay.sh, tools/audit/seat/ci_rerun.py, tools/audit/seat/codeql-triage-poll.sh, tools/audit/seat/gh_read.py, tools/audit/seat/nightly_ha_local.sh, tools/audit/seat/plan_phases.py, tools/audit/seat/r9_rc_bus_fetchhead.sh, tools/audit/seat/row_position.py, tools/audit/seat/unread.py, tools/audit/seat/verify_eight.py, tools/audit/seat/wt_sync.sh, .claude/hooks/always-fails.sh, .claude/hooks/pre-edit.sh, .claude/hooks/session-start.sh. All 163 redispatched files are examined; of C327, the other 23 `step ... $?` call sites of prepr.sh are left: its self-test did not end within 900 s here.
- D11.M4: Refusal sites beyond the first 10, evenly spaced, in tools whose control ran longer than 60 s here: roster_edit.py 10 of 101; app_approve.sh 10 of 46; app_push.sh 10 of 26; merge_train.py 10 of 158; bus.sh 9 of 67; cloud_relay.sh 8 of 51; replan.py 10 of 60; beatd.py 10 of 23; pr_args.sh 4 of 19; owner_only.py 10 of 12; corpus_mirror.py 10 of 12. A site there that is not in results_tools.json was not driven.

The full M1 inventory, the standards scorecard and the conformance table belong to M1 to M3, which this seat does not own.

## Exposure

No GitHub record, issue, pull request, register, plan or earlier round's report was read. The steps did not need the API. Read beside the contracts: the baseline tree's tools, tests and workflows, whose comments cite finding ids of earlier rounds, and the class names in dev/audit/config/bugclasses.json with the definitions of nine instrument classes, which name earlier findings. The task itself hands over ids of the round before (C1 to C328) and names D11-s3-04's seam rule.
