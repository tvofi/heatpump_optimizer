VERDICT: INCOMPLETE
head=ac80e01d5ca835bc3cd1f8157ad88eebb549fcfc
main=ab7f45c2ad693af71ac60614e56cfc76a5e91581
tree=ce69c976187bdd7b7645e6c7735f288183ff939c

Planned commands (rc or NOT RUN):
  beat-job-rows rc=1 seconds=71
  throwaway-git-selftest rc=0 seconds=0
  throwaway-git-check rc=0 seconds=0
  ci-shards rc=0 seconds=0
  prepr-selftest NOT RUN
  doc-claims NOT RUN
  reach-root NOT RUN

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

