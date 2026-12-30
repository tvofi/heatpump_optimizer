Late review at 5f85c2f1743fcf3e5db7ce83e10010721040c5d1: #4971 sound; #4973 sound; #4977 repair later; main itself, F1: repair before the tag

Late review of three merges as they stand on main 5f85c2f174. No fault in their production code needs a repair before v12.0.0. One fault of main itself (F1) does: it keeps #4971's tests from running.

- #4971 (267af135): `sound`. The code does what it says, before the tag and on main. Its tests do not run on main (F1), which another merge caused.
- #4973 (159f5575): `sound`. No visible change found; one behaviour is better than before.
- #4977 (4b559714): `repair later`. No plan changes and the booked figure is now right; one argument has no test (F2), and one part went in without a review (F3).

## Which heads were reviewed

Each body says its members were reviewed with `Fix review: merge`. No verdict in `probe/pre-*`, `probe/rev-*`, `review/*`, `verdict/*` or their tag archives names any merged member head.

| merged | nearest verdict | same diff? |
|---|---|---|
| #4971 learned edits c933d1ed | merge 05f751bb | no: adds the `cooling_configured` store domain, moves the tests. The rest of `dhw_learning.py` and `store_schema.py` is equal |
| #4971 P16 0177d5da | merge 8d5cf276 | no: `advisorInboxHtml` joined with main's `degreeWaitRow`, the null-root guard of `attachScenarioToggle` dropped |
| #4973 7332f628 | merge 390da1ca | no: rebuilt without the zone-group stack (2436 changed card lines reviewed, 935 merged) |
| #4977 P09 58502f43 | merge 5419a3f2 | no: that diff holds neither `dead_band` nor `_ranked_dhw_breach_cost` |
| #4977 docs 096c10ec, roster 2d4be18d | none found | not reviewed |

I reviewed the merged diffs, not only these differences.

## Findings, worst first

**F1. `tests/features_model.py` stops with an error on main, so the checks of #4971 never run.** (main; before the tag)
`_oy_ev` is used at line 14588 and defined nowhere (its import went in d18153d741). Everything after it is dark: eight section headings, from line 14611 to the end, the #4926 section among them. Before the stop, 6 other checks fail. CI on main is red for the same script (`tests / fast (3.14, 4/4)`).
Show: `PYTHONPATH=tests/hastub python3 tests/features_model.py` ends in `NameError: name '_oy_ev' is not defined`.
With that name stubbed the script stops again at line 14603 (`thermal_learning` has no `_async_learn_emitters`), so an import alone is not the repair. The #4926 section run by itself on main's code passes, 17 of 17.
Repair: already in `handoff/r12-brc-engine-fixes` (22fe976d3a). The script runs to its end there and the #4926 checks pass. 1 of 1186 still fails there: `active combi migrates to unasked planned as layered (share 0) ... (Option 1B)`.
Carry: r12-brc-engine-fixes

**F2. The raw gap in `DhwPlanner._dhw_shortfall` has no test.** (#4977; later)
Take `dead_band=0.0` out of its `hot_water_gaps` call and everything still passes: 549 in `features_plan.py`, 661 in `guard_pins.py`. It matters in one place. The combi store's commit (`short()` in `optimizer.py`) compares two worst gaps with a slack of 0.05 K, so a gap under 0.05 K read as 0 could turn that choice. The code is right today. This was read, not driven to a changed plan.
Repair: one check that `_dhw_shortfall` returns 0.04 for a tank 0.04 K short.
Carry: R12-SIMPLIFY-P09

**F3. The P09 shortfall change was merged as reviewed, and it was not.** (#4977; record)
See the table. This review covers it now.
Carry: dismissed: covered by this review, no code follows

**N1. A NaN in the tank walk or requirement now gives a NaN breach cost; before it gave 0.** (#4977)
`hot_water_breach_cost([50,50],[45,nan,50],[1,1])`: 0.0 before, nan after and on main. `_better_objective` never picks a plan with a non-finite score, so such a plan now loses. I found no place that builds a NaN there.
Carry: dismissed: no reachable input found, and losing is the safer side

**N2. An older store with learned samples keeps its rate if the setting is edited before the first start on the new version.** (#4971)
The old store does not say which setting it started from. The merge states this and tests it; an edit after that first start counts.
Carry: dismissed: stated by design, no evidence exists to decide otherwise

**N3. No check holds the order of `IDLE_SUB_ORDER`.** (#4971) The order is now that of the keys of `IDLE_SUB_LINE`. It equals the old list today.
Carry: R12-SIMPLIFY-P17

**N4. Two archived plans name their design at the old path**: line 11 of `plan.md` in `dev/archive/design/2026-09-05-away-plan-toggle` and in `2026-09-05-monthly-savings-history`. `tests/case_closures.json` line 295 also still names `dev/programme/carries/carry-1645.json`. (#4977)
Carry: dismissed: archived text, and a path that is gone is ignored

**N5. Main's other reds** are not from these merges. `doc_claims.py` fails 2 of 494 (the setup-flow figure; the home of `button.Learning Finalize Debug Collection`). CI also fails in `features_plan.py`, which passes whole at 4b559714 (549), and in `stress.py`. I did not trace those.
Carry: r12-brc-engine-fixes

## What was run

**Do the new tests fail without the fix?**

| merge | fix in | fix out |
|---|---|---|
| #4971 `features_model.py` | 775 pass | 8 fail, then an error on the missing method |
| #4973 `card.mjs` | 2435 pass | 41 fail |
| #4977 `guard_pins.py` | 661 pass | 3 of them missing or failing, exit 1 |
| #4977 `features_plan.py` | 549 pass | stops with a TypeError on `dead_band` |

Single lines taken out, #4971: the check in `load` (7 fail), the save at start (2), `configured` in `reset` (1), the check in `apply_payload` (1), the older-store rule (1). #4977: the published figure (1), the ranked figure (1), the price weight (1), the default dead band (9), `dead_band=0.0` (none, F2).

**#4977, plans before and after.** All 50 golden scenarios: same schedules, objective, booked breach and status. Under a part-load derate of 0.3 the schedules and objective are the same in every house, and the booked breach becomes that of the published walk (examples):

| house | booked before | booked after | published walk |
|---|---|---|---|
| one zone, tank | 0 | 4002.7 | 4002.7 |
| two zones | 0 | 1812.5 | 1812.5 |
| disinfection due | 716.0 | 1212.6 | 1212.6 |
| wood coil | 0 | 2407.4 | 2407.4 |
| wood, two tanks | 0 | 1841.5 | 1841.5 |
| valve, direct slab | 0 | 1609.7 | 1609.7 |
| active combi store | 2597116 | 2741874 | 2741874 |
| no hot water | 0 | 0 | 0 |
| null: one zone, two zones, combi, no derate | equal | equal | equal |

On main, booked equals the walk in the four houses run there (combi with and without derate, valve with slab, wood two tanks). The combi house is a built one, valve storage with hot water added; its large shortfall is there without the derate too and does not come from this merge. In `run/derate-matrix.txt` the rows `combi store`, `two zones` and `no valve buffer` of sets d and e did not change the house (same plan as the plain tank); the real ones are `combi valve store` (f) and `winter_two_zone_dhw` (e).

**#4971, the learned rate** over 13 stored records, before, after and on main: an unchanged setting keeps rate and count and writes nothing; an edited one starts again from the new value. The case without a tank sensor is in the merge's own checks. Card: `card_drift` identical in all states; the three advisor rows and the idle order read equal to before. The dropped null guard has one caller, which returns before it when there is no dialog.

**#4973, the card.** `card_drift` identical in all states. In Chromium, six pages, light and dark, 375 and 860 px: 24 of 24 images byte-identical before and after (control: the same card twice, 24 of 24). No console error. The buttons pressed made the same service calls. Main drawn too: nothing unreadable or blank; at 375 px the setup drawing, savings table and process view run past the right edge, as before the merge. The whole diff was compared old against new: what differs needs values the callers do not give, or is the setup status line now also written after a redraw. A browser that refuses storage no longer stops the card. `card.mjs` on main: 2483 pass.

**#4977, documents.** Moved files are byte-identical, no line of `ABOUT.md` was lost, the roster parses.

## Do the named branches change this?

- `handoff-wip/r12-cloud-m2-joined*`: no such ref on origin.
- `handoff/r12-brc-engine-fixes` (22fe976d3a, contains main): repairs F1. It does not touch the card, `dhw_learning.py` or `store_schema.py`, and leaves the shortfall functions as they are, so F2 stays open.

## Limits

The harnesses in `run/` are this reviewer's own. The line-by-line card comparison and the dark-theme images were read by helper agents; I read the light 375 px sheet myself. Not run: the gate, the mutation table, `entities.py`, `stress.py`.
