# Moves: the card's copies and the Python literal copies
Base 080843615d9. Counters there: card_clone_copies 38 (15 clusters), card_rule_copies 12 (5), literal_clone_copies 97 (36), card_dead_definitions 0. All 56 clusters are answered below. Five moves are prototyped, each one commit on the base, scored alone by `score.py --diff`. Patches: `work/prototypes/moves-card-<slug>.patch`. Local tags `proto-mc-*` in the build host on the build host. No test suite was run. What was checked per prototype is in the risk column; "same output" means my own small probe, compared old against new.

**The honest total is small.** Both counters weigh 1 and are on a log scale: all five moves plus D7-s4-05's patch read **+1.67 measured together**. Round target figures should not lean on this half.

## Moves
| slug | what changes | what is deleted | metric | dS | files, size | risk | travels with |
|---|---|---|---|---|---|---|---|
| gestures | `LayoutEditor.whileEditing(run)` hands each of 5 handlers the open edit; `LaneEditor` `onLane(run)` hands the lane and time to 2 handlers | 5 "is the editor open" guards, 5 binds, 2 hit tests | card_clone 38 to 31 | +0.2854 measured | card, S (29+/31-) | low. Same output over a press, drag, drop, click and key run, editor open and closed. `onLane` itself was not exercised. Handler names stay, so tests that call them still can | D7-s4-05 |
| lanerows | `laneRows(geom, lanes)` owns the strip's pitch and top; lane and label groups ask `yOf(row)` | `laneStripTop`, 4 spellings of `top + row * (height + gap)`, a second wood-label block | card_clone 38 to 36 | +0.0759 measured | card, S (14+/45-) | low. Same SVG with and without wood lane, own band, null | R13-CARD-HOUSE step 2 (lane names over bars), D4-s3-72 (lane label colours): land **before** either |
| buttons | `nameAttrs(key)`: tooltip and spoken name are one text (6 icon buttons). `actButton(act, key)`: the advice/health button (5) | 11 hand-written button spellings | card_clone 38 to 31 | +0.2854 measured, **overstated**: 4 of the 7 functions changed, 3 left the cluster only because their partners did | card, S (22+/20-) | low. Same markup but for blanks between attributes, and `card_drift.mjs` compares text, so a card claim is probably owed | R13-CARD-HOUSE (play, quick boost, panel choice are new buttons of this kind), D4-s1-72 (target sizes) |
| daytable | `_DAY` holds the four comfort questions once; weekend and holiday rows come from `_day_override(group, *keys)`; `_text()` beside `_number`, `_select` | 8 hand-written rows, each with its own fall-back-to-the-base-day rule; 7 text selectors | literal 97 to 78 | +0.3109 measured | config_flow.py, S (32+/20-) | low. All 293 option rows equal before and after: key, order, default (3 configs), widget, group | D7-s4-02; D7-s3-01 (comfort limits: the same selector) |
| onestate | The one-state fit leaves production: `identify()`, `_one_state_ua_halfwidth`, the two routes to it, `_slab_fit_used` | 400 lines. The code itself says the fit is harness-only and production enters it zero times (#1395) | literal 97 to 81 | +0.2572 measured | sysid.py (2859 to 2461 lines; the class 972 to 611), M with its tests | **medium**: features.py (27 lines name it), guard_pins.py (11) and dst_checks.py (2) use it, partly as a control. The check count falls, which ABOUT.md treats as a warning, so each lost check needs a word: dead with its code, or moved to `identify_slab`. Only an import was checked; the patch leaves comments that name `identify()` and the now unread `sensor_drift_prior_c_per_h` | D7-s3-07 (names `_slab_fit_used`), D7-s2-01 and D2-s4-71 (same file), R13-ONE-ZONE-EXPERIMENT-SIZE |
| D7-s4-05's own patch pD | `isObject`, `finiteAbove`, `isForwardSpan`, `headlineInputs`, `windowEdge` | 18 spelled-out tests, one second input list | rule 12 to 3 (gate), card_clone 38 to 34 | +0.1561 (judge's figure); applies cleanly on my three card moves | card, S | low | it is the finding's fix; take it as it is |
| one-remove-handler | The remove buttons of hot-water, quiet and wood rows carry the list's name; one `onRemoveRow` | 3 methods, 3 binds, 2 listeners | card_clone -2 | about +0.07 estimated | card, S | low; tests call the two methods by name | gestures |
| shared-rows | What is left of D7-s4-02 and is one fact: see "take" in the literal list | about 20 repeated rows | literal 62 to 31 after daytable and onestate | +0.98 estimated | 8 files, S | low, and **low value**: mostly a name for a shared value. Only where the file is open anyway | D7-s4-02 |

| together | metric | dS |
|---|---|---|
| gestures + lanerows + buttons | card_clone 38 to 22 | +0.7618 measured |
| those + pD | card_clone 38 to 18, rule 12 to 3 | +1.0375 measured |
| daytable + onestate | literal 97 to 62 | +0.6374 measured |
| all of the above | no other metric moved | **+1.6749 measured** |
| plus shared-rows | literal to 31 | about +2.65 estimated |

**Order of worth**: onestate (the only one that removes real weight), daytable, gestures, buttons and lanerows before the card is rebuilt, pD, then shared-rows.

**Compared with the finder's pB patch** (97 to 28, +1.7567, D7-s4-02). Most of that gain is constants and a `_no_result(reason)` wrapper. It names the day selectors but leaves the eight copies of the fall-back rule, which is the real repetition; `daytable` removes both. It wraps the refusals of a fit that `onestate` deletes. Use daytable and onestate in place of those two parts; do not add the two dS figures.

**Instrument fix in flight**: D7-s4-72 finds 7 false literal copies (L03 and L24). If its fix lands first the counter drops with no product change. Predict from the new baseline and credit no move with it.

## What would catch gaming
- dS only together with fewer product lines, or an equal-rows proof. Lines here: lanerows -31, gestures -2, onestate -398; **buttons +2 and daytable +12 grow**, so those two must argue from the rule they own.
- Option rows: dump step, key, default under three configs, widget, required, when, group and suggest; the two dumps must be equal (293 rows today).
- Card: same markup from the same inputs (`card_drift.mjs`), and the editor's gestures do nothing while it is closed.
- `card_clone_copies` reads only functions with a `{` body. A method turned into `(ev) => ...` without braces leaves the census; review must look for that.
- `card_tokens` reads `www/*.js`, not folders below. Code moved to `www/parts/` would read as deleted. Widen it to all folders **before** any split.
- onestate: no reader of `_slab_fit_used` or `.identify()` remains, and every removed check is listed by name.

## The rebuild to the house design (house.md)
- **It deletes none of the clusters outright.** Setup, Savings, Advisor and Health keep their markup character by character, and the lane, layout and what-if editors are marked "kept". So C04 to C06, C08 to C14 stay unless a move takes them.
- It rewrites one: the figures (C02, C07; steps 3 and 7).
- **It would copy again unless a helper lands first**:
  - C02: what a part draws from against what makes it redraw. The house adds its own inputs (hour, folds, zones). `headlineInputs` from pD first.
  - C04: icon buttons with a tooltip and a spoken name (play, quick boost, panel choice, fold lines). `nameAttrs` first.
  - C08: the lane strip's position when lane names move. `laneRows` first.
  - R1, R5: "two instants in order", "a width above zero" in the new strips and slider. pD first.
- So: gestures, lanerows, buttons and pD form one small group **ahead of R13-CARD-HOUSE**. R13-HELP-PAGE and R13-SETUP-BOX-SPACE edit the same file and come after it too.

## Splitting the card's source into modules
- **Today**: one hand-written file, 24,130 lines, 1,250 kB (381 kB gzipped), no build step; its header says so. Home Assistant registers one address with `?v=<version>` as a module. `tests/card.mjs` and `card_rig.mjs` run the file as one plain script, which cannot `import`.
- **Where the size is**: texts in six languages 481 kB (38 %), process view 131, drawing text and setup 86, colours and styles 80, config 56, chart 43. The sections are already marked and mostly one class each.
- **Sound shape, if made**: `strings`, `tokens`, `sources` (plan, history), `chart`, `editors` (lanes, what-if, layout), `pages` (health, savings, advisor, setup), `process`, `house`, and the card itself on top; imports only downwards.
- **Two ways to still load one file**:
  - Parts joined by a small script into the served file. It keeps one address and the tests as they are. It costs a generated 1.2 MB file in every pull request, a check that it matches its parts, and a conflict whenever two card groups are open.
  - Native imports from the one entry file, no build. It costs a rewrite of how the tests load the card. The version mark does not pass to the imported parts, so an old part can meet a new entry. A hand-copied single file under `/local/`, which `frontend.py` warns about, stops working.
- **Score**: 0 by either way while the parts stay in `www/`. Joined parts beside the joined file would count every function **twice**, so the instrument must be told which to read.
- **Not in this round.** Seven open groups and about 28 findings name this file now, and a split moves every line under them. Size M to L, no user gain. Put the house in as its own class beside `BoostStrip`, as house.md already asks. Propose the texts alone as the first cut afterwards: 38 % of the bytes, no logic.

## Refused
- `esc(L(key))` as one helper (151 places): a rename; it would empty C04 without deleting a rule.
- `_no_result(reason)` in sysid: a wrapper that only brings each copy under the size limit. Delete the fit instead.
- A `_memo()` wrapper for the six cache fields (L02): a type checker reads only `field(...)` itself, so it would hide that they are no constructor arguments. A shared cache object would add work to a path run millions of times per solve.
- Merging ranges that are equal by chance (L09, L19, L20, L28), and joining card functions alike only in their first line (C03, C09, C10, C11, C13, C15).
- Braceless arrows, `www/parts/`, shifting a guard to a caller that is not counted.

## Card clusters (38 copies, 12 rule copies)
| id | n | where | verdict |
|---|---|---|---|
| C01 | 2 | lane press and lane menu (`laneHit`) | gestures |
| C02 | 2 | `_render`, `_signature`: the tile row's inputs | pD |
| C03 | 2 | `attach` of zoom and of layout buttons | chance, leave |
| C04 | 7 | `barHtml`, `controlsHtml`, `feedbackRowHtml`, `healthPageHtml`, `receiptHtml`, `pickerHtml`, `setpointHtml` | buttons (4 real) |
| C05 | 2 | `editFloor`, `ceilingParts`: the visible window | pD |
| C06 | 5 | `onDown`, `onMove`, `onUp`, `onClick`, `onKeyDown` of the layout editor | gestures |
| C07 | 2 | `headlineSignature`, `tilesHtml`: first line | rebuilt by the house, leave |
| C08 | 2 | `laneGroupInner`, `laneLabelGroupInner` | lanerows |
| C09 | 2 | `healthInputsHtml`, `healthPillHtml`: no sensor, no text | leave |
| C10 | 2 | `layoutSegCross`, `layoutSegHitsRect`: eight arguments | chance, leave |
| C11 | 2 | `onDialogClick`, `point` | chance, leave |
| C12 | 2 | `onRemoveWindow`, `onRemoveQuietWindow` | one-remove-handler |
| C13 | 2 | `onePrecision`, `parseWindows` | chance, leave |
| C14 | 2 | `saveable`, `undoable` | two different questions, leave |
| C15 | 2 | `showNote`, `updateDelta` | chance, leave |
| R1 | 3 | two instants in order (arrow at 456, `forecastStepMs`, `typicalPower`) | pD |
| R2 | 3 | `idleWhyHtml`, `pickerModel` twice: chained comparison | leave |
| R3 | 2 | `learnerPhase`, `receiptHtml`: is an object | pD |
| R4 | 2 | `receiptHtml` twice: number above zero | pD |
| R5 | 2 | `scaleFont`, `sharedSpanBands`: number above zero | pD |

## Literal clusters (97 copies)
| id | n | where | verdict |
|---|---|---|---|
| L01 | 7 | config_flow: one-line text selector | daytable |
| L02 | 6 | thermal_model: six cache fields | refused, leave |
| L03 | 5 | accuracy, sysid: lists read as empty | false copies (D7-s4-72); onestate removes 3 |
| L04 | 4 | name_match: temperature sensor role | take (shared-rows) |
| L05 | 3 | config_flow: comfort day field | daytable |
| L06 | 3 | config_flow: comfort night field | daytable |
| L07 | 3 | config_flow: day start field | daytable |
| L08 | 3 | config_flow: day end field | daytable |
| L09 | 3 | config_flow: 0 to 1 slider (radiator share, sun, off-peak) | chance, leave |
| L10 | 3 | const: Fahrenheit spelled three ways | take |
| L11 | 3 | defrost: number of temperature bins | take: `len(TEMP_CENTERS)` |
| L12 | 3 | defrost: number of humidity bins | take: `len(HUMIDITY_CENTERS)` |
| L13 | 3 | name_match: register set-point role | take |
| L14 | 3 | store_schema: emitter excess fields | take |
| L15 | 3 | sysid: "fit failed" | onestate |
| L16 | 2 | `__init__`, store: now in UTC | a call, not a fact; leave |
| L17 | 2 | config_flow: emitter question, both floors | take |
| L18 | 2 | config_flow: compressor Hz, both ends | take |
| L19 | 2 | config_flow: idle hot water, away hot water | chance, leave |
| L20 | 2 | config_flow: valve target, curve shift | chance, leave |
| L21 | 2 | config_flow: valve outlet sensor, asked on two conditions | take |
| L22 | 2 | config_flow, setup_page: confirm box | two forms, leave |
| L23 | 2 | coordinator, dhw_learning: today's date | a call, leave |
| L24 | 2 | debugger: elapsed milliseconds | take; also a false copy |
| L25 | 2 | dhw_schedule: Monday to Friday | take: one table for reading and writing the word |
| L26 | 2 | emitter_learning: empty matrix | leave |
| L27 | 2 | narrative: empty totals | take |
| L28 | 2 | store_schema: two ratios with equal limits | chance, leave |
| L29 | 2 | store_schema: day counts | leave |
| L30 | 2 | sysid: no excursion known | leave |
| L31 | 2 | sysid: "implausible signs" | onestate |
| L32 | 2 | sysid: "gains outside bounds" | onestate |
| L33 | 2 | sysid: "parameters outside bounds" | onestate |
| L34 | 2 | sysid: "not enough samples" | onestate |
| L35 | 2 | sysid: "not enough intervals" | onestate |
| L36 | 2 | zone_physics: zones at the end | leave |
