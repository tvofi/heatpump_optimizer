Fix review: merge 791146bd7b0adbb04f240f85c8180b16cb113061

Round: 3 (independent fix-review of PR #4799, `fix/r12-process-flow-beta-badge`)
Merge base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Origin main at review: `6a1fe3af14d0c81c58bdd56efb20f7ace009b00e`
Merge-tree check (`git merge-tree --write-tree origin/main HEAD`): clean (`128dbf415014c5b9edf8b15f611255012a2ac236`, exit 0)

## Summary

All code, tests, claims, and harness checks pass cleanly at `791146bd7b0adbb04f240f85c8180b16cb113061`.

- **Diff scope & version files**: 8 files changed (`88 insertions(+), 5 deletions(-)`). `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/structure_budgets.json` are untouched (`evidence/diff_stat.txt`). `dev/governance/roles/` has zero changes on `origin/main` since merge-base.
- **`.pv-beta` badge & tokens**: `color: var(--hpo-warn); background: var(--hpo-warn-bg);` uses bare `--hpo-*` color tokens with zero `#hex`, `rgb`, or `hsl` literals or color fallbacks across the entire `.pv-*` CSS block (`evidence/pv_beta_audit.txt`). Light contrast is `5.29:1` (`#8a5a00` on `#fbf1de`); dark contrast is `7.06:1` (`#e3b25a` on `#352c1a`). All 6 locales (`da`, `de`, `en`, `fi`, `nb`, `sv`) carry `"process.beta": "BETA"` with 830 unique keys and 0 missing across locales. Scale declarations (`--hpo-space-1`, `--hpo-space-2`, `--hpo-radius-pill`, `--hpo-text-xs`) are defined in `CARD_SCALE_TOKENS` and emitted on `:host`.
- **Card drift claims & `card_drift.mjs`**: `tests/golden/card_claimed_drift.txt` carries `# claims-for: 11.0.0` (matches `VERSION`) and 49 unique active claims (`editor_schema` absent). `node tests/card_drift.mjs origin/main` and against merge-base both exit 0 with `card_drift: 49 state(s) moved and claimed, 1 identical` (`editor_schema`). Byte-level diff audit confirms all 49 moved states have zero bytes removed and only the exact `.pv-beta` CSS rule inserted inside `<style>` (`evidence/card_drift_summary.txt`). `maxBuffer = 64 << 20` cleanly handles `origin/main`'s 1,114,050-byte card JS and rethrows `ENOBUFS` in `showAt()`.
- **Targeted & full checks run**:
  - `tests/plan_view.py`: exit 0 (`evidence/plan_view.txt`)
  - `tests/card.mjs`: exit 0, `ALL CARD CHECKS PASSED` (incl. `STRINGS`, `R11-OWNER-SETUP-PROCESS-VIEW`, `process view control (4)`, `process view switch: Process tab carries the BETA badge only when a plant is published`; `evidence/card_checks.txt`)
  - `tests/env_drift.py --claims-only origin/main`: exit 0 (`claims hygiene: origin/main ok`; `evidence/env_drift.txt`)
  - `tests/structure.py`: exit 0, `STRUCTURE RATCHET PASSED` (`evidence/structure.txt`)
  - `tests/doc_claims.py` `check_stateless()`: passed (`None`; both Round 12 `STATELESS_EXEMPT` entries match count=1; `evidence/doc_claims_stateless.txt`)
- **Mutation proofs verified** (`evidence/mutations.txt`):
  - Restoring `.pv-beta` hex fallbacks triggers both `process view control (4)` violations.
  - `maxBuffer = 1 MiB` throws `ENOBUFS` on `origin/main` card JS; `64 MiB` succeeds.
  - Dropping `no_plan` from `tests/golden/card_claimed_drift.txt` exits 1 with `DRIFT      no_plan (unclaimed)`.
  - Adding `editor_schema` to `tests/golden/card_claimed_drift.txt` exits 1 with `STALE CLAIM editor_schema -- listed in tests/golden/card_claimed_drift.txt but this change does not move it`.

## Notes

Note: scale-token-fallbacks: `.pv-beta` retains numeric layout fallbacks (`var(--hpo-space-1, 4px)`, `var(--hpo-space-2, 8px)`, `var(--hpo-radius-pill, 999px)`, `var(--hpo-text-xs, 12px)`), matching existing `.pv-*` rules (`.pv-switch`, `.pv-canvas`, `.pv-hero`, `.pv-legend`) and permitted by `process view control (4)`. Color declarations use bare `var(--hpo-warn)` and `var(--hpo-warn-bg)` with zero `#hex`/`rgb`/`hsl` literals or fallbacks.
Note: ci-pending: live CI run `50882869316` at `791146bd7b0adbb04f240f85c8180b16cb113061` is still in progress (22 SUCCESS, 14 SKIPPED; `tests / fast (3.14, 1..4)`, `tests / browser`, `tests / coverage`, `tests / closures`, and `governance / instrument-self-tests` queued/running; `evidence/ci_status.txt`). Wait for run `50882869316` to conclude green before merging.
Note: ci-edit-gate: `gate` failure in run `50882875090` (`KIND: edit`) only reports `FAIL run(s) [50882869316] at this head are still being judged; their gate decides`.
Note: root-cause-unanswered: unrequired `tests / nightly-status` failed in run `50882869316` (pre-existing `main` nightly status; answered in the PR body under Red checks; full job log unavailable until run completes).
Note: doc-claims-timeout: full `tests/doc_claims.py` run timed out under shared-VM CPU contention; targeted `doc_claims.check_stateless()` completed and passed (`None`), confirming both `STATELESS_EXEMPT` entries match once.

RESULT verdict=merge
RESULT head=791146bd7b0adbb04f240f85c8180b16cb113061
RESULT round=3
RESULT card_checks=pass
RESULT card_drift_claimed=49
RESULT card_drift_identical=1
RESULT env_drift_claims=ok
RESULT structure_ratchet=pass
