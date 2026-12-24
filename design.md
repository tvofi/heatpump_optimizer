# Design: `R12-SEAM-card-visual-F`

- **Size / seam**: L, `card`. **Base**: `origin/main` `7e94959af0` (holds #4867 and #4904). Every figure below was measured there.
- **Stack**: the fixer starts from `origin/main`. At this base no open pull request and no r12 handoff on origin changes `heatpump-optimizer-card.js` or `accuracy.py`. Shared files, other functions: `sensor.py` (#4854, #4879, #4880), `coordinator.py` (#4809, #4843, #4845, #4854, #4855, #4858, #4859, #4879, #4880), `docs/dashboard-card.md` (#4854, #4859). `handoff/r12-fix-config-validation` and the three coord-stack handoffs were not on origin when read: re-check them, and stack on any that changes the `AccuracySample(` call at `coordinator.py:9745`.
- **Serial position**: R12-SEAM-card-visual-F, then R12-MOVE-M5-CARD-SPLIT, then R12-NZONE-CARD-DOCS (ADRS.md at `7f2d990df5`).
- **Refs read**: judge `e141f933` (behaviours), judge `6fc2a18a33` (leads; the brief's `118d903a` is on no ref fetched here), judge `e0e04b4012` and finder `12b16f0910` (D6-s1-94/95/96), verifiers `adcd13e8ca` (D6) and `a510ecf21a` (D5).

## 1. Not built: four ids without text

`D4-s1-03`, `D4-s1-04`, `D4-s2-07`, `D4-s3-04`: no remote ref holds their round-12 claim, evidence or harness; only register and plan rows cite them. The round-9 and round-11 files under these ids are other findings. They stay open carries of round 12. The pull request body names all four as unbuilt.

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
| 10 | charging-state | `space`, `dhw`, `hot_water` and `defrost` all read as unknown | C:19189 `processRunState` | S4 |
| 11 | history-one-failure | one rejection: never fetched again | C:11180 `fetchChunk` | S5 |
| 12 | advisor-setpoint (D6-s4-81) | 9 of 12 cells recommend a set-point flagged as not covering; row text unchanged | C:14497 `advisorRows` | S6 |
| 13 | configured features offered (small row) | configured wood listed under "once turned on" | C:14593 | S6 |
| 14 | missing ranking (small row, lead 15) | absent list reads "every sensor configured" | C:15328 | S6 |
| 15 | clipped grade (small row) | grade 0, bought at 22.5 against a mean of 12.5: "flat mean price" | string `score.driver_typical_operation` | S6 |
| 16 | Hide opens (small row) | label tests `some`, click tests `every` | C:20988 | S7 |
| 17 | D6-s1-94 Escape | closes the view, 3 of 3 openings; edits lost: 0 | C:16880 `openMenu` | S7 |
| 18 | D6-s1-95 legend | 6 rows at 375 px, 2 at 1100 px | C:8712, 8717, 10035 | S7 |
| 19 | D6-s1-96, behaviour part | hint shown to a non-admin | C:23057 | S7 |
| 20 | lead 16, picker focus | a failed assign leaves focus on a dialog tab | C:15860 `sync`, C:21178 | S7 |
| 21 | lead 10, band | a hole in both edges is filled across | C:12671 `bandEnvelope` | S8 |
| 22 | lead 11, ports | hit 24.9 px at 375 px coarse (floor 44) | C:8446 | S8 |
| 23 | lead 12, quiet clash | English in every language | C:7198 | S8 |
| 24 | lead 13, labels | 1.06:1 on a dark theme that reports `darkMode` false | C:12227, 12243, 12296 | S8 |
| 25 | lead 14, tooltip | covers the crosshair at 12 of 15 positions on a 320 px chart | C:23180 | S8 |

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
- `ModelStatusSensor` `heat_loss` gains an observable flag: `learner_unmetered(config) is None or probe_install(config).measured_heat`. The card stops testing `heat_pump_power_entity`.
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
  S->>C: sentence and broken paths; no sum in the card
```

**S4, pump state.** `statusPill`, in its `no plan` branch after the first-solve test: when `switch.*_optimizer_active` has `mode` `comfort` or `boost`, return a new pill (tone accent, "Comfort/Boost: running without a plan"). Boost switches (`BoostStrip.resolve`) in mode auto: `_planned_duty` returns their duty with no plan, but the write itself was not traced. Extend `findings.py --only supply_on_without_plan` with that cell first; include them only if it counts a write. `processRunState` reads the duty through a new reader over the words of `pump_mode._DUTY_WORDS`, folded as `_fold` does:

| duty | `hp` | `dhw` |
|---|---|---|
| dhw | true | true where the plant has a diverter, whatever the plan or probes say |
| space | true | false |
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

**S8, drawing.** The band pairs line segments: a run lies inside one low and one high segment, so a joint hole ends it. Port radius: `_targetMinPx() * unitsPerPx / 2`, floored at 16 and capped at half the distance to the nearest port of another box unless that is below 16; uncapped, overlaps rise from 3 to 6 at 375 px coarse. `quietOverlapProblem` returns kind, window, other and day; both callers word it through `L` with the existing `whatif.days_*` names. The three labels take `--hpo-text`: 13.03:1 on that dark theme. Tooltip: where the box fits neither side, bound its outer width to the wider side less the 14 px gap and 4 px margin, and let its rows wrap there. Bounded without wrapping, spilled text still covers 3 of 15.

**Invariants.** The card adds no service call and writes nothing new. No published key is removed or renamed. Texts for a full day, same-sign money, a covering set-point and mode auto are byte-identical.

## 4. Alternatives that lost

- **Card copies of the metering and control rules**: `space_setpoint_entity` never reaches the card, and duty-cycle installs would still be misread.
- **Interval length guessed from sample gaps**: `pairs_interval` admits 0.05–2 h, so a skipped interval and a long one look the same.
- **A failure flag from `_with_sensor_advisor`**: a second `coordinator.py` hunk under nine open pull requests, for one low sentence.
- **Duty words published on `setup_topology`**: twelve constant strings on two plan sensors. A card table with a parity test costs less.
- **Tooltip under the chart**: 15 of 15 leave the chart, by 57 px past the dialog body.
- **A permanent stop after N history failures**: a wall display never reloads, so it would keep the defect.

## 5. Sibling sites

- `grep -n '"Escape"' C`: 3 handlers. Menu and picker change; the layout editor already prevents the default.
- `grep -nE '^\s*ha-card[ .]' C`: 5 selectors, 3 dead, all in S7.
- `grep -n 'hpo-ink' C`: in chart SVG text only the three labels. The Process view's `.pv-*` rules and the `--hpo-surface-2` tiles pair with their own surface: out of scope.
- `Number(x)` printed on a nullable figure: the four temperatures in `summary`. The other sites found (C:14216, 14410, 14423, 15337) get no null at this base.
- Missing read as empty: C:15328 is S6. `healthPillHtml` (C:14733), `advisorInboxHtml` (C:14600) and `_savingsPageHtml` (C:22897) have the same form and no finding: the fixer measures each, and carries one that reproduces.

**D12 matrix**

| Setup | Present | Absent (null control: as today) |
|---|---|---|
| hot water / diverter | duty `dhw` lights the branch; tank minimum shown when a number | no tank: no tank line; no diverter: `dhw` false |
| two-zone | lower row uses scale × ratio | no lower row |
| buffer, mixing valve, layouts | ports checked on all three `qaTopologies` | radius 16 |
| wood / extra heat | opt-in row follows entity and configuration | row as today |
| power meter | observable; cost compared | `replay.no_meter` |
| heat meter, or flow with both probes | observable | unobservable text |
| switch / space set-point / frequency control | control ticked | unticked |
| duty entity | words read | switch, flow, power as today |
| compressor frequency sensor | opt-in shows the sensor step only | both steps |
| tariff, price source | not touched | identical |

## 6. Evidence, by file

- **Failing tests first.** `tests/card.mjs`: S1 (table above plus null), S2, S4 (pill × 5 modes; each duty word), S5 (reject once, clock +59 s and +61 s), S6, fold, hint, band, clash in `sv`. `tests/card_browser.mjs`: Escape × 3 menus and × 2 picker openings, second Escape closes the view, legend rows at 375 and 1280 px, picker focus, tooltip at 15 positions, port diameter and overlap count, label contrast. `tests/features.py`: `measured_since` with 2 of 96, a 10 h gap, an unpriced sample, a sample without length; null: the full-day check at 82122. `tests/entities.py`: the two flags, the attribute pins at 15444 and 15465, the exact `heat_loss` dict at 6815.
- **Parity.** `tests/plan_view.py` adds `_DUTY_WORDS` to its payload; `tests/card.mjs` drives every word. Null: an unknown word gives null.
- **Finder's harnesses, both ends.** `findings_card.mjs` (`escape_closes_view` 3 → 0, `null_escape_no_menu_closes_view` stays 1, `legend_rows_375px` 6 → 1, 1100 px stays 2); `findings2.py --only nonadmin_assign_hint` 1 → 0; `whatif_sign.mjs`; `h_card.mjs`, `h_card2.mjs`, `h_health.py`. `h_card.mjs` errors on its charging, setup-click and pill rows at this base: those rest on the tests above. `dhw_setpoint_covers` counts the backend and stays 9.
- **Mutation proof.** `accuracy.py`: the promise sum and the unpriced branch. `sensor.py`: each flag's operator. Card: signed sort, retry clock, `aria-expanded`, port cap.
- **Goldens.** Card states that move are claimed in `tests/golden/card_claimed_drift.txt`, read from `node tests/card_drift.mjs`. No solver golden moves.
- **Previews** for the reviewer: legend, picker, ports, tooltip and pills, light and dark, 375 and 1280 px. This note has none, as it changes no layout beyond the measured figures.
- **Budgets.** `card_clone_copies` and `card_rule_copies` in `tests/ci_budgets.json` must not rise; `coordinator.py` gains one line, paid in that file. Re-measure at the merge base.

## 7. Text and carries

- In the same diff, `docs/dashboard-card.md`: the Fallback row and a new pill row (line 73), the legend on a phone, Escape, the money range and the clamp note, the replay paragraph, the set-point row, the opt-in section, the advisor's empty text, the checklist. Name D6-s1-93/94/95/96, D6-s4-01, D6-s4-81 in the body.
- Comments that become false move with their code (ADR-R12-049): C:15860 on focus before `showModal`, C:21188 on focus after a failure, C:8712 on "the card's own chips".
- Carry: R12-TEXT-docs-mechanics (the rest of D6-s1-96). Carry: R12-MOVE-M5-CARD-SPLIT (the duty table and the retry predicate are new single owners; keep them single).
- **Churn**: production `heatpump-optimizer-card.js`, `accuracy.py`, `sensor.py`, one line of `coordinator.py`; one document; five test files. One pull request.
