Fix review: merge 5844936e7ddd8d9c874ad9c2d0edf5946d3ac72a
bus-nonce: aefa0c10

Round: 3 (delta fix-review)
Range: a6926d849d0f0a47aa68997e34971a7f3cf72ba6..5844936e7ddd8d9c874ad9c2d0edf5946d3ac72a (vs prior verdict origin/probe/rev-batch-v-card-r2-ad4d0949 at f570407bb163338bebaf85d072c65c3c7ca4c45a).

Delta inspected:
- Single file changed: custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js (+7/-6).
- Restores en strings reasons.pump_mode, reasons.pump_mode_dhw, and reasons.pump_mode_space byte-for-byte to d4e38a0b2db4fefe76a3989fa806b545d9709b31 (diff d4e38a0b2d..5844936e7d on heatpump-optimizer-card.js retains only the da typo fix, the stray semicolon comment fix, and the collapsed _savingsPageHtml() JSDoc).
- No production logic changes; no special cases or setup regressions (step 18).

Prior findings resolution:
1. r2 blocking test-failure (node tests/card.mjs line 1044 "and points at the setting on the unit, not at the optimizer"): resolved.
2. r2 Note locale-sync: resolved. Restored en wording aligns with sv, de, fi, nb, and da, which all keep the set-on-the-unit phrasing.

Checks run at 5844936e7ddd8d9c874ad9c2d0edf5946d3ac72a:
- RESULT plan_view: `PYTHONPATH="$PWD/tests/hastub" python3 tests/plan_view.py` exit 0 (`ev/plan_view.log`).
- RESULT card_mjs: `node tests/card.mjs` exit 0 (`2462 ok, 0 fail`, `ALL CARD CHECKS PASSED`, `ev/card_mjs.log`).
- RESULT card_drift: `node tests/card_drift.mjs 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` exit 0 (`card_drift: 26 state(s) moved and claimed, 24 identical`, `ev/card_drift.log`).
- RESULT merge_tree: `git merge-tree --write-tree origin/main HEAD` exit 0 (tree `c83f42ad5c6533e11ad25e124e61a29721c797ae`; `origin/main` at `5420958c86d800d4ef5b41aba8d931f875e7c0d2`; `LEDGER-MERGE: resolved tests/closures.json`, `ev/merge_tree.log`).
- RESULT ref_privacy: `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD` exit 0 (`38 file(s) with a push site, 14 guarded, 8182 line(s) added since 0a62438dcd9d judged, 0 refused`, `ev/ref_privacy.log`).
- RESULT tmp_paths: `python3 -I tools/audit/seat/tmp_paths.py --check --ref HEAD` exit 0 (`0 refused, 0 stale allow entries at HEAD`, `ev/tmp_paths.log`).
- RESULT version_files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` untouched vs `0a62438dcd9d` and `5a5f6dc28d`.
