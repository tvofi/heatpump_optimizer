# R12-TEXT-comments-tooling (G2) result
Base: `463533c559bff0b71d7bbfaf04ce4f56f1624565`
Code ref: `refs/heads/handoff-wip/r12-text-comments-tooling-agy` @ `12f88e80f0c62cc500dd3ad05c951a327ed5a567` (11 commits, each <=40 passages, 305 passages, 133 files).
Commits: `289a2c78b5` (35), `6718a5a4d8` (28), `b034262e2b` (31), `92ac94dc1a` (6), `588dbb6d36` (39), `e2feabdf87` (33), `7fb3451a68` (30), `528e60d813` (36), `bad8b38def` (37), `1e03b3f5e2` (27), `12f88e80f0` (3).
Bundle ref `refs/heads/handoff-wip/r13-tooling-bundle` is absent on origin (0 excluded); changed files in `tools/pr/` (9) and `tools/audit/seat/` (46) listed below.
`tools/pr/` (9): `app_comment.sh`, `app_push.sh`, `cancel_superseded.py`, `ci_predict.py`, `codeql_scope.py`, `lang_subsets.py`, `outside.py`, `preflight.sh`, `prepr.sh`.
`tools/audit/seat/` (46): `agy_sync_from_claude.py`, `beat_jobs.py`, `beat_jobs_selftest.py`, `beatd.py`, `body_push.sh`, `bottleneck_check.py`, `churn_guard.py`, `ci_pause.py`, `ci_predict_replay.sh`, `ci_probe.py`, `closeout.py`, `cloud_dispatch.py`, `cloud_relay.sh`, `content_guard.py`, `corpus_mirror.py`, `delivery_row.sh`, `failure_logs.sh`, `finder_overlap.py`, `gh_read.py`, `handoff_push.sh`, `handover_prompt.py`, `hooks/git_identity.py`, `hooks_setup.py`, `ledger.py`, `loop_ledger.py`, `merge_train.py`, `orchestrator_tick.py`, `owed_watch.py`, `plan_audit.py`, `plan_page.py`, `probe_bridge.py`, `prune_refs.py`, `r10_deeplink_mutants.py`, `r9_rc_bus_fetchhead.sh`, `record_row.py`, `resume_doc.py`, `review_carry.py`, `review_strength.py`, `roster_edit.py`, `roster_sync.py`, `round_metrics.py`, `session_yield.py`, `state_docs.py`, `tick_loop.sh`, `train.sh`, `wt_sync.sh`.
`TABLE.tsv`: 498 rows (`corrected`: 250, `cut`: 2, `already true at the base`: 63, `not reached`: 183); batches 1-4 from `971a06502cd8`, batches 5-10 reconciled from `git diff` (22 `not reached` updated, 150 hunk rows added, issue prose not re-verified).
Passage list absent (`not reached`): `#5771`, `#5772`, `#5773`, `#5781`, `#5785`, `#5789`, `#5791`, `R11` (`D5-s5-09`, `D5-s5-12`, `D5-s5-15`, `D5-s6-08`, `D5-s10-08`).
Other `not reached`: 74 markdown/policy/generated/YAML, 53 multi-line or <=40w prose, 2 runtime string literals, 1 file absent at base, 2 lead points.
a point for the lead: `#5515` (`D6-s7-15`) and `tools/replay/debug_replay.py` (`D5-k3-134`) were left untouched.
`python3 ast_check.py 463533c559bf 12f88e80f0c62cc500dd3ad05c951a327ed5a567` -> `rc=0` | `Checked 133 file(s): PASS` | `logs/ast_check.log`
`node tools/policy/rules_sync.mjs --check` -> `rc=0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync_check.log`
`node tools/policy/policy_lint.mjs --budgets` -> `rc=0` | `The working band applies to the five aggregate caps only; every per-file cap above is compared exactly. Re-record an aggregate down when it falls more than 500 below its cap, and on any reclassification.` | `logs/policy_lint_budgets.log`
`PYTHONPATH=tests/hastub python3 tests/closure.py selftest` -> `rc=0` | `ALL 188 closure shrink pins PASSED` | `logs/closure_selftest.log`
`PYTHONPATH=tests/hastub python3 tests/structure.py` -> `rc=0` | `STRUCTURE RATCHET PASSED` | `logs/structure.log`
`env -u PYTHONDONTWRITEBYTECODE PYTHONPATH=tests/hastub python3 tests/entities.py` -> `rc=0` | `ALL 3527 ENTITY CHECKS PASSED` | `logs/entities.log`
Notes: all 6 checks ran detached at `nice -n 18` on Python 3.14.11; `logs/entities.log` scrubbed `<repo>`, `<tmp>`, `<work>`, `<home>` prefixes.
Files: `RESULT.md`, `TABLE.tsv`, `ast_check.py`, `logs/{ast_check,rules_sync_check,policy_lint_budgets,closure_selftest,structure,entities}.{log,rc}`.
