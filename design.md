# Design: `R12-SEAM-card-visual-F`

- **Size / seam**: L, `card`. **Base**: `origin/main` `b669484abf` (production code at `0ad00ad3c4` is the same). Rows 1 to 25 were measured at `7e94959af0`; since then main changed in the card only `LayoutEditor`'s closest match (#4905), which no row uses. Rows 26 to 29, S2, S4 and the previews were measured at `b669484abf`. Card lines in this note are those of `b669484abf`; Python and test lines are those of `7e94959af0`.
- **Stack**: no open pull request changes the card or `accuracy.py`. One job in flight does: `handoff/r12-fix-modes-f` `5f4e25bbdb` adds two strings in all six languages and one note in `ManualPlan.overrideHtml`. No row shares those functions, but both change the string tables: the fixer stacks on it, or on its pull request, if it is unmerged at dispatch; else starts from main. No handoff read changes the `AccuracySample(` call. Same files, other functions: `sensor.py` (#4855, #4879, #4880, #4907), `coordinator.py` (#4809, #4843, #4845, #4855, #4858, #4879, #4880, #4907), one paragraph of `docs/dashboard-card.md` (#4843, #4845), `tests/entities.py` (`handoff/r12-fix-config-validation`, `handoff/r12-fix-nzone-schema`).
- **Serial position**: R12-SEAM-card-visual-F, then R12-MOVE-M5-CARD-SPLIT, then R12-NZONE-CARD-DOCS (ADRS.md at `7f2d990df5`).
- **Refs read**: judge `e141f933` (behaviours), judge `6fc2a18a33` (leads; the brief's `118d903a` is on no ref fetched here), judge `e0e04b4012` and finder `12b16f0910` (D6-s1-94/95/96), verifiers `adcd13e8ca` (D6) and `a510ecf21a` (D5).

## 1. Verdict points and the four ids

- **dr-1** (heat-loss flag): S2 now uses `measured_power or measured_heat`; the three no-meter setups join the null control. **dr-2** (`space`): outside the backend's vocabulary by design, S4. **dr-3**: `previews/`, section 6. **dr-4**: Stack, above. **dr-5**: S2. **dr-6**: S4. **dr-7**: S8 and section 6. **dr-8**: section 7. **dr2-1** (buttons over "now" beyond 600 px): S9 *Controls*, rows 26 of sections 2 and 5, section 6; nothing else changed in revision 3.
- `D4-s1-03`, `D4-s1-04`, `D4-s2-07` and `D4-s3-04` have text now (`design-input/r12-finding-texts` `f6b271e88e`, `findings/D4.md`). All four reproduce and are in this design: rows 26 to 29. No id of this group is left open.

## 2. Owner of each concern

`C` = `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. All rows reproduce at the base. Line numbers are the base's.

| # | Item | Measured at base | Owner | Change |
|---|---|---|---|---|
| 1 | whatif-sign | all mixed cases wrong, same-sign right | C:18177 `WhatIfPanel.summary` | S1 |
| 2 | tank-minimum-null | `null` reads "0.0 °C (-45.0)"; the room minimum reads 0.0 too | same | S1 |
| 3 | rate-limited, no answer (small row) | "previous estimate" with none held | same | S1 |
| 4 | draft called saved (small row) | saved 42, dragged 48, ceiling 45: "Your saved minimum of 48" | C:17372 `html` | S1 |
| 5 | lower-floor-percent | house scale 0.8, ratio 1.2: "20 % faster"; the model runs 4 % slower | C:15018 `healthModelHtml` | S2 |
| 6 | unobservable-hidden | heat meter only, 50 samples: "Not observable without a power meter" | C:14998; rule in `thermal_model.py:1670` | S2 |
| 7 | set-point control not counted (small row) | `space_setpoint_entity` alone: unticked | C:15049; rule in `probe_install` | S2 |
| 8 | replay-partial-cost | 2 of 24 intervals set against the promise to the last sample's hour; a 10 h gap is drawn as one line | `accuracy.py:590` | S3 |
| 9 | fallback-pill (D6-s1-93) | Fallback in comfort and boost; the harness counts 1 supply write in each, 0 in auto | C:13962 `statusPill` | S4 |
| 10 | charging-state | `dhw`, `hot_water` and `defrost` read as unknown, as does `space`, which stays so (S4) | C:19189 `processRunState` | S4 |
| 11 | history-one-failure | one rejection: never fetched again | C:11180 `fetchChunk` | S5 |
| 12 | advisor-setpoint (D6-s4-81) | 9 of 12 cells recommend a set-point flagged as not covering; row text unchanged | C:14497 `advisorRows` | S6 |
| 13 | configured features offered (small row) | configured wood listed under "once turned on" | C:14593 | S6 |
| 14 | missing ranking (small row, lead 15) | absent list reads "every sensor configured" | C:15328 | S6 |
| 15 | clipped grade (small row) | grade 0, bought at 22.5 against a mean of 12.5: "flat mean price" | string `score.driver_typical_operation` | S6 |
| 16 | Hide opens (small row) | label tests `some`, click tests `every` | C:20988 | S7 |
| 17 | D6-s1-94 Escape | closes the view, 3 of 3 openings; edits lost: 0 | C:16880 `openMenu` | S7 |
| 18 | D6-s1-95 legend | 6 rows at 375 px, 2 at 1100 px | C:8712, 8717, 10035 | S7 |
| 19 | D6-s1-96, behaviour part | hint shown to a non-admin | C:23062 | S7 |
| 20 | lead 16, picker focus | a failed assign leaves focus on a dialog tab | C:15860 `sync`, C:21178 | S7 |
| 21 | lead 10, band | a hole in both edges is filled across | C:12671 `bandEnvelope` | S8 |
| 22 | lead 11, ports | hit 24.9 px at 375 px coarse (floor 44) | C:8446 | S8 |
| 23 | lead 12, quiet clash | English in every language | C:7198 | S8 |
| 24 | lead 13, labels | 1.06:1 on a dark theme that reports `darkMode` false | C:12227, 12243, 12296 | S8 |
| 25 | lead 14, tooltip | covers the crosshair at 12 of 15 positions on a 320 px chart | C:23185 | S8 |
| 26 | D4-s1-03 reset over "now" | 375 px touch, 20 pan positions: reset meets the label at 6 or 7, in 6 of 6 languages. The tile does at every touch width to 1920 px, the dialog at all but its largest sizes, and with a mouse up to a 1200 px tile or a 926 px dialog chart (table in section 6) | C:9045 `.viewctl` | S9 |
| 27 | D4-s1-04 Configure hover | page name 4.56:1 idle, 4.22:1 hovered in light; the sibling slot row falls to 3.87:1 light, 4.25:1 dark | C:9494, C:9526 | S9 |
| 28 | D4-s2-07 editor values | hours 0, 0.5, 200, "abc" and currency "EURO", "kr": 6 of 6 sent on, 6 of 6 refused by the card | C:23483 `_onValueChanged` | S9 |
| 29 | D4-s3-04 fixed type sizes | 5 left of 7 (two went with the process view): C:9463, 9467, 9481, 9499, 9504 | `cardStyleBlock` | S9 |

## 3. Shape

New strings are named here in prose. Each lands in all six languages; `tests/card.mjs` compares the key sets.

**S1, what-if summary.** All five result figures, and `compressor_starts`, go through the existing `num` helper; null is absent. Round both money ends first, then sort them signed:

| rounded ends (low, high) | text |
|---|---|
| 0, 0 | `whatif.same_cost` |
| low ≥ 0 | `whatif.dearer_per_month`, low–high |
| high ≤ 0 | `whatif.cheaper_per_month`, magnitudes ascending |
| low < 0 < high | new: between {less} less and {more} more per month |

So 0 and +48 reads "0–48 more", no longer "about the same". A `rate_limited` answer with no figure shows one new sentence, "too soon after the last simulation, try again in a few seconds", not `whatif.rate_limited`. The clamp note compares with the published `dhw_min_temperature`: a saved value above the ceiling keeps `whatif.clamped_warning`; a lowered draft gets a new sentence that says "the minimum you chose". A saved value above the ceiling is lowered silently today, against `docs/dashboard-card.md`, so its note moves with this row.

**S2, Health reads the backend's predicate.** Two booleans, computed where the rules live:
- `ModelStatusSensor` `heat_loss` gains an observable flag: `measured_power or measured_heat` of `probe_install`. Not `learner_unmetered`, which says whether the learner may run. Not `metered_heat_basis`: that asks whether heat may be a loss basis (#4671); this flag only says a meter is assigned, and `measured_power` already counts a power sensor marked as the pump's estimate, so heat is treated the same. An install whose only heat reading is such an estimate therefore reads as observable; a test row pins it. The card stops testing `heat_pump_power_entity`. `health.model_unobservable` then reads "without a power or heat meter" in six languages, as does its sentence in `docs/dashboard-card.md`.
- `OptimizationStatusSensor` gains a control-connected flag: `bool(probe_install(config).writes)`. `space_setpoint_entity` is not in `setup_topology`'s slots, so the card cannot decide this itself.
- An absent flag (old backend, cached card) falls back to today's test.
- Lower floor: the comparison with the settings uses `ratio × heat_loss.scale` (scale 1 when not finite). "{v} % of the house-wide estimate" keeps `ratio`, which is what it states.

**S3, replay compares like with like.** `AccuracySample` gains an optional interval length in hours, set from `elapsed` at `coordinator.py:9745` and round-tripped by `as_dict`/`from_dict`; absent reads None. `replay()` and `measured_since` publish three more keys under `measured`: the interval lengths, the hours whose cost was measured, and the promise summed over exactly those intervals (`promise(t) − promise(t − h)`). An unpriced sample is None in `cost`, no longer `0.0` added to the sum. The card prints that promise, adds "measured over {h} of 24 hours" below 23.5 h, and starts a new path wherever `t − h` is later than the previous `t`. If any priced sample lacks a length (the first day after the update), it states the measured cost alone.

```mermaid
sequenceDiagram
  participant R as coordinator recorder
  participant A as accuracy.py
  participant S as MonthlySavingsSensor
  participant C as replayHtml
  R->>A: AccuracySample(when, actual_cost, interval length)
  A->>A: replay(): promise over the measured intervals only
  A->>S: plan_replay.measured + lengths, hours, promise
  S->>C: sentence and broken paths, no sum in the card
```

**S4, pump state.** `statusPill`, in its `no plan` branch after the first-solve test: when `switch.*_optimizer_active` has `mode` `comfort` or `boost`, return a new pill (tone accent, "Comfort/Boost: running without a plan"). Boost switches (`BoostStrip.resolve`) in mode auto: `_planned_duty` returns their duty with no plan, but the write itself was not traced. #4854's work (now #4907) gives comfort a fixed duty there, so run this again on the merge base: extend `findings.py --only supply_on_without_plan` with that cell first; include them only if it counts a write. `processRunState` reads the duty through a new reader over the words of `pump_mode._DUTY_WORDS`, folded as `_fold` does. A duty state of `space` is not one of those words: `served_duty("space")` is None, so the backend ignores it too and the finder's `space` cell stays unknown by design. The test drives `heating`, `heat` and `space heating`; the body says the `space` cell does not move. `pump_mode.py` is not changed:

| duty | `hp` | `dhw` |
|---|---|---|
| dhw | true | true where the plant has a diverter, whatever the plan or probes say |
| space (`heating`, `heat`, `space heating`) | true | false |
| idle | false | false |
| defrost, unknown, `on`/`off` | as today | as today |

`heat_pump_switch_entity` off still wins.

**S5, history retries.** The `catch` drops only its own chunk and sets a retry time 60 s ahead, for the current `generation` only. One predicate (empty recorder, or before the retry time) replaces the three reads of `unavailable` at C:11039, 11112 and 11386. The wait is required: `finish` renders, a render calls `ensure`, so an immediate retry would loop. An empty recorder still switches history off.

**S6, advisor text.** `covers_heaviest_window === false` (top level of the attributes) selects a new detail: no set-point in the range covers the heaviest draw, this is the closest. Apply stays. Opt-in rows: a feature whose advisor entity exists is left out (`_wood_burn_advisor`, `_compressor_frequency_advisor`; fuse: `fuse_advisor` on `_cost_monthly_peak_power`); one configured (`setup_topology.wood_tank`; `compressor_freq_sensor` slot) with its sensor off shows only `advisor.optin_sensor_off`. `advisor.empty` becomes true in both cases: "No sensor ranking to show. It is left out when every optional temperature sensor is configured." The typical-operation line becomes "bought at the day's mean price or above": the drivers and their residual sum to the grade, so all-zero drivers mean a grade of 0.

**S7, dialog.**
- Escape: `preventDefault` in the slot menu's and the picker's handlers. A `keydown` listener on the dialog closes an open picker first, because a click-opened picker keeps focus on a tab, outside the picker's handler. That picker is D6-s1-94's sibling: one Escape closes the view there too.
- Focus: `sync` calls `attachBody` after `showModal`, which otherwise takes the focus back; the failure branch sets `pickerFocus` before it renders. Measured: a rejected assign then ends on `.sp-select`, a successful one on the setup row, and scroll restore is unchanged.
- Legend: the three `ha-card` chip selectors match nothing, as chips exist only in the dialog. Drop the prefix from all three. Changing only `.legend-chips` squashes the chips to 88 px high; with all three it is one row of 35.5 px (44 px coarse). Focus scrolls a chip into view: under the change, 4 of 10 are only 48–62 % visible when focused.
- Fold: the click closes when `aria-expanded` is `true`. Hint: the assign hint needs `isAdmin`; the editing hint is unchanged.

**S8, drawing.** The band pairs line segments: a run lies inside one low and one high segment, so a joint hole ends it. Port radius: `_targetMinPx() * unitsPerPx / 2`, floored at 16 and capped at half the distance to the nearest port of another box unless that is below 16; uncapped, overlaps rise from 3 to 6 at 375 px coarse. `quietOverlapProblem` returns kind, window, other and day; both callers word it through `L` with the existing `whatif.days_*` names. The three labels take `--hpo-text`: 13.03:1 on that dark theme. Tooltip: place from the crosshair's drawn x, not the pointer's (the line snaps to a sample; anchored at the pointer a bounded box still covers it at 3 of 14). Where the box does not fit its side, use the wider one, bounded to that side less the 14 px gap and 4 px margin, with only its labels wrapping: a value and its unit stay on one line. Run `fitWhy` again after wrapping.

**S9, the four D4 rows.**
- *Controls*: the overlay is kept only where it clears the label. One predicate, asked by `_chartBlock` where it calls `controlsHtml` (C:22866): the buttons get their own row when `4 + _targetMinPx()`, the overlay's foot, reaches past the label's top, `(top + 4) × drawn width / VIEW_W` (baseline less one font size, so it is safe for any font whose ascent is at most 1 em). `renderChart` returns `top`, the first panel's (C:12220). The 4s are the overlay's `top` and the label row's offset (C:12219): name each once. An unmeasured chart (width 0) keeps the overlay, as today; `_refitCharts` already renders again when the width changes. The row is a class on `.viewctl`: `position: static`, centred, opaque; it already precedes the drawing. No media query: the cause is the drawn size of the label's row against the button height, and both pointer and width only feed that. The tooltip's top must then add the drawing's own offset in the wrapper. Result: every touch size to 1920 px gets the row; with a mouse, a tile chart up to 1282 px and a dialog chart up to 996 px; a 1280 x 800 mouse dialog keeps the overlay. Cost: the chart block is 48 px taller on touch, 28 px with a mouse, and there the buttons show without hovering. The drawing keeps its height.
- *Hover*: `.setup-chip-hit:hover + .setup-chip` keeps its border change and loses the fill. `.setup-hit:hover` swaps the wash for a 1 px border, under `:not(:focus-visible)` so the focus ring stays and `:not(.setup-fold-hit)` so the fold row stays plain.
- *Editor*: `parseConfig`'s hours and currency tests become two predicates that `_onValueChanged` also calls. A refused value is kept as a draft that `_data()` returns (`set hass` rebuilds the form at each state update), shown through the form's `error` map with the existing `errors.cfg_hours` or `errors.cfg_currency` text, and left out of `config-changed`: the last valid value stays, or the key is absent if there was none. A valid value or a new `setConfig` clears the draft.
- *Type*: titles take `--hpo-text-sm`, slot rows and the three 11-unit rules `--hpo-text-xs`. `.setup-svg > g` pins both to 12 and 13 drawing units, because the drawing already grows with the dialog and `--hpo-type-scale` would count twice. At these pins title and slot rows render as before; only the 11-unit labels change, to 12. The `wrapExtra(x, 11)` width follows.

**Invariants.** The card adds no service call and writes nothing new. No published key is removed or renamed. Texts for a full day, same-sign money, a covering set-point and mode auto are byte-identical.

## 4. Alternatives that lost

- **Card copies of the metering and control rules**: `space_setpoint_entity` never reaches the card, and duty-cycle installs would still be misread.
- **Interval length guessed from sample gaps**: `pairs_interval` admits 0.05–2 h, so a skipped interval and a long one look the same.
- **A failure flag from `_with_sensor_advisor`**: a second `coordinator.py` hunk under nine open pull requests, for one low sentence.
- **Duty words published on `setup_topology`**: twelve constant strings on two plan sensors. A card table with a parity test costs less.
- **Moving the "now" label**: it has a fixed row so that three labels never meet (C:12210); any row under the buttons collides at some pan.
- **`@media (max-width: 600px), (hover: none), (pointer: coarse)`** for the buttons' row: cures touch, but a mouse still meets the label at 3 of 20 pans at 768 x 1024 and at 812 x 375. No viewport width can say it: the dialog's chart follows the window's height too (C:9179), so a 1920 x 375 window still collides.
- **The row at every size**: costs 28 px on wide mouse layouts that have no fault.
- **A lighter hover tint**: light idle is 4.56:1, so any visible tint falls below 4.5.
- **Clamping hours in the editor**: typing 200 would store 168 unasked.
- **`learner_unmetered` in the flag**: observable on setups with no meter (dr-1).
- **Tooltip under the chart**: 15 of 15 leave the chart, by 57 px past the dialog body.
- **A permanent stop after N history failures**: a wall display never reloads, so it would keep the defect.

## 5. Sibling sites

- `grep -n '"Escape"' C`: 3 handlers. Menu and picker change; the layout editor already prevents the default.
- `grep -nE '^\s*ha-card[ .]' C`: 5 selectors, 3 dead, all in S7.
- `grep -n 'hpo-ink' C`: in chart SVG text only the three labels. The Process view's `.pv-*` rules and the `--hpo-surface-2` tiles pair with their own surface: out of scope.
- `:hover` rules with a fill or background in the style block: 6. The two over Setup text change; the slot menu, fact row, expand and remove buttons keep primary or crit text.
- What the buttons can cover: they are drawn by one function for tile and dialog (C:22866), and both are swept. The label's row is the first in the first panel; the estimated-prices label sits one row lower and the room reading on that row or in a lower panel, so clearing "now" clears both.
- `font-size` in pixels in the style block: the 5 of row 29. The savings replay's literals (C:15271-15301) are SVG attributes, which cannot read a token, and its phone rule keeps its scale: out of scope.
- Editor keys that `parseConfig` can refuse: the rest come from boolean, text or entity selectors.
- `Number(x)` printed on a nullable figure: the four temperatures in `summary`. The other sites found (C:14216, 14410, 14423, 15337) get no null at this base.
- Missing read as empty: C:15328 is S6. `healthPillHtml` (C:14733), `advisorInboxHtml` (C:14600) and `_savingsPageHtml` (C:22897) have the same form and no finding: the fixer measures each, and carries one that reproduces.

**D12 matrix**

| Setup | Present | Absent (null control: as today) |
|---|---|---|
| hot water / diverter | duty `dhw` lights the branch; tank minimum shown when a number | no tank: no tank line; no diverter: `dhw` false |
| two-zone | lower row uses scale × ratio | no lower row |
| buffer, mixing valve, layouts | ports checked on all three `qaTopologies` | radius 16 |
| wood / extra heat | opt-in row follows entity and configuration | row as today |
| power meter | observable; cost compared | `replay.no_meter`; the row as the heat meter's |
| heat meter (energy or thermal power), or flow with both probes, with or without control | observable | null control, all "Not observable" as today: nothing assigned; switch alone; set-point alone; switch and set-point; on/off switch; electric energy counter alone |
| switch / space set-point / frequency control | control ticked | unticked |
| duty entity | the words of `_DUTY_WORDS` read | absent, or another word such as `space`: switch, flow, power as today |
| compressor frequency sensor | opt-in shows the sensor step only | both steps |
| phone / wide, light / dark | legend row, wrapped tooltip | wide layout and valid editor values byte-identical |
| "now" label × touch / mouse × tile / dialog, 320 to 1920 px | buttons in their own row wherever they would reach it | label outside the window: same rule, same layout; 1280 x 800 mouse dialog: overlay as today |
| tariff, price source | not touched | identical |

## 6. Evidence, by file

- **Failing tests first.** `tests/card.mjs`: S1 (table above plus null), S2, S4 (pill × 5 modes; each duty word), S5 (reject once, clock +59 s and +61 s), S6, fold, hint, band, clash in `sv`; S9: the six refused editor values send no refused key and set `error`, null: 48 and "sek" pass; no pixel `font-size` in the setup rules (today's pins of 11px at 4142 move with it). `tests/card_browser.mjs`: Escape × 3 menus and × 2 picker openings, second Escape closes the view, legend rows at 375 and 1280 px, picker focus, tooltip at 15 positions with the box width in the check's text (dr-7), all three buttons and the "now" box at 20 pans in six languages, tile and dialog, at 375 x 812, 812 x 375 and 768 x 1024 with touch (a context with `isMobile` and `hasTouch`: it matches both `(pointer: coarse)` and `(hover: none)`) and at 768 x 1024 with a mouse; null: at 1280 x 800 with a mouse the dialog keeps the overlay and counts 0; the check first asserts that the label moved across the plot, contrast on hover of page name and empty slot, port diameter and overlap count, label contrast. `tests/features_surface.py` (`tests/features.py` has little room left): `measured_since` with 2 of 96, a 10 h gap, an unpriced sample, a sample without length; null: the existing full-day check. `tests/entities.py`: the two flags over every row of section 5's meter lines, the three no-meter setups first, the attribute pins at 15444 and 15465, the exact `heat_loss` dict at 6815.
- **Parity.** `tests/plan_view.py` adds `_DUTY_WORDS` to its payload; `tests/card.mjs` drives every word. Null: an unknown word gives null.
- **Finder's harnesses, both ends.** `findings_card.mjs` (`escape_closes_view` 3 → 0, `null_escape_no_menu_closes_view` stays 1, `legend_rows_375px` 6 → 1, 1100 px stays 2); `findings2.py --only nonadmin_assign_hint` 1 → 0; `whatif_sign.mjs`; `h_card.mjs`, `h_card2.mjs`, `h_health.py`. `h_card.mjs` errors on its charging, setup-click and pill rows at this base: those rest on the tests above. `dhw_setpoint_covers` counts the backend and stays 9.
- **D4 rows** have no committed round-12 harness: the finder's metric and perturbation in `findings/D4.md` are the evidence, rebuilt as the tests above.
- **Mutation proof.** `accuracy.py`: the promise sum and the unpriced branch. `sensor.py`: each flag's operator. Card: signed sort, the controls predicate's comparison and its target size, retry clock, `aria-expanded`, port cap, each editor predicate's bound.
- **Goldens.** Card states that move are claimed in `tests/golden/card_claimed_drift.txt`, read from `node tests/card_drift.mjs`. No solver golden moves.
- **Previews**, from a throwaway patch of the card at `b669484abf` in headless Chromium, light and dark, 375 and 1280 px: `previews/legend.png` and `previews/tooltip.png` (full plant, no hot water, no lower floor), `previews/pill.png` (comfort, boost), `previews/controls-setup.png` (rows 26, 27, 29). The pill's text there is English only. Measured, before to after:
  - Legend at 375 px: 7 rows to 1 (6 to 1 without hot water); the row is 35.5 px high and the rest scrolls. At 1280 px 2 rows, unchanged. The lower floor adds no chip.
  - Tooltip over the crosshair, 14 positions in the 375 px dialog: 9 to 0 full, 5 to 0 without hot water, 11 to 0 without the lower floor; of 15 at 1280 px: 4, 3, 4 to 0. Box width in that 375 px dialog 201–238 to 151–211 px (full). Trade-off: the wrapped box is taller, up to 251 px from 194 px, and runs past the chart's foot at 4 of 14 positions against 1.
  - Known fault of the patch, not of the shape: at 375 px it also wraps values, so some "°C" stand alone. Keeping them together was not rendered; the fixer re-measures the 14 positions with it.
  - Reset over "now": 6 or 7 of 20 pans to 0 in every language.
  - Buttons and "now" at every width: `spike/controls_sweep.mjs` on the card and on `spike/controls_row.py`'s patch of it. Commands: `node spike/controls_sweep.mjs <payload> gap | python3 spike/controls_summary.py`, again with `CARD=<patched card>`; the payload is `tests/plan_view.py`'s. A size meets when the vertical gap between label and buttons is 0 or less, so it holds for every pan and language. Patched: every width at height 800 and each tenth at 375 and 1200; unpatched: each second width, same heights.

    ```
    unpatched touch tile sizes 1123 meet 1123 at 320-1920 px own row 0 least gap -27.5 px
    unpatched touch dialog sizes 1123 meet 1099 at 320-1920 px own row 0 least gap -28.0 px
    unpatched mouse tile sizes 1123 meet 629 at 320-1216 px own row 0 least gap -14.1 px
    unpatched mouse dialog sizes 1123 meet 578 at 320-1920 px own row 0 least gap -14.2 px
    patched   touch tile sizes 1923 meet 0 own row 1923 least gap 17.9 px
    patched   touch dialog sizes 1923 meet 0 own row 1923 least gap 17.9 px
    patched   mouse tile sizes 1923 meet 0 own row 1175 least gap 1.8 px
    patched   mouse dialog sizes 1923 meet 0 own row 1005 least gap 2.1 px
    ```

    Real pans, 20 across the plot, worst of six languages, dialog, reset / any button, before (after: 0 / 0 in every cell, tile too):

    | touch 375 x 812 | touch 812 x 375 | touch 768 x 1024 | touch 1280 x 800 | mouse 768 x 1024 | mouse 1280 x 800 |
    |---|---|---|---|---|---|
    | 4 / 10 | 2 / 5 | 2 / 5 | 2 / 3 | 2 / 3 | 0 / 0 |

    `previews/controls-wide.png`: before and after at 1024 x 768 and 812 x 375 touch, 768 x 1024 and 1280 x 800 mouse, light and dark.
  - Setup hover contrast: 4.22 and 3.87 to 4.56 in light, 4.63 and 4.25 to 5.21 in dark. Setup text outside its box, at 375, 1280 and 1920 px on the three `qaTopologies`: 0 to 0.
  - The finder's harness counts 6 legend rows on its own fixture; this one draws 10 chips.
- **Budgets.** `card_clone_copies` and `card_rule_copies` in `tests/ci_budgets.json` must not rise; `coordinator.py` gains one line, paid in that file. Re-measure at the merge base.

## 7. Text and carries

- In the same diff, `docs/dashboard-card.md`: the Fallback row and a new pill row (line 73), the legend on a phone, Escape, the money range and the clamp note, the replay paragraph, the set-point row, the opt-in section, the advisor's empty text, the checklist, the view controls' own row. Under dr-8, only sentences this diff changes; if one is a row of #4525, the body names it. Name D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04, D6-s1-93/94/95/96, D6-s4-01, D6-s4-81 in the body.
- Comments that become false move with their code (ADR-R12-049): C:15860 on focus before `showModal`, C:21188 on focus after a failure, C:8712 on "the card's own chips".
- Carry: R12-TEXT-docs-mechanics (the rest of D6-s1-96). Carry: R12-MOVE-M5-CARD-SPLIT (the duty table and the retry predicate are new single owners; keep them single).
- **Churn**: production `heatpump-optimizer-card.js`, `accuracy.py`, `sensor.py`, one line of `coordinator.py`; one document; five test files. One pull request.
