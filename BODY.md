Fixes `tools/audit/seat/round_metrics.py` for card `E12-ROUND-METRICS` (`R12-EVAL-ROUND-METRICS`, hot-file ordered with `R12-EVAL-COVERAGE-READ` on `round_metrics.py`; source `dev/audit/yardstick/round12/EVALUATION.json` at `15632f0f71`, plan `ADR-R12-025`).

Why:
- `round_baselines` passed Python's `BASELINE.pattern` (`\s*`) to `git grep -E`. On BSD/Apple git, `\s` matches literal `s`, so round 11 read `unexamined unread (no finder baseline recorded ...)` despite 1154 matching lines. Deriving `BASELINE_ERE = BASELINE.pattern.replace(r"\s", "[[:space:]]")` keeps one source of truth and passes valid POSIX ERE.
- `fetch_runs` truncated each pass at `JOB_FETCH_MAX = 400`, aborted the entire loop on the first per-run `ApiError` (leaving round 11's `OBJECTIVE.json` at `16 of 38` main runs uncached on run `49470039378` HTTP 502 across three passes), fetched PR runs before main push runs, ignored GitHub's 1000-run filtered search cap on `actions/workflows/ci.yml/runs`, and exited 0 even when notes indicated an incomplete ledger (which `beat_jobs.py` discards on stdout).
- Replaced `JOB_FETCH_MAX` with `_list_runs` (splits `created` ranges when a query hits `RUN_LIST_CAP = 1000`, with guards for servers ignoring `created` and >1000 runs in one second) and `_fetch_jobs` (orders concluded main push runs first, then other main push runs, then remaining CI runs; skips per-run `ghapi.ApiError` and `*ghapi.TRANSPORT` failures so the rest cache, retries failed runs once after the queue, leaves persistent failures uncached so readers report `unread` rather than partial values, and halts cleanly on `ghapi.RateLimited` after saving completed listings). `main(["produce", ...])` writes non-empty notes to stderr and exits 1 so `beat_jobs.py` surfaces partial ledgers.
- Reuses `CONCLUDED = ("success", "failure")` across `green_lines` and `_fetch_jobs`, and guards `_ghapi()`'s `sys.path` insertion on `ci_dir.is_dir()` so copied-file self-tests find `tools/ci/ghapi.py` cleanly.

Alternatives rejected:
- `git grep -P`: omitted because some git builds lack PCRE2; POSIX `[[:space:]]*` works under `-E` on both GNU and BSD/Apple git.
- Keeping `JOB_FETCH_MAX` or returning exit 0 on persistent failures: `beat_jobs.py` runs `scorecard` once per day (interval 86400 s, timeout 1800 s) and ignores stdout on exit 0, so both silently preserve partial ledgers.

## Head

03efb54c712f8995252a7c44bb09cb97f261a5f9 (merge-base and `origin/main` tip `a8912b46825f7ab650b45c172e1630d8f8c82538`, measured `2026-12-22T15:38:25Z`).

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff a8912b46825f7ab650b45c172e1630d8f8c82538...HEAD --mutant 'tools/audit/seat/round_metrics.py:330 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/round_metrics.py --self-test --no-mutants' --in-place`
-> `PROOF tools/audit/seat/round_metrics.py:330 LINE_REVERT: killed by tools/audit/seat/round_metrics.py, which the diff changed; green on the head and on an inert edit`

(`--copy-tree` exited 1 on the unedited head inside `mutant_run.py`'s archive copy, so `--in-place` was used as `mutant_run.py`'s header documents.)

`python3 -I tools/audit/seat/round_metrics.py --self-test` (ran on identical `tools/audit/seat/round_metrics.py` prior to the test-only amends)
-> `round_metrics self-test: ok (with mutants)` (all 62 built-in mutants killed, including `baselines posix`, `producer main priority`, `producer retry pass`, `producer per-run skip`, `producer per-run transport`, `producer rate limit stops`, `producer run cap split`, `producer ignore-filter guard`, `producer same-second guard`, and `producer cli exit 1`).

Targeted `mutant_run.py --spec --in-place` on the 12 behavioral mutants that survived the initial diff scan (after strengthening `resume_cases`):
- First 10/12 (`cap_1001`, `mid0_plus_2`, `inner_ab_off`, `inner_ab_gt`, `inner_ab_note`, `inner_lo_drop`, `sort_asc`, `sample_11`, `more_ge_10`, `more_gt_11`): `KILLED` (with `SURVIVED NULL`).
- Remaining 2/12 (`inner_hi_drop`, `inner_hi_plus2`) after adding the descending upper-half burst `(0..6, 10, 11, 12, 12)`: `KILLED` (with `SURVIVED NULL`) at `03efb54c712f8995252a7c44bb09cb97f261a5f9`.
- Two equivalent/benign diff-scan lines remain: `round_metrics.py:233 LINE_REVERT` (inlining `("success", "failure")` for `CONCLUDED`) and `round_metrics.py:548 CONST_SWAP` (`sys.path.insert(1, ...)` vs `0`).

## Null control

- Failing-test-first against unmodified `round_metrics.py`: `python3 -I tools/audit/seat/round_metrics.py --self-test --no-mutants` first crashed with `ghapi.ApiError: repos/o/r/actions/runs/1/jobs: HTTP 502 Server Error` (matching round 11 `OBJECTIVE.json`'s failure on run `49470039378`); once `fetch_runs` calls were wrapped in `chk()`, all 10 new cases failed while all 54 pre-existing cases passed.
- Baseline discovery with a round that has no baselines: `round_metrics.round_baselines(Path('.'), 99)` -> `([], [])` (so `unexamined` still reads `unread`).
- `git grep -h -E '"baseline_sha":[[:space:]]*"([0-9a-f]{7,40})"' origin/main -- dev/audit/rounds/round11/ | wc -l` -> `1154` (equal to `\s*` on Linux git 2.56.1; BSD/Apple git reads `0` with `\s*` per `dev/audit/yardstick/round12/EVALUATION.json`).
- In `round_metrics_selftest.py`, `"baseline_sha":s"444444444444"` is rejected while space, tab, and zero-whitespace forms match.

## Figures

- `python3 -I tools/audit/seat/round_metrics.py --self-test --no-mutants` -> `round_metrics self-test: ok (without mutants)` (66 cases at `03efb54c712f8995252a7c44bb09cb97f261a5f9`)
- `git grep -h -E '"baseline_sha":[[:space:]]*"([0-9a-f]{7,40})"' origin/main -- dev/audit/rounds/round11/ | wc -l` -> `1154`
- `python3 -I -c "import sys; from pathlib import Path; sys.path.insert(0, 'tools/audit/seat'); import round_metrics as rm; print(rm.round_baselines(Path('.'), 11), rm.round_baselines(Path('.'), 99))"` -> `(['92d38ecb640bd462f2e19c0814d0f0b7df1ee692'], []) ([], [])`
- `python3 -I tools/audit/seat/scorecard.py --self-test --no-mutants` -> `scorecard self-test: ok (without mutants)`
- `python3 -I tools/audit/seat/token_ledger.py --self-test --no-mutants` -> `token_ledger self-test: 32 passed, 0 failed`
- `python3 -I tools/audit/seat/loop_ledger.py --self-test --no-mutants` -> `loop_ledger self-test: 0 failed`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `python3 -I tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`
- `python3 -I tools/audit/seat/tmp_paths.py --check` -> `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 321b384aaaa8`
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-eval-round-metrics --commits HEAD --over a8912b46825f7ab650b45c172e1630d8f8c82538` -> exit 0
- `D=$(mktemp -d); python3 tests/closure.py select --diff a8912b46825f7ab650b45c172e1630d8f8c82538 --workdir "$D"; cat "$D/scope.txt"; rm -rf "$D"` -> `MODE: SCOPED -- 0 script(s) run, 44 scoped out.`
- `python3 tools/pr/ci_predict.py --base origin/main --body <BODY>` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against a8912b46825f (a data-file read is not seen)`
- `bash tools/pr/prepr.sh --body-check <BODY>` -> `pr-body ok: PR-BODY: 0 error(s)`, `carry ok: CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`, `figures ok: FIGURES: 9 resolved, 2 not verified, 0 refused`, `figure blocks ok: figure_block verify: 0 stored block marker(s) refused`, `ref_privacy (body) ok: no host identity in the body`
- `PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh <BODY>` (initial run on identical `round_metrics.py`, exited -1 at the 600 s shell timeout inside `ci_predict.py --record-self-tests` -> `owner_only_channel.py` -> `check_scopes.py`):
  `ok       body path`, `ok       merge-base`, `ok       receipt`, `ok       transport`, `ok       gate priority`, `ok       gate mode              [1s] MODE: SCOPED`, `ok       policy_lint`, `skip     mutants`, `ok       rules_sync`, `ok       fragments`, `ok       hooks`, `ok       codeowners_gap`, `ok       machinery ratchet`, `skip     brief_lint`, `skip     field coverage`, `ok       agreement lane`, `skip     register check`, `ok       temp paths`, `ok       ref privacy`, `ok       shell hazard`, `ok       inline walks`, `ok       pinned graders`, `skip     self-test`, `skip     wave-script`, `ok       no version edit`, `ok       claim files`, `ok       claims hygiene`, `skip     closures`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
