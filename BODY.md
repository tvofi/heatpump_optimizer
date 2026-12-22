Implements Round 12 group `R12-EVAL-CLOUD-TRANSCRIPTS` (card `E12-N-CLOUD-TRANSCRIPTS`, approved shape `ADR-R12-025`, source `dev/audit/yardstick/round12/EVALUATION.json` on `handoff/r12-evaluation` `15632f0f71`).

A cloud seat now publishes at exit only its own session's validated usage rows (`tokens.tsv`, no free text) and `session_yield.py`'s count-only `yield.json` (no refusal line text, commands, or workflow names) to `refs/heads/cloud-telemetry` through `cloud_dispatch.publish_tree_updates` (guarded by `ref_privacy.refusal`). The beat's `scorecard` row runs `token_ledger.py collect --cloud-repo <checkout> --cloud-yield-out <state>/scorecard/cloud-yield.json`, reading that ref in a scratch repository without mutating the host checkout's refs, so `round_metrics.py`'s `tokens` line (`tokens_per_change`) and `session_yield.py`'s cloud-class yield rows read once a cloud row lands in the window.

Changes:
- `tools/audit/seat/token_ledger.py`: adds `CLOUD_TELEMETRY_REF = "cloud-telemetry"`, `_session_rows`, `project_dir` (canonical checkout project-dir slug owner), `session_key`, `validate_cloud_tsv`, `select_sessions`, `publish_cloud`, `fetch_cloud_telemetry`, `collect_with_status`, CLI subcommand `publish-cloud`, and `collect --cloud-repo / --cloud-ref / --cloud-yield-out`. Invalid or host-path-bearing entries are refused on publish and skipped on collect; unreadable remotes keep prior cloud rows and yield cache intact.
- `tools/audit/seat/session_yield.py`: tracks `t_last` in `read_file`; adds `validate_cloud_yield`, `cloud_counts` (count-only schema, no transcript text/refusal lines/workflow names), `load_cloud_yield`, `cloud_yield` merging and `refusal-count` lines in `report()` with `--since`/`--until` window filtering, and CLI options `--cloud-telemetry`, `--cloud-repo`, `--cloud-ref`.
- `tools/audit/seat/cloud_dispatch.py`: defines `CLOUD_TELEMETRY_REF` from `token_ledger.CLOUD_TELEMETRY_REF` and adds static `TELEMETRY_LINE` inside `_role_block(role)` before `SEAT_MARKER` (preserving `R11-PROMPT-CACHE` prefix invariance).
- `tools/audit/seat/beat_jobs.py` and `tools/audit/seat/beat_jobs_selftest.py`: reuses `token_ledger.project_dir` in `claude_projects` (removing duplicate `[^A-Za-z0-9]` grammar flagged by `agreement.mjs`) and passes `--cloud-repo` and `--cloud-yield-out` from `scorecard` to `token_ledger.py collect`, with check and mutant.
- `tools/audit/seat/ref_privacy.py`: registers `tools/audit/seat/token_ledger.py` in `PUSHERS` as `guarded` (delegates remote pushes to `cloud_dispatch.publish_tree_updates`, calls `ref_privacy.refusal`, and keeps its own `git push` calls inside self-test throwaway bare repos).
- `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/instruments/token_ledger.py.md`, `tools/audit/seat/instruments/session_yield.py.md`: updated command docs.

## Head

346cf7c945f18b616640b1615ed4c3e7e0bdb0b1

Base: `a8912b46825f7ab650b45c172e1630d8f8c82538` (`origin/main`).

## Mutation proof

Failing tests were written and run first (all four exited 1 before implementation: `token_ledger.py --self-test --no-mutants`, `session_yield.py --self-test --no-mutants`, `cloud_dispatch.py --self-test`, `beat_jobs.py --self-test --no-mutants`).

`mutant_run.py --probe` revert proofs against `origin/main...HEAD`:
- `PROOF tools/audit/seat/cloud_dispatch.py:281 LINE_REVERT: killed by tools/audit/seat/cloud_dispatch.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/session_yield.py:1184 LINE_REVERT: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/session_yield.py:643 LINE_REVERT: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/session_yield.py:387 LINE_REVERT: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit`
- `PROOF tools/audit/seat/token_ledger.py:1144 LINE_REVERT: killed by tools/audit/seat/token_ledger.py, which the diff changed; green on the head and on an inert edit`

In-tree self-test mutants killed (all passing on the head):
- `token_ledger.py --self-test`: 13/13 killed (`cloud_class_check_dropped`, `cloud_sum_check_dropped`, `cloud_host_path_check_dropped`, `cloud_session_filter_dropped`, `cloud_tampered_not_skipped`, `cloud_yield_overwritten_on_unread`, plus the 7 pre-existing mutants).
- `session_yield.py --self-test`: 11/11 killed (`cloud_yield_sum_check_dropped`, `cloud_yield_bool_allowed`, `cloud_yield_window_ignored`, `cloud_yield_merge_dropped`, `cloud_yield_noread_zeroed`, plus the 6 pre-existing mutants).
- `beat_jobs.py --self-test`: `scorecard_cloud_repo_dropped` killed among 314 checks, 0 failed.

## Null control

- Before any cloud seat publishes to `refs/heads/cloud-telemetry`, `token_ledger.collect_with_status(..., cloud_repo=host_wt)` returns status `absent`, writes no `cloud-yield.json`, and `round_metrics.token_line` prints `seat classes with no ledger row: cloud;` (`token_ledger.py --self-test`).
- With `cloud_yield=None` (or absent `cloud-telemetry` ref), `session_yield.report` prints `sessions read local 1, cloud NO-READ`, `subagent files read local 1, cloud NO-READ`, and emits no `refusal-count` line (`session_yield.py --self-test`).
- Zero-usage cloud session publishes `yield.json` (`sessions: 1`) and header-only `tokens.tsv` (no fake `0` row).
- Sibling session text, refusal output lines, workflow script names, opinions, and host paths are absent from published blobs and commit messages; tampered remote entries are skipped without corrupting valid rows; unreadable remotes report `unread` and preserve prior cloud rows and `cloud-yield.json`.
- `session_yield.py` `--since` past `rec["t"]` and `--until` equal to `rec["t"]` exclude cloud records (`sessions read local 1, cloud 0`, `refusals 0`).

## Figures

- `python3 -I tools/audit/seat/token_ledger.py --self-test` -> `token_ledger self-test: 58 passed, 0 failed` (13/13 mutants killed) on `36c615ed50`; after `project_dir` extraction on `346cf7c945`: `python3 -I tools/audit/seat/token_ledger.py --self-test --no-mutants` -> `token_ledger self-test: 44 passed, 0 failed`
- `python3 -I tools/audit/seat/session_yield.py --self-test` -> `session_yield self-test: 56 passed, 0 failed` (11/11 mutants killed)
- `python3 -I tools/audit/seat/cloud_dispatch.py --self-test` -> `cloud_dispatch self-test: 261 checks, 0 failed`
- `python3 -I tools/audit/seat/beat_jobs.py --self-test` -> `beat_jobs self-test: 314 checks, 0 failed` on `36c615ed50`; after `project_dir` reuse on `346cf7c945`: `python3 -I tools/audit/seat/beat_jobs.py --self-test --no-mutants` -> `beat_jobs self-test: 190 checks, 0 failed`
- `python3 -I tools/audit/seat/ref_privacy.py --self-test` -> `ref_privacy self-test: 145 checks, 0 failed`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 35 file(s) with a push site, 14 guarded, 809 line(s) added since a8912b46825f judged, 0 refused`
- `python3 -I tools/policy/agreement_py.py --run` -> `RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=21.3` / `AGREEMENT ok`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since a8912b46825f`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`)
- `env -u BASH_ENV PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 476 checks PASSED`
- `tests/entities.py`: hit the 10-minute command timeout in this container (last output: `stamp` retry/backoff and `SyntaxWarning` fixtures); CI runs it in full.
- `PREPR_SKIP_CLOSURES=1` and `PREPR_SKIP_CODE=1` used for `tools/pr/prepr.sh` (`closures-autofix` and CI cover closures and `tests/entities.py`).
- Domain enumeration (`validate_cloud_tsv`, `session_key`, `validate_cloud_yield`): 12 invalid TSV cases (empty, wrong header, bad col count, wrong class, bad stamp, sum mismatch, negative tokens, space in model, private host path, public home path, bad telemetry, partial bad field) and 13 invalid yield JSON cases (extra key, missing key, schema!=1, wrong class, bool count, negative count, bad timestamp, unknown rule, bad refusal total, instrument-sum mismatch, untracked instrument, negative scope, traversal session_key), all refused in self-tests.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
