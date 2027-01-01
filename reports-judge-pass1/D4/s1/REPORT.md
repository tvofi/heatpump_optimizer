# D4-s1: the card in a real browser (D4.M1), round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. linux x86_64, 4 CPU, node 22, Chromium headless shell 1260. 4 findings, 15 non-findings.

## Method

`grid.mjs` runs the drift gate's own state drivers against the real DOM in Chromium: 50 states x 6 languages x 375/768/1280 px x light, dark, reduced motion and coarse pointer (3600 cells). It reuses the browser lane's in-page instrument and adds: target sizes without the spacing exception, text past its box, Tab walk with focus ring, layout shift on hover, console errors, and the hit-tested width of the editor pipes. `controls.mjs` plants one defect per rule to show the zeros can move.

`ha_frontend.mjs` runs the baseline card in a Home Assistant 2026.12.4 the seat installed from PyPI (own venv, own config, onboarding marked done): tile, dialog and the editor's real `<ha-form>`, 6 languages x 3 widths x light and dark.

Two drivers miss in a browser and were completed in the harness: the slot menu is reopened after the simulated cost's late render, and the picker's fold is opened first (finding 03).

## Findings

### D4-s1-01 (medium, bug, P9): Setup page cuts 80 of 186 sensor rows in da, de, nb, sv; two German rows read the same

With the payload topology.describe_setup publishes and the unset inputs unfolded, 80 of 186 Setup-page sensor rows end in an ellipsis: de 22/31, da 20/31, sv 20/31, nb 18/31, en 0, fi 0. In German both the name and the state are cut, and two hot-water rows both read 'Warmwasse... nicht konfig...', so a reader cannot tell which input is which. The box is a fixed 720-unit viewBox, so the cut stays at 1280 px. The full text is only in the SVG <title>/aria-label, which a touch user never sees. Fails D4 P1's intent (text that does not fit its box).

Mechanism: fitSlotRow gives an unset row one spelling of its value, L('setup.not_configured'), in a half-row whose width was sized on English; the value and then the one-word name are ellipsized.

Measured: `HPO_PY=<python> NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/slot_cuts.mjs` gives 80 rows. Perturbation: slot_cuts.mjs --perturb: the unset row's value is '–' instead of L("setup.not_configured") (card line 8572, in memory); observed 3.

Null control: 0 (the same rows and boxes in English and Finnish: 0 cut).

Property: A label or value the card draws in a fixed-width SVG box is cut in a shipped language although it fits in English. Seams: `grep -nE 'ellipsize\(|fitSlotRow\(' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`

Fix scope: The setup row layout (fitSlotRow and its box width) or a shorter unset marker; a grid state driven by describe_setup per language so the browser lane sees translated labels.

### D4-s1-02 (medium, bug, new): The card ignores Home Assistant's number and time format: 0.95 and 06:00 PM beside HA's 0,95 and 13:00

The card never reads hass.locale. In da, de, fi, nb and sv it writes 223 texts per language with a decimal point where the language and HA's own cards use a comma (37 of the 49 rendered states). For an English profile set to the 24-hour clock it writes 313 AM/PM clock texts in 35 states, the same 313 as with the 12-hour setting. In a real HA 2026.12.4 frontend, on one page, HA's entities card shows '0,95 SEK/kWh' and '13:00' while this card shows '0.95' and '06:00 PM'. The card also contradicts itself: the Setup page's live readings go through hass.formatEntityState and do use the comma.

Mechanism: Numbers are written with toFixed (a fixed dot) and clocks with toLocaleString(ACTIVE_LANG) with no hour cycle; hass.locale.number_format and time_format are read nowhere (0 matches).

Measured: `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/copy.mjs` gives 1115 texts (223 in each of 5 languages); ampm_24=313. Perturbation: copy.mjs --perturb tile: the headline-tile and money lines write the language's separator (223 to 100 per language). copy.mjs --perturb clock: hourCycle 'h23' at line 13685 (ampm_24 313 to 0); observed 500.

Null control: 0 (HA's own entities card on the same page: 0 dot decimals in de, nb, sv (the da/fi count of 1 is the clock 13.00) and 0 AM/PM at 24 h; English: 0 wrong decimals).

Property: A number or clock the card prints differs from how HA prints the same value under the user's profile (number_format, time_format). Seams: `grep -nE '\.toFixed\(|toLocale(Time|Date)?String\(' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`

Fix scope: One number formatter and one clock formatter reading hass.locale, used at every printed (not geometric) toFixed and toLocaleString site.

### D4-s1-03 (low, bug, N-instrument-locator): The markup gate's picker_open_filtered state never opens the picker, so picker changes pass it unseen

tests/card_drift.mjs's state picker_open_filtered renders 0 .setup-picker elements in the gate's own rig: the slot it clicks (wood_tank_top_entity) sits behind the unset-inputs fold, the lookup finds nothing, and `if (hit)` skips it silently. A card whose picker markup was changed renders this state identically (picker_edit_seen = 0), so the gate reports no drift for a change to the picker. An instrument defect (dev/audit/README.md).

Mechanism: The driver presses .setup-hit[wood_tank_top_entity], which is only drawn once its .setup-fold-hit is opened; a missing target is not an error.

Measured: `node dev/audit/rounds/round13/D4/s1/drift_reach.mjs` gives 0 picker elements rendered; picker_edit_seen=0. Perturbation: drift_reach.mjs --unfold: the driver presses the fold first (setup-picker 0 to 1, picker_edit_seen 0 to 1); observed 1.

Null control: 1 (layout_editing_dragged renders its .layout-save (1) and both hover states their .tooltip (2)).

Property: A driven gate state whose driver misses its target and still returns a tree, so the state never shows what it is named for. Seams: `grep -nE '^ *if \((hit|box|toggle|tidy|stat|i >= 0)\)' tests/card_drift.mjs`

Fix scope: Open the fold in the driver, and make every driver throw on a missing target, as hidden_series does.

### D4-s1-04 (low, hygiene, N-copy-style): German savings receipt prints its nouns in lower case ('spot-energie, netzentgelt energie')

On the Savings page in German the receipt says 'Umfasst spot-energie, netzentgelt energie, leistungspreis.': 5 noun parts in lower case, which German spelling does not allow and the table right above spells correctly.

Mechanism: The sentence lowercases each translated line name with toLowerCase() (line 15947), an English rule applied to every language.

Measured: `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/copy.mjs` gives 5 words (de_lowered). Perturbation: copy.mjs --perturb covers: drop .toLowerCase() at line 15947; observed 0.

Property: A translated label is re-cased in code after translation. Seams: `grep -nE 'L\([^)]*\)\.to(Locale)?(Lower|Upper)Case' custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`

Fix scope: Print the labels as translated, or give the sentence its own strings per language.

Screenshots: `shots/slots_de.png` (01), `shots/loc_de_24.png` and `shots/loc_en_24.png` (02), `shots/ed_de_375_light.png` and `shots/ha_de_375_light.png` (real frontend).

## Non-findings

- No text is clipped or past its box, in 3600 cells (300 state x language pairs, 3 viewports, light, dark, reduced motion, coarse pointer): overflow=0, past=0, page=0 over 216514 text runs. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- No two text runs share ink: ink=0, uninked=0. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- Every text and background pair clears WCAG AA: contrast=0, unknown=0. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- Every target other than the editor pipes is at least 24 px (44 px coarse), without using the spacing exception: raw=264, all path.layout-pipe-hit, whose box excludes the stroke. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- No layout shift on hover of any target: shift=0 over 19518 hovers. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- No console error or uncaught exception: console=0. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- Tab reaches every focusable, each stop shows a focus change, and no step jumps back: 18926 stops: tab_missed=0, tab_noring=0; tab_back=18, all the slot menu a pointer opened (the keyboard opens it with focus inside). `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- No pop-up leaves the viewport or its chart, and no two picker options read the same: popups=0, options=0. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --out <f>, then node dev/audit/rounds/round13/D4/s1/summary.mjs <f>`
- Each rule above fires on a planted defect and not on the plain card: contrast 15/0, overflow 2/0, ink 2/0, raw 15/0, shift 12/0, console 3/0, noring 20/0 (planted/plain). `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/controls.mjs`
- The setup and advisor states hold with production's translated labels too (no overlap, overflow or contrast failure): 600 cells: overflow=0, past=0, ink=0, contrast=0; the cut rows are D4-s1-01. `HPO_PY=<python> NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --translated --langs da,de,fi,nb,sv --states <the 10 setup, advisor, health, layout and picker states> --out <f>`
- In a real HA 2026.12.4 frontend the card tile and its dialog are clean in 6 languages, 3 widths, light and dark: 36 cells: contrast=0, overflow=0, targets under 24 px=0, page errors=0. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/ha_frontend.mjs`
- The card editor's real <ha-form> shows 22 fields, each labelled in the user's language: 36 cells: 0 texts past a box, 0 labels equal to English in da/de/fi/nb/sv, 0 raw keys; the 13x13 px inputs are inside HA's own ha-switch, a larger control. `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/ha_frontend.mjs`
- Disproved lead: English sensor and layout names on the German Setup page come from the rig, not from production: tests/card_rig.mjs hand-writes English labels; topology.describe_setup(cfg, "de") publishes German ones. `HPO_PY=<python> NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/slot_cuts.mjs`
- The repository's browser lane passes at the baseline: 165 ok, 0 FAIL, rc 0. `node tests/card_browser.mjs`
- known open D4-s1-01 still reproduces: narrowest non-zero hit width across a pipe 1.25 px at 375 px coarse; at several pipes no sampled point is reachable at all (0 px). `NODE_PATH=<pwlane>/node_modules node dev/audit/rounds/round13/D4/s1/grid.mjs --states layout_editing_dragged,layout_editing_tidy --out <f>`

## Coverage

D4.M1: universe 300, examined 300, not reached 0. 300 state x language pairs, 3600 cells, 0 threw (dev/audit/rounds/round13/D4/s1/grid_summary.txt). C1-C3: editor_schema in de, en, sv measured in its real <ha-form> (ha_frontend.mjs), and in da, fi, nb. C4: the seat stood up Home Assistant 2026.12.4 with its pinned frontend; the released card was measured there. C5: the whole universe was measured afresh, so nothing carried forward is left. Known open met here: D4-s1-01 (reproduces, see non_findings); D4-s1-02 (the drift states' shared-step tooltip stayed inside its chart, popups=0: these states do not draw the sentence that entry names, which says nothing against it).

## Limits

- In the real frontend the plan tile, its dialog and the editor were measured, not all 50 states; plan data are the rig's, posted as states, not a running integration. No recorded render from the owner's install was given.
- `editor_schema` was measured in light and dark at three widths, not under reduced motion or a coarse pointer.
- Finding 02 counts the rig's states with HA's state formatter stubbed by `Intl.NumberFormat`; the real-frontend run is the check on that stub. The "states" figure leaves out `editor_schema`, which draws no card.
- Finding 01 unfolds the unset inputs, as a reader does to assign one; folded, only configured rows and readings can be cut.

## Harnesses

- `dev/audit/rounds/round13/D4/s1/grid.mjs`
- `dev/audit/rounds/round13/D4/s1/summary.mjs`
- `dev/audit/rounds/round13/D4/s1/controls.mjs`
- `dev/audit/rounds/round13/D4/s1/copy.mjs`
- `dev/audit/rounds/round13/D4/s1/slot_cuts.mjs`
- `dev/audit/rounds/round13/D4/s1/drift_reach.mjs`
- `dev/audit/rounds/round13/D4/s1/ha_frontend.mjs`
- `dev/audit/rounds/round13/D4/s1/enumerate.sh`

Exposure: none. Unfinished: none. Leads: none.
