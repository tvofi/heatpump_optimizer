Design review: approve 45d7bfe4cc6fe8038871d600e926ad906622155f

Base judged: 5b5d86ff383a44e8cb40b7a95c56aad619d40c66. No revise points.

Checks at the base:
- Seam: dev/audit/harnesses/features_freeze.py:223 `copies` keys reference texts on raw `ast.dump` (lines 236, 243); tests/plants.py is classified in tests/closures.json. One owner per concern, no production module touched.
- Shape against the finding: tests/features_plan.py:1166 `_dhw_ctx` (reads `_hdr_with`) and :1190 `_hsr_opt` (reads ThermalParameters/ThermalModel/`_hdr_om`) are raw-unequal and alias-canonical-equal to tests/features.py:253 and :100455; the file's own comment at :1159-1162 names them seam-local copies. The release-span moves (`_pa_*`, `_R11AR_*`, `_r11ar_*`, defined at tests/features.py:65823-66866) are named by the roster brief (wave-r11-groups.json:9665).
- Sibling sites: every top-level def/class of tests/features_plan.py and tests/features_surface.py sharing a name with tests/features.py or tests/plants.py, compared raw and alias-canonical: `_dhw_ctx`, `_hsr_opt` canonical-equal (the note's two); `_ds_split` raw-equal and held back today by the fixpoint; `_DsArb`, `_dsp_opt`, `_sw_run` differ beyond aliases. No site missed.
- Evidence plan: tests/entities.py:45568 `_FFZ_LIVE` exists and is the live check the note turns red; controls A and B separate the alias rule from assignment-bound differences.
- Overlap: of the design/* refs naming features_freeze.py or tests/plants.py, R11-SEAM-learners and R11-D3-PINS-fabric claim neither condition 4 nor the release-span plant.
- Cost: seven files, all moves or the one guard rule plus controls; fits L.

Notes for the fixer:
- tests/features.py binds `_lf` and `_O` by more than one import with different origins; the canonical rule must resolve such a name to the import in force for the statement (or leave it uncanonicalised) rather than pick one origin, and a control should pin which. Carry: R11-ARBITER-PLANT (item dr-p2-rebound-alias)
