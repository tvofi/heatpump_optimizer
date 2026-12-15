Fix review: merge 98ee3e270cbd536607c8856580729208fc154c53

bus-nonce: 37436f68504f527e6d803fe454f0d119
Round: 2

An approving review from @tvofi is required before merge for `tools/audit/seat/session_yield.py` (`.github/CODEOWNERS:81`). This review does not block on it.

## Round 1 blocking findings resolved

Delta reviewed (`git diff 0793299943b80a6bbd31ab6828c4b8ca822f3896..98ee3e270cbd536607c8856580729208fc154c53`, 6 files, +359/-99) and full three-dot diff against merge-base `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac` (`origin/main...98ee3e270cbd536607c8856580729208fc154c53`, 16 files, +1276/-202):

1. **Cached Gemini token double-counting fixed (`tools/audit/seat/token_ledger.py:183-197`, `ev/adversarial_probes.txt`, `ev/selftests.txt`):**
   - `input_tokens = max(0, prompt - (cached or 0))` subtracts `cachedContentTokenCount` / `cached_content_token_count` from `promptTokenCount` / `prompt_token_count` and clamps at `0` for 100%-cached and over-cached records; `tokens = sum(d[k] for k in FIELDS)`.
   - Adversarial probe reproduces `{"promptTokenCount": 1000, "cachedContentTokenCount": 800, "candidatesTokenCount": 50, "thoughtsTokenCount": 20}` (`gemini-3-pro`): `input_tokens=200`, `output_tokens=70`, `cache_creation_input_tokens=0`, `cache_read_input_tokens=800`, `tokens=1070`, `telemetry=partial:absent=cache_creation_input_tokens`, and `tools/plan/group_costs.load_tokens` computes `0.00315`. Zero-cache null control (`cached_content_token_count=0`, `prompt_token_count=200`, `candidates_token_count=50`, `thoughts_token_count=20`) keeps `input_tokens=200`, `tokens=270`, `0.00275`; over-cached (`50` prompt, `80` cached) clamps `input_tokens=0`.
   - `--self-test` updated cleanly (`c1` `["local", "G-AGY", "fixer", "pro", "70", "40", "0", "50", "160"]`, `round_metrics.token_line` `2490`).

2. **Snake-case Gemini `usage_metadata` extraction fixed (`tools/audit/seat/token_ledger.py:156-198`, `ev/adversarial_probes.txt`):**
   - `_um_val()` and `_extract_usage()` extract `prompt_token_count`, `cached_content_token_count`, `candidates_token_count`, `thoughts_token_count`, and `cache_creation_input_tokens` across top-level, `step`, `metadata`, `message`, and `plannerResponse`, with empty `usage_metadata={}` emitting 0 rows (null control).

3. **All production and `main()` diff mutants killed (`ev/mutant_diff_*.txt`, `ev/mutant_probes.txt`):**
   - `mutant_run.py --copy-tree --diff 518e7d94ee78dc36bb6c9ffd598f2755d38f4cac...98ee3e270cbd536607c8856580729208fc154c53` leaves **0 production or `main()` survivors** across every changed instrument (`seat_gen.py`: 0 survivors `rc=0`; `ref_privacy.py`: 8 survivors all in `self_test()` lines 1447-1481, killing `245 CMP_BOUND` on 3-char names and `288 LINE_REVERT` on `CLASSES`; `plan_public.py`: 2 survivors in `self_test()` lines 164-167; `policy_reread_check.py`: 40 survivors in `self_test()`/`MUTANTS` lines 238-332; `token_ledger.py`: 51 survivors in `self_test()`/`MUTANTS` lines 419-612; `session_yield.py`: 71 survivors in `self_test()`/`MUTANTS` lines 471-812; `seat_gen_selftest.py`: test-only file).
   - All 5 PR-body `mutant_run.py --probe` checks print `PROOF` (`token_ledger.py:186 CONST_SWAP`, `ref_privacy.py:245 CMP_BOUND`, `seat_gen.py:132 GUARD_OFF`, `session_yield.py:355 STMT_DEL`, `policy_reread_check.py:102 GUARD_OFF`).

4. **Parser and pattern gaps closed (`ev/adversarial_probes.txt`):**
   - `tools/audit/seat/ref_privacy.py:186` matches `jetski/conversations` alongside `jetski/brain` and `antigravity/(brain|conversations)` (including URL-encoded forms and `refusal()`) while allowing tracked `.agents/` and `.claude/` paths.
   - `tools/audit/seat/seat_gen.py:34-37` `SESSION_RE` matches macOS helper binaries in space-containing `Google Antigravity.app` bundles outside `Contents/MacOS/` (`Contents/Resources/.../language_server_macos_arm64`, `Contents/Frameworks/Google Antigravity Helper*.app/Contents/MacOS/...`) while ignoring editor/shell arguments (`vim /Applications/Google Antigravity.app/...`).
   - `tools/audit/seat/session_yield.py:243,350-370` pairs parallel id-less `functionCall` / `functionResponse` parts FIFO per tool name via `collections.deque`, tracks `CORTEX_STEP_TYPE_*` edits, handles non-bash hook denials, background/exitless `unread`, and `--since`/`--until` boundaries.

## Verification & Evidence

- **Head & mergeability (`ev/pr_and_ci.txt`):**
  - PR `#4300` live head `98ee3e270cbd536607c8856580729208fc154c53`, merge-base `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`; `dev/governance/roles/` diff between merge-base and `origin/main` is empty.
  - `git merge-tree --write-tree origin/main 98ee3e270cbd536607c8856580729208fc154c53`: `32bc0958d222399a5e3d58cad529b7213f94ce03` (`LEDGER-MERGE: resolved tests/closures.json`, `rc=0`).
  - `merge_train.py classify 98ee3e270cbd536607c8856580729208fc154c53 --pr 4300 --stage verdict`: `GREEN ... pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced`.
  - All 22 `merge_train.py owed-reds` contexts (`gate`, `pr-contract / pr-contract`, `governance / instrument-self-tests`, `governance / policy-docs`, `governance / env-matrix`, `governance / wave-script`, `tests / mutation`, `tests / fast (3.14, 1..4/4)`, `tests / closures`, `tests / closure-scope`, `tests / coverage`, `tests / coverage-ratchet`, `tests / briefs`, `tests / browser`, `tests / arch-instrument`, `tests / typing`, `codeql / Analyze (*)` + `CodeQL`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `hassfest / hassfest`, `validate / validate-hacs`) are `completed / success`. Only `tests / nightly-status` (`152048679581`) failed (external/exempt, answered in PR body).
  - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: `0` changed lines.
- **Self-tests & merge-base null controls (`ev/selftests.txt`, `ev/null_controls_base.txt`):**
  - `token_ledger.py --self-test`: `40 passed, 0 failed`; `ref_privacy.py --self-test`: `145 checks, 0 failed`; `seat_gen.py --self-test`: `62 checks, 0 failed`; `session_yield.py --self-test`: `43 passed, 0 failed`; `policy_reread_check.py --self-test`: `33 checks, 0 failed`; `plan_public.py --self-test`: `all checks passed`; `group_costs.py --self-test`: `ok`.
  - Merge-base `518e7d94ee78` null controls verified (`agy_brains`, `local-tool-path`, `Antigravity.app`, `CORTEX_STEP_TYPE_CHECKPOINT`, `BASH_TOOLS` all absent at base).
- **Scoped governance & repo gates (`ev/repo_gates.txt`):**
  - `ref_privacy.py --check --base origin/main`: `0 refused`; `selftest_wiring.py --check`: `162 self-testing, 162 wired, 0 unwired`, `0 index gap(s)`; `bare_array.py --check`, `shell_hazard.py --check`, `tmp_paths.py --check`: all `rc=0`.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`; `tests/comment_ratchet.py --base origin/main`: `comment_ratchet: OK`; `agreement_py.py --run`: `AGREEMENT ok` (`divergent=0 unregistered=0 dead=0 refused=0`).
  - `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`; `policy_lint.mjs --pr-body`: `record red-history`, `PR-BODY: 0 error(s)`; `node tools/policy/brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`.
  - `carry_audit.py pr 4300`: `0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`; `budget_raise_gate.py`: `RESULT budget_raises=0 count` (`PASS`); `tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok` (0 claim file diffs); `tools/audit/archscore/score.py --diff 518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`: `Architecture score: dS +0.0000 NULL`; `tests/doc_claims.py`: `ALL 473 checks PASSED`.
