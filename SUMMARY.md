STATUS: FINAL

# R12 pre-intake judge: D4 (UI/UX)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (detached worktree). Inputs (exact heads in `JUDGE.json`): find/D4-k1 3, find/D4-k2 12, find/D4-k3 4 = 19 findings; verify/D4-L1, -L2, -L3: 19 verdicts each, all `confirm`.

## Cross-dimension dedupe
Already-judged dimensions at 17:20 UTC: D15 (no issues), D16 (15), D5 (30), D8 (7). None of them shares a defect, owning seam or perturbation with a D4 finding. D5's issues on docs/setup.md and docs/configuration.md describe doc text, not the flow's field order or error strings. Duplicates: 0.

## Rulings
Received 19: 19 real, 0 void, 0 duplicate. Security or privacy findings dropped: 0. `issues.jsonl` holds 16 issues: 5 medium, 11 low.
- Grouped (same owning seam, one fix): D4-k2-A3 with A4 (config-flow field emission order); D4-k2-A5 with B1 (number-field error strings get placeholders); D4-k3-3 with k3-4 (card CSS typography onto tokens/inherit).
- Severity: every finder severity is kept. D4-k2-A2 stays medium with its reach narrowed to sensor-only installs, because a number entity's own min/max override the configured range. D4-k3-2 stays medium (borderline): the chip shows only when scenario savings is on.
- Scope narrowed in the issue bodies: D4-k3-3 drops the tile `div.empty` (on-scale under HA's 14 px body). D4-k1-2 overlaps at every viewport under Roboto, wider than the stated 375 px. D4-k3-4 shows in 8 states, not 6. D4-k1-1 is an overlap of text boxes, not of ink.
- New class ids proposed, each with its `nearest` and `differs` in JUDGE.json: N-text-pitch, N-focus-order, N-field-grouping, N-error-no-bound, N-editor-no-helper. bugclasses.json is not edited by this seat.

## Judge re-measurement (load1 0.4-2.2, nproc 4; all metrics are counts or ratios, thread_factor 1.000 where printed)
At baseline, every harness reproduced its finder's number exactly. Every perturbation moved its number in the stated direction, with two exceptions that were not re-run (B1 and B2, one-line translation edits that all three lenses read moving 28->27 and 5->4).
- k2 A: money_units 4/4 -> 11/11 (scale1), 3/3 (route-pv); inverted_pairs accepted 1 -> 4 (drop-power-check), and 1 -> 0 under the judge's own seam arm (a min>=max guard in `_metering_errors`); wizard_grouping 4 -> 0 / 1 -> 0; error_keys 6 -> 5; shortest_path 1 -> 0.
- k2 B: 28/28 and 5/2680 at baseline, both null controls 0.
- k2 C: card_config wrong_entity_silent 3 -> 0, malformed_accepted 3 -> 0, editor_fields_term_no_helper 13 -> 12; blueprints 4 -> 3.
- k3 m3_look (Chromium): series_split 4 -> 0 and lane_marks_below_3 2 -> 0; chip ratio 2.63 -> 6.54; offscale 7 -> 0; font_family 3 -> 0.
- k1 m1_card (Chromium): value-axis pairs 232/35 cells -> 0 (from cells.jsonl, chip pairs separated out); chip p1 12 -> 0; outOfOrder 21 -> 0 (9 under the pipes-only arm).
- Not re-run: the k1 full 5400-cell grid and the k3 full 312-cell grid (the finders' figures).

## Limits
No Home Assistant frontend locally, so real-frontend reach is argued from code and HA selector semantics, as all three lenses also state.
