Fix review: blocked 260e570ed12dd76ce9d0f8de87184ea4ee3f9d7e class-open: axis the card language unenumerated (e.g. fi, nb, da): the body's D12 matrix says the card language axis is "en, sv, de, every language the card's L table ships", but the card's STRINGS table ships six languages and the new rows test only three

bus-nonce: 71dc1e2946c1cc1e712333f7211d6d0a

Round 1 (first review, scope full).

## Block

- The body's D12 matrix quantifies over "the card language (`en`, `sv`, `de`, every language the card's `L` table ships)" for the card, and "the catalogue language" for the service. At this head, `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` `STRINGS` holds `en`, `sv`, `de`, `fi`, `nb` and `da` (lines 48, 1004, 1905, 2620, 3326, 4032; `setLanguage` accepts any `STRINGS` key). `translations/` also ships `da`, `fi` and `nb.json`. The `tests/card.mjs` loop `for (const lang of ["en", "sv", "de"])` and the `features_surface.py` catalogue check (`("en", "sv", "de")`) both leave `fi`, `nb` and `da` unenumerated, and no stated residue covers them. The behaviour is correct in all six. My probe (ev/mutants.txt P1) widened the card loop to all six languages: the head passes with `ALL CARD CHECKS PASSED`, and the splice mutant then fails 42 rows. All six catalogues hold every raised key. So the fix only touches the tests and the body: derive the language list from `STRINGS` and the `translations/` directory instead of a literal, and correct the body's claim.

## Findings

- Residual: there is no committed finder's harness, and the body says so. The round-11 D14 N-untranslated-splice probe is not in any tree. The card rows serve as the fixer's companion. Carry: dismissed: disclosed in the body's Figures; the card rows apply the finding's rule at both ends

## Evidence

- RESULT: head `node tests/card.mjs` → `ALL CARD CHECKS PASSED`; `PYTHONPATH=tests/hastub python3 tests/features_surface.py` → `ALL 650 FEATURE CHECKS (surface) PASSED`. The body measured 644 at 72224506, before the main merge. (ev/card_head.txt, ev/fs_head.txt)
- RESULT: mutants (ev/mutants.txt), all killed. M1 services.py:1051 back to `answer.get("error")` → 1 of 650 failed (empty-text row). M2 card `first.error` → 3 card checks failed (empty-text row in en, sv and de). M3 card splice of `could_not_simulate` → 21 failed. M4 stub `this.children = []` removed → 7 failed.
- RESULT: the class is closed for the service. The scout read every `"error"` return of `coordinator.async_simulate`: coordinator.py:10936 no_plan, 10944 no_prices, 10960 Refused (+detail), and 10968 solve exception. These are the body's seven rows. No successful payload carries an `error` key. The fuse advisor (coordinator.py:8758) already tests key presence. The scout's output is the builder's own instrument and was spot-read.
- RESULT: `vacuous_probe.py` → `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: `tests/env_drift.py --all` → `NO UNCLAIMED DRIFT: 56`, `NO STALE FIXTURE: 56` (ev/env_drift.txt). VERSION, the manifest, RELEASE_NOTES.md and tests/golden/ are untouched (ev/version_check.txt).
- RESULT: `git merge-tree --write-tree origin/main 260e570ed1` exits 0, so the head merges cleanly.
- RESULT: the review packet's carry_audit reads 3 items and 3 routed.
- CI: `merge_train.py classify` printed WAIT (`pending: gate red: none`) on every poll from 00:22 to 00:38 UTC (ev/classify.log). There is no red to answer. The wait stopped because a block does not depend on CI.
