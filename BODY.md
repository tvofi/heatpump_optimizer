Implements Round 12 group `R12-EVAL-DX0-READ` (card `E12-N-DX0-READ` in `dev/audit/yardstick/round12/EVALUATION.json`, plan shape `ADR-R12-025`).

**Policy / code-owned path notice:** this pull request modifies `dev/governance/dimensions/DX0.md` (`dev/governance/**`, policy per `CLAUDE.md` and code-owned under decision 0009/0013). Merging requires the owner's approving review. Nothing about any DX0 finding is included.

Added one sentence in `## Owner-only` stating that by design every pushed evaluation keeps DX0 unscored (`keep` on NO-READ) and that its yield is read only in the owner's private record. Tightened adjacent phrasing in `## Owner-only` and `## The universe` without dropping any scope item, tool path, null control, or closed path so `dev/governance/dimensions/DX0.md` stays within its existing `dev/governance/config/policy_budgets.json` caps (`59/60` lines, `797/799` tokens). No budget cap was raised.

## Head

`3e0f1714d5bb9f0b55f10c55cf620eac5bde46a3`

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --list --diff origin/main...HEAD` drew 0 mutants (`rc=0`): the diff changes only `dev/governance/dimensions/DX0.md` (markdown prose, no `.py` files outside `tests/` and `dev/`).

Reverting the one-sentence addition restores the baseline state where `rg -n "pushed evaluation|NO-READ|unscored" dev/governance/dimensions/DX0.md` exits 1 (0 matches), while `HEAD` matches lines 14–15 (`rc=0`). `node tools/policy/policy_lint.mjs` also ran its built-in budget and policy-rot fixtures (`FIXTURE ok: 97 error(s) hold 285 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/`).

## Null control

At base `a8912b46825f7ab650b45c172e1630d8f8c82538`:
- `rg -n "pushed evaluation|NO-READ|unscored" dev/governance/dimensions/DX0.md` exited 1 (0 matches).
- `wc -lc dev/governance/dimensions/DX0.md` printed `58 3117` (`58/60` lines, `779/799` tokens in `node tools/policy/policy_lint.mjs --budgets`).
- `PYTHONPATH=tests/hastub python3 tests/structure.py` passed (`STRUCTURE RATCHET PASSED`).
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main` printed `Architecture score: dS +0.0000 NULL`.

At `3e0f1714d5bb9f0b55f10c55cf620eac5bde46a3`:
- `rg -n "pushed evaluation|NO-READ|unscored" dev/governance/dimensions/DX0.md` exited 0 (lines 14–15).
- `wc -lc dev/governance/dimensions/DX0.md` printed `59 3188` (`59/60` lines, `797/799` tokens).
- `node tools/policy/policy_lint.mjs` exited 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
- `node tools/policy/rules_sync.mjs --check` exited 0 (`RULES-SYNC ok: every generated rule is the generated form of its source`).
- `node tools/policy/check-wave-script.mjs` exited 0 (`310 passed, 0 failed`).
- `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD --round 12` exited 0 (`ok start evaluation round=12: 0 gap(s), 17 card(s) beside the finders`; `E12-N-DX0-READ` listed `PARALLEL`).
- `python3 -I tools/audit/seat/ref_privacy.py --check` exited 0; `ref_privacy.py body-lines dev/governance/dimensions/DX0.md` exited 0; `ref_privacy.py guard --ref handoff/r12-eval-dx0-read --commits HEAD --over origin/main` exited 0.
- `PYTHONPATH=tests/hastub python3 tests/structure.py` exited 0 (`STRUCTURE RATCHET PASSED`).
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main` exited 0 (`Architecture score: dS +0.0000 NULL`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` exited 0 (`claims hygiene: origin/main ok`).
- `PYTHONPATH=tests/hastub python3 tests/layout.py` exited 0 (`layout self-test: ok`).

Local note on long-running scripts: `tests/closure.py select --diff a8912b46825f7ab650b45c172e1630d8f8c82538` reported `MODE: SCOPED -- 1 script(s) run, 43 scoped out.` selecting `tests/entities.py`. In this container both `tests/entities.py` and `tests/harness_headers.py` hit the 10-minute single-command timeout while still making progress (no assertion failure printed); CI executes both.

## Figures

- `wc -lc dev/governance/dimensions/DX0.md` -> `59 3188` (baseline `a8912b4682`: `58 3117`)
- `node tools/policy/policy_lint.mjs --budgets` -> `dev/governance/dimensions/DX0.md 59 60 797 799` (always-loaded `~3610` cap `3349 +band 500 = 3849`; corpus `~72286` cap `72206 +band 500 = 72706`)
- `node tools/policy/policy_lint.mjs` -> `TOTAL: 0 error(s) across 58 policy file(s)`
- `node tools/policy/check-wave-script.mjs` -> `310 passed, 0 failed`
- `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main` -> `Architecture score: dS +0.0000 NULL`

## Red checks

none

## Forward-carry

none

## Friction

none

## Approval

Pending owner approving review on this pull request (touches `dev/governance/dimensions/DX0.md`, policy per `CLAUDE.md` and code-owned under decisions 0009 and 0013). Card `E12-N-DX0-READ` in `dev/audit/yardstick/round12/EVALUATION.json` records the owner's acceptance of the card (`tvofi`, 2026-12-20, `gates_finders: false`); merging this diff still requires the owner's approving review.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
