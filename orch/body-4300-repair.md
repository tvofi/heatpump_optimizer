Repair all blocking defects cited in `verdict/4300` (`e099e9684994`, comment `7712724842`) on PR `#4300` (`fix/r11-antigravity-instruments`):

1. **`tools/audit/seat/token_ledger.py`**:
   - Subtract `cachedContentTokenCount` / `cached_content_token_count` from `promptTokenCount` / `prompt_token_count` (clamped at `>= 0`) so cached Gemini tokens are not double-counted into `input_tokens`, `tokens`, or `group_costs.load_tokens`.
   - Support snake_case Gemini `usage_metadata` fields (`prompt_token_count`, `cached_content_token_count`, `candidates_token_count`, `thoughts_token_count`, `cache_creation_input_tokens`) across top-level records, `step`, `metadata`, `message`, and `plannerResponse`.
2. **`tools/audit/seat/ref_privacy.py`**:
   - Cover `jetski/conversations` alongside `jetski/brain` and `antigravity/(brain|conversations)` in `_LOCAL_TOOL_TAIL` (`local-tool-path`) and kill all production/`main()` diff mutants.
3. **`tools/audit/seat/seat_gen.py` & `tools/audit/seat/seat_gen_selftest.py`**:
   - Update `SESSION_RE` to match helper binaries inside space-containing macOS `Google Antigravity.app` bundles outside `Contents/MacOS/`.
4. **`tools/audit/seat/session_yield.py`**:
   - Pair parallel id-less Gemini `functionCall` / `functionResponse` parts per tool name using a FIFO `deque` instead of overwriting earlier calls, handle non-bash hook refusals and exitless/non-daemon unread results cleanly, and kill all production/`main()` diff mutants (including inclusive `--since` boundaries across Gemini parts, Cortex `runCommand`, and Cortex edit steps).
5. **`tools/audit/seat/policy_reread_check.py`**:
   - Tighten compaction detection (`isCompaction`, `step` wrappers, `compaction_summary`, checkpoint `createdAt`) and kill all production/`main()` diff mutants.

## Head

`98ee3e270cbd536607c8856580729208fc154c53` merges the authored code head `6dbc08228242309ce90917443829e9d56fbfad08`.

6dbc08228242309ce90917443829e9d56fbfad08

## Verification

- Instrument `--self-test` results after repair (`python3 -I tools/audit/seat/<tool> --self-test`):
  - `token_ledger.py`: `token_ledger self-test: 40 passed, 0 failed` (was `25 passed, 7 failed` failing-first before fix)
  - `ref_privacy.py`: `ref_privacy self-test: 145 checks, 0 failed` (was `145 checks, 2 failed` failing-first before fix)
  - `seat_gen.py`: `seat_gen self-test: 62 checks, 0 failed` (was `50 checks, 1 failed` failing-first before fix)
  - `session_yield.py`: `session_yield self-test: 43 passed, 0 failed` (was `33 passed, 3 failed` failing-first before fix)
  - `policy_reread_check.py`: `policy_reread_check self-test: 33 checks, 0 failed` (was `27 checks, 0 failed` with 14 production diff mutants surviving)
  - `plan_public.py`: `plan_public self-test: all checks passed`
- Repo gates at `6dbc08228242` (merge base `518e7d94ee78`):
  - `python3 -I tools/audit/seat/selftest_wiring.py --check`: `selftest_wiring: 162 self-testing, 162 wired, 0 unwired`, `0 index gap(s)`
  - `python3 -I tools/audit/seat/bare_array.py --check && shell_hazard.py --check && tmp_paths.py --check && ref_privacy.py --check`: `0 refused` (`ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1177 line(s) added since 518e7d94ee78 judged, 0 refused`)
  - `python3 -I tests/structure.py`: `STRUCTURE RATCHET PASSED`
  - `python3 tests/comment_ratchet.py --base origin/main`: `comment_ratchet: OK`
  - `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes`
  - `node tools/policy/brief_lint.mjs`: `rc=0` (`CARRY ok`, `CONTROL ok`, `LEGACY-CONTROL ok`, `LEGACY-LISTED-CLEAN ok`, `TREEREV ok`, `PLAYBOOK ok`, `REPIN ok`)
  - `python3 -I tools/policy/agreement_py.py --run`: `AGREEMENT ok` (`divergent=0 unregistered=0 dead=0 refused=0`)
  - `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 518e7d94ee78 (a data-file read is not seen)`
  - `PYTHONPATH=tests/hastub python3 tools/policy/budget_raise_gate.py --base origin/main --head 6dbc08228242309ce90917443829e9d56fbfad08 --pr 4300`: `RESULT budget_raises=0 count`, `PASS: no budget raise; no owner review is owed`
  - `python3 -I tools/audit/archscore/score.py --diff 518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`: `Architecture score: dS +0.0000 NULL` (note: two-dot `origin/main` has moved since merge base `518e7d94ee78`, while this PR makes zero edits under `custom_components/`)

Architecture score: dS +0.0000 NULL

## Mutation proof

Diff mutation sweep (`python3 tools/audit/seat/mutant_run.py --copy-tree --diff origin/main...HEAD --path tools/audit/seat/<file> --timeout 45 --cmd "python3 -I tools/audit/seat/<file> --self-test --no-mutants"`) kills every production and `main()` mutant (0 unkilled production or `main()` mutants across all 5 instruments; remaining survivors are only `STMT_DEL`/`CALL_DEL`/fixture literal edits inside `self_test()` itself):

- `seat_gen.py`: 42 diff mutants run, 0 survived (`rc=0`)
- `ref_privacy.py`: 32 diff mutants run, 0 production/`main()` survivors (8 inside `self_test()`)
- `policy_reread_check.py`: 111 diff mutants run, 0 production/`main()` survivors (40 inside `self_test()`)
- `token_ledger.py`: 243 diff mutants run, 0 production/`main()` survivors (51 inside `self_test()`)
- `session_yield.py`: 266 diff mutants run, 0 production/`main()` survivors (71 inside `self_test()`)

Targeted `mutant_run.py --copy-tree --probe --diff origin/main...HEAD` proofs across all 5 repaired instruments:

```
PROOF tools/audit/seat/token_ledger.py:186 CONST_SWAP: killed by tools/audit/seat/token_ledger.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/ref_privacy.py:245 CMP_BOUND: killed by tools/audit/seat/ref_privacy.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/seat_gen.py:132 GUARD_OFF: killed by tools/audit/seat/seat_gen.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/session_yield.py:355 STMT_DEL: killed by tools/audit/seat/session_yield.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/seat/policy_reread_check.py:102 GUARD_OFF: killed by tools/audit/seat/policy_reread_check.py, which the diff changed; green on the head and on an inert edit
```

## Null control

- **`token_ledger.py` + `group_costs.load_tokens`**:
  - Cached Gemini record (`promptTokenCount=1000`, `cachedContentTokenCount=800`, `candidatesTokenCount=50`, `thoughtsTokenCount=20`, `model=pro`): `token_ledger.py collect` records `input_tokens=200`, `output_tokens=70`, `cache_read_input_tokens=800`, `tokens=1070`, and `group_costs.load_tokens` computes cost `0.00315` (before this fix, cached tokens were double-counted in `input_tokens`).
  - Uncached zero-cache null control (`cachedContentTokenCount=0`, same counts, `model=pro`): `token_ledger.py collect` records `input_tokens=1000`, `output_tokens=70`, `cache_read_input_tokens=0`, `tokens=1070`, and `group_costs.load_tokens` computes `0.00675`; snake_case zero-cache fixture preserves `prompt_token_count=200` intact (`tokens=270`), while 100%-cached / over-cached records clamp `input_tokens` at `0`.
- **`ref_privacy.py`**: `jetski/conversations/<id>/state.pb` under the `.gemini` config dir and URL-encoded forms refuse as `local-tool-path`, while tracked `.agents/...`, `.claude/...`, `.gemini/<subdir>`, and `"antigravity"` under host identity `antigravity` pass with zero leaks.
- **`seat_gen.py`**: macOS helper binaries under `/Applications/Google Antigravity.app/Contents/...` outside `Contents/MacOS/` match `SESSION_RE`, while null control reused PID running an unrelated command releases the lock cleanly.
- **`session_yield.py`**: parallel id-less `functionCall` parts pair FIFO per tool name without overwriting earlier rule loads or refusals, while null control absent `--agy-brain` prints `NO-READ` without zeroing and clean/untracked commands log zero refusals.
- **`policy_reread_check.py`**: standalone `isCompaction=True` binds against earlier stamps; null control Claude `summary`, `isCompaction=False`, blank/non-marker lines, and quoted text do not trigger compactions.

## Figures

none

## Red checks

- Prior PR head `a50985c9f7c1` runs `49350972198` and `49350988581` were `cancelled` (`cancel-superseded` when `079329994` pushed).
- Base head `0793299943b8` passed `gate` across runs `49351153987`, `49351170590`, and `49369055601` (answering earlier `gate` red before `079329994`: `gate` concluded `success` alongside `pr-contract / pr-contract`, `governance / instrument-self-tests`, `governance / policy-docs`, `governance / wave-script`, `governance / env-matrix`, `tests / mutation`, `tests / briefs`, `tests / fast (3.14, 1..4/4)`, `tests / closures`, `tests / closure-scope`, `tests / typing`, `tests / coverage`, `tests / coverage-ratchet`, `tests / arch-instrument`, `tests / lane-proofs`, `tests / graders-head-copy`, `tests / browser`, `codeql`, `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `hassfest`, and `validate / validate-hacs`).
- The single red check-run on `0793299943b8` (`tests / nightly-status` in run `49351153987`, job `151950009770`) is an external scheduled nightly-status reporter outside `merge_train.py` owed-reds and unrelated to this PR's diff (`ci_predict.py --base origin/main` confirms zero closures/fast/governance/instrument red predicted); no standing detector gap exists for this PR.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
