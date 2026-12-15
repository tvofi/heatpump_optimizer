Owner-requested Antigravity workspace adoptions under `.agents/` (`R11-ANTIGRAVITY-PORTS`). Generates `.agents/skills/steward/SKILL.md`, a prompt-cache-stable lazy `.agents/skills/policy-rules/SKILL.md` index (zero always-on `.agents/rules/*.md`, zero volatile SHAs or timestamps), and `.agents/hooks.json` mapped from `.claude/settings.json` (flat handler arrays for `SessionStart`/`Stop` and Antigravity edit/bash matchers for `PreToolUse`, backed by `tools/policy/agy_hook_bridge.py` with the `StopHookResult` schema `{"decision": "continue", "reason": ...}` on `rc == 2` only and `{}` on `rc != 2`), plus policy, layout, closure, CODEOWNERS, and hook guard wiring.

## Head

8782ef0bc8fe2717ffb0dc5d50196f212b876d74

Merged cleanly onto `origin/main` `f537f5b739fc7480f797ad7e8e5a57e4a70bfe46` and addressed all review blockers from `079b43557487`:
1. Updated `tools/policy/rules_sync.mjs` (`renderAgentsHooks`, `mapPreToolUseMatcher`) and regenerated `.agents/hooks.json` so `SessionStart` and `Stop` emit flat `[{"type": "command", "command": "..."}]` handler arrays (no `{"hooks": [...]}` wrapper) and `PreToolUse` edit matcher covers `edit_file|write_file|write_to_file|replace_file_content|multi_replace_file_content`, while `_pre_edit_input` in `tools/policy/agy_hook_bridge.py` extracts `CodeContent`, `ReplacementContent`, and `ReplacementChunks` alongside `Path`/`Content`/`Edits`.
2. Updated `tools/policy/agy_hook_bridge.py` `handle_event("stop", ...)` to emit AGY `StopHookResult` `{"decision": "continue", "reason": ...}` exclusively when `rc == 2` and `{}` for all other exit codes (including `rc == 0` with stderr warnings), removing `injectSteps` from `stop`.
3. Eliminated redundant `return {}` tails in `handle_event` and strengthened `tools/policy/agy_hook_bridge.py --self-test` (`61 passed, 0 failed`), reducing survived production mutants in `tools/policy/agy_hook_bridge.py` lines 24-174 from `41` to `0` under `mutant_run.py --diff origin/main...HEAD`.

## Mutation proof

- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --cmd "python3 -I tools/policy/agy_hook_bridge.py --self-test" --mutant "tools/policy/agy_hook_bridge.py:25 GUARD_OFF" --mutant "tools/policy/agy_hook_bridge.py:168 CONST_SWAP"`:
  - `PROOF tools/policy/agy_hook_bridge.py:25 GUARD_OFF: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF tools/policy/agy_hook_bridge.py:168 CONST_SWAP: killed by tools/policy/agy_hook_bridge.py, which the diff changed; green on the head and on an inert edit`
- `PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --cmd "python3 -I tools/policy/agy_hook_bridge.py --self-test" --report-only`: `0` survived production mutants across lines 24-174 (lowest survived line `178` inside `_self_test`/`main`).
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --scope changed --base origin/main`: `PIN KILLED -- 0 new unpinned site(s)` (no production `custom_components/` lines added or modified).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against f537f5b739fc (a data-file read is not seen)`.

## Null control

- `node tools/policy/rules_sync.mjs --check`: `RULES-SYNC ok: every generated rule is the generated form of its source`; `node tools/policy/rules_sync.mjs --self-test`: `17 passed, 0 failed` (checks flat `SessionStart`/`Stop`, expanded `PreToolUse` matcher, deterministic re-sync, and orphan refusal).
- `python3 -I tools/policy/agy_hook_bridge.py --self-test`: `61 passed, 0 failed` (allows `kill 1234`, allows `README.md`, emits `{}` when `stop-selfcheck` exits `0` with or without stderr warning, emits `{}` on `rc == 1`/`3`, and fails open on empty/malformed stdin).
- `bash .claude/hooks/pre-edit.sh --self-test`: `28 passed, 0 failed` (allows `.agents/notes.md` while refusing `.agents/skills/*` and `.agents/hooks.json`).
- `node tools/policy/policy_lint.mjs`, `--budgets`, `--hooks`, and `--self-test`: `TOTAL: 0 error(s) across 58 policy file(s)`, `HOOKS ok: 4 wired hook(s) exist and pass their own --self-test`, `FIXTURE ok: 96 error(s) hold 280 pins across 12 check classes`.
- `python3 -I tools/pr/outside.py --self-test`: `outside self-test: 266 checks, 0 failed`.
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `164 self-testing, 164 wired, 0 unwired`, `0 index gap(s)`.
- `python3 -I tools/ci/selftest_scope.py static`: `133 gated step(s), 0 problem(s)`.
- `PYTHONPATH=tests/hastub python3 tests/layout.py --guard --base origin/main` (`0 refusal(s) against f537f5b739fc`) and `--self-test` (`layout self-test: ok`).
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD`: `unclassified=0`, `coverage tracked=20883 in_universe=1981 excluded=18902` (D5 `4639` and D6 `4585` caps pre-existed over `4500` at `origin/main`).
- `python3 tools/audit/seat/ref_privacy.py --check`: `ref_privacy --check at HEAD: 34 file(s) with a push site, 13 guarded, 1060 line(s) added since f537f5b739fc judged, 0 refused`.

## Figures

- `node tools/policy/rules_sync.mjs --self-test`: `17 passed, 0 failed`
- `python3 -I tools/policy/agy_hook_bridge.py --self-test`: `61 passed, 0 failed`
- `bash .claude/hooks/pre-edit.sh --self-test`: `28 passed, 0 failed`
- `python3 -I tools/pr/outside.py --self-test`: `266 checks, 0 failed`
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (21/21 metrics match `tests/structure_budgets.json`, zero budget raises)
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py --base origin/main`: `comment_ratchet: OK` (`long_units_base=2261`, `long_units_head=2261`)
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 12 typing-ruler source checks PASSED` (pinned census passed under `HPO_TYPING_PYTHON`)
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`
- `python3 -I tools/audit/seat/selftest_wiring.py --check`: `164 self-testing, 164 wired, 0 unwired`

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on GitHub before merge (diff updates `AGENTS.md`, `tests/layout.json`, `tests/layout.py`, `.github/CODEOWNERS`, `.github/workflows/governance.yml`, `.agents/`, and `tools/policy/`).

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
