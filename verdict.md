Fix review: blocked d4e38a0b2db4fefe76a3989fa806b545d9709b31 unclaimed-drift: tests/card_drift.mjs exits 1 with 26 unclaimed DRIFT states vs 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7 (tests/golden/card_claimed_drift.txt untouched), plus in-diff custom_components/ defects (da typo at heatpump-optimizer-card.js:5710-5711; stale JSDoc body on _savingsPageHtml at heatpump-optimizer-card.js:23452-23462).
bus-nonce: 4ee4cd91

Round: 1
Range: 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7..d4e38a0b2db4fefe76a3989fa806b545d9709b31 (1 commit on handoff/r12-batch-v-card; merge base with origin/main 5316ce35843d is 0a62438dcd9d).

Blocking findings:
1. Unclaimed card markup drift (fix-review.md step 4): `node tests/card_drift.mjs 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` exited 1 with `card_drift: 26 problem(s)` (26 DRIFT unclaimed, 24 identical). `tests/golden/card_claimed_drift.txt` is unchanged in this diff.
   - Drifted states (26): `score_open`, `expanded_plan`, `what_if_off`, `expanded_zoomed`, `draft_dirty_menu_open`, `draft_mid_drag`, `whatif_edited`, `whatif_weekly`, `override_active`, `shared_steps`, `shared_steps_hover`, `tooltip_hover`, `coarse_pointer`, `setup_single_buffer`, `advisor_page`, `advisor_empty`, `picker_open_filtered`, `wood_whatif`, `away_toggle`, `away_return`, `away_status`, `history_panned`, `history_deep_panned`, `history_no_power`, `history_unavailable`, `history_pending`.
   - Every drifted state maps to changed `STRINGS` keys: `headline.score_title`, `series.heat_note`, `slots.lane_aria`, `plan.shared_step_tooltip`, `plan.shared_band_title`, `setup.wood_caption`, `advisor.optin_heading`.
   - In `setup_single_buffer` and `picker_open_filtered`, `setup.wood_caption` wraps from 2 rows to 3 rows, growing `.setup-box` height `133 -> 150` and `.setup-svg` `viewBox` `0 0 720 382 -> 0 0 720 399`, shifting `.setup-pipe-dot`, `.setup-flow`, and the Configure chip down by 17 units.
2. Danish typo in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:5710-5711`: `da` `plan.shared_step_tooltip` and `plan.shared_band_title` introduce `"rumopvarming"` (missing `n`); Danish spelling is `"rumopvarmning"` (also present at the start of line 5711).
3. Wrong JSDoc body on `_savingsPageHtml()` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:23452-23462`: line 23452 was rewritten to `"Monthly savings page: renders the savings breakdown from `_plan_monthly_savings`."`, while lines 23454-23462 of the same JSDoc still describe `setup_topology`, static inline SVG, `setup`, and `layout`.

Checks run at d4e38a0b2db4fefe76a3989fa806b545d9709b31:
- RESULT gov_diff: `dev/governance/roles/fix-review.md` added step 18 (Simplicity/matrix) on origin/main since merge base 0a62438dcd9d.
- RESULT merge_tree: `git merge-tree --write-tree origin/main d4e38a0b2db4fefe76a3989fa806b545d9709b31` exit 0 (`LEDGER-MERGE: resolved tests/closures.json`, tree `f0f6066a50f347a6d50f5cba4ebdd998e628b6a6`).
- RESULT card_drift: `node tests/card_drift.mjs 5a5f6dc28df219bb0f54747f84b64c0a28dbbda7` exit 1 (`26` DRIFT unclaimed, `24` identical).
- RESULT card_mjs: `PYTHONPATH="$PWD/tests/hastub" python3 tests/plan_view.py && node tests/card.mjs | tail -n 20` exit 0 (`ALL CARD CHECKS PASSED`; output piped through `tail -n 20`, so full check count not independently re-counted).
- RESULT comment_ratchet_base_5a5f6dc: `base=5a5f6dc28df2 files=265 long_units_base=1890 long_units_head=1876`, `comment_ratchet: OK` (exit 0).
- RESULT comment_ratchet_base_0a62438: `base=0a62438dcd9d files=265 long_units_base=1909 long_units_head=1876`, `comment_ratchet: OK` (exit 0).
- RESULT structure: `STRUCTURE RATCHET PASSED` (exit 0, 0 raises).
- RESULT tmp_paths: `0 refused, 0 stale allow entries at HEAD` (exit 0).
- RESULT ref_privacy: `38 file(s) with a push site, 14 guarded, 8147 line(s) added since 0a62438dcd9d judged, 0 refused` (exit 0).
- RESULT policy_lint: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins` (exit 0).
- RESULT text_ledger: card D5 `1250`, card D6 `4109` (total `5359`).
- RESULT py_ast: all 8 modified `tests/*.py` files are AST-identical with docstrings stripped vs `5a5f6dc28df219bb0f54747f84b64c0a28dbbda7`.
- RESULT js_logic: `heatpump-optimizer-card.js` tokenizes identically outside `STRINGS` and comments vs `5a5f6dc28df219bb0f54747f84b64c0a28dbbda7`.
- RESULT locale_parity: 0 missing or extra keys across `en`, `sv`, `de`, `fi`, `nb`, `da`; 1 placeholder mismatch (`sv:stats.delta_detail_same:verdict`, pre-existing in base and allowlisted at `tests/card.mjs:404`).
- RESULT version_files: `VERSION` (`11.3.2`), `manifest.json` (`11.3.2`), and `RELEASE_NOTES.md` (`## v11.3.2`) untouched.
- RESULT cross_checks: `setup.wood_caption` matches `zone_physics.py:266` and `zone_physics.py:425`; `ci.yml` has 13 jobs and `CI-pr-{0}` synchronize concurrency; `GATE_FILES` holds the 4 gate workflows; `nightly.yml:600` writes `tests/mutation_survivors.json`; `max(ua,` absent under `custom_components/heatpump_optimizer/`; `options_steps` holds 25 entries.

Note: commit-message-count: commit message lists 127 changed locale entries (en 14, sv 17, de 21, fi 32, nb 21, da 22); diff actually changes 135 entries (en 18, sv 21, de 21, fi 32, nb 21, da 22). Carry: handoff/r12-batch-v-card
Note: stale-prose: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:654` updates the comment above `reasons.pump_mode` to say `pump_arbiter/pump_mode` can write the mode when configured, while `reasons.pump_mode`, `reasons.pump_mode_dhw`, and `reasons.pump_mode_space` (lines 657-666) still say `(set on the unit itself)` / `set on the unit`. Carry: handoff/r12-batch-v-card
Note: comment-defect: `tests/card.mjs:11233` contradicts itself (`measures text and graphical sites across light and dark themes, so nothing here was ever measured`); `tests/features.py:65337` has broken clause join (`(no max(ua, 1e-6) floor remains), a floor that binds`). Carry: handoff/r12-batch-v-card
Note: visual-check: `setup_single_buffer` and `picker_open_filtered` reshape `.setup-svg` (`viewBox` `0 0 720 382 -> 0 0 720 399`, wood box height `133 -> 150`, +17 unit shift); no Chromium captures attached (`fix-review.md` step 17). Carry: handoff/r12-batch-v-card
Note: doc-figures-drift: `docs/img/card/*.svg` and setup PNGs were not regenerated after changing rendered card strings and growing `.setup-svg` height `382 -> 399`. Carry: R12-TEXT-verify-card
Note: topology-caption-mismatch: `topology.py:1346` and `tests/features.py:14441` keep `"(modelled as heat into the heat-pump tank)"` while `setup.wood_caption` now reads `"modelled as wood heat into the buffer (with a valve) or slab (without one)"`. Carry: R12-TEXT-verify-card
Note: punctuation: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:9119` writes `"literal; so the source reads as plain CSS"`. Carry: handoff/r12-batch-v-card
