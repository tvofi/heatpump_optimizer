STATUS: FINAL
# R12 pre-intake finder: D4 slice 3 of 3 (seat s3, step M3 "professional look")

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, read and run in a detached worktree.
Slice rule: `dev/audit/config/scopes.json` D4 has `seats` {s1,s2,s3}; 0-based index 2 (s3) leaves remainder 2 = k-1, so this seat owns s3 = step M3 (D4.md section 3) over the whole D4 universe.
Criterion file: `dev/governance/dimensions/criteria/D4-criteria.md` (P1-P4, F1-F4, I1-I3); M3 maps to P3 (one look) and, for empty/error states and marks, P2.

## Harness
`dev/audit/rounds/round12/D4/m3_look.mjs` (in this commit; drop it into a baseline worktree at the same path). It slices `tests/card_browser.mjs`'s own gridStates fixtures, drive steps and page instrument out of that file's source at run time, adds the card_drift states the grid does not name, and drives the production card in Chromium (Playwright as pre-installed), measuring with getComputedStyle/getBoundingClientRect. Perturbation patches: `dev/audit/rounds/round12/D4/perturbations/*.patch`. Full run logs: `run_375_1280.txt`, `run_1920.txt`.

## Items covered (universe and examined)
- Enumerator: `HPO_PLANDATA=$T/plan.json node dev/audit/rounds/round12/D4/m3_look.mjs --list` -> 78 states (`universe.txt`): 49 gridStates + 3 Savings scenario states + 26 ported (23 card_drift states the grid does not name, plus x_wood_lane_expanded).
  - Cells: 78 states x {light, dark} x {375x812, 1280x800} = 312; examined 312 (`RESULT` line `cells=312 threw=0`, `missed_cells=0`, `page_errors=0`).
  - Plus 78 x {light, dark} x 1920x1080 = 156 cells for the dialog type scale (`cells=156 threw=0`).
- Brief's universe `node tests/card_drift.mjs --list`: universe=50; examined=49. 18 by the same name in the grid, 23 ported to browser drives (x_ prefix), 8 mapped to a grid equivalent (`drift_map.tsv`: plan_inline, expanded_plan, draft_dirty_menu_open, draft_mid_drag, picker_open_filtered, layout_editing_dragged, layout_editing_tidy, reduced_motion: every cell runs reduced-motion). not_reached: editor_schema (a schema dump for Home Assistant's ha-form, which has no local renderer).
- Language axis: en for all cells plus sv-SE for x_plan_inline_sv and x_boost_running_sv. da, de, fi, nb not run: the M3 metrics key on computed paint/type per selector and do not depend on text (geometry by language is M1's step).

## Findings: 4 (findings.jsonl)
| id | criterion | severity | metric (base -> perturbed) |
|---|---|---|---|
| D4-k3-1 | P3, P2 | medium | lane slots outside the token layer: series_split 4 -> 0; lane_marks_below_3 2 -> 0 (space lane 2.70:1 light, wood lane 1.91:1 dark) |
| D4-k3-2 | P2, P3 | medium | Savings scenario chip active: contrast 2.63:1 -> 6.54:1 |
| D4-k3-3 | P3 | low | off-scale type (scenario block, assistant brief, receipt total, tile .empty): offscale_font_selectors 7 -> 0 |
| D4-k3-4 | P3 | low | setup-assistant buttons in the UA font: font_family_off_selectors 3 -> 0 |

DX0 matters found: 0.

## Non-findings (checked, held)
- Headline numbers: 268 rows of `.tile-n` / `.hl-value` / `.receipt-total` across the 312 cells share one font size and bottom edge within 0.5 px (0 misaligned; computed from final.json).
- Text colour tokens: every HTML text run (11,284 at 375/1280; 5,650 at 1920) computes a colour that is a --hpo-* literal or an HA theme variable of its theme (`RESULT offtoken_text_selectors=0`).
- Series colours: every series key other than the lane-drawn dhw_slots/space_slots keeps one colour per theme across chart marks and legend dots over all states, and each has distinct light and dark literals (price, actioned, outdoor, dhw_temp, house_temp, solar, heat_space, heat_dhw, quiet bands). Dashed legend dots (solar, heat_dhw) paint a gradient from seriesPaint: read from source (6374), not measured by the harness's backgroundColor read.
- Empty and error states (no_plan, no_plan_expanded, x_savings_empty, x_advisor_empty, x_setup_not_published, history_unavailable, x_history_pending, pin_fail, save_fail, status_fallback, status_stale, boost_no_entry, dhw_clamped): colours on tokens (crit/warn/text-2 pairs per theme); type on scale except the tile .empty (in D4-k3-3).
- Font weights: 400/500/600 only across all runs. Font family: every text-bearing element and form control but the three .asst-btn computes the host font.
- Console: 0 page errors in 468 cells (P4).
- Locked/past lane slots (fill-opacity 0.35) read 1.46-1.72:1: a deliberate fade, printed by the harness, not counted.

## Coverage gaps
- Real Home Assistant frontend render: `unfinished` (no HA frontend locally; D4.md Limits). The tile `.empty` size in D4-k3-3 depends on the host's font-size; measured under the P9 grid's stub host.
- editor_schema (above). Spacing-token consistency (padding/margin literals) was not measured numerically: no finding claimed.
