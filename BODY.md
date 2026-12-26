Closes #4616, Closes #4621, Closes #4622, Closes #4623, Closes #4624, Closes #4625, Closes #4626, Closes #4627, Closes #4628, Closes #4629, Closes #4631.

Pin the previously unexercised self-test refusals across the 11 governance instruments, add the shared refusal mutant driver `tools/audit/seat/selftest_mutants.py` wired into `.github/workflows/governance.yml` (`mutant-driver-anchors`) and recorded in `tools/ci/selftest_closures.json`, and update `tools/audit/seat/r10_deeplink_mutants.py` to grade paired `X*` plants against their names and remove `RD8_insert_adjacent_html_built_href_driven_residual` from `GREEN` (updating its two texts) since #4935's `'every place that builds markup is listed'` check catches it.

## Head

76bdc70197dc919e1489dde94bd73622c3a6bcfd

## Mutation proof

`python3 -IB tools/audit/seat/selftest_mutants.py`: 35/35 mutants killed, `survivors/err=[]`:
- `merge_pr_head_moved` (`tools/audit/seat/merge_pr.sh`, #4616): `rc=1 fails=1` (`HEAD MOVED` refusal tested before approval, comment, or merge).
- `fold_wrong_round`, `fold_missing_nearest`, `fold_empty_mechanism`, `fold_sweep_unknown_class`, `fold_missing_beyond_finding`, `fold_inline_unresolved_ref`, `fold_class_enum_missing`, `fold_class_enum_bad_char` (`tools/audit/fold_ledger.py`, #4621): each `rc=1 fails=1` (`REFUSE:` prefix required so `KeyError` tracebacks cannot mask refusals).
- `dispatch_brief_unread_prompt` (`tools/audit/seat/agy_dispatch_brief.py`, #4622): `rc=1 fails=1` (`main()` tested on unreadable `PROMPT.md` commit).
- `compact_done_missing_corpus`, `compact_done_missing_hooks`, `compact_done_dead_daemon` (`tools/audit/seat/agy_compact_done.sh`, #4623): `rc=1` with `fails=4`, `fails=3`, `fails=2` (each preserves `compact-owed`).
- `ci_pause_skip_fork`, `ci_pause_unreadable_comments` (`tools/audit/seat/ci_pause.py`, #4624): each `rc=1 fails=1`.
- `ci_probe_push_unreadable`, `ci_probe_push_failed`, `ci_probe_dispatch_bad_workflow`, `ci_probe_bad_f_flag` (`tools/audit/seat/ci_probe.py`, #4625): `fails=2`, `1`, `1`, `1` (`do_dispatch` and `do_workflow_disable` share `Probe._check_workflow`).
- `cloud_dispatch_unknown_model`, `cloud_dispatch_reviewer_no_pr`, `cloud_dispatch_cirunner_bad_args`, `cloud_dispatch_unknown_role`, `cloud_dispatch_empty_cid`, `cloud_dispatch_no_repo_dir`, `cloud_dispatch_bad_id` (`tools/audit/seat/agy_cloud_dispatch.py`, #4626): each `rc=1 fails=1`.
- `text_ledger_plant_refusal`, `text_ledger_short_row`, `text_ledger_noclaim_verdict`, `text_ledger_unknown_kind` (`tools/audit/text_ledger.py`, #4627): each `rc=1 fails=1` (checks match `"   malformed "` lines rather than `"RESULT malformed=0"`).
- `plan_audit_ablate`, `plan_audit_stale_fork`, `plan_audit_instrument_mismatch` (`tools/audit/seat/plan_audit.py`, #4628): `rc=1` (`fails=1`, `1`, `0`).
- `worktree_gc_class_c_unpushed` (`tools/audit/worktree_gc.sh`, #4629): `rc=1 fails=3`.
- `scorecard_window_cancel` (`tools/audit/seat/scorecard.py` / `tools/audit/seat/scorecard_selftest.py`, #4631): `rc=1 fails=1`; `python3 -I tools/audit/seat/scorecard.py --self-test` kills `C window` (`WINDOW_CANCEL = 51`) and `C window lower` (`WINDOW_CANCEL = 49`) among all internal mutants.
- `python3 -IB tools/audit/seat/r10_deeplink_mutants.py --self-test`: `626 checks, 0 failed` (verifies `bad_plants` grading of paired `X*` plants, `X31LT1_aliases_are_what_close_LT1` staying red, standalone `X*` plants, and `RD8_insert_adjacent_html_built_href_driven_residual` removed from `GREEN`).

## Null control

- `python3 -IB tools/audit/seat/selftest_mutants.py --null`: all 11 unmutated target self-tests pass (`rc=0 fails=0` across `merge_pr`, `fold_ledger`, `agy_dispatch_brief`, `agy_compact_done`, `ci_pause`, `ci_probe`, `agy_cloud_dispatch`, `text_ledger`, `plan_audit`, `worktree_gc`, `scorecard`).
- `python3 -IB tools/audit/seat/selftest_mutants.py --self-test`: `103 checks, 0 failed`.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
