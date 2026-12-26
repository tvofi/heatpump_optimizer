Fix review: merge fe39ece68414a81d92d21b2bced6230bc0b520a2

Round 3, reviewing the `origin/main` (`d8f38327b87267b91f14ac81d5583ce166e986e0`) merge at `fe39ece68414a81d92d21b2bced6230bc0b520a2` (`330d9deca0c159d74729bff24a84acd829ecdc6f..fe39ece68414a81d92d21b2bced6230bc0b520a2`), resolving the sole Round-2 block (`conflict` in `probe/pre-text-comments-tooling-tools-330d9dec-local` at `eb90095d9bfdc5b151d9b5d50d6716a71e6ec845`), and checking the branch diff against `origin/main`.

## Merge and conflict resolution

1. `git merge-tree --write-tree origin/main fe39ece68414a81d92d21b2bced6230bc0b520a2` exits `0` (tree `34c707eea3e2d310929cba541f45d4d21bfd073e`).
2. Only `tools/audit/seat/r10_deeplink_mutants.py` overlapped between `cf72e91a175..330d9deca0` and `330d9deca0..fe39ece684`:
   - `tools/audit/seat/r10_deeplink_mutants.py`: keeps `origin/main`'s updated `X25`/indent/`ACT` definitions and this branch's `#2452` comment edits. Matches `origin/main` as a Python AST with docstrings stripped, diff vs `origin/main` is comment-only, and `python3 -I tools/audit/seat/r10_deeplink_mutants.py --self-test` exits `0` (`615 checks, 0 failed`).
   - `tools/ci/selftest_closures.json`: keeps `origin/main`'s `57602b4ec8` additions (`tools/audit/seat/content_guard.py`) while dropping only the 12 lines referencing the two dead scripts deleted in `e5f88abab7` (`tools/audit/seat/codeql-triage-poll.sh` and `.claude/workflows/web-decomp-stage.js`). `python3 -I tools/ci/selftest_scope.py static` exits `0` (`144 gated step(s), 0 problem(s)`) and `python3 -I tools/ci/selftest_scope.py --self-test` exits `0`.
   - `dev/archive/README.md`: clean merge combining `origin/main`'s `rulings-spent-2026-12.md` entry with the branch's `dev/programme/register/audit-2026-09.md` link update.

## What holds vs `origin/main`

- Product code untouched: `git diff --name-only origin/main fe39ece68414a81d92d21b2bced6230bc0b520a2 -- custom_components/` is empty.
- Unchanged version/release/claim files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main`.
- Code equivalence & syntax: all 100 remaining Python files edited in `cf72e91a175..330d9deca0` still match `cf72e91a175` as docstring-stripped ASTs (`tools/audit/archscore/metrics/common.py` is unchanged vs `330d9deca0`). Across all non-deleted files changed vs `origin/main`, `bash -n` passes on all 19 `.sh` files, `node --check` passes on all 10 `.js`/`.mjs` files, and `py_compile` passes on all 112 `.py` files.
- Policy, claims, and self-tests passing at `fe39ece68414a81d92d21b2bced6230bc0b520a2`:
  - `node tools/policy/policy_lint.mjs`: `0 error(s) across 58 policy file(s)` (exit `0`).
  - `node tools/policy/policy_lint.mjs --budgets`: exit `0`.
  - `node tools/policy/rules_sync.mjs --check` (`RULES-SYNC ok`) and `--self-test` (`21 passed, 0 failed`).
  - `node tools/policy/fragments_sync.mjs --check` (`FRAGMENTS ok`).
  - `node tools/policy/check-wave-script.mjs` (`329 passed, 0 failed`).
  - `node tools/policy/brief_lint.mjs` (`0 error(s) across 43 file(s)`).
  - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` (`claims hygiene: origin/main ok`).
  - `tools/audit/carry_audit.py --self-test` (`468 checks, 0 failed`), `tools/audit/seat/agy_sync_from_claude.py --self-test` (`19 checks, 0 failed`), `tools/audit/seat/review_carry.py --self-test` (`49 checks, 0 failed`), `tools/audit/archscore/gate.py --self-test` (`all cases pass`), `tools/audit/text_ledger.py --self-test` (`27 checks, 0 failed`), `tools/merge/ledger_merge.py --self-test` (`all passed`).
  - `tools/pr/ci_predict.py --base origin/main` fast arms (`orphans`, `layout`, `privacy`, `wiring`, `agreement`) predict no reds.
  - `git diff --check origin/main fe39ece68414a81d92d21b2bced6230bc0b520a2` exits `0`.
- Privacy scan: `python3 -I tools/audit/seat/ref_privacy.py --check --ref fe39ece68414a81d92d21b2bced6230bc0b520a2` (`38 file(s) with a push site, 14 guarded, 4092 line(s) added since d8f38327b872 judged, 0 refused`), `ref_privacy.py guard`, `ref_privacy.py body-lines`, and diff scan for absolute home directory paths or local usernames return `0` hits.

## Notes (non-blocking)

1. Note: `tools/audit/seat/row_position.py` and `tools/audit/seat/run_twins.py` (from stacked base `cf72e91a175`, noted in rounds 1 and 2) trigger `INERT READS tests/entities.py`; repair is `ci_predict.py --apply-inert` or `closures-autofix` outside this comment half.
   Carry: dismissed: pre-existing at stacked base, handled by closures-autofix

2. Note: `python3 -I tools/audit/check_scopes.py --repo .` now passes `D5` (`s2: 4029u <= 4500`) after merging `origin/main` and fails only `D6` on one unclassified `.md` file under `tools/policy/` added by `platform-rules` (`56d84b42b4`) in stacked base `cf72e91a175` (pre-existing relative to `R12-TEXT-comments-tooling-tools`). Note that `governance.yml` `self-tests-outside-seat` runs `check_scopes.py --self-test --repo .` when `tools/policy/*.mjs` or `text_ledger.py` change, so classifying that `tools/policy/` `.md` file in `dev/audit/config/scopes.json` is needed if this batch merges directly to `origin/main`.
   Carry: dismissed: pre-existing at stacked base, outside this comment half
