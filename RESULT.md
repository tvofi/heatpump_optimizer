COMPLETE

# bug-cause-fill: round 12 causes (proposals; a reviewer confirms them)

Trees: main dfbf802919 with 752107c378 merged; roster from handoff/audit-r12-roster 073e388475.

## 1. --require-recorded --round 12

- **0 refusals, exit 0.** 370 bugs owe a row, 370 are filled; 361 read injected, 9 original, 0 unread. No group field is missing.
- **It passes only with the records branch in the tree.** All 370 rows are confirmed by `rca:R12-OWNER-BUG-CAUSE`, and `dev/audit/rca/R12-OWNER-BUG-CAUSE.md` is not on origin/main. With that file absent from the merged tree: exit 2, **370 refusals** (every row).
- Smallest set to pass at a close: no row needs filling; the record file has to be on main (it is on handoff/r12-records-lead).
- Wished for, not required by the check: a confirmation by another seat, and a cause per bug. The filled causes come from one blame per group (the record's own method section), with no `lines` field; its confirmer is the census that derived them.
- The group R12-OWNER-BUG-CAUSE still carries a blocked fix review (stage carries-open).

## 2 and 3. Rows

370 rows below. 69 have a proposal: 62 differ from the filled cause, 7 agree. 2 are open. 299 are undecided.

| method | what it is | strength | rows |
|---|---|---|---:|
| tool, one bug's lines | `--propose-cause` on a commit naming only this id, or `--group` on a one-item group | the tool's own answer | 16 |
| unanimous | every replaced line of the commit(s) naming this id belongs to one pull request | holds whichever lines are the bug's | 3 |
| cited functions | the tool's blame and majority rule, with the diff cut to the functions the finding's Seam names (refs/heads/design-input/r12-finding-texts) | weaker: an extension of the tool made for this job, not a tracked command; two bugs citing one function share the answer | 50 |

Undecided: 161 the commit naming the id also names others and no removed line lies in a cited function; 86 no commit of the merge names the id; 40 no pull request holds most lines; 7 the commits naming only this id change tests or records; 4 the commits disagree; 1 recorded commit on main but in no pull-request merge. None got the five-minute manual look: 299 rows do not fit it; the reasons are the script's.
"Repair merge" is the pull request whose merge holds the group's recorded commit or resume.pr; it does not prove that each finding of a batch was repaired there.

## 4. Unbuilt

200 owed ids have no `## <id>` section in the finding texts read; they stay open carries, unbuilt:
D0-k1-1, D0-k2-1, D1-s3-05, D1-s3-06, D1-s3-08, D1-s3-74, D1-s3-77, D1-s3-83, D10-k1-4, D10-k1-5, D10-k1-6, D10-k2-2, D10-k2-4, D10-s1-03, D12-k1-1, D12-k2-3, D12-k3-1, D12-k3-2, D12-s2-02, D13-k1-1, D13-k1-5, D13-k2-1, D13-k2-2, D13-k3-1, D13-k3-3, D13-k3-4, D13-k3-5, D13-k3-6, D13-k3-7, D14-k1-1, D14-k1-11, D14-k1-12, D14-k1-13, D14-k1-14, D14-k1-16, D14-k1-17, D14-k1-4, D14-k1-7, D14-k1-8, D14-k1-9, D14-k2-A2, D14-k2-A3, D14-k2-A4, D14-k2-B1, D14-k2-B3, D14-k2-B4, D14-k2-B5, D14-k2-C1, D14-k2-C2, D14-k2-C3, D14-k2-D1, D14-k2-D2, D14-k2-D3, D14-k2-D4, D14-k2-D5, D14-k2-D6, D14-k2-E1, D14-k2-E2, D14-k2-E3, D14-k2-E5, D14-k3-1, D14-k3-2, D14-s2-05, D14-s2-07, D14-s3-04, D14-s3-93, D16-k1-1, D16-k1-2, D16-k1-3, D16-k2-1, D16-k2-10, D16-k2-11, D16-k2-2, D16-k2-3, D16-k2-4, D16-k2-5, D16-k2-6, D16-k2-7, D16-k2-8, D16-k2-9, D16-k3-2, D16-k3-3, D16-k3-5, D17-k1-A1, D17-k1-B1, D17-k1-B2, D17-k1-B3, D17-k1-B4, D17-k1-C1, D17-k1-C2, D17-k1-C3, D17-k1-D1, D17-k1-D2, D17-k1-D3, D17-k1-E1, D17-k1-E2, D17-k1-E3, D17-k1-E4, D17-k2-2, D17-k2-4, D17-k2-5, D17-k2-6, D17-k2-7, D17-k3-1, D17-k3-10, D17-k3-11, D17-k3-2, D17-k3-6, D17-k3-7, D17-k3-8, D17-k3-9, D17-s3-04, D2-k1-1, D2-k1-2, D2-k1-3, D2-k1-4, D2-k2-1, D2-k2-2, D2-k2-3, D2-k2-4, D2-k2-5, D2-k2-6, D2-k3-1, D2-k3-10, D2-k3-11, D2-k3-12, D2-k3-13, D2-k3-14, D2-k3-15, D2-k3-2, D2-k3-3, D2-k3-4, D2-k3-5, D2-k3-6, D2-k3-7, D2-k3-8, D2-k3-9, D3-k1-1, D3-k1-5, D3-k1-7, D3-k1-8, D3-k2-1, D3-k2-2, D3-k2-3, D3-k2-5, D3-k2-6, D3-k2-7, D3-k2-9, D3-k3-1, D3-k3-2, D3-k3-4, D3-k3-7, D3-s3-04, D3-s3-05, D4-k1-3, D4-k2-A1, D4-k2-A2, D4-k2-C1, D4-k3-1, D4-k3-2, D6-k1-18, D7-k1-1, D7-k1-10, D7-k1-11, D7-k1-12, D7-k1-13, D7-k1-14, D7-k1-15, D7-k1-16, D7-k1-17, D7-k1-18, D7-k1-19, D7-k1-21, D7-k1-22, D7-k1-23, D7-k1-24, D7-k1-25, D7-k1-26, D7-k1-27, D7-k1-28, D7-k1-29, D7-k1-30, D7-k1-9, D7-k2-1, D7-k2-2, D7-k2-3, D7-k2-5, D7-k3-11, D7-k3-12, D7-k3-13, D7-k3-15, D7-k3-16, D7-k3-17, D7-k3-7, D8-s1-04, D9-k1-1, D9-k3-1, D9-k3-2, D9-k3-4, D9-k3-5

## 5. Write commands (tried on a copy, nothing pushed to the roster)

Run from a checkout of main with 752107c378 merged in (from plain main the edit is refused: the rca file is missing). `$LINT` is a clean worktree at origin/main, `$WT` a fresh directory.

A, records the proposals and leaves the filled causes as they are:

    python3 -I tools/audit/seat/roster_edit.py set-bugs ALL @ev/set-bugs-proposed.json --checkout . --worktree $WT --roster-ref handoff/audit-r12-roster --branch handoff/audit-r12-roster --lint-cwd $LINT --push

B, after a reviewer confirms: replace CONFIRMER_REF@CONFIRMER_SHA in ev/set-bugs-confirmed.template.json with the verdict ref and sha, then the same command on that file. It overwrites the cause of the 69 rows.

On the copy (without --push; B with a dummy ref): both exit 0, lint gate 0 errors, and the check of 1 again exits 0 with the same counts (361 injected of 370). After A the 62 differing proposals sit beside causes they contradict, and the check does not refuse that. Neither touches the 301 rows without a proposal.

Script: ev/per.py (run from the merged tree; argument: output file).

## Rows

| finding | group | repair merge | proposed cause | recorded cause | method or reason | line that shows it |
|---|---|---|---|---|---|---|
| D7-k1-10 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no one pull request holds most of the lines |  |
| D7-k1-13 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-14 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-15 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-16 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no one pull request holds most of the lines |  |
| D7-k1-18 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-19 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-21 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: its commit also names other ids (f635605b09, 97dfe76cd7); no removed line inside a cited function |  |
| D7-k1-22 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-23 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: its commit also names other ids (f635605b09, 97dfe76cd7); no removed line inside a cited function |  |
| D7-k1-24 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: no commit of the merge names it (6 items in the group) |  |
| D7-k1-25 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: its commit also names other ids (97dfe76cd7); no removed line inside a cited function |  |
| D7-k1-26 | R12-ARCHSCORE-COUNTERS | #4862 | undecided | #4192 | undecided: its commit also names other ids (f635605b09, 97dfe76cd7); no removed line inside a cited function |  |
| D1-s2-75 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D1-s3-09 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D1-s3-80 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D12-s3-03 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D14-s3-04 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D16-s1-02 | R12-CLASS-CLOSE-PRODUCT | #4962 | #4952 | original | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/coordinator.py:5341 `kind == mixing_valve.WRITE_TARGET_FLOW and not params.several_zones,` |
| D16-s1-03 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D16-s1-04 | R12-CLASS-CLOSE-PRODUCT | #4962 | undecided | original | undecided: no commit of the merge names it (32 items in the group) |  |
| D0-s3-04 | R12-EVAL-REGRET-INSTALLS-F | #4924 | #3704 | #2954 | tool --files on commit(s) naming only this id | tools/audit/regret_oracle.py:14 `plan's own bound violation on the plant (comfort floor and ceiling, the hot-water minimum ` |
| D14-k1-7 | R12-GOV-ci-hazards | #4887 | #3571 | #2622 | tool --files on commit(s) naming only this id |  |
| D14-k1-9 | R12-GOV-ci-hazards | #4887 | #3359 | #2622 | tool --files on commit(s) naming only this id | tools/audit/seat/merge_train.py:4153 `raise Stop("recarry", f"{failed}; run the train again once git answers")` |
| D14-k2-D3 | R12-GOV-ci-hazards | #4887 | #4575 | #2622 | tool --files on commit(s) naming only this id | tools/policy/agreement.mjs:612 `"docs/delivery/[^/]+\\.md": "identical:stamp.py's and policy_lint.mjs's RECORD_CLASS_RES, ` |
| D14-k2-E1 | R12-GOV-ci-hazards | #4887 | #2585 | #2622 | tool --files on commit(s) naming only this id | .github/workflows/nightly.yml:1093 `if [ "$OPEN_PR" != 0 ] && GH_TOKEN="$TOKEN" python3 -I tools/audit/seat/record_row.py \` |
| D14-k2-E2 | R12-GOV-ci-hazards | #4887 | undecided | #2622 | undecided: its commit also names other ids (0d338df4d8); no removed line inside a cited function |  |
| D14-k2-E3 | R12-GOV-ci-hazards | #4887 | undecided | #2622 | undecided: its commit also names other ids (0d338df4d8); no removed line inside a cited function |  |
| D14-k2-E5 | R12-GOV-ci-hazards | #4887 | #2622 | #2622 | tool --files on commit(s) naming only this id | tools/audit/seat/ci_probe.py:8 `cancel <run-id>` |
| D13-s2-01 | R12-GOV-inherited-red | #4924 | #3846 | #2078 | tool --files on commit(s) naming only this id | tools/audit/seat/merge_train.py:1299 `def introduced_at(head_runs, scope, job_steps) -> "tuple[list[str] \| None, str]":` |
| D5-s6-01 | R12-GOV-ledger-tools | #4924 | undecided | #1593 | undecided: its commit also names other ids (e759073b47); no removed line inside a cited function |  |
| D5-s8-10 | R12-GOV-ledger-tools | #4924 | undecided | #1593 | undecided: its commit also names other ids (e759073b47); no removed line inside a cited function |  |
| D14-k1-1 | R12-GOV-merge-integrity | #4885 | undecided | #4299 | undecided: no commit of the merge names it (7 items in the group) |  |
| D13-k1-1 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D13-k1-5 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: its commit also names other ids (3055cab6da); no removed line inside a cited function |  |
| D13-k2-1 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no one pull request holds most of the lines |  |
| D13-k2-2 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D13-k3-1 | R12-GOV-metrics | #4924 | #900 | #4883 | unanimous: every replaced line of the commit(s) naming this id is one pull request | tools/audit/round4/D11/d11lib.py:16 `tvofi/heatpump_optimizer.` |
| D13-k3-3 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D13-k3-4 | R12-GOV-metrics | #4924 | #900 | #4883 | unanimous: every replaced line of the commit(s) naming this id is one pull request | tools/audit/round4/D11/d11lib.py:16 `tvofi/heatpump_optimizer.` |
| D13-k3-5 | R12-GOV-metrics | #4924 | #900 | #4883 | unanimous: every replaced line of the commit(s) naming this id is one pull request | tools/audit/round4/D11/d11lib.py:16 `tvofi/heatpump_optimizer.` |
| D13-k3-6 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D13-k3-7 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D13-s1-01 | R12-GOV-metrics | #4924 | #2645 | #4883 | tool --files on commit(s) naming only this id | tools/audit/seat/flow_metrics.py:33 `whose PR diff (git patch-id of merge-base(head, tree)..head) equals the` |
| D13-s3-05 | R12-GOV-metrics | #4924 | #900 | #4883 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | tools/audit/round4/D11/d11lib.py:179 `def check_runs(sha):` |
| D14-s1-82 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D14-s1-84 | R12-GOV-metrics | #4924 | undecided | #4883 | undecided: no commit of the merge names it (15 items in the group) |  |
| D14-s1-83 | R12-GOV-scan-coverage | #4924 | #4883 | #4518 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | dev/audit/harnesses/r12_d14_gh_inputs.py:730 `unfinished = 0` |
| D11-s3-03 | R12-GOV-selftest-seat | #4924 | undecided | #4034 | undecided: no commit of the merge names it (14 items in the group) |  |
| D14-s2-05 | R12-GOV-selftest-seat | #4924 | undecided | #4034 | undecided: no commit of the merge names it (14 items in the group) |  |
| D5-s5-01 | R12-GOV-selftest-seat | #4924 | #4034 | #4034 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | tools/audit/seat/mutant_run.py:639 `if n in skip or n > len(lines) or _code(old) == _code(lines[n - 1].rstrip("\r\n")):` |
| D1-s1-77 | R12-INSTR-CLASS-BARRIERS | #4839 | undecided | #4518 | undecided: its commit also names other ids (a9bcae407c); no removed line inside a cited function |  |
| D14-s2-01 | R12-INSTR-CLASS-BARRIERS | #4839 | undecided | #4518 | undecided: its commit also names other ids (a9bcae407c); no removed line inside a cited function |  |
| D14-s2-03 | R12-INSTR-CLASS-BARRIERS | #4839 | undecided | #4518 | undecided: its commit also names other ids (a9bcae407c); no removed line inside a cited function |  |
| D16-s1-05 | R12-INSTR-CLASS-BARRIERS | #4839 | #3665 | #4518 | hunks inside the functions the finding cites, on the commit(s) naming this id | tools/audit/product_reads.py:59 `HOLD_MODULES = ("pump_arbiter", "off_restore", "coordinator", "inputs", "heat_curve")` |
| D17-s1-06 | R12-INSTR-CLASS-BARRIERS | #4839 | undecided | #4518 | undecided: its commit also names other ids (a9bcae407c); no removed line inside a cited function |  |
| D1-s2-10 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: its commit also names other ids (723bb6f1a8); no removed line inside a cited function |  |
| D1-s2-79 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | #1704 | #4294 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/inputs.py:278 `return now - stamp` |
| D1-s3-05 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: no commit of the merge names it (8 items in the group) |  |
| D1-s3-08 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: no commit of the merge names it (8 items in the group) |  |
| D1-s3-77 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: no commit of the merge names it (8 items in the group) |  |
| D1-s3-83 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: no commit of the merge names it (8 items in the group) |  |
| D1-s3-84 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: no one pull request holds most of the lines |  |
| D14-s3-93 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: its commit also names other ids (723bb6f1a8); no removed line inside a cited function |  |
| D7-s3-05 | R12-MOVE-M1-INPUT-BOUNDARY | #4919 | undecided | #4294 | undecided: no one pull request holds most of the lines |  |
| D16-s2-01 | R12-MOVE-M2-SOLVE-PIPELINE | #4935 | undecided | #47 | undecided: no commit of the merge names it (4 items in the group) |  |
| D3-s1-02 | R12-MOVE-M2-SOLVE-PIPELINE | #4935 | undecided | #47 | undecided: no one pull request holds most of the lines |  |
| D7-s3-02 | R12-MOVE-M3-DUPLICATION | #4923 | #4333 | #1273 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/thermal_model.py:1160 `values["charge_offset_space_k"], values["charge_offset_dhw_k"] = charge_offset_priors(` |
| D7-s3-03 | R12-MOVE-M3-DUPLICATION | #4923 | undecided | #1273 | undecided: its commit also names other ids (554e1989a4); no removed line inside a cited function |  |
| D17-s1-05 | R12-MOVE-M4-OPTIONS-SCHEMA | #5017 | #597 | #4347 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/config_flow.py:2623 `entity. The keys come from the registry, so a page can only null one its` |
| D4-s2-01 | R12-MOVE-M4-OPTIONS-SCHEMA | #5017 | undecided | #4347 | undecided: no one pull request holds most of the lines |  |
| D4-s1-01 | R12-OWNER-PROCESS-FLOW-OVERHAUL | #4867 | undecided | #4821 | undecided: no commit of the merge names it (0 items in the group) |  |
| D4-s1-02 | R12-OWNER-PROCESS-FLOW-OVERHAUL | #4867 | undecided | #4821 | undecided: no commit of the merge names it (0 items in the group) |  |
| D4-s3-03 | R12-OWNER-PROCESS-FLOW-OVERHAUL | #4867 | undecided | #4821 | undecided: no commit of the merge names it (0 items in the group) |  |
| D16-k2-3 | R12-SEAM-actuation-feedback | #4935 | undecided | #1588 | undecided: no commit of the merge names it (7 items in the group) |  |
| D16-k2-8 | R12-SEAM-actuation-feedback | #4935 | undecided | #1588 | undecided: no commit of the merge names it (7 items in the group) |  |
| D2-k2-4 | R12-SEAM-actuation-feedback | #4935 | undecided | #1588 | undecided: no commit of the merge names it (7 items in the group) |  |
| D3-k3-4 | R12-SEAM-actuation-feedback | #4935 | undecided | #1588 | undecided: no commit of the merge names it (7 items in the group) |  |
| D16-k2-1 | R12-SEAM-actuation-feedback-P2 | #4972 | undecided | #3405 | undecided: no commit of the merge names it (4 items in the group) |  |
| D16-k2-2 | R12-SEAM-actuation-feedback-P2 | #4972 | undecided | #3405 | undecided: its commit also names other ids (1397b4ebcb); no removed line inside a cited function |  |
| D10-k2-2 | R12-SEAM-actuation-lifecycle | #4923 | undecided | #2647 | undecided: its commit also names other ids (33b5aef4a5); no removed line inside a cited function |  |
| D16-k1-1 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: no commit of the merge names it (10 items in the group) |  |
| D16-k1-3 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: no commit of the merge names it (10 items in the group) |  |
| D16-k2-4 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: its commit also names other ids (f2991ad7a4); no removed line inside a cited function |  |
| D16-k2-5 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: no commit of the merge names it (10 items in the group) |  |
| D16-k2-6 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: its commit also names other ids (8c26a9521e, f2991ad7a4); no removed line inside a cited function |  |
| D16-k3-2 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: its commit also names other ids (f2991ad7a4); no removed line inside a cited function |  |
| D16-k3-3 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: its commit also names other ids (f2991ad7a4); no removed line inside a cited function |  |
| D16-k3-5 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: its commit also names other ids (f2991ad7a4); no removed line inside a cited function |  |
| D6-s6-02 | R12-SEAM-actuation-release | #4845 | undecided | #1559 | undecided: its commit also names other ids (f2991ad7a4); no removed line inside a cited function |  |
| D1-s2-08 | R12-SEAM-actuation-release-F | #4923 | #3402 | #2647 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/off_restore.py:254 `def _entry_of(raw: Any) -> Any:` |
| D1-s3-73 | R12-SEAM-actuation-release-F | #4923 | undecided | #2647 | undecided: no commit of the merge names it (9 items in the group) |  |
| D1-s3-78 | R12-SEAM-actuation-release-F | #4923 | undecided | #2647 | undecided: no commit of the merge names it (9 items in the group) |  |
| D16-s3-03 | R12-SEAM-actuation-release-F | #4923 | undecided | #2647 | undecided: no one pull request holds most of the lines |  |
| D16-s3-04 | R12-SEAM-actuation-release-F | #4923 | #3812 | #2647 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/off_restore.py:399 `if current is not None or restorer.neutral is not None or restorer.write_unread:` |
| D16-s3-05 | R12-SEAM-actuation-release-F | #4923 | #3812 | #2647 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/pump_arbiter.py:2273 `return replace(desired(coord, replace(inp, disinfecting=False, action=action), None, now),` |
| D6-s1-84 | R12-SEAM-actuation-release-F | #4923 | undecided | #2647 | undecided: no one pull request holds most of the lines |  |
| D16-k2-10 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: no one pull request holds most of the lines |  |
| D16-k2-11 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: its commit also names other ids (ab8602d745); no removed line inside a cited function |  |
| D16-k2-7 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: its commit also names other ids (ab8602d745); no removed line inside a cited function |  |
| D17-k1-B4 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: its commit also names other ids (ab8602d745); no removed line inside a cited function |  |
| D17-k3-8 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: its commit also names other ids (ab8602d745); no removed line inside a cited function |  |
| D3-k1-8 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: its commit also names other ids (ab8602d745); no removed line inside a cited function |  |
| D6-s1-82 | R12-SEAM-actuation-step | #4915 | undecided | #51 | undecided: its commit also names other ids (ab8602d745); no removed line inside a cited function |  |
| D17-k3-10 | R12-SEAM-blueprints | #4847 | undecided | #1033 | undecided: its commit also names other ids (b3be224bf2); no removed line inside a cited function |  |
| D17-k3-11 | R12-SEAM-blueprints | #4847 | undecided | #1033 | undecided: its commit also names other ids (b3be224bf2); no removed line inside a cited function |  |
| D17-k3-9 | R12-SEAM-blueprints | #4847 | undecided | #1033 | undecided: its commit also names other ids (b3be224bf2); no removed line inside a cited function |  |
| D14-k1-13 | R12-SEAM-card-data | #4805 | undecided | #146 | undecided: its commit also names other ids (c665e02aaf); no removed line inside a cited function |  |
| D4-k2-C1 | R12-SEAM-card-data | #4805 | undecided | #146 | undecided: its commit also names other ids (c665e02aaf); no removed line inside a cited function |  |
| D6-k1-18 | R12-SEAM-card-data | #4805 | undecided | #146 | undecided: its commit also names other ids (c665e02aaf); no removed line inside a cited function |  |
| D4-k1-3 | R12-SEAM-card-visual | #4806 | undecided | #3821 | undecided: its commit also names other ids (954510d617); no removed line inside a cited function |  |
| D4-k3-1 | R12-SEAM-card-visual | #4806 | undecided | #3821 | undecided: its commit also names other ids (954510d617); no removed line inside a cited function |  |
| D4-k3-2 | R12-SEAM-card-visual | #4806 | undecided | #3821 | undecided: its commit also names other ids (954510d617); no removed line inside a cited function |  |
| D4-s1-03 | R12-SEAM-card-visual-F | #4920 | undecided | #4175 | undecided: no commit of the merge names it (6 items in the group) |  |
| D4-s1-04 | R12-SEAM-card-visual-F | #4920 | undecided | #4175 | undecided: no commit of the merge names it (6 items in the group) |  |
| D4-s2-07 | R12-SEAM-card-visual-F | #4920 | undecided | #4175 | undecided: no commit of the merge names it (6 items in the group) |  |
| D6-s1-94 | R12-SEAM-card-visual-F | #4920 | undecided | #4175 | undecided: no commit of the merge names it (6 items in the group) |  |
| D6-s1-95 | R12-SEAM-card-visual-F | #4920 | undecided | #4175 | undecided: no commit of the merge names it (6 items in the group) |  |
| D17-s3-04 | R12-SEAM-climate-state | #4915 | undecided | #68 | undecided: no commit of the merge names it (8 items in the group) |  |
| D8-s1-02 | R12-SEAM-climate-state | #4915 | #1997 | #68 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/boost.py:655 `duty. The arbiter drops that duty and serves the idle row instead.` |
| D8-s1-03 | R12-SEAM-climate-state | #4915 | #506 | #68 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/coordinator.py:8052 `_apply_unsolved_payload(data)` |
| D8-s1-04 | R12-SEAM-climate-state | #4915 | undecided | #68 | undecided: no commit of the merge names it (8 items in the group) |  |
| D8-s1-05 | R12-SEAM-climate-state | #4915 | original | #68 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/climate.py:220 `attrs["optimizer_mode"] = action.get("mode", "unknown")` |
| D8-s1-06 | R12-SEAM-climate-state | #4915 | original | #68 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/climate.py:220 `attrs["optimizer_mode"] = action.get("mode", "unknown")` |
| D8-s2-01 | R12-SEAM-climate-state | #4915 | undecided | #68 | undecided: no one pull request holds most of the lines |  |
| D17-k1-B3 | R12-SEAM-config-flow-input | #4923 | undecided | #1273 | undecided: its commit also names other ids (7e154fdf0d); no removed line inside a cited function |  |
| D17-k1-D2 | R12-SEAM-config-flow-input | #4923 | undecided | #1273 | undecided: its commit also names other ids (d95f382e9e, 7e154fdf0d); no removed line inside a cited function |  |
| D17-k1-E1 | R12-SEAM-config-flow-input | #4923 | undecided | #1273 | undecided: its commit also names other ids (7e154fdf0d); no removed line inside a cited function |  |
| D17-k2-2 | R12-SEAM-config-flow-input | #4923 | undecided | #1273 | undecided: its commit also names other ids (7e154fdf0d); no removed line inside a cited function |  |
| D17-k2-4 | R12-SEAM-config-flow-input | #4923 | undecided | #1273 | undecided: its commit also names other ids (7e154fdf0d); no removed line inside a cited function |  |
| D4-k2-A1 | R12-SEAM-config-flow-input | #4923 | undecided | #1273 | undecided: its commit also names other ids (7e154fdf0d); no removed line inside a cited function |  |
| D4-k2-A2 | R12-SEAM-config-flow-input | #4923 | #2912 | #1273 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/config_flow.py:3689 `self, submit: dict[str, Any], _current: dict[str, Any]` |
| D10-k1-5 | R12-SEAM-config-validation | #4918 | undecided | #4352 | undecided: commits naming only this id change tests or records only |  |
| D10-k1-6 | R12-SEAM-config-validation | #4918 | undecided | #4352 | undecided: no one pull request holds most of the lines |  |
| D10-s1-03 | R12-SEAM-config-validation | #4918 | undecided | #4352 | undecided: no commit of the merge names it (6 items in the group) |  |
| D12-s3-05 | R12-SEAM-config-validation | #4918 | undecided | #4352 | undecided: no one pull request holds most of the lines |  |
| D17-s1-04 | R12-SEAM-config-validation | #4918 | #1273 | #4352 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/config_flow.py:3556 `The same page the initial flow shows after its second screen, asked` |
| D17-s2-02 | R12-SEAM-config-validation | #4918 | #1156 | #4352 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/config_flow.py:2858 `suggested = {` |
| D4-s2-02 | R12-SEAM-config-validation | #4918 | undecided | #4352 | undecided: no one pull request holds most of the lines |  |
| D4-s2-04 | R12-SEAM-config-validation | #4918 | #643 | #4352 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/config_flow.py:856 `forwarded: dict[str, Any] = {` |
| D1-s1-01 | R12-SEAM-cycle | #4872 | #1788 | #52 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/coordinator.py:2237 `state, override = await _await_off_loop(hass, step_detached, experiment, kwargs)` |
| D1-s1-02 | R12-SEAM-cycle | #4872 | undecided | #52 | undecided: no one pull request holds most of the lines |  |
| D14-k1-4 | R12-SEAM-cycle | #4872 | undecided | #52 | undecided: its commit also names other ids (27846be06a); no removed line inside a cited function |  |
| D7-k2-1 | R12-SEAM-cycle | #4872 | undecided | #52 | undecided: its commit also names other ids (27846be06a); no removed line inside a cited function |  |
| D7-s2-07 | R12-SEAM-cycle | #4872 | undecided | #52 | undecided: no commit of the merge names it (7 items in the group) |  |
| D1-s1-03 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no one pull request holds most of the lines |  |
| D1-s1-04 | R12-SEAM-cycle-lifecycle | #4919 | #4298 | #4349 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/scenario_offer.py:642 `eid = getattr(entry, "entry_id", "default")` |
| D1-s1-05 | R12-SEAM-cycle-lifecycle | #4919 | #4298 | #4349 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/scenario_offer.py:287 `hass.async_create_task(` |
| D1-s1-06 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no one pull request holds most of the lines |  |
| D1-s1-71 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no one pull request holds most of the lines |  |
| D1-s1-73 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no one pull request holds most of the lines |  |
| D1-s1-74 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no one pull request holds most of the lines |  |
| D1-s3-04 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: its commit also names other ids (72c890a5b6); no removed line inside a cited function |  |
| D1-s3-71 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no one pull request holds most of the lines |  |
| D1-s3-76 | R12-SEAM-cycle-lifecycle | #4919 | #3481 | #4349 | hunks inside the functions the finding cites, on the commit(s) naming this id |  |
| D10-k1-4 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: its commit also names other ids (72c890a5b6); no removed line inside a cited function |  |
| D14-s1-01 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: its commit also names other ids (72c890a5b6); no removed line inside a cited function |  |
| D14-s1-02 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: its commit also names other ids (72c890a5b6); no removed line inside a cited function |  |
| D14-s1-03 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: no commit of the merge names it (18 items in the group) |  |
| D14-s3-03 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: its commit also names other ids (72c890a5b6); no removed line inside a cited function |  |
| D9-s2-02 | R12-SEAM-cycle-lifecycle | #4919 | #1751 | #4349 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/coordinator.py:620 `_FENCED_CAUSES: set[tuple[str, str]] = set()` |
| D9-s2-03 | R12-SEAM-cycle-lifecycle | #4919 | undecided | #4349 | undecided: its commit also names other ids (72c890a5b6); no removed line inside a cited function |  |
| D17-k1-E2 | R12-SEAM-entry-config | #4853 | undecided | #17 | undecided: its commit also names other ids (d45e14d0c0); no removed line inside a cited function |  |
| D7-k3-15 | R12-SEAM-entry-config | #4853 | undecided | #17 | undecided: its commit also names other ids (d45e14d0c0); no removed line inside a cited function |  |
| D1-s2-71 | R12-SEAM-entry-config-F | #4915 | #4897 | #51 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/store.py:1161 `_UNREAD.discard(self._store_key)` |
| D1-s2-72 | R12-SEAM-entry-config-F | #4915 | #1707 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/store.py:175 `reads it in, and bounded as a naive wall time there (``None``: the naive` |
| D1-s2-73 | R12-SEAM-entry-config-F | #4915 | undecided | #51 | undecided: its commit also names other ids (2939ee7238); no removed line inside a cited function |  |
| D1-s2-74 | R12-SEAM-entry-config-F | #4915 | #1869 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/store.py:1263 `if asyncio.current_task() not in self._readers:` |
| D12-s2-02 | R12-SEAM-entry-config-F | #4915 | undecided | #51 | undecided: no commit of the merge names it (10 items in the group) |  |
| D17-s3-01 | R12-SEAM-entry-config-F | #4915 | #3047 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/entry_config.py:557 `if name.startswith("CONF_") and isinstance(key, str) and key.endswith("_entity")` |
| D7-s3-04 | R12-SEAM-entry-config-F | #4915 | #4333 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/flow_lift.py:193 `[0, FLOW_SUPPLY_MAX_C] leaves the learner empty, at its prior."""` |
| D14-k2-A4 | R12-SEAM-inputs-freshness | #4845 | undecided | #1559 | undecided: no one pull request holds most of the lines |  |
| D1-s2-03 | R12-SEAM-inputs-freshness-F | #4923 | undecided | #2647 | undecided: no one pull request holds most of the lines |  |
| D1-s2-04 | R12-SEAM-inputs-freshness-F | #4923 | undecided | #2647 | undecided: no one pull request holds most of the lines |  |
| D1-s2-11 | R12-SEAM-inputs-freshness-F | #4923 | undecided | #2647 | undecided: its commit also names other ids (48f28f7c5c); no removed line inside a cited function |  |
| D1-s2-77 | R12-SEAM-inputs-freshness-F | #4923 | undecided | #2647 | undecided: no commit of the merge names it (8 items in the group) |  |
| D1-s2-78 | R12-SEAM-inputs-freshness-F | #4923 | #2070 | #2647 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/early_cutoff.py:246 `defrost = EntryConfig.from_mapping(inp.config).heat_pump_defrost_entity` |
| D5-s4-07 | R12-SEAM-inputs-freshness-F | #4923 | undecided | #2647 | undecided: its commit also names other ids (48f28f7c5c); no removed line inside a cited function |  |
| D6-s11-07 | R12-SEAM-inputs-freshness-F | #4923 | undecided | #2647 | undecided: its commit also names other ids (48f28f7c5c); no removed line inside a cited function |  |
| D3-k2-2 | R12-SEAM-inputs-guards | #4811 | undecided | #489 | undecided: its commit also names other ids (221809091e); no removed line inside a cited function |  |
| D3-k2-9 | R12-SEAM-inputs-guards | #4811 | undecided | #489 | undecided: its commit also names other ids (221809091e); no removed line inside a cited function |  |
| D14-k2-C1 | R12-SEAM-kernel-time | #4808 | undecided | #4298 | undecided: its commit also names other ids (399b9f3600); no removed line inside a cited function |  |
| D7-k3-16 | R12-SEAM-kernel-time | #4808 | undecided | #4298 | undecided: no commit of the merge names it (5 items in the group) |  |
| D7-k3-17 | R12-SEAM-kernel-time | #4808 | undecided | #4298 | undecided: no one pull request holds most of the lines |  |
| D17-k1-E3 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: its commit also names other ids (bcd63389ac); no removed line inside a cited function |  |
| D17-k3-6 | R12-SEAM-learners-admission | #4843 | #4456 | #76 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/coordinator.py:8176 `await self._thermal_learning_store.async_wait_for_read()  # the learned house a restored f` |
| D17-k3-7 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: its commit also names other ids (bcd63389ac); no removed line inside a cited function |  |
| D3-k2-3 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: no commit of the merge names it (6 items in the group) |  |
| D3-k2-5 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: no commit of the merge names it (6 items in the group) |  |
| D3-k2-7 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: its commit also names other ids (bcd63389ac); no removed line inside a cited function |  |
| D7-k2-2 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: its commit also names other ids (bcd63389ac); no removed line inside a cited function |  |
| D7-k2-3 | R12-SEAM-learners-admission | #4843 | undecided | #76 | undecided: its commit also names other ids (bcd63389ac); no removed line inside a cited function |  |
| D14-s2-82 | R12-SEAM-learners-admission-F | #4915 | undecided | #51 | undecided: its commit also names other ids (184f5c2283); no removed line inside a cited function |  |
| D14-s3-11 | R12-SEAM-learners-admission-F | #4915 | #50 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/coordinator.py:9217 `monthly_kwh = 0.0` |
| D17-s1-02 | R12-SEAM-learners-admission-F | #4915 | undecided | #51 | undecided: its commit also names other ids (184f5c2283); no removed line inside a cited function |  |
| D2-s2-02 | R12-SEAM-learners-admission-F | #4915 | undecided | #51 | undecided: no one pull request holds most of the lines |  |
| D2-s3-03 | R12-SEAM-learners-admission-F | #4915 | #51 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id |  |
| D2-s3-04 | R12-SEAM-learners-admission-F | #4915 | #3022 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/coordinator.py:5583 `sensor voids its learner (``heat_loss_entity_voids``) first, the stored total` |
| D6-s1-83 | R12-SEAM-learners-admission-F | #4915 | undecided | #51 | undecided: its commit also names other ids (184f5c2283); no removed line inside a cited function |  |
| D7-s2-02 | R12-SEAM-learners-admission-F | #4915 | #4301 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/coordinator.py:5628 `frozen = self._learning_frozen(CONF_BUFFER_TANK_TEMP_ENTITY, evidence=learning_freeze.EXCL` |
| D7-s2-03 | R12-SEAM-learners-admission-F | #4915 | #4333 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/coordinator.py:955 `The charging offsets (R11-OWNER-TWO-TANK-COUPLING-COP) take this interval's` |
| D7-s2-04 | R12-SEAM-learners-admission-F | #4915 | #51 | #51 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/coordinator.py:9080 `self, previous_state: ThermalState, residual: float, dt_h: float` |
| D7-s2-05 | R12-SEAM-learners-admission-F | #4915 | undecided | #51 | undecided: no one pull request holds most of the lines |  |
| D12-k3-1 | R12-SEAM-learners-dhw | #4845 | undecided | #1559 | undecided: its commit also names other ids (325a94cc51); no removed line inside a cited function |  |
| D17-k1-B2 | R12-SEAM-learners-dhw | #4845 | undecided | #1559 | undecided: its commit also names other ids (325a94cc51); no removed line inside a cited function |  |
| D2-k1-1 | R12-SEAM-learners-dhw | #4845 | undecided | #1559 | undecided: its commit also names other ids (325a94cc51); no removed line inside a cited function |  |
| D2-k3-13 | R12-SEAM-learners-dhw | #4845 | undecided | #1559 | undecided: its commit also names other ids (325a94cc51); no removed line inside a cited function |  |
| D2-k3-14 | R12-SEAM-learners-dhw | #4845 | undecided | #1559 | undecided: its commit also names other ids (325a94cc51); no removed line inside a cited function |  |
| D3-k3-1 | R12-SEAM-learners-dhw | #4845 | undecided | #1559 | undecided: its commit also names other ids (325a94cc51); no removed line inside a cited function |  |
| D14-k1-11 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D14-k1-16 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D14-k2-B1 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D2-k3-10 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: no one pull request holds most of the lines |  |
| D2-k3-11 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D2-k3-12 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D3-k1-7 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D7-k2-5 | R12-SEAM-learners-sysid | #4812 | undecided | #1013 | undecided: its commit also names other ids (2741276bde); no removed line inside a cited function |  |
| D14-s2-07 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (35e5ac9e48); no removed line inside a cited function |  |
| D2-s3-05 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: no one pull request holds most of the lines |  |
| D2-s3-81 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (35e5ac9e48); no removed line inside a cited function |  |
| D2-s3-82 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (35e5ac9e48); no removed line inside a cited function |  |
| D2-s3-83 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (35e5ac9e48); no removed line inside a cited function |  |
| D3-s1-03 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (35e5ac9e48); no removed line inside a cited function |  |
| D5-s3-09 | R12-SEAM-learners-sysid-F | #4919 | #4333 | #4154 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/flow_lift.py:171 `a supply not above the return (the pump is not delivering), and a` |
| D6-s1-88 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (cbe3bc063f, 35e5ac9e48); no removed line inside a cited function |  |
| D6-s11-10 | R12-SEAM-learners-sysid-F | #4919 | undecided | #4154 | undecided: its commit also names other ids (35e5ac9e48); no removed line inside a cited function |  |
| D7-s2-01 | R12-SEAM-learners-sysid-F | #4919 | #1581 | #4154 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/sysid.py:1333 `1.0 - hw / UA_ADOPTION_HALFWIDTH_BAR,` |
| D17-k1-C1 | R12-SEAM-modes | #4853 | undecided | #4354 | undecided: no commit of the merge names it (6 items in the group) |  |
| D17-k1-C3 | R12-SEAM-modes | #4853 | undecided | #4354 | undecided: its commit also names other ids (2d03a9dcd0, 97ceceecf0, 1a1c0a8cf8, 5aa025e3c7); no removed line inside a cited function |  |
| D17-k2-7 | R12-SEAM-modes | #4853 | undecided | #4354 | undecided: no commit of the merge names it (6 items in the group) |  |
| D17-k3-1 | R12-SEAM-modes | #4853 | undecided | #4354 | undecided: its commits propose different causes #4192, #4452, #47 |  |
| D3-k1-1 | R12-SEAM-modes | #4853 | undecided | #4354 | undecided: its commit also names other ids (5aa025e3c7); no removed line inside a cited function |  |
| D3-k3-2 | R12-SEAM-modes | #4853 | undecided | #4354 | undecided: its commit also names other ids (2d03a9dcd0, 97ceceecf0, 5aa025e3c7); no removed line inside a cited function |  |
| D7-k3-13 | R12-SEAM-money-scenario-hybrid | #4853 | #2819 | #4338 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/wood_fuel.py:285 `cop = finite_float(cops[i] if i < len(cops) else 0.0, 0.0)` |
| D7-k3-7 | R12-SEAM-money-scenario-hybrid | #4853 | undecided | #4338 | undecided: its commit also names other ids (810a375100); no removed line inside a cited function |  |
| D1-s3-75 | R12-SEAM-money-scenario-hybrid-F | #4911 | undecided | #3198 | undecided: no commit of the merge names it (4 items in the group) |  |
| D12-s1-03 | R12-SEAM-money-scenario-hybrid-F | #4911 | undecided | #3198 | undecided: no commit of the merge names it (4 items in the group) |  |
| D17-s2-01 | R12-SEAM-money-scenario-hybrid-F | #4911 | #4298 | #3198 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/scenario_offer.py:751 `errors = validate_scenario_input(flow.hass, cleaned, {})` |
| D14-k1-17 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D14-k1-8 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D14-k2-C3 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D2-k3-6 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D2-k3-8 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D3-k2-1 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: no commit of the merge names it (8 items in the group) |  |
| D3-k2-6 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D6-s6-05 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: no commit of the merge names it (8 items in the group) |  |
| D7-k3-12 | R12-SEAM-money-settlement | #4919 | undecided | #4349 | undecided: its commit also names other ids (35de7ae6a5); no removed line inside a cited function |  |
| D17-k1-D1 | R12-SEAM-money-tariff | #4918 | undecided | #4349 | undecided: its commit also names other ids (24dbb3def6); no removed line inside a cited function |  |
| D2-k2-3 | R12-SEAM-money-tariff | #4918 | undecided | #4349 | undecided: its commit also names other ids (24dbb3def6); no removed line inside a cited function |  |
| D2-k3-3 | R12-SEAM-money-tariff | #4918 | undecided | #4349 | undecided: its commit also names other ids (24dbb3def6); no removed line inside a cited function |  |
| D2-k3-7 | R12-SEAM-money-tariff | #4918 | undecided | #4349 | undecided: its commit also names other ids (5d68aa9b07, 24dbb3def6); no removed line inside a cited function |  |
| D2-k3-9 | R12-SEAM-money-tariff | #4918 | undecided | #4349 | undecided: its commit also names other ids (5d68aa9b07, 24dbb3def6); no removed line inside a cited function |  |
| D1-s3-06 | R12-SEAM-money-tariff-F | #4923 | undecided | #1273 | undecided: no commit of the merge names it (3 items in the group) |  |
| D1-s3-74 | R12-SEAM-money-tariff-F | #4923 | undecided | #1273 | undecided: no commit of the merge names it (3 items in the group) |  |
| D17-s1-01 | R12-SEAM-money-tariff-F | #4923 | #4271 | #1273 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/config_flow.py:2072 `def _apply_dso_catalog(cleaned: dict[str, Any], _merged: dict[str, Any], _stored: Any) -> ` |
| D6-s6-01 | R12-SEAM-plan-breach-surface | #4915 | undecided | #51 | undecided: no one pull request holds most of the lines |  |
| D2-k1-2 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (ddf02f2bbd); no removed line inside a cited function |  |
| D2-k1-3 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (ddf02f2bbd); no removed line inside a cited function |  |
| D2-k1-4 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (ddf02f2bbd); no removed line inside a cited function |  |
| D2-k2-1 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (e10a0f00b4, ddf02f2bbd); no removed line inside a cited function |  |
| D2-k2-2 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (ddf02f2bbd); no removed line inside a cited function |  |
| D2-k2-6 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (e10a0f00b4, ddf02f2bbd); no removed line inside a cited function |  |
| D3-k3-7 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (ddf02f2bbd); no removed line inside a cited function |  |
| D7-k3-11 | R12-SEAM-plant-laws | #4859 | undecided | #2006 | undecided: its commit also names other ids (ddf02f2bbd); no removed line inside a cited function |  |
| D12-k1-1 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: its commit also names other ids (1e15e4d4bf); no removed line inside a cited function |  |
| D12-k3-2 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: no one pull request holds most of the lines |  |
| D17-k1-A1 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: its commit also names other ids (1e15e4d4bf); no removed line inside a cited function |  |
| D17-k1-B1 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: its commit also names other ids (1e15e4d4bf); no removed line inside a cited function |  |
| D17-k1-E4 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: its commit also names other ids (1e15e4d4bf); no removed line inside a cited function |  |
| D2-k3-15 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: its commit also names other ids (1e15e4d4bf); no removed line inside a cited function |  |
| D3-k1-5 | R12-SEAM-plant-shape | #4852 | undecided | #2006 | undecided: its commit also names other ids (1e15e4d4bf); no removed line inside a cited function |  |
| D17-s1-03 | R12-SEAM-plant-shape-F | #4908 | undecided | #4106 | undecided: its commit also names other ids (f75908e1ce); no removed line inside a cited function |  |
| D2-s1-02 | R12-SEAM-plant-shape-F | #4908 | #3358 | #4106 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/thermal_model.py:2242 `draw_nominal_kw: float, outdoor_temp: float, humidity: float \| None = None,` |
| D2-s1-03 | R12-SEAM-plant-shape-F | #4908 | #4333 | #4106 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/valve_store.py:67 `the wood tank's ceiling. In one step it never passes the two tanks'` |
| D2-s1-04 | R12-SEAM-plant-shape-F | #4908 | #1723 | #4106 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/thermal_model.py:4816 `mixed-use temperature (R9 D2-s1-02). The mains temperature is the` |
| D2-s2-03 | R12-SEAM-plant-shape-F | #4908 | undecided | #4106 | undecided: no commit of the merge names it (6 items in the group) |  |
| D2-s2-04 | R12-SEAM-plant-shape-F | #4908 | #4106 | #4106 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/valve_store.py:248 `lambda drawn: _tank_bounded_draw(` |
| D10-k2-4 | R12-SEAM-services-repairs | #4860 | undecided | #340 | undecided: no one pull request holds most of the lines |  |
| D17-k3-2 | R12-SEAM-services-repairs | #4860 | #340 | #340 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/services.py:253 `vol.Required("layout"): vol.In(` |
| D1-s3-79 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: no one pull request holds most of the lines |  |
| D10-s2-02 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: no one pull request holds most of the lines |  |
| D17-s3-02 | R12-SEAM-services-repairs-F | #4918 | #1960 | #4325 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/services.py:429 `def _refuse_quiet_conflicts(` |
| D17-s3-03 | R12-SEAM-services-repairs-F | #4918 | #4860 | #4325 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | custom_components/heatpump_optimizer/services.py:1185 `_refuse_plumbing(_layout_in_force(layout, merged), plumbing, merged, call.data.get("dhw"))` |
| D17-s3-05 | R12-SEAM-services-repairs-F | #4918 | #340 | #4325 | hunks inside the functions the finding cites, on the commit(s) naming this id | custom_components/heatpump_optimizer/services.py:1393 `for entry_id, coord in _manual_targets(hass, target_entry):` |
| D6-s11-04 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: its commit also names other ids (84346736a3); no removed line inside a cited function |  |
| D6-s11-06 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: its commit also names other ids (84346736a3); no removed line inside a cited function |  |
| D6-s11-09 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: its commit also names other ids (84346736a3); no removed line inside a cited function |  |
| D6-s6-03 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: its commit also names other ids (a416c02715, 84346736a3); no removed line inside a cited function |  |
| D6-s6-07 | R12-SEAM-services-repairs-F | #4918 | undecided | #4325 | undecided: its commit also names other ids (84346736a3); no removed line inside a cited function |  |
| D12-s3-04 | R12-SEAM-solver-dhw-legs | #4919 | #4276 | #4224 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/dhw_charges.py:148 `The block runs at 0.8 of nameplate and is planned down to 0.6 of the floor` |
| D16-k1-2 | R12-SEAM-solver-dhw-legs | #4919 | undecided | #4224 | undecided: no commit of the merge names it (4 items in the group) |  |
| D16-k2-9 | R12-SEAM-solver-dhw-legs | #4919 | #3869 | #4224 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/duty_legs.py:141 `whole = split & next_second & (second_min < SPLIT_MIN_MINUTES + rule.extra)` |
| D17-k1-C2 | R12-SEAM-solver-dhw-legs | #4919 | undecided | #4224 | undecided: its commits propose different causes #1887, #4437 |  |
| D2-k2-5 | R12-SEAM-solver-dhw-legs | #4919 | undecided | #4224 | undecided: its commits propose different causes #3869, #4655 |  |
| D2-s2-05 | R12-SEAM-solver-dhw-legs | #4919 | #1858 | #4224 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/dhw_planner.py:115 `_DHW_REFILL_WINDOW_HOURS = 6.0` |
| D9-s1-01 | R12-SEAM-solver-dhw-legs | #4919 | undecided | #4224 | undecided: no one pull request holds most of the lines |  |
| D9-s1-02 | R12-SEAM-solver-dhw-legs | #4919 | #3805 | #4224 | tool --files on commit(s) naming only this id | custom_components/heatpump_optimizer/dhw_charges.py:169 `self.cop = np.array(` |
| D0-k1-1 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no commit of the merge names it (11 items in the group) |  |
| D0-k2-1 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no commit of the merge names it (11 items in the group) |  |
| D0-s1-02 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no one pull request holds most of the lines |  |
| D0-s1-03 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no one pull request holds most of the lines |  |
| D0-s3-02 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no one pull request holds most of the lines |  |
| D12-k2-3 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: its commit also names other ids (da25b3c3ed); no removed line inside a cited function |  |
| D14-k2-C2 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: its commit also names other ids (da25b3c3ed); no removed line inside a cited function |  |
| D17-k2-5 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: commits naming only this id change tests or records only |  |
| D17-k2-6 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: its commit also names other ids (da25b3c3ed); no removed line inside a cited function |  |
| D2-k3-2 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: its commit also names other ids (da25b3c3ed); no removed line inside a cited function |  |
| D2-s3-06 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no one pull request holds most of the lines |  |
| D7-s2-06 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: no one pull request holds most of the lines |  |
| D9-k1-1 | R12-SEAM-solver-objective | #4952 | undecided | #4354 | undecided: its commit also names other ids (da25b3c3ed); no removed line inside a cited function |  |
| D17-k1-D3 | R12-SEAM-solver-publish | #4807 | undecided | #1887 | undecided: its commit also names other ids (b77631ceeb, 9b02fb8330); no removed line inside a cited function |  |
| D2-k3-1 | R12-SEAM-solver-publish | #4807 | undecided | #1887 | undecided: its commit also names other ids (9b02fb8330); no removed line inside a cited function |  |
| D2-k3-4 | R12-SEAM-solver-publish | #4807 | undecided | #1887 | undecided: its commits propose different causes #3358, #63 |  |
| D2-k3-5 | R12-SEAM-solver-publish | #4807 | undecided | #1887 | undecided: its commit also names other ids (9b02fb8330); no removed line inside a cited function |  |
| D14-k2-D5 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-1 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (68a8cb9421, 34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-11 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-12 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-17 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-27 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-28 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-29 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-30 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-k1-9 | R12-SEAM-structure-counters | #4918 | undecided | #4301 | undecided: its commit also names other ids (34dbfaaa74); no removed line inside a cited function |  |
| D7-s1-01 | R12-SEAM-structure-counters-F | #4935 | undecided | #1838 | undecided: its commit also names other ids (46c7e720e5); no removed line inside a cited function |  |
| D7-s1-02 | R12-SEAM-structure-counters-F | #4935 | #1838 | #1838 | hunks inside the functions the finding cites, on the commit(s) naming this id | tests/structure.py:3431 `for p in a.posonlyargs + a.args + a.kwonlyargs:` |
| D7-s1-03 | R12-SEAM-structure-counters-F | #4935 | undecided | #1838 | undecided: no commit of the merge names it (7 items in the group) |  |
| D7-s1-04 | R12-SEAM-structure-counters-F | #4935 | undecided | #1838 | undecided: no commit of the merge names it (7 items in the group) |  |
| D7-s1-05 | R12-SEAM-structure-counters-F | #4935 | #1851 | #1838 | hunks inside the functions the finding cites, on the commit(s) naming this id | tools/audit/archscore/metrics/footprint.py:203 `if a.kwarg and READ_KW_KEYS:` |
| D7-s1-06 | R12-SEAM-structure-counters-F | #4935 | undecided | #1838 | undecided: its commit also names other ids (c3b76bfd53); no removed line inside a cited function |  |
| D14-k1-14 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: its commit also names other ids (390acbc438); no removed line inside a cited function |  |
| D14-k2-A2 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: its commit also names other ids (c5ed567e82, 390acbc438); no removed line inside a cited function |  |
| D14-k2-A3 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: its commit also names other ids (c5ed567e82, 390acbc438); no removed line inside a cited function |  |
| D14-k2-B3 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: its commit also names other ids (c5ed567e82, 390acbc438); no removed line inside a cited function |  |
| D14-k2-B4 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: commits naming only this id change tests or records only |  |
| D14-k2-B5 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: its commit also names other ids (390acbc438); no removed line inside a cited function |  |
| D14-k2-D6 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: its commit also names other ids (390acbc438); no removed line inside a cited function |  |
| D3-s1-01 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D3-s3-02 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D3-s3-03 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D3-s3-04 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D3-s3-05 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D9-s3-03 | R12-SEAM-test-barriers | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D14-k1-12 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (24a8d21fa8, 085abdd97a, e6db998dc7); no removed line inside a cited function |  |
| D14-k2-D1 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (e6db998dc7); no removed line inside a cited function |  |
| D14-k2-D2 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (085abdd97a, e6db998dc7); no removed line inside a cited function |  |
| D14-k3-1 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (e6db998dc7); no removed line inside a cited function |  |
| D14-k3-2 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (e6db998dc7); no removed line inside a cited function |  |
| D9-k3-1 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (766c6c0758); no removed line inside a cited function |  |
| D9-k3-2 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (24a8d21fa8, 766c6c0758); no removed line inside a cited function |  |
| D9-k3-4 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: its commit also names other ids (766c6c0758); no removed line inside a cited function |  |
| D9-k3-5 | R12-SEAM-test-gates | #4817 | undecided | #3837 | undecided: commits naming only this id change tests or records only |  |
| D3-s1-04 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D3-s2-01 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: commits naming only this id change tests or records only |  |
| D3-s3-01 | R12-SEAM-test-gates-F | #4924 | #1810 | #1834 | hunks inside the functions the finding cites, on the commit(s) naming this id | tests/mutation_table.py:314 `raw = line.encode()` |
| D9-s3-02 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D9-s3-04 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: commits naming only this id change tests or records only |  |
| D9-s3-05 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D9-s3-06 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: no commit of the merge names it (9 items in the group) |  |
| D9-s3-07 | R12-SEAM-test-gates-F | #4924 | #3825 | #1834 | hunks inside the functions the finding cites, on the whole merge (no commit names this id) | tests/cycle_lane.py:273 `_C["yield"] - y0, _C["calls"] - c0))` |
| D9-s3-08 | R12-SEAM-test-gates-F | #4924 | undecided | #1834 | undecided: commits naming only this id change tests or records only |  |
| D6-s6-12 | R12-TEXT-act-wrong-first | #4918 | undecided | #4352 | undecided: no commit of the merge names it (6 items in the group) |  |
| D6-s4-01 | R12-TEXT-card | #5019 | undecided | original | undecided: its commit also names other ids (d4e38a0b2d); no removed line inside a cited function |  |
| D5-s5-03 | R12-TEXT-comments-tests | | open, no repair merged | | | |
| D5-s5-06 | R12-TEXT-comments-tooling | | open, no repair merged | | | |
| D14-k2-D4 | R12-TEXT-docs-setup |  | undecided | #69 | undecided: recorded commit is on main but in no pull-request merge |  |
| D4-s2-03 | R12-TEXT-product-strings | #5019 | undecided | #4192 | undecided: no commit of the merge names it (11 items in the group) |  |
| D4-s2-06 | R12-TEXT-product-strings | #5019 | undecided | #4192 | undecided: no commit of the merge names it (11 items in the group) |  |
| D5-s5-05 | R12-TEXT-tools-stable | #4924 | undecided | #4518 | undecided: no commit of the merge names it (19 items in the group) |  |
| D5-s5-07 | R12-TEXT-tools-stable | #4924 | undecided | #4518 | undecided: no commit of the merge names it (19 items in the group) |  |
