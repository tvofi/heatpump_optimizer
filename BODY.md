**Four card groups on batch C: the card states what it knows, the process view stands as a card of its own, and an open valve way has its pipe's colour.** R12-SEAM-card-visual-F, R12-OWNER-PROCESS-FLOW-CARD, R12-PROCESS-VALVE-COLOUR and part 1 of R12-MOVE-M5-CARD-SPLIT, which changes nothing a user sees. tvofi approved the design on 2026-12-25.

One merge onto batch C at 5ea352d5243b89cec7eb167b090b9b2e8453c80e, then main at v11.0.8, then batch C's last line at 2d960d090165f03f968d9f9980b2b1939ec28733, then the three commits of R12-MOVE-M5-CARD-SPLIT part 1. In the first merge every line it adds or removes against batch C is a line of the reviewed branch dec1f2eb21c85b3a0a2b6d2068c3b9f2385d73b4 against its own base f1745e2e51, in all 53 files, compared by script. Two conflicts were solved by hand: `tests/features_surface.py` got a section at its end from each side, both are kept; in the card file the version line stands beside the new card's two names, and reads 11.0.8. The first part of the card's split into modules is not in here.

stacked on 2d960d090165f03f968d9f9980b2b1939ec28733 (batch C).

Release note:
- The valves in the process view now show which ways are open.
- The process view can be placed on a dashboard as its own card.
- The open ways of a valve in the process view have the colour of their pipes, by temperature.

### R12-SEAM-card-visual-F

**The dashboard card states what it knows.** R12-SEAM-card-visual-F, size L, built from the approved design `design/card-visual-f` c6d03ba6a1cd (verdict 93a685be).

What changes for the user:

- The what-if panel gives a monthly range its signs: "between 18 less and 3 more per month". A missing tank or room minimum prints nothing instead of 0.0 °C, and a lowered draft is no longer called saved.
- Health reads a heat meter as well as a power meter, ticks set-point control, and compares the lower floor with the settings including the house scale.
- Yesterday's replay sets the measured cost against the promise for the same intervals, says how many of 24 hours were measured, and draws no line across a gap.
- The pill says "running without a plan" in comfort, boost or a running boost, where the pump's switch is written. The Process view reads the duty entity's words.
- One refused history request is retried after a minute; it used to end history for the session.
- The advisor says when no set-point covers the heaviest draw, and offers only what is not already configured.
- One Escape closes the slot menu or picker, the next closes the view. The phone legend is one scrolling row. The assign hint is for admins.
- The zoom buttons take a row of their own where they would cover "now". The tooltip no longer covers its crosshair. The card editor keeps a refused value in the form, with its error, and does not save it.



Findings: D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04, D6-s1-94, D6-s1-95, D6-s1-93, D6-s4-81, the behaviour part of D6-s1-96, and ten behaviours of D6-s4-01. Leads of the late judge: 10, 11, 12, 14, 15, 16 built; 13 closed below. Sentences of `docs/dashboard-card.md` these behaviours describe are rewritten here (D6-s4-01, D6-s1-93, D6-s4-81; ADR-R12-049); the rest of each finding stays with its text group.

**Lead 13 (design row 24) does not reproduce and is not built.** The design would give the three chart labels the theme's text colour. They are painted on the plot panel, which stays white when a dark theme reports `darkMode` false: 16.10:1 today, 1.31:1 with that change. The design's 1.06:1 compares with the card behind the panel. This departs from the approved design; the check that pins 4.5:1 on the painted panel is in `tests/card_browser.mjs`.

Other departures: a running boost in auto or economy also counts as "running without a plan" (it writes the pump's switch, measured below); the slot menu also stays inside the window, because the taller chart pushed it below the fold on a phone; a focused legend chip scrolls into view for keyboard focus only; the opt-in row left with one step has its own sentence; `interval_h` has a domain line in `store.py`.

### R12-OWNER-PROCESS-FLOW-CARD

R12-OWNER-PROCESS-FLOW-CARD: each valve in the process view shows its open flow path by filling its open ways, and the process view can be placed on a dashboard as a card of its own. The branch holds `handoff-wip/r12-stack-next` at 740a5e5f, as the inbox asked; everything of this group is the one commit on top of that merge. No Python production file changes.

**1. Valves.** A way is filled exactly when the pipe on it is drawn moving. `processValveWays` reads the port's own pipe through `processMoves`, the bound the dashes, the pumps and the balance already use, so a valve and its pipes cannot disagree.

- End position of a mixing valve: an inlet under 0.01 kg/s (0.6 L/min) is closed; anywhere between, both inlets are filled.
- Nothing is filled on a guess: with no flow every way is an outline, and the words say `no flow`, `no reading` (a sensor is assigned and silent) or `not configured` (none is).
- Where today's pipe flow is `assumed` the way is filled as its pipe is drawn, and the words add `(assumed)`. The split between a mixing valve's inlets was called `calculated` with no probe to place the valve; it is `assumed` now.
- The legend and the drawing's spoken label name the open ways, in six languages. The 4-way valve's AB way had no letter; it has one.
- The brief says the base draws one shape. It drew a triangle per way already, but coloured only the diverter's outlet (green or amber), never AB, and nothing on a mixing valve.

**Found on the way, fixed here.** A valve shows what its pipes draw, so wrong pipes had to be right first. The view drew water backwards through the hot-water coil in 166 of 992 plants with the heat pump at rest (which would have filled A and B of the diverter) and in 13 more in any state, and out of a mixing valve's inlet in 4. Only a diverter on hot water now feeds the coil, and no inlet runs backwards.

**2. `custom:heatpump-optimizer-process-card`.** In the same file, in the picker with its own name, description and preview, behind the same duplicate guard. It calls `processPlanHtml`, as the Setup tab does; the Setup | Process switch is untouched. Options: `title`, `space_entity`, `show_stats`. `dhw_entity` is left out: the process view reads nothing from that sensor. It has no control and writes nothing. `PlanCard` now owns what both cards are to Lovelace (config, hass, render on a moved signature); it moved out of the main card.

- Width: a dashboard column is narrower than the window, so the shared window-width rule would shrink the text. The card keeps the readable minimum and scrolls sideways. Picture 4 shows that beside the fitted form, which is too small to read.
- One refresh, median of 40 in Chromium: this card 4.9 ms, the main card 5.4 ms; an update that moves nothing shown costs under 0.1 ms and writes nothing to the page.
- The dashes stop off screen and with reduced motion.

**3. Documentation.** `docs/dashboard-card.md` has the new section, options table and valve reading; README has one line. The card and valve pictures come from `tests/card_browser.mjs` and are held to the card by P40. The picker picture is the real Home Assistant 2026.12.3 frontend with this card and the example plant's readings, taken by hand once: the repository has no route that runs Home Assistant.

Merge note: R12-SEAM-card-visual-F also edits `processRunState`, where this adds `hpWatched`; whoever lands second merges, as the brief says. No size or colour name of that design is needed here.

The pictures of the card and its valves in both themes, and of the picker, are under `docs/img/card/`; `tests/card_browser.mjs` takes all but the picker's.

### R12-PROCESS-VALVE-COLOUR

**An open way of a valve has the colour of its pipe.** R12-PROCESS-VALVE-COLOUR, size S: the open ways of a valve were filled black; each now has the colour of the pipe beside it, which follows the temperature.

What changes for the user, in the Setup tab's Process view and in the process card, which share one drawing:

- Each open way of a valve is filled in the colour of the pipe that meets it, so a mixing valve shows a hot inlet, a cooler one and the mix in three colours. Pipe and way take it from one function and one temperature.
- Without a temperature the pipe is neutral grey, and so is the way. A closed way is an empty outline, as before.
- The outline of an open way is the dark grey of the other symbols, no longer black.
- The legend says so in English, Swedish, German, Finnish, Norwegian and Danish, and so does `docs/dashboard-card.md`; its four pictures of the process card are taken again.

A filled way is never drawn pale: a way is open only where its pipe is drawn moving.


### R12-MOVE-M5-CARD-SPLIT part 1

**The card reads a published value and an entity's state in one place each.** Design `d7b6d60b4246`, reviewed at `234636260883dc03469743ed51e9451873fd8252`; its own body is `handoff-wip/r12-fix-m5-card-split-p1-body` at `339e3561dfe4`. A user sees no change.

- Seven owners stand at the top of the card file: `isUnset`, `readNumber`, `hasNoState`, `stateNumber`, `planState`, `setupTopology` and `inputProblemAttrs`. Their hand-written copies are gone.
- Its branch stands on batch D, and a merge would bring seven of batch D's groups here. So its own three commits are taken instead: `66417391a7c5`, `60783008d5db` and `234636260883`. Every changed line of the card and of `tests/card.mjs` equals the reviewed one, compared by script.
- `tests/ci_budgets.json` records two lower counts, `card_clone_copies` 87 (108) and `card_rule_copies` 39 (72). `tests/ci_ratchet.py` measures both at this head; no row is above its budget.

## Behaviour per setup

Of the process view and its card:

| axis | walked | null control |
|---|---|---|
| plant form | all 992 published plants and the slab shunt, eleven sensor states, heating and hot water: filled = moving | a plant without a valve explains none |
| zones | one and two, all a plant can publish; three to eight wait for R12-NZONE-CARD-DOCS | |
| language | six: legend, spoken label, editor | no key left in English |
| theme | light and dark: open against closed at least 4.5:1 by lightness | |
| card width | 359, 480 and 1240 px | without the card's own width rule the 480 px text falls under 8 px |
| states | no integration, starting, sensor unavailable, one reading missing, cooling, no buffer, two tanks, external hot-water station | another state's drawing is not the Setup tab's |

## Head

`465dacbe4cae704274de1877fcc5067626e21b25`, one merge base with batch C, 2d960d090165f03f968d9f9980b2b1939ec28733, and one with main, dc1c212439389e7d4ab7e29e49026b847fb2b64c. The groups' own heads, each with a review: 234636260883 (three commits taken over), ef96c477829c, d6aa05d97bb9, dec1f2eb21c8. Their figures below were taken there unless a line names this head.

## Mutation proof

### R12-SEAM-card-visual-F

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff f452357c7f...HEAD --mutant 'custom_components/heatpump_optimizer/accuracy.py:251 LINE_REVERT' --cmd 'python3 tests/features_model.py'`:

PROOF custom_components/heatpump_optimizer/accuracy.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit

The group's 44 generated mutants in `accuracy.py`, `coordinator.py`, `store.py` and `sensor.py` leave two alive, both equivalent: `sensor.py` reads the same mapping through `_data()` as through `coordinator.data`. By hand, `writes` negated, the meter `or`, and the start term of the promise sum each turn their check red.

Card predicates, mutated by hand, each with its red check: signed sort and each money arm ("every sign pairing"); `Number()` for each nullable ("print nothing"); `covers === false` ("reads as before"); each opt-in arm; comfort, boost, economy and running-boost arms of the pill; every duty branch and a dropped word; the retry wait at 58 and 62 s and its generation test; `preventDefault` in the menu and the picker; the failure branch's focus; `:focus-visible`; band union; the controls predicate's comparison, width guard and target size; port cap; hours and currency bounds; the kept draft; tooltip placed from the pointer, unwrapped, or with a wrapping value.

### R12-OWNER-PROCESS-FLOW-CARD

Each mutant applied alone to the card at this head; the unmutated control passes. The valve walk ran over every sixth plant for this.

- the way open whatever its pipe does: "a way is filled exactly when the pipe on it is drawn moving" and eight more red
- the end bound at 0 instead of 0.01 kg/s: "a mixing valve part-way has both inlets open" red
- the fill class dropped: the same walk and "a diverter on hot water fills its B way" red
- the hot-water leg free at rest: "a diverter never shows both legs open while its readings agree" and "no plant and state draws water backwards" red
- the coil of a plant without a diverter left free, and an inlet let run backwards: "no plant and state draws water backwards" red, each
- the unplaced split left calculated: "its open ways are marked assumed" red (it survived the first form of that check, which now reads the house meter)
- a silent heat pump sensor taken as none: "says not configured" red
- the spoken label without the valves: "name the open ways in six languages" red
- the card redrawing on every update: "it draws once" red
- readings left out of the signature: "it draws once" red
- `show_stats` ignored, the editor's key filter removed, the picker entry under the main card's type: each its own check red

### R12-PROCESS-VALVE-COLOUR

Failing test first: the new checks on the base's card, `node tests/card.mjs`:

4 checks fail:

- process view (a) golden: the owner cell's view in both themes
- process view valves: every open way has its own pipe's colour, the pipe's neutral grey where no temperature reads, and a closed way none
- process view valves: a diverter's open ways turn from the 30 °C pipe's colour to the 50 °C pipe's, and its closed way stays unfilled
- process view valves: a mixing valve shows each open way in its own pipe's colour

By hand, on the head's card: a closed way painted too: 3 checks fail (the golden, "every open way ...", the diverter). Every way in the first way's colour: 3 checks fail (the golden, "every open way ...", the mixing valve).

## Null control

### R12-SEAM-card-visual-F

- The new checks on the stacked base go red; the nulls beside them stay green at both ends.
- Unchanged text: a full measured day renders byte-identical, as do same-sign money, a covering set-point, mode auto with no boost, and valid editor values.
- An old backend without the new flags or interval lengths reads as before.
- D12 matrix, all rows driven: hot water with and without a diverter and without a tank; one and two zones, with the lower row at scale 0.8 and unreadable; wood and extra heat unconfigured, configured, and with the advisor present; power meter, estimate-marked power meter, heat energy, thermal power, flow with both probes or one, nothing assigned, electric counter alone; switch, set-point, both, on/off, frequency control or observed only; every duty word and an unknown one; the three layouts for the ports; phone and wide, touch and mouse, light and dark. A tariff or price source is not reached.
- No solver golden moves. 49 card states move and are claimed; `editor_schema` is byte-identical.

### R12-OWNER-PROCESS-FLOW-CARD

On the base card the new valve checks are red, the diverter check among them. With the two old `.pv-valve` rules put back in this card, `card_drift` reads all 50 states identical: the main card moves nowhere else.

### R12-PROCESS-VALVE-COLOUR

- With the ways' paint and the legend's words for it taken out, the owner plant's drawing has the old digests, 69054196f2aecb3c and 3a83f64a2846ee81: nothing else in it moved (`node tests/card.mjs`, a check of its own).
- `node tests/card_drift.mjs ef96c477829c`: 49 states move, all by the one stylesheet rule `.pv-valve.flowing`; with the old rule put back the texts are identical.
- D12: 27610 valves over every plant and state of the test's walk, four-way and three-way mixing valves, the diverter and the slab shunt, with and without a reading.

## Figures

### This head

- the merge onto batch C: 53 of 53 files carry the same added and removed lines as the reviewed branch. At 0a77906484a6 the card, `docs/dashboard-card.md`, `tests/card.mjs`, `tests/card_browser.mjs` and every committed picture are byte-identical to dec1f2eb21c8, but for the card's version line
- three commits came after dec1f2eb21c8's content at this head: dbdbbb3241, 77c6ed580f and 465dacbe4c (R12-MOVE-M5-CARD-SPLIT part 1, its own section below). They change the card, `tests/card.mjs` and `tests/ci_budgets.json`, so at this head the card and `tests/card.mjs` differ from dec1f2eb21c8
- the process view drawn again by one script from dec1f2eb21c8 and from the first merge, whose card is this one but for the version line, light theme, 11 pictures of card, tab, phone width and valve close-ups: pixel-identical, 11 of 11
- one budget file changes against batch C: `tests/ci_budgets.json`, two counts lower (`card_clone_copies` 87, `card_rule_copies` 39); none is raised
- pending on this head: `node tests/card.mjs`, `node tests/card_drift.mjs origin/main`, `tests/features_surface.py`, `tests/harness_headers.py`, the features freeze, `tests/structure.py`

### R12-SEAM-card-visual-F

Base 5f4e25bbdb, then head.

- D6-s1-94, D6-s1-95, `node findings_card.mjs` (finder's harness, 12b16f0910, sha1 b9444ac7e4d5): `escape_closes_view` 3, 0; null `null_escape_no_menu_closes_view` 1, 1; `legend_rows_375px` 6, 1; null `legend_rows_1100px` 2, 2.
- D6-s1-96, `python3 findings2.py --only nonadmin_assign_hint` (same ref, sha1 82d20d0594e9): 1, 0.
- D6-s1-93, `python3 findings.py --only supply_on_without_plan` (sha1 cf66a3a07f3a): 2, 0. It reads 0 because the document no longer makes the claim; the writes are unchanged. Supply-switch writes with both plans empty, the same harness extended by three cells: auto 0, off 0, comfort 1, boost 1, economy 0, and 1 in auto or economy with the space or the hot-water boost switch on; the counts are the same at the merged head. So the pill covers a running boost too.
- D6-s4-81, `python3 findings2.py --only dhw_setpoint_covers`: 9, 9 of 12 cells. It counts the backend, which this diff leaves alone; the row's text is `h_card.mjs` row 26: "Cheapest setpoint that still covers your heaviest draw." before, "No setpoint in the range covers your heaviest draw; this is the closest." after.
- D6-s4-01, `node whatif_sign.mjs` (judge e141f933, sha1 e06fb372bae1): ends -18 and +3 read "3–18 less" or "3–18 more" by the order of the ends, then "between 18 less and 3 more" in both orders.
- D6-s4-01, `node h_card.mjs`, `node h_card2.mjs`, `python3 h_health.py` (verifier adcd13e8ca, sha1 05fac2bf09d0, f7e36f5168c0, a4c7de692d84): null tank minimum "0.0 °C", then no line; rate-limited with no figure "previous estimate", then "too soon after the last simulation"; fold toggle tests `every`, then the label; history `unavailable` true after one refusal, then false. Their charging, setup-click, pill and handler rows error at one or both ends on stubs without the method the card calls; those behaviours rest on `tests/card.mjs`.
- D4-s1-03, buttons over "now", by the design's own sweep in its gap mode (`design/card-visual-f` c6d03ba6a1, sha1 8dd2d9c1e3d6; not landed, new tooling is frozen), 276 sizes a line (each 40 px from 320 to 1920, each px at 985-1010 and 1270-1296, heights 375, 800, 1200), sizes that collide: touch tile 276, 0; touch dialog 269, 0; mouse tile 144, 0; mouse dialog 172, 0. Least gap after: 17.9, 17.9, 2.5, 3.6 px. At 20 pans in six languages the worst size had 57 of 120 (touch) and 18 of 120 (mouse) collisions, then 0; null, the 1280 x 800 mouse dialog keeps the overlay and counts 0 (`node tests/card_browser.mjs`).
- D4-s1-04, hovered contrast, same command: light 4.22 (page name) and 4.07 (empty slot), dark 4.63 and 4.33; then all at or above 4.5:1.
- D4-s2-07, six refused values typed in the editor (`node tests/card.mjs`): 6 sent on, then 0; null, 48 and "sek" pass.
- D4-s3-04, Setup rules with a pixel `font-size` (same): 5 (two of the finding's seven went with the old process view), then 0.
- Leads: 10, a hole in both band edges drawn as 1 region, then 2. 11, port target at 375 px touch 24.9 px, then 24.9 to 44.5 px, with 5 overlapping pairs at both ends. 12, English in Swedish, then Swedish at both callers. 14, the tooltip covers its crosshair at 8 of 15 positions, then 0; box 151 to 235 px. 15, rewritten text. 16, a rejected assign ends on the picker's list. 13, labels on the painted panel 16.10:1 on a dark theme with `darkMode` false; 1.31:1 with the design's change.
- Sibling found by the design's section 5 and built here: an unavailable monthly savings sensor read "No settled savings months yet", then "The monthly savings sensor is unavailable."; null, a readable sensor with no months keeps the old text. The third sibling, the health pill, cannot occur: `binary_sensor.py` always publishes `problems` with a state.
- Lower floor, house scale 0.8 and ratio 1.2: "20 % faster", then "4 % slower". Replay with 2 of 96 samples: the promise to the last sample's hour, then the promise of those 0.5 h and "Measured over 0.5 of 24 hours".
- Drift: `node tests/card_drift.mjs origin/main`: 49 states moved and claimed, 1 identical. `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture. Six `coord_*` captures gain exactly two leaves each, `heat_loss.observable` and `control_connected`, claimed; no other leaf of the committed files moves
- Architecture score, `python3 tools/audit/archscore/score.py --diff f452357c7f HEAD`: dS +0.0150 IMPROVES. `python3 tests/structure.py` passes with no budget touched; `coordinator.py` is net zero lines, paid by a `cop_residual = None` that repeated the field's default.
- Gate: run at 50e48edfd1, the 39 scripts the scoped gate names for the diff over f452357c7f (over `origin/main` the mode is FULL, since the merged stack changes a gate file), the three always-run ones and `node tests/card_browser.mjs`: all pass but `tests/entities.py`, 2 of 3347 (Red checks). Among them `tests/features.py` 6488, `tests/features_model.py` 528, `tests/features_surface.py` 963, `tests/card.mjs`, `tests/stress.py`. The commits after it merge that last step, re-record three closures, add one check to `tests/features_surface.py` (964 pass) and pin one site.

### R12-OWNER-PROCESS-FLOW-CARD

- valve checks and card parity: `node tests/card.mjs`
- widths, contrast, motion, refresh cost and the pictures: `node tests/card_browser.mjs`
- card drift, 49 states moved and claimed, 1 identical: `node tests/card_drift.mjs 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742`
- published plants, 992: `python3 tests/plant_cells.py`
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff HEAD~1`
- structure ratchet passed, no budget changed: `python3 tests/structure.py`
- the scripts the scope names, all passing: `tests/entities.py`, `tests/features.py`, `tests/doc_claims.py`, `tests/env_drift.py`, `tests/golden.py` and the rest. `tests/entities.py` and `tests/features.py` ran before the last two flow rules went into the card: `python3 tests/entities.py`
- agreement lane, nothing unregistered: `python3 -I tools/policy/agreement_py.py --run`
- the gate scoped to this group's own commit, 13 scripts: `python3 tests/closure.py select --diff HEAD~1 --workdir <dir>`
- prepr, scoped, without its code and closure steps: `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`

### R12-PROCESS-VALVE-COLOUR

- `node tests/card.mjs`: all pass.
- `node tests/card_browser.mjs`: all pass.
- `node tests/card_drift.mjs origin/main`: 49 states moved and claimed, 1 identical.
- One browser check asked for 4.5:1 in lightness between an open and a closed way, which black met. The ramp's colours give less, so it now asks 3:1 for the fill, the bound WCAG 1.4.11 sets for graphics, and 4.5:1 for both outlines. `tests/card.mjs` checks 3:1 for every colour from 10 to 65 °C, in both themes.

## Red checks

pending-ci: gate. At this head the cloud record and the pins are ordered and not read yet. The first group's `tests / fast` red at b9de86c4 was the merged stack's: the unpinned total and one log-flood owner, both older than batch C's final head.

**Batch B's commits lie under this head.** Each red on them is named and answered in its own body (#4918), and quoted here; "this head" in a line means batch B's.

Every check that failed on a commit between main and this head, answered by name. Most ran on commits of the contained pull requests, the last on this one at `663c82dd84f4ed1196b5969c27a4129339192082`. The bodies of #4910, #4858, #4809, #4912, #4914, #4909 and batch A's give the job numbers and the longer readings.
- `arch-score / arch-score`, at `1a9285d3` and `b1ba6677b1`: the bodies then had no line for `coord_footprint`. Answered under `## Architecture score`; no code change. The cheaper detector exists: `tools/audit/archscore/gate.py` with the body, minutes.
- `governance / instrument-self-tests`, at `b779d7ff06`: `tools/audit/product_reads.py --self-test` wanted `price_model`, which got its first `log_held` site in #4809, in `HOLD_MODULES`. It is listed at this head. That self-test is the cheaper detector, it exists, seconds.
- `governance / policy-docs`, at `8dfa1a74cb`, `f69199b5b8` and `663c82dd`: the job runs the base's copy of `tools/policy/field_coverage.mjs`, which refuses #4858's new budget rows until #4858's copy is on main. Nothing on a branch can turn it green, and it can be red here for that reason. The cheaper detector exists: this head's own copy of that program, which `graders-head-copy` runs.
- `governance / wave-script`, at `c0d43e053a`, `1959104b`, `81a35b0c` and `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. It came from main with #4870 and #4904 repaired it; this head holds #4904. At `ffe2a716c7` its agreement step failed on a pin commit that lacked main's newer files; both agreement programs read ok there when run by hand. The cheaper detectors exist: `fold_ledger.py check` and the two agreement programs, seconds.
- `tests / closures`: `UNDER-SCOPED` at `28028f372e` and at `f57c2603`, repaired by `closures-autofix`; `COPY-CLAIMED` at `e3bcf5b88e`, repaired by a rename. `closure.py no-copies` passes here. The cheaper detectors exist: `closure.py no-copies`, seconds, and `./tests/derive_closures.sh --single <script>`.
- `tests / fast (3.14, 1/4)`, at `8b2ac2127f`: `tests/entities.py` on two owner and log-flood rows of #4809, fixed at `eb0e37a0bf`. At `459a8346896673f7eb0c73476d1fce1da76ff1b0`, "run.sh leases a FULL or stress run itself". The check's example of a script that needs no slot was `tests/structure.py`. With #4858's counters that script takes 129 s on GitHub's runner, against 34 s on main, and the closures job recorded 145.1 s; the limit is 69 s. So `tests/gate_lock.py` gives it a slot, which is right, and the example is now `tests/open_meteo.py`, 0.3 s. `tests/entities.py` is the cheaper detector in both cases; it exists.
- `tests / fast (3.14, 2/4)`: at `c93e0369` the #4479 census in `tests/features_plan.py`, repaired by #4909 and green here, 13 of 13; at `8f4b36f271` a learner missing from a census in `tests/entities.py`, registered since; at `0b5224e682` a line count in `tests/features_frozen_budgets.json`, re-recorded since. The two scripts are the cheaper detectors; they exist.
- `tests / fast (3.14, 3/4)`: the class ratchet, N-stale-step-actuation 31 over 30, whose enumerator #4873 repaired, and N-silent-zero 53 over 52, repaired by a log line; `tests/doc_claims.py` on an untyped parameter, typed since; `tests/features.py` at `8b2ac2127f`, two clock checks fixed at `eb0e37a0bf`. The cheaper detectors exist: `tests/class_ratchet.py`, about a minute, and `tests/doc_claims.py`.
- `tests / fast (3.14, 4/4)`, at `ad1ea5dc9a`: the class ratchet, N-swallowed-failure 56 over 54, inherited from main and repaired there in `0c3dbf01`, which this head holds. `tests/class_ratchet.py` is the cheaper detector; it exists.
- `tests / mutation`: added sites without a ledger row at the heads named in the items' bodies, and at `663c82dd84f4ed1196b5969c27a4129339192082` one, `climate.py:175`. It has its row at this head. The cheaper detector exists: `tools/pr/ci_predict.py --only mutation`, about a minute.
- `tests / mutation-autofix`, at `9a8f8189` and `ad1ea5dc`: added sites a seat had still to answer; each has a row now. No cheaper detector exists than the measurement itself.
- `tests / nightly-ha`, floor and stable, at `663c82dd84f4ed1196b5969c27a4129339192082`. `a4:failed`, `a4:unavailable`, `a4:buttons` and `a4:no_stale`: after the price source failed, 52 entities stayed available.
  - Cause: the check, not the product. It got past the last good prices by serving a curve that had ended. Since `24dbb3def6` (#4489) such an answer is refused and the good prices stay, so the failure after it was rightly bridged. #4809's own runs did not start this job.
  - Repair, in `tests/nightly_ha.py`: the source stays broken until the published prices have run out on Home Assistant's clock, and the ended curve is a check of its own, `a4:ended_refused`. A cheaper detector did not exist and does now: `tests/entities.py` walks a4 over the real price fetch, with a bridge that never ends as its control. It is red on the old walk.
  - The other two of the six: `run:exit_status` repeats that the container ended with 1 because of a4. `log:no_integration_traceback`, on stable alone, is the test's own stack sampler that crashed (`RuntimeError: Unhandled frame owner -85`, from `RemoteUnwinder`). The scan counts a traceback when the package's name stands in the 40 lines after it. It can come again, and its log decides each time.
- `tests / nightly-status`, at `663c82dd`, `0437a8e4`, `8fefed0c`, `f57c2603`, `b1ba6677` and `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check. No cheaper detector exists in a pull request.
- `tests / replay`: at `a12036a4` `install-away.json: cycle_cost`, 0.2724 over 0.2503, where the loop was not slower but the ruler on that runner faster, 0.23 % more Python calls by count; the same row at `459a8346896673f7eb0c73476d1fce1da76ff1b0`, 0.2539 over 0.2503, 1 of 232 checks; at #4809's round 3 `synthetic-dhw-only.json: cycle_cost`, 2.3292 over 2.2742, on a runner that measures 2.2607 without that change. The cheaper detector exists for the first: the call count in `dev/audit/harnesses/r11_replay_loop_span.py`. None exists for the runner's own spread.
- `tests / typing`: at `24dbb3def6` one `no-any-return`, fixed at `8b2ac2127f`; at `d78ba59519` one mypy error of #4842, gone since. The cheaper detector exists: `tests/typing_ruler.py --mypy`, about 14 s.

## Unpinned sites

The first group listed none of its own; the pins job at this head reads them again on batch C. The other two change no Python production line.

## Approval

No policy file changes against batch C.

## Forward-carry

- With all four advisor sensors turned off by hand, the inbox says "Nothing to do". `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: dismissed: the gap and restart advisors are always created and on by default, and `tests/card.mjs` pins today's text
- The rest of D6-s1-96, beyond the hint. `docs/dashboard-card.md` Carry: dismissed: already routed to R12-TEXT-docs-mechanics by the judge
- The duty words and the history retry predicate each have one owner in the card; keep them single in the split. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: dismissed: already in the approved design's note to R12-MOVE-M5-CARD-SPLIT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
