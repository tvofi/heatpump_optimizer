# R12-TEXT-verify-docs Summary

- bus-nonce: 60879a48
- job: `r12-post1500-w3-text-verify-docs-r2`
- topic: `R12-TEXT-verify-docs-r2`
- base_ref: `refs/heads/handoff/r12-batch-v-docs`
- base_sha: `b7c3b21b6ff176e73a2200c287aaaa81132fc006`
- pushed_ref: `refs/heads/handoff/r12-batch-v-docs-r2`
- pushed_sha: `f56d21dc9285bdf6217f16d701554e55a1bcba36`
- commits:
  - `55d3dce9e8` — restore reverted `docs/configuration.md` fixes from `#4965`/`#4968` while preserving both combi-tank notes from `batch-r-r4`, add 2 mm/h rain-multiplier clarification (`D6-s1-89`), restore `zone_learning.py` in `docs/architecture.md`, and distinguish MQTT offset vs legacy JSON topic in `README.md` and `docs/index.html` (`D6-s9-02`).
  - `f56d21dc92` — split all editable >40-word prose sentences across the 10-file docs surface (`#4379` / `D5-k2-44`).

## Changed Files (9)

- `README.md`
- `docs/architecture.md`
- `docs/automations.md`
- `docs/configuration.md`
- `docs/dashboard-card.md`
- `docs/heat-curve.md`
- `docs/how-it-works.md`
- `docs/index.html`
- `docs/setup.md`

(`docs/ecl110.md` verified clean with 0 changes needed; 0 `.py` files modified.)

## Ledger Tally

- Total verified rows in `LEDGER.md`: 53
  - `R12-TEXT-docs-setup`: 15 issues + 8 carries = 23 rows (6 corrected here, 16 cured by `#4965`, 1 cured by `#4968`)
  - `R12-TEXT-docs-mechanics`: 13 issues + 10 carries + 6 `R12-TEXT-act-wrong-first` facts = 29 rows (9 corrected here, 20 cured by `#4968`)
  - Additional merge regression: 1 row (`docs/architecture.md` `zone_learning.py` module-map entry restored)
- Totals: **16 corrected here**, **37 cured by prior PRs** (16 by `#4965`, 21 by `#4968`).

## Verification Results

- `tools/audit/text_ledger.py` (`D6` sentence scan over all 10 docs-surface files): **0 editable >40-word prose sentences remaining** (down from 407 before edits; only 14 non-prose/pinned items remain: 9 image alt blocks, 3 test-pinned single-sentence entity/module lists, 1 generated table footnote, 1 HTML doc-card grid).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`:
  - Assertions 1–484 (`check_figures` through `check_supported_installs` table/null/gate-flip checks): **484 passed, 0 failed**.
  - `check_supported_installs` remaining checks:
    - `si_plan_published`: **21 of 22 installs + `broken` null control passed** (22/23 passed); install `[04] F - buffer` exceeds 300 s CPU time inside `process_worker.py` (`coordinator.py:2011`) on the base commit `b7c3b21b6f` (`origin/handoff/r12-batch-r-r4`, pre-existing solver runtime regression; this branch changes zero `.py` files).
    - `si_unnamed_gates`: **0 unnamed gates**.
    - `si_unreferenced`: **0 unreferenced gates**.
    - `python3 -I tools/audit/enumerate.py --self-test --production`: **SELF-TEST passed (63 arms)**.
- `PYTHONPATH=tests/hastub python3 tests/comment_ratchet.py`: **OK** (`long_units_head=1882 <= long_units_base=1908`).
- `node tools/policy/policy_lint.mjs`: **PASS** (`0 error(s) across 58 policy file(s)`).
- `node tests/md_tables.mjs`: **PASS** (`doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`).
- `python3 tests/structure.py`: **PASS** (`STRUCTURE RATCHET PASSED`).
- `python3 tools/audit/classes/n_orphan_doc.py --root .`: **PASS** (`RESULT orphan_doc=0`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: **PASS** (`0 refused`).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-batch-v-docs-r2 --commits HEAD --over b7c3b21b6ff176e73a2200c287aaaa81132fc006 --strict`: **PASS**.
- `docs/architecture.md` module map check: **147/147** package `.py` modules match disk.
