Fix review: merge 791146bd7b0adbb04f240f85c8180b16cb113061

PR: #4799 (`fix/r12-process-flow-beta-badge`)
Reviewed head: `791146bd7b0adbb04f240f85c8180b16cb113061`
Merge base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Live `origin/main`: `6a1fe3af14d0c81c58bdd56efb20f7ace009b00e`
Review round: 3 (round 1 verdict `94a0eef0a02e4bc79412e3f0d650150e47acd2c6` on `refs/heads/review/4799` at `34bc45271145ceb9359fa2927d7f5bd33b574cdb`; round 2 verdict `c9825226e77e6d55a16a7e03ed9fd9709b3782d2` on `refs/heads/probe/rev-4799-95c60927` at `95c609277fc6b021096b4bbd180ce3484c68826d`)
Delta from round 2: single commit `791146bd7b0adbb04f240f85c8180b16cb113061` raising `MAX_BUFFER = 64 << 20` and rethrowing `ENOBUFS` in `tests/card_drift.mjs`, and adding the 49 `.pv-beta` claims to `tests/golden/card_claimed_drift.txt` (`evidence/diff_and_versions.txt`)
Governance roles diff (`merge-base...origin/main`): empty

## Summary

- `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json` (`11.0.0`), and `RELEASE_NOTES.md` (`## v11.0.0`) are untouched three-dot (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7...791146bd7b0adbb04f240f85c8180b16cb113061`). `# claims-for: 11.0.0` in `tests/golden/card_claimed_drift.txt` matches `VERSION` (`evidence/diff_and_versions.txt`).
- `git merge-tree --write-tree origin/main 791146bd7b0adbb04f240f85c8180b16cb113061` exits 0 (`128dbf415014c5b9edf8b15f611255012a2ac236`). `origin/main` moved two commits past the merge base on unrelated paths (`dev/audit/rca/r11-process-flow-shipped-defect.md`, `tools/audit/seat/plan_page.py`, `tools/audit/seat/plan_phases.py`, `tools/plan/replan.py`).
- `node tests/card.mjs` exits 0 (`ALL CARD CHECKS PASSED`), including `process view control (4)` and `process view switch: Process tab carries the BETA badge only when a plant is published` (`evidence/card_mjs_summary.txt`).
- `.pv-beta` (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:8906-8912`) references only declared `--hpo-*` tokens (`--hpo-space-1`, `--hpo-space-2`, `--hpo-radius-pill`, `--hpo-text-xs`, `--hpo-warn`, `--hpo-warn-bg`) with zero `#hex`/`rgb`/`hsl` literals. Measured contrast is `5.29:1` light (`#8a5a00` on `#fbf1de`) and `7.06:1` dark (`#e3b25a` on `#352c1a`). All six `STRINGS` locales (`da`, `de`, `en`, `fi`, `nb`, `sv`) define `"process.beta": "BETA"`. Without `topo.plant`, `modeSwitch` is empty and `.pv-beta` is absent (`evidence/beta_tokens_and_mutants.txt`).
- `node tests/card_drift.mjs origin/main` and `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` both exit 0 with `card_drift: 49 state(s) moved and claimed, 1 identical` (`editor_schema` identical). Byte-level comparison across all 49 moved states finds only two distinct deltas (`diff_pairs=98`, `distinct_deltas=2`): pure insertion of `.pv-beta { ... }` inside `<style>` (392 bytes escaped in `html="..."` and 333 bytes normalized in `<STYLE>` text), zero removals, zero markup changes outside `<style>`, zero drift, zero stale claims, and exact 1-to-1 match against the 49 unique claims in `tests/golden/card_claimed_drift.txt` (`evidence/card_drift_summary.txt`).
- `tests/card_drift.mjs` sets `MAX_BUFFER = 64 << 20` (67,108,864 bytes) on `git`, `showAt`, and `diffText`, and rethrows `ENOBUFS` in `showAt` while still returning `null` for non-`ENOBUFS` missing-file lookups. Reading `origin/main`'s card (`1,114,050` bytes; HEAD `1,114,686` bytes) fails with `ENOBUFS` at Node's 1 MiB default (`1,048,576` bytes) and succeeds at 64 MiB (`evidence/card_drift_maxbuffer_and_claim_mutants.txt`).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only` exits 0 (`claims hygiene: origin/main ok`). `judgeCardClaims` returns `ours=true fails=0 excusing=49 notes=[]` (`evidence/card_drift_maxbuffer_and_claim_mutants.txt`).
- `python3 tests/structure.py` exits 0 (`STRUCTURE RATCHET PASSED`, 21/21 metrics within `tests/structure_budgets.json`, `evidence/structure_summary.txt`).
- Prior round 1 blocking finding 1 (`card-css`) remains RESOLVED.
- Prior round 1/2 blocking finding 2 (`card-drift`) is RESOLVED in `791146bd7b0adbb04f240f85c8180b16cb113061`.
- No finder-issued harness exists; this is an owner-requested feature/badge PR (`R12-OWNER-PROCESS-FLOW-OVERHAUL`) verified with the committed harnesses (`tests/card.mjs`, `tests/card_drift.mjs`).

## Blocking findings

none

## Non-blocking notes

- `Note: resolved-round2-card-drift`: Raising `MAX_BUFFER = 64 << 20` (with `ENOBUFS` rethrow in `showAt`) and claiming all 49 `.pv-beta` stylesheet-moved states clears `node tests/card_drift.mjs origin/main` and `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`. Reverting to 1 MiB default fails with `ENOBUFS`; in-memory claim mutations dropping `no_plan`, adding `editor_schema`, or altering `claims-for` are all caught (`evidence/card_drift_maxbuffer_and_claim_mutants.txt`).
- `Note: mutation-coverage`: In-memory mutation checks confirm `process view control (4)` catches restored hex fallbacks and unknown `--hpo-*` tokens, and `process view switch` catches removing `.pv-beta`, moving it to `setup` only, or emptying `en` `"process.beta"`. Removing the `m === "process"` guard (rendering `.pv-beta` on both tabs) still passes `process view switch` (`switch_both_tabs_pass=true`), and `control (4)` only checks `/^(fill|stroke|color)$/` so `background: orange;` passes its regex (`evidence/beta_tokens_and_mutants.txt`). Current `.pv-beta` renders on `process` only and uses `background: var(--hpo-warn-bg)`.
- `Note: ci-mutation-empty-scope`: CI `tests / mutation` (run `50882869316`, job `157063757250`) exited green on `MUTATION TABLE PASSED (empty scope)` because the mutation table scans Python production lines, not JS (`evidence/ci_checks.txt`).
- `Note: root-cause-unanswered`: `tests / nightly-status` (run `50882869316`, job `157063757338`) fails on main's scheduled nightly dispatch, outside PR #4799's diff. The PR body's `## Red checks` still cites earlier commit `95c609277fc6`'s run (`50868536233`, job `157010244426`) rather than `791146bd7b0a`'s job (`evidence/ci_checks.txt`).
- `Note: ci-in-progress`: At snapshot time (`evidence/ci_checks.txt`), `governance / instrument-self-tests`, `tests / closures`, `tests / coverage`, `tests / browser`, and `tests / fast (3.14, 1/4..4/4)` were still in progress/queued in run `50882869316`. Run `50882875090` job `gate` (`157076612814`, `KIND=edit`) exited 1 only because run `50882869316` is still being judged. Merge waits on required CI checks going green.
- `Note: local-timeouts`: Full local `tests/doc_claims.py` (timeout at 120s / 600s) and `tests/entities.py` (timeout at 600s during `gh: HTTP 502` backoff) did not complete locally (`evidence/ci_checks.txt`). Round 3's delta does not touch `README.md`, `docs/`, or `tests/doc_claims.py`; both `STATELESS_EXEMPT` needles match exactly once in `README.md` and `docs/dashboard-card.md`, and round 2 recorded `doc_claims.py` passing (`ALL 476 checks PASSED`).
- `Note: docs-consistency`: `README.md:1056` and `docs/dashboard-card.md:1018` mark the Process / Process Flow view **BETA** with the Round 12 notice; `docs/configuration.md:1781` references the Setup tab's Process view without a BETA note.
- `Note: review-ref-non-ff`: `refs/heads/review/4799` already points to unrelated orphan commit `94a0eef0a02e4bc79412e3f0d650150e47acd2c6` (round 1); because round 3's verdict commit is parentless, it is pushed to `refs/heads/probe/rev-4799-791146bd` without force-pushing `review/4799`.

## RESULT lines

RESULT tests_card_mjs=pass exit=0
RESULT tests_card_drift_origin_main=pass exit=0 drift_states=49 identical_states=1
RESULT tests_card_drift_merge_base=pass exit=0 drift_states=49 identical_states=1
RESULT env_drift_claims_only=pass exit=0
RESULT tests_structure_py=pass exit=0
RESULT tests_doc_claims_py=timeout exit=124 note=unchanged_since_r2
RESULT version_files_untouched=pass
RESULT claims_for_matches_version=pass version=11.0.0
RESULT merge_tree_origin_main=pass
RESULT round1_card_css=resolved
RESULT round2_card_drift=resolved
RESULT mutant_default_1mib=killed
RESULT mutant_drop_no_plan=killed
RESULT mutant_add_editor_schema=killed
RESULT mutant_wrong_claims_for=killed
RESULT mutant_hex_fallback=killed
RESULT mutant_unknown_tok=killed
RESULT mutant_remove_beta=killed
RESULT mutant_beta_setup_only=killed
RESULT mutant_empty_en_beta=killed
RESULT mutant_beta_both_tabs=survived
RESULT contrast_light=5.29
RESULT contrast_dark=7.06
RESULT byte_delta_distinct_count=2
