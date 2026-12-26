## Summary
Stacked on tools batch head `25e21cba8e36db9b252c6994eee083f595340870` (`refs/heads/handoff-wip/r12-batch-tools2`) merged with batch F head `266b007092f0f92ba9a32388a397227a610d4a72` (`refs/heads/handoff-wip/r12-batch-f3`), merge commit `65294ac8711492abc95e776a61b03ed4205fbeae` above `origin/main` `5b44b10d9568a950a21596fb828b72a1576135c3`.

This branch executes the `tests/` and `dev/audit/harnesses/` half of `R12-TEXT-comments-tooling` across 317 files (20 under `tests/`, 297 under `dev/audit/harnesses/`). Changes are restricted to comments, docstrings, and prose sentences only:
- Split prose sentences exceeding 40 words across `tests/` and `dev/audit/harnesses/` to clear C1, C2, C4, C5, C6, and `tests/comment_ratchet.py` long-unit checks at base.
- Restored the opening docstring delimiter in `dev/audit/harnesses/budget_share.py` and rewrote historical scratch path comments in `dev/audit/harnesses/thermal_parity.py`.
- Preserved executable code and behaviour unchanged (zero AST or non-blank `code_of` differences on modified files; no files moved or deleted; no version or release files modified).
- Findings already cured at base `65294ac8711492abc95e776a61b03ed4205fbeae` (including `stateless-moves` `19889418` and `tools-stable`) were left unedited.
- Findings outside `tests/` and `dev/audit/harnesses/` (owned by sibling `fix-r12-text-comments-tooling-tools` under `tools/`, plus `docs/img/readme/render_mermaid.mjs`, `docs/img/setup/render_first_screen.mjs`, `.claude/hooks/*.sh`, `.claude/workflows/web-fix-wave.js`, and `dev/audit/config/scopes.json`) were left untouched.

Part of #4382, #4383, #4385, #4386, #4390, #4391, #4392, #4396, #4397.

## Head
07761b5142015ba0e9e5234181932b0f02e719f3

## Mutation proof
Comments, docstrings, and prose sentences only across `tests/` and `dev/audit/harnesses/`. Python AST (ignoring docstrings), `node --check`, `bash -n`, and non-blank `comment_ratchet.code_of` match base `65294ac8711492abc95e776a61b03ed4205fbeae` with no behaviour changes.

## Null control
`python3 tests/comment_ratchet.py --self-test` (exit 0), `python3 tests/comment_ratchet.py` (exit 0; `long_units_base=2222` to `long_units_head=1947`), `python3 -I tests/layout.py --guard` (0 refusal(s) against `5b44b10d9568`), `node tools/policy/brief_lint.mjs` (0 error(s) across 43 files), `node tools/policy/policy_lint.mjs` (0 error(s) across 58 files), `node tools/policy/rules_sync.mjs --check` (exit 0), `node tools/policy/check-wave-script.mjs` (exit 0), `python3 tests/structure.py` (exit 0), `python3 -I tools/audit/seat/ref_privacy.py --check` (exit 0; 0 refused), `python3 -I tools/audit/seat/ref_privacy.py guard --strict` (exit 0), `python3 -I tools/audit/seat/shell_hazard.py --check --base origin/main` (exit 0), and D5 long-sentence harnesses C1, C2, C4, C5, and C6 all report 0 hits under `tests/` and `dev/audit/harnesses/`.

## Figures
none

## Red checks
`governance / wave-script` (`ci_predict.py`: `AGREEMENT UNMERGED: HEAD does not merge into d8f38327b872` on stacked WIP base `65294ac8711492abc95e776a61b03ed4205fbeae`) and `python3 -I tools/audit/check_scopes.py --repo .` (exit 1 on pre-existing base `65294ac8711492abc95e776a61b03ed4205fbeae` conditions: D5 `s2` holds 4577 units `4497 + 80` over `ledger.max_units` 4500 with 0 units added here, and D6 reports `tools/policy/platform_antigravity.md` unclassified; `dev/audit/config/scopes.json` is untouched outside this half's scope).

## Forward-carry
none

## Friction
none

## Contribution licence
- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
