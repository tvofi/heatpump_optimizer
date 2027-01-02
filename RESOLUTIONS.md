# R13 batch 0 (two stacked branches): resolutions, per member, for its reviewer

Base: origin/main 054dccdb97f + pull request 5800 (4c865d50d183).
A: handoff-wip/r13-removal-main 7132885a52d. B: handoff-wip/r13-batch-0 128cf734628 (on A).

## assistant-removal 0b422d248b (A, be96af0db1b)
- tests/features_surface.py: both sides appended a section before the final exit. Kept both: pull request 5800's "D1-s2-71 (#5143)" section first, then "R13-ASSISTANT-REMOVAL: a home that used the assistants updates"; one sys.exit.
- structure_budgets.json, closures.json: merged by the ledger driver (module_excess_loc 16625 + both deltas = 16583).
- 7132885a52d: class_excess_loc 13930 to 13924 recorded (structure.py on the joined tree).
- tests/seam_map.json: no conflict.

## card-drawings 9dea0c7ff8 (B, 948f72af991)
- tests/golden/card_claimed_drift.txt: both claimed the six setup-view states. Interim form: the drawings file, the six states carrying both reasons. Replaced by the next merge.

## card-helpers 35a397450c (B, eb898b081d2)
- card_claimed_drift.txt: the helpers' file as at 35a397450c; setup_single_buffer, setup_two_tank, setup_coil, layout_editing_dragged, layout_editing_tidy, picker_open_filtered carry the helpers' reason plus "; the assistant section under the setup view is removed"; the removal's comment appended. Nothing else differs from the helpers' file.
- docs/img/card/setup-light.png, setup-dark.png: both sides drew them. Took the helpers' for the merge, then drew both again from the joined card (128cf734628, DejaVu and Liberation fonts), height 740 to 584 in pages.json. The other pictures are not touched.

## comfort-money 6b675afc88 (B, bc5d10194a2)
- No conflict. structure_budgets.json and closures.json by the ledger driver (class_excess_loc 13920, max_class_loc 5418, seam_cut_total 302).
- tests/seam_map.json: "_comfort_weight" gone and "coordinator._async_restate_comfort" added, as on its branch; everything else from A.

## Files two members share, merged without conflict
tests/card.mjs (drawings, helpers), tests/card_browser.mjs, the card script, tests/features_surface.py (helpers' checks beside both appended sections). Read as merged hunks, not every line of each file.
