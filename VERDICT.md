Fix review: blocked 0793299943b80a6bbd31ab6828c4b8ca822f3896 harness: token_ledger.py double-counts cached Gemini tokens in input_tokens/tokens/group_costs, drops snake_case usage_metadata, and four changed instruments ship unpinned diff branches

bus-nonce: 5b1762a676dfead1b00edbef23d590be
Round: 1

An approving review from @tvofi is required before merge for session_yield in CODEOWNERS. This review does not block on it.

## Blocking defects

1. **`tools/audit/seat/token_ledger.py:175-185,235` + self-test (`427-432,456-460`) double-count cached Gemini prompt tokens (`ev/adversarial_probes_tl.txt`).**
   In Gemini's `UsageMetadata` schema (`ai.google.dev/api/generate-content`), `promptTokenCount` is the total effective prompt size **including** `cachedContentTokenCount` (`cachedContentTokenCount` is the cached subset of the prompt), whereas `token_ledger.py` `FIELDS` and `tools/plan/group_costs.py:178-180` treat `input_tokens` and `cache_read_input_tokens` as disjoint (`tokens = sum(d[k] for k in FIELDS)` and `usd = (input_tokens * i + ... + cache_read_input_tokens * i * 0.1) / 1e6`). Because `token_ledger.py:175-183` sets `input_tokens = int(um["promptTokenCount"])` without subtracting `cachedContentTokenCount`, every cached Gemini prompt token is counted twice in `tokens` (`round_metrics.py`) and billed at `1.1x` input rate instead of `0.1x` in `group_costs.py`.
   - Reproduced in `ev/adversarial_probes_tl.txt`: `{"promptTokenCount": 1000, "cachedContentTokenCount": 800, "candidatesTokenCount": 50, "thoughtsTokenCount": 20}` (`gemini-3-pro`) produces `input_tokens=1000`, `output_tokens=70`, `cache_read_input_tokens=800`, `tokens=1870`, and `group_costs.load_tokens` computes `$0.00715` instead of `input_tokens=200`, `tokens=1070`, `$0.00315`.
   - `token_ledger.py:427-432,456-460` pins this wrong arithmetic in `--self-test` (`120 + 40 + 0 + 50 = 210` instead of `70 + 40 + 0 + 50 = 160`).

2. **`tools/audit/seat/token_ledger.py:171-185` accepts `usage_metadata` (snake_case) on line 171 then drops its tokens (`ev/adversarial_probes_tl.txt`).**
   Line 171 extracts `um = n.get("usageMetadata") or n.get("usage_metadata") or ...`, but lines 175-183 inspect only camelCase keys (`promptTokenCount`, `candidatesTokenCount`, `thoughtsTokenCount`, `cacheCreationInputTokens`, `cachedContentTokenCount`). A `usage_metadata` payload with `prompt_token_count`, `cached_content_token_count`, `candidates_token_count` yields `got == {}` and `None`, emitting `0` rows (`(0, 1)` in `ev/adversarial_probes_tl.txt` Case 2).

3. **Core added production branches across 4 changed instruments survive `mutant_run.py` probes (`ev/mutant_diff_*.txt`).**
   - `tools/audit/seat/ref_privacy.py` (2 of 15 production mutants survive `--self-test`): `ref_privacy.py:245 CMP_BOUND` (`len(n) > MIN_NAME` drops 3-char names such as `"bob"`) and `ref_privacy.py:288 LINE_REVERT` (removing `"local-tool-path"` from `CLASSES`, disabling `refusal()` on local tool paths because all new tests exercised `leaks`/`body_refusal`/`body_lines`/`content_refusals`/`scrub` rather than `refusal()`).
   - `tools/audit/seat/token_ledger.py` (21 of 111 production mutants survive `--self-test --no-mutants`): including all Antigravity `_user_text()` extractors (`138 GUARD_OFF`, `140 GUARD_OFF`, `141 RETURN_DEL`, `142 RETURN_DEL` — the Antigravity test fixture used Claude `{"type": "user", "message": ...}` instead of `"role": "user"` or `CORTEX_STEP_TYPE_USER_INPUT`), `agy_sessions` dir/self-log branches (`103 CALL_DEL`, `108 GUARD_OFF`, `112 GUARD_OFF`, `114 CALL_DEL`), and `cacheCreationInputTokens` (`180 GUARD_OFF`, `181 STMT_DEL`).
   - `tools/audit/seat/policy_reread_check.py` (14 of 42 production mutants survive `--self-test --no-mutants`): including `isCompaction`/`is_compaction`/`compacted` booleans (`102 GUARD_OFF`, `103 RETURN_DEL`), nested timestamp lookups (`115 GUARD_OFF`, `116 CALL_DEL`, `117 GUARD_OFF`, `118 CALL_DEL`), non-dict guard (`95 GUARD_OFF`, `96 RETURN_DEL`), and `LINE_MARKERS` filter (`136 GUARD_OFF`).
   - `tools/audit/seat/session_yield.py` (27 of 136 production mutants survive `--self-test --no-mutants`): including `CORTEX_STEP_TYPE_WRITE_TO_FILE` / `REPLACE_FILE_CONTENT` / `MULTI_REPLACE_FILE_CONTENT` / `EDIT_FILE` edit tracking (`336 GUARD_OFF`, `337 CALL_DEL`), non-bash tool hook refusal (`306 GUARD_OFF`, `305/307/308/309 STMT_DEL`), and `_parse_exit` daemon/error branches (`213 GUARD_OFF`, `214 RETURN_DEL`, `220 GUARD_OFF`, `221 RETURN_DEL`).

4. **Additional parser/pattern gaps in the repaired instruments (`ev/adversarial_probes_summary.txt`):**
   - `tools/audit/seat/ref_privacy.py:186` matches `jetski/brain` and `antigravity/conversations` subdirs under the Gemini home dotdir while omitting `jetski/conversations`.
   - `tools/audit/seat/seat_gen.py:34-37` `SESSION_RE` omits helper binaries inside a space-containing macOS `Google Antigravity.app` bundle outside `Contents/MacOS/` (`match=False` because `(?:\S*/)?` cannot cross the space before `.app`).
   - `tools/audit/seat/session_yield.py:353` `uid = fc.get("id") or fc.get("name")` overwrites parallel `functionCall` blocks lacking `id` that share a tool name.

## Evidence

- Target head & merge state (`ev/pr_and_ci.txt`, `ev/merge_tree.txt`, `ev/merge_train_classify.txt`, `ev/carry_audit_pr.txt`):
  - PR `#4300` (`fix/r11-antigravity-instruments`) head `0793299943b80a6bbd31ab6828c4b8ca822f3896`, merge-base `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`, `origin/main` `8f9ebc55344dc4c83d7d2b17f64114243d342723`.
  - `.github/CODEOWNERS:81` marks `/tools/audit/seat/session_yield.py` as `@tvofi`-owned.
  - `git merge-tree --write-tree origin/main 0793299943b80a6bbd31ab6828c4b8ca822f3896`: `668d8dd6deb58578ca61dbe6678a2184d02bb614` (`LEDGER-MERGE: resolved tests/closures.json`, `rc=0`).
  - `merge_train.py classify`: `GREEN 0793299943b80a6bbd31ab6828c4b8ca822f3896 pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced` (CI runs `49351153987` and `49369055601` `gate` `success`).
  - `carry_audit.py pr 4300`: `0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`.
  - `budget_raise_gate.py`: `RESULT budget_raises=0 count` (`PASS`, `ev/budget_raise_gate.txt`).
  - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: `0` changed lines (`ev/untouched_release_files.txt`).
- Instrument self-tests & repo gates (`ev/*_selftest.txt`, `ev/structure.txt`, `ev/comment_ratchet.txt`, `ev/policy_lint.txt`, `ev/brief_lint.txt`, `ev/agreement_py.txt`, `ev/archscore.txt`):
  - `seat_gen.py --self-test`: `60 checks, 0 failed` (`rc=0`); 42/42 production diff mutants killed (`ev/mutant_diff_seat_gen.txt`, `rc=0`).
  - `policy_reread_check.py --self-test`: `28 checks, 0 failed` (`rc=0`).
  - `token_ledger.py --self-test`: `31 passed, 0 failed` (`rc=0`).
  - `session_yield.py --self-test`: `34 passed, 0 failed` (`rc=0`).
  - `ref_privacy.py --self-test`: `142 checks, 0 failed` (`rc=0`); `ref_privacy.py --check`: `0 refused` (`ev/ref_privacy_check.txt`).
  - `plan_public.py --self-test`: `all checks passed` (`rc=0`); 0 production diff lines (2/7 `self_test` `STMT_DEL` survivors in `ev/mutant_diff_plan_public.txt`).
  - PR-body named `mutant_run.py --probe` checks: all named probes `PROOF` (`ev/mutant_probe_*.txt`).
  - `selftest_wiring.py --check`: `162 self-testing, 162 wired, 0 unwired`, `0 index gap(s)`.
  - `bare_array.py --check`, `shell_hazard.py --check`, `tmp_paths.py --check`: all `rc=0`.
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED`; `tests/comment_ratchet.py`: `comment_ratchet: OK`.
  - `agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`; `policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`; `brief_lint.mjs`: `TOTAL: 0 error(s) across 43 file(s)`.
  - `archscore/score.py --diff origin/main`: `rc=0` (`dS -0.0023 WORSENS (inadmissible: coord_footprint 2489->2493)`).
  - Merge-base null controls verified at `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac` (`ev/null_controls_base.txt`).
