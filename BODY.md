Owner-requested Antigravity workspace adoptions under `.agents/` (no-group feature and governance adoption). Generates `.agents/skills/steward/SKILL.md`, a prompt-cache-stable lazy `.agents/skills/policy-rules/SKILL.md` index (zero always-on `.agents/rules/*.md`, zero volatile SHAs or timestamps), and `.agents/hooks.json` mapped from `.claude/settings.json` (no `PreInvocation` hook), backed by `tools/policy/agy_hook_bridge.py` and full policy, layout, closure, CODEOWNERS, and hook guard wiring.

## Head

`21e29cada37942318e13f569fefe7000ec3039a3`

## Mutation proof

- `tools/policy/agy_hook_bridge.py`: `python3 -I tools/audit/seat/mutant_run.py --copy-tree --diff origin/main...HEAD --cmd "python3 -I tools/policy/agy_hook_bridge.py --self-test" --probe --mutant ...` killed `30 CONST_SWAP` (`parents[2]` -> `parents[3]`), `125 CONST_SWAP` (`rc == 2` -> `rc == 3`), `125 GUARD_OFF`, `158 GUARD_OFF`, and `166 GUARD_OFF` (`PROOF`, non-zero exit vs green baseline and inert edit).
- `tools/policy/rules_sync.mjs`: disabling the `.agents/rules` scan in an isolated `git archive HEAD` copy caused `node tools/policy/rules_sync.mjs --self-test` to exit `1`.
- `.claude/hooks/pre-edit.sh`: removing `rel == ".agents/hooks.json"` in an isolated copy caused `bash .claude/hooks/pre-edit.sh --self-test` to exit `2`.
- `tools/policy/policy_lint.mjs`: dropping `'.agents/skills/'` from `GENERATED_PREFIX` caused `node tools/policy/policy_lint.mjs` to exit `1`.
- `tests/layout.py`: removing `".agents/skills/"` from `GUARD_EXEMPT` caused `python3 tests/layout.py --self-test` to exit `1`.

## Null control

- `node tools/policy/rules_sync.mjs --check` exits `0` (`RULES-SYNC ok`) when generated artifacts match canonical sources; a second `rules_sync.mjs` run writes `0` files.
- `python3 -I tools/policy/agy_hook_bridge.py --self-test` (`18 passed, 0 failed`) allows `kill 1234`, allows `README.md`, emits `{}` when `stop-selfcheck` is clean, and fails open on malformed JSON.
- `bash .claude/hooks/pre-edit.sh --self-test` (`28 passed, 0 failed`) allows non-generated `.agents/notes.md` and source rules.
- Restoring `origin/main:tools/policy/*.mjs` and `origin/main:tools/policy/*.py` in a temporary worktree over `HEAD` passes `rules_sync.mjs --check`, `policy_lint.mjs --budgets`, `policy_lint.mjs --hooks`, and `policy_lint.mjs` (`0` errors).

## Figures

- `15 passed, 0 failed`: `node tools/policy/rules_sync.mjs --self-test`
- `18 passed, 0 failed`: `python3 -I tools/policy/agy_hook_bridge.py --self-test`
- `28 passed, 0 failed`: `bash .claude/hooks/pre-edit.sh --self-test`
- `TOTAL: 0 error(s) across 58 policy file(s)`: `node tools/policy/policy_lint.mjs`
- `12 lines, 166 tokens` (`AGENTS.md` under `13`/`183` caps): `node tools/policy/policy_lint.mjs --budgets`
- `164 self-testing, 164 wired, 0 unwired`: `python3 -I tools/audit/seat/selftest_wiring.py --check`
- `0 refusal(s)`: `python3 tests/layout.py --guard`
- `uncovered_files=0 count`: `python3 -I dev/audit/rounds/round6/D11/fix/codeowners_gap.py --check`

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on GitHub before merge (diff updates `AGENTS.md`, `tests/layout.json`, `tests/layout.py`, `.github/CODEOWNERS`, and `.github/workflows/governance.yml`).

## Contribution licence

- [x] I certify the three points of `docs/CONTRIBUTING.md`'s licence section.
Third-party: none
