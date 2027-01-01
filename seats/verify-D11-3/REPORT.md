# verify-D11-3: the D11 verifier's votes, round 13

Tree 9b111749abb5, Linux x86_64, 4 cores. 6 verify, 5 weaken, 0 refute, 0 unresolved.
Every number is a count or an exit status; the box ran at load1 5 to 38 and thread_factor is 1.0 throughout, so none rests on a timing.
Harnesses lie beside this file, each with its run line in the header.

## D11-s6-01: verify, medium

- number: 8 exits held by no control (11 under the finder's own-control metric)
- metric: entry exits of a tools/policy program where my own violating input goes from refused to rc 0 after a one-line text edit while the program's --self-test (brief_lint: its no-argument run) still exits 0
- method: drive.py in 11 shards and again with NEUTER=0; union_controls.sh entry without entities.py, then entities.py whole over that tree (s6_entities.sh); v2_policy.py 'exit' with other violating inputs
- reproduced (V1): 11 silent entry exits; 0 with NEUTER=0
- independent (V2): 8 of 8
- attacks: Wrong control: entities.py whole over the eight removed together prints the null tree's red rows and no other (both trees exit 1 on two rows that need a GitHub remote the clone lacks); policy_lint, its mutants lane, ci_predict, check-wave and prepr's rows add no red over the eight exits removed together. Null: clean arms exit 0 (my first agreement arm ran without --only and was red on a clean clone; re-run with --only discovery it is clean 0, base 1, edited 0). Consequence: the eight differ. rules_sync, fragments_sync, field_coverage, agreement and brief_lint exits are the only thing that turns a refusal red on a pull request. agreement_py.py's carries a red in CI only from its restore check, which has its own step, and friction_issues.mjs runs on the weekly branch. Nothing is broken today: each exit refuses as shipped; what is missing is a control that would notice a one-line slip. The dimension scale puts a detector with no live control at medium, and for the five merge gates that is the verdict itself.
- reachable (V3): yes: a developer's pull request and CI, not Home Assistant; no stub involved
- class: I1
- seam rule: yes: site_mutants.py list gives 518 sites, 49 of them `:exit:`, and the eight are among them; it lists sites, and the run arm (not re-run here) says which are free

## D11-s6-02: weaken, low

- number: 16 refusal lines silent under the tool's own control, 15 under every control driven
- metric: refusal lines where an input breaking only that rule is refused as shipped and accepted after the line is removed, the tool's own control staying at rc 0
- method: drive.py and NEUTER=0; union_controls.sh rule plus entities.py whole; v2_policy.py 'rule' with my own inputs for all 16
- reproduced (V1): 16 silent rule refusals; 0 with NEUTER=0
- independent (V2): 16 of 16
- attacks: The number stands. Wrong control: prepr catches the paths-file line (one FAIL row), as the finding says; entities.py whole over the rules tree prints the null tree's red rows and no other. Severity: medium is for a detector with no live control, and each of these seven tools has one that fires; what is missing is a fixture for a sibling rule. Each of the 16 refuses correctly today, and the edit that would lose it is a deletion in a reviewed file. The replan.py lines guard a planning instrument, not a merge. Low, hygiene. D11-s6-05 is the fixture half of the policy_lint.mjs:1490 row; D11-s7-02 is the same mechanism in tools/pr and tools/ci.
- reachable (V3): yes, for a seat or CI running the tool; no Home Assistant path
- class: I1
- seam rule: yes: the sweep enumerates every refusal site of the tools in its table (518), which is the phenomenon; the 16 are a driven subset

## D11-s6-03: verify, medium

- number: 4 of 5 verdicts unheld
- metric: hook verdict words whose exemption from cmdHooks' final `bad` filter changes no fixture status, acceptance, mutants or field_coverage result while this repository's settings plus one such hook then pass
- method: hook_verdicts.py and WIRED=1; v2_hooks_rot.py part 03, which edits the filter line instead of the five push lines and adds policy_lint_mutants.mjs as a control
- reproduced (V1): 4 unheld; 0 with WIRED=1
- independent (V2): 4 of 5
- attacks: A different one-line mutation gives the same four; MATCHER BLIND is held in both (the bash-under-edit-matcher fixture changes status and field_coverage's hooks arm goes red). The twelve fixture statuses are unmoved for the other four. Consequence: a hook that is missing or fails its own self-test is the case --hooks exists to refuse, and its fixtures pass for another reason, so the rows say a control exists where none does. Medium on the dimension's scale. D11-s6-04 is the same fixture loop seen from the absent-file side.
- reachable (V3): yes: prepr.sh and a seat's --hooks run over the real .claude/settings.json
- class: I1
- seam rule: no: rot_absent.py lists the 23 loop rows, not which refusal each fixture is refused for; hook_verdicts.py is the enumerating run

## D11-s6-04: verify, low

- number: 19 of 19 rows vacuous
- metric: rows of prepr.sh's two refusal loops that still print ok when every fixture name in the loop is replaced by one that does not exist
- method: rot_absent.py and GUARD=1; v2_hooks_rot.py part 04 runs prepr.sh's own loop text under its own `st`
- reproduced (V1): 19 vacuous; 0 with GUARD=1
- independent (V2): 19 of 19
- attacks: Null: with the real names 19 ok, 0 fail; with absent names 19 ok, 0 fail. The four passing hook rows do go red in the finder's run. Consequence: only a fixture that is renamed or deleted goes unnoticed, and the files are all present today, so low is right.
- reachable (V3): yes: prepr.sh --self-test, run by seats and CI
- class: I1
- seam rule: yes for this script's refusal loops (23 rows enumerated, 19 refusals)

## D11-s6-05: verify, low

- number: 1 dead defect line of 5
- metric: defect lines of policy-rot/citations.md that draw no refusal; beside it, controls that go red when the metric-literal refusal is made dead code
- method: rot_lines.py and METRIC=coordinator_attrs; v2_hooks_rot.py part 05 lints every fixture under tools/policy/fixtures and removes the refusal
- reproduced (V1): 1 dead line; 0 with a live metric; tally 98 to 99
- independent (V2): 0 of 3 controls notice the refusal's removal
- attacks: `has no fixture` needs a footnote: 1 of 60 fixture files does draw the refusal (raise/recorded/f2b98c1df.md, line 35), but it is a recorded pull-request body the acceptance never lints as policy text. With the refusal dead, acceptance, mutants lane and field_coverage self-test all exit 0, so the claim holds in substance. The refusal works on a live metric (v2_policy.py, rule policy_metric: base 1). Low.
- reachable (V3): yes: the acceptance runs on every policy pull request
- class: I5 for the stale line, I1 for the count that misses it
- seam rule: partly: it enumerates this one fixture's lines, not the other rot fixtures' defect lines

## D11-s6-06: verify, low

- number: 6 of 6 mistyped values exit 0
- metric: mistyped --only values, of six, that exit 0, for agreement.mjs and for field_coverage.mjs
- method: vacuous_args.py and GUARD=1; v2_hooks_rot.py part 06
- reproduced (V1): 1 vacuous of 21 rows; 0 with GUARD=1
- independent (V2): 6 of 6 (field_coverage.mjs 0 of 6)
- attacks: field_coverage.mjs refuses all six with rc 2, so the sibling shows the intended behaviour. No tracked caller passes --only to agreement.mjs; its usage line is the only mention. CI runs both arms, so only a seat running one arm by hand is misled. Low.
- reachable (V3): by hand only; no CI path
- class: N-silent-zero
- seam rule: yes: 21 selector rows over the policy and plan tools

## D11-s7-01: weaken, low

- number: 5 lane outputs skipped on two nights, 5 of 5 run on the third
- metric: lane outputs (of the five the gate writes) false on each of three simulated nights after decide is killed on the first, all inputs having moved
- method: nightly_fail_open.py, --pipefail and --nofault; v2_workflows.py nightly runs the two steps' own text under `bash -e` over three nights and two kinds of fault
- reproduced (V1): 6 unproven lanes; 0 with --pipefail; 0 with --nofault
- independent (V2): 0 of 5 run on nights 1 and 2, 5 of 5 on night 3
- attacks: The mechanism is real: killed by signal 9, decide leaves the job green with 0 lanes run, a record is written, and the next night at the same sha reads UNCHANGED. Three limits lower it. (1) The next night is wrong only if main has not moved and decide does not crash again: on night 3, with a later sha, every lane runs, because each lane keeps the sha of its own last green run. (2) The obvious standing fault, a broken tests/closures.json, does not crash decide: all lanes run on night 1, so the fail-open promise holds there. (3) tests/nightly_status.py calls the lanes MISSING after night 1. What a developer meets is a nightly verdict late until the next push to main, after a transient crash nobody has recorded here. The finder counts 6 lanes (matrix arms of nightly-ha apart), I count the 5 outputs.
- reachable (V3): yes, in GitHub Actions, and only after a transient crash of decide; not Home Assistant
- class: I3
- seam rule: yes: re-run in full (529 rows each way), swallowed failures fall from 68 to 63 with --pipefail, and the steps that differ are the three the finding names: nightly-gate, nightly-gate-record and closure-scope. Two rows need matching by step, since the recorded commands carry random temp paths

## D11-s7-02: weaken, low

- number: 236 of 612 (the finder says 237): 159 of 470 outside prepr.sh, 77 of 142 in it
- metric: refusals of ruleset_cutover.py (`raise Refuse`) and push.sh (`exit N`) whose one-line removal leaves --self-test at rc 0; beside it, whether app_approve.sh's guarded reads still refuse with their own die gone
- method: mutate.py over all 470 sites outside prepr.sh; for prepr.sh all 78 free sites removed at once and each self-test section run (v2_prepr_union.py, v2_prepr_single.py), in place of the finder's hours of bisection; v2_refusals.py with my own text patterns and the consequence block
- reproduced (V1): 470 of 470 rows outside prepr.sh agree, 159 free (one row, sweep.py:585, read survived once under load and killed in 3 of 3 repeats, as recorded); prepr.sh 77 of the 78; the perturbation moves as stated: approve_held_runs.sh goes from 0 to 11 free with its control emptied
- independent (V2): ruleset_cutover.py 15 of 34, push.sh 15 of 17; 1 of 2 app_approve.sh reads admits when its refusal is removed
- attacks: One site is not free: prepr.sh line 2128 (the 'merged structure' step status) alone turns the self-test section at line 4771 red (null green), which the finder's row misses, so 21 of 26 step statuses are free, not 22. The count is of lines, not of holes. Of the two fail-closed reads the finding puts first, app_approve.sh's CODEOWNERS read (755) is backed by a second refusal: with its die gone and the read failing, the matcher still refuses. (782, the second refusal, is itself held by the self-test.) Its file-list read (757) is not: with that die gone and the read failing, the block ADMITS, so that one line does stand alone between a failed read and an approval, and deserves the first row. As shipped both refuse. Nothing is open today, and losing a line takes a reviewed edit of a code-owned file. The finder's own stop rule calls it hygiene. Same mechanism as D11-s6-02.
- reachable (V3): yes, for a seat or bot that approves or pushes; no Home Assistant path
- class: I1
- seam rule: yes: mechanisms.py --sites prints 612 sites, the denominator claimed

## D11-s7-03: weaken, low

- number: 5 of 6 required jobs unnoticed
- metric: required jobs, of the six named, whose check step alone becomes `true` with every detector of the tree at the unedited tree's status
- method: jobs_empty.py --uses over the six; v2_workflows.py union (43 detectors), v2_jobs_each.py per job, v2_archscore_pin.py, s7_entities.py jobs
- reproduced (V1): 6 of 6 unnoticed by its 15 default detectors; the pin perturbation turns tests.yml:typing to noticed; the other ten (not required) not re-run
- independent (V2): 5 of 6 (arch-score noticed: 3 red checks, null 0)
- attacks: The list is one too long: tests/arch_score.py runs arch-score.yml's score step as a program. With that step `true` three of its checks go red, with the job emptied it raises, and closure.select puts the script in the scoped gate for exactly that diff (CI's arch-instrument job runs it). The other five stand: entities.py whole exits 0 with all six check steps replaced, and policy_lint, field_coverage, doc_claims, agreement_py --run and the tools/ci, tools/pr and tools/audit/seat self-tests that read workflows add nothing. Two false alarms of my own, settled: dropping the whole step list, or the check step's `if:`, turns prelude.py (and sweep.py) red, but keeping the `if:` and replacing only the command turns neither. ci_ratchet.py and lane_skip.py exit 2 without arguments on the clean tree too, so they say nothing here. Severity: the workflow files are code-owned, so an emptied job reaches main only through the owner's review, which the finding says itself; that makes it a missing second control, not an open path. Low, hygiene.
- reachable (V3): yes, in CI, for an edit to a code-owned workflow
- class: I3
- seam rule: yes: mechanisms.py --jobs prints 74 jobs; the detector list behind it left out tests/arch_score.py

## D11-s7-04: verify, low

- number: 1
- metric: 1 when the disposition step is continue-on-error and the report the job writes on a refusal says the refusal fails the job
- method: record_summary.py and --no-coe; v2_workflows.py record parses the job and runs the report step with outcome failure and success
- reproduced (V1): 1; 0 with --no-coe
- independent (V2): 1
- attacks: The sentence is printed whatever the outcome, so a clean run says it too. cfr_exclusions.json repeats the old behaviour (`the job concludes failure at EVERY merge`), and one entities.py check pins the step green while another pins the sentence. The headline does say REFUSED, so a reader sees the violation and is wrong only about the colour. Low.
- reachable (V3): yes: the run summary of every governance run on main
- class: I5
- seam rule: partly: the grep finds the lines in governance.yml but not the two copies in tests/entities.py and cfr_exclusions.json that the finding's files name

## D11-s7-05: weaken, low

- number: 20 of 20 cells unnoticed; 0 of 27 cells leave the head without CI
- metric: (copy, fault) cells no detector notices; beside it, cells in which the pushed head ends with no CI run, the step executed against a stub API and its job's fallback condition evaluated
- method: copy_drift.py --jobs 2; v2_workflows.py union with four faults of my own in all four copies at once (43 detectors) and entities.py whole; v2_approver_run.py
- reproduced (V1): 20 of 20 inline cells unnoticed; tool control 4 of 4; null rows green
- independent (V2): 0 of 43 detectors notice my four faults; 0 of 27 cells uncovered
- attacks: No check compares the copies: that stands. entities.py whole exits 0 with my four faults in all four copies. But the consequence is covered: I ran the inline step of the three autofix jobs with the finder's five faults and my four, and in 27 of 27 cells the pushed head still gets its checks, because the next step dispatches ci.yml whenever no CI run was approved. What is lost is the approval of the other held runs and some minutes. merge-main.yml's variant has the same order of steps and was read, not run. Low; the duplication is real and the shared script is a fair proposal.
- reachable (V3): yes, in the autofix jobs of CI
- class: N-duplicated-rule
- seam rule: yes: handops.py --copy prints every repeated run of steps, this group among them
