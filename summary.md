Fix batch-v-card-r2: resolved all 3 blockers and 5 prose/comment notes from `probe/rev-batch-v-card-4ee4cd91` on `handoff/r12-batch-v-card-r2` (`a6926d849d0f0a47aa68997e34971a7f3cf72ba6`).
bus-nonce: aef14dcf

Blockers fixed:
1. Claimed all 26 drifted card states in `tests/golden/card_claimed_drift.txt` under `# claims-for: 11.3.2`.
2. Fixed Danish typo `rumopvarming` -> `rumopvarmning` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:5709-5710`.
3. Removed stale `setup_topology` JSDoc body from `_savingsPageHtml()` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:23451`.

Prose/comment notes fixed:
- Updated `reasons.pump_mode`, `reasons.pump_mode_dhw`, and `reasons.pump_mode_space` in `heatpump-optimizer-card.js:657-665` to match the comment noting `pump_arbiter/pump_mode` can write the mode when configured.
- Fixed self-contradicting C1 comment in `tests/card.mjs:11233`.
- Fixed clause join in `tests/features.py:65337`.
- Aligned `topology.py:1346` and `tests/features.py:14441` wood abstraction caption with `setup.wood_caption`.
- Fixed punctuation in `heatpump-optimizer-card.js:9118`.

Verification:
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py`: OK (`base=0a62438dcd9d files=265 long_units_base=1909 long_units_head=1876`).
- `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` untouched.
- Commit identity: `hpo-fixer <70032254+tvofi@users.noreply.github.com>`.
