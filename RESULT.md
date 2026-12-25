VERDICT: FAIL
Heads: first run at ac80e01d5ca835bc3cd1f8157ad88eebb549fcfc (checkout under test); second run at b938b862680b357cd56988adad55349dd6ca837a (tools head moved, NOTE via comms).
Second run at b938b862680b357cd56988adad55349dd6ca837a, the steps that import or run selftest_wiring.py, plus its own self-test and check:
  b938 beat-job-rows rc=1 seconds=74
  b938 selftest-wiring-self-test rc=0 seconds=0
  b938 selftest-wiring-check rc=0 seconds=59
  b938 reach-root rc=1 seconds=67

## b938 beat-job-rows: FAIL lines with the 3 lines after
## b938 beat-job-rows: last 40 lines
    |   ok   mutant darwin_red_dropped killed by: darwin-selftest: a red self-test is one RED line naming it and its first FAIL line
    |   ok   mutant darwin_cwd_repo killed by: darwin-selftest: every self-test runs in the worktree, never the orchestrator's own checkout
    |   ok   mutant darwin_keep_state_dir killed by: darwin-selftest: the self-tests' env never carries this digest's HPO_STATE_DIR
    |   FAIL mutant darwin_wired_filter_dropped: its site appears 0 times
    |   ok   mutant darwin_remember_on_wt_fail killed by: darwin-selftest: a failed worktree add is UNREADABLE, releases the slot, and the tip is retried
    |   ok   mutant darwin_slot_take_ignored killed by: darwin-selftest: a slot-take that fails is UNREADABLE and runs nothing
    |   ok   mutant darwin_budget_ignored killed by: darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip
    |   ok   mutant darwin_cycle_follows_main killed by: darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip
    |   ok   mutant darwin_done_rerun killed by: darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip
    |   ok   mutant darwin_red_each_pass killed by: darwin-selftest: a cycle's RED lines are written once, when it completes
    |   ok   mutant darwin_py_isolated killed by: darwin-selftest: a .py self-test runs as CI's plain python3, never -I (which drops the script dir)
    |   ok   mutant red_carried_to_next_cycle killed by: darwin-selftest: a new cycle starts with an empty red list after a cycle that had REDs
    |   ok   mutant no_per_run_remember killed by: darwin-selftest: a pass killed partway keeps the runs it finished
    |   ok   mutant postmerge_relay_all killed by: postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else
    |   ok   mutant darwin_lease_not_released killed by: darwin-selftest: the heavy slot is held around a detached worktree the row makes and removes
    |   ok   mutant family_drops_designer_owed killed by: family: DESIGNER OWED matches tick-digest FAMILY regex
    |   ok   mutant verdict_case_sensitive killed by: designer-owed: reads VERDICT.md case-insensitively and flags missing designer dispatch
    |   ok   mutant verdict_ambig_takes_first killed by: designer-owed: case-colliding VERDICT.md and verdict.md is UNREADABLE, never silent
    |   ok   mutant designer_owed_always_fires killed by: designer-owed null: newer designer dispatch silences DESIGNER OWED
    |   ok   mutant designer_owed_strict_time killed by: designer-owed null: same-second designer dispatch silences DESIGNER OWED
    |   ok   mutant designer_owed_flags_approve killed by: designer-owed null: approve verdict owes no designer
    |   ok   mutant designer_owed_flags_seat_refused killed by: designer-owed null: seat-refused verdict owes no designer
    |   ok   mutant designer_owed_ignores_moved_design killed by: designer-owed null: design tip moved past revised sha owes no designer
    |   ok   mutant designer_owed_future_age_zero killed by: designer-owed: future verdict commit time prints age unknown, never 0
    |   ok   mutant designer_owed_ls_remote_ignored killed by: designer-owed: failed ls-remote is UNREADABLE
    |   ok   mutant designer_owed_closed_kept killed by: designer-owed null: done group in roster owes no designer
    |   ok   mutant designer_owed_ref_ambig_ignored killed by: designer-owed: case-colliding design-verdict refs is UNREADABLE, never silent
    |   ok   mutant designer_owed_vct_unread_ignored killed by: designer-owed: unreadable verdict commit time is UNREADABLE
    |   ok   mutant pr_unowned_future_fire killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_skip_ignored killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_train_ignored killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_truncated_ignored killed by: pr-unowned: truncated gh pr list (300 items) is UNREADABLE
    |   ok   mutant pr_unowned_fire_missing_clean killed by: pr-unowned: missing fire_ledger is UNREADABLE, never clean
    |   ok   mutant pr_unowned_gh_rc_clean killed by: pr-unowned: failed gh pr list is UNREADABLE
    |   ok   mutant carry_base_recheck_no_pin killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_keeps_marked killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_group_id_matched killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_log_rc_clean killed by: carry-base-recheck: failed git log is UNREADABLE
    |   ok   mutant carry_base_recheck_item_key_dropped killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    | beat_jobs self-test: 377 checks, 1 failed

## b938 reach-root: FAIL lines with the 3 lines after
## b938 reach-root: last 40 lines
    | r12_refusal_reach: rev b938b862680b357cd56988adad55349dd6ca837a
    | REFUSED tool=tools/audit/seat/beat_jobs.py: not green unmutated (null rc 1, logged rc 1)

=== First run (ac80e01d) ===
head=ac80e01d5ca835bc3cd1f8157ad88eebb549fcfc
main=ab7f45c2ad693af71ac60614e56cfc76a5e91581
tree=ce69c976187bdd7b7645e6c7735f288183ff939c

Planned commands (rc or NOT RUN):
  beat-job-rows rc=1 seconds=71
  throwaway-git-selftest rc=0 seconds=0
  throwaway-git-check rc=0 seconds=0
  ci-shards rc=0 seconds=0
  prepr-selftest rc=124 seconds=2400
  doc-claims rc=0 seconds=415
  reach-root rc=1 seconds=63

Not asked (orchestrator NOTE, comms, this round): tools/audit/seat/batch_build_selftest.py; governance step 'Refuse a self-test read set the committed table misses'; governance step 'Refuse a detached self-test whose status no step read'. Named here, not run.
Governance step conditions (steps.scope.outputs) were not read: each named step ran unconditionally.
Self-test rule 1 applied: PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES unset for the prepr.sh self-test, so the owner's scoped export was not applied to it.
The pre-PR self-check step only collects the prepr background run; that run is the prepr-selftest command above.
Self-tests print planted FAIL lines on purpose; those lines are left out of the FAIL listing below and not counted.
The body-lint red-history check was not read here (boxlint).

## beat-job-rows: FAIL lines with the 3 lines after
## beat-job-rows: last 40 lines
    |   ok   mutant darwin_red_dropped killed by: darwin-selftest: a red self-test is one RED line naming it and its first FAIL line
    |   ok   mutant darwin_cwd_repo killed by: darwin-selftest: every self-test runs in the worktree, never the orchestrator's own checkout
    |   ok   mutant darwin_keep_state_dir killed by: darwin-selftest: the self-tests' env never carries this digest's HPO_STATE_DIR
    |   FAIL mutant darwin_wired_filter_dropped: its site appears 0 times
    |   ok   mutant darwin_remember_on_wt_fail killed by: darwin-selftest: a failed worktree add is UNREADABLE, releases the slot, and the tip is retried
    |   ok   mutant darwin_slot_take_ignored killed by: darwin-selftest: a slot-take that fails is UNREADABLE and runs nothing
    |   ok   mutant darwin_budget_ignored killed by: darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip
    |   ok   mutant darwin_cycle_follows_main killed by: darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip
    |   ok   mutant darwin_done_rerun killed by: darwin-selftest: a pass starts no self-test past DARWIN_PASS_BUDGET_S; the next pass resumes the same tip
    |   ok   mutant darwin_red_each_pass killed by: darwin-selftest: a cycle's RED lines are written once, when it completes
    |   ok   mutant darwin_py_isolated killed by: darwin-selftest: a .py self-test runs as CI's plain python3, never -I (which drops the script dir)
    |   ok   mutant red_carried_to_next_cycle killed by: darwin-selftest: a new cycle starts with an empty red list after a cycle that had REDs
    |   ok   mutant no_per_run_remember killed by: darwin-selftest: a pass killed partway keeps the runs it finished
    |   ok   mutant postmerge_relay_all killed by: postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else
    |   ok   mutant darwin_lease_not_released killed by: darwin-selftest: the heavy slot is held around a detached worktree the row makes and removes
    |   ok   mutant family_drops_designer_owed killed by: family: DESIGNER OWED matches tick-digest FAMILY regex
    |   ok   mutant verdict_case_sensitive killed by: designer-owed: reads VERDICT.md case-insensitively and flags missing designer dispatch
    |   ok   mutant verdict_ambig_takes_first killed by: designer-owed: case-colliding VERDICT.md and verdict.md is UNREADABLE, never silent
    |   ok   mutant designer_owed_always_fires killed by: designer-owed null: newer designer dispatch silences DESIGNER OWED
    |   ok   mutant designer_owed_strict_time killed by: designer-owed null: same-second designer dispatch silences DESIGNER OWED
    |   ok   mutant designer_owed_flags_approve killed by: designer-owed null: approve verdict owes no designer
    |   ok   mutant designer_owed_flags_seat_refused killed by: designer-owed null: seat-refused verdict owes no designer
    |   ok   mutant designer_owed_ignores_moved_design killed by: designer-owed null: design tip moved past revised sha owes no designer
    |   ok   mutant designer_owed_future_age_zero killed by: designer-owed: future verdict commit time prints age unknown, never 0
    |   ok   mutant designer_owed_ls_remote_ignored killed by: designer-owed: failed ls-remote is UNREADABLE
    |   ok   mutant designer_owed_closed_kept killed by: designer-owed null: done group in roster owes no designer
    |   ok   mutant designer_owed_ref_ambig_ignored killed by: designer-owed: case-colliding design-verdict refs is UNREADABLE, never silent
    |   ok   mutant designer_owed_vct_unread_ignored killed by: designer-owed: unreadable verdict commit time is UNREADABLE
    |   ok   mutant pr_unowned_future_fire killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_skip_ignored killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_train_ignored killed by: pr-unowned: flags unheld PRs (#12 not masked by #120 or future stamp, draft #13 stale fire), skips held/skipped/train
    |   ok   mutant pr_unowned_truncated_ignored killed by: pr-unowned: truncated gh pr list (300 items) is UNREADABLE
    |   ok   mutant pr_unowned_fire_missing_clean killed by: pr-unowned: missing fire_ledger is UNREADABLE, never clean
    |   ok   mutant pr_unowned_gh_rc_clean killed by: pr-unowned: failed gh pr list is UNREADABLE
    |   ok   mutant carry_base_recheck_no_pin killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_keeps_marked killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_group_id_matched killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    |   ok   mutant carry_base_recheck_log_rc_clean killed by: carry-base-recheck: failed git log is UNREADABLE
    |   ok   mutant carry_base_recheck_item_key_dropped killed by: carry-base-recheck: emits each closed-at-base carry once, deduped, ignores marked/closed/group-id/absent
    | beat_jobs self-test: 377 checks, 1 failed

## prepr-selftest: FAIL lines with the 3 lines after
## prepr-selftest: last 40 lines
    |   ok   and the full case's line is byte-identical to the one it printed before the platform decision
    |   ok   and a skip-case diff still skips
    |   ok   and the skip case's line is byte-identical too
    |   ok   a KILL to the prepr leaves no recorder or recorder lane running behind it (the orphan the watchdog closes)
    |   ok   a TERM to the prepr alone ends it, its recorder and the recorder's lane at once, not when the recording finishes
    |   ok   a TERM to the prepr's process group ends it, its recorder and the recorder's lane
    |   ok   6b drives the scoped set through the --scripts-from lane runner
    |   ok   and makes no serial --single call beside it (the merge-base arm's failure)
    |   ok   6b records under the interpreter the resolution chose (the R9-FR-3/R9-WEB-5 arm)
    |   ok   and the recorder received that interpreter as $PYTHON
    |   ok   6b refuses an override that cannot parse the tree instead of recording under it
    |   ok   and the step's refusal names the venv build command
    |   ok   and nothing recorded under the refused interpreter
    |   ok   the fixture's origin/main is cut from a breached budget table, so its re-record runs on every host (the body_push block's precondition)
    |   ok   6d stays quiet on a comment in a selectable script (null control)
    |   ok   6d predicts entities' refusal of a new file in no closure and not on INERT
    |   ok   6d predicts UNDER-SCOPED for a new import from a file a closure lists
    |   ok   6d predicts no UNDER-SCOPED for an import inside a function, which runs only when called (null control)
    |   ok   6d predicts INERT READS for a new harness beside the ones a glob-reading script lists
    |   ok   --apply-inert writes the predicted entry, and the prediction then clears
    |   ok   and it writes the table in the layout closure.layout_errors accepts
    |   ok   --apply-inert leaves the table byte-identical where nothing is predicted (null control)
    |   ok   and 6d's step line names --apply-inert, not ci-autofix.md's wait, when every red is an INERT READS
    |   ok   6d reads no glob from three listed siblings that left INERT, which a glob never files there (R10-CI-LAYOUT-P1)
    |   ok   and predicts it from three listed INERT siblings, the same plant otherwise (null control)
    |   ok   6d predicts UNDER-SCOPED for a file an INERT edit takes out while the table lists it under inert_reads alone (r10-rca-inert-closure-recording)
    |   ok   and is quiet once the closure lists it, the INERT edit otherwise the same (null control)
    |   ok   6d refuses an UNDER-SCOPED INERT a new top-level import adds: the module runs in the recording's process (the import-edge arm, #3345)
    |   ok   --apply-inert writes no entry for the import-edge arm's INERT module, which it cannot clear: the prediction stands, its INERT_EXCEPT repair named
    |   ok   an UNDER-SCOPED prediction names --single for its scripts, not ci-autofix.md's wait (M3)
    |   ok   an UNCLASSIFIED prediction names the classification, a closure or INERT (M3)
    |   ok   and a quiet diff prints no repair (null control)
    |   ok   body_push refuses the probe head (a new harness, no inert_reads line) and pushes no body (M2)
    |   ok   and pushes it once --apply-inert's entry is committed
    |   ok   body_push pushes a head the predictor is quiet on (null control)
    |   ok   and refuses a checkout with no predictor rather than passing it silently
    |   ok   a topic with no handoff/<topic> is a result body, and the pr-body lint is not run on it (null control)
    |   ok   body_push refuses a PR body whose Forward-carry names no file and whose Friction does not parse, printing each ERROR, and pushes nothing (#2524)
    |   ok   and refuses the cloud harness's session-link line under Friction by the attribution arm alone, pushing nothing (R10-FLY-NO-FOOTERS)
    |   ok   and refuses a body whose Forward-carry the lint passes and carry_audit reads as unrouted, pushing nothing

## reach-root: FAIL lines with the 3 lines after
## reach-root: last 40 lines
    | r12_refusal_reach: rev ac80e01d5ca835bc3cd1f8157ad88eebb549fcfc
    | REFUSED tool=tools/audit/seat/beat_jobs.py: not green unmutated (null rc 1, logged rc 1)

