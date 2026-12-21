Fix review: merge b1546f3567d892bcc905499004a0111e6e8ad6de

Round: 2 (delta fix review of main merge; round 1 verdict `merge` at `c665e02aafdf2dd536d6f431110dd89b40d3f809`, `refs/heads/probe/rev-4805-743e712b` commit `0c2c72089dd49cc1cd700470863e9f9bd7bb59bd`)
PR: #4805 (`fix/r12-seam-card-data`)
Head: `b1546f3567d892bcc905499004a0111e6e8ad6de` (matches live `headRefOid` and `refs/heads/fix/r12-seam-card-data`)
Parents: `c665e02aafdf2dd536d6f431110dd89b40d3f809` (prior approved head), `954510d617df987f472eaa025d18f43b611bc9a9` (`#4806` on `origin/main`)
Merge base before merge: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`
Latest `origin/main`: `89df4c1b29d87e25e92ff3b0a435cff51c461535` (merges cleanly: `git merge-tree --write-tree origin/main HEAD` = `f2ced9a7448c7107f449fed777a7396bf59348b3`, exit 0)

Note: ci-pending: 14 queued, 2 in_progress (`CI / codeql / Analyze (javascript-typescript)`, `CI / arch-score / arch-score`), 4 success, 9 skipped, 1 neutral, 0 failure at verdict time (`ev/ci_status.txt`).
Note: preexisting-dup-key: `STRINGS.de` has two duplicate keys (`savings.below_meter_floor`, `savings.meter_floor_note`) already present at `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` and untouched by `#4805` or `#4806`.

## Delta verification

1. **Conflict resolution (`ev/remerge_diff.txt`)**:
   - `git show --remerge-diff b1546f3567d892bcc905499004a0111e6e8ad6de` shows only `tests/card.mjs` conflicted.
   - Resolution removed conflict markers and added closing `}` and blank line between the `R12-SEAM-card-data` block and the `R12-SEAM-card-visual` block.
   - Changed files vs `954510d617df987f472eaa025d18f43b611bc9a9`: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/card.mjs`. (`tests/card_drift.mjs` `maxBuffer: 64 << 20` is already on `origin/main` from `#4806`, with its explanatory comment.)

2. **Exact hunk preservation (`ev/line_preservation.txt`)**:
   - `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`: `#4805` `+/-` lines identical (177/177); `#4806` `+/-` lines identical (230/230).
   - `tests/card.mjs`: `#4805` `+/-` lines identical (164/164); `#4806` `+/-` lines identical (268/268).
   - `docs/dashboard-card.md`: `#4805` `+/-` lines identical (8/8); `#4806` `+/-` lines identical (0/0).
   - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched vs `954510d617df`.
   - `dev/governance/roles/` diff vs `origin/main`: empty.

3. **Semantic interaction check (`heatpump-optimizer-card.js`)**:
   - `STRINGS`: all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`) carry 845 keys with zero key collision between `#4805` and `#4806`.
   - `HeatpumpOptimizerCardEditor`: `#4805` narrows `planEntity(kind)` via `include_entities` without renaming fields; `#4806` `computeHelper` reads `STRINGS.en["editor.${s.name}_help"]`. No conflict.
   - `HeatpumpOptimizerCard`: `#4805` prepends `entityMismatchAlertsHtml()` using existing `.space-blocked-alert` styling in `_renderChart`; `#4806` uses `isDarkMode(hass)` and `themeFallbacks(SCENARIO_SAVINGS_CSS, darkMode)` in `_savingsPageHtml` and process view. No conflict.
   - `SetupPage` / `ManualPlan`: `#4805` changes `.sp-setpoint` `step="any"`; `#4806` updates `ManualPlan` lane colors and `setupSvgHtml` chip/tab ordering. Disjoint.
   - Syntax: `node --check custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` and `node --check tests/card.mjs` pass.

4. **Test and drift verification**:
   - `PYTHONPATH=tests/hastub python3 tests/plan_view.py && node tests/card.mjs`: `ALL CARD CHECKS PASSED` (exit 0); all 29 `R12-SEAM-card-data` assertions (`#4556`, `#4426`, `#4418`, `#4528`) and all 15 `R12-SEAM-card-visual` assertions (`#4414`, `#4415`, `#4419`, `#4420`, `#4421`, `#4427`, `#4429`) passed (`ev/card_mjs_r12_blocks.log`).
   - `node tests/card_drift.mjs 954510d617df987f472eaa025d18f43b611bc9a9`: `card_drift: identical in all 50 states` (`ev/card_drift.log`).
   - `node tests/card_drift.mjs origin/main` (`89df4c1b29d8`): `card_drift: identical in all 50 states` (`ev/card_drift.log`).
   - `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `34 file(s) with a push site, 13 guarded, 227 line(s) added since 954510d617df judged, 0 refused`.

5. **Delta scope**:
   - No new production risk introduced by the merge resolution; round 1 mutation proofs and finder-harness results on `c665e02aafdf2dd536d6f431110dd89b40d3f809` carry because all `#4805` production hunks are identical byte-for-byte.

RESULT decision=merge
RESULT pr=4805
RESULT head=b1546f3567d892bcc905499004a0111e6e8ad6de
RESULT prior_head=c665e02aafdf2dd536d6f431110dd89b40d3f809
RESULT merged_main=954510d617df987f472eaa025d18f43b611bc9a9
RESULT latest_main=89df4c1b29d87e25e92ff3b0a435cff51c461535
RESULT round=2
RESULT card_data_assertions=29
RESULT card_visual_assertions=15
RESULT card_drift_states_identical=50
RESULT card_js_4805_lines_preserved=177/177
RESULT card_js_4806_lines_preserved=230/230
RESULT card_mjs_4805_lines_preserved=164/164
RESULT card_mjs_4806_lines_preserved=268/268
RESULT ci_failures=0
RESULT ci_pending=16
