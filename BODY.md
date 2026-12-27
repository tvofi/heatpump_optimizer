Rebases `r12-batch-docs-9` (`6a4c309cc98972afe0ccad8b488df4380df0492d`) onto `main` at `9b4f4fb45d4dd7417371791391c03f9001b3b253`, packs independently reviewed `r12-text-verify-comments-pre` (`3f9e9cb71bd7451e758bfc840bec5971fc36405f`, `Fix review: merge`) into a single batch, and re-records `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md` from `dev/audit/rounds/round4/D6/claims.py` for the updated relative link count in claim `C108`:

1. `R12-TEXT-card-and-comments-tests` r2 — `72bc5a644e748ee94763bb09caa4ea090ede7a10` (`Fix review: merge`, 0 blockers, 18 files): aligns comments and docstrings across 18 test and audit-class files with current code behavior, splits long sentences in `tests/layout.py` and `tests/card_browser.mjs`, and updates factual counts and moved file paths in `tests/mutation_table.py`, `tests/closure.py`, and `tests/run.sh`.
2. `R12-TEXT-docs-mechanics` r2 — `c7a4891f8d2aa013c1379079e7be3ec84b68f1a9` (`Fix review: merge`, 0 blockers, 13 files): aligns `README.md`, `blueprints/automation/economy_mode_on_price_peak.yaml`, `blueprints/automation/notifications.yaml`, `custom_components/heatpump_optimizer/services.yaml`, `dev/audit/config/supported_installs.json`, `docs/architecture.md`, `docs/automations.md`, `docs/configuration.md`, `docs/dashboard-card.md`, `docs/heat-curve.md`, `docs/how-it-works.md`, `docs/index.html`, and `docs/setup.md` with current code behavior.
3. `R12-TEXT-verify-comments` pre-verification sweep (`r12-text-verify-comments-pre`) — `3f9e9cb71bd7451e758bfc840bec5971fc36405f` (`Fix review: merge`, 11 production modules, 51 insertions(+), 54 deletions(-), AST-identical comment and docstring fixes): fixes dead symbol references, a dead repository path, and comment-vs-code contradictions across `config_flow.py`, `heat_energy.py`, `mixing_valve.py`, `open_meteo.py`, `payload.py`, `store.py`, `store_schema.py`, `tariff.py`, `thermal_model.py`, `topology.py`, and `valve_store.py`.

All three groups are pairwise disjoint (0 overlapping files). Rebasing `6a4c309cc98972afe0ccad8b488df4380df0492d` onto `9b4f4fb45d4dd7417371791391c03f9001b3b253` resolved 4 comment-cleanup merge conflicts against `#4954` (`tests/closure.py`, `tests/derive_closures.sh`, `tools/audit/classes/n_leaf_imports_solver.py`, and `tools/audit/classes/n_stale_step_actuation.py`), retaining every verified factual correction from `6a4c309cc989` with short sentences passing `comment_ratchet.py` (`long_units_base=1914 long_units_head=1911`). `3f9e9cb71bd7451e758bfc840bec5971fc36405f` merged cleanly with 0 conflicts.

No `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` files are modified.

## Head

`d15e82a419837c3f0df5e29e5eb39a73ca9c201d`

Adds one commit over `3f527214fb8fc639b8ade7e67eec4d9ce1008d3d` (`dev/programme/delivery/4968.md`) and `8cc88f19ad781d0a24636b17b2f26eabbccba310` re-recording `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md` from `dev/audit/rounds/round4/D6/claims.py` so claim `C108`'s resolved relative link count (`116 -> 118`) matches `docs/heat-curve.md`.

## Mutation proof

Each included branch was merged via `git merge --no-ff` after passing independent review (`Fix review: merge`), with conflict resolution limited to the 4 comment hunks against `#4954` listed above and no logic changes.

On `d15e82a419837c3f0df5e29e5eb39a73ca9c201d` (and `8cc88f19ad781d0a24636b17b2f26eabbccba310` for the code/comment diff):
- `tests/doc_claims.py` ran all 486 checks including its built-in planted-failure null controls and passed (`ALL 486 checks PASSED`), including the comment-ratchet arm (`RESULT base=9b4f4fb45d4d files=262 long_units_base=1914 long_units_head=1911`).
- `tests/comment_ratchet.py --text-only origin/main` verified 0 AST changes across all modified Python files (`RESULT code_changed_files=0 line_shifted_hunks=22`).
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` verified `RESULT claims_false=0 claims` (`claims_checked=125`, `claims_true=123`, `claims_unverifiable=2`) and left `dev/audit/rounds/round4/D6/` byte-identical on re-execution.

## Null control

Base commit `9b4f4fb45d4dd7417371791391c03f9001b3b253` leaves `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and all `*_budgets.json` unchanged relative to this branch (`git diff --name-only origin/main...HEAD`). On `d15e82a419837c3f0df5e29e5eb39a73ca9c201d`:

- `python3 tests/doc_claims.py` -> `ALL 486 checks PASSED` (`RESULT base=9b4f4fb45d4d files=262 long_units_base=1914 long_units_head=1911`)
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` -> `RESULT claims_checked=125 claims`, `RESULT claims_true=123 claims`, `RESULT claims_false=0 claims` (`git status --porcelain dev/audit/rounds/round4/D6/` empty)
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (0 budget raises; `structure_budgets.json` `recorded_at d8f38327b872`)
- `python3 tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines`
- `python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` -> `ALL 658 GUARD PIN CHECKS PASSED`
- `python3 tests/comment_ratchet.py --text-only origin/main` -> `RESULT code_changed_files=0 line_shifted_hunks=22`
- Privacy scan (`tools/audit/seat/ref_privacy.py --check --base origin/main --head HEAD`): added lines checked with 0 private paths or identities; 1 false-positive word match on the existing pages-output environment variable name at `tests/card_browser.mjs:32` caused solely by the build container's local account name colliding with that prefix.

## Figures

- `python3 tests/doc_claims.py`
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`
- `python3 tests/structure.py`
- `python3 tests/closure.py no-copies`
- `python3 tests/env_drift.py --claims-only origin/main`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`
- `python3 tests/comment_ratchet.py --text-only origin/main`

## Red checks

- `tests / fast (3.14, 3/4)`: On `3f527214fb8fc639b8ade7e67eec4d9ce1008d3d` (run `52156739185`), `tests/harness_headers.py` failed `the executed harnesses leave their committed output byte-identical` because `dev/audit/rounds/round4/D6/claims.py` rewrote `dev/audit/rounds/round4/D6/claims.json` and `dev/audit/rounds/round4/D6/claims.md` for claim `C108` (`116 -> 118` relative links after `docs/heat-curve.md` added links to `ecl110.md` and `configuration.md`). Fixed at `d15e82a419837c3f0df5e29e5eb39a73ca9c201d` by committing the re-recorded `claims.json` and `claims.md` output and verifying a second `claims.py` run leaves `git status --porcelain dev/audit/rounds/round4/D6/` empty. Process state (b): the cheap local detector (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`, ~3 s) and `tests/harness_headers.py` already exist in `prepr.sh`, and the light rebase-pack check omitted running `claims.py` when `docs/heat-curve.md` was joined; adding a new always-on edit hook (~3 s on every doc edit, standing cost > expected savings against `fast` catching rare link-count drift) fails the cost test, so no new standing countermeasure is built.
- `tests / nightly-status`: Grades `main`'s latest scheduled Nightly workflow conclusion rather than this branch; owed an answer here only because this batch touched comments in `tests/nightly_ha.py` (a `REPORTER_INPUTS` file, verified AST-identical by `tests/comment_ratchet.py --text-only origin/main` with `code_changed_files=0`). Not caused by this PR (`main` state owned by the orchestrator per `defect-root-cause.md`); no cheaper PR-time detector exists.
- `code-scanning alert 89 (py/redos)`: Pre-existing CodeQL `py/redos` alert on `main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex), untouched by this PR (`git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty). CodeQL is the cheapest static detector for this rule; no countermeasure owed on this docs/comments PR.
- `code-scanning alert 90 (py/redos)`: Pre-existing CodeQL `py/redos` alert on `main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex), untouched by this PR (`git diff origin/main...HEAD -- dev/audit/harnesses/mutant_guard.py` is empty). CodeQL is the cheapest static detector for this rule; no countermeasure owed on this docs/comments PR.

## Approval

Owner review (`@tvofi`) is required for the 7 code-owned files matched by `.github/CODEOWNERS`: `tests/card_browser.mjs`, `tests/closure.py`, `tests/derive_closures.sh`, `tests/lane_skip.py`, `tests/layout.py`, `tests/mutation_table.py`, and `tests/run.sh`. No `*_budgets.json` file is modified or raised. All three included groups carry `Fix review: merge`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
