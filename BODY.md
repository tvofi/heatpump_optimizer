Why: update `tests/README.md` to match the suite at the merged base, resolving #4540 (`D6-k2-3`), `D6-s5-14` (12 upheld statements of 16), and `D6-s5-81` (3 catch-up table rows plus 5 overlapping with #4540 and `D6-s5-14`).

Closes #4540
Refs: D6-k2-3, D6-s5-14, D6-s5-81

Base: stacked on `25e21cba8e36db9b252c6994eee083f595340870` (`refs/heads/handoff-wip/r12-batch-tools2`) merged with `266b007092f0f92ba9a32388a397227a610d4a72` (`refs/heads/handoff-wip/r12-batch-f3`) at `8ca9860c923a823b5896ca388b4f55218abf86d1`.
Policy-listed file: `tests/README.md` is policy-listed (`owner_gate` requires owner approving review; the coordinator reviews it under the mandate).

Changes in `tests/README.md` (no deletions or moves; none cured at base by `19889418` or `R12-TEXT-tools-stable`; rejected row `n=115` left untouched):
- Add `threadpoolctl` alongside `numpy`, `scipy`, `voluptuous`, `aiohttp`, and `pyyaml`.
- Clarify CI scoping triggers (`pull_request`, `merge_group`, `workflow_dispatch` with `gate_scope=auto`, light `push`; non-light `push`es on `main` and releases run `GATE_SCOPE=full`).
- Update `_widen` description (`DRIVEN_BY_OTHERS` `dst_checks.py -> features.py`, `PRODUCERS` for `card.mjs`, `card_drift.mjs`, and `setup_qa_render.mjs`, and `env_drift.py`/`golden.py` excluding `FRONTEND_ASSETS` and `NEVER_WIDENED`), plus `env_drift.py` always-run excluding `FRONTEND_ASSETS`.
- Replace hard-coded counts in the closure table, `ha_contract.py` `DIVERGENT` query, and `golden.py` fixture sentence with the commands that print them; update `card.mjs`, `card.js`, `config_flow`, and `optimizer.py` row descriptions to base `8ca9860c92`.
- Update `closures` PR job description (`if: ${{ !cancelled() }}`, `Fast arm` reports `success` on `skip`), `golden.py` `strict` vs `env_drift.py --fixtures` wording, `DRIFT_NO_CACHE=1` phrasing, Node harness `HPO_PLANDATA` defaults (`card.mjs` alone adds legacy unhashed `/tmp` fallback), and `tests / browser` PR gating (`gate.py` `REQUIRED`) and `STAND_DOWN` behavior (`browser_skip=skip` or `prelude.py` `stand_down`).

## Head

`774b040d771f1d5b9d899f9531fbd7d50408d48b`

## Mutation proof

Text-only update to `tests/README.md` (439 lines, 6632 tokens against 800 / 6686 budget caps; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`).
Verified with `node tools/policy/policy_lint.mjs tests/README.md` (exit 0), `node tools/policy/brief_lint.mjs .claude/workflows/wave-3l-groups.json` (exit 0), and `PYTHONPATH=tests/hastub python3 tests/entities.py` (ALL 3401 ENTITY CHECKS PASSED, exit 0).

## Null control

`tests/entities.py` checks `tests/README.md` stress sweep size, edge-case count, `golden.py` default mode, and budget row without key (`exit 0`). `dev/audit/rounds/round4/D6/claims.py` checked 125 claims (123 true, 0 false, 0 stale, 2 unverifiable external links).

## Figures

none

## Red checks

- `governance / wave-script`: `ci_predict.py --base origin/main` reports `AGREEMENT UNMERGED` because the stacked base (`25e21cba` merged with `266b0070`) conflicts with `origin/main` (`d8f38327b872`) in `tools/ci/selftest_closures.json`; `tests/README.md` is the only file modified here, so no merge or `selftest_closures.json` edit was made.
- `check scopes` (`D5 s2`): `D5 s2` holds 4577 units (max 4500) already at the stacked base `8ca9860c92` (`dev/audit/config/scopes.json` on `69b4891c` predates `8ca9860c92`'s recuts and leaves more files in `s2`), so no scope edit was made.
- `carry_audit.py` (`--roster-ref` default): `roster_lib.round_ref` resolves `origin/handoff/audit-r11-roster` because `wave-r12-groups.json` is not on `origin/main` yet; against `origin/handoff/audit-r12-roster`, all 3 `Carry: R12-CLASS-CLOSE-GOV` items pass (`3 routed, 0 unrouted, 0 bad destination(s)`).

## Forward-carry

Sentences in `tests/README.md` that M4 (`R12-MOVE-M4-OPTIONS-SCHEMA`) or zone card (`R12-NZONE-CARD-DOCS`, `R12-NZONE-CONFIG-FLOW`, `R12-NZONE-SOLVER`) can change remain at base `8ca9860c92` behaviour and are carried:
- Carry: R12-CLASS-CLOSE-GOV -- `What it actually saves` table rows for `card JS` (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`) and `config flow` (`custom_components/heatpump_optimizer/config_flow.py`, `strings.json`, `translations/*.json`).
- Carry: R12-CLASS-CLOSE-GOV -- `golden.py` fixture sentence (`SCENARIOS`, `coordinator_scenarios()`, `tests/golden/config_flow.json`), touched by M4 and `R12-NZONE-CONFIG-FLOW` / `R12-NZONE-SOLVER`.
- Carry: R12-CLASS-CLOSE-GOV -- `validate.py` (`single-zone and two-zone houses`) and `setup_qa_render.mjs` (`renders the three setup-page topologies`), left as true at the merged base pending zone card landing.

## Friction

none

## Approval

Pending the approving review of `@tvofi` for `tests/README.md`, a policy-listed file (`owner_gate` on `R12-TEXT-tests-readme`); the coordinator reviews it under the mandate. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
