Fix review: blocked 34bc45271145ceb9359fa2927d7f5bd33b574cdb card-css: .pv-beta hex fallbacks fail tests/card.mjs process view control (4); 49 card_drift states drift unclaimed under raised maxBuffer

PR: #4799 (`fix/r12-process-flow-beta-badge`)
Reviewed head: `34bc45271145ceb9359fa2927d7f5bd33b574cdb`
Merge base / `origin/main`: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Review round: 1
Governance roles diff (`merge-base...origin/main`): empty

## Summary

- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched three-dot (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7...34bc45271145ceb9359fa2927d7f5bd33b574cdb`).
- `git merge-tree --write-tree origin/main 34bc45271145ceb9359fa2927d7f5bd33b574cdb` exits 0 (`7d154199107a72835356eeb5426bedc2826bc516`).
- `python3 tests/structure.py` exits 0 (`STRUCTURE RATCHET PASSED`, 21/21 metrics within `tests/structure_budgets.json`).
- `node tests/card.mjs` exits 1 (`1 CARD CHECK(S) FAILED`) both locally and in CI `tests / fast (3.14, 4/4)` (run `50852917559`, job `156956120552`).
- `node tests/card_drift.mjs origin/main` exits 1 on the pre-existing 1 MiB `execFileSync` `maxBuffer` limit in `showAt()`; with `maxBuffer` raised to 16 MiB in a temporary probe, it reports 49 unclaimed `DRIFT` states (1 `identical`: `editor_schema`) from inserting `.pv-beta` into `cardStyleBlock`.

## Blocking findings

1. `card-css`: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:8911` defines `.pv-beta` inside the `/* The setup tab's process view ... */` CSS block using hex fallbacks:
   `color: var(--hpo-warn, #8a5a00); background: var(--hpo-warn-bg, #fbf1de);`
   `tests/card.mjs:16871` (`process view control (4)`) rejects hex literals in that CSS block and fails both locally and in CI `tests / fast (3.14, 4/4)`:
   `FAIL  process view control (4): the view's CSS paints only --hpo tokens, its type, strokes, dashes and motion are the card's`
   `.pv-beta color: var(--hpo-warn, #8a5a00) | .pv-beta background: var(--hpo-warn-bg, #fbf1de)`
   Every other `.pv-*` rule in that block uses bare `var(--hpo-...)` references (`CARD_TOKENS` declares `--hpo-warn` and `--hpo-warn-bg` on `:host`). Replacing line 8911 with `color: var(--hpo-warn); background: var(--hpo-warn-bg);` clears `process view control (4)` (`bad: []`) in the targeted probe (`evidence/beta_mutants.txt`).

2. `card-drift`: `tests/golden/card_claimed_drift.txt` is untouched (`claims-for: 11.0.0`, no active claims), yet adding `.pv-beta` to `cardStyleBlock` alters the `<style>` emitted by all 49 rendered card states (`evidence/card_drift_maxbuffer_probe.txt`). Note that raw `node tests/card_drift.mjs origin/main` exits 1 before comparing because `showAt()` (`tests/card_drift.mjs:736`) uses the default 1 MiB `maxBuffer` while `origin/main`'s card is 1,114,050 bytes (pre-existing defect on `origin/main`, also failing in CI `fast (3.14, 4/4)`). `qaTopologies()` in `tests/card_rig.mjs` omits `plant`, so the `setup_*` states in `card_drift.mjs` only reflect the `<style>` insertion.

## Non-blocking notes

- `Note: mutation-coverage`: In `tests/card.mjs:16992-16995`, the mutant removing the `m === "process"` guard (rendering `<span class="pv-beta">BETA</span>` on both `Setup` and `Process` tabs) survives (`switchCheckPass: true`, `stripCheckPass: true`) because line 16993 only asserts `data-setup-view="process"` contains the badge and line 16990 strips the entire `.pv-switch` container. Mutants removing the badge, moving it to `setup` only, or emptying `en` `"process.beta"` are killed (`evidence/beta_mutants.txt`). Adding `!/data-setup-view="setup"[^>]*>[^<]*pv-beta/.test(setupHtml)` closes that gap.
- `Note: root-cause-unanswered`: `tests / nightly-status` (run `50852917559`, job `156955267683`) fails on dispatched nightly run `50715060230` (`mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)` on `924c213`) and is not listed under `## Red checks` in the PR body.
- `Note: docs-consistency`: `README.md:1056` and `docs/dashboard-card.md:1018` mark the Process / Process Flow view **BETA** with the Round 12 redesign notice, and both `tests/doc_claims.py:4939-4940` `STATELESS_EXEMPT` needles match exactly once. `docs/configuration.md:1781` references the Setup tab's Process view (plumbing editor) without a BETA note.
- `Note: body-claim`: The PR body reports that `tests/card.mjs` passed after editing the card; CI `tests / fast (3.14, 4/4)` and local reproduction both fail `process view control (4)` on `34bc45271145ceb9359fa2927d7f5bd33b574cdb`.
- `Note: locales`: All six `STRINGS` locales (`en`, `sv`, `de`, `fi`, `nb`, `da`) define `"process.beta": "BETA"`.

## RESULT lines

RESULT tests_card_mjs=fail exit=1 failing_checks=1
RESULT tests_card_drift_raw=fail exit=1 reason=preexisting_maxbuffer_1mib
RESULT tests_card_drift_16mib_probe=fail drift_states=49 identical_states=1
RESULT tests_structure_py=pass exit=0
RESULT version_files_untouched=pass
RESULT merge_tree_origin_main=pass
RESULT mutant_remove_beta=killed
RESULT mutant_beta_on_both_tabs=survived
RESULT mutant_bare_hpo_warn_control4=pass
