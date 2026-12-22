Add D14's GitHub and Actions reading arm (`dev/audit/harnesses/r12_d14_gh_inputs.py`) and name it in `dev/governance/dimensions/D14.md` so the D14 finder seat reads the 7 input rows that round 11's `D14.M3` and `D14.M4` lacked from an out-of-tree JSON file (`--out`, conventionally d14-gh-inputs) without reading GitHub directly. `tests/closures.json` adds the two `inert_reads` entries predicted by `tools/pr/ci_predict.py --apply-inert` (`tests/class_ratchet.py`, `tests/harness_headers.py`).

Touches `dev/governance/**` (`dev/governance/dimensions/D14.md`): policy, codeowner, and mandate review applies. `dev/governance/config/policy_budgets.json` is unchanged (`D14.md` is 34/35 lines, 453/472 tokens). `gates_finders` is false; round-12 finders use it within round 12 once it lands (owner ruling tvofi, 2026-12-20, on round 11's coverage gaps from round 11's `REPORT.json` files).

The 7 rows (schema `r12-d14-gh-inputs/v1`): `N-postreview-merge-red` (recarry merges and paginated check-runs at merge vs parent 1, separating `nightly-status`), `N-approval-rebuy` (merged PR verdict patch-ids via `git patch-id --stable` against `merge_parent1`), `N-gate-yield` (blocked/merge verdict population across PR reviews and issue comments, out-of-grammar lines separated), `N-p2b-assembly-reader` (main push-run history for `ci.yml` and `tests.yml` with `name_mismatch` flagged), `N-dispatch-overreach` (`workflow_dispatch` runs and per-job runner minutes reusing `r10_rca_flush_dispatch.py`), `N-orphaned-handoff` (origin `handoff/*` and `handoff-body/*` refs vs open/closed PRs and local ancestry), and `N-livehead-operator-cancel` (`ci.yml` run attempts and cancelled-job annotations reusing `livehead_cancels.py`). Every `gh` call passes `tools/audit/seat/gh_read.py`'s `is_read` and bounded `retry`/`gh_wait` with explicit `page=N` pagination (never `--paginate`); slices reaching GitHub's 1000-run cap fail closed into `not_reached` and `errors`. Verdict parsing reads `.claude/workflows/web-fix-wave.js`'s `VERDICT_RE` directly as a single source of truth.

## Head

`8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7` (base `a8912b46825f7ab650b45c172e1630d8f8c82538`)

`PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh <body-file>` at `8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7` (earlier run at `fd5a9b3f2ab1` printed `REFUSE throwaway git` on line 1001, fixed by switching `_git_init_fixture` to `tests/throwaway_git.py`'s `throwaway_git_init`):

- `ok gate mode [1s] MODE: SCOPED`
- `ok policy_lint [129s] FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`
- `ok mutants [416s] MUTANTS ok`
- `ok rules_sync [0s] RULES-SYNC ok: every generated rule is the generated form of its source`
- `ok fragments [2s] FRAGMENTS ok: 13 canonical fragment(s)`
- `ok hooks [11s] HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`
- `ok codeowners_gap [4s] RESULT uncovered_files=0 count`
- `ok machinery ratchet [60s] ok nonproduction_merges 399 <= 454 + band 5; ok churn_per_kilo_product_lines 14764 <= 34898 + band 3636; ok target nonproduction_merges 399 <= 406 + band 5`
- `skip brief_lint no pinned path changed, so CI's briefs job reads this head's copy`
- `ok field coverage [714s] FIELD COVERAGE ok`
- `ok agreement lane [44s] AGREEMENT ok`
- `ok register check [2s] fold_ledger: 0 violation(s)`
- `ok temp paths [2s] tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since a8912b46825f`
- `ok ref privacy [2s] ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1640 line(s) added since a8912b46825f judged, 0 refused`
- `ok shell hazard [1s] no shell hazard on an added tools/**/*.sh line`
- `ok inline walks [3s] every inlined repo_root walk matches the canonical helper`
- `ok wave-script [1s] 310 passed, 0 failed`
- `ok no version edit [0s]`
- `ok claim files [0s] byte-identical to origin/main`
- `ok claims hygiene [1s] claims hygiene: a8912b46825f7ab650b45c172e1630d8f8c82538 ok`
- `skip closures PREPR_SKIP_CLOSURES is set -- closures-autofix is the only check left`
- `ok ci predict [632s] CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen unless a changed file's own self-test makes it)`
- `ok merged structure [57s] STRUCTURE RATCHET PASSED (tests/structure.py at 8930832a1d5e, HEAD merged with origin/main)`
- `skip diff mutants MUTANT_CMD unset -- set it to the group's self-test or features_block.py call (fixer.md step 2)`
- `skip no-copies the diff changes no .py under tests/ or custom_components/, so no test can newly share a production name`
- `ok layout guard [1s] layout: GUARD: 0 refusal(s) against a8912b46825f`
- `ok throwaway git [0s] throwaway_git: 0 raw git init or clone site(s) refused, 0 stale allow entries at HEAD`
- `ok pr-body [1s] PR-BODY: 0 error(s) ... -- no budget leaf raised over a8912b4682...8930832a1d`
- `ok figures [0s] FIGURES: 8 resolved, 0 not verified, 0 refused`
- `ok figure blocks [1s] figure_block verify: 0 stored block marker(s) refused`
- `ok carry [0s] CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s), at origin/handoff/audit-r11-roster 1b269844fb`
- `ok receipt 8930832a1d5e written for body_push.sh's Prepr: trailer`
- `ok receipt ref 2703403651ee655a7db80ef045a7c0221b7331cb-code-3e5676209a5e2da2bb88cc41e6d424aabb21795d written (lanes code)`
- `PRE-PR: 8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7 0000000000000000000000000000000 rc=0 elapsed=2091s`

## Mutation proof

Failing test first: before implementing the collectors (stubbed returns), `python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --self-test` printed `r12_d14_gh_inputs self-test: 23 checks, 16 failed`. After implementation it prints `r12_d14_gh_inputs self-test: 35 checks, 0 failed`.

`tools/audit/seat/mutant_run.py --spec` (10 single-edit mutants across core predicates in `dev/audit/harnesses/r12_d14_gh_inputs.py`, `--copy-tree`, `--cmd "python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --self-test"` at `8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7`; `mutant_run.py --diff` draws 0 mutants under `dev/`):

- `SURVIVED NULL` (baseline 3.5s)
- `KILLED M1_is_read_guard` (disabled `gh_read.is_read(argv)` refusal)
- `KILLED M2_cap_refusal` (disabled `total >= cap` check; first run survived via the partial-read fallback, then killed after asserting `total_count=1001 reaches listing cap 1000` in both CAP tests)
- `KILLED M3_truncated_total_count` (disabled `len(items) < expected_total` refusal)
- `KILLED M4_main_graded_exclusion` (stopped excluding `MAIN_GRADED_CHECKS` from `reddened_non_main`)
- `KILLED M5_rebuy_same_as_prev` (forced `same_as_prev = False`)
- `KILLED M6_out_of_grammar_drop` (disabled `VERDICT_PREFIX_RE` out-of-grammar routing)
- `KILLED M7_dispatch_landed_check` (forced `landed = True` in `lost_ledger_min`)
- `KILLED M8_orphan_skip_ancestor_query` (queried per-topic PRs even when `ancestor is True`)
- `KILLED M9_orphan_unknown_not_false` (reported missing local commit as `orphaned = False` instead of `None`)
- `KILLED M10_p2b_name_mismatch` (forced `name_mismatch = False`)

## Null control

Each collector carries an offline null control inside `python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --self-test`: inherited parent failure in `N-postreview-merge-red` (`reddened_by_merge == []`), changed patch-id `rev1->rev3` in `N-approval-rebuy` (`unchanged_rebuy_verdicts == 0`), out-of-window verdict excluded in `N-gate-yield`, `tests.yml` exact title in `N-p2b-assembly-reader` (`name_mismatch == False`), `mutation-ledger-push` success in `N-dispatch-overreach` (`lost_ledger_min == 0.0`), zero refs in `N-orphaned-handoff` (`orphaned_count == 0`), and `live=False` / `by=@github-actions[bot]` in `N-livehead-operator-cancel` (`0` in class).

Baseline `origin/main` (`a8912b46825f7ab650b45c172e1630d8f8c82538`): `dev/audit/harnesses/r12_d14_gh_inputs.py` does not exist; `dev/governance/dimensions/D14.md` is 35/35 lines and 472/472 tokens (`node tools/policy/policy_lint.mjs dev/governance/dimensions/D14.md`: `TOTAL: 0 error(s) across 1 policy file(s)`).

`Architecture score: dS +0.0000 NULL` (`python3 tools/audit/archscore/score.py --diff origin/main`).

## Figures

- `python3 -I dev/audit/harnesses/r12_d14_gh_inputs.py --self-test` -> `35 checks, 0 failed`
- `node tools/policy/policy_lint.mjs dev/governance/dimensions/D14.md` -> `TOTAL: 0 error(s) across 1 policy file(s)`
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- `python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 -I tools/pr/ci_predict.py --base origin/main` -> `no closures, fast, governance or instrument red predicted against a8912b46825f`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `0 refused, 0 stale allow entries at HEAD`
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` -> `0 refused`

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Touches `dev/governance/**` (`dev/governance/dimensions/D14.md`): policy, codeowner, and mandate review applies. `dev/governance/config/policy_budgets.json` is unchanged (`D14.md` is 34/35 lines, 453/472 tokens). Pending owner approving review at merge (owner ruling tvofi, 2026-12-20, on round 11's coverage gaps from round 11's `REPORT.json` files, relayed by the round-12 coordinator).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
