Implements Round 12 group `R12-EVAL-CLOUD-TRANSCRIPTS` (card `E12-N-CLOUD-TRANSCRIPTS`, approved shape `ADR-R12-025`, source `dev/audit/yardstick/round12/EVALUATION.json` on `handoff/r12-evaluation` `15632f0f71`).

A cloud seat now publishes at exit only its own session's validated usage rows (`tokens.tsv`, no free text) and `session_yield.py`'s count-only `yield.json` (no refusal line text, commands, or workflow names) to `refs/heads/cloud-telemetry` through `cloud_dispatch.publish_tree_updates` (guarded by `ref_privacy.refusal`). The beat's `scorecard` row runs `token_ledger.py collect --cloud-repo <checkout> --cloud-yield-out <state>/scorecard/cloud-yield.json`, reading that ref in a scratch repository without mutating the host checkout's refs, so `round_metrics.py`'s `tokens` line (`tokens_per_change`) and `session_yield.py`'s cloud-class yield rows read once a cloud row lands in the window.

Repair round 1 (review at `65bbd929`):
- **The prompt no longer contradicts itself.** Each sentence of a rendered prompt that limits pushes (the reviewer's and the fixer's "push nothing else", the designer's and the design reviewer's "only to that ref", every role's closing "Never write to any branch except") names `refs/heads/cloud-telemetry`. A self-test reads the full rendered prompt of every role, plus the handoff, delta and after-a-revise variants.
- **The raw session id is never published.** `session_key` always returns `h-` and 16 hex digits of the id's SHA-256. That key is what the `session` column, `yield.json`, the path and the commit message carry. `publish_cloud` refuses when the raw id is found in the ref name, a path, the message or a file, and the validators and the collector accept the hashed form alone.
- **The two other notes, same seam.** A mail-shaped label is refused (`_MAIL_RE`; a model's `@<digits>`, `@latest` or `@default` suffix passes). `prune_refs.py` keeps `cloud-telemetry`, whose published counts have no other copy.
- `publish_cloud`'s unused `publish_fn` parameter is removed.

Repair round 2 (red `governance / instrument-self-tests` at `e463a13b97`): `token_ledger.py`'s self-test commit message `"init"` is now `"first"`. `tests/throwaway_git.py --check` reads `git` followed by the word `init` on one line as a raw `git init`; the fixture repositories themselves were already built with the shared helper. An `ALLOW` entry was the alternative and lost: it would excuse a line that needs no excuse.

Changes:
- `tools/audit/seat/token_ledger.py`: adds `CLOUD_TELEMETRY_REF = "cloud-telemetry"`, `_session_rows`, `project_dir` (canonical checkout project-dir slug owner), `session_key`, `validate_cloud_tsv`, `select_sessions`, `publish_cloud`, `fetch_cloud_telemetry`, `collect_with_status`, CLI subcommand `publish-cloud`, and `collect --cloud-repo / --cloud-ref / --cloud-yield-out`. Invalid or host-path-bearing entries are refused on publish and skipped on collect; unreadable remotes keep prior cloud rows and yield cache intact.
- `tools/audit/seat/session_yield.py`: tracks `t_last` in `read_file`; adds `validate_cloud_yield`, `cloud_counts` (count-only schema, no transcript text/refusal lines/workflow names), `load_cloud_yield`, `cloud_yield` merging and `refusal-count` lines in `report()` with `--since`/`--until` window filtering, and CLI options `--cloud-telemetry`, `--cloud-repo`, `--cloud-ref`.
- `tools/audit/seat/cloud_dispatch.py`: defines `CLOUD_TELEMETRY_REF` from `token_ledger.CLOUD_TELEMETRY_REF` and adds static `TELEMETRY_LINE` inside `_role_block(role)` before `SEAT_MARKER` (preserving `R11-PROMPT-CACHE` prefix invariance).
- `tools/audit/seat/beat_jobs.py` and `tools/audit/seat/beat_jobs_selftest.py`: reuses `token_ledger.project_dir` in `claude_projects` (removing duplicate `[^A-Za-z0-9]` grammar flagged by `agreement.mjs`) and passes `--cloud-repo` and `--cloud-yield-out` from `scorecard` to `token_ledger.py collect`, with check and mutant.
- `tools/audit/seat/ref_privacy.py`: registers `tools/audit/seat/token_ledger.py` in `PUSHERS` as `guarded` (delegates remote pushes to `cloud_dispatch.publish_tree_updates`, calls `ref_privacy.refusal`, and keeps its own `git push` calls inside self-test throwaway bare repos).
- `tools/audit/seat/INSTRUMENTS.md`, `tools/audit/seat/instruments/token_ledger.py.md`, `tools/audit/seat/instruments/session_yield.py.md`: updated command docs.

## Head

`0a7b4538e5e22483a66b5e5e9e11d05b6b99ec67`

It adds the one-word repair on a merge of `origin/main` into `e463a13b970d64afb8662c3239428e1ef10172b3`; the merge had no conflict.

Base: `d46b45d398089621ed95b75472d37d67034498f9` (merge base with `origin/main`).

## Mutation proof

Failing tests first: commit `2dc01978c8` holds this round's tests alone. On it `cloud_dispatch.py --self-test` fails 2 checks, `token_ledger.py --self-test --no-mutants` 7, `session_yield.py --self-test --no-mutants` 1 and `prune_refs.py --self-test` 1.

`mutant_run.py --probe --diff 65bbd929...HEAD`:
- `PROOF tools/audit/seat/token_ledger.py:399 LINE_REVERT: killed by tools/audit/seat/token_ledger.py, which the diff changed; green on the head and on an inert edit` (the published rows carrying the raw id again)
- `PROOF tools/audit/seat/prune_refs.py:443 LINE_REVERT: killed by tools/audit/seat/prune_refs.py, which the diff changed; green on the head and on an inert edit` (taken at `02aad201a9`; the file is unchanged since)

By hand, in a clone per mutant, taken at the fix commit (`cloud_dispatch.py` and `prune_refs.py` unchanged since): dropping the telemetry ref from the reviewer's, the fixer's, the designer's, the design reviewer's or the closing limit each fails `in every role's full rendered prompt, each sentence that limits pushes names the telemetry ref`; the unmutated clone passes.

In-tree mutants, all killed: `token_ledger.py --self-test` 18 (new: `cloud_raw_session_row`, `cloud_raw_key_returned`, `cloud_session_shape_dropped`, `cloud_mail_label_allowed`, `cloud_raw_id_scan_dropped`), `session_yield.py --self-test` 12 (new: `cloud_yield_raw_session_key`), and `beat_jobs.py --self-test`'s `scorecard_cloud_repo_dropped`.

Surviving mutants of this round's lines, none a behaviour the tests miss:
- `session_yield.py` `validate_cloud_yield`'s session-key test, reverted: equivalent, since the hashed shape already admits no `..`.
- `token_ledger.py` the `publish_tree_updates` call, reverted: equivalent, the message is the same text; `attempts=6` changes a retry count only.
- `token_ledger.py` `session_key`'s docstring, reverted: text.
- Deleting a `check(...)` call or fixture line inside a self-test: the test itself.

Repair round 2, the repair's own revert: `python3 -I tests/throwaway_git.py --check --ref <commit>` at the repair's parent (the same tree with `"init"`) -> `1 raw git init or clone site(s) refused`, naming `tools/audit/seat/token_ledger.py:845`; at the head -> `0 raw git init or clone site(s) refused`.

## Null control

- Before any cloud seat publishes to `refs/heads/cloud-telemetry`, `token_ledger.collect_with_status(..., cloud_repo=host_wt)` returns status `absent`, writes no `cloud-yield.json`, and `round_metrics.token_line` prints `seat classes with no ledger row: cloud;` (`token_ledger.py --self-test`).
- With `cloud_yield=None` (or absent `cloud-telemetry` ref), `session_yield.report` prints `sessions read local 1, cloud NO-READ`, `subagent files read local 1, cloud NO-READ`, and emits no `refusal-count` line (`session_yield.py --self-test`).
- Zero-usage cloud session publishes `yield.json` (`sessions: 1`) and header-only `tokens.tsv` (no fake `0` row).
- Sibling session text, refusal output lines, workflow script names, opinions, and host paths are absent from published blobs and commit messages; tampered remote entries are skipped without corrupting valid rows; unreadable remotes report `unread` and preserve prior cloud rows and `cloud-yield.json`.
- `session_yield.py` `--since` past `rec["t"]` and `--until` equal to `rec["t"]` exclude cloud records (`sessions read local 1, cloud 0`, `refusals 0`).

- Prompts: the unmutated clone passes the whole-prompt check that each of the five dropped mentions fails.
- Published bytes: the self-test searches the ref names and every path, blob and commit of the ref's history for the raw ids (none) and for the hashed keys (present), so an empty read would fail it.
- Prune: `cloud-telemetry-2` and `x/cloud-telemetry` are not kept by the new rule.

## Figures

- `python3 -I tests/throwaway_git.py --check` -> `throwaway_git: 0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`
- `python3 -I tests/throwaway_git.py --self-test` -> `throwaway_git self-test: 49 checks, 0 failed`
- `python3 -I tools/audit/seat/token_ledger.py --self-test` -> `token_ledger self-test: 68 passed, 0 failed`
- `python3 -I tools/audit/seat/session_yield.py --self-test` -> `session_yield self-test: 59 passed, 0 failed`
- `python3 -I tools/audit/seat/cloud_dispatch.py --self-test` -> `cloud_dispatch self-test: 262 checks, 0 failed`
- `python3 -I tools/audit/seat/beat_jobs.py --self-test` -> `beat_jobs self-test: 373 checks, 0 failed`
- `python3 -I tools/audit/seat/prune_refs.py --self-test` -> `SELF-TEST PASS (139 checks)`
- `python3 -I tools/audit/seat/ref_privacy.py --self-test` -> `ref_privacy self-test: 157 checks, 0 failed`
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 35 file(s) with a push site, 14 guarded, 922 line(s) added since d46b45d39808 judged, 0 refused`
- `python3 -I tools/policy/agreement_py.py --run` -> `AGREEMENT ok`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since d46b45d39808`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 tools/audit/archscore/score.py --diff origin/main HEAD` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 3 script(s) run, 41 scoped out.` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`)
- `env -u BASH_ENV PYTHONPATH=tests/hastub python3 tests/doc_claims.py` -> `ALL 478 checks PASSED`
- `tests/class_ratchet.py` -> `RESULT classes=23 controls_run=20 void=2 failed=0`
- `env -u BASH_ENV PYTHONPATH=tests/hastub python3 tests/entities.py` -> `ALL 3291 ENTITY CHECKS PASSED`
- `PREPR_SKIP_CLOSURES=1` and `PREPR_SKIP_CODE=1` used for `tools/pr/prepr.sh` (`closures-autofix` and CI cover closures and `tests/entities.py`).
- Domain enumeration, all refused in the self-tests: `validate_cloud_tsv` 26 invalid cases (the 12 of the first round, a home path in a label, 9 raw id shapes including a UUID, web-session forms, a 64-character id, a slashed id and near-misses of the hashed form, 4 mail shapes); `validate_cloud_yield` 15. `session_key` hashes the 9 raw shapes to 9 distinct keys, none containing its id.

## Red checks

- `governance / instrument-self-tests` (run 51476587257, job 159081538963, at `e463a13b97`), step "Refuse a throwaway git repository built without the shared helper": repaired here. Cause: a fixture commit message spelled `init` on a `git` line, which the check reads as a raw `git init`. The cheaper detector exists: `tools/pr/prepr.sh` step 6f runs the same `--check` (about 1 s), but `PREPR_SKIP_CODE=1` drops that step, and this branch's handoffs ran with it. No new detector is added: under that flag the command is run by hand, as here.
- The same job's step "Show the pre-PR self-check refusing its own fixtures": repaired here, same cause. `prepr.sh --self-test` runs the same check over a clone of the tree; it ended 626 passed, 2 failed, and both failures are that check's null control meeting the same line. The check exits 0 at `0a7b4538`; the whole step was not run again here, so CI confirms it.
- `code-scanning alert 85 (py/jinja2/autoescape-false)` (open on this pull request's earlier merge commit `d9d665ca30`, `tests/entities.py` line 15000): not from this diff, which does not touch that file. Main repaired the line in 711a6b59b8, and `0a7b4538` contains that commit. No cheaper detector is owed here: the line was main's.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


