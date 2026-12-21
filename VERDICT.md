Fix review: blocked 95c609277fc6b021096b4bbd180ce3484c68826d card-drift: 49 card_drift states drift unclaimed under raised maxBuffer

PR: #4799 (`fix/r12-process-flow-beta-badge`)
Reviewed head: `95c609277fc6b021096b4bbd180ce3484c68826d`
Merge base / `origin/main`: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Review round: 2 (round 1 verdict `94a0eef0a02e4bc79412e3f0d650150e47acd2c6` on `refs/heads/review/4799` at `34bc45271145ceb9359fa2927d7f5bd33b574cdb`)
Delta from round 1: single commit `95c609277fc6b021096b4bbd180ce3484c68826d` replacing `.pv-beta` hex fallbacks with bare `var(--hpo-warn)` and `var(--hpo-warn-bg)` (`evidence/diff_and_versions.txt`)
Governance roles diff (`merge-base...origin/main`): empty

## Summary

- `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json` (`11.0.0`), and `RELEASE_NOTES.md` (`## v11.0.0`) are untouched three-dot (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7...95c609277fc6b021096b4bbd180ce3484c68826d`).
- `git merge-tree --write-tree origin/main 95c609277fc6b021096b4bbd180ce3484c68826d` exits 0 (`c4b2e6ae9404fa4c8d5cd1ed729006c13d4e4d02`).
- `node tests/card.mjs` exits 0 (`ALL CARD CHECKS PASSED`) both locally and in CI `tests / fast (3.14, 4/4)` (run `50868536233`, job `157011281414`), including `process view control (4)` and `process view switch: Process tab carries the BETA badge only when a plant is published` (`evidence/card_mjs_summary.txt`, `evidence/ci_checks.txt`).
- `.pv-beta` (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:8906-8912`) uses only declared `--hpo-*` tokens: `--hpo-space-1`, `--hpo-space-2`, `--hpo-radius-pill`, `--hpo-text-xs` (with px fallbacks matching sibling `.pv-*` rules), bare `color: var(--hpo-warn)`, and bare `background: var(--hpo-warn-bg)`. Measured contrast matches the commit message: `5.29:1` light (`#8a5a00` on `#fbf1de`) and `7.06:1` dark (`#e3b25a` on `#352c1a`).
- `python3 tests/doc_claims.py` exits 0 (`ALL 476 checks PASSED`); both `STATELESS_EXEMPT` needles match exactly once (`evidence/doc_claims_summary.txt`).
- `python3 tests/structure.py` exits 0 (`STRUCTURE RATCHET PASSED`, 21/21 metrics within `tests/structure_budgets.json`, `evidence/structure_summary.txt`).
- Prior round 1 blocking finding 1 (`card-css`) is RESOLVED in `95c609277fc6b021096b4bbd180ce3484c68826d`.
- Prior round 1 blocking finding 2 (`card-drift`) remains UNRESOLVED in `95c609277fc6b021096b4bbd180ce3484c68826d`.

## Blocking findings

1. `card-drift`: `tests/golden/card_claimed_drift.txt` is untouched (`# claims-for: 11.0.0`, no active claims for PR #4799), yet adding `.pv-beta` to `cardStyleBlock` alters the `<style>` emitted by 49 of 50 rendered card states (`1` identical: `editor_schema`). Under an in-memory probe raising `showAt()`'s `execFileSync` `maxBuffer` from 1 MiB to 16 MiB (`evidence/card_drift_maxbuffer_probe.txt`), `tests/card_drift.mjs origin/main` exits 1 with `card_drift: 49 problem(s)` (every single delta across all 49 states is the pure insertion of `.pv-beta { ... }` inside `<style>`, with zero removals and zero markup changes outside `<style>`). Raw `node tests/card_drift.mjs origin/main` exits 1 before comparing (`evidence/card_drift_stdout.txt`), and CI `tests / fast (3.14, 4/4)` (job `157011281414`) exits 1 on the same pre-existing 1 MiB `maxBuffer` limit in `tests/card_drift.mjs:736`. Under `dev/governance/roles/fix-review.md` step 4 and delta review (line 12), round 1 blocking finding 2 (`card-drift`) is unresolved and 49 moved states remain unclaimed.

## Non-blocking notes

- `Note: resolved-round1-card-css`: Removing the `#8a5a00` / `#fbf1de` hex fallbacks from `.pv-beta` (`color: var(--hpo-warn); background: var(--hpo-warn-bg);`) clears `process view control (4)` locally and in CI. Restoring those hex fallbacks or replacing `color` with an unknown token (`--hpo-nope`) fails the control check (`evidence/beta_mutants.txt`).
- `Note: mutation-coverage`: In `tests/card.mjs:16992-16995`, removing the `m === "process"` guard in `processSwitchHtml` (rendering `<span class="pv-beta">BETA</span>` on both `Setup` and `Process` tabs) still survives (`check1=true checkBeta=true setupHasBadge=true`, `evidence/beta_mutants.txt`). Mutants removing the badge, moving it to `setup` only, or emptying `en` `"process.beta"` fail the switch check; `STRINGS` key parity (`tests/card.mjs:387-435`) guards missing locale keys across all six shipped dictionaries.
- `Note: instrument-gap`: `process view control (4)` (`tests/card.mjs:16867`) only validates token usage on `/^(fill|stroke|color)$/`, so a named CSS color literal on `background` (e.g. `background: orange;`) passes the regex (`evidence/beta_mutants.txt`). Current `.pv-beta` uses `background: var(--hpo-warn-bg)`, which is a declared `CARD_TOKENS` entry.
- `Note: root-cause-unanswered`: `tests / nightly-status` (run `50868536233`, job `157010244426`) fails on dispatched nightly run `50715060230` (`mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)` on `924c213`); it is unrequired and still omitted from `## Red checks` in the PR body (`evidence/ci_checks.txt`).
- `Note: ci-in-progress`: At snapshot time (`evidence/ci_checks.txt`), `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / closures`, `tests / coverage`, and `governance / instrument-self-tests` were still in progress in run `50868536233`. Run `50868534455` job `gate` (`157012043244`) exited 1 only because run `50868536233` was still in progress.
- `Note: docs-consistency`: `README.md:1056` and `docs/dashboard-card.md:1018` mark the Process / Process Flow view **BETA** with the Round 12 notice; `docs/configuration.md:1781` references the Setup tab's Process view without a BETA note.
- `Note: locales`: All six `STRINGS` locales (`da`, `de`, `en`, `fi`, `nb`, `sv`) define `"process.beta": "BETA"`.

## RESULT lines

RESULT tests_card_mjs=pass exit=0
RESULT tests_card_drift_raw=fail exit=1 reason=preexisting_maxbuffer_1mib
RESULT tests_card_drift_16mib_probe=fail drift_states=49 identical_states=1
RESULT tests_doc_claims_py=pass exit=0 checks=476
RESULT tests_structure_py=pass exit=0
RESULT version_files_untouched=pass
RESULT merge_tree_origin_main=pass
RESULT round1_card_css=resolved
RESULT round1_card_drift=unresolved
RESULT mutant_hex_fallback=killed
RESULT mutant_remove_beta=killed
RESULT mutant_beta_setup_only=killed
RESULT mutant_empty_en_beta=killed
RESULT mutant_beta_both_tabs=survived
RESULT contrast_light=5.29
RESULT contrast_dark=7.06
