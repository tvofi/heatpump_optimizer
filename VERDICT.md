Fix review: blocked a6926d849d0f0a47aa68997e34971a7f3cf72ba6 test-failure: node tests/card.mjs exits 1 (1 CARD CHECK(S) FAILED: "and points at the setting on the unit, not at the optimizer" fails after reasons.pump_mode_dhw removed "set on the unit").
bus-nonce: ad4d0949

Round: 2 (delta fix-review)
Range: d4e38a0b2db4fefe76a3989fa806b545d9709b31..a6926d849d0f0a47aa68997e34971a7f3cf72ba6 (vs prior verdict origin/probe/rev-batch-v-card-4ee4cd91 at 46acb1b5414a).

Prior blocking findings resolved:
1. Unclaimed card markup drift: resolved. `tests/golden/card_claimed_drift.txt` now claims all 26 drifted states under `# R12-TEXT-verify-card:`. `node tests/card_drift.mjs 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` exits 0 (`card_drift: 26 state(s) moved and claimed, 24 identical`).
2. Danish typo at `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:5710-5711`: resolved (`rumopvarming` -> `rumopvarmning` in both `plan.shared_step_tooltip` and `plan.shared_band_title`).
3. Stale JSDoc body on `_savingsPageHtml()` at `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:23452-23462`: resolved (collapsed to single-line JSDoc).

New blocking finding introduced in a6926d849d:
1. `node tests/card.mjs` exits 1 with `1 CARD CHECK(S) FAILED`:
   - `FAIL  and points at the setting on the unit, not at the optimizer` (line 1044 of `evidence/card_mjs.log`).
   - Output: `No hot water: the pump's operating mode cannot heat water (heat-only or cooling). Switch the pump to a mode that includes hot water.`
   - Root cause: `a6926d849d` updated `reasons.pump_mode`, `reasons.pump_mode_dhw`, and `reasons.pump_mode_space` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` to drop `(set on the unit itself)` / `-- set on the unit --`, without updating the assertion in `tests/card.mjs`.

Checks run at a6926d849d0f0a47aa68997e34971a7f3cf72ba6:
- RESULT plan_view: `PYTHONPATH="$PWD/tests/hastub" python3 tests/plan_view.py` exit 0 (`evidence/plan_view.log`).
- RESULT card_drift: `node tests/card_drift.mjs 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` exit 0 (`card_drift: 26 state(s) moved and claimed, 24 identical`, `evidence/card_drift.log`).
- RESULT card_mjs: `node tests/card.mjs` exit 1 (`1 CARD CHECK(S) FAILED`, `evidence/card_mjs.log`).
- RESULT version_files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` untouched vs `0a62438dcd9d`.

Note: locale-sync: `reasons.pump_mode`, `reasons.pump_mode_dhw`, and `reasons.pump_mode_space` were edited in `en` only; check other locales when fixing the failing `tests/card.mjs` assertion. Carry: handoff/r12-batch-v-card-r2
