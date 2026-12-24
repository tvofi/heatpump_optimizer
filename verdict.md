Design review: revise 275efae7c3348f3e3aec3c97585cae3e733eedb9 product-tradeoff-regression: S2's observable flag also turns the row on for installs with no meter at all, which no finding names and the note's own matrix denies

Round 1. Read against `origin/main` `9f4fa043ef`; production code there equals the note's base `7e94959af0`. The owners, S1, S3 and S5 to S8 hold, and one pull request of size L is workable. Three points are to be answered; each is small.

## Revise points

1. **product-tradeoff-regression: S2, `heat_loss` observable flag.** The note defines it as `learner_unmetered(config) is None or probe_install(config).measured_heat`. `learner_unmetered` (`thermal_model.py:1670`) answers whether the learner may run, not whether its value is measured: it is None without a switch (through `can_duty_cycle`, unless declared on/off) and with a switch alone. Both functions run on main:

   | setup | today | the note's flag | heat measured |
   |---|---|---|---|
   | nothing assigned | unobservable | **observable** | no |
   | heat pump switch only | unobservable | **observable** | no |
   | space set-point only | unobservable | **observable** | no |
   | switch and set-point | unobservable | unobservable | no |
   | switch, declared on/off | unobservable | unobservable | no |
   | heat meter, with or without control | unobservable | observable | yes |
   | power meter | observable | observable | no (power is) |

   The behaviour D6-s4-01/unobservable-hidden and its verifier row name one install: a thermal meter and no power meter. The first three rows change what the card claims on the plainest installs, against the rule in the card's own comment (C:14995, #2499) and `docs/dashboard-card.md:900-903`. The section 5 row "heat meter ... absent: unobservable text" is then false.
   Wanted: the flag is `measured_power or measured_heat` of `probe_install`; the three no-meter rows above join the null control in `tests/entities.py`. If the wider flag is intended, it needs a finding and an owner's ruling first.
   Carry: R12-SEAM-card-visual-F (item dr-1)

2. **harness: S4, the finder's duty word is not cured.** Row 10 lists `space` as read as unknown, and the verifier's row is that state (`harnesses/s4/rows.tsv:2` at `adcd13e8ca`). S4 reads the duty over `pump_mode._DUTY_WORDS`, which has `heating`, `heat` and `space heating` but not `space`: `served_duty("space")` is None on main, so that cell stays unknown after the fix. `dhw`, `hot_water` and `defrost` are in the table.
   Wanted: say which it is. Either `space` is outside the backend's vocabulary, so the cell stays unknown by design, the test drives `heating`, and the body says the finder's `space` cell does not move; or the word is added in `pump_mode.py`, with that file and its backend effect on `pump_signals.py:428` in the note.
   Carry: R12-SEAM-card-visual-F (item dr-2)

3. **harness: no rendered previews.** `design-review.md` step 4 wants them before `approve` for reshaped card views, and the note says it has none. The legend goes from 6 wrapped rows to one scrolling row on a phone, the tooltip's rows wrap, and there is a new pill.
   Wanted: with the note, previews of the legend, the tooltip and the comfort/boost pill, light and dark, 375 and 1280 px. The legend and tooltip also with and without hot water and the lower floor, since those change the chips and rows. The ports have no visible change and need none.
   Carry: R12-SEAM-card-visual-F (item dr-3)

## What the fixer stacks on

- **#4905 is the only open pull request that changes card files** (head `afc15947a3`, handoff `238dd63fe8`; opened after the note, so the note's "no open pull request" is out of date). It changes `LayoutEditor`'s closest-layout match at C:21677-21705 and `tests/card.mjs` near 5291 and 16615. No row of the note is in that function.
- Stack on #4905's head if it is still open at dispatch, else start from main. Line numbers after C:21705 move by 5: rows 19 and 25.
- `handoff/r12-fix-config-validation` (`b7adcdb326`) and `handoff/r12-fix-4855-m1` (`885689e75a`) are on origin now. Both change `coordinator.py`, neither the `AccuracySample(` call; the first also changes `tests/entities.py`. `handoff/r12-fix-nzone-schema` adds two lines to `tests/entities.py`. None changes card files or needs stacking on.
- #4854, #4879 and #4880 change other classes of `sensor.py` than `ModelStatusSensor` and `OptimizationStatusSensor`; #4854 and #4859 change one paragraph of `docs/dashboard-card.md` near line 149, which the note does not touch. #4845 changes lines beside the `AccuracySample(` call, not the call. No open pull request changes `accuracy.py`.
- R12-MOVE-M5-CARD-SPLIT waits for this group's merge, as ADR-R12-044 orders it; then R12-NZONE-CARD-DOCS.
- Carry: R12-SEAM-card-visual-F (item dr-4)

## Findings re-verified at main

"Run" is a script of this seat calling the card's or the module's own functions; "read" is the code only.

| rows | result |
|---|---|
| 1 | run: +3 and -18 give "3–18 more"; -18 and +3 give "3–18 less"; 0 and +48 give "about the same" |
| 2, 3 | run: null tank "0.0 °C (-45.0)"; null room 0.0; null starts "null compressor starts"; a refusal with no figure says "previous estimate" |
| 6, 7 | run: the table in point 1; the control predicate is true for switch or set-point; the card's test is read |
| 9 | run: the pill is Fallback whenever both plans read "no plan", with no look at the mode. The supply write was not re-run |
| 10 | run: `space`, `dhw`, `hot_water` and `defrost` leave the pump state null |
| 11 | run: after one rejection a second `ensure` makes no call |
| 23 | run: an English sentence with no language input |
| 25 | run on the placement arithmetic, 320 px chart, 15 positions: covers 4 with a 200 px box, 11 with 280 and 13 with 300. The note's 12 is in line with a wide box; its box width is not stated |
| 4, 5, 8, 12-22, 24 | read: the code does what the note says. The note's browser figures were not measured again |

## Every carried item has a disposition

- D6-s1-94, 95, the behaviour part of 96, 93 and D6-s4-81: rows 17, 18, 19, 9 and 12.
- The nine medium behaviours of D6-s4-01: rows 1, 2, 5, 6, 8, 9, 10, 11, 12. The seven small rows: 3, 4, 7, 13, 14, 15, 16. Leads 10 to 16: rows 21 to 25, 14 and 20.
- D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04: unbuilt, correctly. This seat also found no round-12 text for them. The register rows with text under the first, second and fourth id belong to round 11.
- Sibling designs: no other open `design/*` note claims these functions.

## Notes for the fixer

- `measured_heat` is also true for a heat entity marked as estimated; `metered_heat_basis` leaves it out (#4671). Pick one for the flag and say why. Carry: R12-SEAM-card-visual-F (item dr-5)
- S4 with #4854: that pull request gives comfort a fixed duty in `pump_arbiter._planned_duty`. Run `supply_on_without_plan` again on the merge base before the boost-switch choice. Carry: R12-SEAM-card-visual-F (item dr-6)
- Row 25: name the box width in the test, since the count depends on it. Carry: R12-SEAM-card-visual-F (item dr-7)
- #4525 lists other stale rows of `docs/dashboard-card.md`; correct only the sentences this diff changes and name it in the body if one of its rows is among them. Carry: R12-SEAM-card-visual-F (item dr-8)
- S7's admin hint: the plumbing and tank bars are already hidden from a non-admin by their wrappers, so the hint is the one open site found there. Carry: dismissed: no change needed (item dr-9)
