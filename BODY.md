A check that did nothing, or lost its verdict, is not green. Seven commits, in the order of the plan's note; each stands on the ones before it, so the branch can be cut after any of them.

| part | what it does | issues |
|---|---|---|
| 1 | deletes six seat programs nothing starts | #5357 #5423 #5441 #5442 #5463 #5482 |
| 2 | one table in `tests/entities.py` names what each required job must run; a pipe without `pipefail` is refused in every workflow; the nightly record needs the gate's decision; one approver program stands for four inline copies; a red mutation baseline fails the pull request's lane | #5339 #5340 #5352 #5394 #5464 #5794 |
| 3 | `tools/ci/selftest_step.sh` refuses a self-test that exits 0 without a count of checks, or with a last line that counts a failure; the self-test steps of every other workflow run in it too (`arch-score.yml` alone does not: it starts the base commit's copy); `selftest_wiring.py` reads `tests/` and refuses a seat tool with no control | #4623 #5336 #5481 #5793 |
| 4 | a refusal's test asks for the refusal's words | #5361 #5362 #5386 #5424 #5795 |
| 5 | `tools/ci/entry_exits.py`: one table drives each policy and plan refusal through the program's own command line | #5359 #5360 |
| 6 | `tools/ci/refusal_sites.py`: a refusal the diff wrote is emptied, and the tool's self-test must then go red; the older untested ones, and the 53 tools that hold refusals with no self-test a workflow starts, are a list that may only fall | #5353 #5354 #5355 #5356 #5363 |
| 7 | checks that read what they claim to read, and the group's carries on test instruments | #4560 #4633 #4639 #5085 #5216 #5419 #5509 |

Closes #5085, closes #5216, closes #5336, closes #5339, closes #5340, closes #5352, closes #5353, closes #5354, closes #5355, closes #5356, closes #5357, closes #5359, closes #5360, closes #5361, closes #5362, closes #5363, closes #5386, closes #5394, closes #5419, closes #5423, closes #5424, closes #5441, closes #5442, closes #5463, closes #5464, closes #5481, closes #5482, closes #5509, closes #5793, closes #5794, closes #5795

**Left open, by name.** #4560, #4623, #4633 and #4639 are met here, but no group lists them under `fixes`, so the contract takes no closing word for them: they are closed by hand after the merge. #5497: `app_push.sh --recarry` already grades the merged tree before it publishes; the causes of the eight red heads were not established, so nothing is built on a guess. #4731 and #4737: the roll-ups stay open for #4625, which group R13-POLICY-standin holds; their other members are closed on main or here.

**Carries met here**, of the 44 of this group: the generality of `family_splits`, the copied defrost flag, how to test `tests/throwaway_git.py`, zones saved by the form run through the coordinator, the three named refusals of the setup form, `unsettled_caps`, the trace cuts of the debug bundle, the service double of #3800 with its two review notes, the dropped `-e`, the uncovered line in the setup outcomes, swap case E, and the claim-merge mutants. An equal-length `LINE_REVERT` was measured at the head: `mutant_run.py` draws it. The ones not met stand under Forward-carry, each with its reason.

**Code-owned paths** (tvofi): `.github/workflows/governance.yml`, `.github/workflows/kernel-points.yml`, `.github/workflows/merge-main.yml`, `.github/workflows/nightly.yml`, `.github/workflows/tests.yml`; `dev/governance/roles/fix-review.md` (the reviewer's duty for an INCONCLUSIVE mutation lane goes, since that lane is now red); `tools/ci/` (`codescan_wait.py`, `entry_exits.py`, `nightly_gate.py`, `prelude.py`, `refusal_sites.py`, `ruleset_cutover.py`, `selftest_scope.py`, `selftest_step.sh`, `shards.py`, `untested_refusals.json`); `tools/audit/fold_ledger.py`; `tools/site/day_chart.mjs`; `tests/closure.py`; `tests/harness.py`.

**What changes for a pull request.** (1) A mutation lane whose baseline is red is red, where it was green and INCONCLUSIVE. (2) A diff that writes or edits a refusal under `tools/` needs a self-test arm that goes red without it; `python3 -I tools/ci/refusal_sites.py check --base origin/main` says so before the push. (3) A new self-test prints a count of checks, and its last line is its own summary.

The two branches of small repairs (`handoff-wip/r13-repairs-joined`, `handoff-wip/r13-hotfix-freq-split`) are not redone. They and this branch both add to `tests/features_actuation.py`, `tests/guard_pins.py` and `tests/closures.json`, in different lines; whichever lands second keeps both.

No product file changes.

## Head

`387f073caf9c9e6bc56fbd9117f550cf445e0aee`, over main 33fe6194ce6a. The full gate (MODE: FULL, 45 script runs) was rc 0 at `0dc2f72d68`; what moved after it is in `tests/entities.py`, `tests/config_flow_steps.py`, `tests/harness_headers.py`, comments of `tests/mutation_table.py`, five tools, their steps and the two tables, and each of those scripts was run again.

## Mutation proof

The finders' own harnesses at the base and at the head. Four needed a word changed to read the head at all: a pinned commit (`s1/controls.py`, `s3/train_mandate.py`), a dropped argument (`s3/mutation_green.py`), and the step run through its wrapper as CI runs it (`s3/tally.py`).

| harness (branches `handoff-wip/finder-r13-D11-s*`) | what it counts | base | head | its null control at the head |
|---|---|---|---|---|
| `s3/tally.py` | self-test steps green when their program does nothing | 41 of 146 | 0 of 149 | every step passes unedited |
| `s3/mutation_green.py` | red baselines the pull request's lane passes | 4 of 4 | 0 of 4 | a green baseline goes on to its mutants |
| `s3/train_mandate.py` | refusals of `policy_gate` that can go with its self-test green | 3 of 5 | 0 of 5 | unedited, rc 0; a live mandate is admitted |
| `s1/verdicts.py --with-controls` (the three tools with a control of their own) | verdict lines removable with the control green | 3 of 3 | 0 of 3 | a green input is accepted |
| `s6/hook_verdicts.py`; it reads exit statuses and the rows now ask for words, so at the head its five mutations were run through the rows themselves | `--hooks` verdicts no control holds | 4 of 5 | 0 of 5 | unedited, all eight rows hold |
| `s6/rot_absent.py`; at the head its pattern finds no row, the loops read `refused <words>` now, so the fixtures were deleted by hand and the loops run | prepr refusal rows green with the fixture gone | 19 of 19 | 0 of 20 | all 20 pass with the fixtures there |
| `s7/nightly_fail_open.py` | lanes recorded as proven by a gate that crashed | 6 | 0 | a gate that decided records its lanes |

The other two verdict lines of #5352 (`coverage_ratchet.py`, `cycle_lane.py`) are driven by `tests/entities.py`, which goes red with either emptied.

The seven self-test steps outside the instrument job, driven with `python3` and `node` replaced by programs that print nothing: 7 green before, 0 after, and green with the real programs.

Each new check is red on its own defect: a program that prints `3 checks, 1 failed` and exits 0 is refused, in a step, behind a pipe and detached; the wrapper with the tally dropped, with the pipe's status dropped, with `-e` dropped and with an empty tally accepted (4 of 4); the approver with each of seven planted faults (7 of 7, the finder's five among them); `agy_compact_done.sh` with three of its refusals emptied (3 of 3); the five verdict lines of #5352, each emptied (5 of 5); the two swapped cuts of `debugger._trace_cuts` (2 of 2); `dev/audit/harnesses/claim_merge_mutants.py`, which reached no mutant on main, kills 21 of 21.

## Null control

`refusal_sites.py check --base origin/main` on this branch: every touched refusal is held by its tool's self-test, one lies in a tool with no workflow self-test (`nightly_gate.py`, whose arm is in `tests/entities.py`), and the list does not rise. Each part's own tree passes `selftest_scope.py static` and `selftest_wiring.py --check`. Every row of `entry_exits.py` names the words it expects; a row with a green command first runs it on the unedited copy, where it must exit 0. No file under `custom_components/` moves, so no house, zone, tank, valve mode or hot-water case can.

## Figures

`991`: `python3 -I tools/ci/refusal_sites.py list | grep -c "^untested"`

## Architecture score

Architecture score: dS +0.0000 NULL

## CI seconds

CPU seconds on one four-core Linux box, base and head side by side, beside other runs, so a few seconds either way are noise.

| step | base | head | when it runs |
|---|---|---|---|
| `selftest_wiring.py --check` | 45.4 | 17.5 | a diff in its inputs |
| `merge_train.py --self-test` | 41.3 | 42.4 | a diff in its inputs |
| `tests/typing_ruler.py` | 22.6 | 25.5 | with its script |
| harness calls in `tests/harness_headers.py` | 0 | 2.3 | with its script |
| small controls (wrapper, host probe, two shims, approver) | 0 | 2.5 | a diff in their inputs |
| `refusal_sites.py` self-test and a diff with no touched refusal | 0 | 1 | a diff under `tools/` |
| `entry_exits.py` | 0 | 16.1 | a diff in what its rows read, never for product code alone |
| `brief_lint.mjs`, `policy_lint_mutants.mjs`, `review_packet.py`, `prelude.py`, `agy_compact_done.sh` | 443 | 429 | as before |

The pull request's lane falls by about 18 s where the entry rows are not selected and by about 2 s where they are. Two costs come on top: a touched refusal costs one run of its tool's self-test, and one more for the unedited tool (this branch: ten refusals in five tools, 1 min 23 s of CPU); and main's record job grades the audit scopes in 28 s. The nightly gains about 3.6 minutes, of which 209 s are `setup_outcomes.py --self-test`, which no lane started.

## Red checks

none

## Forward-carry

- The refusals no self-test misses are `tools/ci/untested_refusals.json`, by file and function. 125 of them lie in tools whose self-test takes minutes and were never driven: they stand on the list as untested, not as proven so. `refusal_sites.py measure <path>` drives one tool and drops what it holds. Carry: dismissed: the list is the record, and it may only fall
- The 53 tools on the list's `no_control` hold 233 refusals. Some are driven from `tests/`; the list does not say which. Carry: dismissed: the list is the record, and it may only fall
- `tests/cycle_lane.py --self-check` is red on main in its `payload2x` arm (D11-s1-01), so no step starts it; `selftest_wiring.py` names it as owed. Carry: R13-MEASURES-HONEST
- One function from settings to a solve's inputs, used by the coordinator and by the test houses: a change of product code in the solve record, outside a group on checks. Carry: R13-SEAM-SOLVE-RECORD
- No test lives a plan on a day colder than forecast: it needs a plan that reserves for it, which main does not have. Carry: R13-SEAM-OBJECTIVE
- The matrix over every combination of install, and its zone-group rows: a population run with an independent plant, not a check's repair. Carry: R13-NZONE-ACTUATION
- The cycle lane's scenario measures the house it names: the written commit raises `tests/cycle_budgets.json`, which needs the owner's word, so it is not landed here. Carry: R13-MEASURES-HONEST
- The cycle lane's floor for retained memory passes a doubled leak: a lower floor needs a reading with less noise than the leak, which nobody has measured. Carry: R13-MEASURES-HONEST
- The 19 places of #3800's class that note a write as done without checking that it arrived are product code. Carry: R13-SEAM-WRITE-DOOR
- D3-s3-04 and D3-s3-05 of round 12. Carry: dismissed: their text is in no record, so there is nothing to build
- The 17 unjudged leads of the round-12 judge (`118d903a`): none was reproduced here. Carry: #4731
- Whether a lost setting passes the read proof in `tests/setup_outcomes.py`, writes against the plan, `letgo_calls`, an arm with one feature off, and `--allow-known-d2-red`: read, not built; the script belongs to the group that wrote it. Carry: #4731
- `tests/nightly_ha.py` counts a traceback inside its own dump: a proposal the round decides first. Carry: R13-OWNER-PROPOSAL-TRIAGE
- The 21 late-review carries: only their titles are on origin, and a title is no finding. Whoever holds that file files the texts. Carry: #4731

## Friction

none

## Approval

Pending: `dev/governance/roles/fix-review.md` loses the reviewer's duty for an INCONCLUSIVE mutation lane, which part 2 makes red. The owner's approving review on the pull request is the approval; none has been given yet.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
